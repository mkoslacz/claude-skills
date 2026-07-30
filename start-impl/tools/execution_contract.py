"""Pure contracts behind the compact start-impl execution kernel.

This module does not import lineage and does not call a host adapter. It only
compiles planned data and validates receipts; the orchestrator remains the
only component that appends graph events or observes host dispatch.
"""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any


QUALITY_RECEIPT_SCHEMA = "start-impl/quality-gate-receipt/v1"
ROUND_MANIFEST_SCHEMA = "start-impl/round-manifest/v1"
WORKER_BRIEF_SCHEMA = "start-impl/worker-brief/v1"
SHA256_PATTERN = re.compile(r"sha256:[0-9a-f]{64}\Z")
GIT_COMMIT_PATTERN = re.compile(r"[0-9a-f]{7,64}\Z")
CARD_ID_PATTERN = re.compile(r"IMPL-[1-9][0-9]*\Z")
MAX_CARD_TEXT_BYTES = 12_000
MAX_EVIDENCE_VALUE_BYTES = 2_000


class ContractError(ValueError):
    """Raised when planning or receipt data is unsafe to use."""


def canonical_json(value: object) -> str:
    """Serialize data once for all digest and payload calculations."""

    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def sha256_digest(value: object) -> str:
    """Return the explicit digest spelling for canonical data."""

    encoded = canonical_json(value).encode("utf-8")
    return f"sha256:{hashlib.sha256(encoded).hexdigest()}"


def _mapping(value: object, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping) or not all(isinstance(key, str) for key in value):
        raise ContractError(f"{label} must be an object with string keys")
    return value


def _exact_keys(
    value: object,
    label: str,
    *,
    required: set[str],
    optional: set[str] | None = None,
) -> Mapping[str, Any]:
    mapping = _mapping(value, label)
    allowed = required | (optional or set())
    missing = sorted(required - set(mapping))
    unknown = sorted(set(mapping) - allowed)
    if missing:
        raise ContractError(f"{label} missing required field(s): {', '.join(missing)}")
    if unknown:
        raise ContractError(f"{label} has unknown field(s): {', '.join(unknown)}")
    return mapping


def _string(value: object, label: str, *, limit: int | None = None) -> str:
    if not isinstance(value, str):
        raise ContractError(f"{label} must be a string")
    normalized = unicodedata.normalize("NFC", value)
    if not normalized or normalized != normalized.strip() or "\x00" in normalized:
        raise ContractError(f"{label} must be a non-empty, trimmed string")
    if limit is not None and len(normalized.encode("utf-8")) > limit:
        raise ContractError(f"{label} exceeds {limit} UTF-8 bytes")
    return normalized


def _strings(
    value: object, label: str, *, minimum: int = 0, limit: int | None = None
) -> list[str]:
    if not isinstance(value, list):
        raise ContractError(f"{label} must be an array")
    items = [
        _string(item, f"{label}[{index}]", limit=limit)
        for index, item in enumerate(value)
    ]
    if len(items) < minimum:
        raise ContractError(f"{label} must contain at least {minimum} item(s)")
    if len(set(items)) != len(items):
        raise ContractError(f"{label} must not contain duplicates")
    return items


def _digest(value: object, label: str) -> str:
    rendered = _string(value, label)
    if not SHA256_PATTERN.fullmatch(rendered):
        raise ContractError(f"{label} must be a sha256 digest")
    return rendered


def _path(value: object, label: str) -> str:
    rendered = _string(value, label)
    parsed = Path(rendered)
    if parsed.is_absolute() or ".." in parsed.parts or rendered == ".":
        raise ContractError(f"{label} must be a repository-relative path")
    return parsed.as_posix()


