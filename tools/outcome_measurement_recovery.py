"""One fresh protected reading of an unchanged, queued ``not read`` effect.

The report is the lifecycle evidence. The original admission's exclusive claim
only prevents spending one native permission twice; it is never closure state.
Drafts require live native evidence; committed captures and digests remain
available after their source rollouts are pruned.
"""

from __future__ import annotations

import argparse
import hashlib
import fnmatch
from functools import lru_cache
import json
import math
import subprocess
from dataclasses import dataclass
from pathlib import Path
import re
import sys
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import context_packet, report_preflight, round_close, round_evidence  # noqa: E402
from tools import codex_native, protected_runtime_record as runtime  # noqa: E402
from tools.worker_terminal_record import CommittedReport  # noqa: E402

SCHEMA = "outcome-measurement-recovery-v1"
PROOF_SCHEMA = "outcome-measurement-recovery-proof-v1"
RESULT_SCHEMA = "outcome-measurement-recovery-result-v1"
AUTHORIZE_TOOL = "plumbrule_recovery_authorize"
HEADING = "## Recovery evidence"
MODE = "not-read-recovery"


@dataclass(frozen=True)
class RecoveryProof:
    report: str
    source_report: str
    closing_report: str
    owner: str
    achieved_refs: frozenset[str]
    effect_refs: frozenset[str]
    original_classes: tuple[tuple[str, str], ...]
    measurement_cost_seconds: float
    evidence_digest: str
    evidence_paths: tuple[str, ...]
    publication_commit: str | None
    measurement_commit: str


def _require(condition: object, message: str) -> None:
    if not condition:
        raise ValueError("outcome recovery: " + message)


def _json(text: str) -> Any:
    return json.loads(
        text,
        object_pairs_hook=round_evidence._unique_json_object,
        parse_constant=round_evidence._refuse_constant,
    )


def _digest(value: Any) -> str:
    return hashlib.sha256(round_close.canonical_json(value).encode()).hexdigest()


def _read(path: Path) -> str:
    _require(
        path.is_absolute() and not path.is_symlink(), "canonical evidence path required"
    )
    source = codex_native.rollout_source(path)
    _require(
        source.is_absolute() and not source.is_symlink(),
        "canonical evidence path required",
    )
    before = source.stat()
    data = codex_native.read_rollout_bytes(path, source=source).decode()
    after = source.stat()
    _require(
        (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
        == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns),
        "evidence changed while being read",
    )
    return data


def _field(text: str, label: str) -> str:
    values = round_close._visible_fields(text, label)
    _require(len(values) == 1, "one exact " + label + " is required")
    value = values[0].strip()
    return value[1:-1] if re.fullmatch(r"`[^`]+`", value) else value


@lru_cache(maxsize=256)
def _blob(root: Path, commit: str, path: str) -> str:
    _require(
        not Path(path).is_absolute() and ".." not in Path(path).parts,
        "repository-relative source required",
    )
    path = _physical(root, commit, path)
    result = subprocess.run(
        ["git", "-C", str(root), "show", f"{commit}:{path}"],
        capture_output=True,
        check=True,
    )
    return result.stdout.decode()


@lru_cache(maxsize=256)
def _physical(root: Path, commit: str, path: str) -> str:
    identity = round_close.canonical_ref(path)
    choices = {path, identity}
    if identity.startswith(("docs/audits/", "docs/impl-guides/")):
        choices.add(identity.replace("docs/", "docs/plumbrule/", 1))
    present = []
    for candidate in choices:
        entry = round_close.git(
            root, "outcome recovery/source", "ls-tree", commit, "--", candidate
        )
        if entry:
            _require(
                entry.split()[0] in {"100644", "100755"},
                "source must be a regular Git blob",
            )
            present.append(candidate)
    _require(
        len(present) == 1, "source has missing or ambiguous physical identity: " + path
    )
    return present[0]


@lru_cache(maxsize=256)
def _first_commit(root: Path, commit: str, path: str) -> str:
    """Only immutable Git object reads are cached; live native/consent reads never are."""
    return round_close._adding_commit(root, commit, _physical(root, commit, path))


def _rows(text: str, heading: str, prefix: str) -> list[list[str]]:
    _, _, rows = round_close._register_rows(
        report_preflight._section(report_preflight._visible(text), heading),
        prefix,
        step="outcome recovery",
    )
    return [row for _, row in rows]


EXCLUDED_HEADING = "## Excluded from measurement"


def _excluded_rows(text: str) -> list[list[str]]:
    """An absent section means none; a present one is read as an ordinary table."""
    if EXCLUDED_HEADING not in report_preflight._visible(text):
        return []
    return _rows(text, EXCLUDED_HEADING, "| Finding |")


def _admission(root: Path, path: str, text: str) -> dict[str, Any]:
    payload, errors = report_preflight.admission_payload(text)
    _require(payload is not None and not errors, "protected original admission missing")
    assert payload is not None
    errors = runtime.validate_record_bytes(
        payload,
        root=root,
        committed=CommittedReport(path=path, data=text.encode()),
    )
    _require(not errors, "invalid protected admission: " + "; ".join(errors))
    return dict(_json(payload))


def _native_rows(path: str) -> list[dict[str, Any]]:
    data = _read(Path(path))
    values = (
        _json(data)
        if data.lstrip().startswith("[")
        else [_json(line) for line in data.splitlines() if line.strip()]
    )
    _require(
        isinstance(values, list) and all(isinstance(row, dict) for row in values),
        "native rows malformed",
    )
    return values


def _tool_event(path: str, owner: str, call_id: str, tool: str) -> dict[str, Any]:
    rows = _native_rows(path)
    _require(codex_native.meta(rows)["id"] == owner, "native tool owner differs")
    found = [
        row
        for row in rows
        if row.get("type") == "event_msg"
        and row.get("payload", {}).get("type") == "item_completed"
        and row["payload"].get("thread_id") == owner
        and row["payload"].get("item", {}).get("type") == "DynamicToolCall"
        and row["payload"]["item"].get("id") == call_id
    ]
    _require(len(found) == 1, "one actual native completed tool call is required")
    return _validate_tool_event(found[0], owner, call_id, tool)


def _validate_tool_event(
    event: dict[str, Any], owner: str, call_id: str, tool: str
) -> dict[str, Any]:
    payload = event.get("payload", {})
    item = payload.get("item", {})
    _require(
        event.get("type") == "event_msg"
        and payload.get("type") == "item_completed"
        and payload.get("thread_id") == owner
        and item.get("type") == "DynamicToolCall"
        and item.get("id") == call_id,
        "native tool identity differs",
    )
    _require(
        runtime._instant(event.get("timestamp")) is not None,
        "native tool timestamp missing",
    )
    _require(
        item.get("tool") == tool
        and item.get("status") == "completed"
        and item.get("success") is True,
        "native tool return is unsuccessful or different",
    )
    return event


def _tool_return(event: dict[str, Any]) -> dict[str, Any]:
    parts = event["payload"]["item"].get("content_items")
    _require(
        isinstance(parts, list)
        and len(parts) == 1
        and isinstance(parts[0].get("text"), str),
        "native tool result is missing",
    )
    value = _json(parts[0]["text"])
    _require(isinstance(value, dict), "native tool result must be an object")
    return dict(value)


def _measurement_capture(
    native: str,
    owner: str,
    call_id: str,
    text: str,
    *,
    captured_event: dict[str, Any] | None = None,
) -> dict[str, Any]:
    event = (
        _tool_event(native, owner, call_id, "plumbrule_workspace")
        if captured_event is None
        else _validate_tool_event(captured_event, owner, call_id, "plumbrule_workspace")
    )
    returned = _tool_return(event)
    evidence = _json(text)
    _require(
        isinstance(evidence, dict)
        and evidence.get("schema") == "protected-measurement-v1",
        "measurement record missing",
    )
    _require(
        returned.get("sha256") == hashlib.sha256(text.encode()).hexdigest(),
        "native measurement digest differs",
    )
    arguments = event["payload"]["item"].get("arguments", {})
    _require(
        arguments.get("action") == "run-measurement"
        and arguments.get("command") == evidence.get("command"),
        "native measurement command differs",
    )
    _require(
        evidence.get("measurement_owner") == owner,
        "measurement belongs to another owner",
    )
    preview = returned.get("evidence")
    _require(isinstance(preview, dict), "native measurement body missing")
    expected_preview = dict(evidence)
    result = dict(evidence["measurement_result"])
    result.update(stdout=result["stdout"][:8000], stderr=result["stderr"][:8000])
    expected_preview["measurement_result"] = result
    _require(preview in (evidence, expected_preview), "native measurement body differs")
    _require(
        returned.get("measurement_valid") == evidence.get("measurement_valid"),
        "native measurement validity differs",
    )
    return {
        "native": native,
        "owner": owner,
        "call_id": call_id,
        "event": event,
        "text": text,
    }


