"""Shared V4 resolver.

The resolver is intentionally a deterministic projection over the local event
graph.  It neither searches semantic memory nor discovers a "latest" report.
Every continuation supplies IDs, the event-graph frontier and immutable code
references; callers receive a machine-readable gate instead of a best guess.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .model import (
    GENESIS,
    GUIDE_SOURCE_ARTIFACT_TYPES,
    VERIFIED_OUTCOMES,
    Graph,
    GraphError,
    LedgerError,
    heads_carried_into,
    normalize_heads,
    ref_set_is_current_or_carried_forward,
    ref_set_matches_current,
    ref_sets_equal,
    require_id,
    validate_digest,
    validate_ref_set,
)
from .profile_instrumentation import increment, stage


VALID_STATUSES = {"complete", "ambiguous", "stale", "unavailable", "invalid"}
VALID_FLOWS = {
    "root-review",
    "merge-reviews",
    "impl-guide",
    "start-impl",
    "impl-verify",
    "redo-code-review",
}

# Artifact types `/impl-guide` may name as the source of a plan.  Defined in
# `lineage/schema.py` and re-exported here, because `_apply_artifact` gates the
# same decision on the projection side and the two disagreed for as long as each
# owned its own literal.  Importing it under this name keeps every existing
# `from lineage.resolver import GUIDE_SOURCE_ARTIFACT_TYPES` working.


def response(
    status: str, *reasons: str, warnings: list[str] | None = None, **extra: Any
) -> dict[str, Any]:
    if status not in VALID_STATUSES:
        raise ValueError(f"unknown resolver status: {status}")
    result: dict[str, Any] = {
        "status": status,
        "reasons": list(reasons),
        "warnings": warnings or [],
    }
    result.update(extra)
    return result


def _find_dynamic(value: Any, path: str = "request") -> str | None:
    if isinstance(value, str):
        lowered = value.lower()
        if (
            value in {"HEAD", "main", "master", "latest"}
            or "latest" in lowered
            or "@head" in lowered
        ):
            return path
    elif isinstance(value, dict):
        for key, nested in value.items():
            found = _find_dynamic(nested, f"{path}.{key}")
            if found:
                return found
    elif isinstance(value, list):
        for index, nested in enumerate(value):
            found = _find_dynamic(nested, f"{path}[{index}]")
            if found:
                return found
    return None


def _requested_case_ids(request: dict[str, Any]) -> tuple[str, ...] | None:
    raw = request.get("case_ids")
    if raw is None:
        return None
    if not isinstance(raw, list) or not raw:
        raise GraphError("INVALID_CASE_IDS")
    normalized_values = [require_id(value, "request.case_ids") for value in raw]
    if len(set(normalized_values)) != len(normalized_values):
        raise GraphError("DUPLICATE_CASE_ID")
    return tuple(sorted(normalized_values))


def _error_status(exc: GraphError) -> str:
    return "unavailable" if str(exc).startswith("MISSING_REF:") else "invalid"


def _case_gate(
    graph: Graph, case_ids: tuple[str, ...], *, allow_verified_resolved: bool = False
) -> tuple[str | None, list[str], list[str]]:
    warnings: list[str] = []
    reasons: list[str] = []
    for case_id in case_ids:
        case = graph.cases.get(case_id)
        if case is None:
            return "unavailable", [f"MISSING_REF:case:{case_id}"], warnings
        if case["outcome"] in {"duplicate", "merged", "split"}:
            return (
                "ambiguous",
                [f"CASE_RELATION_REQUIRES_CANONICAL_TARGET:{case_id}"],
                warnings,
            )
        if case["outcome"] in {"accepted-risk", "deferred"} or (
            case["outcome"] in VERIFIED_OUTCOMES and not allow_verified_resolved
        ):
            return (
                "ambiguous",
                [f"CASE_NOT_ACTIVE:{case_id}:{case['outcome']}"],
                warnings,
            )
        if case["history_incomplete"]:
            warnings.append(f"HISTORY_INCOMPLETE:{case_id}")
    return None, reasons, warnings


def _guide_case_scope(
    graph: Graph, guide: dict[str, Any]
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Return the immutable guide scope and still-open obligations in it."""

    guide_case_ids = tuple(guide["case_ids"] or ())
    outstanding = tuple(
        case_id
        for case_id in guide_case_ids
        if graph.cases[case_id]["outcome"] in {"open", "regressed", "reverted"}
    )
    return guide_case_ids, outstanding


