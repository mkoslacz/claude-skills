"""Pure contracts behind the compact start-impl execution kernel.

This module does not import lineage and does not call a host adapter. It only
compiles planned data and validates receipts; the orchestrator remains the
only component that appends graph events or observes host dispatch.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import unicodedata
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any


QUALITY_RECEIPT_SCHEMA = "start-impl/quality-gate-receipt/v1"
ROUND_MANIFEST_SCHEMA = "start-impl/round-manifest/v1"
WORKER_BRIEF_SCHEMA = "start-impl/worker-brief/v1"
LOCAL_READY_LAUNCH_REQUEST_SCHEMA = "start-impl/local-ready-launch-request/v1"
LOCAL_READY_PROCESS_RECEIPT_SCHEMA = "start-impl/local-ready-process-receipt/v1"
SHA256_PATTERN = re.compile(r"sha256:[0-9a-f]{64}\Z")
GIT_COMMIT_PATTERN = re.compile(r"[0-9a-f]{7,64}\Z")
GIT_REF_PATTERN = re.compile(r"git:[0-9a-f]{40}(?:[0-9a-f]{24})?\Z")
GIT_TREE_PATTERN = re.compile(r"git-tree:[0-9a-f]{40}(?:[0-9a-f]{24})?\Z")
TREE_REF_PATTERN = re.compile(r"tree:sha256:[0-9a-f]{64}\Z")
REPOSITORY_ID_PATTERN = re.compile(r"[a-z][a-z0-9_-]{2,127}\Z")
CARD_ID_PATTERN = re.compile(r"IMPL-[1-9][0-9]*\Z")
WORKSTREAM_ID_PATTERN = re.compile(r"[A-Z][A-Z0-9_-]{0,31}\Z")
MAX_JSON_INPUT_BYTES = 64 * 1024
MAX_REF_SET_ENTRIES = 32
MAX_REF_IDENTIFIER_BYTES = 256
MAX_QUALITY_ARGV_ITEMS = 32
MAX_QUALITY_ARGV_TOKEN_BYTES = 1_000
MAX_QUALITY_ARGV_BYTES = 8_000
MAX_ENVIRONMENT_ITEMS = 32
MAX_ENVIRONMENT_KEY_BYTES = 128
MAX_ENVIRONMENT_VALUE_BYTES = 1_000
MAX_ENVIRONMENT_BYTES = 8_000
MAX_CHANGED_SURFACE_ITEMS = 128
MAX_CHANGED_SURFACE_PATH_BYTES = 512
MAX_CHANGED_SURFACE_BYTES = 16_000
MAX_CROSS_CUTTING_REASON_BYTES = 2_000
MAX_DURATION_MS = 31 * 24 * 60 * 60 * 1_000
MAX_MANIFEST_WORKSTREAMS = 32
MAX_MANIFEST_CARD_IDS_PER_WORKSTREAM = 16
MAX_MANIFEST_CARD_IDS = 128
MAX_MANIFEST_OWNERSHIP_ITEMS = 128
MAX_MANIFEST_OWNERSHIP_PATH_BYTES = 512
MAX_MANIFEST_OWNERSHIP_BYTES = 16_000
MAX_MANIFEST_DEPENDENCIES = 31
MAX_MANIFEST_IDENTIFIER_BYTES = 32
MAX_MANIFEST_IDENTIFIER_LIST_BYTES = 1_024
MAX_WORKER_CARD_ITEMS = 16
MAX_ATTEMPT_IDENTIFIER_BYTES = 256
MAX_ATTEMPT_CASE_IDS = 16
MAX_ATTEMPT_CASE_ID_BYTES = 256
MAX_ATTEMPT_STATEMENT_BYTES = 2_000
MAX_CARD_TEXT_BYTES = 12_000
MAX_EVIDENCE_VALUE_BYTES = 2_000
MAX_EVIDENCE_ITEMS = 16
MAX_EVIDENCE_BYTES = 8_000
MAX_OWNERSHIP_ITEMS = 128
MAX_OWNERSHIP_BYTES = 16_000
MAX_QUALITY_COMMAND_BYTES = 1_000
MAX_QUALITY_COMMANDS = 16
MAX_QUALITY_PLAN_BYTES = 8_000
MAX_OUTPUT_ITEM_BYTES = 1_000
MAX_OUTPUT_ITEMS = 16
MAX_OUTPUT_BYTES = 4_000
MAX_LEDGER_RULE_BYTES = 1_000
MAX_WORKER_BRIEF_BYTES = 32_000
MAX_LOCAL_READY_LAUNCHES = MAX_MANIFEST_WORKSTREAMS
MAX_LOCAL_READY_ARGV_ITEMS = 64
MAX_LOCAL_READY_ARGV_TOKEN_BYTES = 4_096
MAX_LOCAL_READY_ARGV_BYTES = 16_000
MAX_LOCAL_READY_WORKTREE_BYTES = 4_096

_SHELL_COMMAND_NAMES = frozenset(
    {
        "bash",
        "cmd",
        "cmd.exe",
        "csh",
        "dash",
        "fish",
        "ksh",
        "powershell",
        "powershell.exe",
        "pwsh",
        "pwsh.exe",
        "sh",
        "tcsh",
        "zsh",
    }
)


class ContractError(ValueError):
    """Raised when planning or receipt data is unsafe to use."""


def canonical_json(value: object) -> str:
    """Serialize data once for all digest and payload calculations."""

    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def _request_within_budget(value: object, label: str) -> None:
    """Reject a compiler request before unbounded structure work begins."""

    try:
        size = len(canonical_json(value).encode("utf-8"))
    except (TypeError, ValueError, RecursionError) as error:
        raise ContractError(f"{label} must be JSON-serializable") from error
    if size > MAX_JSON_INPUT_BYTES:
        raise ContractError(f"{label} exceeds {MAX_JSON_INPUT_BYTES} UTF-8 bytes")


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


def _bounded_items(
    items: Sequence[str],
    label: str,
    *,
    maximum_items: int,
    maximum_bytes: int,
) -> list[str]:
    """Refuse an allowed list that would smuggle a full procedure into a brief."""

    if len(items) > maximum_items:
        raise ContractError(f"{label} exceeds {maximum_items} item(s)")
    total = sum(len(item.encode("utf-8")) for item in items)
    if total > maximum_bytes:
        raise ContractError(f"{label} exceeds {maximum_bytes} UTF-8 bytes")
    return list(items)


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
    if len(value) > MAX_REF_SET_ENTRIES:
        raise ContractError(f"{label} exceeds {MAX_REF_SET_ENTRIES} item(s)")
    entries: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for index, raw in enumerate(value):
        entry = _exact_keys(
            raw,
            f"{label}[{index}]",
            required={"repo_id", "component", "head", "tree", "content_digest"},
        )
        repo_id = _string(
            entry["repo_id"],
            f"{label}[{index}].repo_id",
            limit=MAX_REF_IDENTIFIER_BYTES,
        )
        if not REPOSITORY_ID_PATTERN.fullmatch(repo_id):
            raise ContractError(f"{label}[{index}].repo_id must be a V4 repository id")
        component = _string(
            entry["component"],
            f"{label}[{index}].component",
            limit=MAX_REF_IDENTIFIER_BYTES,
        )
        if (
            component in {".", ".."}
            or component.startswith("/")
            or ".." in component.split("/")
        ):
            raise ContractError(f"{label}[{index}].component must be a V4 component")
        head = _string(entry["head"], f"{label}[{index}].head")
        if not (SHA256_PATTERN.fullmatch(head) or GIT_REF_PATTERN.fullmatch(head)):
            raise ContractError(f"{label}[{index}].head must be an immutable V4 ref")
        tree = _string(entry["tree"], f"{label}[{index}].tree")
        if not (TREE_REF_PATTERN.fullmatch(tree) or GIT_TREE_PATTERN.fullmatch(tree)):
            raise ContractError(f"{label}[{index}].tree must be an immutable V4 tree")
        content_digest = _digest(
            entry["content_digest"], f"{label}[{index}].content_digest"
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
    if len(mapping) > MAX_ENVIRONMENT_ITEMS:
        raise ContractError(f"{label} exceeds {MAX_ENVIRONMENT_ITEMS} item(s)")
    result: dict[str, str] = {}
    for key, raw in mapping.items():
        normalized_key = _string(key, f"{label} key", limit=MAX_ENVIRONMENT_KEY_BYTES)
        if normalized_key in result:
            raise ContractError(f"{label} repeats normalized key {normalized_key}")
        result[normalized_key] = _string(
            raw, f"{label}.{key}", limit=MAX_ENVIRONMENT_VALUE_BYTES
        )
    _bounded_items(
        [f"{key}={item}" for key, item in result.items()],
        label,
        maximum_items=MAX_ENVIRONMENT_ITEMS,
        maximum_bytes=MAX_ENVIRONMENT_BYTES,
    )
    return dict(sorted(result.items()))


def compile_quality_receipt(request: object) -> dict[str, object]:
    """Compile the complete exact-match identity for one quality gate."""

    _request_within_budget(request, "quality receipt request")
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
    argv = _bounded_items(
        _strings(raw["argv"], "argv", minimum=1, limit=MAX_QUALITY_ARGV_TOKEN_BYTES),
        "argv",
        maximum_items=MAX_QUALITY_ARGV_ITEMS,
        maximum_bytes=MAX_QUALITY_ARGV_BYTES,
    )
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
        or duration_ms > MAX_DURATION_MS
    ):
        raise ContractError(
            f"duration_ms must be a non-negative integer no greater than {MAX_DURATION_MS}"
        )
    changed_input = _bounded_items(
        _strings(
            raw["changed_surface"],
            "changed_surface",
            limit=MAX_CHANGED_SURFACE_PATH_BYTES,
        ),
        "changed_surface",
        maximum_items=MAX_CHANGED_SURFACE_ITEMS,
        maximum_bytes=MAX_CHANGED_SURFACE_BYTES,
    )
    changed_surface = sorted(
        _path(item, f"changed_surface[{index}]")
        for index, item in enumerate(changed_input)
    )
    if len(set(changed_surface)) != len(changed_surface):
        raise ContractError("changed_surface must not contain duplicates")
    reason = raw["cross_cutting_reason"]
    if reason is not None:
        reason = _string(
            reason, "cross_cutting_reason", limit=MAX_CROSS_CUTTING_REASON_BYTES
        )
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


@dataclass(frozen=True)
class PreparedExternalOutput:
    """A freshly checked external output destination with stable parent identity."""

    path: Path
    parent: Path
    basename: str
    parent_device: int
    parent_inode: int


def _open_directory_without_symlinks(path: Path) -> int:
    """Open an existing absolute directory one no-follow component at a time."""

    if (
        not hasattr(os, "O_DIRECTORY")
        or not hasattr(os, "O_NOFOLLOW")
        or os.open not in os.supports_dir_fd
    ):
        raise ContractError(
            "safe external output requires directory file-descriptor support"
        )
    if not path.is_absolute():
        raise ContractError("output parent must be an absolute directory")
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    try:
        descriptor = os.open("/", flags)
    except OSError as error:
        raise ContractError("could not open the filesystem root safely") from error
    try:
        for component in path.parts[1:]:
            child = os.open(component, flags, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
    except OSError as error:
        os.close(descriptor)
        raise ContractError(
            f"output parent must be an existing directory without symlinks: {path}"
        ) from error
    return descriptor


def prepare_external_output(root: Path, output: Path) -> PreparedExternalOutput:
    """Bind a new output file to an existing external parent without a path race."""

    if not output.is_absolute():
        raise ContractError("output must be an absolute path outside the repository")
    if output.name in {"", ".", ".."}:
        raise ContractError("output must name a file")
    try:
        resolved_root = root.resolve(strict=True)
        parent = output.parent.resolve(strict=True)
    except FileNotFoundError as error:
        raise ContractError("output parent must already exist") from error
    if not resolved_root.is_dir():
        raise ContractError("repository root must be an existing directory")
    path = parent / output.name
    if path.is_relative_to(resolved_root):
        raise ContractError("output must be outside the repository")
    descriptor = _open_directory_without_symlinks(parent)
    try:
        identity = os.fstat(descriptor)
    finally:
        os.close(descriptor)
    return PreparedExternalOutput(
        path=path,
        parent=parent,
        basename=output.name,
        parent_device=identity.st_dev,
        parent_inode=identity.st_ino,
    )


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
    if len(value) > MAX_MANIFEST_WORKSTREAMS:
        raise ContractError(f"workstreams exceeds {MAX_MANIFEST_WORKSTREAMS} item(s)")
    result: list[Workstream] = []
    ids: set[str] = set()
    cards_seen: set[str] = set()
    owners: dict[str, str] = {}
    ownership_bytes = 0
    for index, raw in enumerate(value):
        item = _exact_keys(
            raw,
            f"workstreams[{index}]",
            required={"id", "cards", "ownership", "depends_on"},
        )
        identifier = _string(
            item["id"],
            f"workstreams[{index}].id",
            limit=MAX_MANIFEST_IDENTIFIER_BYTES,
        )
        if not WORKSTREAM_ID_PATTERN.fullmatch(identifier):
            raise ContractError(
                f"workstreams[{index}].id must be an uppercase letter followed by "
                "letters, digits, _ or -"
            )
        if identifier in ids:
            raise ContractError(f"workstreams repeats id {identifier}")
        ids.add(identifier)
        cards = tuple(
            _bounded_items(
                _strings(
                    item["cards"],
                    f"workstreams[{index}].cards",
                    minimum=1,
                    limit=MAX_MANIFEST_IDENTIFIER_BYTES,
                ),
                f"workstreams[{index}].cards",
                maximum_items=MAX_MANIFEST_CARD_IDS_PER_WORKSTREAM,
                maximum_bytes=MAX_MANIFEST_IDENTIFIER_LIST_BYTES,
            )
        )
        for card in cards:
            if not CARD_ID_PATTERN.fullmatch(card):
                raise ContractError(
                    f"workstreams[{index}].cards contains invalid card {card}"
                )
            if card in cards_seen:
                raise ContractError(f"card {card} belongs to more than one workstream")
            cards_seen.add(card)
            if len(cards_seen) > MAX_MANIFEST_CARD_IDS:
                raise ContractError(
                    f"workstreams cards exceed {MAX_MANIFEST_CARD_IDS} item(s)"
                )
        ownership = tuple(
            sorted(
                _path(path, f"workstreams[{index}].ownership")
                for path in _bounded_items(
                    _strings(
                        item["ownership"],
                        f"workstreams[{index}].ownership",
                        minimum=1,
                        limit=MAX_MANIFEST_OWNERSHIP_PATH_BYTES,
                    ),
                    f"workstreams[{index}].ownership",
                    maximum_items=MAX_MANIFEST_OWNERSHIP_ITEMS,
                    maximum_bytes=MAX_MANIFEST_OWNERSHIP_BYTES,
                )
            )
        )
        if len(set(ownership)) != len(ownership):
            raise ContractError(
                f"workstreams[{index}].ownership must not contain duplicates"
            )
        for path in ownership:
            ownership_bytes += len(path.encode("utf-8"))
            if len(owners) >= MAX_MANIFEST_OWNERSHIP_ITEMS:
                raise ContractError(
                    f"workstreams ownership exceeds {MAX_MANIFEST_OWNERSHIP_ITEMS} item(s)"
                )
            if ownership_bytes > MAX_MANIFEST_OWNERSHIP_BYTES:
                raise ContractError(
                    f"workstreams ownership exceeds {MAX_MANIFEST_OWNERSHIP_BYTES} UTF-8 bytes"
                )
            collisions = sorted(
                (existing, prior)
                for existing, prior in owners.items()
                if path == existing
                or path.startswith(f"{existing}/")
                or existing.startswith(f"{path}/")
            )
            if collisions:
                existing, prior = collisions[0]
                raise ContractError(
                    "ownership collision for "
                    f"{path} and {existing}: {prior} and {identifier}"
                )
            owners[path] = identifier
        depends_on = tuple(
            sorted(
                _bounded_items(
                    _strings(
                        item["depends_on"],
                        f"workstreams[{index}].depends_on",
                        limit=MAX_MANIFEST_IDENTIFIER_BYTES,
                    ),
                    f"workstreams[{index}].depends_on",
                    maximum_items=MAX_MANIFEST_DEPENDENCIES,
                    maximum_bytes=MAX_MANIFEST_IDENTIFIER_LIST_BYTES,
                )
            )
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

    _request_within_budget(request, "round manifest request")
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
        optional={"completed_workstreams"},
    )
    workstreams = _workstreams(raw["workstreams"])
    _layers(workstreams)
    completed = sorted(
        _bounded_items(
            _strings(
                raw.get("completed_workstreams", []),
                "completed_workstreams",
                limit=MAX_MANIFEST_IDENTIFIER_BYTES,
            ),
            "completed_workstreams",
            maximum_items=MAX_MANIFEST_WORKSTREAMS,
            maximum_bytes=MAX_MANIFEST_IDENTIFIER_LIST_BYTES,
        )
    )
    planned_ready = sorted(
        _bounded_items(
            _strings(
                raw["planned_ready_layer"],
                "planned_ready_layer",
                limit=MAX_MANIFEST_IDENTIFIER_BYTES,
            ),
            "planned_ready_layer",
            maximum_items=MAX_MANIFEST_WORKSTREAMS,
            maximum_bytes=MAX_MANIFEST_IDENTIFIER_LIST_BYTES,
        )
    )
    known = {item.identifier for item in workstreams}
    unknown_completed = sorted(set(completed) - known)
    if unknown_completed:
        raise ContractError(
            "completed_workstreams names unknown workstream(s): "
            f"{', '.join(unknown_completed)}"
        )
    if len(set(completed)) != len(completed):
        raise ContractError("completed_workstreams must not contain duplicates")
    completed_set = set(completed)
    incomplete_dependencies = sorted(
        f"{item.identifier}->{dependency}"
        for item in workstreams
        if item.identifier in completed_set
        for dependency in item.depends_on
        if dependency not in completed_set
    )
    if incomplete_dependencies:
        raise ContractError(
            "completed_workstreams is not dependency-closed: "
            f"{', '.join(incomplete_dependencies)}"
        )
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
        or planned_count > len(workstreams)
    ):
        raise ContractError(
            "expected_launch_count must be a non-negative integer no greater than "
            "the number of workstreams"
        )
    remaining = [item for item in workstreams if item.identifier not in completed_set]
    derived_ready = [
        item.identifier
        for item in remaining
        if set(item.depends_on).issubset(completed_set)
    ]
    deviations: list[dict[str, object]] = []
    if planned_ready != derived_ready:
        deviations.append(
            {
                "kind": "planned_ready_layer_serialised",
                "planned": planned_ready,
                "compiler_derived": derived_ready,
            }
        )
    if planned_count != len(derived_ready):
        deviations.append(
            {
                "kind": "expected_launch_count_differs_from_compiler_readiness",
                "planned": planned_count,
                "compiler_derived": len(derived_ready),
            }
        )
    base_ref_set = canonical_ref_set(raw["base_ref_set"], "base_ref_set")
    return {
        "schema": ROUND_MANIFEST_SCHEMA,
        "guide_digest": _digest(raw["guide_digest"], "guide_digest"),
        "base_ref_set": base_ref_set,
        "base_ref_set_digest": sha256_digest(base_ref_set),
        "completed_workstreams": completed,
        "authority_boundary": {
            "base_ref_set": (
                "caller_asserted; compiler validates structure but does not create "
                "or inspect a snapshot"
            ),
            "completed_workstreams": (
                "caller_asserted; compiler does not read lineage or prove integration"
            ),
            "ready_layer": (
                "compiler-derived solely from the supplied DAG and completed set; "
                "not a lineage, dispatch, queue, wait, start, or completion fact"
            ),
        },
        "workstreams": [item.as_dict() for item in workstreams],
        "dag": [
            {"workstream": item.identifier, "depends_on": list(item.depends_on)}
            for item in workstreams
        ],
        "ready_layer": derived_ready,
        "remaining_workstreams": [item.identifier for item in remaining],
        "expected_launch_count": len(derived_ready),
        "planned": {
            "ready_layer": planned_ready,
            "expected_launch_count": planned_count,
        },
        "plan_vs_derived": {
            "status": "match" if not deviations else "deviation",
            "deviations": deviations,
            "observation_scope": "compiler-planning-only",
        },
    }


def validate_compiled_round_manifest(value: object) -> dict[str, object]:
    """Rebuild and exactly match a manifest emitted by :func:`compile_round_manifest`.

    The ready-layer runner consumes an externally stored compiled manifest.  It
    must not trust a hand-edited copy of that output, so this validator rebuilds
    the only accepted compiler request from the canonical fields and compares
    every emitted field.  This is deliberately planning-only: it neither reads
    lineage nor claims that any workstream was dispatched or completed.
    """

    _request_within_budget(value, "compiled round manifest")
    raw = _exact_keys(
        value,
        "compiled round manifest",
        required={
            "schema",
            "guide_digest",
            "base_ref_set",
            "base_ref_set_digest",
            "completed_workstreams",
            "authority_boundary",
            "workstreams",
            "dag",
            "ready_layer",
            "remaining_workstreams",
            "expected_launch_count",
            "planned",
            "plan_vs_derived",
        },
    )
    planned = _exact_keys(
        raw["planned"],
        "compiled round manifest.planned",
        required={"ready_layer", "expected_launch_count"},
    )
    expected = compile_round_manifest(
        {
            "guide_digest": raw["guide_digest"],
            "base_ref_set": raw["base_ref_set"],
            "workstreams": raw["workstreams"],
            "completed_workstreams": raw["completed_workstreams"],
            "planned_ready_layer": planned["ready_layer"],
            "expected_launch_count": planned["expected_launch_count"],
        }
    )
    if canonical_json(raw) != canonical_json(expected):
        raise ContractError(
            "compiled round manifest does not exactly reproduce compiler output"
        )
    plan_vs_derived = expected["plan_vs_derived"]
    assert isinstance(plan_vs_derived, Mapping)
    if plan_vs_derived["status"] != "match":
        raise ContractError("compiled round manifest has a plan_vs_derived deviation")
    return expected


def _local_ready_argv(value: object, label: str) -> list[str]:
    """Validate one direct argv vector without accepting a shell program."""

    if not isinstance(value, list):
        raise ContractError(f"{label} must be a non-empty argv array, not shell text")
    if not value:
        raise ContractError(f"{label} must contain at least one argv item")
    if len(value) > MAX_LOCAL_READY_ARGV_ITEMS:
        raise ContractError(f"{label} exceeds {MAX_LOCAL_READY_ARGV_ITEMS} item(s)")
    argv = [
        _string(item, f"{label}[{index}]", limit=MAX_LOCAL_READY_ARGV_TOKEN_BYTES)
        for index, item in enumerate(value)
    ]
    if sum(len(item.encode("utf-8")) for item in argv) > MAX_LOCAL_READY_ARGV_BYTES:
        raise ContractError(f"{label} exceeds {MAX_LOCAL_READY_ARGV_BYTES} UTF-8 bytes")
    if Path(argv[0]).name.casefold() in _SHELL_COMMAND_NAMES:
        raise ContractError(f"{label} must not invoke a shell command")
    return argv


def _local_ready_worktree(value: object, root: Path, label: str) -> Path:
    """Resolve one existing local Git worktree outside the repository root."""

    rendered = _string(value, label, limit=MAX_LOCAL_READY_WORKTREE_BYTES)
    candidate = Path(rendered)
    if not candidate.is_absolute():
        raise ContractError(f"{label} must be an absolute path")
    try:
        resolved = candidate.resolve(strict=True)
    except OSError as error:
        raise ContractError(f"{label} must name an existing local directory") from error
    if not resolved.is_dir():
        raise ContractError(f"{label} must name an existing local directory")
    if not ((resolved / ".git").is_file() or (resolved / ".git").is_dir()):
        raise ContractError(f"{label} must name a local Git worktree")
    if (
        resolved == root
        or resolved.is_relative_to(root)
        or root.is_relative_to(resolved)
    ):
        raise ContractError(f"{label} must be isolated from the repository root")
    return resolved


def compile_local_ready_launch_request(
    request: object,
    manifest: object,
    *,
    root: Path,
) -> dict[str, object]:
    """Bind direct local launch descriptors to one exact ready layer.

    The returned structure contains only validated execution inputs.  It does
    not launch a process, create a worktree, append a graph event, or infer a
    command from guide prose.
    """

    compiled_manifest = validate_compiled_round_manifest(manifest)
    _request_within_budget(request, "local ready launch request")
    raw = _exact_keys(
        request,
        "local ready launch request",
        required={"schema", "manifest_digest", "launches"},
    )
    if raw["schema"] != LOCAL_READY_LAUNCH_REQUEST_SCHEMA:
        raise ContractError("local ready launch request has an unsupported schema")
    manifest_digest = _digest(raw["manifest_digest"], "manifest_digest")
    expected_manifest_digest = sha256_digest(compiled_manifest)
    if manifest_digest != expected_manifest_digest:
        raise ContractError("manifest_digest does not match the compiled manifest")
    try:
        resolved_root = root.resolve(strict=True)
    except OSError as error:
        raise ContractError("repository root must be an existing directory") from error
    if not resolved_root.is_dir():
        raise ContractError("repository root must be an existing directory")
    launches_value = raw["launches"]
    if not isinstance(launches_value, list):
        raise ContractError("launches must be an array")
    if not launches_value:
        raise ContractError("launches must not be empty")
    if len(launches_value) > MAX_LOCAL_READY_LAUNCHES:
        raise ContractError(f"launches exceeds {MAX_LOCAL_READY_LAUNCHES} item(s)")
    ready_layer = compiled_manifest["ready_layer"]
    assert isinstance(ready_layer, list)
    if not ready_layer:
        raise ContractError("compiled round manifest has no ready workstreams to run")
    launches: list[dict[str, object]] = []
    worktree_paths: list[Path] = []
    for index, value in enumerate(launches_value):
        item = _exact_keys(
            value,
            f"launches[{index}]",
            required={"workstream_id", "argv", "worktree"},
        )
        workstream_id = _workstream_id(item["workstream_id"])
        argv = _local_ready_argv(item["argv"], f"launches[{index}].argv")
        worktree = _local_ready_worktree(
            item["worktree"], resolved_root, f"launches[{index}].worktree"
        )
        for prior in worktree_paths:
            if (
                worktree == prior
                or worktree.is_relative_to(prior)
                or prior.is_relative_to(worktree)
            ):
                raise ContractError(
                    "launch worktrees must be distinct and must not be nested"
                )
        worktree_paths.append(worktree)
        launches.append(
            {
                "workstream_id": workstream_id,
                "argv": argv,
                "argv_digest": sha256_digest(argv),
                "worktree": str(worktree),
            }
        )
    identifiers = [str(item["workstream_id"]) for item in launches]
    if identifiers != ready_layer:
        raise ContractError(
            "launches must exactly match the compiled ready_layer in its canonical order"
        )
    return {
        "schema": LOCAL_READY_LAUNCH_REQUEST_SCHEMA,
        "manifest_digest": manifest_digest,
        "request_digest": sha256_digest(raw),
        "launches": launches,
    }


def compile_local_ready_process_receipt(
    *,
    manifest_digest: object,
    request_digest: object,
    outcome: object,
    processes: object,
) -> dict[str, object]:
    """Compile a process-only receipt for the local ready-layer runner."""

    checked_manifest_digest = _digest(manifest_digest, "manifest_digest")
    checked_request_digest = _digest(request_digest, "request_digest")
    if outcome not in {"succeeded", "failed", "spawn_failed"}:
        raise ContractError(
            "local ready process receipt outcome must be succeeded, failed, or spawn_failed"
        )
    if not isinstance(processes, list) or not processes:
        raise ContractError(
            "local ready process receipt processes must be a non-empty array"
        )
    if len(processes) > MAX_LOCAL_READY_LAUNCHES:
        raise ContractError(
            "local ready process receipt processes exceeds launch limit"
        )
    compiled_processes: list[dict[str, object]] = []
    seen: set[str] = set()
    for index, value in enumerate(processes):
        item = _exact_keys(
            value,
            f"processes[{index}]",
            required={
                "workstream_id",
                "argv_digest",
                "worktree",
                "started",
                "state",
                "exit_code",
            },
        )
        workstream_id = _workstream_id(item["workstream_id"])
        if workstream_id in seen:
            raise ContractError("local ready process receipt repeats a workstream")
        seen.add(workstream_id)
        argv_digest = _digest(item["argv_digest"], f"processes[{index}].argv_digest")
        worktree = _string(
            item["worktree"],
            f"processes[{index}].worktree",
            limit=MAX_LOCAL_READY_WORKTREE_BYTES,
        )
        if not Path(worktree).is_absolute():
            raise ContractError(f"processes[{index}].worktree must be an absolute path")
        started = item["started"]
        if not isinstance(started, bool):
            raise ContractError(f"processes[{index}].started must be a boolean")
        state = _string(item["state"], f"processes[{index}].state")
        if state not in {"exited", "failed", "cancelled", "spawn_failed"}:
            raise ContractError(f"processes[{index}].state is unsupported")
        exit_code = item["exit_code"]
        if exit_code is not None and (
            not isinstance(exit_code, int) or isinstance(exit_code, bool)
        ):
            raise ContractError(
                f"processes[{index}].exit_code must be an integer or null"
            )
        if state == "spawn_failed":
            if started or exit_code is not None:
                raise ContractError(
                    f"processes[{index}] spawn_failed must not claim a started process"
                )
        else:
            if not started or exit_code is None:
                raise ContractError(
                    f"processes[{index}] {state} must record a started process and exit code"
                )
            if state == "exited" and exit_code != 0:
                raise ContractError(f"processes[{index}] exited must have exit code 0")
            if state == "failed" and exit_code == 0:
                raise ContractError(
                    f"processes[{index}] failed must have a nonzero exit code"
                )
        compiled_processes.append(
            {
                "workstream_id": workstream_id,
                "argv_digest": argv_digest,
                "worktree": worktree,
                "started": started,
                "state": state,
                "exit_code": exit_code,
            }
        )
    if outcome == "succeeded" and any(
        item["state"] != "exited" for item in compiled_processes
    ):
        raise ContractError("a succeeded local runner receipt must contain only exits")
    if outcome == "spawn_failed" and not any(
        item["state"] == "spawn_failed" for item in compiled_processes
    ):
        raise ContractError("a spawn_failed receipt must record a spawn failure")
    if outcome == "failed" and not any(
        item["state"] in {"failed", "cancelled"} for item in compiled_processes
    ):
        raise ContractError(
            "a failed receipt must record a child failure or cancellation"
        )
    return {
        "schema": LOCAL_READY_PROCESS_RECEIPT_SCHEMA,
        "identity": {
            "manifest_digest": checked_manifest_digest,
            "request_digest": checked_request_digest,
        },
        "outcome": outcome,
        "processes": compiled_processes,
    }


def _attempt(value: object) -> dict[str, object]:
    common = {
        "attempt_id",
        "case_ids",
        "hypothesis_id",
        "hypothesis_digest",
        "hypothesis",
    }
    candidate = _mapping(value, "attempt")
    has_root_cause = bool({"root_cause_digest", "root_cause"} & set(candidate))
    has_approach = bool({"approach_digest", "approach"} & set(candidate))
    if has_root_cause and has_approach:
        raise ContractError(
            "attempt must carry exactly one strategy: root cause or approach"
        )
    if has_root_cause:
        strategy_name = "root_cause"
        strategy_label = "root cause"
        strategy_digest_field = "root_cause_digest"
        raw = _exact_keys(
            candidate,
            "attempt",
            required=common | {strategy_digest_field, strategy_name},
        )
    else:
        strategy_name = "approach"
        strategy_label = "approach"
        strategy_digest_field = "approach_digest"
        raw = _exact_keys(
            candidate,
            "attempt",
            required=common | {strategy_digest_field, strategy_name},
        )
    case_ids = _bounded_items(
        _strings(
            raw["case_ids"],
            "attempt.case_ids",
            minimum=1,
            limit=MAX_ATTEMPT_CASE_ID_BYTES,
        ),
        "attempt.case_ids",
        maximum_items=MAX_ATTEMPT_CASE_IDS,
        maximum_bytes=MAX_MANIFEST_IDENTIFIER_LIST_BYTES,
    )
    hypothesis = _string(
        raw["hypothesis"],
        "attempt.hypothesis",
        limit=MAX_ATTEMPT_STATEMENT_BYTES,
    )
    strategy = _string(
        raw[strategy_name],
        f"attempt.{strategy_name}",
        limit=MAX_ATTEMPT_STATEMENT_BYTES,
    )
    hypothesis_digest = _digest(raw["hypothesis_digest"], "attempt.hypothesis_digest")
    expected_hypothesis_digest = sha256_digest({"hypothesis": hypothesis})
    if hypothesis_digest != expected_hypothesis_digest:
        raise ContractError(
            "attempt.hypothesis_digest must match the supplied hypothesis statement"
        )
    expected_hypothesis_id = (
        "hyp_" + expected_hypothesis_digest.removeprefix("sha256:")[:16]
    )
    hypothesis_id = _string(
        raw["hypothesis_id"],
        "attempt.hypothesis_id",
        limit=MAX_ATTEMPT_IDENTIFIER_BYTES,
    )
    if hypothesis_id != expected_hypothesis_id:
        raise ContractError(
            "attempt.hypothesis_id must derive from the supplied hypothesis statement"
        )
    strategy_digest = _digest(
        raw[strategy_digest_field], f"attempt.{strategy_digest_field}"
    )
    expected_strategy_digest = sha256_digest({strategy_name: strategy})
    if strategy_digest != expected_strategy_digest:
        raise ContractError(
            f"attempt.{strategy_digest_field} must match the supplied "
            f"{strategy_label} statement"
        )
    result: dict[str, object] = {
        "attempt_id": _string(
            raw["attempt_id"],
            "attempt.attempt_id",
            limit=MAX_ATTEMPT_IDENTIFIER_BYTES,
        ),
        "case_ids": sorted(case_ids),
        "hypothesis_id": hypothesis_id,
        "hypothesis_digest": hypothesis_digest,
        "hypothesis": hypothesis,
    }
    result[strategy_digest_field] = strategy_digest
    result[strategy_name] = strategy
    return result


def canonical_attempt(value: object) -> dict[str, object]:
    """Validate one kind-specific attempt header for event and brief consumers."""

    return _attempt(value)


def _cards(value: object) -> list[dict[str, object]]:
    if not isinstance(value, list) or not value:
        raise ContractError("cards must be a non-empty array")
    if len(value) > MAX_WORKER_CARD_ITEMS:
        raise ContractError(f"cards exceeds {MAX_WORKER_CARD_ITEMS} item(s)")
    cards: list[dict[str, object]] = []
    ids: set[str] = set()
    total_bytes = 0
    for index, raw in enumerate(value):
        item = _exact_keys(
            raw,
            f"cards[{index}]",
            required={"id", "title", "instructions"},
        )
        identifier = _string(
            item["id"], f"cards[{index}].id", limit=MAX_MANIFEST_IDENTIFIER_BYTES
        )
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
        "provenance": (
            "orchestrator_asserted; the compiler validates shape and emits "
            "worker-local Git checks, but does not resolve lineage or snapshot authority"
        ),
        "verification": {
            "before_writing_commands": [
                "git rev-parse HEAD",
                'test -z "$(git status --porcelain)" || { echo BASE_DIRTY; exit 1; }',
                f"git merge-base --is-ancestor {commit} HEAD && echo BASE_OK || "
                "{ echo BASE_STALE; exit 1; }",
            ],
            "clean_worktree_rule": (
                "Proceed only when git status --porcelain is empty; any output is "
                "BASE_DIRTY and must stop the worker before it writes."
            ),
            "if_stale_without_own_commits": [
                f"git merge --ff-only {commit}",
                f"git checkout {commit}",
            ],
            "prohibition": "Do not use git reset --hard; it discards work silently.",
            "report_field": "Started from base: {the commit the agent verified BASE_OK against}",
        },
    }


def _workstream_id(value: object) -> str:
    """Validate the compact identifier used for the recoverable worker tag."""

    identifier = _string(value, "workstream_id", limit=32)
    if not WORKSTREAM_ID_PATTERN.fullmatch(identifier):
        raise ContractError(
            "workstream_id must be an uppercase letter followed by letters, digits, _ or -"
        )
    return identifier


def _output_contract(
    value: object,
    *,
    workstream_id: str,
    cards: Sequence[Mapping[str, object]],
    exact_base: Mapping[str, object],
) -> dict[str, object]:
    """Compile the immutable commit/report protocol plus bounded card additions."""

    raw = _exact_keys(
        value,
        "output_contract",
        required={"additional_required"},
    )
    additional = _bounded_items(
        _strings(
            raw["additional_required"],
            "output_contract.additional_required",
            limit=MAX_OUTPUT_ITEM_BYTES,
        ),
        "output_contract.additional_required",
        maximum_items=MAX_OUTPUT_ITEMS,
        maximum_bytes=MAX_OUTPUT_BYTES,
    )
    card_ids = ", ".join(str(card["id"]) for card in cards)
    verification = exact_base["verification"]
    assert isinstance(verification, Mapping)
    report_field = verification["report_field"]
    assert isinstance(report_field, str)
    return {
        "workstream": {
            "id": workstream_id,
            "report_header": f"Workstream {workstream_id}: <name> — <status>",
        },
        "commit": {
            "required": True,
            "message_format": f"feat: <workstream summary> [{card_ids}]",
            "clean_status_command": "git status",
            "commit_hash_command": "git rev-parse HEAD",
            "protection_tag_template": f"impl-save/{workstream_id}-<commit hash>",
            "tag_command": (
                f'git tag "impl-save/{workstream_id}-$(git rev-parse HEAD)" HEAD'
            ),
            "existing_tag_rule": (
                "If the derived tag already exists, compare its commit with HEAD; "
                "reuse it only when they are equal, otherwise stop and report the "
                "collision. Never use git tag -f."
            ),
        },
        "report": {
            "required_fields": [
                "Commit: {git rev-parse HEAD hash}",
                "Protection tag: {derived tag name, or an equal existing tag}",
                report_field,
                "Per-card entries: DoD tally and actual targeted-test output",
                "Owned files: {paths, or none}",
                "Required sentences for files I do not own: {exact text + target file, or none}",
                "Ownership collision: {file I do not own + the minimal edit I applied + what it broke, or none}",
                "Deviations: {list or none}",
                "Blocked: {list or none}",
            ],
            "additional_required": additional,
        },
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
    result: dict[str, list[str]] = {}
    for field in (
        "targeted_card_tests",
        "affected_surface_gate",
        "cross_runtime_global_gate",
    ):
        label = f"quality_plan.{field}"
        result[field] = _bounded_items(
            _strings(raw[field], label, minimum=1, limit=MAX_QUALITY_COMMAND_BYTES),
            label,
            maximum_items=MAX_QUALITY_COMMANDS,
            maximum_bytes=MAX_QUALITY_PLAN_BYTES,
        )
    return result


def _evidence(value: object) -> list[dict[str, str]]:
    if not isinstance(value, list):
        raise ContractError("relevant_evidence must be an array")
    if len(value) > MAX_EVIDENCE_ITEMS:
        raise ContractError(f"relevant_evidence exceeds {MAX_EVIDENCE_ITEMS} item(s)")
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
    total = sum(
        len(item["kind"].encode("utf-8")) + len(item["value"].encode("utf-8"))
        for item in result
    )
    if total > MAX_EVIDENCE_BYTES:
        raise ContractError(
            f"relevant_evidence exceeds {MAX_EVIDENCE_BYTES} UTF-8 bytes"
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

    _request_within_budget(request, "worker brief request")
    raw = _exact_keys(
        request,
        "worker brief request",
        required={
            "workstream_id",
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
    schema_version = raw.get("schema_version", 1)
    if (
        not isinstance(schema_version, int)
        or isinstance(schema_version, bool)
        or schema_version != 1
    ):
        raise ContractError("worker brief request has an unsupported schema_version")
    execution = _execution(raw["execution"])
    if execution["mode"] == "graphless":
        if "attempt" in raw:
            raise ContractError("graphless worker briefs must not carry an attempt")
        attempt: dict[str, object] | None = None
    else:
        if "attempt" not in raw:
            raise ContractError("graph worker briefs require an attempt header")
        attempt = _attempt(raw["attempt"])
    ownership_values = _bounded_items(
        _strings(raw["ownership"], "ownership", minimum=1, limit=512),
        "ownership",
        maximum_items=MAX_OWNERSHIP_ITEMS,
        maximum_bytes=MAX_OWNERSHIP_BYTES,
    )
    ownership = sorted(_path(item, "ownership") for item in ownership_values)
    if len(set(ownership)) != len(ownership):
        raise ContractError("ownership must not contain duplicates")
    ledger = _exact_keys(
        raw["ledger_prohibition"],
        "ledger_prohibition",
        required={"may_write", "rule"},
    )
    if ledger["may_write"] is not False:
        raise ContractError("workers may not write the lineage ledger")
    workstream_id = _workstream_id(raw["workstream_id"])
    cards = _cards(raw["cards"])
    exact_base = _exact_base(raw["exact_base"])
    evidence = _evidence(raw["relevant_evidence"])
    if execution["prior_work_state"] != "new" and not any(
        item["kind"] == "prior_attempt" for item in evidence
    ):
        raise ContractError(
            "failed or reworked worker briefs require prior_attempt evidence"
        )
    output = _output_contract(
        raw["output_contract"],
        workstream_id=workstream_id,
        cards=cards,
        exact_base=exact_base,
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
    brief: dict[str, object] = {
        "schema": WORKER_BRIEF_SCHEMA,
        "attempt": attempt,
        "cards": cards,
        "ownership": ownership,
        "exact_base": exact_base,
        "quality_ladder": {
            "card": quality["targeted_card_tests"],
            "after_merged_workstream": quality["affected_surface_gate"],
            "finalization_or_cross_cutting_boundary": quality[
                "cross_runtime_global_gate"
            ],
            "worker_runnable_rungs": ["card"],
            "orchestrator_only_rungs": [
                "after_merged_workstream",
                "finalization_or_cross_cutting_boundary",
            ],
        },
        "ledger_prohibition": {
            "may_write": False,
            "rule": _string(
                ledger["rule"],
                "ledger_prohibition.rule",
                limit=MAX_LEDGER_RULE_BYTES,
            ),
        },
        "relevant_evidence": evidence,
        "output_contract": output,
        "safeguards": [
            "Verify the expected base before writing; refuse a stale or dirty base.",
            "Edit only owned paths; the sole exception is a minimal build/import restoration that your change broke, reported as Ownership collision.",
            "Do not write .review-lineage or claim verification.",
            "Do not re-propose a prior attempt recorded in relevant evidence; change the hypothesis or applicable strategy and produce fresh targeted evidence.",
            "Return actual targeted-test output; a bare success claim is insufficient.",
            "Never overwrite or delete an impl-save tag; stop and report a tag collision.",
            "Run only card-targeted tests; merged and final gates are orchestrator work.",
            "Stop and ask the user before expanding a root cause beyond the card's scope.",
        ],
        "execution_branch": {
            **execution,
            "launch_permitted": launch_permitted,
            "notes": notes,
        },
    }
    if worker_brief_bytes(brief) > MAX_WORKER_BRIEF_BYTES:
        raise ContractError(
            f"worker brief exceeds {MAX_WORKER_BRIEF_BYTES} UTF-8 bytes"
        )
    return brief


def worker_brief_bytes(brief: object) -> int:
    """Return the exact UTF-8 size of one structured dispatch payload."""

    return len(canonical_json(brief).encode("utf-8"))


def load_json(path: Path) -> object:
    """Read a bounded JSON input with a deterministic error."""

    try:
        with path.open("rb") as handle:
            payload = handle.read(MAX_JSON_INPUT_BYTES + 1)
    except FileNotFoundError as error:
        raise ContractError(f"missing JSON file: {path}") from error
    except OSError as error:
        raise ContractError(f"could not read JSON file: {path}") from error
    if len(payload) > MAX_JSON_INPUT_BYTES:
        raise ContractError(f"JSON input exceeds {MAX_JSON_INPUT_BYTES} bytes")
    try:
        return json.loads(payload)
    except (
        json.JSONDecodeError,
        UnicodeDecodeError,
        RecursionError,
        ValueError,
    ) as error:
        detail = error.msg if isinstance(error, json.JSONDecodeError) else str(error)
        raise ContractError(f"invalid JSON in {path}: {detail}") from error


def write_prepared_json(target: PreparedExternalOutput, value: object) -> None:
    """Create deterministic JSON through a stable external parent descriptor.

    Creation is exclusive, so a pre-existing hard link cannot name a repository
    inode. Reopening the parent by no-follow descriptors and matching its inode
    rejects a swapped directory before the final ``openat`` can write there.
    """

    rendered = json.dumps(value, ensure_ascii=False, indent=2)
    parent_descriptor = _open_directory_without_symlinks(target.parent)
    try:
        identity = os.fstat(parent_descriptor)
        if (identity.st_dev, identity.st_ino) != (
            target.parent_device,
            target.parent_inode,
        ):
            raise ContractError("output parent changed after external-output preflight")
        descriptor = os.open(
            target.basename,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0),
            0o600,
            dir_fd=parent_descriptor,
        )
    except FileExistsError as error:
        raise ContractError(
            f"output file already exists and will not be overwritten: {target.path}"
        ) from error
    except OSError as error:
        raise ContractError(f"could not create output file: {target.path}") from error
    finally:
        os.close(parent_descriptor)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(f"{rendered}\n")
    except OSError as error:
        raise ContractError(f"could not create output file: {target.path}") from error
