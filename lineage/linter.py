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
from .artifact_binding import (
    artifact_binding_projection,
    binding_uses_bound_revision,
    read_bound_document_bytes,
)
from .locator import parse_document_ref
from .model import (
    CASE_OPENING_ARTIFACT_TYPES,
    Graph,
    GraphError,
    LedgerError,
    load_graph,
)
from .digests import DigestError, file_digest, sha256_bytes

# The artifact types whose document is scanned for a findings table.
#
# **Derived by subtraction, never listed.** A second literal list of artifact
# types is how `CASE_OPENING_ARTIFACT_TYPES` and an earlier preflight copy came
# to disagree, and how `_apply_artifact` came to gate on a third copy that knew
# neither. Subtracting means a type added to the case-opening set is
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
    directory belongs to: an ingress is *told* its repository at call time,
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
    artifact_binding_integrity: dict[str, int]
    artifact_bindings: tuple[dict[str, Any], ...] = ()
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


def _check_artifact_binding(
    root_path: Path,
    *,
    artifact: dict[str, Any],
    binding_state: dict[str, Any],
    checkout_keys: frozenset[str],
    repository_keys: dict[str, str],
) -> tuple[str, bytes | None]:
    """Read one artifact at its governed binding and classify its bytes.

    Bound revisions always use the immutable Git blob.  Legacy registrations
    retain the original worktree compatibility path, including its distinct
    unavailable and other-repository outcomes.
    """

    effective = binding_state["effective_binding"]
    if binding_uses_bound_revision(binding_state):
        resolved = read_bound_document_bytes(
            root_path,
            document_ref=effective["document_ref"],
            document_ref_set=effective["document_ref_set"],
            repo_keys_by_repo_id=repository_keys,
            checkout_repository_keys=checkout_keys,
        )
        if resolved.status != "bytes":
            return resolved.status, None
        assert resolved.raw_bytes is not None
        raw_bytes = resolved.raw_bytes
        return (
            "verified_bytes"
            if sha256_bytes(raw_bytes) == artifact["content_digest"]
            else "digest_mismatch",
            raw_bytes,
        )

    locator = parse_document_ref(effective["document_ref"], "document_ref")
    if locator.repo_key not in checkout_keys:
        return "legacy_other_repository", None
    document_path = root_path.joinpath(*locator.path.split("/"))
    try:
        actual_digest = file_digest(document_path)
    except DigestError:
        return "legacy_unavailable", None
    integrity = (
        "legacy_verified"
        if actual_digest == artifact["content_digest"]
        else "legacy_digest_mismatch"
    )
    try:
        return integrity, document_path.read_bytes()
    except OSError:
        return "legacy_unavailable", None