def _graph_head_gate(graph: Graph, request: dict[str, Any]) -> dict[str, Any] | None:
    raw_expected = request.get("expected_graph_heads")
    if raw_expected is None:
        return response("unavailable", "MISSING_REF:expected_graph_heads")
    try:
        expected = normalize_heads(raw_expected)
    except GraphError as exc:
        return response("invalid", str(exc))
    if not expected:
        return response("unavailable", "MISSING_REF:expected_graph_heads")
    if expected == (GENESIS,):
        return response(
            "stale", "GRAPH_ALREADY_INITIALIZED", actual_graph_heads=list(graph.heads)
        )
    if expected != graph.heads:
        return response(
            "stale",
            "STALE_GRAPH_HEAD",
            expected_graph_heads=list(expected),
            actual_graph_heads=list(graph.heads),
        )
    if len(graph.heads) != 1:
        return response(
            "ambiguous",
            "PARALLEL_GRAPH_HEADS_REQUIRE_RECONCILIATION",
            graph_heads=list(graph.heads),
        )
    return None


def _project_gate(graph: Graph, request: dict[str, Any]) -> dict[str, Any] | None:
    if graph.project is None:
        return response("unavailable", "MISSING_PROJECT")
    if request.get("project_id") != graph.project["project_id"]:
        return response("unavailable", "PROJECT_ID_MISMATCH")
    if request.get("project_key") != graph.project["project_key"]:
        return response("unavailable", "PROJECT_KEY_MISMATCH")
    return None


def _current_ref_gate(
    graph: Graph, raw_ref_set: Any, label: str
) -> tuple[dict[str, Any] | None, list[dict[str, Any]] | None]:
    try:
        ref_set = validate_ref_set(raw_ref_set, label)
    except GraphError as exc:
        return response(_error_status(exc), str(exc)), None
    if not ref_set_matches_current(ref_set, graph.current_refs):
        # One error string, two states with opposite remedies: the graph's head
        # is behind the tree (record the movement), or the caller's stated ref
        # is behind the graph's head (correct the request and append nothing).
        # Returning the recorded refs is what lets the caller tell them apart —
        # without it, following the movement carve-out in the second state
        # snapshots a tree that already equals `current_refs` and appends an
        # identity movement, which the model accepts and the ledger keeps.
        return (
            response(
                "stale",
                f"STALE_CODE_HEAD:{label}",
                expected_ref_set=ref_set,
                actual_ref_set=list(graph.current_refs.values()),
            ),
            None,
        )
    return None, ref_set


def _carried_forward_ref_gate(
    graph: Graph, raw_ref_set: Any, label: str
) -> tuple[dict[str, Any] | None, list[dict[str, Any]] | None]:
    """The currency gate for a *source* ref set, which may be carried forward.

    Admission and planning used to disagree about what "current" means.
    :func:`lineage.model.ref_set_is_current_or_carried_forward` widened
    admission — ``ingest_findings`` and ``Graph._apply_observation`` accept a ref
    the recorded head chain still carries — while this resolver kept asking
    ``_current_ref_gate`` for strict equality on ``source_ref_set``.  The result
    was a report whose findings the graph would admit and never plan from: cases
    open, no guide able to name their source.  A registered report is pinned at
    the ref it observed and every pipeline step moves the head, so under strict
    equality the planning window was one frontier wide.

    Only ``source_ref_set`` relaxes.  ``expected_head_set``, ``verified_ref_set``
    and ``audited_ref_set`` keep :func:`_current_ref_gate`, and the difference is
    not one of degree: those three assert something about the head a caller is
    *acting on now* — where an attempt opens, what a verification observed, what
    a re-review audited — so a carried-forward answer there is a wrong answer
    rather than an old document.  ``source_ref_set`` records where an immutable
    artifact was written, which never stops being true.

    The error string is unchanged, so the movement carve-out every skill carries
    still recognizes this state, and ``actual_ref_set`` is still returned so a
    caller can tell a moved head from a stale request.
    """

    try:
        ref_set = validate_ref_set(raw_ref_set, label)
    except GraphError as exc:
        return response(_error_status(exc), str(exc)), None
    increment("resolver.carried_ref_gates")
    carried = ref_set_is_current_or_carried_forward(
        ref_set, graph.current_refs, graph.head_moves
    )
    if not carried:
        increment("resolver.carried_ref_refused")
        return (
            response(
                "stale",
                f"STALE_CODE_HEAD:{label}",
                expected_ref_set=ref_set,
                actual_ref_set=list(graph.current_refs.values()),
            ),
            None,
        )
    increment("resolver.carried_ref_accepted")
    return None, ref_set