def _valid_measurement(evidence: dict[str, Any]) -> bool:
    result, integrity, closeout = (
        evidence.get("measurement_result", {}),
        evidence.get("snapshot_integrity", {}),
        evidence.get("owner_closeout", {}),
    )
    native, command = evidence.get("native_command"), evidence.get("command")
    return (
        evidence.get("measurement_valid") is True
        and isinstance(native, list)
        and bool(native)
        and all(isinstance(part, str) for part in native)
        and isinstance(command, list)
        and bool(command)
        and native[-len(command) :] == command
        and type(evidence.get("child_start_count")) is int
        and evidence["child_start_count"] == 1
        and evidence.get("source_unchanged") is True
        and not evidence.get("errors")
        and type(result.get("returncode")) is int
        and result["returncode"] >= 0
        and all(
            result.get(key) is False
            for key in ("timed_out", "interrupted", "output_limit_exceeded")
        )
        and result.get("primary_error") is None
        and result.get("cleanup_errors") == []
        and integrity.get("unchanged") is True
        and integrity.get("head") == evidence.get("expected_base")
        and integrity.get("tracked_changes") == []
        and closeout.get("clean") is True
        and all(
            closeout.get(key) is True
            for key in (
                "lease_absent",
                "registration_absent",
                "path_absent",
                "resource_path_absent",
            )
        )
    )


def _authorization(spec: dict[str, Any], *, until: str | None = None) -> dict[str, Any]:
    rows = _native_rows(spec["native"])
    session = codex_native.meta(rows)
    found = [
        i
        for i, row in enumerate(rows)
        if row.get("type") == "response_item"
        and row.get("payload", {}).get("type") == "message"
        and row.get("payload", {}).get("id") == spec["message_id"]
    ]
    _require(len(found) == 1, "one actual native consent message required")
    position = found[0]
    message = rows[position]
    _require(
        message["payload"].get("role") == "user"
        and runtime._instant(message.get("timestamp")) is not None,
        "consent is not a timestamped native user message",
    )
    for part in message["payload"].get("content", []):
        _require(
            part.get("type") == "input_text" and isinstance(part.get("text"), str),
            "consent must retain exact native text",
        )
    _require(bool(message["payload"].get("content")), "empty consent")
    preceding = []
    for row in reversed(rows[:position]):
        if row.get("type") != "response_item":
            continue
        role = row.get("payload", {}).get("role")
        if role == "user":
            break
        if role == "assistant":
            preceding.append(row)
    later = [
        row
        for row in rows[position + 1 :]
        if row.get("type") == "response_item"
        and row.get("payload", {}).get("type") == "message"
        and row.get("payload", {}).get("role") == "user"
    ]
    activity = [
        row
        for row in rows[position + 1 :]
        if (
            row.get("type") == "response_item"
            and row.get("payload", {}).get("type") != "message"
        )
        or (
            row.get("type") == "event_msg"
            and row.get("payload", {}).get("type") == "item_completed"
            and row["payload"].get("item", {}).get("type") == "DynamicToolCall"
        )
    ]
    if until is not None:
        cutoff = runtime._instant(until)
        _require(cutoff is not None, "consent cutoff is invalid")
        assert cutoff is not None
        _require(
            all(
                runtime._instant(row.get("timestamp")) is not None
                for row in later + activity
            ),
            "native operator activity lacks time",
        )
        later = [
            row
            for row in later
            if (stamp := runtime._instant(row["timestamp"])) is not None
            and stamp <= cutoff
        ]
        activity = [
            row
            for row in activity
            if (stamp := runtime._instant(row["timestamp"])) is not None
            and stamp <= cutoff
        ]
    manifest = []
    for row in activity:
        payload = row.get("payload", {})
        item = payload.get("item", payload)
        manifest.append(
            {
                "index": rows.index(row),
                "sha256": _digest(row),
                "timestamp": row.get("timestamp"),
                "type": item.get("type"),
                "tool": item.get("tool", item.get("name")),
                "call_id": item.get("call_id", item.get("id")),
            }
        )
    return {
        "native": spec["native"],
        "session": session["id"],
        "message_id": spec["message_id"],
        "message": message,
        "preceding_assistant": list(reversed(preceding)),
        "subsequent_user_messages": later,
        "subsequent_tool_activity": manifest,
    }


def _unused_permission(
    spec: dict[str, Any],
    failure: dict[str, Any],
    authorization: dict[str, Any],
    *,
    check_native_rollout: bool = True,
) -> None:
    failed_at = runtime._instant(failure["event"].get("timestamp"))
    consent_at = runtime._instant(authorization["message"].get("timestamp"))
    _require(
        failed_at is not None and consent_at is not None and failed_at < consent_at,
        "consent predates the failed reading and cannot authorize recovery",
    )
    if not check_native_rollout:
        return
    native_rows = _native_rows(authorization["native"])
    for entry in authorization["subsequent_tool_activity"]:
        row = native_rows[entry["index"]]
        _require(_digest(row) == entry["sha256"], "native activity changed")
        item = row.get("payload", {}).get("item", row.get("payload", {}))
        arguments = item.get("arguments", {})
        if isinstance(arguments, str):
            try:
                arguments = _json(arguments)
            except (ValueError, TypeError):
                arguments = {}
        _require(
            not (
                isinstance(arguments, dict)
                and arguments.get("action") == "run-measurement"
                and arguments.get("command") == spec["command"]
            ),
            "native permission already contains this measurement",
        )
        if item.get("tool") == "plumbrule_workspace":
            returned = _tool_return(row)
            evidence = returned.get("evidence", {})
            _require(
                not (
                    isinstance(evidence, dict)
                    and evidence.get("source") == spec.get("root")
                    and evidence.get("command") == spec["command"]
                ),
                "native permission was already consumed",
            )


def _same_operator_input(prepared: dict[str, Any], current: dict[str, Any]) -> None:
    _require(
        {
            key: value
            for key, value in prepared.items()
            if key != "subsequent_tool_activity"
        }
        == {
            key: value
            for key, value in current.items()
            if key != "subsequent_tool_activity"
        },
        "original failure or operator input changed",
    )
    previous = prepared["subsequent_tool_activity"]
    _require(
        current["subsequent_tool_activity"][: len(previous)] == previous,
        "native preparation activity changed",
    )


def _repair(repair: dict[str, Any], *, live: bool) -> None:
    root, commit = Path(repair["root"]).resolve(), repair["commit"]
    _require(re.fullmatch(r"[0-9a-f]{40}", commit), "repair requires a pinned commit")
    changed = set(
        round_close.git(
            root,
            "outcome recovery/repair",
            "diff-tree",
            "--no-commit-id",
            "--name-only",
            "-r",
            commit,
        ).splitlines()
    )
    _require(
        isinstance(repair.get("files"), dict) and bool(repair["files"]),
        "repair files missing",
    )
    _require(
        set(repair["files"]) <= changed,
        "repair commit did not change the claimed infrastructure",
    )
    for path, digest in repair["files"].items():
        text = _blob(root, commit, path)
        _require(
            hashlib.sha256(text.encode()).hexdigest() == digest,
            "repair commit proof differs",
        )
        if live:
            _require(
                (root / path).read_text() == text,
                "selected infrastructure differs from repair",
            )