def canonical_ref_set(
    value: object, label: str = "snapshot_ref_set"
) -> list[dict[str, str]]:
    """Validate and order one exact V4-style repository/component ref set."""

    if not isinstance(value, list) or not value:
        raise ContractError(f"{label} must be a non-empty array")
    entries: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for index, raw in enumerate(value):
        entry = _exact_keys(
            raw,
            f"{label}[{index}]",
            required={"repo_id", "component", "head", "tree", "content_digest"},
        )
        repo_id = _string(entry["repo_id"], f"{label}[{index}].repo_id")
        component = _string(entry["component"], f"{label}[{index}].component")
        head = _digest(entry["head"], f"{label}[{index}].head")
        tree = _string(entry["tree"], f"{label}[{index}].tree")
        content_digest = _digest(
            entry["content_digest"], f"{label}[{index}].content_digest"
        )
        if tree != f"tree:{head}" or content_digest != head:
            raise ContractError(
                f"{label}[{index}] must bind tree and content_digest to head"
            )
        identity = (repo_id, component)
        if identity in seen:
            raise ContractError(
                f"{label} repeats repository/component {repo_id}/{component}"
            )
        seen.add(identity)
        entries.append(
            {
                "repo_id": repo_id,
                "component": component,
                "head": head,
                "tree": tree,
                "content_digest": content_digest,
            }
        )
    return sorted(entries, key=lambda item: (item["repo_id"], item["component"]))


def _environment(value: object, label: str) -> dict[str, str]:
    mapping = _mapping(value, label)
    result = {
        _string(key, f"{label} key"): _string(raw, f"{label}.{key}")
        for key, raw in mapping.items()
    }
    return dict(sorted(result.items()))


def compile_quality_receipt(request: object) -> dict[str, object]:
    """Compile the complete exact-match identity for one quality gate."""

    raw = _exact_keys(
        request,
        "quality receipt request",
        required={
            "snapshot_ref_set",
            "argv",
            "toolchain",
            "environment",
            "exit_state",
            "log_digest",
            "duration_ms",
            "changed_surface",
            "cross_cutting_reason",
        },
    )
    ref_set = canonical_ref_set(raw["snapshot_ref_set"])
    argv = _strings(raw["argv"], "argv", minimum=1)
    if any("\n" in item or "\r" in item for item in argv):
        raise ContractError("argv tokens must not contain line breaks")
    toolchain = _environment(raw["toolchain"], "toolchain")
    environment = _environment(raw["environment"], "environment")
    exit_state = _string(raw["exit_state"], "exit_state")
    if exit_state not in {"passed", "failed", "blocked"}:
        raise ContractError("exit_state must be passed, failed, or blocked")
    duration_ms = raw["duration_ms"]
    if (
        not isinstance(duration_ms, int)
        or isinstance(duration_ms, bool)
        or duration_ms < 0
    ):
        raise ContractError("duration_ms must be a non-negative integer")
    changed_surface = sorted(
        _path(item, f"changed_surface[{index}]")
        for index, item in enumerate(
            _strings(raw["changed_surface"], "changed_surface")
        )
    )
    if len(set(changed_surface)) != len(changed_surface):
        raise ContractError("changed_surface must not contain duplicates")
    reason = raw["cross_cutting_reason"]
    if reason is not None:
        reason = _string(reason, "cross_cutting_reason")
    identity: dict[str, object] = {
        "snapshot_ref_set": ref_set,
        "snapshot_ref_set_digest": sha256_digest(ref_set),
        "argv": argv,
        "argv_digest": sha256_digest(argv),
        "toolchain": toolchain,
        "environment": environment,
        "toolchain_environment_digest": sha256_digest(
            {"toolchain": toolchain, "environment": environment}
        ),
        "exit_state": exit_state,
        "log_digest": _digest(raw["log_digest"], "log_digest"),
        "duration_ms": duration_ms,
        "changed_surface": changed_surface,
        "cross_cutting_reason": reason,
    }
    return {
        "schema": QUALITY_RECEIPT_SCHEMA,
        "identity": identity,
        "identity_digest": sha256_digest(identity),
    }


def validate_quality_receipt(receipt: object) -> dict[str, object]:
    """Rebuild a receipt so hand-edited identities cannot be reused."""

    raw = _exact_keys(
        receipt,
        "quality receipt",
        required={"schema", "identity", "identity_digest"},
    )
    if raw["schema"] != QUALITY_RECEIPT_SCHEMA:
        raise ContractError("quality receipt has an unsupported schema")
    identity = _mapping(raw["identity"], "quality receipt identity")
    rebuilt = compile_quality_receipt(
        {
            "snapshot_ref_set": identity.get("snapshot_ref_set"),
            "argv": identity.get("argv"),
            "toolchain": identity.get("toolchain"),
            "environment": identity.get("environment"),
            "exit_state": identity.get("exit_state"),
            "log_digest": identity.get("log_digest"),
            "duration_ms": identity.get("duration_ms"),
            "changed_surface": identity.get("changed_surface"),
            "cross_cutting_reason": identity.get("cross_cutting_reason"),
        }
    )
    if raw["identity"] != rebuilt["identity"]:
        raise ContractError("quality receipt identity is not canonical")
    if raw["identity_digest"] != rebuilt["identity_digest"]:
        raise ContractError("quality receipt identity_digest does not match identity")
    return rebuilt