def _artifact(
    graph: Graph, value: Any, label: str, expected_type: str | None = None
) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    if value is None:
        return response("unavailable", f"MISSING_REF:{label}"), None
    try:
        artifact_id = require_id(value, label)
    except GraphError as exc:
        return response("invalid", str(exc)), None
    artifact = graph.artifacts.get(artifact_id)
    if artifact is None:
        return response("unavailable", f"MISSING_REF:artifact:{artifact_id}"), None
    if expected_type and artifact["artifact_type"] != expected_type:
        return response("invalid", f"ARTIFACT_TYPE_MISMATCH:{artifact_id}"), None
    return None, artifact


def _artifact_identity_gate(
    graph: Graph,
    artifact: dict[str, Any],
    request: dict[str, Any],
    *,
    digest_field: str,
    run_field: str,
) -> dict[str, Any] | None:
    """Require the digest and producing run that make an artifact immutable."""

    supplied_digest = request.get(digest_field)
    if supplied_digest is None:
        return response("unavailable", f"MISSING_REF:{digest_field}")
    try:
        supplied_digest = validate_digest(supplied_digest, digest_field)
    except GraphError as exc:
        return response("invalid", str(exc))
    if supplied_digest != artifact["content_digest"]:
        return response("stale", f"ARTIFACT_DIGEST_MISMATCH:{digest_field}")
    supplied_run_id = request.get(run_field)
    if supplied_run_id is None:
        return response("unavailable", f"MISSING_REF:{run_field}")
    try:
        supplied_run_id = require_id(supplied_run_id, run_field)
    except GraphError as exc:
        return response("invalid", str(exc))
    artifact_run_id = artifact.get("run_id")
    if artifact_run_id is None:
        return response("unavailable", f"MISSING_REF:artifact_run:{run_field}")
    if supplied_run_id != artifact_run_id:
        return response("stale", f"ARTIFACT_RUN_MISMATCH:{run_field}")
    if supplied_run_id not in graph.runs:
        return response("unavailable", f"MISSING_REF:run:{supplied_run_id}")
    return None


def _merged_source_receipts_gate(
    graph: Graph,
    merged_artifact_id: str,
    merged_artifact: dict[str, Any],
    request: dict[str, Any],
    source_ref_set: list[dict[str, Any]],
) -> tuple[dict[str, Any] | None, tuple[str, ...] | None]:
    """Bind a merged report to every raw review receipt it presents."""

    raw_sources = request.get("merge_source_artifacts")
    if not isinstance(raw_sources, list) or not raw_sources:
        return response("unavailable", "MISSING_REF:merge_source_artifacts"), None
    expected_source_ids = tuple(
        sorted(merged_artifact.get("source_artifact_ids") or ())
    )
    if not expected_source_ids:
        return response(
            "unavailable", "MISSING_REF:merged_review.source_artifact_ids"
        ), None
    supplied: dict[str, dict[str, Any]] = {}
    for raw in raw_sources:
        if not isinstance(raw, dict):
            return response("invalid", "INVALID_MERGE_SOURCE_RECEIPT"), None
        try:
            artifact_id = require_id(
                raw.get("artifact_id"), "merge_source_artifact.artifact_id"
            )
            artifact_digest = validate_digest(
                raw.get("artifact_digest"), "merge_source_artifact.artifact_digest"
            )
            source_run_id = require_id(
                raw.get("source_run_id"), "merge_source_artifact.source_run_id"
            )
            raw_ref_set = validate_ref_set(
                raw.get("source_ref_set"), "merge_source_artifact.source_ref_set"
            )
        except GraphError as exc:
            return response(_error_status(exc), str(exc)), None
        if artifact_id in supplied:
            return response("ambiguous", "DUPLICATE_MERGE_SOURCE_ARTIFACT"), None
        artifact = graph.artifacts.get(artifact_id)
        if artifact is None:
            return response("unavailable", f"MISSING_REF:artifact:{artifact_id}"), None
        if artifact["artifact_type"] != "review":
            return response("invalid", "MERGE_SOURCE_ARTIFACT_TYPE_MISMATCH"), None
        if artifact["content_digest"] != artifact_digest:
            return response(
                "stale", "ARTIFACT_DIGEST_MISMATCH:merge_source_artifact"
            ), None
        if artifact.get("run_id") != source_run_id:
            return response(
                "stale", "ARTIFACT_RUN_MISMATCH:merge_source_artifact"
            ), None
        source_run = graph.runs.get(source_run_id)
        if source_run is None:
            return response("unavailable", f"MISSING_REF:run:{source_run_id}"), None
        if source_run["run_type"] != "review":
            return response("invalid", "MERGE_SOURCE_RUN_TYPE_MISMATCH"), None
        if not ref_sets_equal(raw_ref_set, artifact["ref_set"]) or not ref_sets_equal(
            raw_ref_set, source_run["ref_set"]
        ):
            return response("stale", "MERGE_SOURCE_REF_MISMATCH"), None
        if not ref_sets_equal(raw_ref_set, source_ref_set):
            return response("stale", "MERGE_SOURCE_REF_SET_MISMATCH"), None
        supplied[artifact_id] = artifact
    if tuple(sorted(supplied)) != expected_source_ids:
        return response("stale", "MERGE_SOURCE_SET_MISMATCH"), None
    return None, expected_source_ids


