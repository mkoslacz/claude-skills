"""Read-only per-case projection over the V4 event graph.

The graph records every value this module returns; until now nothing read them
back out. ``lint`` answers with aggregate counts and ``project-cases`` now
answers with ``case_ids``, so a report needing *this* case's attempts, *this*
case's first sighting, or the verdict its last ingress reached has a command to
call and an honest way to fill the cell. Copying the value forward from a
previous report is the carry-forward this module exists to remove.

Nothing here appends, locks, or mutates.  ``load_graph`` is side-effect free, so
running this against a live ledger cannot change it.

Three questions reach this module.  Every skill that cites it asks the first —
*given this case ID, what is its history* — and passes ``--case-id``.  The
second is the census ``summarize_cases`` answers — *how many cases, how did they
come out, which are still active* — which wants no rows at all and used to be
paid for with the whole projection.  The Known Issues re-derivation asks the
third: *given this described subject, does a case already exist for it*, with no
ID in hand and the whole graph to search.  Only ``title`` can answer that, because it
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

from .artifact_binding import artifact_binding_projection
from .model import Graph, GraphError, LedgerError, load_graph, require_id
from .schema import INACTIVE_OUTCOMES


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

# The whole-graph census answers a different question from the per-case read and
# says so in its own schema key: a consumer that finds this value is holding a
# summary and must not read it as a projection with the rows left out.
PROJECT_CASES_SUMMARY_SCHEMA = "lineage-project-cases-summary/v1"

# The four per-case values the census keeps.  `case_id` so a case can be opened,
# and the three state fields because the question the census exists to answer —
# how much work is open, and in what condition — is exactly those three counted.
SUMMARY_RETAINED_CASE_FIELDS = ("case_id", "evidence_state", "outcome", "work_state")

# Everything a full row carries that the census does not.  Stated in the output
# rather than left to be discovered, for the same reason `absent` exists: an
# omission a consumer has to infer is one it will eventually infer wrongly.
# `title` is the load-bearing member — without it the census cannot answer
# "does a case already exist for this described subject", and that check keeps
# the full-graph read (`#### Matching a described subject to a case`).
SUMMARY_OMITTED_CASE_FIELDS = (
    "absent",
    "attempt_count",
    "attempts",
    "earliest_observation",
    "history_incomplete",
    "last_ingress_match",
    "observation_count",
    "title",
)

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


def project_artifact_bindings(
    root: Path | str, artifact_ids: list[str] | tuple[str, ...] | None = None
) -> dict[str, Any]:
    """Project immutable original and effective document bindings by artifact.

    This is intentionally separate from the case projection: a locator
    correction changes neither a case nor an attempt, and smuggling it into a
    case row would imply repair evidence that the relation never carries.
    """

    try:
        graph = load_graph(root)
    except LedgerError as exc:
        return {"status": "unavailable", "reasons": [str(exc)], "warnings": []}
    except GraphError as exc:
        return {"status": "invalid", "reasons": [str(exc)], "warnings": []}

    if artifact_ids is None:
        selected = sorted(graph.artifacts)
    else:
        try:
            normalized = [
                require_id(value, "request.artifact_ids") for value in artifact_ids
            ]
        except GraphError as exc:
            return {"status": "invalid", "reasons": [str(exc)], "warnings": []}
        if len(set(normalized)) != len(normalized):
            return {
                "status": "invalid",
                "reasons": ["DUPLICATE_ARTIFACT_ID"],
                "warnings": [],
            }
        missing = [value for value in normalized if value not in graph.artifacts]
        if missing:
            return {
                "status": "unavailable",
                "reasons": [
                    f"MISSING_REF:artifact:{value}" for value in sorted(missing)
                ],
                "warnings": [],
            }
        selected = sorted(normalized)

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
    return {
        "status": "complete",
        "reasons": [],
        "warnings": [],
        "graph_heads": list(graph.heads),
        "artifact_bindings": [
            artifact_binding_projection(graph, artifact_id) for artifact_id in selected
        ],
    }


def _active_state_key(row: dict[str, Any]) -> str:
    """Group one active case by the three states that decide what to do with it."""

    return f"{row['outcome']}/{row['work_state']}/{row['evidence_state']}"


def summarize_cases(root: Path | str) -> dict[str, Any]:
    """Return the bounded whole-graph census: counts per outcome, active IDs.

    One consumer of the full projection never wanted the rows.  A Known Issues
    re-derivation asks how many cases exist, how they came out, and which ones
    are still active — and paid 480 KB on this project's own ledger to read 248
    titles, 216 observations and every attempt in order to count four numbers.
    That is the read this exists to replace; measured on the same ledger the
    census is ~4 KB.

    Derived from ``project_cases`` rather than from a second graph walk, so the
    census cannot disagree with the projection it summarizes, and every status
    the projection can answer with — ``ambiguous`` on a divergent frontier,
    ``unavailable`` on a missing ledger — arrives here unchanged and with no
    counts attached.  A summary of a graph that has not decided its own state
    would be the projection's one refusal, silently answered.

    ``active`` is *outcome not in* ``INACTIVE_OUTCOMES``, not ``outcome ==
    "open"``: ``regressed`` is live work too, and a census that dropped it would
    be a silent truncation of exactly the list it is read for.
    """

    result = project_cases(root)
    summary: dict[str, Any] = {
        "schema": PROJECT_CASES_SUMMARY_SCHEMA,
        "status": result["status"],
        "reasons": list(result["reasons"]),
        "warnings": list(result["warnings"]),
    }
    # Absent on `unavailable` and `invalid`, where no graph was loaded at all.
    if "graph_heads" in result:
        summary["graph_heads"] = list(result["graph_heads"])
    rows = result.get("cases")
    if not isinstance(rows, list):
        return summary

    outcome_counts: dict[str, int] = {}
    active_counts: dict[str, int] = {}
    active_cases: dict[str, list[str]] = {}
    for row in rows:
        outcome = row["outcome"]
        outcome_counts[outcome] = outcome_counts.get(outcome, 0) + 1
        if outcome in INACTIVE_OUTCOMES:
            continue
        key = _active_state_key(row)
        active_counts[key] = active_counts.get(key, 0) + 1
        active_cases.setdefault(key, []).append(row["case_id"])

    summary["case_count"] = len(rows)
    summary["outcome_counts"] = dict(sorted(outcome_counts.items()))
    # The counts are emitted beside the lists they are the lengths of because
    # the consumer is an agent reading JSON, and "77" read off a key is a fact
    # while 77 counted by eye down a list is a guess.
    summary["active_case_count"] = sum(active_counts.values())
    summary["active_case_counts"] = dict(sorted(active_counts.items()))
    summary["active_cases"] = {
        key: sorted(case_ids) for key, case_ids in sorted(active_cases.items())
    }
    summary["omitted_case_fields"] = list(SUMMARY_OMITTED_CASE_FIELDS)
    return summary