def _source_subject(root: Path, spec: dict[str, Any], *, live: bool) -> dict[str, Any]:
    """Pure structural/Git eligibility. Never invokes the lifecycle graph or resume."""
    commit, source, closing = (
        spec["expected_base"],
        spec["source_report"],
        spec["verification"],
    )
    original = _blob(root, commit, source)
    added_source = _first_commit(root, commit, source)
    _require(
        _blob(root, added_source, source) == original,
        "original outcome changed after publication",
    )
    _require(
        _field(original, "Mode") == "closing"
        and round_close.canonical_ref(_field(original, "Closing report"))
        == round_close.canonical_ref(closing),
        "original effect closing provenance differs",
    )
    original_admission = _admission(root, source, original)
    guard = report_preflight._guard()
    artifact, _ = guard._artifact_from_text(source, original)
    _require(
        not artifact.errors and bool(artifact.findings),
        "original effect findings malformed",
    )
    findings = _rows(original, "## Findings", "| ID |")
    refs = tuple(round_close.canonical_ref(f"{source}#{row[0]}") for row in findings)
    _require(
        all(
            len(row) >= 7
            and row[1].strip("` ") == "not read"
            and row[0].startswith("EFF-")
            for row in findings
        ),
        "recovery requires one entire unmixed not-read batch",
    )
    _require(
        set(refs)
        == {round_close.canonical_ref(ref) for ref in spec["effect_refs"]}
        == {round_close.canonical_ref(f"{source}#{ref}") for ref in artifact.findings}
        and len(refs) == len(spec["effect_refs"]),
        "recovery scope is not the exact original batch",
    )
    verification = _blob(root, commit, closing)
    added_verification = _first_commit(root, commit, closing)
    _require(
        _blob(root, added_verification, closing) == verification,
        "clean verification changed after publication",
    )
    verified, _ = guard._artifact_from_text(closing, verification)
    admission = _admission(root, closing, verification)
    _require(
        not verified.errors
        and verified.verifications
        and all(value == "verified" for value in verified.verifications.values()),
        "original conformance is not clean",
    )
    round_close._verification_global_checks(
        round_close._phase_contract(), verification
    ).require_complete()
    cards = {round_close.canonical_ref(row[4].strip("` ")) for row in findings}
    _require(
        cards <= verified.verifications.keys(),
        "original effect cards lack clean conformance",
    )
    goal = _field(verification, "Goal doc")
    goal_text = _blob(root, commit, goal)
    roots = re.findall(r"`([^`]+\.md)`", _field(goal_text, "Source reports"))
    if not roots:
        roots = [
            piece.strip("` ")
            for piece in _field(goal_text, "Source reports").split(",")
        ]
    goal_roots = {round_close.canonical_ref(r) for r in roots}
    outcomes = spec["outcomes"]
    _require(
        len(outcomes) == len(roots) and len(set(outcomes)) == len(outcomes),
        "every original root outcome is required once",
    )
    _require(
        round_close.canonical_ref(spec["guide"])
        == round_close.canonical_ref(_field(goal_text, "First guide")),
        "recovery guide is not the Goal's First guide",
    )
    guide_artifact, _ = guard._artifact_from_text(
        spec["guide"], _blob(root, commit, spec["guide"])
    )
    _require(not guide_artifact.errors, "recovery guide is malformed")
    selected_refs = {
        round_close.canonical_ref(ref)
        for card in guide_artifact.cards
        for ref in card.sources
    }
    _require(
        {ref.rpartition("#")[0] for ref in selected_refs} == goal_roots,
        "guide card sources do not match the Goal's Source reports",
    )
    owners = {admission["direct_launch_receipt"]["no_history_run_id"]}
    first_effect = None
    inventory = {goal, closing, spec["guide"], source, *roots, *outcomes}
    for immutable in inventory:
        first = _first_commit(root, commit, immutable)
        _require(
            _blob(root, first, immutable) == _blob(root, commit, immutable),
            "source lifecycle artifact changed after publication: " + immutable,
        )
    previous = None
    original_root_refs: set[str] = set()
    for path, root_source in zip(outcomes, roots, strict=True):
        text = _blob(root, commit, path)
        _require(
            _field(text, "Mode") == "closing"
            and round_close.canonical_ref(_field(text, "Source report"))
            == round_close.canonical_ref(root_source)
            and round_close.canonical_ref(_field(text, "Closing report"))
            == round_close.canonical_ref(closing),
            "original root outcomes are missing or out of order",
        )
        record = _admission(root, path, text)
        owner = record["direct_launch_receipt"]["no_history_run_id"]
        _require(owner not in owners, "original outcomes reuse an owner")
        owners.add(owner)
        added = _first_commit(root, commit, path)
        _require(
            previous is None
            or (added != previous and round_close._is_ancestor(root, previous, added)),
            "original outcome publication order differs",
        )
        previous = added
        outcome, _ = guard._artifact_from_text(path, text)
        original_root, _ = guard._artifact_from_text(
            root_source, _blob(root, commit, root_source)
        )
        root_canonical = round_close.canonical_ref(root_source)
        root_findings = {
            round_close.canonical_ref(f"{root_source}#{ref}")
            for ref in original_root.findings
        }
        root_selected = {
            ref for ref in selected_refs if ref.rpartition("#")[0] == root_canonical
        }
        original_root_refs.update(root_selected)
        measured = _rows(text, "## Measurements", "| Finding |")
        measured_refs = [
            round_close.canonical_ref(row[0].strip("` ")) for row in measured
        ]
        _require(
            len(measured_refs) == len(set(measured_refs)),
            "root outcome measurements contain a duplicate finding",
        )
        _require(
            set(measured_refs) == root_selected,
            "root outcome measurements are incomplete",
        )
        all_excluded = _excluded_rows(text)
        excluded_here = [
            row
            for row in all_excluded
            if round_close.canonical_ref(row[0].strip("` ")).rpartition("#")[0]
            == root_canonical
        ]
        excluded_refs = [
            round_close.canonical_ref(row[0].strip("` ")) for row in excluded_here
        ]
        _require(
            len(excluded_refs) == len(set(excluded_refs))
            and set(excluded_refs) <= root_findings
            and set(excluded_refs) == (root_findings - root_selected)
            and all(
                len(row) >= 3 and row[1].strip() and row[2].strip()
                for row in excluded_here
            )
            and all(
                round_close.canonical_ref(row[0].strip("` ")).rpartition("#")[0]
                in goal_roots
                for row in all_excluded
            ),
            "root outcome excluded-from-measurement rows do not name exactly the "
            "unselected findings",
        )
        if outcome.findings and first_effect is None:
            first_effect = path
    _require(
        round_close.canonical_ref(first_effect or "")
        == round_close.canonical_ref(source),
        "recovery is not the first queued effect batch",
    )
    verified_cards = {
        round_close.canonical_ref(card) for card in verified.verifications
    }
    covered_roots = {
        round_close.canonical_ref(ref)
        for card in guide_artifact.cards
        if round_close.canonical_ref(card.key) in verified_cards
        for ref in card.sources
    }
    _require(
        original_root_refs <= covered_roots,
        "original root findings lack clean verified card coverage",
    )
    # Product inputs include tests, configuration and documentation. Only named
    # lifecycle records and directly cited provenance can change after conformance.
    measured_commit = admission["direct_launch_receipt"]["expected_base"]
    cited = set(
        re.findall(r"`(docs/(?:plumbrule/)?cycle-state/evidence/[^`]+)`", original)
    )
    changed = round_close.git(
        root, "outcome recovery/product", "diff", "--name-only", measured_commit, commit
    ).splitlines()
    _require(
        all(
            "#" in card
            and round_close.canonical_ref(card.partition("#")[0])
            == round_close.canonical_ref(spec["guide"])
            for card in cards
        ),
        "queued effect card belongs to another guide",
    )
    sections = round_evidence.card_sections(_blob(root, commit, spec["guide"]))
    protected_scope = {
        path
        for card in cards
        for path in round_evidence.card_scope_paths(
            sections.get(card.partition("#")[2] or card, "")
        )
    }
    _require(protected_scope, "queued effect card has no exact product scope")
    named_provenance = spec.get("provenance_changes", [])
    _require(
        isinstance(named_provenance, list)
        and len(set(named_provenance)) == len(named_provenance),
        "provenance paths must be unique",
    )
    _require(
        set(named_provenance) <= set(changed),
        "claimed provenance is not a changed path",
    )
    provenance_diffs = {}
    for path in changed:
        _require(
            not any(
                path == item
                or path.startswith(item.rstrip("/") + "/")
                or fnmatch.fnmatchcase(path, item)
                for item in protected_scope
            ),
            "queued effect product scope changed: " + path,
        )
        if path in named_provenance:
            _require(
                path == "CLAUDE.md"
                or re.fullmatch(
                    r"docs/(?:plumbrule/)?(?:context/[^/]+\.md|handover/[^/]+\.md|cycle-state/(?:evidence/.+|[^/]+-(?:ledger|stages)-[^/]+\.md))",
                    path,
                ),
                "provenance exception is outside bounded metadata paths: " + path,
            )
            diff = subprocess.run(
                [
                    "git",
                    "-C",
                    str(root),
                    "diff",
                    "--no-ext-diff",
                    "--no-textconv",
                    "--full-index",
                    measured_commit,
                    commit,
                    "--",
                    path,
                ],
                capture_output=True,
                check=True,
            ).stdout
            provenance_diffs[path] = {
                "base": measured_commit,
                "head": commit,
                "path": path,
                "sha256": hashlib.sha256(diff).hexdigest(),
                "bytes": len(diff),
            }
            continue
        if path in cited or path == spec["ledger"]:
            continue
        text = _blob(root, commit, path)
        parsed, _ = guard._artifact_from_text(path, text)
        lifecycle = (
            path.endswith(".md")
            and not parsed.errors
            and (
                parsed.findings
                or parsed.cards
                or parsed.results
                or parsed.verifications
                or path in inventory
            )
        )
        _require(lifecycle, "product input changed since clean conformance: " + path)
    if "provenance_diffs" in spec:
        _require(
            spec["provenance_diffs"] == provenance_diffs,
            "bound provenance changes differ",
        )
    for path in round_close.git(
        root, "outcome recovery/plans", "ls-tree", "-r", "--name-only", commit
    ).splitlines():
        if not path.endswith(".md") or path in inventory:
            continue
        candidate_text = _blob(root, commit, path)
        modes = round_close._visible_fields(candidate_text, "Mode")
        if len(modes) == 1 and modes[0].strip("` ") == MODE:
            _require(
                round_close.canonical_ref(_field(candidate_text, "Source report"))
                != round_close.canonical_ref(source),
                "effect batch already has a published recovery",
            )
        candidate, _ = guard._artifact_from_text(path, candidate_text)
        _require(
            not any(set(card.sources) & set(refs) for card in candidate.cards),
            "effect already has ordinary implementation work",
        )
    effects = _rows(original, "## Expected effects", "| Finding |")
    readings = {
        round_close.canonical_ref(row[0].strip("` ")): row[1:4] for row in effects
    }
    _require(set(readings) == set(refs), "original effect readers are incomplete")
    _require(
        not Path(spec["repair"]["root"]).resolve().is_relative_to(root.resolve()),
        "repair must be external to product",
    )
    _repair(spec["repair"], live=live)
    return {
        "refs": refs,
        "readings": readings,
        "owners": sorted(owners),
        "inventory": sorted(
            {_physical(root, commit, path) for path in {*inventory, spec["ledger"]}}
        ),
        "original_admission": original_admission,
        "closing_admission": admission,
        "goal": goal,
        "provenance_diffs": provenance_diffs,
    }


