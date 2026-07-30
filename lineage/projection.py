"""Read-only per-case projection over the V4 event graph.

The graph records every value this module returns; until now nothing read them
back out.  ``lint`` answers with aggregate counts and ``resolve`` answers with
``case_ids``, so a report needing *this* case's attempts, *this* case's first
sighting, or the verdict its last ingress reached had no command to call and no
honest way to fill the cell.  Copying the value forward from a previous report
is the carry-forward this module exists to remove.

Nothing here appends, locks, or mutates.  ``load_graph`` is side-effect free, so
running this against a live ledger cannot change it.

Two questions reach this module from opposite directions.  Every skill that
cites it asks the first — *given this case ID, what is its history* — and passes
``--case-id``.  One consumer asks the second, the Known Issues re-derivation:
*given this described subject, does a case already exist for it*, with no ID in
hand and the whole graph to search.  Only ``title`` can answer that, because it
is the only subject text the graph stores: no event type in the schema carries a
``problem`` or a ``location`` field, so an observation can report where it was
made — artifact, run, ref set — but never what it was about.  ``title`` is
returned per case for that reason and is not decoration.

That answer is a comparison of wording, not an identity check, and it is
reported as one.  A fingerprint would be exact, but it is a digest of a finding
row the asking subject does not have — a subject filed as unobserved has no
finding row anywhere, which is what makes it unobserved — so exactness is not
available at this end of the question.  Where a title was cut short the
comparison is marked ``TITLE_TRUNCATED`` rather than allowed to read as a miss.

Ordering is taken from ``Graph.topological_order`` rather than from the position
of an id inside ``case["observations"]``.  The two agree on a linear history,
but a reconciliation concatenates the parallel parents' lists in parent order
(``model.py`` ``_merge_case_state``), so list position stops meaning "earliest"
exactly when two branches have been joined.  The event order is the graph's own
answer and stays correct there.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .model import Graph, GraphError, LedgerError, load_graph, require_id


# A case can lack each of the three values for a reason the consumer must print
# rather than paper over.  An empty cell that silently reads as `new` is the
# defect; an empty cell with a reason is the honest answer.
NO_ATTEMPT_RECORDED = "NO_ATTEMPT_RECORDED"
NO_OBSERVATION_RECORDED = "NO_OBSERVATION_RECORDED"
NO_INGRESS_MATCH_RECORDED = "NO_INGRESS_MATCH_RECORDED"

# The fourth absence has a different shape from the other three: the value is
# present but is a *prefix* of itself.  It exists because `title` is the only
# subject text the graph holds at all — no event type carries a `problem` or a
# `location` field, so matching a described subject against the case list is
# matching against titles or it is nothing.  A title cut short by an ingesting
# skill still matches on its head and silently fails on its tail, which is a
# false negative in the one direction that matters: concluding "no case exists"
# for a subject that has one.  Reported as an absence, the consumer is told the
# comparison was inconclusive instead of reading a miss as a clean answer.
TITLE_TRUNCATED = "TITLE_TRUNCATED"

# Detected by the ellipsis an ingesting skill writes, never by a length
# threshold.  Nothing in this package caps a title, so a threshold would be a
# guess about someone else's convention: measured on this project's own ledger,
# every one of the 20 truncated titles ends in U+2026 and one *untruncated*
# title is exactly as long as they are.  A length test would have called that
# one truncated and would break the moment a skill picked a different width.
TITLE_TRUNCATION_MARKERS = ("…", "...")


def _observation_order(graph: Graph) -> dict[str, int]:
    """Rank every observation id by the position of the event that recorded it."""

    ranks: dict[str, int] = {}
    for rank, event_id in enumerate(graph.topological_order):
        event = graph.events[event_id]
        payload = event["payload"]
        if event["event_type"] == "observation_recorded":
            observation_id = payload.get("observation_id")
            if isinstance(observation_id, str):
                ranks.setdefault(observation_id, rank)
        elif event["event_type"] == "review_ingested":
            for operation in payload.get("case_operations", []):
                if not isinstance(operation, dict):
                    continue
                observation = operation.get("observation")
                if not isinstance(observation, dict):
                    continue
                observation_id = observation.get("observation_id")
                if isinstance(observation_id, str):
                    ranks.setdefault(observation_id, rank)
    return ranks


def _last_ingress_match_by_case(graph: Graph) -> dict[str, dict[str, Any]]:
    """Return each case's most recent ingress verdict, by event order.

    The verdict reported is the one the model materialized in
    ``review_projections``; the event payload supplies only the order and the
    ``(artifact_id, producer_key)`` key.  A payload row the model did not
    materialize is therefore never reported as a verdict.
    """

    latest: dict[str, dict[str, Any]] = {}
    for event_id in graph.topological_order:
        event = graph.events[event_id]
        if event["event_type"] != "review_ingested":
            continue
        payload = event["payload"]
        artifact = payload.get("artifact")
        if not isinstance(artifact, dict):
            continue
        artifact_id = artifact.get("artifact_id")
        for operation in payload.get("case_operations", []):
            if not isinstance(operation, dict):
                continue
            producer_key = operation.get("producer_key")
            # Projection keys are ``(str, str)``. A non-string half could never
            # match one, so skipping is what the lookup already did.
            if not isinstance(artifact_id, str) or not isinstance(producer_key, str):
                continue
            projection = graph.review_projections.get((artifact_id, producer_key))
            if projection is None:
                continue
            latest[projection["case_id"]] = {
                "match": projection["match"],
                "artifact_id": artifact_id,
                "producer_key": producer_key,
                "observation_id": projection["observation_id"],
                "related_case_ids": list(projection["related_case_ids"]),
            }
    return latest


def _project_case(
    graph: Graph,
    case_id: str,
    *,
    observation_ranks: dict[str, int],
    ingress_matches: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    case = graph.cases[case_id]

    attempt_ids = list(case["attempts"])
    attempts = []
    for attempt_id in attempt_ids:
        attempt = graph.attempts[attempt_id]
        attempts.append(
            {
                "attempt_id": attempt_id,
                "guide_artifact_id": attempt["guide_artifact_id"],
                "hypothesis_id": attempt["hypothesis_id"],
                "hypothesis_digest": attempt["hypothesis_digest"],
                "root_cause_digest": attempt["root_cause_digest"],
                "work_state": attempt["work_state"],
                "evidence_state": attempt["evidence_state"],
                "case_ids": list(attempt["case_ids"]),
            }
        )

    observation_ids = list(case["observations"])
    earliest_observation: dict[str, Any] | None = None
    if observation_ids:
        earliest_id = min(
            observation_ids,
            key=lambda value: (
                observation_ranks.get(value, len(graph.topological_order)),
                value,
            ),
        )
        observation = graph.observations[earliest_id]
        earliest_observation = {
            "observation_id": earliest_id,
            "artifact_id": observation["artifact_id"],
            "run_id": observation["run_id"],
            "status": observation["status"],
            "ref_set": observation["ref_set"],
        }

    projected: dict[str, Any] = {
        "case_id": case_id,
        "title": case["title"],
        "outcome": case["outcome"],
        "work_state": case["work_state"],
        "evidence_state": case["evidence_state"],
        "history_incomplete": case["history_incomplete"],
        # Both keys are always present.  A case with no attempts reports 0 and
        # an empty list, never a missing key a consumer could read as unknown.
        "attempt_count": len(attempts),
        "attempts": attempts,
        "observation_count": len(observation_ids),
        "earliest_observation": earliest_observation,
        "last_ingress_match": ingress_matches.get(case_id),
        "absent": [],
    }
    if not attempts:
        projected["absent"].append(NO_ATTEMPT_RECORDED)
    if earliest_observation is None:
        projected["absent"].append(NO_OBSERVATION_RECORDED)
    if projected["last_ingress_match"] is None:
        # A review ingest is atomic: a non-`complete` one appends nothing, so
        # the graph's only truthful statement is that no verdict was recorded
        # for this case — never that the case is `new`.
        projected["absent"].append(NO_INGRESS_MATCH_RECORDED)
    if case["title"].rstrip().endswith(TITLE_TRUNCATION_MARKERS):
        projected["absent"].append(TITLE_TRUNCATED)
    return projected


def project_cases(
    root: Path | str, case_ids: list[str] | tuple[str, ...] | None = None
) -> dict[str, Any]:
    """Project per-case attempts, first sighting and last ingress verdict.

    ``case_ids`` restricts the projection to exactly those cases, so an id that
    does not exist answers ``unavailable`` instead of being silently missing
    from a longer list.  Omitting it projects every case.

    Like ``lint``, a divergent frontier is reported ``ambiguous`` and no case
    rows are returned: after a split the materialized state belongs to one
    branch only, and presenting it as the answer would be the projection
    asserting something the graph has not yet decided.
    """

    try:
        graph = load_graph(root)
    except LedgerError as exc:
        return {"status": "unavailable", "reasons": [str(exc)], "warnings": []}
    except GraphError as exc:
        return {"status": "invalid", "reasons": [str(exc)], "warnings": []}

    if case_ids is None:
        selected = sorted(graph.cases)
    else:
        try:
            normalized = [require_id(value, "request.case_ids") for value in case_ids]
        except GraphError as exc:
            return {"status": "invalid", "reasons": [str(exc)], "warnings": []}
        if len(set(normalized)) != len(normalized):
            return {
                "status": "invalid",
                "reasons": ["DUPLICATE_CASE_ID"],
                "warnings": [],
            }
        missing = [value for value in normalized if value not in graph.cases]
        if missing:
            return {
                "status": "unavailable",
                "reasons": [f"MISSING_REF:case:{value}" for value in sorted(missing)],
                "warnings": [],
            }
        selected = sorted(normalized)

    warnings: list[str] = []
    legacy_cases = sorted(
        case_id for case_id in selected if graph.cases[case_id]["history_incomplete"]
    )
    if legacy_cases:
        warnings.append("HISTORY_INCOMPLETE:" + ",".join(legacy_cases))

    if graph.errors:
        return {
            "status": "ambiguous",
            "reasons": sorted(set(graph.errors)),
            "warnings": warnings,
            "graph_heads": list(graph.heads),
        }
    if len(graph.heads) != 1:
        return {
            "status": "ambiguous",
            "reasons": ["PARALLEL_GRAPH_HEADS_REQUIRE_RECONCILIATION"],
            "warnings": warnings,
            "graph_heads": list(graph.heads),
        }

    observation_ranks = _observation_order(graph)
    ingress_matches = _last_ingress_match_by_case(graph)
    return {
        "status": "complete",
        "reasons": [],
        "warnings": warnings,
        "graph_heads": list(graph.heads),
        "cases": [
            _project_case(
                graph,
                case_id,
                observation_ranks=observation_ranks,
                ingress_matches=ingress_matches,
            )
            for case_id in selected
        ],
    }