QUALITY_IDENTITY_FIELDS = (
    "snapshot_ref_set",
    "argv",
    "toolchain",
    "environment",
    "exit_state",
    "log_digest",
    "duration_ms",
    "changed_surface",
    "cross_cutting_reason",
)


def compare_quality_receipts(expected: object, candidate: object) -> dict[str, object]:
    """Return the fail-closed decision for exact receipt reuse."""

    left = validate_quality_receipt(expected)
    right = validate_quality_receipt(candidate)
    left_identity = _mapping(left["identity"], "expected receipt identity")
    right_identity = _mapping(right["identity"], "candidate receipt identity")
    mismatches = [
        field
        for field in QUALITY_IDENTITY_FIELDS
        if left_identity[field] != right_identity[field]
    ]
    return {
        "reuse": "accepted" if not mismatches else "refused",
        "mismatches": mismatches,
        "expected_identity_digest": left["identity_digest"],
        "candidate_identity_digest": right["identity_digest"],
    }


def require_outside_repository(root: Path, output: Path) -> Path:
    """Refuse a quality receipt destination in the audited repository."""

    resolved_root = root.resolve()
    if not output.is_absolute():
        raise ContractError(
            "receipt output must be an absolute path outside the repository"
        )
    resolved_output = output.resolve()
    if resolved_output.is_relative_to(resolved_root):
        raise ContractError("receipt output must be outside the repository")
    return resolved_output


@dataclass(frozen=True)
class Workstream:
    """A planning-only workstream with exclusive ownership."""

    identifier: str
    cards: tuple[str, ...]
    ownership: tuple[str, ...]
    depends_on: tuple[str, ...]

    def as_dict(self) -> dict[str, object]:
        return {
            "id": self.identifier,
            "cards": list(self.cards),
            "ownership": list(self.ownership),
            "depends_on": list(self.depends_on),
        }


def _workstreams(value: object) -> list[Workstream]:
    if not isinstance(value, list) or not value:
        raise ContractError("workstreams must be a non-empty array")
    result: list[Workstream] = []
    ids: set[str] = set()
    cards_seen: set[str] = set()
    owners: dict[str, str] = {}
    for index, raw in enumerate(value):
        item = _exact_keys(
            raw,
            f"workstreams[{index}]",
            required={"id", "cards", "ownership", "depends_on"},
        )
        identifier = _string(item["id"], f"workstreams[{index}].id")
        if identifier in ids:
            raise ContractError(f"workstreams repeats id {identifier}")
        ids.add(identifier)
        cards = tuple(_strings(item["cards"], f"workstreams[{index}].cards", minimum=1))
        for card in cards:
            if not CARD_ID_PATTERN.fullmatch(card):
                raise ContractError(
                    f"workstreams[{index}].cards contains invalid card {card}"
                )
            if card in cards_seen:
                raise ContractError(f"card {card} belongs to more than one workstream")
            cards_seen.add(card)
        ownership = tuple(
            sorted(
                _path(path, f"workstreams[{index}].ownership")
                for path in _strings(
                    item["ownership"], f"workstreams[{index}].ownership", minimum=1
                )
            )
        )
        if len(set(ownership)) != len(ownership):
            raise ContractError(
                f"workstreams[{index}].ownership must not contain duplicates"
            )
        for path in ownership:
            prior = owners.get(path)
            if prior is not None:
                raise ContractError(
                    f"ownership collision for {path}: {prior} and {identifier}"
                )
            owners[path] = identifier
        depends_on = tuple(
            sorted(_strings(item["depends_on"], f"workstreams[{index}].depends_on"))
        )
        if identifier in depends_on:
            raise ContractError(f"workstream {identifier} cannot depend on itself")
        result.append(Workstream(identifier, cards, ownership, depends_on))
    known = {item.identifier for item in result}
    unknown = sorted(
        dependency
        for item in result
        for dependency in item.depends_on
        if dependency not in known
    )
    if unknown:
        raise ContractError(
            f"workstreams depend on unknown id(s): {', '.join(unknown)}"
        )
    return sorted(result, key=lambda item: item.identifier)


