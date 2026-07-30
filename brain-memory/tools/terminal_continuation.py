"""Pure, deterministic terminal-continuation routing.

This module deliberately has no filesystem, process, network, or graph-writer
dependency.  A caller gives it bounded terminal facts; it returns an advisory
handoff and a record payload that a separate local writer may persist.
"""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any, Final


CONTRACT_VERSION: Final = 2
REFRESH_QUESTION: Final = "Czy odświeżyć ten stan i kontynuować?"
MAX_PAYLOAD_BYTES: Final = 16 * 1024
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


def _require_string(
    value: object,
    where: str,
    *,
    allow_shell_text: bool = False,
    allow_goal_command: bool = False,
    allow_dynamic_reference: bool = False,
    maximum_bytes: int = MAX_TEXT_BYTES,
    allow_newlines: bool = False,
) -> str:
    if not isinstance(value, str) or not value.strip():
        raise TerminalContinuationError("INVALID_TEXT", where)
    encoded = value.encode("utf-8")
    if len(encoded) > maximum_bytes:
        raise TerminalContinuationError("TEXT_TOO_LARGE", where)
    if not allow_newlines and any(character in value for character in "\r\n\x00"):
        raise TerminalContinuationError("CONTROL_TEXT_FORBIDDEN", where)
    lowered = value.lower()
    is_goal_command = allow_goal_command and value.startswith("/goal")
    if (
        "artifact://" in lowered
        or (value.startswith(("/", "~", "file:")) and not is_goal_command)
        or "../" in value
    ):
        raise TerminalContinuationError("NON_PORTABLE_REFERENCE", where)
    if not allow_dynamic_reference and (
        re.search(r"\blatest\b", lowered) or value == "HEAD"
    ):
        raise TerminalContinuationError("DYNAMIC_REFERENCE", where)
    if not allow_shell_text and ("$(`" in value or "$(" in value):
        raise TerminalContinuationError("SHELL_SHAPED_IDENTITY", where)
    return value


