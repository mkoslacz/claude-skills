"""Read-only integrity linter for the V4 event graph."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .locator import parse_document_ref
from .model import Graph, GraphError, LedgerError, load_graph
from .snapshot import SnapshotError, file_digest


def local_repository_keys(graph: Graph) -> frozenset[str]:
    """The repository keys a lint root may be assumed to be a checkout of.

    Nothing on the graph records which registered repository the ledger's own
    directory belongs to: ``snapshot`` is *told* its repository at call time,
    and ``lint`` is given only ``--root``.  With exactly one registered
    repository there is nothing else the root could be a checkout of, because
    every ref set on that graph names that repository.  With more than one,
    ``lint`` cannot tell which checkout it is standing in, and two repositories
    of one project routinely hold the same relative paths — this toolkit alone
    names ``docs/audits/code-review-report-v4.md`` by convention — so guessing
    would compare an artifact's digest against a different repository's file
    and report a mutation that never happened.  It resolves nothing instead,
    and the census records how many artifacts that skipped, so the skip is
    visible rather than silent.
    """

    if len(graph.repositories) != 1:
        return frozenset()
    return frozenset(repository["repo_key"] for repository in graph.repositories.values())


def check_registered_documents(root: Path | str, graph: Graph) -> tuple[dict[str, int], tuple[str, ...]]:
    """Compare each registered artifact's bound digest against its local file.

    Returns the census of what happened to every artifact on the graph, and the
    IDs whose document is present and no longer matches.  Both come from one
    pass, so the count and the named set cannot drift apart.

    The digest is already on the graph and the path is already inside
    ``document_ref``, so the whole check is one read per artifact.  **Measured**
    on a copy of this toolkit's own ledger — 62 registered artifacts, 1.15 MiB
    of ``docs/`` — at 2.2 ms, against 1795 ms for the :func:`load_graph` it runs
    after: **0.1% of a lint**.  There is deliberately no opt-out, and the reason
    is the ratio rather than the milliseconds, which will rot.  This check is
    linear in artifact *bytes* and graph loading is linear in *events*; a ledger
    grows both together, so the share stays roughly where it is.  The criterion
    for revisiting is therefore stated and not a number: make it opt-out if a
    measurement ever shows it costing more than the graph load it follows.

    Four outcomes, and only one of them is a defect:

    ``verified``
        Present at the locator's path under ``root``, bytes match.
    ``mutated``
        Present, bytes differ.  The finalized document was edited after it was
        registered; this is what the check exists to find.
    ``unavailable``
        Nothing readable at that path in this checkout — missing, moved, or a
        directory now.  **Not a warning of any kind.**  A worktree may
        legitimately lack ``docs/``, a finished artifact may have been archived,
        and a ledger only grows — so warning here would fire on ordinary states
        forever and train readers to skim past the warning that matters.
        ``verify-artifact`` already calls this same condition ``unavailable``
        rather than invalid.
    ``other_repository``
        The locator names a repository this root is not established to be a
        checkout of (see :func:`local_repository_keys`).  Not checkable here.

    The pass is read-only and offline, as every ``lint`` path must be.  It
    re-parses each locator through :func:`lineage.locator.parse_document_ref`
    rather than restating the grammar; ``_apply_artifact`` validated the same
    string before it entered the projection, so the parse cannot fail here.
    """

    root_path = Path(root)
    checkout_keys = local_repository_keys(graph)
    census = {"verified": 0, "mutated": 0, "unavailable": 0, "other_repository": 0}
    mutated: list[str] = []
    for artifact_id, artifact in sorted(graph.artifacts.items()):
        locator = parse_document_ref(artifact["document_ref"], "document_ref")
        if locator.repo_key not in checkout_keys:
            census["other_repository"] += 1
            continue
        try:
            actual_digest = file_digest(root_path.joinpath(*locator.path.split("/")))
        except SnapshotError:
            # One seam for every "the bytes are not here" condition — missing,
            # moved, a directory now, unreadable — because `file_digest` already
            # wraps every `OSError` and `verify_finalized_artifact` already
            # answers `unavailable` from exactly this except.  An `is_file()`
            # pre-check in front of it would be a second branch that no input
            # can reach separately.
            census["unavailable"] += 1
            continue
        if actual_digest == artifact["content_digest"]:
            census["verified"] += 1
        else:
            census["mutated"] += 1
            mutated.append(artifact_id)
    return census, tuple(mutated)


def lint(root: Path | str) -> dict[str, Any]:
    """Materialize and validate every immutable event.

    ``complete`` means the graph itself is internally consistent.  A divergent
    frontier is not lost data, but it is deliberately reported as
    ``ambiguous`` until a reconciliation event joins it.  A caller must not use
    an ambiguous graph as authorization to continue a flow.

    Registered documents are checked on every graph that loads, including an
    ambiguous one: a mutated artifact is orthogonal to a divergent frontier and
    is exactly as worth knowing about there.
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
    document_integrity, mutated_artifacts = check_registered_documents(root, graph)
    if mutated_artifacts:
        # A warning and never an error, for the reason the census documents: an
        # artifact someone archived must not make `lint` non-complete, so the
        # one channel that can carry a real mutation is the one that carries no
        # authority.  The graph is still internally consistent — its digest is
        # intact and it is the local file that moved away from it.
        warnings.append("ARTIFACT_BYTES_MUTATED:" + ",".join(mutated_artifacts))
    if graph.errors:
        return {
            "status": "ambiguous",
            "errors": [],
            "warnings": warnings + sorted(set(graph.errors)),
            "graph_heads": list(graph.heads),
            "document_integrity": document_integrity,
        }
    if len(graph.heads) != 1:
        return {
            "status": "ambiguous",
            "errors": [],
            "warnings": warnings + ["PARALLEL_GRAPH_HEADS_REQUIRE_RECONCILIATION"],
            "graph_heads": list(graph.heads),
            "document_integrity": document_integrity,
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
        # Always present, never conditional: a census that appeared only when
        # something was wrong would leave a reader unable to tell "checked and
        # clean" from "silently checked nothing", which is the same
        # detectable-but-not-detected gap this check was added to close.
        "document_integrity": document_integrity,
    }