def _native_rollout_present(path: str) -> bool:
    source = codex_native.rollout_source(Path(path))
    try:
        source.lstat()
    except FileNotFoundError:
        return False
    return True


def _retained_admission(
    metadata: dict[str, Any],
    context: Path,
    admission: dict[str, Any],
    *,
    check_native_rollout: bool = True,
) -> None:
    from tools import codex_thread

    calls = round_evidence.read_calls(
        Path(metadata["calls"]),
        retained_toolkit=Path(metadata["protected_dispatch"]["toolkit_root"]),
    )
    _require(len(calls) == 1, "one original retained invocation required")
    argv = calls[0].get("argv", [])
    _require(
        isinstance(argv, list)
        and argv.count("--log") == 1
        and argv.index("--log") + 1 < len(argv),
        "retained native transport path missing",
    )
    log = Path(argv[argv.index("--log") + 1])
    _require(
        log.is_absolute() and log.is_file() and not log.is_symlink(),
        "original native transport unavailable",
    )
    codex_thread._retained_verification_call(metadata, context, log)
    request = metadata["protected_dispatch"]
    wrapper = _json(_read(Path(metadata["record"])))
    if not check_native_rollout:
        return
    owner = runtime.ADAPTERS["codex"].read_verifier(Path(metadata["record"]))
    identity = owner["no_history_run_id"]
    events = [
        row
        for row in _native_rows(wrapper["path"])
        if row.get("type") == "event_msg"
        and row.get("payload", {}).get("type") == "item_completed"
        and row["payload"].get("item", {}).get("tool") == "plumbrule_admission"
    ]
    _require(len(events) == 1, "one native protected admission required")
    event = _tool_event(
        wrapper["path"],
        identity,
        events[0]["payload"]["item"]["id"],
        "plumbrule_admission",
    )
    returned = _tool_return(event)
    _require(returned.get("record") == admission, "native admission return differs")
    state = returned.get("state", {})
    collections = [
        _json(_read(Path(path))) for path in request["envelope"]["collections"]
    ]
    writers = round_evidence.collection_reaches(
        Path(request["root"]),
        round_evidence.merge_collections(collections),
        request["expected_base"],
    )
    _require(
        state.get("writers") == writers
        and state.get("expected_base") == request["expected_base"]
        and state.get("execution_owner") == state.get("verdict_owner") == identity,
        "native current writer admission differs",
    )
    rebuilt = _json(
        runtime.produce_record(
            "codex",
            Path(metadata["record"]),
            state,
            dispatch_calls_path=Path(metadata["calls"]),
            retained_toolkit=Path(metadata["protected_dispatch"]["toolkit_root"]),
        )
    )
    directory = Path(request["envelope"]["protected_execution"]["evidence_directory"])
    _require(
        rebuilt == admission == _json(_read(directory / "admission.json")),
        "retained protected admission differs",
    )


def _original_failure(
    root: Path,
    spec: dict[str, Any],
    subject: dict[str, Any],
    *,
    committed: bool = False,
    recorded_capture: dict[str, Any] | None = None,
) -> dict[str, Any]:
    original = spec["original"]
    metadata = _json(_read(Path(original["context"])))
    admission = subject["original_admission"]
    _retained_admission(
        metadata,
        Path(original["context"]),
        admission,
        check_native_rollout=recorded_capture is None,
    )
    owner = admission["direct_launch_receipt"]["no_history_run_id"]
    request = metadata["protected_dispatch"]
    expected_root = Path(spec["root"]).resolve() if committed else root.resolve()
    _require(
        request["expected_base"] == admission["direct_launch_receipt"]["expected_base"]
        and Path(request["root"]).resolve() == expected_root
        and metadata["execution_runtime"] == "codex",
        "original launch provenance differs",
    )
    wrapper = _json(_read(Path(metadata["record"])))
    _require(
        admission.get("schema") == runtime.BOUND_SCHEMA
        and wrapper["path"] == original["native"],
        "original bound admission differs",
    )
    measurement = _blob(root, spec["expected_base"], original["measurement"])
    capture = _measurement_capture(
        original["native"],
        owner,
        original["call_id"],
        measurement,
        captured_event=(recorded_capture or {}).get("event"),
    )
    record = _json(measurement)
    _require(
        record.get("measurement_valid") is False and not _valid_measurement(record),
        "original reading was not an unavailable protected measurement",
    )
    _require(
        record.get("expected_base") == request["expected_base"]
        and record.get("source") == str(expected_root)
        and record.get("command") == spec["command"],
        "original measurement subject differs",
    )
    _require(
        hashlib.sha256(measurement.encode()).hexdigest()
        in _blob(root, spec["expected_base"], spec["source_report"]),
        "original report does not bind failed measurement",
    )
    directory = Path(request["envelope"]["protected_execution"]["evidence_directory"])
    _require(
        directory.is_absolute() and directory.is_dir() and not directory.is_symlink(),
        "original admission evidence directory unavailable",
    )
    _require(
        _json(_read(directory / "admission.json")) == admission,
        "original native admission evidence differs",
    )
    failure = {**capture, "evidence_directory": str(directory.resolve())}
    _require(
        recorded_capture is None or failure == recorded_capture,
        "original failure capture differs",
    )
    return failure