def _require_literal_text(
    value: object, where: str, *, allow_shell_text: bool = False
) -> str:
    """Accept short display data, never a report body, event object, or transcript."""

    text = _require_string(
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

    text = _require_string(
        value,
        where,
        allow_shell_text=True,
        allow_goal_command=True,
        allow_dynamic_reference=True,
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
    text = _require_string(value, where)
    if not _IDENTIFIER.fullmatch(text):
        raise TerminalContinuationError("INVALID_IDENTIFIER", where)
    return text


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
    component = _require_string(value, where)
    if (
        component in {".", ".."}
        or component.startswith("/")
        or ".." in component.split("/")
        or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,127}", component)
    ):
        raise TerminalContinuationError("INVALID_COMPONENT", where)
    return component


def _require_repository_key(value: object, where: str) -> str:
    repository = _require_string(value, where)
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
        _require_identifier(item, where) for item in _require_list(value, where, limit)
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
    artifact_id = _require_identifier(raw["artifact_id"], f"{where}.artifact_id")
    digest = _require_digest(raw["digest"], f"{where}.digest")
    run_id = _require_identifier(raw["run_id"], f"{where}.run_id")
    document_ref = _require_string(raw["document_ref"], f"{where}.document_ref")
    repository_id = _require_identifier(raw["repository_id"], f"{where}.repository_id")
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
                "repo_id": _require_identifier(row["repo_id"], f"{row_where}.repo_id"),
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
        _require_identifier(item, "refresh_proof.graph_heads")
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
        _require_identifier(item, "evidence.graph.frontier") for item in frontier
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


def validate_terminal_facts(raw: object) -> dict[str, Any]:
    """Validate and canonically normalize the sole allowed router input."""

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

    invocation_raw = _require_mapping(root["invocation"], "invocation")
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
    skill = _require_identifier(invocation_raw["skill"], "invocation.skill")
    mode = _require_enum(invocation_raw["mode"], _MODES, "invocation.mode")
    invocation_key = _require_identifier(
        invocation_raw["invocation_key"], "invocation.invocation_key"
    )
    interaction = _require_enum(
        invocation_raw["interaction"], _INTERACTIONS, "invocation.interaction"
    )
    occurred_at = _require_string(
        invocation_raw["occurred_at"], "invocation.occurred_at"
    )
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

    terminal_raw = _require_mapping(root["terminal"], "terminal")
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

    context_raw = _require_mapping(root["context"], "context")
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
        vault_context = _require_string(
            context_raw["vault_context"], "context.vault_context"
        )
        if not _VAULT_REF.fullmatch(vault_context):
            raise TerminalContinuationError(
                "INVALID_VAULT_REFERENCE", "context.vault_context"
            )
        context["vault_context"] = vault_context

    evidence_raw = _require_mapping(root["evidence"], "evidence")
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
    refresh_proof = root.get("refresh_proof")
    if terminal_state in _REFRESH_STATES:
        if refresh_proof is None:
            raise TerminalContinuationError("REFRESH_PROOF_REQUIRED", "refresh_proof")
        refresh_proof = _require_refresh_proof(
            refresh_proof, terminal_state, graph, source
        )
    elif refresh_proof is not None:
        raise TerminalContinuationError("UNEXPECTED_REFRESH_PROOF", "refresh_proof")

    boundary_raw = _require_mapping(root["boundary"], "boundary")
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

    routing_raw = _require_mapping(root["routing"], "routing")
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

    invocation: dict[str, str] = {
        "skill": skill,
        "mode": mode,
        "invocation_key": invocation_key,
        "interaction": interaction,
        "occurred_at": occurred_at,
    }
    if goal_condition is not None:
        invocation["goal_condition"] = goal_condition
    terminal: dict[str, str] = {"outcome": outcome, "state": terminal_state}
    if blocker is not None:
        terminal["blocker"] = blocker
    evidence: dict[str, Any] = {"source": source, "output": output}
    if guide is not None:
        evidence["guide"] = guide
    if findings is not None:
        evidence["findings"] = findings
    if graph is not None:
        evidence["graph"] = graph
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


def route_terminal(facts: object) -> dict[str, Any]:
    """Choose exactly one lawful primary and one advisory proactive branch."""

    validated = validate_terminal_facts(facts)
    terminal = validated["terminal"]
    boundary = validated["boundary"]
    routing = validated["routing"]
    graph = validated["evidence"].get("graph")
    state = terminal["state"]
    blocker = terminal.get("blocker", "brak podanego blokera")
    evidence = _reference_evidence(validated)
    refresh: dict[str, Any] | None = None

    if terminal["outcome"] == "blocked":
        primary = _action(
            "unblock",
            "teraz",
            "wynik terminalny jest blocked",
            blocker,
            "usunąć nazwany blocker",
            "nie zaczynaj kolejnej fazy",
        )
    elif state == "request_stale":
        refresh = _refresh_handoff(
            validated,
            "request_stale",
            "po potwierdzeniu ponów dokładnie ten sam resolver bez appendu",
            required_action="refresh_same_request",
        )
        primary = _action(
            "refresh_request",
            "po potwierdzeniu",
            "żądanie jest stale, a nie kod",
            evidence,
            "ponownie rozwiązać ten sam immutable input",
            "nie zmieniaj źródła ani case scope",
        )
    elif state == "code_moved":
        refresh = _refresh_handoff(
            validated,
            "code_moved",
            "najpierw zweryfikuj snapshot; manual_hotfix wyłącznie po zgodzie",
            required_action="record_manual_hotfix_then_preflight",
        )
        primary = _action(
            "confirm_manual_hotfix",
            "po potwierdzeniu",
            "jeden graph head nie opisuje zweryfikowanego ruchu kodu",
            evidence,
            "udokumentować ruch i ponowić ten sam preflight",
            "nie zapisuj przed zgodą",
        )
    elif state == "carried_forward":
        refresh = _refresh_handoff(
            validated,
            "carried_forward",
            "odbuduj dokładny request z aktualnych immutable facts",
            required_action="rebuild_same_request",
        )
        primary = _action(
            "rebuild_carried_forward",
            "po potwierdzeniu",
            "źródło zostało legalnie przeniesione",
            evidence,
            "odbudować handoff i uruchomić ten sam preflight",
            "nie kopiuj starego headu",
        )
    elif state == "parallel":
        refresh = _refresh_handoff(
            validated,
            "parallel",
            "wymagana reconciliation, nie zwykłe odświeżenie",
            required_action="reconcile",
        )
        primary = _action(
            "reconcile",
            "po potwierdzeniu",
            "graph ma równoległe heady",
            evidence,
            "przygotować reconciliation",
            "nie wybieraj jednego heada samodzielnie",
        )
    elif state in {"changed_source", "missing_prerequisite", "invalid", "unavailable"}:
        primary = _action(
            "fresh_source_or_unblock",
            "teraz",
            "aktualny input nie jest kontynuowalny",
            blocker,
            "uzyskać nazwane źródło lub prerequisite",
            "nie odświeżaj przez podmianę źródła",
        )
    elif graph is not None and graph["lint"] != "complete":
        primary = _action(
            "repair_graph_lint",
            "teraz",
            "graph lint nie potwierdza kompletnego stanu",
            graph["lint"],
            "usunąć named graph-lint blocker i ponowić ten sam preflight",
            "nie planuj ani nie rozpoczynaj implementacji na niekompletnym graphie",
        )
    elif validated["invocation"]["mode"] == "goal":
        primary = _action(
            "goal_condition",
            "po własnych gate’ach",
            "goal mode ma już wygenerowany warunek",
            evidence,
            validated["invocation"]["goal_condition"],
            "nie uruchamiaj automatycznie",
        )
    elif (
        boundary["work"] == "implemented"
        and boundary["integration"] == "integrated"
        and boundary["evidence"] == "unverified"
    ):
        primary = _action(
            "impl_verify",
            "teraz",
            "zintegrowana próba jest tylko unverified",
            evidence,
            "/impl-verify z dokładnym guide/attempt/ref",
            "impl-verify jest jedyną ścieżką closure",
        )
    elif routing["verification_findings"] and routing["full_findings_opt_in"]:
        primary = _action(
            "follow_findings",
            "teraz",
            "pełny opt-in findings set jest jawny",
            evidence,
            "/impl-guide --follow-findings z tym exact set",
            "nie twórz sidecaru ani syntetycznej guide",
        )
    elif routing["source_actionable"]:
        primary = _action(
            "impl_guide",
            "teraz",
            "jeden actionable source jest dokładnie wskazany",
            evidence,
            "/impl-guide z exact source receipt",
            "nie używaj ścieżki bez receipt",
        )
    elif routing["guide_ready"] and not routing["attempt_exists"]:
        primary = _action(
            "start_impl",
            "teraz",
            "zarejestrowany guide nie ma jeszcze próby",
            evidence,
            "/start-impl z exact guide receipt",
            "najpierw świeży resolver/lint",
        )
    elif routing["source_count"] > 1:
        primary = _action(
            "coverage_index",
            "teraz",
            "kilka source tuples wymaga rozdzielenia",
            evidence,
            "przygotować coverage index i osobne handoffy",
            "nie łącz ich w zwykłą guide",
        )
    elif state == "graphless" or routing["partial_root"]:
        primary = _action(
            "scoped_review",
            "teraz",
            "brak graph authority albo partial-root gap",
            evidence,
            "uruchomić wskazany scoped/full review",
            "nie wymyślaj artifactu ani graph identity",
        )
    elif (
        boundary["work"] == "verified"
        and boundary["integration"] in {"integrated", "not_applicable"}
        and boundary["evidence"] == "verified"
        and not boundary["selected_cases"]
        and not boundary["outstanding_cases"]
        and not boundary["new_cases"]
    ):
        primary = _action(
            "next_cycle",
            "przy następnym uzasadnionym cyklu",
            "zakres jest verified i nie ma otwartego sygnału",
            evidence,
            "zachować condition dla kolejnego review",
            "nie generuj rytualnego review",
        )
    else:
        primary = _action(
            "preserve_open_scope",
            "teraz",
            "boundary nadal zawiera pracę, evidence albo cases bez niezależnego potwierdzenia",
            evidence,
            "uruchomić dokładny preflight dla nazwanej otwartej ścieżki",
            "nie deklaruj scoped work jako verified ani nie przechodź do next cycle",
        )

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
        proactive = _proactive(
            "deferred_assurance",
            "po odblokowaniu",
            "najpierw musi istnieć lawful input",
            evidence,
            primary["precondition"],
        )
    elif primary["branch"] == "goal_condition":
        proactive = _proactive(
            "deferred_after_goal",
            "po terminalnym sukcesie albo stopie /goal",
            "nie wyprzedzaj orchestratora",
            evidence,
            "zakończ /goal i potwierdź jego boundary",
        )
    elif primary["branch"] == "impl_verify":
        if routing["partial_root"]:
            proactive = _proactive(
                "scoped_review",
                "po independent verify",
                "partial-root warning wskazuje konkretną lukę pokrycia",
                evidence,
                "verify musi być zakończony i scope musi pozostać jawny",
            )
        elif routing["comparable_review"] and routing["code_moved_since_review"]:
            proactive = _proactive(
                "redo_review",
                "po independent verify",
                "jest porównywalny baseline i ruch kodu",
                evidence,
                "verify musi być zakończony",
            )
        elif routing["review_signal"] != "none":
            proactive = _proactive(
                "scoped_review",
                "po independent verify",
                "zakres sygnalizuje konkretną lukę",
                evidence,
                "verify musi być zakończony",
            )
        else:
            proactive = _proactive(
                "next_cycle_review",
                "przy następnym scope signal",
                "brak podstaw do rytualnego redo",
                evidence,
                "pojawia się mierzalna luka",
            )
    elif (
        routing["active_backlog_complete_companion"]
        and routing["active_backlog_opt_in"]
    ):
        proactive = _proactive(
            "active_backlog",
            "po primary action",
            "pełny companion jest jawnie dostępny",
            evidence,
            "zachowaj kompletny census",
        )
    elif routing["review_signal"] != "none":
        proactive = _proactive(
            "scoped_review",
            "po primary action",
            "fakty wskazują konkretny review scope",
            evidence,
            "primary action musi zachować provenance",
        )
    elif routing["open_threads_census_needed"]:
        proactive = _proactive(
            "open_threads",
            "po primary action",
            "re-derived sweep nie scala źródeł ani nie planuje",
            evidence,
            "uruchom jako reconciliation, nie merger",
        )
    else:
        proactive = _proactive(
            "no_extra_action",
            "dopiero po nowym mierzalnym sygnale",
            "brak dowodu, że kolejny review lub census jest teraz potrzebny",
            evidence,
            "pojawi się konkretny scope, ruch kodu albo potrzeba census",
        )

    result: dict[str, Any] = {"primary": primary, "proactive": proactive}
    if refresh is not None:
        result["refresh"] = refresh
    return result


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
        lines.append(f"- Kontekst vaultu: `{facts['context']['vault_context']}`")
    if "blocker" in terminal:
        lines.append(f"- Bloker: {_display_literal(terminal['blocker'])}")
    lines.extend(_format_refs("Źródło", evidence["source"]))
    lines.extend(_format_refs("Wynik", evidence["output"]))
    if "guide" in evidence:
        lines.extend(_format_refs("Guide", [evidence["guide"]]))
    if "findings" in evidence:
        lines.extend(_format_refs("Findings", [evidence["findings"]]))
    graph = evidence.get("graph")
    if graph is None:
        lines.append("- Graph: brak — nie twórz ani nie zakładaj tożsamości graphu.")
    else:
        lines.extend(
            [
                f"- Graph frontier: {', '.join(f'`{item}`' for item in graph['frontier'])}",
                f"- Graph lint: `{graph['lint']}`",
                "- Ref set: " + _format_ref_set(graph["ref_set"]),
                "- Quality: "
                + (
                    "; ".join(_display_literal(item) for item in graph["quality"])
                    or "brak"
                ),
            ]
        )
    lines.extend(
        [
            f"- Boundary: work `{boundary['work']}`, integration `{boundary['integration']}`, evidence `{boundary['evidence']}`, release `{boundary['release']}`",
            _format_cases("Attempts", boundary["attempt_ids"]),
            _format_cases("Wybrane cases", boundary["selected_cases"]),
            _format_cases("Outstanding cases", boundary["outstanding_cases"]),
            _format_cases("Nowe cases", boundary["new_cases"]),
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
            "- Refresh proof: heads "
            + ", ".join(f"`{head}`" for head in proof["graph_heads"])
            + "; expected "
            + _format_ref_set(proof["expected_ref_set"])
            + "; actual "
            + _format_ref_set(proof["actual_ref_set"])
        )
    lines.extend(
        [
            "",
            "Najpierw uruchom wymagany świeży resolver/lint albo nazwany preflight. Nie używaj `latest`, `HEAD`, ścieżki jako tożsamości ani `artifact://`.",
            "Nie zmieniaj sealed artifacts, nie otwieraj ani nie zamykaj cases ręcznie, nie łącz wielu źródeł w jedną zwykłą guide i nie wykonuj tej rekomendacji automatycznie.",
        ]
    )
    return "\n".join(lines)


def prepare_terminal_continuation(raw: object) -> dict[str, Any]:
    """Return the canonical, side-effect-free payload consumed by the writer."""

    facts = validate_terminal_facts(raw)
    routing = route_terminal(facts)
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
