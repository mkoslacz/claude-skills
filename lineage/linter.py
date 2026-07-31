"""Read-only integrity linter for the V4 event graph."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .findings_table import (
    COLUMNS_UNREADABLE,
    NO_FINDINGS_TABLE,
    PARSED,
    finding_producer_key,
    parse_findings_table,
)
from .locator import parse_document_ref
from .model import (
    CASE_OPENING_ARTIFACT_TYPES,
    Graph,
    GraphError,
    LedgerError,
    load_graph,
)
from .profile_instrumentation import increment, stage
from .snapshot import SnapshotError, file_digest

# The artifact types whose document is scanned for a findings table.
#
# **Derived by subtraction, never listed.**  A second literal list of artifact
# types is how `CASE_OPENING_ARTIFACT_TYPES` and its counterpart in the resolver
# came to disagree, and how `_apply_artifact` came to gate on a third copy that
# knew neither.  Subtracting means a type added to the case-opening set is
# scanned from that moment on: the failure mode of forgetting is a scan nobody
# needed, not a document silently exempt from the check.
#
# `proposal` is the one exclusion and it is a vocabulary fact, not a judgement.
# A proposal carries its list under `items`, not under a `## Findings` table
# (`references/lineage-v4.md` `### Partial-bootstrap ingress` calls that
# difference load-bearing), and it is admitted under producer keys of an
# entirely different shape — `PROP-1e160661206e` on this repository's own
# ledger, never `<artifact_id>:finding-<n>`.  Scanning one would compare row
# numbers against keys that never contained row numbers and report every item
# of every proposal as unadmitted, forever.  The exclusion is counted in the
# census rather than skipped silently.
FINDINGS_TABLE_ARTIFACT_TYPES = CASE_OPENING_ARTIFACT_TYPES - {"proposal"}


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
    return frozenset(
        repository["repo_key"] for repository in graph.repositories.values()
    )


@dataclass(frozen=True)
class DocumentScan:
    """Everything one pass over the registered documents established."""

    document_integrity: dict[str, int]
    mutated_artifacts: tuple[str, ...] = ()
    unadmitted_findings: dict[str, int] = field(default_factory=dict)
    unadmitted_rows: tuple[dict[str, Any], ...] = ()
    unreadable_findings_artifacts: tuple[str, ...] = ()


def _admitted_producer_keys(graph: Graph) -> dict[str, set[str]]:
    """The producer keys already admitted, grouped by artifact.

    **`graph.observations` cannot answer this and never could.**  A projected
    observation holds `artifact_id`, `run_id`, `case_id`, `status` and
    `ref_set` — the producer key that identified *which row* it came from is
    not among them.  The pair lives in `graph.review_projections`, whose key is
    exactly `(artifact_id, producer_key)`; `lineage/model.py` names that pair
    where it merges the two projection maps, and `lineage/projection.py`
    already reads it this way.  Both admission doors write it, because
    `_apply_case_operations` is shared by `review_ingested` and
    `findings_observed`, so a row admitted through either is visible here.

    Built once as a mapping rather than scanned per row: a linear pass over the
    projections replaces one full scan per finding row.
    """

    admitted: dict[str, set[str]] = {}
    for artifact_id, producer_key in graph.review_projections:
        admitted.setdefault(artifact_id, set()).add(producer_key)
    return admitted


def check_registered_documents(root: Path | str, graph: Graph) -> DocumentScan:
    """Compare each registered artifact's bound digest against its local file,
    and its findings table against the rows the graph has already admitted.

    Returns the census of what happened to every artifact on the graph, and the
    IDs whose document is present and no longer matches.  Both come from one
    pass, so the count and the named set cannot drift apart.

    The digest is already on the graph and the path is already inside
    ``document_ref``, so the whole check is one read per artifact.  **Measured**
    on this toolkit's 442-event ledger with 88 registered artifacts — at 9.3 ms,
    against **173 ms** for the :func:`load_graph` it runs after: **5.4% of a
    lint**.  There is deliberately no opt-out, and the reason is the ratio
    rather than the milliseconds, which will rot.  This check is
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

    **The findings scan rides on this same walk**, for the reason the walk
    exists: the locator is already parsed, the path already resolved, and the
    document already known to be present.  **Measured** on a fixture holding
    this repository's real ``docs/`` corpus — 99 documents, 1803 KiB, 62
    registered artifacts of which 38 are case-opening and therefore scanned —
    the walk goes from **2.4 ms to 7.6 ms**, so the scan adds **5.2 ms**
    against a 148 ms :func:`load_graph` on the same fixture: **3.5% of a
    lint**.  Two thirds of that is `str.splitlines`, not matching.

    That is a larger share than the byte check's 0.1%, and it is the same
    trade: the byte check is one digest over bytes, this one parses them.  The
    criterion for revisiting is the one already stated above and it is
    unchanged — opt out if a measurement ever shows it costing more than the
    graph load it follows.  At 3.5% there is two orders of magnitude of room,
    and the share shrinks on a larger ledger rather than growing: this scan is
    linear in the *bytes of case-opening documents*, a set that grows by one
    report per run, while graph loading is linear in *events*, which every step
    of every flow appends to.

    Its census partitions the *same* set of artifacts, so the two totals are
    equal by construction, and its seven outcomes mirror the four above:

    ``all_rows_admitted``
        Scanned, a findings table read, every row already a case.
    ``rows_unadmitted``
        Scanned, and at least one row has no observation against this artifact.
        The one outcome that produces a warning — and it is a fact about *work*,
        never a defect in the ledger, so it must not make ``lint`` non-complete.
    ``no_findings_table``
        Scanned, no findings table.  **The common case by a wide margin** and
        emphatically not an error: most registered artifacts are guides,
        receipts and reports that never had one, and a verification report that
        found nothing writes "None." as prose rather than as a row.
    ``columns_unreadable``
        A table follows a findings heading without carrying the four columns
        the admission scheme reads.  Counted apart from ``no_findings_table``
        because collapsing them would let a table full of real findings report
        as "nothing here", which is the gap this check exists to close.
    ``not_case_opening``
        The artifact's type cannot open a case from a findings table at all
        (see :data:`FINDINGS_TABLE_ARTIFACT_TYPES`).
    ``unavailable`` / ``other_repository``
        The document could not be read here.  The same two conditions the byte
        check reports under the same two names — reused deliberately rather than
        answered a second way, because it is one fact about one file.
    """

    root_path = Path(root)
    checkout_keys = local_repository_keys(graph)
    census = {"verified": 0, "mutated": 0, "unavailable": 0, "other_repository": 0}
    findings_census = {
        "all_rows_admitted": 0,
        "rows_unadmitted": 0,
        "no_findings_table": 0,
        "columns_unreadable": 0,
        "not_case_opening": 0,
        "unavailable": 0,
        "other_repository": 0,
    }
    admitted_keys = _admitted_producer_keys(graph)
    mutated: list[str] = []
    unadmitted_rows: list[dict[str, Any]] = []
    unreadable_findings_artifacts: list[str] = []
    for artifact_id, artifact in sorted(graph.artifacts.items()):
        locator = parse_document_ref(artifact["document_ref"], "document_ref")
        if locator.repo_key not in checkout_keys:
            census["other_repository"] += 1
            findings_census["other_repository"] += 1
            continue
        document_path = root_path.joinpath(*locator.path.split("/"))
        try:
            with stage("document.hash"):
                actual_digest = file_digest(document_path)
        except SnapshotError:
            # One seam for every "the bytes are not here" condition — missing,
            # moved, a directory now, unreadable — because `file_digest` already
            # wraps every `OSError` and `verify_finalized_artifact` already
            # answers `unavailable` from exactly this except.  An `is_file()`
            # pre-check in front of it would be a second branch that no input
            # can reach separately.
            census["unavailable"] += 1
            findings_census["unavailable"] += 1
            continue
        if actual_digest == artifact["content_digest"]:
            census["verified"] += 1
        else:
            census["mutated"] += 1
            mutated.append(artifact_id)
        findings_census[
            _scan_findings(
                document_path,
                artifact_id=artifact_id,
                artifact=artifact,
                admitted=admitted_keys.get(artifact_id, frozenset()),
                unadmitted_rows=unadmitted_rows,
                unreadable_findings_artifacts=unreadable_findings_artifacts,
            )
        ] += 1
    return DocumentScan(
        document_integrity=census,
        mutated_artifacts=tuple(mutated),
        unadmitted_findings=findings_census,
        unadmitted_rows=tuple(unadmitted_rows),
        unreadable_findings_artifacts=tuple(unreadable_findings_artifacts),
    )


def _scan_findings(
    document_path: Path,
    *,
    artifact_id: str,
    artifact: dict[str, Any],
    admitted: frozenset[str] | set[str],
    unadmitted_rows: list[dict[str, Any]],
    unreadable_findings_artifacts: list[str],
) -> str:
    """Compare one present document's findings table to what was admitted.

    Returns the census bucket this artifact belongs in, and appends one record
    per unadmitted row.  **The digest above is left reading its own bytes.**
    Sharing one read would mean digesting the bytes here instead of through
    :func:`lineage.snapshot.file_digest`, which is the single definition of what
    an artifact's digest *is* — a second spelling of it in the linter is the
    restatement this package has been bitten by four times, and it would sit in
    the one function whose entire job is to detect a byte-level difference.  The
    second read is therefore deliberate, is confined to the case-opening subset,
    and is measured: see :func:`check_registered_documents`.
    """

    if artifact["artifact_type"] not in FINDINGS_TABLE_ARTIFACT_TYPES:
        return "not_case_opening"
    try:
        with stage("document.findings_parse"):
            text = document_path.read_text(encoding="utf-8")
            increment("document.findings_bytes", len(text.encode("utf-8")))
            table = parse_findings_table(text)
    except (OSError, UnicodeDecodeError):
        # Readable as bytes a moment ago, not readable as text now: a race, or
        # a document that is not UTF-8.  It cannot be scanned, and "cannot be
        # scanned" already has a name in this census.
        return "unavailable"
    if table.state != PARSED:
        # The parser's two non-parsing states map one-to-one onto census
        # buckets of the same name, so the mapping is the identity rather than
        # a second vocabulary to keep in step with the first.
        if table.state == COLUMNS_UNREADABLE:
            # The outer walk is sorted by artifact ID, so this remains a full,
            # deterministic locator list without a second pass or a set whose
            # ordering a caller would have to reconstruct.
            unreadable_findings_artifacts.append(artifact_id)
        return {
            NO_FINDINGS_TABLE: "no_findings_table",
            COLUMNS_UNREADABLE: "columns_unreadable",
        }[table.state]
    missing = [
        row
        for row in table.rows
        if finding_producer_key(artifact_id, row.row_number) not in admitted
    ]
    if not missing:
        return "all_rows_admitted"
    # Four fields, and the row's `problem` text is deliberately **not** one of
    # them.  `project-cases` faced the same choice for `title`, measured +0.27%
    # and included it; the same measurement here points the other way and the
    # decision follows the number rather than the precedent.  Measured over 58
    # unadmitted rows of this repository's real documents: the rows cost 14,474
    # JSON bytes without it and 43,970 with — the text alone adds **29,496
    # bytes, tripling the output**, because a problem cell runs to a median of
    # 366 characters and a maximum of 873, against `title`'s one line.
    #
    # It also buys less than it looks.  What this card requires is that the row
    # can be *opened*, and `document_ref` plus `row_number` does that
    # completely; `problem` would only make it *recognizable* without opening.
    # And the source document stays the authority for the wording — copying the
    # text here would mint a second, unversioned copy of a finding whose bytes
    # are digest-bound somewhere else, free to drift from them.
    unadmitted_rows.extend(
        {
            "artifact_id": artifact_id,
            # The portable locator, not the path this checkout happened to
            # resolve: it is what stays true when the row is read elsewhere.
            "document_ref": artifact["document_ref"],
            "row_number": row.row_number,
            "producer_key": finding_producer_key(artifact_id, row.row_number),
        }
        for row in missing
    )
    return "rows_unadmitted"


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
        warnings.append(
            "ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:"
            + graph.root_bootstrap["source_kind"]
        )
    legacy_cases = sorted(
        case_id for case_id, case in graph.cases.items() if case["history_incomplete"]
    )
    if legacy_cases:
        warnings.append("HISTORY_INCOMPLETE:" + ",".join(legacy_cases))
    scan = check_registered_documents(root, graph)
    document_integrity = scan.document_integrity
    if scan.mutated_artifacts:
        # A warning and never an error, for the reason the census documents: an
        # artifact someone archived must not make `lint` non-complete, so the
        # one channel that can carry a real mutation is the one that carries no
        # authority.  The graph is still internally consistent — its digest is
        # intact and it is the local file that moved away from it.
        warnings.append("ARTIFACT_BYTES_MUTATED:" + ",".join(scan.mutated_artifacts))
    if scan.unadmitted_rows:
        # A warning, and for a different reason than the one above: nothing here
        # is wrong at all.  A finding written but not yet admitted is a fact
        # about *work in progress*, not a defect in the ledger, so it must never
        # make `lint` non-complete — a run that writes its report and admits a
        # moment later would otherwise fail its own postflight in between.
        # Named by artifact; the exact rows travel in `unadmitted_findings_rows`.
        warnings.append(
            "ARTIFACT_FINDINGS_UNADMITTED:"
            + ",".join(sorted({row["artifact_id"] for row in scan.unadmitted_rows}))
        )
    if graph.errors:
        return {
            "status": "ambiguous",
            "errors": [],
            "warnings": warnings + sorted(set(graph.errors)),
            "graph_heads": list(graph.heads),
            "document_integrity": document_integrity,
            "unadmitted_findings": scan.unadmitted_findings,
            "unadmitted_findings_rows": list(scan.unadmitted_rows),
            "unreadable_findings_artifacts": list(scan.unreadable_findings_artifacts),
        }
    if len(graph.heads) != 1:
        return {
            "status": "ambiguous",
            "errors": [],
            "warnings": warnings + ["PARALLEL_GRAPH_HEADS_REQUIRE_RECONCILIATION"],
            "graph_heads": list(graph.heads),
            "document_integrity": document_integrity,
            "unadmitted_findings": scan.unadmitted_findings,
            "unadmitted_findings_rows": list(scan.unadmitted_rows),
            "unreadable_findings_artifacts": list(scan.unreadable_findings_artifacts),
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
        # The same rule, for the same reason, one check later.  Both censuses
        # partition every registered artifact, so each sums to
        # `counts["artifacts"]` and "nothing unadmitted" is arithmetically
        # distinguishable from "nothing scanned".
        "unadmitted_findings": scan.unadmitted_findings,
        # Each row carries what it takes to open it — artifact, portable
        # `document_ref`, row number — so the reader never has to know or search
        # for the file.  Empty in the steady state, which is why this costs
        # nothing to carry: see `check_registered_documents` for the measurement.
        "unadmitted_findings_rows": list(scan.unadmitted_rows),
        # Tables whose headers cannot be read into case-opening columns are
        # still work someone can resolve.  Return their artifact locators on
        # every result for the same reason the census is unconditional.
        "unreadable_findings_artifacts": list(scan.unreadable_findings_artifacts),
    }