def _claim_path(
    spec: dict[str, Any], failure: dict[str, Any], authorization: dict[str, Any]
) -> Path:
    identity = {
        "source": round_close.canonical_ref(spec["source_report"]),
        "effects": sorted(
            round_close.canonical_ref(ref) for ref in spec["effect_refs"]
        ),
        "session": authorization["session"],
        "message_id": authorization["message_id"],
    }
    return Path(failure["evidence_directory"]) / (
        "outcome-recovery-" + _digest(identity) + ".json"
    )


def instruction(spec: dict[str, Any]) -> str:
    return (
        "Independently remeasure only the exact queued not-read effect batch. Read every bound original, "
        "the failed native measurement, external infrastructure repair and exact native operator input with "
        "all subsequent user messages and native tool activity, including linked child evidence. The permission must be unconsumed; independently adjudicate permission_unused, and refuse missing relevant child evidence. The provenance_diffs manifest binds every complete diff by base/head/path/sha256/bytes. Read each full diff on demand in bounded batches using git -C ROOT diff --no-ext-diff --no-textconv --full-index BASE HEAD -- PATH; hashes are evidence bindings, not semantic summaries. Confirm every change concerns only toolkit, lifecycle or delivery context and makes no product change. Preserve the original observable, Read how and product scope. "
        "If and only if that evidence authorizes this one further reading, the repair addresses the infrastructure "
        "failure and no product work is needed, call plumbrule_recovery_authorize with your own reason and authority_sha256="
        + _digest(spec["authorized_capture"])
        + ". If the tool returns review-required, inspect its fresh complete native activity manifest and original records before adjudicating again with its returned digest. "
        "Then call plumbrule_workspace run-measurement exactly once with the bound original command. "
        "Read its complete saved output; invalid measurement or unproven closeout cannot achieve an effect. "
        "Do not implement, create a guide/card/attempt, delegate, amend source reports or issue a terminal verdict. "
        "Return JSON with schema outcome-measurement-recovery-result-v1 and rows covering every effect, each "
        "with ref, classification (achieved/off-target/unavailable), value_now and assessment. "
        "Use only your fresh reading. Subject: " + round_close.canonical_json(spec)
    )


def _replay_admission(spec: dict[str, Any]) -> dict[str, str]:
    """Native broker output proves this producer applied the ordinary replay gate."""
    return {
        "schema": "outcome-recovery-replay-admission-v1",
        "subject_sha256": _digest(spec),
        "outcome_accounting_sha256": _digest(spec["outcome_accounting"]),
    }


def _replay_eligibility(root: Path, spec: dict[str, Any]) -> None:
    """The ordinary public replay owns eligibility, including every stop and delta."""
    _require(
        round_evidence._clean_head(root) == spec["expected_base"],
        "live source differs from recovery measurement base",
    )
    machine, _ = round_close.resume_machine(
        root=root,
        guide=spec["guide"],
        verification=spec["verification"],
        ledger=root / spec["ledger"],
        outcomes=spec["outcomes"],
        outcome_accounting=spec["outcome_accounting"],
    )
    _require(
        machine.terminal_reason is None
        and machine.phase.value == "effect plan"
        and machine.outcomes is not None
        and machine.outcomes.effect_pending
        and not machine.outcomes.root_pending,
        "public replay does not admit recovery: all roots must complete and no stop may have fired",
    )
    assert machine.outcomes is not None
    batch = machine.outcomes.effect_pending[0]
    _require(
        round_close.canonical_ref(batch.source_report)
        == round_close.canonical_ref(spec["source_report"])
        and set(batch.refs)
        == {round_close.canonical_ref(ref) for ref in spec["effect_refs"]},
        "not the full first queued effect batch",
    )


def validate_context(metadata: dict[str, Any], *, until: str | None = None) -> None:
    spec, request = (
        metadata["outcome_measurement_recovery"],
        metadata["protected_dispatch"],
    )
    _require(
        spec.get("schema") == SCHEMA and "terminal_owner" not in metadata,
        "unsupported recovery context",
    )
    root = Path(request["root"]).resolve()
    _replay_eligibility(root, spec)
    subject = _source_subject(root, spec, live=True)
    failure = _original_failure(root, spec, subject)
    authorization = _authorization(spec["authorization"], until=until)
    _unused_permission(spec, failure, authorization)
    _require(
        failure == spec["failed_capture"],
        "original failure or operator input changed",
    )
    _same_operator_input(spec["authorized_capture"], authorization)
    _require(
        request["expected_base"] == spec["expected_base"]
        and request["source_paths"] == subject["inventory"]
        and request["instruction"] == instruction(spec)
        and request["envelope"].get("outcome_measurement_recovery") == spec,
        "protected recovery dispatch differs",
    )


def prepare(
    *,
    root: Path,
    guide: str,
    verification: str,
    ledger: Path,
    outcomes: list[str],
    outcome_accounting: dict[str, Any],
    original_outcome: str,
    effect_refs: list[str],
    original_context: str,
    original_measurement: dict[str, str],
    repair: dict[str, Any],
    authorization: dict[str, str],
    collections: list[str],
    output: str,
    directory: Path,
    orchestrator_owner: str,
    provenance_changes: list[str] | None = None,
) -> dict[str, Any]:
    root, directory = root.resolve(), directory.resolve()
    from tools.protected_workspace import assert_external_paths

    assert_external_paths(root, {"recovery": directory})
    _require(directory.is_dir(), "existing external output directory required")
    spec: dict[str, Any] = {
        "schema": SCHEMA,
        "root": str(root),
        "expected_base": round_evidence._clean_head(root),
        "guide": guide,
        "verification": verification,
        "ledger": ledger.resolve().relative_to(root).as_posix(),
        "outcomes": outcomes,
        "outcome_accounting": _json(round_close.canonical_json(outcome_accounting)),
        "source_report": original_outcome,
        "effect_refs": [round_close.canonical_ref(ref) for ref in effect_refs],
        "provenance_changes": provenance_changes or [],
        "original": {"context": original_context, **original_measurement},
        "repair": repair,
        "authorization": authorization,
        "output": output,
        "orchestrator_owner": orchestrator_owner,
    }
    _replay_eligibility(root, spec)
    old = _json(_blob(root, spec["expected_base"], original_measurement["measurement"]))
    spec["command"] = old["command"]
    subject = _source_subject(root, spec, live=True)
    spec["provenance_diffs"] = subject["provenance_diffs"]
    spec["failed_capture"] = _original_failure(root, spec, subject)
    spec["authorized_capture"] = _authorization(authorization)
    _unused_permission(spec, spec["failed_capture"], spec["authorized_capture"])
    _require(
        not _claim_path(
            spec, spec["failed_capture"], spec["authorized_capture"]
        ).exists(),
        "permission already reserved or consumed",
    )
    round_evidence.admitted_probe(
        root, [_json(_read(Path(path))) for path in collections], spec["expected_base"]
    )
    metadata = {
        "task_class": "verification",
        "execution_runtime": "codex",
        "orchestrator_runtime": "codex",
        "record": str(directory / "native.json"),
        "calls": str(directory / "calls.json"),
        "outcome_measurement_recovery": spec,
        "protected_dispatch": {
            "schema": context_packet.PROTECTED_REQUEST_SCHEMA,
            "root": str(root),
            "toolkit_root": str(round_close.TOOLKIT_ROOT),
            "expected_base": spec["expected_base"],
            "source_paths": subject["inventory"],
            "instruction": instruction(spec),
            "envelope": {
                "collections": collections,
                "reasoning_tier": "high",
                "start_profile": "default",
                "outcome_measurement_recovery": spec,
            },
        },
    }
    validate_context(metadata)
    return metadata


