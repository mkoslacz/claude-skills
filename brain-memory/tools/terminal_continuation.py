"""Deterministic terminal-continuation routing.

The router reads only the repository's immediate ``*/SKILL.md`` inventory to
validate a literal invocation identity.  It never writes files, starts a
process, contacts a network service, or changes a graph.  A caller gives it
bounded terminal facts; it returns an advisory handoff and a record payload
that a separate local writer may persist.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import stat
from collections.abc import Collection
from typing import Any, Final


CONTRACT_VERSION: Final = 2
REFRESH_QUESTION: Final = "Czy odświeżyć ten stan i kontynuować?"
MAX_PAYLOAD_BYTES: Final = 16 * 1024
MAX_PREPARED_PAYLOAD_BYTES: Final = 64 * 1024
MAX_TEXT_BYTES: Final = 2 * 1024
MAX_LITERAL_BYTES: Final = 512
MAX_GOAL_BYTES: Final = 4 * 1024
MAX_REFERENCES: Final = 16
MAX_CASES: Final = 64

# Repository code can bind the handoff bytes and persist a local pointer, but it
# cannot observe what a client rendered.  Keep these two facts deliberately
# separate from routing and from one another.
MEMORY_WRITE_PENDING: Final = "pending"
HANDOFF_DELIVERY_UNOBSERVED: Final = "unobserved"
HANDOFF_DELIVERY_HOST_REQUIRED: Final = "host_required"
REPOSITORY_HANDOFF_DELIVERY: Final = frozenset(
    {HANDOFF_DELIVERY_UNOBSERVED, HANDOFF_DELIVERY_HOST_REQUIRED}
)

_IDENTIFIER = re.compile(r"^[A-Za-z][A-Za-z0-9_.-]{1,127}$")
_CASE_IDENTIFIER = re.compile(r"^case_[a-f0-9]{24}$")
_DIGEST = re.compile(r"^sha256:[a-f0-9]{64}$")
_GIT_HEAD = re.compile(r"^git:[a-f0-9]{40}(?:[a-f0-9]{24})?$")
_TREE = re.compile(
    r"^(?:tree:sha256:[a-f0-9]{64}|git-tree:[a-f0-9]{40}(?:[a-f0-9]{24})?)$"
)
_TIMESTAMP = re.compile(r"^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})Z$")
_REPOSITORY_KEY = re.compile(
    r"^[A-Za-z0-9][A-Za-z0-9.-]*\.[A-Za-z]{2,}(?:/[A-Za-z0-9][A-Za-z0-9._-]*){2,}$"
)
_REPOSITORY_REF = re.compile(
    r"^repo:(?P<repository>[A-Za-z0-9._/-]+)@"
    r"(?P<head>git:[a-f0-9]{40}(?:[a-f0-9]{24})?|sha256:[a-f0-9]{64}):"
    r"(?P<path>[A-Za-z0-9._/-]+)$"
)
_VAULT_REF = re.compile(r"^vault:AI/[A-Za-z0-9_./-]+$")

_OUTCOMES = frozenset({"done", "partial", "blocked"})
_TERMINAL_STATES = frozenset(
    {
        "current",
        "graphless",
        "request_stale",
        "code_moved",
        "carried_forward",
        "parallel",
        "changed_source",
        "missing_prerequisite",
        "invalid",
        "unavailable",
    }
)
_WORK_STATES = frozenset({"not_started", "in_progress", "implemented", "verified"})
_INTEGRATION_STATES = frozenset({"not_integrated", "integrated", "not_applicable"})
_EVIDENCE_STATES = frozenset({"not_observed", "unverified", "verified"})
_RELEASE_STATES = frozenset(
    {
        "not_merged",
        "merged",
        "not_pushed",
        "pushed",
        "not_deployed",
        "deployed",
        "not_applicable",
    }
)
_REVIEW_SIGNALS = frozenset({"none", "scoped", "full", "redo"})
_MODES = frozenset(
    {"normal", "goal", "chat", "review", "sweep", "verify", "implementation"}
)
_INTERACTIONS = frozenset({"interactive", "noninteractive"})
_REFRESH_STATES = frozenset(
    {
        "request_stale",
        "code_moved",
        "carried_forward",
        "parallel",
        "changed_source",
        "missing_prerequisite",
    }
)
_REFRESH_SOURCE_STATUS = frozenset(
    {"same", "carried", "parallel", "changed", "missing"}
)
_PREPARED_PAYLOAD_FIELDS: Final = frozenset(
    {
        "contract",
        "continuation_id",
        "terminal_key",
        "filename_stamp",
        "filename_key",
        "handoff",
        "handoff_digest",
        "memory_write",
        "handoff_delivery",
        "facts",
        "routing",
        "record",
    }
)

_REPOSITORY_ROOT: Final = os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
)
_SKILL_FILE_NAME: Final = "SKILL.md"


class TerminalContinuationError(ValueError):
    """A bounded, caller-safe refusal of untrusted terminal facts."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message