def _resolve_guide(
    graph: Graph,
    request: dict[str, Any],
    case_ids: tuple[str, ...],
    warnings: list[str],
) -> dict[str, Any]:
    gate, source_artifact = _artifact(
        graph, request.get("source_artifact_id"), "source_artifact_id"
    )
    if gate:
        return gate
    assert source_artifact is not None
    if source_artifact["artifact_type"] not in GUIDE_SOURCE_ARTIFACT_TYPES:
        return response("invalid", "GUIDE_SOURCE_ARTIFACT_TYPE_MISMATCH")
    identity_gate = _artifact_identity_gate(
        graph,
        source_artifact,
        request,
        digest_field="source_artifact_digest",
        run_field="source_run_id",
    )
    if identity_gate:
        return identity_gate
    ref_gate, source_ref_set = _carried_forward_ref_gate(
        graph, request.get("source_ref_set"), "source_ref_set"
    )
    if ref_gate:
        return ref_gate
    assert source_ref_set is not None
    if not ref_sets_equal(source_artifact["ref_set"], source_ref_set):
        return response("stale", "SOURCE_ARTIFACT_REF_MISMATCH")
    source_artifact_id = request["source_artifact_id"]
    planning_source_ids: tuple[str, ...] = (source_artifact_id,)
    if source_artifact["artifact_type"] == "merged_review":
        merge_gate, raw_source_ids = _merged_source_receipts_gate(
            graph, source_artifact_id, source_artifact, request, source_ref_set
        )
        if merge_gate:
            return merge_gate
        assert raw_source_ids is not None
        planning_source_ids = tuple(sorted({source_artifact_id, *raw_source_ids}))
        for case_id in case_ids:
            case = graph.cases[case_id]
            projections = [
                projection
                for (artifact_id, _), projection in graph.merge_projections.items()
                if artifact_id == source_artifact_id
                and case_id in projection["case_ids"]
            ]
            if not projections and not case["history_incomplete"]:
                return response(
                    "unavailable", f"MISSING_REF:merge_projection:{case_id}"
                )
            observed = any(
                source["case_id"] == case_id
                and source["source_artifact_id"] in raw_source_ids
                and (
                    (observation := graph.observations.get(source["observation_id"]))
                    is not None
                    and observation["artifact_id"] == source["source_artifact_id"]
                    and observation["case_id"] == case_id
                    and ref_sets_equal(observation["ref_set"], source_ref_set)
                )
                for projection in projections
                for source in projection["source_observations"]
            )
            if not observed and not case["history_incomplete"]:
                return response(
                    "unavailable", f"MISSING_REF:merge_source_observation:{case_id}"
                )
    else:
        for case_id in case_ids:
            case = graph.cases[case_id]
            observed = any(
                observation["case_id"] == case_id
                and observation["artifact_id"] == source_artifact_id
                and ref_sets_equal(observation["ref_set"], source_ref_set)
                for observation in graph.observations.values()
            )
            if not observed and not case["history_incomplete"]:
                return response(
                    "unavailable", f"MISSING_REF:source_observation:{case_id}"
                )
    return response(
        "complete",
        warnings=warnings,
        action="create_plan_only",
        source_artifact_id=source_artifact_id,
        source_artifact_ids=list(planning_source_ids),
        case_ids=list(case_ids),
        source_ref_set=source_ref_set,
    )