def _layers(workstreams: Sequence[Workstream]) -> list[list[str]]:
    dependencies = {item.identifier: set(item.depends_on) for item in workstreams}
    remaining = set(dependencies)
    result: list[list[str]] = []
    while remaining:
        ready = sorted(
            identifier
            for identifier in remaining
            if not (dependencies[identifier] & remaining)
        )
        if not ready:
            raise ContractError("workstream DAG contains a cycle")
        result.append(ready)
        remaining.difference_update(ready)
    return result


def compile_round_manifest(request: object) -> dict[str, object]:
    """Compile a planned DAG without dispatching, queueing, or writing lineage."""

    raw = _exact_keys(
        request,
        "round manifest request",
        required={
            "guide_digest",
            "base_ref_set",
            "workstreams",
            "planned_ready_layer",
            "expected_launch_count",
        },
    )
    workstreams = _workstreams(raw["workstreams"])
    layers = _layers(workstreams)
    planned_ready = sorted(_strings(raw["planned_ready_layer"], "planned_ready_layer"))
    known = {item.identifier for item in workstreams}
    unknown = sorted(set(planned_ready) - known)
    if unknown:
        raise ContractError(
            f"planned_ready_layer names unknown workstream(s): {', '.join(unknown)}"
        )
    planned_count = raw["expected_launch_count"]
    if (
        not isinstance(planned_count, int)
        or isinstance(planned_count, bool)
        or planned_count < 0
    ):
        raise ContractError("expected_launch_count must be a non-negative integer")
    derived_ready = layers[0]
    deviations: list[dict[str, object]] = []
    if planned_ready != derived_ready:
        deviations.append(
            {
                "kind": "planned_ready_layer_serialised",
                "planned": planned_ready,
                "repository_derived": derived_ready,
            }
        )
    if planned_count != len(derived_ready):
        deviations.append(
            {
                "kind": "expected_launch_count_differs_from_repository_readiness",
                "planned": planned_count,
                "repository_derived": len(derived_ready),
            }
        )
    base_ref_set = canonical_ref_set(raw["base_ref_set"], "base_ref_set")
    return {
        "schema": ROUND_MANIFEST_SCHEMA,
        "guide_digest": _digest(raw["guide_digest"], "guide_digest"),
        "base_ref_set": base_ref_set,
        "base_ref_set_digest": sha256_digest(base_ref_set),
        "workstreams": [item.as_dict() for item in workstreams],
        "dag": [
            {"workstream": item.identifier, "depends_on": list(item.depends_on)}
            for item in workstreams
        ],
        "ready_layer": derived_ready,
        "expected_launch_count": len(derived_ready),
        "planned": {
            "ready_layer": planned_ready,
            "expected_launch_count": planned_count,
        },
        "plan_vs_derived": {
            "status": "match" if not deviations else "deviation",
            "deviations": deviations,
            "observation_scope": "repository-planning-only",
        },
    }


def _attempt(value: object) -> dict[str, object]:
    raw = _exact_keys(
        value,
        "attempt",
        required={
            "attempt_id",
            "case_ids",
            "hypothesis_id",
            "hypothesis_digest",
            "approach_digest",
        },
    )
    return {
        "attempt_id": _string(raw["attempt_id"], "attempt.attempt_id"),
        "case_ids": sorted(_strings(raw["case_ids"], "attempt.case_ids", minimum=1)),
        "hypothesis_id": _string(raw["hypothesis_id"], "attempt.hypothesis_id"),
        "hypothesis_digest": _digest(
            raw["hypothesis_digest"], "attempt.hypothesis_digest"
        ),
        "approach_digest": _digest(raw["approach_digest"], "attempt.approach_digest"),
    }