def _canonical(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def handoff_digest(handoff: str) -> str:
    """Return the immutable digest of the exact UTF-8 handoff bytes.

    This is deliberately public to the separate local writer.  It is not a
    display receipt: callers can prove only that all repository surfaces carry
    the same handoff bytes, not that a host rendered them.
    """

    if not isinstance(handoff, str):
        raise TerminalContinuationError("INVALID_TEXT", "handoff")
    return "sha256:" + hashlib.sha256(handoff.encode("utf-8")).hexdigest()


def _reject_unknown(value: dict[str, Any], allowed: set[str], where: str) -> None:
    unknown = sorted(set(value) - allowed)
    if unknown:
        raise TerminalContinuationError(
            "UNKNOWN_FIELD", f"{where}: {','.join(unknown)}"
        )


def _require_mapping(value: object, where: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise TerminalContinuationError("INVALID_OBJECT", where)
    return value


def _require_list(value: object, where: str, limit: int) -> list[Any]:
    if not isinstance(value, list) or len(value) > limit:
        raise TerminalContinuationError("INVALID_LIST", where)
    return value


def _require_text(
    value: object,
    where: str,
    *,
    allow_shell_text: bool = False,
    allow_goal_command: bool = False,
    maximum_bytes: int = MAX_TEXT_BYTES,
    allow_newlines: bool = False,
) -> str:
    if not isinstance(value, str) or not value.strip():
        raise TerminalContinuationError("INVALID_TEXT", where)
    encoded = value.encode("utf-8")
    if len(encoded) > maximum_bytes:
        raise TerminalContinuationError("TEXT_TOO_LARGE", where)
    for character in value:
        codepoint = ord(character)
        allowed_lf = allow_newlines and codepoint == 0x0A
        if not allowed_lf and (
            codepoint <= 0x1F or codepoint == 0x7F or 0x80 <= codepoint <= 0x9F
        ):
            raise TerminalContinuationError("CONTROL_TEXT_FORBIDDEN", where)
    is_goal_command = allow_goal_command and value.startswith("/goal")
    if (
        "artifact://" in value.lower()
        or (value.startswith(("/", "~", "file:")) and not is_goal_command)
        or "../" in value
    ):
        raise TerminalContinuationError("NON_PORTABLE_REFERENCE", where)
    if not allow_shell_text and ("$(`" in value or "$(" in value):
        raise TerminalContinuationError("SHELL_SHAPED_IDENTITY", where)
    return value


def _require_reference_text(
    value: object,
    where: str,
    *,
    allow_shell_text: bool = False,
    maximum_bytes: int = MAX_TEXT_BYTES,
    allow_newlines: bool = False,
) -> str:
    """Accept literal selector text, never a dynamic or path-only reference."""

    text = _require_text(
        value,
        where,
        allow_shell_text=allow_shell_text,
        maximum_bytes=maximum_bytes,
        allow_newlines=allow_newlines,
    )
    if re.search(r"\blatest\b", text.lower()) or text == "HEAD":
        raise TerminalContinuationError("DYNAMIC_REFERENCE", where)
    return text


def _require_literal_text(
    value: object, where: str, *, allow_shell_text: bool = False
) -> str:
    """Accept short display data, never a report body, event object, or transcript."""

    text = _require_text(
        value,
        where,
        allow_shell_text=allow_shell_text,
        maximum_bytes=MAX_LITERAL_BYTES,
    )
    stripped = text.lstrip()
    if stripped.startswith(("{", "[", "#", "```")):
        raise TerminalContinuationError("STRUCTURED_BODY_FORBIDDEN", where)
    return text


def _require_goal_condition(value: object, where: str) -> str:
    """A goal condition is literal operator text, not an immutable selector."""

    text = _require_text(
        value,
        where,
        allow_shell_text=True,
        allow_goal_command=True,
        maximum_bytes=MAX_GOAL_BYTES,
        allow_newlines=True,
    )
    if not text.startswith("/goal"):
        raise TerminalContinuationError("INVALID_GOAL_CONDITION", where)
    return text


def _require_enum(value: object, allowed: frozenset[str], where: str) -> str:
    if not isinstance(value, str) or value not in allowed:
        raise TerminalContinuationError("INVALID_STATE", where)
    return value


def _require_identifier(value: object, where: str) -> str:
    """Validate an opaque identifier, including a literal ``latest`` token."""

    text = _require_text(value, where)
    if not _IDENTIFIER.fullmatch(text):
        raise TerminalContinuationError("INVALID_IDENTIFIER", where)
    return text


def _require_reference_identifier(value: object, where: str) -> str:
    """Validate an identifier only where it selects an immutable reference."""

    text = _require_reference_text(value, where)
    if not _IDENTIFIER.fullmatch(text):
        raise TerminalContinuationError("INVALID_IDENTIFIER", where)
    return text


def discover_skill_names(
    root: str | os.PathLike[str] | None = None,
) -> frozenset[str]:
    """Return the closed immediate ``*/SKILL.md`` inventory for one repository.

    The default is derived from this tool's repository root.  ``root`` exists
    only for deterministic fixtures and must not broaden discovery beyond the
    single directory level that installation exposes as skills.
    """

    repository_root = _REPOSITORY_ROOT if root is None else os.fspath(root)
    names: set[str] = set()
    try:
        with os.scandir(repository_root) as entries:
            for entry in entries:
                if not entry.is_dir(follow_symlinks=True):
                    continue
                skill_path = os.path.join(entry.path, _SKILL_FILE_NAME)
                try:
                    skill_stat = os.stat(skill_path)
                except FileNotFoundError:
                    continue
                if not stat.S_ISREG(skill_stat.st_mode):
                    continue
                if not _IDENTIFIER.fullmatch(entry.name):
                    raise TerminalContinuationError(
                        "INVALID_SKILL_INVENTORY", entry.name
                    )
                names.add(entry.name)
    except OSError as error:
        raise TerminalContinuationError(
            "SKILL_INVENTORY_UNAVAILABLE", "invocation.skill"
        ) from error
    return frozenset(names)


def _require_skill_identity(
    value: object,
    where: str,
    *,
    skill_inventory: Collection[str] | None = None,
) -> str:
    """Validate an opaque invocation skill against the discovered closed set."""

    skill = _require_identifier(value, where)
    if skill_inventory is None:
        discovered = discover_skill_names()
    elif isinstance(skill_inventory, Collection) and not isinstance(
        skill_inventory, (str, bytes)
    ):
        discovered = frozenset(skill_inventory)
    else:
        raise TerminalContinuationError("INVALID_SKILL_INVENTORY", where)
    if not discovered:
        raise TerminalContinuationError("SKILL_INVENTORY_EMPTY", where)
    if any(
        not isinstance(item, str) or not _IDENTIFIER.fullmatch(item)
        for item in discovered
    ):
        raise TerminalContinuationError("INVALID_SKILL_INVENTORY", where)
    if skill not in discovered:
        raise TerminalContinuationError("UNKNOWN_SKILL", where)
    return skill


def _require_digest(value: object, where: str) -> str:
    if not isinstance(value, str) or not _DIGEST.fullmatch(value):
        raise TerminalContinuationError("INVALID_DIGEST", where)
    return value


def _require_head(value: object, where: str) -> str:
    if not isinstance(value, str) or not (
        _DIGEST.fullmatch(value) or _GIT_HEAD.fullmatch(value)
    ):
        raise TerminalContinuationError("IMMUTABLE_HEAD_REQUIRED", where)
    return value


def _require_tree(value: object, where: str) -> str:
    if not isinstance(value, str) or not _TREE.fullmatch(value):
        raise TerminalContinuationError("IMMUTABLE_TREE_REQUIRED", where)
    return value


def _require_component(value: object, where: str) -> str:
    component = _require_reference_text(value, where)
    if (
        component in {".", ".."}
        or component.startswith("/")
        or ".." in component.split("/")
        or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,127}", component)
    ):
        raise TerminalContinuationError("INVALID_COMPONENT", where)
    return component


def _require_repository_key(value: object, where: str) -> str:
    repository = _require_reference_text(value, where)
    if not _REPOSITORY_KEY.fullmatch(repository):
        raise TerminalContinuationError("INVALID_REPOSITORY_KEY", where)
    return repository


def _require_case_ids(value: object, where: str) -> list[str]:
    raw = _require_list(value, where, MAX_CASES)
    cases: list[str] = []
    for item in raw:
        if not isinstance(item, str) or not _CASE_IDENTIFIER.fullmatch(item):
            raise TerminalContinuationError("INVALID_CASE_ID", where)
        cases.append(item)
    if len(cases) != len(set(cases)):
        raise TerminalContinuationError("DUPLICATE_CASE_ID", where)
    return sorted(cases)


def _require_ids(value: object, where: str, limit: int = MAX_REFERENCES) -> list[str]:
    identifiers = [
        _require_reference_identifier(item, where)
        for item in _require_list(value, where, limit)
    ]
    if len(identifiers) != len(set(identifiers)):
        raise TerminalContinuationError("DUPLICATE_IDENTIFIER", where)
    return sorted(identifiers)


def _require_reference(value: object, where: str) -> dict[str, Any]:
    raw = _require_mapping(value, where)
    _reject_unknown(
        raw,
        {
            "artifact_id",
            "digest",
            "run_id",
            "document_ref",
            "repository_id",
            "repository_key",
            "ref_set",
        },
        where,
    )
    required = {
        "artifact_id",
        "digest",
        "run_id",
        "document_ref",
        "repository_id",
        "repository_key",
        "ref_set",
    }
    if set(raw) != required:
        raise TerminalContinuationError("INCOMPLETE_REFERENCE", where)
    artifact_id = _require_reference_identifier(
        raw["artifact_id"], f"{where}.artifact_id"
    )
    digest = _require_digest(raw["digest"], f"{where}.digest")
    run_id = _require_reference_identifier(raw["run_id"], f"{where}.run_id")
    document_ref = _require_reference_text(raw["document_ref"], f"{where}.document_ref")
    repository_id = _require_reference_identifier(
        raw["repository_id"], f"{where}.repository_id"
    )
    repository_key = _require_repository_key(
        raw["repository_key"], f"{where}.repository_key"
    )
    ref_set = _require_ref_set(raw["ref_set"], f"{where}.ref_set")
    repository_match = _REPOSITORY_REF.fullmatch(document_ref)
    if repository_match is None:
        raise TerminalContinuationError("INVALID_DOCUMENT_REFERENCE", where)
    repository = repository_match.group("repository")
    relative_path = repository_match.group("path")
    matching_refs = [
        row
        for row in ref_set
        if row["repo_id"] == repository_id
        and row["head"] == repository_match.group("head")
    ]
    if (
        repository != repository_key
        or relative_path.startswith(("/", "./"))
        or any(part in {"", ".", ".."} for part in relative_path.split("/"))
        or not matching_refs
    ):
        raise TerminalContinuationError("INVALID_DOCUMENT_REFERENCE", where)
    return {
        "artifact_id": artifact_id,
        "digest": digest,
        "run_id": run_id,
        "document_ref": document_ref,
        "repository_id": repository_id,
        "repository_key": repository_key,
        "ref_set": ref_set,
    }


def _require_refs(value: object, where: str) -> list[dict[str, Any]]:
    raw = _require_list(value, where, MAX_REFERENCES)
    refs = [
        _require_reference(item, f"{where}[{index}]") for index, item in enumerate(raw)
    ]
    keys = [(item["artifact_id"], item["digest"], item["run_id"]) for item in refs]
    if len(keys) != len(set(keys)):
        raise TerminalContinuationError("DUPLICATE_REFERENCE", where)
    return sorted(
        refs, key=lambda item: (item["artifact_id"], item["digest"], item["run_id"])
    )


def _require_ref_set(value: object, where: str) -> list[dict[str, str]]:
    raw = _require_list(value, where, MAX_REFERENCES)
    if not raw:
        raise TerminalContinuationError("EMPTY_REF_SET", where)
    refs: list[dict[str, str]] = []
    for index, item in enumerate(raw):
        row_where = f"{where}[{index}]"
        row = _require_mapping(item, row_where)
        _reject_unknown(
            row, {"repo_id", "component", "head", "tree", "content_digest"}, row_where
        )
        if set(row) != {"repo_id", "component", "head", "tree", "content_digest"}:
            raise TerminalContinuationError("INCOMPLETE_REF_SET", row_where)
        refs.append(
            {
                "repo_id": _require_reference_identifier(
                    row["repo_id"], f"{row_where}.repo_id"
                ),
                "component": _require_component(
                    row["component"], f"{row_where}.component"
                ),
                "head": _require_head(row["head"], f"{row_where}.head"),
                "tree": _require_tree(row["tree"], f"{row_where}.tree"),
                "content_digest": _require_digest(
                    row["content_digest"], f"{row_where}.content_digest"
                ),
            }
        )
    keys = [(row["repo_id"], row["component"]) for row in refs]
    if len(keys) != len(set(keys)):
        raise TerminalContinuationError("DUPLICATE_REF_SET", where)
    return sorted(refs, key=lambda item: (item["repo_id"], item["component"]))


def _ref_set_signature(ref_set: list[dict[str, str]]) -> tuple[tuple[str, ...], ...]:
    return tuple(
        (
            row["repo_id"],
            row["component"],
            row["head"],
            row["tree"],
            row["content_digest"],
        )
        for row in ref_set
    )


def _require_refresh_proof(
    value: object,
    state: str,
    graph: dict[str, Any] | None,
    source: list[dict[str, Any]],
) -> dict[str, Any]:
    """Bind every refresh/reconciliation handoff to already-observed evidence."""

    raw = _require_mapping(value, "refresh_proof")
    allowed = {
        "graph_heads",
        "expected_ref_set",
        "actual_ref_set",
        "snapshot_verified",
        "source_status",
        "carried_source",
    }
    _reject_unknown(raw, allowed, "refresh_proof")
    if set(raw) != allowed:
        raise TerminalContinuationError("INCOMPLETE_REFRESH_PROOF", "refresh_proof")
    graph_heads = [
        _require_reference_identifier(item, "refresh_proof.graph_heads")
        for item in _require_list(
            raw["graph_heads"], "refresh_proof.graph_heads", MAX_REFERENCES
        )
    ]
    if not graph_heads or len(graph_heads) != len(set(graph_heads)):
        raise TerminalContinuationError(
            "INVALID_REFRESH_HEADS", "refresh_proof.graph_heads"
        )
    if graph is None or sorted(graph_heads) != graph["frontier"]:
        raise TerminalContinuationError(
            "REFRESH_FRONTIER_MISMATCH", "refresh_proof.graph_heads"
        )
    expected_ref_set = _require_ref_set(
        raw["expected_ref_set"], "refresh_proof.expected_ref_set"
    )
    actual_ref_set = _require_ref_set(
        raw["actual_ref_set"], "refresh_proof.actual_ref_set"
    )
    if raw["snapshot_verified"] is not True:
        raise TerminalContinuationError(
            "REFRESH_SNAPSHOT_UNVERIFIED", "refresh_proof.snapshot_verified"
        )
    source_status = _require_enum(
        raw["source_status"], _REFRESH_SOURCE_STATUS, "refresh_proof.source_status"
    )
    carried_source_raw = raw["carried_source"]
    carried_source = None
    if carried_source_raw is not None:
        carried_source = _require_reference(
            carried_source_raw, "refresh_proof.carried_source"
        )
        source_keys = {
            (item["artifact_id"], item["digest"], item["run_id"]) for item in source
        }
        carried_key = (
            carried_source["artifact_id"],
            carried_source["digest"],
            carried_source["run_id"],
        )
        if carried_key not in source_keys:
            raise TerminalContinuationError(
                "CARRIED_SOURCE_MISMATCH", "refresh_proof.carried_source"
            )

    expected_matches_actual = _ref_set_signature(
        expected_ref_set
    ) == _ref_set_signature(actual_ref_set)
    if state == "parallel":
        if (
            len(graph_heads) < 2
            or source_status != "parallel"
            or carried_source is not None
        ):
            raise TerminalContinuationError("INVALID_PARALLEL_PROOF", "refresh_proof")
    else:
        if len(graph_heads) != 1:
            raise TerminalContinuationError(
                "REFRESH_REQUIRES_ONE_HEAD", "refresh_proof.graph_heads"
            )
        expected_status = {
            "request_stale": "same",
            "code_moved": "same",
            "carried_forward": "carried",
            "changed_source": "changed",
            "missing_prerequisite": "missing",
        }[state]
        if source_status != expected_status:
            raise TerminalContinuationError(
                "REFRESH_SOURCE_STATUS_MISMATCH", "refresh_proof"
            )
        graph_refs_match_expected = _ref_set_signature(
            expected_ref_set
        ) == _ref_set_signature(graph["ref_set"])
        graph_refs_match_actual = _ref_set_signature(
            actual_ref_set
        ) == _ref_set_signature(graph["ref_set"])
        if state == "request_stale" and (
            expected_matches_actual or not graph_refs_match_actual
        ):
            raise TerminalContinuationError(
                "REQUEST_STALE_REFS_MISMATCH", "refresh_proof"
            )
        if state == "code_moved" and (
            expected_matches_actual or not graph_refs_match_expected
        ):
            raise TerminalContinuationError(
                "REFRESH_REF_CHANGE_REQUIRED", "refresh_proof"
            )
        if state == "carried_forward" and (
            expected_matches_actual or not graph_refs_match_actual
        ):
            raise TerminalContinuationError(
                "CARRIED_FORWARD_REFS_MISMATCH", "refresh_proof"
            )
        if state == "changed_source" and expected_matches_actual:
            raise TerminalContinuationError(
                "REFRESH_REF_CHANGE_REQUIRED", "refresh_proof"
            )
        if state == "carried_forward" and carried_source is None:
            raise TerminalContinuationError("CARRIED_SOURCE_REQUIRED", "refresh_proof")
        if state != "carried_forward" and carried_source is not None:
            raise TerminalContinuationError(
                "UNEXPECTED_CARRIED_SOURCE", "refresh_proof"
            )
    return {
        "graph_heads": sorted(graph_heads),
        "expected_ref_set": expected_ref_set,
        "actual_ref_set": actual_ref_set,
        "snapshot_verified": True,
        "source_status": source_status,
        "carried_source": carried_source,
    }


def _require_graph(value: object) -> dict[str, Any]:
    raw = _require_mapping(value, "evidence.graph")
    _reject_unknown(raw, {"frontier", "lint", "ref_set", "quality"}, "evidence.graph")
    if set(raw) != {"frontier", "lint", "ref_set", "quality"}:
        raise TerminalContinuationError("INCOMPLETE_GRAPH_FACTS", "evidence.graph")
    frontier = _require_list(raw["frontier"], "evidence.graph.frontier", MAX_REFERENCES)
    normalized_frontier = [
        _require_reference_identifier(item, "evidence.graph.frontier")
        for item in frontier
    ]
    if not normalized_frontier or len(normalized_frontier) != len(
        set(normalized_frontier)
    ):
        raise TerminalContinuationError(
            "INVALID_GRAPH_FRONTIER", "evidence.graph.frontier"
        )
    lint = _require_enum(
        raw["lint"],
        frozenset({"complete", "partial", "invalid", "unavailable"}),
        "evidence.graph.lint",
    )
    quality_raw = _require_list(
        raw["quality"], "evidence.graph.quality", MAX_REFERENCES
    )
    quality = [
        _require_literal_text(item, "evidence.graph.quality", allow_shell_text=True)
        for item in quality_raw
    ]
    return {
        "frontier": sorted(normalized_frontier),
        "lint": lint,
        "ref_set": _require_ref_set(raw["ref_set"], "evidence.graph.ref_set"),
        "quality": quality,
    }


def _validate_payload_size(raw: object) -> None:
    try:
        encoded = _canonical(raw).encode("utf-8")
    except (TypeError, ValueError) as error:
        raise TerminalContinuationError(
            "NON_JSON_PAYLOAD", "payload must be JSON"
        ) from error
    if len(encoded) > MAX_PAYLOAD_BYTES:
        raise TerminalContinuationError("PAYLOAD_TOO_LARGE", str(MAX_PAYLOAD_BYTES))


def _validate_root(raw: object) -> dict[str, Any]:
    """Validate the envelope before examining any terminal section."""

    _validate_payload_size(raw)
    root = _require_mapping(raw, "payload")
    _reject_unknown(
        root,
        {
            "contract",
            "invocation",
            "terminal",
            "context",
            "evidence",
            "boundary",
            "routing",
            "refresh_proof",
        },
        "payload",
    )
    required_root = {
        "contract",
        "invocation",
        "terminal",
        "context",
        "evidence",
        "boundary",
        "routing",
    }
    if not required_root.issubset(root):
        raise TerminalContinuationError("INCOMPLETE_PAYLOAD", "payload")
    if root["contract"] != CONTRACT_VERSION:
        raise TerminalContinuationError("UNSUPPORTED_CONTRACT", "contract")
    return root


def _validate_invocation(
    value: object, *, skill_inventory: Collection[str] | None = None
) -> dict[str, str]:
    """Validate invocation identity and its optional literal goal condition."""

    invocation_raw = _require_mapping(value, "invocation")
    _reject_unknown(
        invocation_raw,
        {
            "skill",
            "mode",
            "invocation_key",
            "interaction",
            "occurred_at",
            "goal_condition",
        },
        "invocation",
    )
    invocation_required = {
        "skill",
        "mode",
        "invocation_key",
        "interaction",
        "occurred_at",
    }
    if not invocation_required.issubset(invocation_raw):
        raise TerminalContinuationError("INCOMPLETE_INVOCATION", "invocation")
    # ``skill`` and ``invocation_key`` are opaque invocation identity, not a
    # reference selector.  The skill itself must nevertheless exist in the
    # filesystem-derived closed inventory.
    skill = _require_skill_identity(
        invocation_raw["skill"],
        "invocation.skill",
        skill_inventory=skill_inventory,
    )
    mode = _require_enum(invocation_raw["mode"], _MODES, "invocation.mode")
    invocation_key = _require_identifier(
        invocation_raw["invocation_key"], "invocation.invocation_key"
    )
    interaction = _require_enum(
        invocation_raw["interaction"], _INTERACTIONS, "invocation.interaction"
    )
    occurred_at = _require_text(invocation_raw["occurred_at"], "invocation.occurred_at")
    if not _TIMESTAMP.fullmatch(occurred_at):
        raise TerminalContinuationError("INVALID_TIMESTAMP", "invocation.occurred_at")
    goal_condition = invocation_raw.get("goal_condition")
    if mode == "goal":
        goal_condition = _require_goal_condition(
            goal_condition, "invocation.goal_condition"
        )
    elif goal_condition is not None:
        raise TerminalContinuationError(
            "GOAL_CONDITION_OUTSIDE_GOAL", "invocation.goal_condition"
        )
    invocation: dict[str, str] = {
        "skill": skill,
        "mode": mode,
        "invocation_key": invocation_key,
        "interaction": interaction,
        "occurred_at": occurred_at,
    }
    if goal_condition is not None:
        invocation["goal_condition"] = goal_condition
    return invocation


def _validate_terminal(value: object) -> dict[str, str]:
    """Validate the terminal outcome/state pair and its bounded blocker."""

    terminal_raw = _require_mapping(value, "terminal")
    _reject_unknown(terminal_raw, {"outcome", "state", "blocker"}, "terminal")
    if not {"outcome", "state"}.issubset(terminal_raw):
        raise TerminalContinuationError("INCOMPLETE_TERMINAL", "terminal")
    outcome = _require_enum(terminal_raw["outcome"], _OUTCOMES, "terminal.outcome")
    terminal_state = _require_enum(
        terminal_raw["state"], _TERMINAL_STATES, "terminal.state"
    )
    blocker_raw = terminal_raw.get("blocker")
    blocker = None
    if blocker_raw is not None:
        blocker = _require_literal_text(
            blocker_raw, "terminal.blocker", allow_shell_text=True
        )
    if outcome == "blocked" and not blocker:
        raise TerminalContinuationError("BLOCKER_REQUIRED", "terminal.blocker")
    if (
        terminal_state
        in {"changed_source", "missing_prerequisite", "invalid", "unavailable"}
        and not blocker
    ):
        raise TerminalContinuationError("BLOCKER_REQUIRED", "terminal.blocker")
    terminal: dict[str, str] = {"outcome": outcome, "state": terminal_state}
    if blocker is not None:
        terminal["blocker"] = blocker
    return terminal


def _validate_context(value: object) -> dict[str, str]:
    """Validate the bounded project/repository context."""

    context_raw = _require_mapping(value, "context")
    _reject_unknown(context_raw, {"project", "repository", "vault_context"}, "context")
    if not {"project", "repository"}.issubset(context_raw):
        raise TerminalContinuationError("INCOMPLETE_CONTEXT", "context")
    context: dict[str, str] = {
        "project": _require_literal_text(context_raw["project"], "context.project"),
        "repository": _require_repository_key(
            context_raw["repository"], "context.repository"
        ),
    }
    if "vault_context" in context_raw:
        vault_context = _require_reference_text(
            context_raw["vault_context"], "context.vault_context"
        )
        if not _VAULT_REF.fullmatch(vault_context):
            raise TerminalContinuationError(
                "INVALID_VAULT_REFERENCE", "context.vault_context"
            )
        context["vault_context"] = vault_context
    return context


def _validate_evidence(value: object, terminal_state: str) -> dict[str, Any]:
    """Validate evidence receipts and graph facts independently of routing."""

    evidence_raw = _require_mapping(value, "evidence")
    _reject_unknown(
        evidence_raw, {"source", "output", "graph", "guide", "findings"}, "evidence"
    )
    if not {"source", "output"}.issubset(evidence_raw):
        raise TerminalContinuationError("INCOMPLETE_EVIDENCE", "evidence")
    source = _require_refs(evidence_raw["source"], "evidence.source")
    output = _require_refs(evidence_raw["output"], "evidence.output")
    guide = (
        _require_reference(evidence_raw["guide"], "evidence.guide")
        if "guide" in evidence_raw
        else None
    )
    findings = (
        _require_reference(evidence_raw["findings"], "evidence.findings")
        if "findings" in evidence_raw
        else None
    )
    graph = _require_graph(evidence_raw["graph"]) if "graph" in evidence_raw else None
    if terminal_state == "graphless" and graph is not None:
        raise TerminalContinuationError("GRAPHLESS_HAS_GRAPH", "evidence.graph")
    if terminal_state != "graphless" and graph is None:
        raise TerminalContinuationError("GRAPH_FACTS_REQUIRED", "evidence.graph")
    if graph is not None:
        if terminal_state == "parallel" and len(graph["frontier"]) < 2:
            raise TerminalContinuationError(
                "PARALLEL_HEADS_REQUIRED", "evidence.graph.frontier"
            )
        if terminal_state in {"current", "graphless"} and len(graph["frontier"]) != 1:
            raise TerminalContinuationError(
                "CURRENT_REQUIRES_ONE_HEAD", "evidence.graph.frontier"
            )
    evidence: dict[str, Any] = {"source": source, "output": output}
    if guide is not None:
        evidence["guide"] = guide
    if findings is not None:
        evidence["findings"] = findings
    if graph is not None:
        evidence["graph"] = graph
    return evidence


def _validate_refresh(
    value: object | None,
    terminal_state: str,
    evidence: dict[str, Any],
) -> dict[str, Any] | None:
    """Validate refresh/reconciliation proof only for states that require it."""

    graph = evidence.get("graph")
    if terminal_state in _REFRESH_STATES:
        if value is None:
            raise TerminalContinuationError("REFRESH_PROOF_REQUIRED", "refresh_proof")
        return _require_refresh_proof(value, terminal_state, graph, evidence["source"])
    if value is not None:
        raise TerminalContinuationError("UNEXPECTED_REFRESH_PROOF", "refresh_proof")
    return None


def _validate_boundary(value: object) -> dict[str, Any]:
    """Validate the explicit work, evidence, release, and case boundary."""

    boundary_raw = _require_mapping(value, "boundary")
    _reject_unknown(
        boundary_raw,
        {
            "work",
            "integration",
            "evidence",
            "release",
            "attempt_ids",
            "selected_cases",
            "outstanding_cases",
            "new_cases",
        },
        "boundary",
    )
    required_boundary = {
        "work",
        "integration",
        "evidence",
        "release",
        "attempt_ids",
        "selected_cases",
        "outstanding_cases",
        "new_cases",
    }
    if set(boundary_raw) != required_boundary:
        raise TerminalContinuationError("INCOMPLETE_BOUNDARY", "boundary")
    boundary = {
        "work": _require_enum(boundary_raw["work"], _WORK_STATES, "boundary.work"),
        "integration": _require_enum(
            boundary_raw["integration"], _INTEGRATION_STATES, "boundary.integration"
        ),
        "evidence": _require_enum(
            boundary_raw["evidence"], _EVIDENCE_STATES, "boundary.evidence"
        ),
        "release": _require_enum(
            boundary_raw["release"], _RELEASE_STATES, "boundary.release"
        ),
        "attempt_ids": _require_ids(
            boundary_raw["attempt_ids"], "boundary.attempt_ids"
        ),
        "selected_cases": _require_case_ids(
            boundary_raw["selected_cases"], "boundary.selected_cases"
        ),
        "outstanding_cases": _require_case_ids(
            boundary_raw["outstanding_cases"], "boundary.outstanding_cases"
        ),
        "new_cases": _require_case_ids(boundary_raw["new_cases"], "boundary.new_cases"),
    }
    if set(boundary["selected_cases"]) & set(boundary["outstanding_cases"]):
        raise TerminalContinuationError("CASE_BOUNDARY_OVERLAP", "boundary")
    if (
        boundary["work"] in {"in_progress", "implemented", "verified"}
        and not boundary["attempt_ids"]
    ):
        raise TerminalContinuationError("ATTEMPT_IDS_REQUIRED", "boundary.attempt_ids")
    return boundary


def _validate_routing(
    value: object,
    *,
    source: list[dict[str, Any]],
    guide: dict[str, Any] | None,
    findings: dict[str, Any] | None,
    boundary: dict[str, Any],
) -> dict[str, Any]:
    """Validate only the facts that drive pure route selection."""

    routing_raw = _require_mapping(value, "routing")
    routing_required = {
        "source_count",
        "source_actionable",
        "guide_ready",
        "attempt_exists",
        "verification_findings",
        "full_findings_opt_in",
        "active_backlog_complete_companion",
        "active_backlog_opt_in",
        "code_moved_since_review",
        "open_threads_census_needed",
        "partial_root",
        "review_signal",
        "comparable_review",
    }
    _reject_unknown(routing_raw, routing_required, "routing")
    if set(routing_raw) != routing_required:
        raise TerminalContinuationError("INCOMPLETE_ROUTING", "routing")
    source_count = routing_raw["source_count"]
    if (
        not isinstance(source_count, int)
        or isinstance(source_count, bool)
        or not 0 <= source_count <= MAX_REFERENCES
    ):
        raise TerminalContinuationError("INVALID_SOURCE_COUNT", "routing.source_count")
    if source_count != len(source):
        raise TerminalContinuationError("SOURCE_COUNT_MISMATCH", "routing.source_count")
    routing: dict[str, Any] = {"source_count": source_count}
    for key in (
        "source_actionable",
        "guide_ready",
        "attempt_exists",
        "verification_findings",
        "full_findings_opt_in",
        "active_backlog_complete_companion",
        "active_backlog_opt_in",
        "code_moved_since_review",
        "open_threads_census_needed",
        "partial_root",
        "comparable_review",
    ):
        if not isinstance(routing_raw[key], bool):
            raise TerminalContinuationError("INVALID_BOOLEAN", f"routing.{key}")
        routing[key] = routing_raw[key]
    routing["review_signal"] = _require_enum(
        routing_raw["review_signal"], _REVIEW_SIGNALS, "routing.review_signal"
    )
    if routing["source_actionable"] and source_count != 1:
        raise TerminalContinuationError(
            "ACTIONABLE_SOURCE_REQUIRES_ONE", "routing.source_actionable"
        )
    if routing["guide_ready"] and guide is None:
        raise TerminalContinuationError("GUIDE_RECEIPT_REQUIRED", "evidence.guide")
    if routing["verification_findings"] and findings is None:
        raise TerminalContinuationError(
            "FINDINGS_RECEIPT_REQUIRED", "evidence.findings"
        )
    if routing["full_findings_opt_in"] and not routing["verification_findings"]:
        raise TerminalContinuationError(
            "OPT_IN_WITHOUT_FINDINGS", "routing.full_findings_opt_in"
        )
    if (
        routing["active_backlog_complete_companion"]
        and not routing["active_backlog_opt_in"]
    ):
        raise TerminalContinuationError(
            "ACTIVE_BACKLOG_OPT_IN_REQUIRED", "routing.active_backlog_opt_in"
        )
    if (
        boundary["work"] == "implemented"
        and boundary["integration"] == "integrated"
        and not routing["attempt_exists"]
    ):
        raise TerminalContinuationError(
            "IMPLEMENTED_BOUNDARY_REQUIRES_ATTEMPT", "routing.attempt_exists"
        )
    return routing


def validate_terminal_facts(raw: object) -> dict[str, Any]:
    """Validate and canonically normalize the sole allowed router input."""

    root = _validate_root(raw)
    invocation = _validate_invocation(root["invocation"])
    terminal = _validate_terminal(root["terminal"])
    context = _validate_context(root["context"])
    evidence = _validate_evidence(root["evidence"], terminal["state"])
    refresh_proof = _validate_refresh(
        root.get("refresh_proof"), terminal["state"], evidence
    )
    boundary = _validate_boundary(root["boundary"])
    routing = _validate_routing(
        root["routing"],
        source=evidence["source"],
        guide=evidence.get("guide"),
        findings=evidence.get("findings"),
        boundary=boundary,
    )

    facts = {
        "contract": CONTRACT_VERSION,
        "invocation": invocation,
        "terminal": terminal,
        "context": context,
        "evidence": evidence,
        "boundary": boundary,
        "routing": routing,
    }
    if refresh_proof is not None:
        facts["refresh_proof"] = refresh_proof
    return facts


def _action(
    branch: str, when: str, why: str, evidence: str, command: str, precondition: str
) -> dict[str, str]:
    return {
        "branch": branch,
        "when": when,
        "why": why,
        "evidence": evidence,
        "command": command,
        "precondition": precondition,
    }


def _proactive(
    branch: str, when: str, why: str, evidence: str, not_before: str
) -> dict[str, str]:
    return {
        "branch": branch,
        "when": when,
        "why": why,
        "evidence": evidence,
        "not_before": not_before,
    }


def _reference_evidence(facts: dict[str, Any]) -> str:
    source = facts["evidence"]["source"]
    output = facts["evidence"]["output"]
    singular = [
        item
        for item in (facts["evidence"].get("guide"), facts["evidence"].get("findings"))
        if item is not None
    ]
    tokens = [item["artifact_id"] for item in source + output + singular]
    return ", ".join(tokens) if tokens else "brak zarejestrowanego artefaktu"


def _refresh_handoff(
    facts: dict[str, Any], kind: str, rule: str, *, required_action: str
) -> dict[str, Any]:
    refresh: dict[str, Any] = {
        "kind": kind,
        "required_action": required_action,
        "confirmation": "NEEDS_REFRESH_CONFIRMATION",
        "rule": rule,
        "proof": facts["refresh_proof"],
    }
    if facts["invocation"]["interaction"] == "interactive" and kind != "parallel":
        refresh["question"] = REFRESH_QUESTION
    return refresh


def _primary_blocked(blocker: str) -> dict[str, str]:
    return _action(
        "unblock",
        "teraz",
        "wynik końcowy ma status `blocked`",
        blocker,
        "usuń nazwany bloker",
        "nie zaczynaj kolejnego etapu",
    )


def _primary_request_stale(
    facts: dict[str, Any], evidence: str
) -> tuple[dict[str, str], dict[str, Any]]:
    refresh = _refresh_handoff(
        facts,
        "request_stale",
        "po potwierdzeniu sprawdź ponownie dokładnie ten sam zestaw danych bez dopisywania zdarzeń",
        required_action="refresh_same_request",
    )
    return (
        _action(
            "refresh_request",
            "po potwierdzeniu",
            "żądanie jest nieaktualne, a nie kod",
            evidence,
            "ponownie rozstrzygnij ten sam niezmienny zestaw danych",
            "nie zmieniaj źródła ani zakresu przypadków",
        ),
        refresh,
    )


def _primary_code_moved(
    facts: dict[str, Any], evidence: str
) -> tuple[dict[str, str], dict[str, Any]]:
    refresh = _refresh_handoff(
        facts,
        "code_moved",
        "najpierw zweryfikuj migawkę; `manual_hotfix` wyłącznie po zgodzie",
        required_action="record_manual_hotfix_then_preflight",
    )
    return (
        _action(
            "confirm_manual_hotfix",
            "po potwierdzeniu",
            "pojedyncze czoło grafu nie opisuje zweryfikowanego ruchu kodu",
            evidence,
            "udokumentuj ruch i ponów tę samą kontrolę wstępną",
            "nie zapisuj przed zgodą",
        ),
        refresh,
    )


def _primary_carried_forward(
    facts: dict[str, Any], evidence: str
) -> tuple[dict[str, str], dict[str, Any]]:
    refresh = _refresh_handoff(
        facts,
        "carried_forward",
        "odbuduj dokładne żądanie z aktualnych niezmiennych faktów",
        required_action="rebuild_same_request",
    )
    return (
        _action(
            "rebuild_carried_forward",
            "po potwierdzeniu",
            "źródło zostało legalnie przeniesione",
            evidence,
            "odbuduj przekazanie i uruchom tę samą kontrolę wstępną",
            "nie kopiuj starego identyfikatora zmiany",
        ),
        refresh,
    )


def _primary_parallel(
    facts: dict[str, Any], evidence: str
) -> tuple[dict[str, str], dict[str, Any]]:
    refresh = _refresh_handoff(
        facts,
        "parallel",
        "wymagane jest uzgodnienie, nie zwykłe odświeżenie",
        required_action="reconcile",
    )
    return (
        _action(
            "reconcile",
            "po potwierdzeniu",
            "graf ma równoległe czoła",
            evidence,
            "przygotuj uzgodnienie",
            "nie wybieraj jednego czoła samodzielnie",
        ),
        refresh,
    )


def _primary_uncontinuable(blocker: str) -> dict[str, str]:
    return _action(
        "fresh_source_or_unblock",
        "teraz",
        "aktualnego wejścia nie można kontynuować",
        blocker,
        "uzyskaj nazwane źródło lub warunek wstępny",
        "nie odświeżaj przez podmianę źródła",
    )


def _primary_graph_lint(graph: dict[str, Any]) -> dict[str, str]:
    return _action(
        "repair_graph_lint",
        "teraz",
        "kontrola grafu nie potwierdza kompletnego stanu",
        graph["lint"],
        "usuń nazwany bloker kontroli grafu i ponów tę samą kontrolę wstępną",
        "nie planuj ani nie rozpoczynaj implementacji na niekompletnym grafie",
    )


def _primary_goal(facts: dict[str, Any], evidence: str) -> dict[str, str]:
    return _action(
        "goal_condition",
        "po własnych kontrolach",
        "tryb celu ma już wygenerowany warunek",
        evidence,
        facts["invocation"]["goal_condition"],
        "nie uruchamiaj automatycznie",
    )


def _primary_impl_verify(evidence: str) -> dict[str, str]:
    return _action(
        "impl_verify",
        "teraz",
        "zintegrowana próba ma jedynie status `unverified`",
        evidence,
        "/impl-verify z dokładnym planem, próbą i odniesieniem",
        "impl-verify jest jedyną ścieżką zamknięcia",
    )


def _primary_follow_findings(evidence: str) -> dict[str, str]:
    return _action(
        "follow_findings",
        "teraz",
        "pełny, dobrowolnie wybrany zestaw ustaleń jest jawny",
        evidence,
        "/impl-guide --follow-findings z tym dokładnym zestawem",
        "nie twórz pliku pobocznego ani syntetycznego planu",
    )


def _primary_impl_guide(evidence: str) -> dict[str, str]:
    return _action(
        "impl_guide",
        "teraz",
        "jedno nadające się do działania źródło jest dokładnie wskazane",
        evidence,
        "/impl-guide z dokładnym potwierdzeniem źródła",
        "nie używaj ścieżki bez potwierdzenia",
    )


def _primary_start_impl(evidence: str) -> dict[str, str]:
    return _action(
        "start_impl",
        "teraz",
        "zarejestrowany plan nie ma jeszcze próby",
        evidence,
        "/start-impl z dokładnym potwierdzeniem planu",
        "najpierw aktualne rozstrzygnięcie i kontrola",
    )


def _primary_coverage_index(evidence: str) -> dict[str, str]:
    return _action(
        "coverage_index",
        "teraz",
        "kilka zestawów źródeł wymaga rozdzielenia",
        evidence,
        "przygotuj indeks pokrycia i osobne przekazania",
        "nie łącz ich w jeden zwykły plan",
    )


def _primary_scoped_review(evidence: str) -> dict[str, str]:
    return _action(
        "scoped_review",
        "teraz",
        "brak uprawnienia grafu albo niepełne pokrycie korzenia",
        evidence,
        "uruchom wskazany przegląd częściowy lub pełny",
        "nie wymyślaj artefaktu ani tożsamości grafu",
    )


def _primary_next_cycle(evidence: str) -> dict[str, str]:
    return _action(
        "next_cycle",
        "przy następnym uzasadnionym cyklu",
        "zakres ma status `verified` i nie ma otwartego sygnału",
        evidence,
        "zachowaj warunek na kolejny przegląd",
        "nie generuj rytualnego przeglądu",
    )


def _primary_preserve_open_scope(evidence: str) -> dict[str, str]:
    return _action(
        "preserve_open_scope",
        "teraz",
        "granica zakresu nadal zawiera pracę, dowody albo przypadki bez niezależnego potwierdzenia",
        evidence,
        "uruchom dokładną kontrolę wstępną dla nazwanej otwartej ścieżki",
        "nie deklaruj częściowej pracy jako `verified` ani nie przechodź do kolejnego cyklu",
    )


def _select_primary(
    facts: dict[str, Any], evidence: str
) -> tuple[dict[str, str], dict[str, Any] | None]:
    """Apply the ordered, side-effect-free primary-route decision table."""

    terminal = facts["terminal"]
    boundary = facts["boundary"]
    routing = facts["routing"]
    graph = facts["evidence"].get("graph")
    state = terminal["state"]
    blocker = terminal.get("blocker", "brak podanego blokera")
    if terminal["outcome"] == "blocked":
        return _primary_blocked(blocker), None
    if state == "request_stale":
        return _primary_request_stale(facts, evidence)
    if state == "code_moved":
        return _primary_code_moved(facts, evidence)
    if state == "carried_forward":
        return _primary_carried_forward(facts, evidence)
    if state == "parallel":
        return _primary_parallel(facts, evidence)
    if state in {"changed_source", "missing_prerequisite", "invalid", "unavailable"}:
        return _primary_uncontinuable(blocker), None
    if graph is not None and graph["lint"] != "complete":
        return _primary_graph_lint(graph), None
    if facts["invocation"]["mode"] == "goal":
        return _primary_goal(facts, evidence), None
    if (
        boundary["work"] == "implemented"
        and boundary["integration"] == "integrated"
        and boundary["evidence"] == "unverified"
    ):
        return _primary_impl_verify(evidence), None
    if routing["verification_findings"] and routing["full_findings_opt_in"]:
        return _primary_follow_findings(evidence), None
    if routing["source_actionable"]:
        return _primary_impl_guide(evidence), None
    if routing["guide_ready"] and not routing["attempt_exists"]:
        return _primary_start_impl(evidence), None
    if routing["source_count"] > 1:
        return _primary_coverage_index(evidence), None
    if state == "graphless" or routing["partial_root"]:
        return _primary_scoped_review(evidence), None
    if (
        boundary["work"] == "verified"
        and boundary["integration"] in {"integrated", "not_applicable"}
        and boundary["evidence"] == "verified"
        and not boundary["selected_cases"]
        and not boundary["outstanding_cases"]
        and not boundary["new_cases"]
    ):
        return _primary_next_cycle(evidence), None
    return _primary_preserve_open_scope(evidence), None


def _proactive_deferred_assurance(
    primary: dict[str, str], evidence: str
) -> dict[str, str]:
    return _proactive(
        "deferred_assurance",
        "po odblokowaniu",
        "najpierw musi istnieć prawidłowe wejście",
        evidence,
        primary["precondition"],
    )


def _proactive_after_goal(evidence: str) -> dict[str, str]:
    return _proactive(
        "deferred_after_goal",
        "po terminalnym sukcesie albo stopie /goal",
        "nie wyprzedzaj mechanizmu /goal",
        evidence,
        "zakończ /goal i potwierdź jego granicę zakresu",
    )


def _proactive_after_verify(routing: dict[str, Any], evidence: str) -> dict[str, str]:
    if routing["partial_root"]:
        return _proactive(
            "scoped_review",
            "po niezależnej weryfikacji",
            "ostrzeżenie o niepełnym korzeniu wskazuje konkretną lukę pokrycia",
            evidence,
            "weryfikacja musi być zakończona, a zakres musi pozostać jawny",
        )
    if routing["comparable_review"] and routing["code_moved_since_review"]:
        return _proactive(
            "redo_review",
            "po niezależnej weryfikacji",
            "istnieje porównywalny punkt odniesienia i ruch kodu",
            evidence,
            "weryfikacja musi być zakończona",
        )
    if routing["review_signal"] != "none":
        return _proactive(
            "scoped_review",
            "po niezależnej weryfikacji",
            "zakres sygnalizuje konkretną lukę",
            evidence,
            "weryfikacja musi być zakończona",
        )
    return _proactive(
        "next_cycle_review",
        "przy następnym sygnale zakresu",
        "brak podstaw do rytualnego ponownego przeglądu",
        evidence,
        "pojawia się mierzalna luka",
    )


def _proactive_active_backlog(evidence: str) -> dict[str, str]:
    return _proactive(
        "active_backlog",
        "po działaniu podstawowym",
        "pełny zestaw towarzyszący jest jawnie dostępny",
        evidence,
        "zachowaj kompletny spis",
    )


def _proactive_review_signal(evidence: str) -> dict[str, str]:
    return _proactive(
        "scoped_review",
        "po działaniu podstawowym",
        "fakty wskazują konkretny zakres przeglądu",
        evidence,
        "działanie podstawowe musi zachować pochodzenie",
    )


def _proactive_open_threads(evidence: str) -> dict[str, str]:
    return _proactive(
        "open_threads",
        "po działaniu podstawowym",
        "ponownie wyprowadzony przegląd nie scala źródeł ani nie planuje",
        evidence,
        "uruchom jako uzgodnienie, nie jako łączenie",
    )


def _proactive_no_extra_action(evidence: str) -> dict[str, str]:
    return _proactive(
        "no_extra_action",
        "dopiero po nowym mierzalnym sygnale",
        "brak dowodu, że kolejny przegląd lub spis jest teraz potrzebny",
        evidence,
        "pojawi się konkretny zakres, ruch kodu albo potrzeba spisu",
    )


def _select_proactive(
    primary: dict[str, str], routing: dict[str, Any], evidence: str
) -> dict[str, str]:
    """Choose the advisory follow-up without changing the primary decision."""

    if primary["branch"] in {
        "unblock",
        "fresh_source_or_unblock",
        "refresh_request",
        "confirm_manual_hotfix",
        "rebuild_carried_forward",
        "reconcile",
        "repair_graph_lint",
        "preserve_open_scope",
    }:
        return _proactive_deferred_assurance(primary, evidence)
    if primary["branch"] == "goal_condition":
        return _proactive_after_goal(evidence)
    if primary["branch"] == "impl_verify":
        return _proactive_after_verify(routing, evidence)
    if (
        routing["active_backlog_complete_companion"]
        and routing["active_backlog_opt_in"]
    ):
        return _proactive_active_backlog(evidence)
    if routing["review_signal"] != "none":
        return _proactive_review_signal(evidence)
    if routing["open_threads_census_needed"]:
        return _proactive_open_threads(evidence)
    return _proactive_no_extra_action(evidence)


def _route_validated_terminal(facts: dict[str, Any]) -> dict[str, Any]:
    """Route already normalized facts without revalidating or writing state."""

    evidence = _reference_evidence(facts)
    primary, refresh = _select_primary(facts, evidence)
    result: dict[str, Any] = {
        "primary": primary,
        "proactive": _select_proactive(primary, facts["routing"], evidence),
    }
    if refresh is not None:
        result["refresh"] = refresh
    return result


def route_terminal(facts: object) -> dict[str, Any]:
    """Choose exactly one lawful primary and one advisory proactive branch."""

    return _route_validated_terminal(validate_terminal_facts(facts))


def _display_literal(value: str) -> str:
    """Render caller prose as JSON text so it remains data in Markdown output."""

    return json.dumps(value, ensure_ascii=False)


def _format_ref_set(ref_set: list[dict[str, str]]) -> str:
    return ", ".join(
        "`{repo_id}/{component}: head={head}; tree={tree}; content={content_digest}`".format(
            **row
        )
        for row in ref_set
    )


def _format_refs(label: str, refs: list[dict[str, Any]]) -> list[str]:
    if not refs:
        return [f"- {label}: brak"]
    return [
        f"- {label}: `{item['artifact_id']}` `{item['digest']}` `{item['run_id']}` "
        f"`{item['document_ref']}`; ref set: {_format_ref_set(item['ref_set'])}"
        for item in refs
    ]


def _format_cases(label: str, cases: list[str]) -> str:
    return f"- {label}: " + (
        ", ".join(f"`{item}`" for item in cases) if cases else "brak"
    )


def _render_handoff(facts: dict[str, Any], routing: dict[str, Any]) -> str:
    evidence = facts["evidence"]
    boundary = facts["boundary"]
    terminal = facts["terminal"]
    lines = [
        "Kontynuuj wyłącznie na podstawie poniższych faktów terminalnych.",
        f"- Projekt: {_display_literal(facts['context']['project'])}; repozytorium: `{facts['context']['repository']}`",
        f"- Wynik: `{terminal['outcome']}`; stan: `{terminal['state']}`",
    ]
    if "vault_context" in facts["context"]:
        lines.append(f"- Kontekst pamięci: `{facts['context']['vault_context']}`")
    if "blocker" in terminal:
        lines.append(f"- Bloker: {_display_literal(terminal['blocker'])}")
    lines.extend(_format_refs("Źródło", evidence["source"]))
    lines.extend(_format_refs("Wynik", evidence["output"]))
    if "guide" in evidence:
        lines.extend(_format_refs("Plan", [evidence["guide"]]))
    if "findings" in evidence:
        lines.extend(_format_refs("Ustalenia", [evidence["findings"]]))
    graph = evidence.get("graph")
    if graph is None:
        lines.append("- Graf: brak — nie twórz ani nie zakładaj tożsamości grafu.")
    else:
        lines.extend(
            [
                f"- Czoło grafu: {', '.join(f'`{item}`' for item in graph['frontier'])}",
                f"- Kontrola grafu: `{graph['lint']}`",
                "- Zestaw odniesień: " + _format_ref_set(graph["ref_set"]),
                "- Kontrole jakości: "
                + (
                    "; ".join(_display_literal(item) for item in graph["quality"])
                    or "brak"
                ),
            ]
        )
    lines.extend(
        [
            f"- Granica zakresu: praca `{boundary['work']}`, integracja `{boundary['integration']}`, dowody `{boundary['evidence']}`, wydanie `{boundary['release']}`",
            _format_cases("Próby", boundary["attempt_ids"]),
            _format_cases("Wybrane przypadki", boundary["selected_cases"]),
            _format_cases("Pozostałe przypadki", boundary["outstanding_cases"]),
            _format_cases("Nowe przypadki", boundary["new_cases"]),
            "",
        ]
    )
    primary = routing["primary"]
    if primary["branch"] == "goal_condition":
        lines.append(
            "Działanie podstawowe — `goal_condition`: skopiuj warunek dosłownie."
        )
        lines.append("Warunek /goal jako literalny blok:")
        lines.extend(f"    {line}" for line in primary["command"].splitlines())
    else:
        lines.append(
            f"Działanie podstawowe — `{primary['branch']}`: {primary['command']}"
        )
    lines.extend(
        [
            f"Dlaczego: {primary['why']}. Warunek: {primary['precondition']}.",
            f"Rekomendacja proaktywna — `{routing['proactive']['branch']}`: {routing['proactive']['why']}. Nie wcześniej niż: {routing['proactive']['not_before']}.",
        ]
    )
    if "refresh" in routing:
        refresh = routing["refresh"]
        if "question" in refresh:
            lines.append(f"{refresh['question']} {refresh['rule']}")
        else:
            lines.append(
                f"Wymagane potwierdzenie: `{refresh['confirmation']}`; "
                f"działanie `{refresh['required_action']}`. {refresh['rule']}"
            )
        proof = refresh["proof"]
        lines.append(
            "- Dowód odświeżenia: czoła "
            + ", ".join(f"`{head}`" for head in proof["graph_heads"])
            + "; oczekiwane "
            + _format_ref_set(proof["expected_ref_set"])
            + "; faktyczne "
            + _format_ref_set(proof["actual_ref_set"])
        )
    lines.extend(
        [
            "",
            "Najpierw uruchom wymaganą aktualną kontrolę faktów albo nazwaną kontrolę wstępną. Nie używaj `latest`, `HEAD`, ścieżki jako tożsamości ani `artifact://`.",
            "Nie zmieniaj zapieczętowanych artefaktów, nie otwieraj ani nie zamykaj przypadków ręcznie, nie łącz wielu źródeł w jeden zwykły plan i nie wykonuj tej rekomendacji automatycznie.",
        ]
    )
    return "\n".join(lines)


def prepare_terminal_continuation(raw: object) -> dict[str, Any]:
    """Return the canonical, side-effect-free payload consumed by the writer."""

    facts = validate_terminal_facts(raw)
    routing = _route_validated_terminal(facts)
    identity_input = {"contract": CONTRACT_VERSION, "facts": facts}
    identity_digest = hashlib.sha256(
        _canonical(identity_input).encode("utf-8")
    ).hexdigest()
    continuation_id = f"tc_{identity_digest[:20]}"
    terminal_key = f"sha256:{identity_digest}"
    match = _TIMESTAMP.fullmatch(facts["invocation"]["occurred_at"])
    if match is None:  # validate_terminal_facts has already ruled this out.
        raise TerminalContinuationError("INVALID_TIMESTAMP", "invocation.occurred_at")
    stamp = "".join(match.groups()[:3]) + "-" + "".join(match.groups()[3:]) + "Z"
    filename_key = f"{stamp}-{facts['invocation']['skill']}-{continuation_id}"
    handoff = _render_handoff(facts, routing)
    digest = handoff_digest(handoff)
    record = {
        "continuation_contract": CONTRACT_VERSION,
        "continuation_id": continuation_id,
        "terminal_key": terminal_key,
        "filename_key": filename_key,
        "identity_digest": terminal_key,
        "handoff_digest": digest,
        "memory_write": MEMORY_WRITE_PENDING,
        "handoff_delivery": HANDOFF_DELIVERY_UNOBSERVED,
        "occurred_at": facts["invocation"]["occurred_at"],
        "invocation": facts["invocation"],
        "terminal": facts["terminal"],
        "context": facts["context"],
        "evidence": facts["evidence"],
        "boundary": facts["boundary"],
        "routing": routing,
        "handoff": handoff,
    }
    return {
        "contract": CONTRACT_VERSION,
        "continuation_id": continuation_id,
        "terminal_key": terminal_key,
        "filename_stamp": stamp,
        "filename_key": filename_key,
        "handoff": handoff,
        "handoff_digest": digest,
        "memory_write": MEMORY_WRITE_PENDING,
        "handoff_delivery": HANDOFF_DELIVERY_UNOBSERVED,
        "facts": facts,
        "routing": routing,
        "record": record,
    }


def validate_prepared_terminal_continuation(value: object) -> dict[str, Any]:
    """Return a normalized prepared payload only when every canonical byte matches.

    Consumers receive the complete output of :func:`prepare_terminal_continuation`,
    never a partially trusted ``record`` or a caller-composed object.  The
    comparison covers the full canonical JSON payload, including duplicated
    identity and handoff fields, so any changed, missing, or additional field
    fails before a writer or renderer can perform I/O.
    """

    supplied = _require_mapping(value, "prepared")
    _reject_unknown(supplied, set(_PREPARED_PAYLOAD_FIELDS), "prepared")
    if set(supplied) != _PREPARED_PAYLOAD_FIELDS:
        raise TerminalContinuationError("INCOMPLETE_PREPARED_PAYLOAD", "prepared")
    try:
        supplied_bytes = _canonical(supplied).encode("utf-8")
    except (TypeError, ValueError, RecursionError) as error:
        raise TerminalContinuationError(
            "NON_JSON_PREPARED_PAYLOAD", "prepared"
        ) from error
    if len(supplied_bytes) > MAX_PREPARED_PAYLOAD_BYTES:
        raise TerminalContinuationError(
            "PREPARED_PAYLOAD_TOO_LARGE", str(MAX_PREPARED_PAYLOAD_BYTES)
        )

    expected = prepare_terminal_continuation(supplied["facts"])
    expected_bytes = _canonical(expected).encode("utf-8")
    if supplied_bytes != expected_bytes:
        raise TerminalContinuationError("PREPARED_PAYLOAD_MISMATCH", "prepared")
    return expected