def _resolve_start(
    graph: Graph,
    request: dict[str, Any],
    case_ids: tuple[str, ...],
    warnings: list[str],
) -> dict[str, Any]:
    gate, guide = _artifact(
        graph, request.get("guide_artifact_id"), "guide_artifact_id", "guide"
    )
    if gate:
        return gate
    assert guide is not None
    identity_gate = _artifact_identity_gate(
        graph,
        guide,
        request,
        digest_field="guide_artifact_digest",
        run_field="guide_run_id",
    )
    if identity_gate:
        return identity_gate
    try:
        attempt_id = require_id(request.get("attempt_id"), "attempt_id")
    except GraphError as exc:
        return response(
            "unavailable" if request.get("attempt_id") is None else "invalid", str(exc)
        )
    mode = request.get("mode")
    if mode not in {"create", "resume"}:
        return response("invalid", "START_IMPL_MODE_REQUIRED")
    ref_gate, expected_head_set = _current_ref_gate(
        graph, request.get("expected_head_set"), "expected_head_set"
    )
    if ref_gate:
        return ref_gate
    assert expected_head_set is not None
    guide_case_ids, outstanding_case_ids = _guide_case_scope(graph, guide)
    if not set(case_ids).issubset(guide_case_ids):
        return response("ambiguous", "ATTEMPT_GUIDE_CASE_SCOPE_MISMATCH")
    scope_warnings = list(warnings)
    retained = tuple(
        case_id for case_id in outstanding_case_ids if case_id not in case_ids
    )
    if retained:
        scope_warnings.append("GUIDE_CASES_REMAIN_OUTSTANDING:" + ",".join(retained))
    existing = graph.attempts.get(attempt_id)
    if mode == "create":
        if existing is not None:
            return response("ambiguous", f"ATTEMPT_ALREADY_EXISTS:{attempt_id}")
        return response(
            "complete",
            warnings=scope_warnings,
            action="create_attempt_only",
            guide_artifact_id=request["guide_artifact_id"],
            attempt_id=attempt_id,
            guide_case_ids=list(guide_case_ids),
            guide_ref_set=guide["ref_set"],
            case_ids=list(case_ids),
            outstanding_case_ids=list(outstanding_case_ids),
            expected_head_set=expected_head_set,
        )
    if existing is None:
        return response("unavailable", f"MISSING_REF:attempt:{attempt_id}")
    if existing["guide_artifact_id"] != request["guide_artifact_id"]:
        return response("ambiguous", "ATTEMPT_GUIDE_MISMATCH")
    if existing["case_ids"] != case_ids:
        return response("ambiguous", "ATTEMPT_CASE_SCOPE_MISMATCH")
    if not ref_sets_equal(existing["expected_head_set"], expected_head_set):
        return response("stale", "ATTEMPT_EXPECTED_HEAD_MISMATCH")
    return response(
        "complete",
        warnings=scope_warnings,
        action="resume_attempt_only",
        guide_artifact_id=request["guide_artifact_id"],
        attempt_id=attempt_id,
        guide_case_ids=list(guide_case_ids),
        guide_ref_set=guide["ref_set"],
        case_ids=list(case_ids),
        outstanding_case_ids=list(outstanding_case_ids),
        expected_head_set=expected_head_set,
    )