def _cards(value: object) -> list[dict[str, object]]:
    if not isinstance(value, list) or not value:
        raise ContractError("cards must be a non-empty array")
    cards: list[dict[str, object]] = []
    ids: set[str] = set()
    total_bytes = 0
    for index, raw in enumerate(value):
        item = _exact_keys(
            raw,
            f"cards[{index}]",
            required={"id", "title", "instructions"},
        )
        identifier = _string(item["id"], f"cards[{index}].id")
        if not CARD_ID_PATTERN.fullmatch(identifier):
            raise ContractError(f"cards[{index}].id must be an IMPL card id")
        if identifier in ids:
            raise ContractError(f"cards repeats id {identifier}")
        ids.add(identifier)
        title = _string(item["title"], f"cards[{index}].title", limit=320)
        instructions = _strings(
            item["instructions"],
            f"cards[{index}].instructions",
            minimum=1,
            limit=2_000,
        )
        total_bytes += len(title.encode("utf-8")) + sum(
            len(item.encode("utf-8")) for item in instructions
        )
        cards.append({"id": identifier, "title": title, "instructions": instructions})
    if total_bytes > MAX_CARD_TEXT_BYTES:
        raise ContractError(
            "cards exceed the minimal-brief byte budget; pass card requirements, not a guide"
        )
    return cards


def _exact_base(value: object) -> dict[str, object]:
    raw = _exact_keys(value, "exact_base", required={"git_commit", "ref_set"})
    commit = _string(raw["git_commit"], "exact_base.git_commit")
    if not GIT_COMMIT_PATTERN.fullmatch(commit):
        raise ContractError("exact_base.git_commit must be a Git commit hash")
    ref_set = canonical_ref_set(raw["ref_set"], "exact_base.ref_set")
    return {
        "git_commit": commit,
        "ref_set": ref_set,
        "ref_set_digest": sha256_digest(ref_set),
    }


def _quality_plan(value: object) -> dict[str, list[str]]:
    raw = _exact_keys(
        value,
        "quality_plan",
        required={
            "targeted_card_tests",
            "affected_surface_gate",
            "cross_runtime_global_gate",
        },
    )
    return {
        "targeted_card_tests": _strings(
            raw["targeted_card_tests"],
            "quality_plan.targeted_card_tests",
            minimum=1,
        ),
        "affected_surface_gate": _strings(
            raw["affected_surface_gate"],
            "quality_plan.affected_surface_gate",
            minimum=1,
        ),
        "cross_runtime_global_gate": _strings(
            raw["cross_runtime_global_gate"],
            "quality_plan.cross_runtime_global_gate",
            minimum=1,
        ),
    }


def _evidence(value: object) -> list[dict[str, str]]:
    if not isinstance(value, list):
        raise ContractError("relevant_evidence must be an array")
    result: list[dict[str, str]] = []
    for index, raw in enumerate(value):
        item = _exact_keys(
            raw,
            f"relevant_evidence[{index}]",
            required={"kind", "value"},
        )
        result.append(
            {
                "kind": _string(
                    item["kind"], f"relevant_evidence[{index}].kind", limit=120
                ),
                "value": _string(
                    item["value"],
                    f"relevant_evidence[{index}].value",
                    limit=MAX_EVIDENCE_VALUE_BYTES,
                ),
            }
        )
    return result


def _execution(value: object) -> dict[str, str]:
    raw = _exact_keys(
        value,
        "execution",
        required={
            "mode",
            "round_shape",
            "base_state",
            "cross_file_state",
            "prior_work_state",
            "integration_state",
        },
    )
    choices = {
        "mode": {"graph", "graphless"},
        "round_shape": {"parallel", "single"},
        "base_state": {"clean", "dirty", "stale"},
        "cross_file_state": {"none", "deferred"},
        "prior_work_state": {"new", "failed", "reworked"},
        "integration_state": {"candidate", "integrating", "verification"},
    }
    result: dict[str, str] = {}
    for field, allowed in choices.items():
        choice = _string(raw[field], f"execution.{field}")
        if choice not in allowed:
            raise ContractError(
                f"execution.{field} must be one of {', '.join(sorted(allowed))}"
            )
        result[field] = choice
    return result


