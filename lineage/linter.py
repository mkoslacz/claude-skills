"""Read-only integrity linter for the V4 event graph."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .model import GraphError, LedgerError, load_graph


def lint(root: Path | str) -> dict[str, Any]:
    """Materialize and validate every immutable event.

    ``complete`` means the graph itself is internally consistent.  A divergent
    frontier is not lost data, but it is deliberately reported as
    ``ambiguous`` until a reconciliation event joins it.  A caller must not use
    an ambiguous graph as authorization to continue a flow.
    """

    try:
        graph = load_graph(root)
    except LedgerError as exc:
        return {"status": "unavailable", "errors": [str(exc)], "warnings": []}
    except GraphError as exc:
        return {"status": "invalid", "errors": [str(exc)], "warnings": []}

    warnings: list[str] = []
    if graph.root_bootstrap is not None:
        # Not an error: the graph is internally consistent, it just started from
        # narrower material than a review of the code.  Every skill runs this
        # linter, so this is the one place the recommendation reaches all of them.
        warnings.append("ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:" + graph.root_bootstrap["source_kind"])
    legacy_cases = sorted(case_id for case_id, case in graph.cases.items() if case["history_incomplete"])
    if legacy_cases:
        warnings.append("HISTORY_INCOMPLETE:" + ",".join(legacy_cases))
    if graph.errors:
        return {
            "status": "ambiguous",
            "errors": [],
            "warnings": warnings + sorted(set(graph.errors)),
            "graph_heads": list(graph.heads),
        }
    if len(graph.heads) != 1:
        return {
            "status": "ambiguous",
            "errors": [],
            "warnings": warnings + ["PARALLEL_GRAPH_HEADS_REQUIRE_RECONCILIATION"],
            "graph_heads": list(graph.heads),
        }
    return {
        "status": "complete",
        "errors": [],
        "warnings": warnings,
        "graph_heads": list(graph.heads),
        "counts": {
            "events": len(graph.events),
            "runs": len(graph.runs),
            "artifacts": len(graph.artifacts),
            "cases": len(graph.cases),
            "observations": len(graph.observations),
            "merge_projections": len(graph.merge_projections),
            "attempts": len(graph.attempts),
        },
    }