def _resolve_verify(
    graph: Graph,
    request: dict[str, Any],
    case_ids: tuple[str, ...],
    warnings: list[str],
) -> dict[str, Any]:
    """Deliberately left whole: resolve both verification phases against one evidence chain.

    Preparation and recorded verification share every identity, scope, attempt,
    and ref gate.  Splitting them would duplicate those gates or pass partially
    resolved authority between helpers, obscuring why a verification is stale.
    """

    phase = request.get("verification_phase", "prepare")
    if phase not in {"prepare", "recorded"}:
        return response("invalid", "INVALID_VERIFICATION_PHASE")
    gate, guide = _artifact(
        graph, request.get("guide_artifact_id"), "guide_artifact_id", "guide"
    )
    if gate:
        return gate
    assert guide is not None
    identity_gate = _artifact_identity_gate(
        graph,
        guide,
        request,
        digest_field="guide_artifact_digest",
        run_field="guide_run_id",
    )
    if identity_gate:
        return identity_gate
    guide_case_ids, guide_outstanding = _guide_case_scope(graph, guide)
    if not set(case_ids).issubset(guide_case_ids):
        return response("ambiguous", "VERIFY_CASE_OUTSIDE_GUIDE")
    raw_attempt_ids = request.get("attempt_ids")
    if not isinstance(raw_attempt_ids, list) or not raw_attempt_ids:
        return response("unavailable", "MISSING_REF:attempt_ids")
    try:
        attempt_ids = tuple(
            sorted({require_id(value, "attempt_ids") for value in raw_attempt_ids})
        )
    except GraphError as exc:
        return response("invalid", str(exc))
    if len(attempt_ids) != len(raw_attempt_ids):
        return response("ambiguous", "DUPLICATE_ATTEMPT_ID")
    attempts = []
    for attempt_id in attempt_ids:
        attempt = graph.attempts.get(attempt_id)
        if attempt is None:
            return response("unavailable", f"MISSING_REF:attempt:{attempt_id}")
        if attempt["guide_artifact_id"] != request["guide_artifact_id"]:
            return response("ambiguous", "VERIFY_GUIDE_ATTEMPT_MISMATCH")
        if attempt["work_state"] != "implemented":
            return response("stale", f"ATTEMPT_NOT_IMPLEMENTED:{attempt_id}")
        attempts.append(attempt)
    attempt_cases = tuple(
        sorted({case_id for attempt in attempts for case_id in attempt["case_ids"]})
    )
    if attempt_cases != case_ids:
        return response("ambiguous", "VERIFY_CASE_SCOPE_MISMATCH")
    ref_gate, verified_ref_set = _current_ref_gate(
        graph, request.get("verified_ref_set"), "verified_ref_set"
    )
    if ref_gate:
        return ref_gate
    assert verified_ref_set is not None
    increment("resolver.verification_carry_checks")
    carried_heads = heads_carried_into(graph.head_moves, verified_ref_set)
    for attempt in attempts:
        direct_progress = (
            attempt["progress_history"][-1] if attempt["progress_history"] else None
        )
        exact_candidate = (
            attempt["result_ref_set"] is not None
            and ref_sets_equal(attempt["result_ref_set"], verified_ref_set)
            and direct_progress is not None
            and direct_progress["work_state"] == "implemented"
            and ref_sets_equal(direct_progress["result_ref_set"], verified_ref_set)
        )
        integrated_candidate = any(
            any(
                ref_sets_equal(record["result_ref_set"], state)
                for state in carried_heads
            )
            and record["proof_run_id"] in graph.runs
            and record["proof_artifact_id"] in graph.artifacts
            for record in attempt["integration_records"]
        )
        if not exact_candidate and not integrated_candidate:
            return response("stale", "VERIFY_REF_ATTEMPT_MISMATCH")
    try:
        verification_run_id = require_id(
            request.get("verification_run_id"), "verification_run_id"
        )
        verification_artifact_id = require_id(
            request.get("verify_artifact_id"), "verify_artifact_id"
        )
    except GraphError as exc:
        return response("unavailable", str(exc))
    if phase == "prepare":
        if verification_run_id in graph.runs:
            return response(
                "ambiguous", f"VERIFICATION_RUN_ID_ALREADY_EXISTS:{verification_run_id}"
            )
        if verification_artifact_id in graph.artifacts:
            return response(
                "ambiguous",
                f"VERIFY_ARTIFACT_ID_ALREADY_EXISTS:{verification_artifact_id}",
            )
        remaining_if_covered_cases_pass = tuple(
            case_id for case_id in guide_outstanding if case_id not in case_ids
        )
        scoped_warnings = list(warnings)
        if remaining_if_covered_cases_pass:
            scoped_warnings.append(
                "GUIDE_CASES_REMAIN_OUTSTANDING:"
                + ",".join(remaining_if_covered_cases_pass)
            )
        return response(
            "complete",
            warnings=scoped_warnings,
            action="verify_and_maybe_resolve",
            guide_artifact_id=request["guide_artifact_id"],
            guide_case_ids=list(guide_case_ids),
            attempt_ids=list(attempt_ids),
            case_ids=list(case_ids),
            outstanding_case_ids=list(guide_outstanding),
            outstanding_if_covered_cases_pass=list(remaining_if_covered_cases_pass),
            verified_ref_set=verified_ref_set,
            verification_run_id=verification_run_id,
            verify_artifact_id=verification_artifact_id,
            authority="impl-verify-only",
        )
    gate, verify_artifact = _artifact(
        graph, verification_artifact_id, "verify_artifact_id", "verification_report"
    )
    if gate:
        return gate
    assert verify_artifact is not None
    verify_identity_gate = _artifact_identity_gate(
        graph,
        verify_artifact,
        request,
        digest_field="verify_artifact_digest",
        run_field="verification_run_id",
    )
    if verify_identity_gate:
        return verify_identity_gate
    if not ref_sets_equal(verify_artifact["ref_set"], verified_ref_set):
        return response("stale", "VERIFY_ARTIFACT_REF_MISMATCH")
    verification_events = [
        event
        for event in graph.events.values()
        if event["event_type"] == "verification_recorded"
        and event["payload"].get("verify_artifact_id") == verification_artifact_id
        and event["payload"].get("verification_run_id") == verification_run_id
    ]
    if not verification_events:
        return response("unavailable", "MISSING_REF:verification_recorded")
    if len(verification_events) != 1:
        return response("ambiguous", "DUPLICATE_VERIFICATION_RECORD")
    verification_payload = verification_events[0]["payload"]
    if verification_payload.get("guide_artifact_id") != request["guide_artifact_id"]:
        return response("stale", "VERIFY_RECORD_GUIDE_MISMATCH")
    if tuple(sorted(verification_payload.get("attempt_ids", []))) != attempt_ids:
        return response("stale", "VERIFY_RECORD_ATTEMPT_MISMATCH")
    recorded_cases = tuple(
        sorted(
            result.get("case_id")
            for result in verification_payload.get("case_results", [])
        )
    )
    if recorded_cases != case_ids:
        return response("stale", "VERIFY_RECORD_CASE_SCOPE_MISMATCH")
    current_outstanding = _guide_case_scope(graph, guide)[1]
    return response(
        "complete",
        warnings=warnings,
        action="verification_recorded",
        guide_artifact_id=request["guide_artifact_id"],
        guide_case_ids=list(guide_case_ids),
        attempt_ids=list(attempt_ids),
        case_ids=list(case_ids),
        outstanding_case_ids=list(current_outstanding),
        verification_completeness="complete" if not current_outstanding else "partial",
        case_outcomes={
            case_id: graph.cases[case_id]["outcome"] for case_id in case_ids
        },
        verified_ref_set=verified_ref_set,
        verification_run_id=verification_run_id,
        verify_artifact_id=verification_artifact_id,
        authority="impl-verify-only",
    )