def compile_worker_brief(request: object) -> dict[str, object]:
    """Compile only the dispatch material a worker may receive."""

    raw = _exact_keys(
        request,
        "worker brief request",
        required={
            "cards",
            "ownership",
            "exact_base",
            "quality_plan",
            "ledger_prohibition",
            "relevant_evidence",
            "output_contract",
            "execution",
        },
        optional={"attempt", "schema_version"},
    )
    if raw.get("schema_version", 1) != 1:
        raise ContractError("worker brief request has an unsupported schema_version")
    execution = _execution(raw["execution"])
    if execution["mode"] == "graphless":
        if raw.get("attempt") is not None:
            raise ContractError("graphless worker briefs must not carry an attempt")
        attempt: dict[str, object] | None = None
    else:
        if "attempt" not in raw:
            raise ContractError("graph worker briefs require an attempt header")
        attempt = _attempt(raw["attempt"])
    ownership = sorted(
        _path(item, "ownership")
        for item in _strings(raw["ownership"], "ownership", minimum=1)
    )
    if len(set(ownership)) != len(ownership):
        raise ContractError("ownership must not contain duplicates")
    ledger = _exact_keys(
        raw["ledger_prohibition"],
        "ledger_prohibition",
        required={"may_write", "rule"},
    )
    if ledger["may_write"] is not False:
        raise ContractError("workers may not write the lineage ledger")
    output = _exact_keys(
        raw["output_contract"], "output_contract", required={"required"}
    )
    notes: list[str] = []
    launch_permitted = True
    if execution["round_shape"] == "parallel":
        notes.append("Parallel round: do not assume another worker's files or results.")
    if execution["base_state"] != "clean":
        launch_permitted = False
        notes.append("Refuse launch until the expected base is clean and verified.")
    if execution["cross_file_state"] == "deferred":
        notes.append("Defer unsafe cross-file work to the orchestrator.")
    if execution["prior_work_state"] == "failed":
        notes.append(
            "Prior failure needs new targeted evidence, not a reused conclusion."
        )
    if execution["prior_work_state"] == "reworked":
        notes.append("Reworked output still needs fresh targeted test evidence.")
    if execution["integration_state"] == "integrating":
        notes.append(
            "Integration is orchestrator-only; return a candidate, not a ledger event."
        )
    if execution["integration_state"] == "verification":
        notes.append("Verification is separate; do not claim verified or released.")
    if execution["mode"] == "graphless":
        notes.append("Graphless execution has no attempt or ledger event.")
    quality = _quality_plan(raw["quality_plan"])
    return {
        "schema": WORKER_BRIEF_SCHEMA,
        "attempt": attempt,
        "cards": _cards(raw["cards"]),
        "ownership": ownership,
        "exact_base": _exact_base(raw["exact_base"]),
        "quality_ladder": {
            "card": quality["targeted_card_tests"],
            "after_merged_workstream": quality["affected_surface_gate"],
            "finalization_or_cross_cutting_boundary": quality[
                "cross_runtime_global_gate"
            ],
        },
        "ledger_prohibition": {
            "may_write": False,
            "rule": _string(ledger["rule"], "ledger_prohibition.rule"),
        },
        "relevant_evidence": _evidence(raw["relevant_evidence"]),
        "output_contract": {
            "required": _strings(
                output["required"], "output_contract.required", minimum=1
            )
        },
        "safeguards": [
            "Refuse a stale or dirty base before writing.",
            "Do not write .review-lineage or claim verification.",
            "Defer unsafe cross-file edits except the narrow build/import restoration.",
            "Return actual targeted-test output; a bare success claim is insufficient.",
        ],
        "execution_branch": {
            **execution,
            "launch_permitted": launch_permitted,
            "notes": notes,
        },
    }


def worker_brief_bytes(brief: object) -> int:
    """Return the exact UTF-8 size of one structured dispatch payload."""

    return len(canonical_json(brief).encode("utf-8"))


def load_json(path: Path) -> object:
    """Read one JSON input with a deterministic error."""

    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise ContractError(f"missing JSON file: {path}") from error
    except json.JSONDecodeError as error:
        raise ContractError(f"invalid JSON in {path}: {error.msg}") from error


def write_json(path: Path, value: object) -> None:
    """Write deterministic JSON only to an explicit caller-supplied path."""

    path.parent.mkdir(parents=True, exist_ok=True)
    rendered = json.dumps(value, ensure_ascii=False, indent=2)
    path.write_text(f"{rendered}\n", encoding="utf-8")