class RecoveryPolicy:
    """Native owner adjudicates semantics before the one exact command is admitted."""

    def __init__(self, metadata: dict[str, Any]) -> None:
        self.metadata = metadata
        self.spec = metadata["outcome_measurement_recovery"]
        self.authorization: dict[str, Any] | None = None

    def authorize(
        self, owner: str, native: Path, arguments: dict[str, Any], call_id: str
    ) -> dict[str, Any]:
        validate_context(self.metadata)
        _require(
            set(arguments)
            == {
                "consent_in_scope",
                "permission_unused",
                "authority_sha256",
                "repair_relevant",
                "no_product_work",
                "reason",
            }
            and all(
                arguments[key] is True
                for key in (
                    "consent_in_scope",
                    "permission_unused",
                    "repair_relevant",
                    "no_product_work",
                )
            )
            and isinstance(arguments["reason"], str)
            and bool(arguments["reason"].strip()),
            "independent permission/repair adjudication required",
        )
        subject = _source_subject(
            Path(self.metadata["protected_dispatch"]["root"]), self.spec, live=True
        )
        _require(
            owner not in {*subject["owners"], self.spec["orchestrator_owner"]},
            "reused or self-issued recovery owner",
        )
        authorization = _authorization(self.spec["authorization"])
        if arguments.get("authority_sha256") != _digest(authorization):
            return {
                "state": "review-required",
                "authority_capture": authorization,
                "authority_sha256": _digest(authorization),
            }
        claim = {
            "schema": SCHEMA,
            "subject_sha256": _digest(self.spec),
            "owner": owner,
            "native": str(native),
            "call_id": call_id,
            "adjudication": arguments,
            "authority_capture": authorization,
            "replay_admission": _replay_admission(self.spec),
        }
        path = _claim_path(
            self.spec, self.spec["failed_capture"], self.spec["authorized_capture"]
        )
        round_close._write_exclusive(
            path, round_close.canonical_json(claim), step="outcome recovery/permission"
        )
        self.authorization = {"path": str(path), "claim": claim}
        return self.authorization

    def before_measurement(self, owner: str, arguments: dict[str, Any]) -> None:
        _require(
            self.authorization is not None,
            "fresh native authorization required before measurement",
        )
        assert self.authorization is not None
        validate_context(self.metadata)
        claim = self.authorization["claim"]
        _require(
            _authorization(self.spec["authorization"]) == claim["authority_capture"],
            "native operator activity changed after authorization",
        )
        native = _tool_event(claim["native"], owner, claim["call_id"], AUTHORIZE_TOOL)
        _require(
            native["payload"]["item"].get("arguments") == claim["adjudication"]
            and _tool_return(native) == self.authorization,
            "native authorization return differs",
        )
        _require(
            arguments
            == self.spec["failed_capture"]["event"]["payload"]["item"]["arguments"],
            "only the exact authorized reading is admitted",
        )
        spent = Path(self.authorization["path"]).with_suffix(".consumed.json")
        round_close._write_exclusive(
            spent,
            round_close.canonical_json(
                {"claim": _digest(claim), "owner": owner, "arguments": arguments}
            ),
            step="outcome recovery/consume",
        )


AUTHORIZE_SCHEMA = {
    "type": "function",
    "name": AUTHORIZE_TOOL,
    "description": "Independently authorize the bound one-use recovery reading after reviewing native consent and infrastructure repair. This reserves its permission; it never closes an effect.",
    "inputSchema": {
        "type": "object",
        "properties": {
            "consent_in_scope": {"type": "boolean"},
            "permission_unused": {"type": "boolean"},
            "authority_sha256": {"type": "string"},
            "repair_relevant": {"type": "boolean"},
            "no_product_work": {"type": "boolean"},
            "reason": {"type": "string"},
        },
        "required": [
            "consent_in_scope",
            "permission_unused",
            "authority_sha256",
            "repair_relevant",
            "no_product_work",
            "reason",
        ],
        "additionalProperties": False,
    },
}


def launch(context: Path, *, timeout: float = 3600) -> int:
    from tools import codex_thread

    metadata = _json(_read(context.resolve()))
    validate_context(metadata)
    return codex_thread.main(
        [
            "--cd",
            metadata["protected_dispatch"]["root"],
            "--sandbox",
            "read-only",
            "--task-class",
            "verification",
            "--orchestrator-runtime",
            "codex",
            "--launch-context",
            str(context.resolve()),
            "--log",
            str(context.with_suffix(".log.jsonl").resolve()),
            "--timeout",
            str(timeout),
        ]
    )


def _completed(
    metadata: dict[str, Any],
    *,
    recorded_proof: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], dict[str, Any], str, str]:
    wrapper = _json(_read(Path(metadata["record"])))
    if recorded_proof is not None:
        owner = recorded_proof["admission"]["direct_launch_receipt"][
            "no_history_run_id"
        ]
        result = recorded_proof["result"]
        completed = recorded_proof["native_completion"]
        _require(
            wrapper.get("status") == "completed"
            and not wrapper.get("children")
            and wrapper.get("threadId") == owner
            and wrapper.get("path") == recorded_proof["measurement"]["native"]
            and isinstance(result, dict)
            and runtime._instant(completed) is not None,
            "recorded fresh native owner differs",
        )
        return {"no_history_run_id": owner}, result, completed, wrapper["path"]
    owner = runtime.ADAPTERS["codex"].read_verifier(Path(metadata["record"]))
    _require(
        wrapper.get("status") == "completed"
        and not wrapper.get("children")
        and wrapper.get("threadId") == owner["no_history_run_id"],
        "one completed fresh native owner required",
    )
    rows = _native_rows(wrapper["path"])
    ends = [
        row
        for row in rows
        if row.get("type") == "event_msg"
        and row.get("payload", {}).get("type") in {"task_complete", "turn_aborted"}
    ]
    starts = [
        row
        for row in rows
        if row.get("type") == "event_msg"
        and row.get("payload", {}).get("type") == "task_started"
    ]
    _require(len(starts) == 1, "one fresh native task required")
    _require(
        len(ends) == 1 and ends[0]["payload"]["type"] == "task_complete",
        "continued or aborted recovery owner",
    )
    result = _json(ends[0]["payload"]["last_agent_message"])
    return dict(owner), result, ends[0]["timestamp"], wrapper["path"]


def collect(context: Path) -> dict[str, Any]:
    from tools import codex_thread

    metadata = _json(_read(context.resolve()))
    owner, result, completed, native = _completed(metadata)
    validate_context(metadata, until=completed)
    codex_thread._retained_verification_call(
        metadata, context.resolve(), context.with_suffix(".log.jsonl").resolve()
    )
    spec, request = (
        metadata["outcome_measurement_recovery"],
        metadata["protected_dispatch"],
    )
    root = Path(request["root"])
    _require(
        round_evidence._clean_head(root) == spec["expected_base"],
        "source changed after recovery admission",
    )
    collections = [
        _json(_read(Path(path))) for path in request["envelope"]["collections"]
    ]
    state = round_evidence.admitted_state(
        root,
        collections,
        "codex",
        Path(metadata["record"]),
        owner["no_history_run_id"],
        owner["no_history_run_id"],
        "codex",
    )
    admission = _json(
        runtime.produce_record(
            "codex",
            Path(metadata["record"]),
            state,
            dispatch_calls_path=Path(metadata["calls"]),
            retained_toolkit=Path(request["toolkit_root"]),
        )
    )
    evidence_dir = Path(
        request["envelope"]["protected_execution"]["evidence_directory"]
    )
    _require(
        _json(_read(evidence_dir / "admission.json")) == admission,
        "native admission was not established before reading",
    )
    claim_path = _claim_path(spec, spec["failed_capture"], spec["authorized_capture"])
    claim = _json(_read(claim_path))
    auth_event = _tool_event(
        native, owner["no_history_run_id"], claim["call_id"], AUTHORIZE_TOOL
    )
    measurements = [
        row
        for row in _native_rows(native)
        if row.get("type") == "event_msg"
        and row.get("payload", {}).get("type") == "item_completed"
        and row["payload"].get("item", {}).get("tool") == "plumbrule_workspace"
        and row["payload"]["item"].get("arguments", {}).get("action")
        == "run-measurement"
    ]
    _require(len(measurements) == 1, "one native recovery measurement required")
    event = measurements[0]
    returned = _tool_return(event)
    capture = _measurement_capture(
        native,
        owner["no_history_run_id"],
        event["payload"]["item"]["id"],
        _read(Path(returned["path"])),
    )
    proof = {
        "schema": PROOF_SCHEMA,
        "subject": spec,
        "request": request,
        "admission": admission,
        "context": str(context.resolve()),
        "native_record": metadata["record"],
        "native_completion": completed,
        "result": result,
        "authorization_event": auth_event,
        "claim_path": str(claim_path),
        "claim": claim,
        "consumption": _json(_read(claim_path.with_suffix(".consumed.json"))),
        "measurement": capture,
    }
    text = render_report(root, spec["output"], proof)
    checked = validate_report(root, spec["output"], text)
    draft = evidence_dir / "outcome-recovery-draft.md"
    round_close._write_exclusive(draft, text, step="outcome recovery/draft")
    return {
        "draft": str(draft),
        "target": spec["output"],
        "achieved_refs": sorted(checked.achieved_refs),
        "effect_refs": sorted(checked.effect_refs),
        "measurement_cost_seconds": checked.measurement_cost_seconds,
        "implementation_attempts_added": 0,
    }