def _resolve_redo(
    graph: Graph,
    request: dict[str, Any],
    case_ids: tuple[str, ...],
    warnings: list[str],
) -> dict[str, Any]:
    gate, artifact = _artifact(
        graph,
        request.get("previous_review_artifact_id"),
        "previous_review_artifact_id",
        "review",
    )
    if gate:
        return gate
    assert artifact is not None
    identity_gate = _artifact_identity_gate(
        graph,
        artifact,
        request,
        digest_field="previous_review_artifact_digest",
        run_field="previous_review_run_id",
    )
    if identity_gate:
        return identity_gate
    ref_gate, audited_ref_set = _current_ref_gate(
        graph, request.get("audited_ref_set"), "audited_ref_set"
    )
    if ref_gate:
        return ref_gate
    assert audited_ref_set is not None
    return response(
        "complete",
        warnings=warnings,
        action="record_observations_only",
        previous_review_artifact_id=request["previous_review_artifact_id"],
        case_ids=list(case_ids),
        audited_ref_set=audited_ref_set,
    )


def resolve_graph(graph: Graph, request: Any) -> dict[str, Any]:
    if not isinstance(request, dict):
        return response("invalid", "INVALID_REQUEST")
    dynamic = _find_dynamic(request)
    if dynamic:
        return response("invalid", f"DYNAMIC_REF:{dynamic}")
    flow = request.get("flow")
    if flow not in VALID_FLOWS:
        return response("invalid", "INVALID_FLOW")
    project_gate = _project_gate(graph, request)
    if project_gate:
        return project_gate
    if graph.errors:
        return response("ambiguous", *sorted(set(graph.errors)))
    head_gate = _graph_head_gate(graph, request)
    if head_gate:
        return head_gate
    try:
        case_ids = _requested_case_ids(request)
    except GraphError as exc:
        return response("invalid", str(exc))
    if case_ids is None:
        return response("unavailable", "MISSING_REF:case_ids")
    case_status, reasons, warnings = _case_gate(
        graph,
        case_ids,
        allow_verified_resolved=(
            flow == "impl-verify" and request.get("verification_phase") == "recorded"
        ),
    )
    if case_status:
        return response(case_status, *reasons, warnings=warnings)
    if flow == "impl-guide":
        return _resolve_guide(graph, request, case_ids, warnings)
    if flow == "merge-reviews":
        return response("invalid", "MERGE_REVIEW_REQUIRES_ROOT_ACCESS")
    if flow == "start-impl":
        return _resolve_start(graph, request, case_ids, warnings)
    if flow == "impl-verify":
        return _resolve_verify(graph, request, case_ids, warnings)
    if flow == "redo-code-review":
        return _resolve_redo(graph, request, case_ids, warnings)
    return response("invalid", "ROOT_REVIEW_REQUIRES_ROOT_ACCESS")


