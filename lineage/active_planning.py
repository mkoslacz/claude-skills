"""Read-only active-backlog planning projection.

``project-cases`` deliberately answers the history of a case, not whether a
planner may act on it.  An active-backlog review needs both: a total census at a
single graph frontier and a reviewer-supplied, explicit next authority for every
row.  This module validates that route assessment against the graph and returns
one deterministic, detached planning set.  It never writes an event, case,
artifact, run, attempt or file.

The producer name is intentionally a small closed vocabulary rather than an
artifact type.  Both full and delta code review register ordinary ``review``
artifacts; the literal tells the later planner which declared entry point made
the companion without pretending that the graph stores a distinction it does
not carry.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .model import (
    Graph,
    GraphError,
    LedgerError,
    load_graph,
    ref_set_is_current_or_carried_forward,
    ref_set_matches_current,
    ref_sets_equal,
    require_id,
    require_string,
    revision_key,
)
from .schema import GUIDE_SOURCE_ARTIFACT_TYPES, INACTIVE_OUTCOMES, validate_ref_set


ACTIVE_PLANNING_SCHEMA = "lineage-active-planning-set/v1"
ACTIVE_PLANNING_PRODUCERS = frozenset({"extended-code-review", "redo-code-review"})
ACTIVE_PLANNING_DISPOSITIONS = frozenset(
    {
        "new_local_guide",
        "existing_guide",
        "verification_handoff",
        "scoped_target_review",
        "owner_carry",
    }
)
TARGET_KINDS = frozenset({"local", "foreign", "external"})
TARGET_MEASUREMENTS = frozenset({"current", "stale", "unavailable", "external"})

_REQUEST_KEYS = frozenset(
    {
        "schema",
        "producer",
        "review",
        "graph_heads",
        "current_ref_set",
        "rows",
        "status",
        "reasons",
        "warnings",
    }
)
_REVIEW_KEYS = frozenset(
    {
        "artifact_id",
        "content_digest",
        "run_id",
        "artifact_type",
        "document_ref",
        "ref_set",
        "ingress_event_id",
        "ingress_event_digest",
    }
)
_ROW_KEYS = frozenset(
    {
        "case_id",
        "source_observation_id",
        "target",
        "disposition",
        "receipt",
        "source",
        "case",
        "attempts",
        "registered_guides",
    }
)
_TARGET_KEYS = frozenset(
    {"kind", "repo_id", "component", "measurement", "measurement_ref_set"}
)


def _invalid(reason: str) -> dict[str, Any]:
    return {"status": "invalid", "reasons": [reason], "warnings": []}


def _error_result(exc: GraphError) -> dict[str, Any]:
    reason = str(exc)
    if reason.startswith("STALE_"):
        return {"status": "stale", "reasons": [reason], "warnings": []}
    if reason.startswith("MISSING_REF:"):
        return {"status": "unavailable", "reasons": [reason], "warnings": []}
    return _invalid(reason)


def _current_ref_set(graph: Graph) -> list[dict[str, Any]]:
    return [graph.current_refs[key] for key in sorted(graph.current_refs)]


def _require_known_keys(
    value: dict[str, Any], allowed: frozenset[str], label: str
) -> None:
    unknown = sorted(set(value) - allowed)
    if unknown:
        raise GraphError(f"UNKNOWN_ACTIVE_PLANNING_{label}_KEY:{unknown[0]}")


def _require_string_field(value: dict[str, Any], key: str, label: str) -> str:
    return require_string(value.get(key), f"active_planning.{label}.{key}")


def _require_exact_optional(
    value: dict[str, Any], key: str, expected: Any, label: str
) -> None:
    if key in value and value[key] != expected:
        raise GraphError(f"ACTIVE_PLANNING_{label}_MISMATCH:{key}")


def _review(graph: Graph, raw: Any) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise GraphError("MISSING_REF:active_planning.review")
    _require_known_keys(raw, _REVIEW_KEYS, "REVIEW")
    artifact_id = require_id(
        raw.get("artifact_id"), "active_planning.review.artifact_id"
    )
    artifact = graph.artifacts.get(artifact_id)
    if artifact is None:
        raise GraphError(f"MISSING_REF:artifact:{artifact_id}")
    if artifact["artifact_type"] != "review":
        raise GraphError("ACTIVE_PLANNING_REVIEW_REQUIRES_REVIEW_ARTIFACT")
    if artifact["run_id"] is None:
        raise GraphError("MISSING_REF:active_planning.review.run_id")
    run = graph.runs[artifact["run_id"]]
    if run["run_type"] != "review":
        raise GraphError("ACTIVE_PLANNING_REVIEW_REQUIRES_REVIEW_RUN")
    if run["status"] != "completed":
        raise GraphError("ACTIVE_PLANNING_REVIEW_REQUIRES_COMPLETED_RUN")
    if not ref_sets_equal(artifact["ref_set"], run["ref_set"]):
        raise GraphError("ACTIVE_PLANNING_REVIEW_REF_MISMATCH")
    if not ref_set_matches_current(artifact["ref_set"], graph.current_refs):
        raise GraphError("STALE_CODE_HEAD:active_planning.review")
    ingress_event_id = require_id(
        raw.get("ingress_event_id"), "active_planning.review.ingress_event_id"
    )
    ingress_event = graph.events.get(ingress_event_id)
    if ingress_event is None:
        raise GraphError(f"MISSING_REF:event:{ingress_event_id}")
    if ingress_event["event_type"] not in {"review_ingested", "findings_observed"}:
        raise GraphError("ACTIVE_PLANNING_REVIEW_REQUIRES_INGRESS_RECEIPT")
    ingress_payload = ingress_event["payload"]
    if ingress_event["event_type"] == "review_ingested":
        ingress_artifact = ingress_payload.get("artifact", {})
        ingress_run = ingress_payload.get("run", {})
        if ingress_artifact.get("artifact_id") != artifact_id:
            raise GraphError("ACTIVE_PLANNING_REVIEW_INGRESS_ARTIFACT_MISMATCH")
        if ingress_run.get("run_id") != artifact["run_id"]:
            raise GraphError("ACTIVE_PLANNING_REVIEW_INGRESS_RUN_MISMATCH")
        if ingress_artifact.get("content_digest") != artifact["content_digest"]:
            raise GraphError("ACTIVE_PLANNING_REVIEW_INGRESS_DIGEST_MISMATCH")
        if not ref_sets_equal(ingress_run.get("ref_set"), artifact["ref_set"]):
            raise GraphError("ACTIVE_PLANNING_REVIEW_INGRESS_REF_MISMATCH")
    else:
        if ingress_payload.get("artifact_id") != artifact_id:
            raise GraphError("ACTIVE_PLANNING_REVIEW_INGRESS_ARTIFACT_MISMATCH")
        if ingress_payload.get("run_id") != artifact["run_id"]:
            raise GraphError("ACTIVE_PLANNING_REVIEW_INGRESS_RUN_MISMATCH")
        if ingress_payload.get("artifact_digest") != artifact["content_digest"]:
            raise GraphError("ACTIVE_PLANNING_REVIEW_INGRESS_DIGEST_MISMATCH")
        if not ref_sets_equal(ingress_payload.get("ref_set"), artifact["ref_set"]):
            raise GraphError("ACTIVE_PLANNING_REVIEW_INGRESS_REF_MISMATCH")
    expected = {
        "artifact_id": artifact_id,
        "content_digest": artifact["content_digest"],
        "run_id": artifact["run_id"],
        "artifact_type": artifact["artifact_type"],
        "document_ref": artifact["document_ref"],
        "ref_set": artifact["ref_set"],
        "ingress_event_id": ingress_event_id,
        "ingress_event_digest": ingress_event["event_digest"],
    }
    for key, expected_value in expected.items():
        if key not in raw:
            raise GraphError(f"MISSING_REF:active_planning.review.{key}")
        if raw[key] != expected_value:
            raise GraphError(f"ACTIVE_PLANNING_REVIEW_MISMATCH:{key}")
    return expected


def _target(
    graph: Graph, raw: Any, source_ref_set: list[dict[str, Any]]
) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise GraphError("MISSING_REF:active_planning.row.target")
    _require_known_keys(raw, _TARGET_KEYS, "TARGET")
    kind = _require_string_field(raw, "kind", "target")
    measurement = _require_string_field(raw, "measurement", "target")
    if kind not in TARGET_KINDS:
        raise GraphError("INVALID_ACTIVE_PLANNING_TARGET_KIND")
    if measurement not in TARGET_MEASUREMENTS:
        raise GraphError("INVALID_ACTIVE_PLANNING_TARGET_MEASUREMENT")
    if kind == "external":
        if measurement != "external":
            raise GraphError("ACTIVE_PLANNING_EXTERNAL_TARGET_MEASUREMENT")
        if "repo_id" in raw or "component" in raw or "measurement_ref_set" in raw:
            raise GraphError("ACTIVE_PLANNING_EXTERNAL_TARGET_HAS_REPOSITORY")
        return {"kind": kind, "measurement": measurement}

    repo_id = require_id(raw.get("repo_id"), "active_planning.target.repo_id")
    component = require_id(raw.get("component"), "active_planning.target.component")
    if measurement == "external":
        raise GraphError("ACTIVE_PLANNING_REPOSITORY_TARGET_EXTERNAL_MEASUREMENT")
    source_components = {revision_key(item) for item in source_ref_set}
    target_key = (repo_id, component)
    if kind == "local" and target_key not in source_components:
        raise GraphError("ACTIVE_PLANNING_LOCAL_TARGET_NOT_IN_SOURCE_REF")
    if kind == "foreign" and target_key in source_components:
        raise GraphError("ACTIVE_PLANNING_FOREIGN_TARGET_IN_SOURCE_REF")
    target: dict[str, Any] = {
        "kind": kind,
        "repo_id": repo_id,
        "component": component,
        "measurement": measurement,
    }
    if kind == "foreign":
        if measurement != "unavailable":
            raise GraphError(
                "ACTIVE_PLANNING_FOREIGN_TARGET_REQUIRES_UNAVAILABLE_MEASUREMENT"
            )
        if "measurement_ref_set" in raw:
            raise GraphError(
                "ACTIVE_PLANNING_FOREIGN_TARGET_CANNOT_ASSERT_LOCAL_MEASUREMENT"
            )
        return target
    if measurement == "unavailable":
        if "measurement_ref_set" in raw:
            raise GraphError("ACTIVE_PLANNING_UNAVAILABLE_TARGET_HAS_MEASUREMENT_REF")
        return target
    measured_ref_set = validate_ref_set(
        raw.get("measurement_ref_set"), "active_planning.target.measurement_ref_set"
    )
    measured_targets = {revision_key(item): item for item in measured_ref_set}
    measured_target = measured_targets.get(target_key)
    if measured_target is None:
        raise GraphError("ACTIVE_PLANNING_TARGET_MEASUREMENT_COMPONENT_MISSING")
    current_target = graph.current_refs.get(target_key)
    if current_target is None:
        raise GraphError("MISSING_REF:current_ref:active_planning.target")
    if measurement == "current":
        if measured_target != current_target:
            raise GraphError("STALE_CODE_HEAD:active_planning.target_measurement")
    elif measured_target == current_target:
        raise GraphError("ACTIVE_PLANNING_STALE_TARGET_EQUALS_CURRENT")
    target["measurement_ref_set"] = measured_ref_set
    return target


def _require_receipt_strings(
    receipt: Any, keys: tuple[str, ...], label: str
) -> dict[str, Any]:
    if not isinstance(receipt, dict):
        raise GraphError(f"MISSING_REF:active_planning.receipt:{label}")
    for key in keys:
        _require_string_field(receipt, key, f"receipt.{label}")
    return dict(receipt)


def _source(graph: Graph, case_id: str, observation_id: Any) -> dict[str, Any]:
    normalized = require_id(observation_id, "active_planning.row.source_observation_id")
    observation = graph.observations.get(normalized)
    if observation is None:
        raise GraphError(f"MISSING_REF:observation:{normalized}")
    if observation["case_id"] != case_id:
        raise GraphError("ACTIVE_PLANNING_OBSERVATION_CASE_MISMATCH")
    artifact = graph.artifacts[observation["artifact_id"]]
    return {
        "observation_id": normalized,
        "artifact_id": observation["artifact_id"],
        "artifact_type": artifact["artifact_type"],
        "content_digest": artifact["content_digest"],
        "document_ref": artifact["document_ref"],
        "run_id": observation["run_id"],
        "ref_set": observation["ref_set"],
    }


def _guide_receipt(graph: Graph, artifact_id: str) -> dict[str, Any]:
    artifact = graph.artifacts[artifact_id]
    return {
        "artifact_id": artifact_id,
        "content_digest": artifact["content_digest"],
        "run_id": artifact["run_id"],
        "document_ref": artifact["document_ref"],
        "ref_set": artifact["ref_set"],
        "case_ids": list(artifact["case_ids"] or ()),
        "source_artifact_ids": list(artifact["source_artifact_ids"] or ()),
    }


def _attempts(graph: Graph, case_id: str) -> list[dict[str, Any]]:
    return [
        {
            "attempt_id": attempt_id,
            "guide_artifact_id": graph.attempts[attempt_id]["guide_artifact_id"],
            "guide": _guide_receipt(
                graph, graph.attempts[attempt_id]["guide_artifact_id"]
            ),
            "work_state": graph.attempts[attempt_id]["work_state"],
            "evidence_state": graph.attempts[attempt_id]["evidence_state"],
        }
        for attempt_id in graph.cases[case_id]["attempts"]
    ]


def _registered_guides(graph: Graph, case_id: str) -> list[dict[str, Any]]:
    rows = []
    for artifact_id, artifact in graph.artifacts.items():
        if artifact["artifact_type"] != "guide" or case_id not in (
            artifact["case_ids"] or ()
        ):
            continue
        rows.append(_guide_receipt(graph, artifact_id))
    return sorted(rows, key=lambda row: row["artifact_id"])


def _validate_disposition(
    graph: Graph,
    case_id: str,
    disposition: str,
    target: dict[str, Any],
    source: dict[str, Any],
    receipt: Any,
) -> dict[str, Any]:
    if disposition not in ACTIVE_PLANNING_DISPOSITIONS:
        raise GraphError("INVALID_ACTIVE_PLANNING_DISPOSITION")
    if (
        target["measurement"] in {"stale", "unavailable"}
        and disposition != "scoped_target_review"
    ):
        raise GraphError("ACTIVE_PLANNING_UNAVAILABLE_TARGET_REQUIRES_SCOPED_REVIEW")

    if disposition == "new_local_guide":
        if target["kind"] != "local" or target["measurement"] != "current":
            raise GraphError(
                "ACTIVE_PLANNING_NEW_LOCAL_GUIDE_REQUIRES_CURRENT_LOCAL_TARGET"
            )
        if any(
            graph.attempts[attempt_id]["work_state"] == "implemented"
            for attempt_id in graph.cases[case_id]["attempts"]
        ):
            raise GraphError(
                "ACTIVE_PLANNING_IMPLEMENTED_CASE_REQUIRES_VERIFICATION_HANDOFF"
            )
        if _registered_guides(graph, case_id):
            raise GraphError(
                "ACTIVE_PLANNING_REGISTERED_GUIDE_REQUIRES_EXISTING_GUIDE_DISPOSITION"
            )
        if source["artifact_type"] not in GUIDE_SOURCE_ARTIFACT_TYPES:
            raise GraphError("ACTIVE_PLANNING_NEW_LOCAL_GUIDE_SOURCE_TYPE")
        if not ref_set_is_current_or_carried_forward(
            source["ref_set"], graph.current_refs, graph.head_moves
        ):
            raise GraphError("STALE_CODE_HEAD:active_planning.source")
        return _require_receipt_strings(receipt, ("guide_subject",), disposition)

    if disposition == "existing_guide":
        if target["kind"] != "local" or target["measurement"] != "current":
            raise GraphError(
                "ACTIVE_PLANNING_EXISTING_GUIDE_REQUIRES_CURRENT_LOCAL_TARGET"
            )
        normalized = _require_receipt_strings(
            receipt, ("guide_artifact_id",), disposition
        )
        guide_id = require_id(
            normalized["guide_artifact_id"], "active_planning.receipt.guide_artifact_id"
        )
        guide = graph.artifacts.get(guide_id)
        if guide is None:
            raise GraphError(f"MISSING_REF:artifact:{guide_id}")
        if guide["artifact_type"] != "guide" or case_id not in (
            guide["case_ids"] or ()
        ):
            raise GraphError("ACTIVE_PLANNING_EXISTING_GUIDE_SCOPE_MISMATCH")
        return normalized

    if disposition == "verification_handoff":
        if target["kind"] != "local" or target["measurement"] != "current":
            raise GraphError("ACTIVE_PLANNING_VERIFY_REQUIRES_CURRENT_LOCAL_TARGET")
        normalized = _require_receipt_strings(
            receipt, ("attempt_id", "missing_evidence"), disposition
        )
        attempt_id = require_id(
            normalized["attempt_id"], "active_planning.receipt.attempt_id"
        )
        attempt = graph.attempts.get(attempt_id)
        if attempt is None:
            raise GraphError(f"MISSING_REF:attempt:{attempt_id}")
        if case_id not in attempt["case_ids"]:
            raise GraphError("ACTIVE_PLANNING_VERIFICATION_ATTEMPT_SCOPE_MISMATCH")
        if (
            attempt["work_state"] != "implemented"
            and attempt["evidence_state"] != "environmental"
        ):
            raise GraphError(
                "ACTIVE_PLANNING_VERIFICATION_REQUIRES_IMPLEMENTED_OR_ENVIRONMENTAL"
            )
        return normalized

    if disposition == "scoped_target_review":
        # A foreign target always needs its own review.  A local target whose
        # measurement is stale or unavailable needs the same fresh-review
        # handoff instead of a fictional current local repair.
        if target["kind"] != "foreign" and target["measurement"] not in {
            "stale",
            "unavailable",
        }:
            raise GraphError(
                "ACTIVE_PLANNING_SCOPED_REVIEW_REQUIRES_FOREIGN_OR_UNMEASURED_TARGET"
            )
        return _require_receipt_strings(
            receipt, ("review_scope", "prerequisite"), disposition
        )

    if target["kind"] != "external" or target["measurement"] != "external":
        raise GraphError("ACTIVE_PLANNING_OWNER_CARRY_REQUIRES_EXTERNAL_TARGET")
    return _require_receipt_strings(
        receipt, ("owner", "required_evidence", "return_trigger"), disposition
    )


def _row(graph: Graph, raw: Any) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise GraphError("INVALID_ACTIVE_PLANNING_ROW")
    _require_known_keys(raw, _ROW_KEYS, "ROW")
    case_id = require_id(raw.get("case_id"), "active_planning.row.case_id")
    if case_id not in graph.cases:
        raise GraphError(f"MISSING_REF:case:{case_id}")
    source = _source(graph, case_id, raw.get("source_observation_id"))
    if not ref_set_is_current_or_carried_forward(
        source["ref_set"], graph.current_refs, graph.head_moves
    ):
        raise GraphError("STALE_CODE_HEAD:active_planning.source")
    _require_exact_optional(raw, "source", source, "SOURCE")
    target = _target(graph, raw.get("target"), source["ref_set"])
    disposition = _require_string_field(raw, "disposition", "row")
    receipt = _validate_disposition(
        graph, case_id, disposition, target, source, raw.get("receipt")
    )
    case = graph.cases[case_id]
    case_facts = {
        "kind": case["kind"],
        "outcome": case["outcome"],
        "work_state": case["work_state"],
        "evidence_state": case["evidence_state"],
    }
    attempts = _attempts(graph, case_id)
    guides = _registered_guides(graph, case_id)
    _require_exact_optional(raw, "case", case_facts, "CASE")
    _require_exact_optional(raw, "attempts", attempts, "ATTEMPTS")
    _require_exact_optional(raw, "registered_guides", guides, "REGISTERED_GUIDES")
    return {
        "case_id": case_id,
        "source_observation_id": source["observation_id"],
        "source": source,
        "case": case_facts,
        "attempts": attempts,
        "registered_guides": guides,
        "target": target,
        "disposition": disposition,
        "receipt": receipt,
    }


def project_active_planning_set(root: Path | str, request: Any) -> dict[str, Any]:
    """Validate and return one deterministic read-only active planning set.

    The caller supplies the reviewer's target/route assessment because the graph
    deliberately does not infer ownership or a current source-tree measurement.
    Everything that *is* graph fact is re-resolved here.  The result may be
    written by the caller as a detached companion and passed back unchanged to
    prove it is still current before planning.
    """

    try:
        graph = load_graph(root)
    except LedgerError as exc:
        return {"status": "unavailable", "reasons": [str(exc)], "warnings": []}
    except GraphError as exc:
        return _error_result(exc)

    if graph.errors:
        return {
            "status": "ambiguous",
            "reasons": sorted(set(graph.errors)),
            "warnings": [],
            "graph_heads": list(graph.heads),
        }
    if len(graph.heads) != 1:
        return {
            "status": "ambiguous",
            "reasons": ["PARALLEL_GRAPH_HEADS_REQUIRE_RECONCILIATION"],
            "warnings": [],
            "graph_heads": list(graph.heads),
        }
    if not isinstance(request, dict):
        return _invalid("INVALID_ACTIVE_PLANNING_REQUEST")

    try:
        _require_known_keys(request, _REQUEST_KEYS, "REQUEST")
        if request.get("status") not in {None, "complete"}:
            raise GraphError("ACTIVE_PLANNING_REQUEST_NOT_COMPLETE")
        if "reasons" in request and request["reasons"] != []:
            raise GraphError("ACTIVE_PLANNING_REQUEST_HAS_REASONS")
        if "warnings" in request and request["warnings"] != []:
            raise GraphError("ACTIVE_PLANNING_REQUEST_HAS_WARNINGS")
        if request.get("schema") != ACTIVE_PLANNING_SCHEMA:
            raise GraphError("INVALID_ACTIVE_PLANNING_SCHEMA")
        producer = require_string(request.get("producer"), "active_planning.producer")
        if producer not in ACTIVE_PLANNING_PRODUCERS:
            raise GraphError("INVALID_ACTIVE_PLANNING_PRODUCER")
        supplied_heads = request.get("graph_heads")
        if not isinstance(supplied_heads, list) or not supplied_heads:
            raise GraphError("MISSING_REF:active_planning.graph_heads")
        normalized_heads = [
            require_id(value, "active_planning.graph_heads") for value in supplied_heads
        ]
        if len(set(normalized_heads)) != len(normalized_heads):
            raise GraphError("DUPLICATE_ACTIVE_PLANNING_GRAPH_HEAD")
        if normalized_heads != list(graph.heads):
            raise GraphError("STALE_ACTIVE_PLANNING_FRONTIER")
        current_ref_set = _current_ref_set(graph)
        supplied_refs = validate_ref_set(
            request.get("current_ref_set"), "active_planning.current_ref_set"
        )
        if not ref_sets_equal(supplied_refs, current_ref_set):
            raise GraphError("STALE_CODE_HEAD:active_planning.current_ref_set")
        review = _review(graph, request.get("review"))
        raw_rows = request.get("rows")
        if not isinstance(raw_rows, list):
            raise GraphError("MISSING_REF:active_planning.rows")
        rows = [_row(graph, row) for row in raw_rows]
        row_ids = [row["case_id"] for row in rows]
        if len(set(row_ids)) != len(row_ids):
            raise GraphError("DUPLICATE_ACTIVE_PLANNING_CASE")
        active_ids = sorted(
            case_id
            for case_id, case in graph.cases.items()
            if case["outcome"] not in INACTIVE_OUTCOMES
        )
        if sorted(row_ids) != active_ids:
            missing = sorted(set(active_ids) - set(row_ids))
            unexpected = sorted(set(row_ids) - set(active_ids))
            if missing:
                raise GraphError("MISSING_ACTIVE_PLANNING_CASE:" + ",".join(missing))
            raise GraphError("INACTIVE_ACTIVE_PLANNING_CASE:" + ",".join(unexpected))
        return {
            "status": "complete",
            "reasons": [],
            "warnings": [],
            "schema": ACTIVE_PLANNING_SCHEMA,
            "producer": producer,
            "review": review,
            "graph_heads": list(graph.heads),
            "current_ref_set": current_ref_set,
            "rows": sorted(rows, key=lambda row: row["case_id"]),
        }
    except GraphError as exc:
        return _error_result(exc)