def render_report(root: Path, path: str, proof: dict[str, Any]) -> str:
    spec = proof["subject"]
    subject = _source_subject(root, spec, live=False)
    result = proof["result"]
    verification = _blob(root, spec["expected_base"], spec["verification"])
    rows = result.get("rows", [])
    _require(
        result.get("schema") == RESULT_SCHEMA
        and {row.get("ref") for row in rows} == set(subject["refs"])
        and len(rows) == len(subject["refs"]),
        "native result does not cover the full batch",
    )
    lines = [
        "# Outcome measurement recovery",
        "",
        f"**Goal doc:** `{subject['goal']}`",
        f"**First guide:** `{_field(verification, 'First guide')}`",
        f"**Parent cycle:** `{_field(verification, 'Parent cycle')}`",
        f"**Closing report:** `{spec['verification']}`",
        f"**Mode:** {MODE}",
        "",
        "## Review moment",
        "",
        f"- **Source report:** `{spec['source_report']}`",
        f"- **Verification report:** `{spec['verification']}`",
        f"- **Commit:** `{spec['expected_base']}`",
        "",
        "## Measurements",
        "",
        "| Finding | Class | Observable | Value at emission | Value now | Read how |",
        "|---|---|---|---|---|---|",
    ]
    for row in rows:
        _require(
            set(row) == {"ref", "classification", "value_now", "assessment"}
            and row["classification"] in {"achieved", "off-target", "unavailable"}
            and all(
                isinstance(row[key], str) and row[key].strip()
                for key in ("value_now", "assessment")
            ),
            "native result row malformed",
        )
        observable, reading, emitted = subject["readings"][row["ref"]]
        classification = {"off-target": "A", "unavailable": "not read"}.get(
            row["classification"], row["classification"]
        )
        if not _valid_measurement(_json(proof["measurement"]["text"])):
            classification = "not read"
        value = row["value_now"].replace("|", "\\|").replace("\n", " ")
        lines.append(
            f"| `{row['ref']}` | {classification} | {observable} | {emitted} | {value} | {reading} |"
        )
    lines += [
        "",
        HEADING,
        "",
        "```json",
        round_close.canonical_json(proof),
        "```",
        "",
        "## Protected independent admission",
        "",
        "```json",
        runtime.canonical_json(proof["admission"]),
        "```",
        "",
        "## Handoff",
        f"- Source: `{spec['source_report']}`, `{spec['verification']}`",
        "- Scope: " + ", ".join(f"`{ref}`" for ref in subject["refs"]),
        "- State: `measured`",
        f"- Evidence: `{path}`",
        "- Next: `resume the existing cycle`",
        "",
    ]
    return "\n".join(lines)


def validate_report(
    root: Path, path: str, text: str, *, publication_commit: str | None = None
) -> RecoveryProof:
    """Fail closed with the guard's ordinary validation exception for malformed proof."""
    try:
        return _validate_report(root, path, text, publication_commit=publication_commit)
    except (
        KeyError,
        TypeError,
        IndexError,
        AttributeError,
        subprocess.CalledProcessError,
    ) as error:
        raise ValueError(
            "outcome recovery: malformed or unavailable proof: " + str(error)
        ) from error