def check_registered_documents(root: Path | str, graph: Graph) -> DocumentScan:
    """Read every modern artifact from its bound revision, never from ``HEAD``.

    A post-cutover artifact has an explicit ``document_ref_set`` (or a later
    correction relation), so its claimed bytes are read as ``git show
    <revision>:<path>``.  The detailed census distinguishes verified bytes,
    digest mismatch, a missing path at that bound revision and a repository the
    lint root cannot establish.  Historical artifacts without an explicit
    binding retain the former worktree-only check; calling their old locator a
    failed revision binding would rewrite the meaning of immutable history.

    ``document_integrity`` remains the compact compatibility census used by
    existing consumers.  ``artifact_binding_integrity`` is the truthful modern
    breakdown, and ``artifact_bindings`` carries every original/effective pair.
    The findings table is parsed from the same raw bytes that were checked.
    """

    root_path = Path(root)
    checkout_keys = local_repository_keys(graph)
    repository_keys = {
        repo_id: repository["repo_key"]
        for repo_id, repository in graph.repositories.items()
    }
    census = {"verified": 0, "mutated": 0, "unavailable": 0, "other_repository": 0}
    binding_census = {
        "verified_bytes": 0,
        "digest_mismatch": 0,
        "missing_at_bound_revision": 0,
        "unavailable_repository": 0,
        "legacy_verified": 0,
        "legacy_digest_mismatch": 0,
        "legacy_unavailable": 0,
        "legacy_other_repository": 0,
    }
    compatibility_bucket = {
        "verified_bytes": "verified",
        "digest_mismatch": "mutated",
        "missing_at_bound_revision": "unavailable",
        "unavailable_repository": "other_repository",
        "legacy_verified": "verified",
        "legacy_digest_mismatch": "mutated",
        "legacy_unavailable": "unavailable",
        "legacy_other_repository": "other_repository",
    }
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
    bindings: list[dict[str, Any]] = []
    for artifact_id, artifact in sorted(graph.artifacts.items()):
        binding_state = graph.artifact_bindings.get(artifact_id)
        if binding_state is None:
            # Defensive fallback for callers holding a manually assembled Graph.
            # A normal replay initializes this alongside every artifact.
            binding_state = {
                "original_binding": {
                    "document_ref": artifact["document_ref"],
                    "document_ref_set": artifact["document_ref_set"],
                },
                "effective_binding": {
                    "document_ref": artifact["document_ref"],
                    "document_ref_set": artifact["document_ref_set"],
                },
                "original_document_ref_set_explicit": False,
                "correction_event_ids": [],
            }
        integrity, raw_bytes = _check_artifact_binding(
            root_path,
            artifact=artifact,
            binding_state=binding_state,
            checkout_keys=checkout_keys,
            repository_keys=repository_keys,
        )

        binding_census[integrity] += 1
        census[compatibility_bucket[integrity]] += 1
        projection = artifact_binding_projection(graph, artifact_id)
        bindings.append(
            {
                **projection,
                "integrity": integrity,
                "verification_mode": (
                    "bound_revision"
                    if binding_uses_bound_revision(binding_state)
                    else "legacy_worktree"
                ),
            }
        )
        if integrity in {"digest_mismatch", "legacy_digest_mismatch"}:
            mutated.append(artifact_id)
        if raw_bytes is None:
            findings_census[
                "other_repository"
                if integrity in {"unavailable_repository", "legacy_other_repository"}
                else "unavailable"
            ] += 1
            continue
        findings_census[
            _scan_findings_bytes(
                raw_bytes,
                artifact_id=artifact_id,
                artifact=artifact,
                admitted=admitted_keys.get(artifact_id, frozenset()),
                unadmitted_rows=unadmitted_rows,
                unreadable_findings_artifacts=unreadable_findings_artifacts,
            )
        ] += 1
    return DocumentScan(
        document_integrity=census,
        artifact_binding_integrity=binding_census,
        artifact_bindings=tuple(bindings),
        mutated_artifacts=tuple(mutated),
        unadmitted_findings=findings_census,
        unadmitted_rows=tuple(unadmitted_rows),
        unreadable_findings_artifacts=tuple(unreadable_findings_artifacts),
    )


def _scan_findings_bytes(
    document_bytes: bytes,
    *,
    artifact_id: str,
    artifact: dict[str, Any],
    admitted: frozenset[str] | set[str],
    unadmitted_rows: list[dict[str, Any]],
    unreadable_findings_artifacts: list[str],
) -> str:
    """Compare one already-resolved raw document's findings to admitted rows.

    Bound artifacts reach this function from ``git show`` and legacy artifacts
    from their local file.  Parsing the supplied bytes avoids a second mutable
    pathname lookup after a digest that was deliberately resolved at a fixed
    revision.
    """

    if artifact["artifact_type"] not in FINDINGS_TABLE_ARTIFACT_TYPES:
        return "not_case_opening"
    try:
        table = parse_findings_table(document_bytes.decode("utf-8"))
    except UnicodeDecodeError:
        # A binary document can still have a valid raw-byte digest.  It simply
        # cannot be parsed as a findings table.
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
    artifact_binding_integrity = scan.artifact_binding_integrity
    artifact_bindings = list(scan.artifact_bindings)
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
            "artifact_binding_integrity": artifact_binding_integrity,
            "artifact_bindings": artifact_bindings,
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
            "artifact_binding_integrity": artifact_binding_integrity,
            "artifact_bindings": artifact_bindings,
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
        # The exact revision-aware result.  The compact compatibility census
        # above remains for old consumers; this one makes a missing historical
        # path materially different from a repository unavailable to this host.
        "artifact_binding_integrity": artifact_binding_integrity,
        # Each row preserves the registration's original locator beside the
        # correction relation's effective locator, so no reader has to infer a
        # rewrite from a changed path string.
        "artifact_bindings": artifact_bindings,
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