def _attach_root_bootstrap_warning(
    root: Path | str, graph: Graph | None, result: dict[str, Any]
) -> dict[str, Any]:
    """Prepend the partial-root recommendation to any resolver response.

    It is attached here rather than inside :func:`resolve_graph` because two
    flows own root-aware preflights and never reach that function:
    ``root-review`` and ``merge-reviews``.  Those are exactly the skills that
    would *cure* a partial root by running the full review the marker
    recommends, so leaving them silent hid the recommendation from the only
    audience able to act on it.  One attachment point, every route.

    Blocking nothing is the point: a partial root is a legal base, and
    ``complete`` stays ``complete``.
    """

    if graph is None:
        try:
            from .model import load_graph

            graph = load_graph(root)
        except (LedgerError, GraphError):
            # No readable ledger means no marker to report, and the response the
            # caller already holds describes that state better than this could.
            return result
    if graph.root_bootstrap is None:
        return result
    warning = (
        "ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:" + graph.root_bootstrap["source_kind"]
    )
    kept = [item for item in result.get("warnings", []) if item != warning]
    return {**result, "warnings": [warning, *kept]}


def resolve(root: Path | str, request: Any) -> dict[str, Any]:
    graph: Graph | None = None
    # The route itself is an explicit request check.  The individual flow
    # validators remain where they are; this small seam makes a profiler able
    # to distinguish caller-shape/routing from graph replay without adding a
    # CLI flag or a normal-output field.
    with stage("request.checks"):
        flow = request.get("flow") if isinstance(request, dict) else None
    if flow == "root-review":
        # Root admission is exceptional: on GENESIS it must validate a real
        # snapshot before creating the ledger, so it owns its root path rather
        # than asking this generic graph-only resolver to fabricate one.
        from .ingress import root_review_preflight

        result = root_review_preflight(root, request)
    elif flow == "merge-reviews":
        # Merge admission is similarly root-aware: it validates the exact
        # detached source receipts against the on-disk graph and never chooses
        # a filename/version on a caller's behalf.
        from .ingress import merge_review_preflight

        result = merge_review_preflight(root, request)
    else:
        try:
            from .model import load_graph

            graph = load_graph(root)
            result = resolve_graph(graph, request)
        except LedgerError as exc:
            return response("unavailable", str(exc))
        except GraphError as exc:
            result = response("invalid", str(exc))
    return _attach_root_bootstrap_warning(root, graph, result)