def _validate_report(
    root: Path, path: str, text: str, *, publication_commit: str | None = None
) -> RecoveryProof:
    root = root.resolve()
    # The shared CommonMark fence reader sees only this actual direct section;
    # replacing text globally would corrupt a measurement that printed a heading.
    source_lines, visible_lines, quoted = report_preflight._guard()._reader_visible(
        text
    )
    headings = [
        index
        for index, line in enumerate(visible_lines)
        if line == HEADING and index not in quoted
    ]
    _require(len(headings) == 1, "one recovery evidence heading required")
    start = headings[0]
    end = next(
        (
            index
            for index in range(start + 1, len(visible_lines))
            if index not in quoted and visible_lines[index].startswith("## ")
        ),
        len(visible_lines),
    )
    isolated = (
        report_preflight.ADMISSION_HEADING
        + "\n"
        + "\n".join(source_lines[start + 1 : end])
    )
    payload, errors = report_preflight.admission_payload(isolated)
    _require(
        payload is not None and not errors,
        "one complete Recovery evidence JSON block required",
    )
    assert payload is not None
    proof = _json(payload)
    _require(proof.get("schema") == PROOF_SCHEMA, "unsupported recovery proof")
    spec = proof["subject"]
    _require(
        _field(text, "Mode") == MODE
        and _field(text, "Source report") == spec["source_report"]
        and _field(text, "Closing report") == spec["verification"]
        and spec["output"] == path,
        "recovery report identity differs",
    )
    head = round_close.git(root, "outcome recovery/publication", "rev-parse", "HEAD")
    entry = round_close.git(
        root, "outcome recovery/publication", "ls-tree", head, "--", path
    )
    if entry:
        added = round_close._adding_commit(root, head, path)
        _require(
            _blob(root, added, path) == text == _blob(root, head, path),
            "published recovery was modified",
        )
        _require(
            publication_commit is None or publication_commit == added,
            "publication commit differs",
        )
        publication_commit = added
    else:
        _require(publication_commit is None, "claimed publication does not exist")
    boundary = publication_commit or head
    _require(
        round_close._is_ancestor(root, spec["expected_base"], boundary),
        "measurement publication precedes its subject",
    )
    changed = set(
        round_close.git(
            root,
            "outcome recovery/publication",
            "diff",
            "--name-only",
            spec["expected_base"],
            boundary,
        ).splitlines()
    )
    _require(
        changed <= {path},
        "source changed after measurement before recovery publication",
    )
    if publication_commit is None:
        working = set(
            round_close.git(
                root,
                "outcome recovery/publication",
                "diff",
                "--name-only",
                spec["expected_base"],
            ).splitlines()
        )
        untracked = set(
            filter(
                None,
                round_close.git(
                    root,
                    "outcome recovery/publication",
                    "ls-files",
                    "--others",
                    "--exclude-standard",
                    "-z",
                ).split("\0"),
            )
        )
        _require(
            (working | untracked) <= {path},
            "unpublished product or provenance changed after measurement",
        )
    committed = publication_commit is not None
    subject = _source_subject(root, spec, live=not committed)
    original_rollout_present = _native_rollout_present(spec["original"]["native"])
    failure = _original_failure(
        root,
        spec,
        subject,
        committed=committed,
        recorded_capture=(
            spec["failed_capture"]
            if committed and not original_rollout_present
            else None
        ),
    )
    _require(
        failure == spec["failed_capture"], "original native failure capture differs"
    )
    authorization_rollout_present = _native_rollout_present(
        spec["authorization"]["native"]
    )
    authorization = (
        proof["claim"]["authority_capture"]
        if committed and not authorization_rollout_present
        else _authorization(
            spec["authorization"], until=proof["authorization_event"]["timestamp"]
        )
    )
    _unused_permission(
        spec,
        failure,
        spec["authorized_capture"],
        check_native_rollout=authorization_rollout_present,
    )
    _unused_permission(
        spec,
        failure,
        authorization,
        check_native_rollout=authorization_rollout_present,
    )
    _same_operator_input(spec["authorized_capture"], authorization)
    _require(
        authorization == proof["claim"]["authority_capture"],
        "native authorized activity differs",
    )
    final_authority = (
        _authorization(spec["authorization"], until=proof["native_completion"])
        if authorization_rollout_present
        else authorization
    )
    _same_operator_input(authorization, final_authority)
    _unused_permission(
        spec,
        failure,
        final_authority,
        check_native_rollout=authorization_rollout_present,
    )
    request = proof["request"]
    _require(
        request["source_paths"] == subject["inventory"]
        and request["instruction"] == instruction(spec)
        and request["envelope"].get("outcome_measurement_recovery") == spec,
        "native source/permission binding differs",
    )
    admission = proof["admission"]
    _require(
        not runtime.validate_record(
            admission, root=root, admitted_head=spec["expected_base"]
        ),
        "invalid fresh protected admission",
    )
    binding = admission.get("dispatch_payload_binding", {})
    envelope = {
        "envelope": request["envelope"],
        "expected_base": request["expected_base"],
        "schema": request["schema"],
        "source_tuple": binding.get("source_tuple"),
    }
    _require(
        binding.get("envelope_sha256")
        == hashlib.sha256(runtime.canonical_json(envelope).encode()).hexdigest()
        and binding.get("instruction_sha256")
        == hashlib.sha256(request["instruction"].encode()).hexdigest(),
        "fresh dispatch does not bind recovery",
    )
    native_context = Path(proof["context"])
    native_metadata = _json(_read(native_context))
    _require(
        native_metadata.get("outcome_measurement_recovery") == spec
        and native_metadata.get("protected_dispatch") == request
        and native_metadata.get("record") == proof["native_record"],
        "fresh retained context differs",
    )
    fresh_wrapper = _json(_read(Path(native_metadata["record"])))
    fresh_rollout_present = _native_rollout_present(fresh_wrapper["path"])
    _retained_admission(
        native_metadata,
        native_context,
        admission,
        check_native_rollout=fresh_rollout_present,
    )
    owner, result, completed, native = _completed(
        native_metadata,
        recorded_proof=None if fresh_rollout_present else proof,
    )
    identity = owner["no_history_run_id"]
    _require(
        identity not in {*subject["owners"], spec["orchestrator_owner"]}
        and identity == admission["direct_launch_receipt"]["no_history_run_id"]
        and result == proof["result"]
        and completed == proof["native_completion"],
        "reused owner or changed fresh native result",
    )
    claim = proof["claim"]
    _require(
        claim.get("replay_admission") == _replay_admission(spec),
        "native ordinary replay admission missing or different",
    )
    claim_path = _claim_path(spec, failure, authorization)
    _require(
        str(claim_path) == proof["claim_path"]
        and _json(_read(claim_path)) == claim
        and claim.get("subject_sha256") == _digest(spec)
        and claim.get("owner") == identity
        and claim["adjudication"].get("authority_sha256") == _digest(authorization),
        "exclusive recovery claim differs",
    )
    event = (
        _tool_event(native, identity, claim["call_id"], AUTHORIZE_TOOL)
        if fresh_rollout_present
        else _validate_tool_event(
            proof["authorization_event"], identity, claim["call_id"], AUTHORIZE_TOOL
        )
    )
    consent_time = runtime._instant(authorization["message"]["timestamp"])
    authority_time = runtime._instant(event["timestamp"])
    completion_time = runtime._instant(completed)
    _require(
        consent_time is not None
        and authority_time is not None
        and completion_time is not None
        and consent_time <= authority_time <= completion_time,
        "native recovery authority chronology differs",
    )
    _require(
        event == proof["authorization_event"]
        and event["payload"]["item"].get("arguments") == claim["adjudication"]
        and _tool_return(event) == {"path": str(claim_path), "claim": claim},
        "fresh native semantic admission differs",
    )
    _require(
        all(
            claim["adjudication"].get(key) is True
            for key in (
                "consent_in_scope",
                "permission_unused",
                "repair_relevant",
                "no_product_work",
            )
        ),
        "fresh owner did not authorize recovery",
    )
    capture = proof["measurement"]
    if fresh_rollout_present:
        native_rows = _native_rows(native)
        measurement_events = [
            row
            for row in native_rows
            if row.get("type") == "event_msg"
            and row.get("payload", {}).get("type") == "item_completed"
            and row["payload"].get("item", {}).get("tool") == "plumbrule_workspace"
            and row["payload"]["item"].get("arguments", {}).get("action")
            == "run-measurement"
        ]
        _require(
            measurement_events == [capture["event"]]
            and native_rows.index(event) < native_rows.index(capture["event"]),
            "recovery measurement is repeated or precedes authorization",
        )
    else:
        measurement_time = runtime._instant(capture["event"].get("timestamp"))
        _require(
            measurement_time is not None
            and authority_time is not None
            and completion_time is not None
            and authority_time <= measurement_time <= completion_time,
            "recovery measurement is repeated or precedes authorization",
        )
    _require(
        _measurement_capture(
            native,
            identity,
            capture["call_id"],
            capture["text"],
            captured_event=None if fresh_rollout_present else capture["event"],
        )
        == capture,
        "fresh native measurement capture differs",
    )
    measurement = _json(capture["text"])
    consumed = _json(_read(claim_path.with_suffix(".consumed.json")))
    _require(
        consumed == proof["consumption"]
        and consumed["claim"] == _digest(claim)
        and consumed["owner"] == identity
        and consumed["arguments"] == capture["event"]["payload"]["item"]["arguments"],
        "one-use measurement consumption differs",
    )
    _require(
        measurement.get("command") == spec["command"]
        and capture["event"]["payload"]["item"]["arguments"]
        == failure["event"]["payload"]["item"]["arguments"]
        and measurement.get("expected_base") == spec["expected_base"]
        and measurement.get("source")
        == str(Path(spec["root"]).resolve() if committed else root.resolve()),
        "fresh reading changed command or product HEAD",
    )
    duration = measurement.get("duration_seconds")
    _require(
        type(duration) in (int, float) and math.isfinite(duration) and duration >= 0,
        "measurement cost unavailable",
    )
    expected = render_report(root, path, proof)
    _require(text == expected, "report differs from the independent native measurement")
    refs = frozenset(subject["refs"])
    achieved = (
        frozenset(
            row["ref"] for row in result["rows"] if row["classification"] == "achieved"
        )
        if _valid_measurement(measurement)
        else frozenset()
    )
    return RecoveryProof(
        path,
        spec["source_report"],
        spec["verification"],
        identity,
        achieved,
        refs,
        tuple((ref, "not read") for ref in sorted(refs)),
        float(duration),
        _digest(proof),
        tuple(
            sorted(
                {
                    *subject["inventory"],
                    _physical(
                        root, spec["expected_base"], spec["original"]["measurement"]
                    ),
                    *spec.get("provenance_changes", []),
                }
            )
        ),
        publication_commit,
        spec["expected_base"],
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="operation", required=True)
    preparation = commands.add_parser("prepare")
    preparation.add_argument("--request", type=Path, required=True)
    preparation.add_argument("--context", type=Path, required=True)
    for name in ("launch", "collect"):
        command = commands.add_parser(name)
        command.add_argument("--context", type=Path, required=True)
        if name == "launch":
            command.add_argument("--timeout", type=float, default=3600)
    args = parser.parse_args(argv)
    try:
        if args.operation == "prepare":
            request = _json(_read(args.request.resolve()))
            for key in ("root", "ledger", "directory"):
                request[key] = Path(request[key])
            value = prepare(**request)
            round_close._write_exclusive(
                args.context,
                round_close.canonical_json(value),
                step="outcome recovery/context",
            )
            print(json.dumps({"context": str(args.context.resolve())}))
        elif args.operation == "launch":
            return launch(args.context, timeout=args.timeout)
        else:
            print(json.dumps(collect(args.context)))
    except (ValueError, OSError, KeyError, TypeError) as error:
        print("outcome recovery blocked: " + str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
