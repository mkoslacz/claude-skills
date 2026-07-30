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


CONTRACT_VERSION: Final = 1
REFRESH_QUESTION: Final = "Czy odświeżyć ten stan i kontynuować?"
MAX_PAYLOAD_BYTES: Final = 16 * 1024
MAX_TEXT_BYTES: Final = 2 * 1024
MAX_REFERENCES: Final = 16
MAX_CASES: Final = 64

_IDENTIFIER = re.compile(r"^[A-Za-z][A-Za-z0-9_.-]{1,127}$")
_CASE_IDENTIFIER = re.compile(r"^case_[a-f0-9]{24}$")
_DIGEST = re.compile(r"^sha256:[a-f0-9]{64}$")
_TIMESTAMP = re.compile(r"^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})Z$")
_REPOSITORY_REF = re.compile(r"^repo:[^@\s]+@sha256:[a-f0-9]{64}:[^\s]+$")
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


class TerminalContinuationError(ValueError):
    """A bounded, caller-safe refusal of untrusted terminal facts."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message


def _canonical(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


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
) -> str:
    if not isinstance(value, str) or not value.strip():
        raise TerminalContinuationError("INVALID_TEXT", where)
    encoded = value.encode("utf-8")
    if len(encoded) > MAX_TEXT_BYTES:
        raise TerminalContinuationError("TEXT_TOO_LARGE", where)
    lowered = value.lower()
    is_goal_command = allow_goal_command and value.startswith("/goal")
    if (
        "artifact://" in lowered
        or (value.startswith(("/", "~", "file:")) and not is_goal_command)
        or "../" in value
    ):
        raise TerminalContinuationError("NON_PORTABLE_REFERENCE", where)
    if re.search(r"\blatest\b", lowered) or value == "HEAD":
        raise TerminalContinuationError("DYNAMIC_REFERENCE", where)
    if not allow_shell_text and ("$(`" in value or "$(" in value):
        raise TerminalContinuationError("SHELL_SHAPED_IDENTITY", where)
    return value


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


def _require_reference(value: object, where: str) -> dict[str, str]:
    raw = _require_mapping(value, where)
    _reject_unknown(raw, {"artifact_id", "digest", "run_id", "document_ref"}, where)
    required = {"artifact_id", "digest", "run_id", "document_ref"}
    if set(raw) != required:
        raise TerminalContinuationError("INCOMPLETE_REFERENCE", where)
    artifact_id = _require_identifier(raw["artifact_id"], f"{where}.artifact_id")
    digest = _require_digest(raw["digest"], f"{where}.digest")
    run_id = _require_identifier(raw["run_id"], f"{where}.run_id")
    document_ref = _require_string(raw["document_ref"], f"{where}.document_ref")
    if not (
        _REPOSITORY_REF.fullmatch(document_ref) or _VAULT_REF.fullmatch(document_ref)
    ):
        raise TerminalContinuationError("INVALID_DOCUMENT_REFERENCE", where)
    return {
        "artifact_id": artifact_id,
        "digest": digest,
        "run_id": run_id,
        "document_ref": document_ref,
    }


def _require_refs(value: object, where: str) -> list[dict[str, str]]:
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


def _require_ref_set(value: object) -> list[dict[str, str]]:
    raw = _require_list(value, "evidence.graph.ref_set", MAX_REFERENCES)
    refs: list[dict[str, str]] = []
    for index, item in enumerate(raw):
        where = f"evidence.graph.ref_set[{index}]"
        row = _require_mapping(item, where)
        _reject_unknown(row, {"repo_id", "component", "head"}, where)
        if set(row) != {"repo_id", "component", "head"}:
            raise TerminalContinuationError("INCOMPLETE_REF_SET", where)
        repo_id = _require_identifier(row["repo_id"], f"{where}.repo_id")
        component = _require_identifier(row["component"], f"{where}.component")
        head = _require_digest(row["head"], f"{where}.head")
        refs.append({"repo_id": repo_id, "component": component, "head": head})
    keys = [(row["repo_id"], row["component"]) for row in refs]
    if len(keys) != len(set(keys)):
        raise TerminalContinuationError("DUPLICATE_REF_SET", "evidence.graph.ref_set")
    return sorted(refs, key=lambda item: (item["repo_id"], item["component"]))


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
        _require_string(item, "evidence.graph.quality", allow_shell_text=True)
        for item in quality_raw
    ]
    return {
        "frontier": sorted(normalized_frontier),
        "lint": lint,
        "ref_set": _require_ref_set(raw["ref_set"]),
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
        },
        "payload",
    )
    if set(root) != {
        "contract",
        "invocation",
        "terminal",
        "context",
        "evidence",
        "boundary",
        "routing",
    }:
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
        goal_condition = _require_string(
            goal_condition,
            "invocation.goal_condition",
            allow_shell_text=True,
            allow_goal_command=True,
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
        blocker = _require_string(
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
        "project": _require_string(context_raw["project"], "context.project"),
        "repository": _require_string(context_raw["repository"], "context.repository"),
    }
    if "vault_context" in context_raw:
        context["vault_context"] = _require_string(
            context_raw["vault_context"], "context.vault_context"
        )

    evidence_raw = _require_mapping(root["evidence"], "evidence")
    _reject_unknown(evidence_raw, {"source", "output", "graph"}, "evidence")
    if not {"source", "output"}.issubset(evidence_raw):
        raise TerminalContinuationError("INCOMPLETE_EVIDENCE", "evidence")
    source = _require_refs(evidence_raw["source"], "evidence.source")
    output = _require_refs(evidence_raw["output"], "evidence.output")
    graph = _require_graph(evidence_raw["graph"]) if "graph" in evidence_raw else None
    if terminal_state == "graphless" and graph is not None:
        raise TerminalContinuationError("GRAPHLESS_HAS_GRAPH", "evidence.graph")
    if terminal_state != "graphless" and graph is None:
        raise TerminalContinuationError("GRAPH_FACTS_REQUIRED", "evidence.graph")

    boundary_raw = _require_mapping(root["boundary"], "boundary")
    _reject_unknown(
        boundary_raw,
        {
            "work",
            "integration",
            "evidence",
            "release",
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

    routing_raw = _require_mapping(root["routing"], "routing")
    routing_required = {
        "source_count",
        "source_actionable",
        "guide_ready",
        "attempt_exists",
        "verification_findings",
        "full_findings_opt_in",
        "active_backlog_complete_companion",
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
    if routing["full_findings_opt_in"] and not routing["verification_findings"]:
        raise TerminalContinuationError(
            "OPT_IN_WITHOUT_FINDINGS", "routing.full_findings_opt_in"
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
    if graph is not None:
        evidence["graph"] = graph
    return {
        "contract": CONTRACT_VERSION,
        "invocation": invocation,
        "terminal": terminal,
        "context": context,
        "evidence": evidence,
        "boundary": boundary,
        "routing": routing,
    }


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
    tokens = [item["artifact_id"] for item in source + output]
    return ", ".join(tokens) if tokens else "brak zarejestrowanego artefaktu"


def route_terminal(facts: object) -> dict[str, Any]:
    """Choose exactly one lawful primary and one advisory proactive branch."""

    validated = validate_terminal_facts(facts)
    terminal = validated["terminal"]
    boundary = validated["boundary"]
    routing = validated["routing"]
    state = terminal["state"]
    blocker = terminal.get("blocker", "brak podanego blokera")
    evidence = _reference_evidence(validated)
    refresh: dict[str, str] | None = None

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
        refresh = {
            "kind": "request_stale",
            "question": REFRESH_QUESTION,
            "rule": "po potwierdzeniu ponów dokładnie ten sam resolver bez appendu",
        }
        primary = _action(
            "refresh_request",
            "po potwierdzeniu",
            "żądanie jest stale, a nie kod",
            evidence,
            "ponownie rozwiązać ten sam immutable input",
            "nie zmieniaj źródła ani case scope",
        )
    elif state == "code_moved":
        refresh = {
            "kind": "code_moved",
            "question": REFRESH_QUESTION,
            "rule": "najpierw zweryfikuj snapshot; manual_hotfix wyłącznie po zgodzie",
        }
        primary = _action(
            "confirm_manual_hotfix",
            "po potwierdzeniu",
            "jeden graph head nie opisuje zweryfikowanego ruchu kodu",
            evidence,
            "udokumentować ruch i ponowić ten sam preflight",
            "nie zapisuj przed zgodą",
        )
    elif state == "carried_forward":
        refresh = {
            "kind": "carried_forward",
            "question": REFRESH_QUESTION,
            "rule": "odbuduj dokładny request z aktualnych immutable facts",
        }
        primary = _action(
            "rebuild_carried_forward",
            "po potwierdzeniu",
            "źródło zostało legalnie przeniesione",
            evidence,
            "odbudować handoff i uruchomić ten sam preflight",
            "nie kopiuj starego headu",
        )
    elif state == "parallel":
        refresh = {
            "kind": "parallel",
            "question": REFRESH_QUESTION,
            "rule": "wymagana reconciliation, nie zwykłe odświeżenie",
        }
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
    else:
        primary = _action(
            "next_cycle",
            "przy następnym uzasadnionym cyklu",
            "zakres jest verified i nie ma otwartego sygnału",
            evidence,
            "zachować condition dla kolejnego review",
            "nie generuj rytualnego review",
        )

    if primary["branch"] in {
        "unblock",
        "fresh_source_or_unblock",
        "refresh_request",
        "confirm_manual_hotfix",
        "rebuild_carried_forward",
        "reconcile",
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
        if routing["comparable_review"]:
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
    elif routing["active_backlog_complete_companion"]:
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
    else:
        proactive = _proactive(
            "open_threads",
            "po primary action",
            "re-derived sweep nie scala źródeł ani nie planuje",
            evidence,
            "uruchom jako reconciliation, nie merger",
        )

    result: dict[str, Any] = {"primary": primary, "proactive": proactive}
    if refresh is not None:
        result["refresh"] = refresh
    return result


def _format_refs(label: str, refs: list[dict[str, str]]) -> list[str]:
    if not refs:
        return [f"- {label}: brak"]
    return [
        f"- {label}: `{item['artifact_id']}` `{item['digest']}` `{item['run_id']}` `{item['document_ref']}`"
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
        f"- Projekt: `{facts['context']['project']}`; repozytorium: `{facts['context']['repository']}`",
        f"- Wynik: `{terminal['outcome']}`; stan: `{terminal['state']}`",
    ]
    if "vault_context" in facts["context"]:
        lines.append(f"- Kontekst vaultu: `{facts['context']['vault_context']}`")
    if "blocker" in terminal:
        lines.append(f"- Bloker: {terminal['blocker']}")
    lines.extend(_format_refs("Źródło", evidence["source"]))
    lines.extend(_format_refs("Wynik", evidence["output"]))
    graph = evidence.get("graph")
    if graph is None:
        lines.append("- Graph: brak — nie twórz ani nie zakładaj tożsamości graphu.")
    else:
        lines.extend(
            [
                f"- Graph frontier: {', '.join(f'`{item}`' for item in graph['frontier'])}",
                f"- Graph lint: `{graph['lint']}`",
                "- Ref set: "
                + (
                    ", ".join(
                        f"`{row['repo_id']}/{row['component']}:{row['head']}`"
                        for row in graph["ref_set"]
                    )
                    or "brak"
                ),
                "- Quality: " + ("; ".join(graph["quality"]) or "brak"),
            ]
        )
    lines.extend(
        [
            f"- Boundary: work `{boundary['work']}`, integration `{boundary['integration']}`, evidence `{boundary['evidence']}`, release `{boundary['release']}`",
            _format_cases("Wybrane cases", boundary["selected_cases"]),
            _format_cases("Outstanding cases", boundary["outstanding_cases"]),
            _format_cases("Nowe cases", boundary["new_cases"]),
            "",
            f"Działanie podstawowe — `{routing['primary']['branch']}`: {routing['primary']['command']}",
            f"Dlaczego: {routing['primary']['why']}. Warunek: {routing['primary']['precondition']}.",
            f"Rekomendacja proaktywna — `{routing['proactive']['branch']}`: {routing['proactive']['why']}. Nie wcześniej niż: {routing['proactive']['not_before']}.",
        ]
    )
    if "refresh" in routing:
        lines.append(f"{routing['refresh']['question']} {routing['refresh']['rule']}")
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
    match = _TIMESTAMP.fullmatch(facts["invocation"]["occurred_at"])
    if match is None:  # validate_terminal_facts has already ruled this out.
        raise TerminalContinuationError("INVALID_TIMESTAMP", "invocation.occurred_at")
    stamp = "".join(match.groups()[:3]) + "-" + "".join(match.groups()[3:]) + "Z"
    handoff = _render_handoff(facts, routing)
    record = {
        "continuation_contract": CONTRACT_VERSION,
        "continuation_id": continuation_id,
        "identity_digest": f"sha256:{identity_digest}",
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
        "filename_stamp": stamp,
        "handoff": handoff,
        "facts": facts,
        "routing": routing,
        "record": record,
    }
