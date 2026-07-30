"""Shared, atomic ingress for root and repeat review producers.

Review skills are deliberately not allowed to invent graph provenance from a
filename.  They finalize the report, capture/verify a canonical source
snapshot, then call this module with producer-local keys and normalized
fingerprints.  The resulting ``review_ingested`` event is one atomic receipt
which materializes the review run, artifact, cases and observations together.
"""

from __future__ import annotations

import hashlib
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from .linter import lint
from .locator import bind_document_ref, parse_document_ref
from .model import (
    GENESIS,
    CASE_KIND_BY_ARTIFACT_TYPE,
    VERIFIED_OUTCOMES,
    Graph,
    GraphError,
    LedgerError,
    StaleGraphHead,
    _expected_initialization_events,
    append_event,
    build_graph,
    graph_heads,
    init_ledger_with_receipt,
    load_graph,
    normalize_heads,
    ref_set_is_current_or_carried_forward,
    ref_set_matches_current,
    ref_sets_equal,
    require_id,
    require_string,
    sha256,
    validate_digest,
    validate_ref_set,
    validate_root_bootstrap,
)
from .profile_instrumentation import stage
from .snapshot import SnapshotError, file_digest, verify_snapshot


def review_case_fingerprint(producer: str, normalized_finding: Any) -> str:
    """Create a stable producer-scoped fingerprint without report row numbers."""

    if not isinstance(producer, str) or not producer.strip():
        raise GraphError("INVALID_REVIEW_PRODUCER")
    return sha256({"producer": producer.strip().lower(), "finding": normalized_finding})


def _stable_id(prefix: str, value: str) -> str:
    return prefix + hashlib.sha256(value.encode("utf-8")).hexdigest()[:24]


def _postflight_lint(root: Path | str) -> dict[str, Any]:
    """Run the shared post-write health check under its measured stage."""

    with stage("ingress.postflight"):
        return lint(root)


def _require_complete_postflight(root: Path | str) -> None:
    """Abort bootstrap when its uncommitted ledger does not lint clean.

    Bootstrap calls this while the initialization transaction still owns its
    locks, so this exception rolls the entire batch back.  Non-bootstrap
    writers have already persisted their one event and must report that fact
    through :func:`_degraded_postflight_result` instead.
    """

    if _postflight_lint(root)["status"] != "complete":
        raise LedgerError("REVIEW_INGRESS_POSTFLIGHT_FAILED")


def _degraded_postflight_result(
    appended: dict[str, Any],
    *,
    reason: str,
    postflight: dict[str, Any],
    warnings: Iterable[str] = (),
) -> dict[str, Any]:
    """Describe a durable write whose postflight health did not complete.

    The top-level status remains non-successful so callers do not continue as
    though the graph were healthy.  ``appended`` and the sealed identity are
    nevertheless facts already committed to the append-only ledger, and the
    nested result preserves the linter's actionable diagnosis without making a
    consumer infer persistence from a prose reason.
    """

    return {
        "status": "unavailable",
        "reasons": [reason],
        "warnings": [*warnings, *postflight.get("warnings", [])],
        "appended": True,
        "event_id": appended["event_id"],
        "event_digest": appended["event_digest"],
        "postflight": {
            "status": "degraded",
            "reason": reason,
            "lint": postflight,
        },
    }


def _scope(ref_set: list[dict[str, Any]]) -> list[dict[str, str]]:
    return [
        {"repo_id": item["repo_id"], "component": item["component"]} for item in ref_set
    ]


def _existing_by_fingerprint(graph: Graph, fingerprint: str) -> list[str]:
    return sorted(
        case_id
        for case_id, case in graph.cases.items()
        if case["fingerprint"] == fingerprint
    )


def _prepare_case_operations(
    graph: Graph,
    *,
    artifact_id: str,
    run_id: str,
    ref_set: list[dict[str, Any]],
    findings: Iterable[dict[str, Any]],
    artifact_type: str = "review",
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    raw_findings = list(findings)
    if not all(isinstance(item, dict) for item in raw_findings):
        raise GraphError("INVALID_REVIEW_FINDINGS")
    operations: list[dict[str, Any]] = []
    mapping: list[dict[str, Any]] = []
    seen_keys: set[str] = set()
    provisional: dict[str, str] = {}
    for finding in sorted(
        raw_findings, key=lambda item: str(item.get("producer_key", ""))
    ):
        producer_key = require_string(
            finding.get("producer_key"), "review.finding.producer_key"
        )
        if producer_key in seen_keys:
            raise GraphError("DUPLICATE_REVIEW_PRODUCER_KEY")
        seen_keys.add(producer_key)
        fingerprint = validate_digest(
            finding.get("fingerprint"), "review.finding.fingerprint"
        )
        title = require_string(finding.get("title"), "review.finding.title")
        related_case_ids = finding.get("related_case_ids", [])
        if not isinstance(related_case_ids, list):
            raise GraphError("INVALID_RELATED_CASE_TARGET")
        normalized_related = sorted(
            {
                require_id(item, "review.finding.related_case_id")
                for item in related_case_ids
            }
        )
        if len(normalized_related) != len(related_case_ids):
            raise GraphError("DUPLICATE_RELATED_CASE_TARGET")
        existing = _existing_by_fingerprint(graph, fingerprint)
        if fingerprint in provisional:
            existing = [provisional[fingerprint]]
        if len(existing) > 1:
            raise GraphError("AMBIGUOUS_CASE_FINGERPRINT")
        case_payload: dict[str, Any] | None = None
        if existing:
            if normalized_related:
                raise GraphError("EXACT_MATCH_CANNOT_DECLARE_RELATED_CASE")
            case_id = existing[0]
            case = graph.cases.get(case_id)
            if case is not None and case["outcome"] in VERIFIED_OUTCOMES:
                match = "regression"
            else:
                match = "exact"
        else:
            for related_case_id in normalized_related:
                if related_case_id not in graph.cases:
                    raise GraphError(f"MISSING_REF:case:{related_case_id}")
            case_id = _stable_id("case_", fingerprint)
            # A deterministic ID collision with a distinct fingerprint is a
            # trust-boundary failure, not a reason to silently select a case.
            prior = graph.cases.get(case_id)
            if prior is not None and prior["fingerprint"] != fingerprint:
                raise GraphError("CASE_ID_FINGERPRINT_COLLISION")
            match = "related" if normalized_related else "new"
            case_payload = {
                "case_id": case_id,
                "fingerprint": fingerprint,
                "title": title,
                # What the case *is* comes from the artifact that opened it, not
                # from wording: a proposal names capability, everything else
                # reported something wrong with code that exists.
                "kind": CASE_KIND_BY_ARTIFACT_TYPE.get(artifact_type, "defect"),
                "history_incomplete": False,
            }
            provisional[fingerprint] = case_id
        observation_id = _stable_id("obs_", artifact_id + "\x00" + producer_key)
        operation: dict[str, Any] = {
            "producer_key": producer_key,
            "case_id": case_id,
            "fingerprint": fingerprint,
            "match": match,
            "observation": {
                "observation_id": observation_id,
                "artifact_id": artifact_id,
                "run_id": run_id,
                "case_id": case_id,
                "status": "regressed" if match == "regression" else "open",
                "ref_set": ref_set,
            },
        }
        if case_payload is not None:
            operation["case"] = case_payload
        if normalized_related:
            operation["related_case_ids"] = normalized_related
        operations.append(operation)
        mapping.append(
            {
                "producer_key": producer_key,
                "case_id": case_id,
                "match": match,
                "observation_id": observation_id,
            }
        )
    return operations, mapping


def _validate_snapshot_identity(
    root: Path | str,
    snapshot_manifest: dict[str, Any],
    *,
    repo_id: str,
    repo_key: str,
) -> list[dict[str, Any]]:
    verified = verify_snapshot(root, snapshot_manifest)
    if verified["status"] != "complete":
        raise GraphError("SOURCE_SNAPSHOT_STALE")
    repository = snapshot_manifest.get("repository")
    if (
        not isinstance(repository, dict)
        or repository.get("repo_id") != repo_id
        or repository.get("repo_key") != repo_key
    ):
        raise GraphError("SOURCE_SNAPSHOT_REPOSITORY_MISMATCH")
    ref_set = validate_ref_set(snapshot_manifest.get("ref_set"), "snapshot.ref_set")
    if snapshot_manifest.get("ref_set_digest") != sha256(ref_set):
        raise GraphError("SOURCE_SNAPSHOT_REF_SET_DIGEST_MISMATCH")
    return ref_set


def root_review_preflight(
    root: Path | str,
    request: dict[str, Any],
    *,
    source_ref_set_verified: bool = False,
) -> dict[str, Any]:
    """Read-only admission gate for a root review before it creates a ledger.

    ``source_ref_set_verified`` says the caller did not merely *state* its ref
    set — it rebuilt a canonical snapshot and compared it to the tree, so the
    ref set is known to describe what is on disk right now.  Only
    :func:`ingest_review` can honestly claim that, and it is the difference
    between the two states that share ``STALE_CODE_HEAD``: a head the graph has
    not recorded yet (carry it) and a request written against an older head
    (fix the request).  A caller supplying a hand-written ``source_ref_set``
    stays on the strict check, because there the mismatch really might mean the
    request is wrong.
    """

    if not isinstance(request, dict):
        return {"status": "invalid", "reasons": ["INVALID_REQUEST"], "warnings": []}
    if request.get("source_available") is False:
        return {
            "status": "unavailable",
            "reasons": ["SOURCE_UNAVAILABLE"],
            "warnings": [],
        }
    try:
        project_id = require_id(request.get("project_id"), "project_id")
        project_key = require_string(request.get("project_key"), "project_key")
        repo_id = require_id(request.get("repo_id"), "repo_id")
        repo_key = require_string(request.get("repo_key"), "repo_key")
        ref_set = validate_ref_set(request.get("source_ref_set"), "source_ref_set")
        run_id = require_id(request.get("review_run_id"), "review_run_id")
        artifact_id = require_id(request.get("artifact_id"), "artifact_id")
        # The locator must name the exact revision being admitted, not merely
        # be well formed.  Syntax alone let an artifact be recorded at a
        # revision it does not live at.
        bind_document_ref(
            request.get("document_ref"),
            "document_ref",
            ref_set=ref_set,
            repo_keys_by_repo_id={repo_id: repo_key},
        )
        expected_heads = normalize_heads(request.get("expected_graph_heads"))
    except GraphError as exc:
        return {"status": "invalid", "reasons": [str(exc)], "warnings": []}
    if not expected_heads:
        return {
            "status": "unavailable",
            "reasons": ["MISSING_REF:expected_graph_heads"],
            "warnings": [],
        }
    try:
        heads = graph_heads(root)
    except LedgerError as exc:
        return {"status": "unavailable", "reasons": [str(exc)], "warnings": []}
    if heads == (GENESIS,):
        if expected_heads != (GENESIS,):
            return {
                "status": "stale",
                "reasons": ["ROOT_REVIEW_EXPECTS_EXISTING_GRAPH"],
                "warnings": [],
            }
        return {
            "status": "complete",
            "reasons": [],
            "warnings": [],
            "action": "initialize_and_ingest_review",
            "project_id": project_id,
            "project_key": project_key,
            "repo_id": repo_id,
            "repo_key": repo_key,
            "review_run_id": run_id,
            "artifact_id": artifact_id,
            "source_ref_set": ref_set,
        }
    try:
        graph = load_graph(root)
    except LedgerError as exc:
        return {"status": "unavailable", "reasons": [str(exc)], "warnings": []}
    integrity = lint(root)
    if integrity["status"] != "complete":
        return {
            "status": integrity["status"],
            "reasons": [
                "ROOT_REVIEW_REQUIRES_COMPLETE_GRAPH",
                *integrity.get("errors", []),
            ],
            "warnings": integrity.get("warnings", []),
        }
    if (
        graph.project is None
        or graph.project.get("project_id") != project_id
        or graph.project.get("project_key") != project_key
    ):
        return {
            "status": "unavailable",
            "reasons": ["PROJECT_MISMATCH"],
            "warnings": [],
        }
    if expected_heads != graph.heads:
        return {"status": "stale", "reasons": ["STALE_GRAPH_HEAD"], "warnings": []}
    if len(graph.heads) != 1:
        return {
            "status": "ambiguous",
            "reasons": ["PARALLEL_GRAPH_HEADS_REQUIRE_RECONCILIATION"],
            "warnings": [],
            "graph_heads": list(graph.heads),
        }
    admission_warnings: list[str] = []
    if not ref_sets_equal(ref_set, list(graph.current_refs.values())):
        if not source_ref_set_verified:
            return {
                "status": "stale",
                "reasons": ["STALE_CODE_HEAD:source_ref_set"],
                "warnings": [],
            }
        # The tree moved outside the pipeline and this ingress verified where it
        # moved to.  It proceeds and carries the head in its own event; the
        # operator is still told, because a head that moved without an
        # integration is a fact about the repository, not an implementation
        # detail of this call.
        admission_warnings.append("CODE_HEAD_CARRIED_BY_OBSERVATION")
    if run_id in graph.runs or artifact_id in graph.artifacts:
        return {
            "status": "ambiguous",
            "reasons": ["ROOT_REVIEW_OUTPUT_ID_ALREADY_EXISTS"],
            "warnings": [],
        }
    return {
        "status": "complete",
        "reasons": [],
        "warnings": admission_warnings,
        "action": "ingest_review",
        "project_id": project_id,
        "project_key": project_key,
        "repo_id": repo_id,
        "repo_key": repo_key,
        "review_run_id": run_id,
        "artifact_id": artifact_id,
        "source_ref_set": ref_set,
    }


def _admit_findings_ingress(
    root: Path | str,
    *,
    project_id: str,
    project_key: str,
    artifact_id: str,
    artifact_digest: str,
    findings: Iterable[dict[str, Any]],
    expected_graph_heads: Iterable[str] | str | None,
) -> dict[str, Any]:
    """Normalize the request and settle the admission, or explain the refusal.

    This is the preflight/validation half of :func:`ingest_findings`, split at
    the seam :func:`_admit_review_ingress` already uses for
    :func:`ingest_review`: a refusal comes back in the preflight's own
    ``status``/``reasons``/``warnings`` shape so the caller re-emits it
    unchanged, and ``complete`` carries the material the receipt is built from.

    Nothing here writes.  The append stays in :func:`ingest_findings` so the
    ingress remains one transaction — this helper may only read and refuse.

    The graph it loaded is handed back rather than left for the caller to read
    again, so one projection stands behind both these checks and the case
    operations prepared from them.  That is economy, not the safety property:
    what makes the write safe is the CAS against the frontier the caller
    asserted, which is checked by the writer either way.  ``project`` travels
    out separately because it is validated here and the receipt needs it after
    the narrowing this function did.
    """

    try:
        normalized_heads = list(normalize_heads(expected_graph_heads))
        normalized_findings = list(findings)
    except (TypeError, GraphError) as exc:
        return {
            "status": "invalid",
            "reasons": [
                str(exc) if isinstance(exc, GraphError) else "INVALID_REVIEW_FINDINGS"
            ],
            "warnings": [],
        }
    if not normalized_heads:
        return {
            "status": "unavailable",
            "reasons": ["MISSING_REF:expected_graph_heads"],
            "warnings": [],
        }
    if normalized_heads == [GENESIS]:
        # A finding needs an artifact to belong to, and an empty graph has none.
        # The route in that state is the partial-bootstrap ingest, which creates
        # the artifact and its cases together.
        return {
            "status": "invalid",
            "reasons": ["FINDINGS_INGRESS_REQUIRES_EXISTING_ARTIFACT"],
            "warnings": [],
        }
    try:
        graph = load_graph(root)
    except LedgerError as exc:
        return {"status": "unavailable", "reasons": [str(exc)], "warnings": []}
    # The caller states the identity it believes it is writing under; the graph
    # owns the envelope, which may carry an initiative the caller never saw.
    # Checking the stated fields and then emitting the recorded envelope keeps a
    # wrong caller out without letting this ingress reinvent project identity.
    if not graph.project:
        return {
            "status": "unavailable",
            "reasons": ["MISSING_REF:project"],
            "warnings": [],
        }
    if (
        graph.project.get("project_id") != project_id
        or graph.project.get("project_key") != project_key
    ):
        return {
            "status": "invalid",
            "reasons": ["PROJECT_IDENTITY_MISMATCH"],
            "warnings": [],
        }
    artifact = graph.artifacts.get(artifact_id)
    if artifact is None:
        return {
            "status": "unavailable",
            "reasons": [f"MISSING_REF:artifact:{artifact_id}"],
            "warnings": [],
        }
    if artifact["content_digest"] != artifact_digest:
        return {
            "status": "stale",
            "reasons": ["FINDINGS_OBSERVED_ARTIFACT_DIGEST_MISMATCH"],
            "warnings": [],
        }
    ref_set = artifact["ref_set"]
    if not ref_set_is_current_or_carried_forward(
        ref_set, graph.current_refs, graph.head_moves
    ):
        return {
            "status": "stale",
            "reasons": ["STALE_CODE_HEAD:artifact.ref_set"],
            "warnings": [],
        }
    return {
        "status": "complete",
        "reasons": [],
        "warnings": [],
        "graph": graph,
        "project": dict(graph.project),
        "ref_set": ref_set,
        "artifact_type": artifact["artifact_type"],
        "findings": normalized_findings,
        "admission_heads": normalized_heads,
    }


def _findings_observed_event(
    *,
    project: dict[str, str],
    artifact_id: str,
    artifact_digest: str,
    run_id: str,
    ref_set: list[dict[str, Any]],
    operations: list[dict[str, Any]],
) -> dict[str, Any]:
    """Build the one ``findings_observed`` receipt, every retained case together."""

    return {
        "event_id": _stable_id(
            "evt_",
            run_id
            + "\x00"
            + artifact_id
            + "\x00findings\x00"
            + "\x00".join(operation["producer_key"] for operation in operations),
        ),
        "event_type": "findings_observed",
        "project": project,
        "scope": _scope(ref_set),
        "payload": {
            "artifact_id": artifact_id,
            "artifact_digest": artifact_digest,
            "run_id": run_id,
            "ref_set": ref_set,
            "case_operations": operations,
        },
    }


def ingest_findings(
    root: Path | str,
    *,
    project_id: str,
    project_key: str,
    artifact_id: str,
    artifact_digest: str,
    run_id: str,
    findings: Iterable[dict[str, Any]],
    expected_graph_heads: Iterable[str] | str | None,
    recorded_at: str | None = None,
) -> dict[str, Any]:
    """Deliberately left whole: one admission owns one atomic findings receipt.

    The preflight, idempotent observation filtering, receipt construction,
    append boundary and persistence/health result all describe the one write.
    Splitting their orchestration would make it easier to misreport an
    unpersisted refusal as a postflight degradation, or the reverse.

    ``recorded_at`` is the ingress escape hatch for a ledger whose head is
    stamped ahead of true UTC, and every ingress in this module takes it for the
    same reason.  An ingress builds its whole event itself, so before this
    parameter existed it was the one command with no way to act on the skew its
    own refusal reports: ``_append_event`` rejects a *strict* inversion against
    the maximum parent, ``utc_now()`` is what the ingress supplied, and a graph
    whose head carries a future stamp could open no case until the wall clock
    caught up.  Restating the parent's own instant is always legal — equality is
    accepted — and never widens the skew.  ``utc_now()`` remains the default;
    passing this is an explicit act by a caller that has read the refusal.

    A future-stamped head is a data defect, not a reason to reach for this
    parameter routinely.  The stamping convention it breaks, and the four-step
    procedure for meeting one, are stated once in :func:`lineage.model.utc_now`
    and :func:`lineage.model._require_recorded_at_not_before_parents`; they are
    referenced rather than repeated here, because a rule inlined at two sites
    drifts at one of them.

    The artifact carries its own ref set and digest, so this call takes neither
    a snapshot nor a file path: the bytes were bound when it was registered and
    re-deriving that here would only invite a second, disagreeing answer. What
    it does take is the digest the caller believes it is admitting, checked
    against the recorded one, so a request written against a superseded
    revision fails instead of silently opening cases from the wrong document.

    The artifact's ref set is admitted while the current head still carries it
    forward, not only while it equals the head. The stated purpose of this
    command is that a registered report can open cases at any frontier, and
    every pipeline step moves the head, so demanding equality left it working
    at exactly one. A ref reachable only through a `revert`, `rollback` or
    `override` is still refused.

    Atomic for the same reason `ingest-review` is: a crash halfway through
    would leave some findings with cases and the rest without, and nothing
    afterwards could tell that apart from a report that only had three.

    The admission and the receipt are each built by a helper above; what stays
    here is the single atomic write and the mapping from a failed write back to
    a status.
    """

    with stage("ingress.preflight"), stage("request.checks"):
        admission = _admit_findings_ingress(
            root,
            project_id=project_id,
            project_key=project_key,
            artifact_id=artifact_id,
            artifact_digest=artifact_digest,
            findings=findings,
            expected_graph_heads=expected_graph_heads,
        )
    if admission["status"] != "complete":
        return {**admission, "appended": False}
    graph = admission["graph"]
    ref_set = admission["ref_set"]
    normalized_heads = admission["admission_heads"]
    try:
        operations, mapping = _prepare_case_operations(
            graph,
            artifact_id=artifact_id,
            run_id=run_id,
            ref_set=ref_set,
            findings=admission["findings"],
            artifact_type=admission["artifact_type"],
        )
        # An observation is identified by (artifact, producer_key), so a finding
        # already admitted from this artifact cannot be admitted again. Dropping
        # those makes re-admission idempotent instead of a duplicate-ID crash,
        # which matters because the common real case is a report gaining rows:
        # two of five already have cases and three do not.
        retained = [
            operation
            for operation in operations
            if operation["observation"]["observation_id"] not in graph.observations
        ]
        if not retained:
            return {
                "status": "complete",
                "reasons": [],
                "warnings": ["FINDINGS_ALREADY_ADMITTED"],
                "appended": False,
                "case_mapping": mapping,
                "graph_heads": list(normalized_heads),
            }
        operations = retained
        event = _findings_observed_event(
            project=admission["project"],
            artifact_id=artifact_id,
            artifact_digest=artifact_digest,
            run_id=run_id,
            ref_set=ref_set,
            operations=operations,
        )
        if recorded_at is not None:
            event["recorded_at"] = recorded_at
        appended = append_event(root, event, tuple(normalized_heads))
    except StaleGraphHead as exc:
        return {
            "status": "stale",
            "reasons": [str(exc)],
            "warnings": [],
            "appended": False,
        }
    except LedgerError as exc:
        return {
            "status": "unavailable",
            "reasons": [str(exc)],
            "warnings": [],
            "appended": False,
        }
    except GraphError as exc:
        return {
            "status": "invalid",
            "reasons": [str(exc)],
            "warnings": [],
            "appended": False,
        }
    postflight = _postflight_lint(root)
    if postflight["status"] != "complete":
        return {
            **_degraded_postflight_result(
                appended,
                reason="FINDINGS_INGRESS_POSTFLIGHT_FAILED",
                postflight=postflight,
            ),
            "case_mapping": mapping,
            "graph_heads": [appended["event_id"]],
        }
    with stage("ingress.result_projection"):
        return {
            "status": "complete",
            "reasons": [],
            "warnings": postflight.get("warnings", []),
            "appended": True,
            "event_id": appended["event_id"],
            "case_mapping": mapping,
            "graph_heads": [appended["event_id"]],
            "event_digest": appended["event_digest"],
        }


def _admit_review_ingress(
    root: Path | str,
    *,
    snapshot_manifest: dict[str, Any] | None,
    artifact_file: Path | str,
    project_id: str,
    project_key: str,
    repo_id: str,
    repo_key: str,
    review_run_id: str,
    artifact_id: str,
    document_ref: str,
    findings: Iterable[dict[str, Any]],
    expected_graph_heads: Iterable[str] | str | None,
    source_available: bool,
    bootstrap: dict[str, Any] | None,
    artifact_type: str,
    run_type: str,
) -> dict[str, Any]:
    """Normalize the request and settle the admission, or explain the refusal.

    This is the preflight/validation half of :func:`ingest_review`, split from
    its event-construction half.  A refusal comes back in the preflight's own
    ``status``/``reasons``/``warnings`` shape so the caller re-emits it
    unchanged; ``complete`` carries the material the receipt is built from.

    Nothing here writes.  The append stays in :func:`ingest_review` so the
    ingress remains one transaction — this helper may only read and refuse.
    """

    if (artifact_type, run_type) not in INGRESS_SOURCE_KINDS.values():
        return {
            "status": "invalid",
            "reasons": [f"INVALID_INGRESS_SOURCE_KIND:{artifact_type}/{run_type}"],
            "warnings": [],
        }
    if not source_available:
        return {
            "status": "unavailable",
            "reasons": ["SOURCE_UNAVAILABLE"],
            "warnings": [],
        }
    if snapshot_manifest is None:
        return {
            "status": "unavailable",
            "reasons": ["SOURCE_SNAPSHOT_REQUIRED"],
            "warnings": [],
        }
    try:
        normalized_findings = list(findings)
        normalized_expected_heads = list(normalize_heads(expected_graph_heads))
        normalized_bootstrap = (
            validate_root_bootstrap(bootstrap, "bootstrap")
            if bootstrap is not None
            else None
        )
    except (TypeError, GraphError) as exc:
        return {
            "status": "invalid",
            "reasons": [
                str(exc) if isinstance(exc, GraphError) else "INVALID_REVIEW_FINDINGS"
            ],
            "warnings": [],
        }
    if (artifact_type, run_type) == INGRESS_SOURCE_KINDS[
        "proposal"
    ] and not normalized_findings:
        # A review with no findings table is a legal result and stays one: the
        # audit ran and found nothing worth a case.  A proposal with no items is
        # not the same statement.  The document *is* the list of wanted
        # outcomes, so an empty list means the list was lost on the way in —
        # most often by arriving under a key the caller's request format does
        # not read.  Admitting it registers an artifact and a run, opens no
        # case, and reports `complete`, which is the operator's whole feature
        # request disappearing into a graph that looks healthy.
        #
        # This sits here rather than in `ingest_proposal` because the two paths
        # are distinguishable by the source kind, not by the entry point: a
        # caller reaching `ingest_review` directly with the proposal pair would
        # otherwise walk straight past the refusal.
        return {
            "status": "invalid",
            "reasons": ["PROPOSAL_HAS_NO_ITEMS"],
            "warnings": [],
        }
    try:
        ref_set = _validate_snapshot_identity(
            root, snapshot_manifest, repo_id=repo_id, repo_key=repo_key
        )
        with stage("document.hash"):
            artifact_digest = file_digest(artifact_file)
    except SnapshotError as exc:
        return {"status": "unavailable", "reasons": [str(exc)], "warnings": []}
    except GraphError as exc:
        return {"status": "invalid", "reasons": [str(exc)], "warnings": []}
    request = {
        "project_id": project_id,
        "project_key": project_key,
        "repo_id": repo_id,
        "repo_key": repo_key,
        "source_ref_set": ref_set,
        "review_run_id": review_run_id,
        "artifact_id": artifact_id,
        "document_ref": document_ref,
        "expected_graph_heads": normalized_expected_heads,
    }
    # `ref_set` came out of `_validate_snapshot_identity`, which rebuilt the
    # manifest against the tree, so this ingress knows its ref set rather than
    # asserting it.
    preflight = root_review_preflight(root, request, source_ref_set_verified=True)
    if preflight["status"] != "complete":
        return preflight
    # The frontier the caller asserted and the preflight validated is the only
    # value that may authorize this write.  Re-reading heads here would let an
    # event that landed in between be silently accepted.
    admission_heads = tuple(normalized_expected_heads)
    bootstrapping = admission_heads == (GENESIS,)
    if normalized_bootstrap is not None and not bootstrapping:
        # The marker describes how a graph *started*.  Accepting it on a later
        # ingest would let any re-review restate the root's provenance, and the
        # warning it raises is only trustworthy while nobody can add it after
        # the fact.
        return {
            "status": "invalid",
            "reasons": ["BOOTSTRAP_FLAG_REQUIRES_GENESIS"],
            "warnings": [],
        }
    return {
        "status": "complete",
        "reasons": [],
        # A carried head is surfaced, never swallowed: suppressing it would hide
        # that this repository's code arrived without an integration.
        "warnings": list(preflight.get("warnings", [])),
        "ref_set": ref_set,
        "artifact_digest": artifact_digest,
        "findings": normalized_findings,
        "bootstrap_provenance": normalized_bootstrap,
        "admission_heads": admission_heads,
        "bootstrapping": bootstrapping,
    }


def _ingress_projection_base(
    root: Path | str,
    *,
    bootstrapping: bool,
    project_id: str,
    project_key: str,
    repo_id: str,
    repo_key: str,
    ref_set: list[dict[str, Any]],
) -> Graph:
    """Return the graph this admission is validated against, without writing.

    On the bootstrap path that is the graph the initialization *would* produce.
    Validating the whole admission against it before any event file exists is
    what stopped `project_registered` / `repository_registered` being left
    behind whenever the findings turned out to be malformed.
    """

    if not bootstrapping:
        return load_graph(root)
    return build_graph(
        list(
            _expected_initialization_events(
                project_id=project_id,
                project_key=project_key,
                repo_id=repo_id,
                repo_key=repo_key,
                initial_ref_set=ref_set,
                initiative_id=None,
            )
        )
    )


def _observed_head_movement(
    prepared_graph: Graph, ref_set: list[dict[str, Any]], *, bootstrapping: bool
) -> dict[str, Any] | None:
    """Describe the head this ingress must carry, or ``None`` if it need not.

    The head this ingress is standing on may be behind the tree it just
    verified — the ordinary state after any session that wrote a file.
    Carrying it here, inside the same atomic event, is what stops every flow
    from having to append a movement record first.  The conditions are checked
    again by the writer; deciding them twice is deliberate, because a caller
    must never be able to talk the graph into a move.
    """

    if (
        bootstrapping
        or len(prepared_graph.heads) != 1
        or not prepared_graph.current_refs
        or ref_set_matches_current(ref_set, prepared_graph.current_refs)
    ):
        return None
    expected_head_set = [
        dict(value)
        for _, value in sorted(
            prepared_graph.current_refs.items(), key=lambda item: item[0]
        )
    ]
    if ref_sets_equal(expected_head_set, ref_set):
        return None
    return {"expected_head_set": expected_head_set, "result_ref_set": ref_set}


def _review_ingested_event(
    *,
    project_id: str,
    project_key: str,
    review_run_id: str,
    run_type: str,
    artifact_id: str,
    artifact_type: str,
    document_ref: str,
    artifact_digest: str,
    ref_set: list[dict[str, Any]],
    operations: list[dict[str, Any]],
    observed_movement: dict[str, Any] | None,
    bootstrap_provenance: dict[str, str] | None,
) -> dict[str, Any]:
    """Build the one ``review_ingested`` receipt, run/artifact/cases together."""

    # Annotated rather than inferred: the literal's values are heterogeneous,
    # so mypy joins them down to a read-only Collection and then rejects the
    # optional payload keys added just below.
    event: dict[str, Any] = {
        "event_id": _stable_id("evt_", review_run_id + "\x00" + artifact_id),
        "event_type": "review_ingested",
        "project": {"project_id": project_id, "project_key": project_key},
        "scope": _scope(ref_set),
        "payload": {
            "run": {
                "run_id": review_run_id,
                "run_type": run_type,
                "ref_set": ref_set,
                "input_artifact_ids": [],
                "status": "completed",
            },
            "artifact": {
                "artifact_id": artifact_id,
                "artifact_type": artifact_type,
                "document_ref": document_ref,
                "content_digest": artifact_digest,
                "ref_set": ref_set,
                "run_id": review_run_id,
                "based_on": [],
            },
            "case_operations": operations,
        },
    }
    if observed_movement is not None:
        event["payload"]["observed_movement"] = observed_movement
    if bootstrap_provenance is not None:
        event["payload"]["bootstrap_provenance"] = bootstrap_provenance
    return event


def ingest_review(
    root: Path | str,
    *,
    snapshot_manifest: dict[str, Any] | None,
    artifact_file: Path | str,
    project_id: str,
    project_key: str,
    repo_id: str,
    repo_key: str,
    review_run_id: str,
    artifact_id: str,
    document_ref: str,
    findings: Iterable[dict[str, Any]],
    expected_graph_heads: Iterable[str] | str | None,
    source_available: bool = True,
    bootstrap: dict[str, Any] | None = None,
    artifact_type: str = "review",
    run_type: str = "review",
    recorded_at: str | None = None,
) -> dict[str, Any]:
    """Deliberately left whole: one admission owns one atomic source receipt.

    The preflight, projected case operations, bootstrap/non-bootstrap writer
    choice and status mapping form one transaction boundary. Splitting their
    orchestration would make the frontier that authorizes the append harder to
    follow than the named helpers already make it.

    ``source_available=False`` deliberately appends nothing.  It keeps a
    conversion/UX report useful to humans while making it impossible to treat
    it as V4 planning authority without a repository snapshot or independently
    verified external build identity.

    ``expected_graph_heads`` has no default.  A frontier is something the
    caller states; a tool that substitutes ``GENESIS`` for a caller who said
    nothing has invented the assertion it is supposed to be checking.  An
    absent value (``None``) is answered with ``MISSING_REF:expected_graph_heads``
    and writes nothing.

    The admission, the projection base, the head-movement decision and the
    receipt are each built by a helper above; what stays here is the single
    atomic write and the mapping from a failed write back to a status.
    """

    with stage("ingress.preflight"), stage("request.checks"):
        admission = _admit_review_ingress(
            root,
            snapshot_manifest=snapshot_manifest,
            artifact_file=artifact_file,
            project_id=project_id,
            project_key=project_key,
            repo_id=repo_id,
            repo_key=repo_key,
            review_run_id=review_run_id,
            artifact_id=artifact_id,
            document_ref=document_ref,
            findings=findings,
            expected_graph_heads=expected_graph_heads,
            source_available=source_available,
            bootstrap=bootstrap,
            artifact_type=artifact_type,
            run_type=run_type,
        )
    if admission["status"] != "complete":
        return {**admission, "appended": False}
    ref_set = admission["ref_set"]
    artifact_digest = admission["artifact_digest"]
    admission_heads = admission["admission_heads"]
    bootstrapping = admission["bootstrapping"]
    try:
        prepared_graph = _ingress_projection_base(
            root,
            bootstrapping=bootstrapping,
            project_id=project_id,
            project_key=project_key,
            repo_id=repo_id,
            repo_key=repo_key,
            ref_set=ref_set,
        )
        observed_movement = _observed_head_movement(
            prepared_graph, ref_set, bootstrapping=bootstrapping
        )
        operations, mapping = _prepare_case_operations(
            prepared_graph,
            artifact_id=artifact_id,
            run_id=review_run_id,
            ref_set=ref_set,
            findings=admission["findings"],
            artifact_type=artifact_type,
        )
        event = _review_ingested_event(
            project_id=project_id,
            project_key=project_key,
            review_run_id=review_run_id,
            run_type=run_type,
            artifact_id=artifact_id,
            artifact_type=artifact_type,
            document_ref=document_ref,
            artifact_digest=artifact_digest,
            ref_set=ref_set,
            operations=operations,
            observed_movement=observed_movement,
            bootstrap_provenance=admission["bootstrap_provenance"],
        )
        if recorded_at is not None:
            event["recorded_at"] = recorded_at
        if bootstrapping:
            # Genesis and its receipt are one journaled transaction. Two
            # transactions left a gap in which a competitor could land, making
            # this receipt raise `StaleGraphHead` while `project_registered` and
            # `repository_registered` stayed on disk. The writer also dry-runs
            # the whole batch before the lock — the rejection-cannot-coexist-
            # with-events check that used to sit here — and runs the postflight
            # below while still holding the lock, so a refused ledger is removed
            # rather than reported.
            appended = init_ledger_with_receipt(
                root,
                project_id=project_id,
                project_key=project_key,
                repo_id=repo_id,
                repo_key=repo_key,
                initial_ref_set=ref_set,
                receipt_event=event,
                postflight=lambda: _require_complete_postflight(root),
            )[-1]
        else:
            appended = append_event(root, event, admission_heads)
    except StaleGraphHead as exc:
        return {
            "status": "stale",
            "reasons": [str(exc)],
            "warnings": [],
            "appended": False,
        }
    except LedgerError as exc:
        return {
            "status": "unavailable",
            "reasons": [str(exc)],
            "warnings": [],
            "appended": False,
        }
    except GraphError as exc:
        # A graph that appeared under a caller who asserted GENESIS is a stale
        # frontier, not a malformed request.
        status = "stale" if str(exc) == "LEDGER_ALREADY_INITIALIZED" else "invalid"
        return {
            "status": status,
            "reasons": [str(exc)],
            "warnings": [],
            "appended": False,
        }
    if not bootstrapping:
        postflight = _postflight_lint(root)
        if postflight["status"] != "complete":
            return {
                **_degraded_postflight_result(
                    appended,
                    reason="REVIEW_INGRESS_POSTFLIGHT_FAILED",
                    postflight=postflight,
                    warnings=admission["warnings"],
                ),
                "review_run_id": review_run_id,
                "artifact_id": artifact_id,
                "artifact_digest": artifact_digest,
                "source_ref_set": ref_set,
                "case_mapping": mapping,
                "graph_heads": [appended["event_id"]],
            }
    with stage("ingress.result_projection"):
        graph_heads_after = list(load_graph(root).heads)
        return {
            "status": "complete",
            "reasons": [],
            # A carried head is surfaced, never swallowed: the admission already
            # collected it, and suppressing it would hide that this repository's
            # code arrived without an integration.
            "warnings": list(admission["warnings"]),
            "appended": True,
            "review_run_id": review_run_id,
            "artifact_id": artifact_id,
            "artifact_digest": artifact_digest,
            "source_ref_set": ref_set,
            "case_mapping": mapping,
            "graph_heads": graph_heads_after,
            "event_id": appended["event_id"],
            "event_digest": appended["event_digest"],
        }


# The legal (artifact_type, run_type) pairs `ingest_review` may materialize.
# Both entries produce an identical evidence graph; they differ only in what the
# document is and who authored it.  Pairing them here rather than accepting two
# free strings is what stops a caller from registering a `proposal` artifact
# under a `review` run and calling it an audit afterwards.
INGRESS_SOURCE_KINDS = {
    "review": ("review", "review"),
    "proposal": ("proposal", "proposal"),
}


def ingest_proposal(
    root: Path | str,
    *,
    snapshot_manifest: dict[str, Any] | None,
    artifact_file: Path | str,
    project_id: str,
    project_key: str,
    repo_id: str,
    repo_key: str,
    proposal_run_id: str,
    artifact_id: str,
    document_ref: str,
    items: Iterable[dict[str, Any]],
    expected_graph_heads: Iterable[str] | str | None,
    source_available: bool = True,
    bootstrap: dict[str, Any] | None = None,
    recorded_at: str | None = None,
) -> dict[str, Any]:
    """Admit what the operator asked for, as cases, without an audit.

    This is the operator's own way onto the graph and it is deliberately not a
    review: no areas, no severities, no findings table, no scoring.  The
    operator says what the product should do; the calling skill writes exactly
    that down, finalizes the bytes, and this function binds them to a verified
    snapshot and opens one case per item.

    Every invariant a review satisfies still holds, because none of them is
    about auditing.  A case must trace to immutable bytes (`artifact_file` is
    hashed here), bound to an exact tree (`snapshot_manifest`), under a stated
    frontier (`expected_graph_heads`), with stable per-item identity
    (`fingerprint`).  What the graph has always refused is a case with no
    artifact behind it at all — a guide minting cases from its own cards — and
    that stays refused.  Dictating the artifact is not a loophole in that rule;
    it is the rule being met by a different author.

    An item is a wanted capability, not a defect.  It closes when it is built,
    which is why `/impl-verify` checks a proposal case against its stated
    outcome rather than against a root cause that never existed.

    ``items`` may not be empty.  For a review, an empty findings table is a
    result; for a proposal it is the operator's list having gone missing, so an
    empty one is refused with ``PROPOSAL_HAS_NO_ITEMS`` and nothing is written.
    The refusal is enforced by the shared admission against the source kind, so
    it holds for any caller that materializes a proposal, not only this one.
    """

    artifact_type, run_type = INGRESS_SOURCE_KINDS["proposal"]
    return ingest_review(
        root,
        snapshot_manifest=snapshot_manifest,
        artifact_file=artifact_file,
        project_id=project_id,
        project_key=project_key,
        repo_id=repo_id,
        repo_key=repo_key,
        review_run_id=proposal_run_id,
        artifact_id=artifact_id,
        document_ref=document_ref,
        findings=items,
        expected_graph_heads=expected_graph_heads,
        source_available=source_available,
        bootstrap=bootstrap,
        artifact_type=artifact_type,
        run_type=run_type,
        recorded_at=recorded_at,
    )


def _merge_status_for_error(exc: GraphError) -> str:
    message = str(exc)
    if message.startswith("MISSING_REF:"):
        return "unavailable"
    if "MISMATCH" in message or message.startswith("STALE_"):
        return "stale"
    return "invalid"


def _prepare_merge_sources(
    graph: Graph,
    raw_sources: Any,
    *,
    source_ref_set: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Validate explicit source receipts and return a canonical source set.

    Each receipt must carry ``source_file``, the local path holding that
    source report's finalized bytes.  A digest recorded in the graph is only a
    claim about bytes that existed at ingest time; a report edited afterwards
    would otherwise merge under its old digest and the merged artifact would
    carry rows sourced from bytes nobody checked.  The path is an invocation
    input exactly as it is for ``register-artifact`` and ``verify-artifact``,
    and is deliberately not persisted in the resulting receipt.

    A source file that is absent from this checkout is ``unavailable``, with no
    opt-out: an "unverified source" merge would be indistinguishable in the
    ledger from a verified one, and the bytes are needed to author the merged
    report in the first place.
    """

    if not isinstance(raw_sources, list) or len(raw_sources) < 2:
        raise GraphError("MISSING_REF:source_artifacts")
    prepared: list[dict[str, Any]] = []
    seen: set[str] = set()
    for raw in raw_sources:
        if not isinstance(raw, dict):
            raise GraphError("INVALID_MERGE_SOURCE_RECEIPT")
        artifact_id = require_id(raw.get("artifact_id"), "source_artifact.artifact_id")
        if artifact_id in seen:
            raise GraphError("DUPLICATE_MERGE_SOURCE_ARTIFACT")
        seen.add(artifact_id)
        artifact = graph.artifacts.get(artifact_id)
        if artifact is None:
            raise GraphError(f"MISSING_REF:artifact:{artifact_id}")
        if artifact["artifact_type"] != "review":
            raise GraphError("MERGE_SOURCE_ARTIFACT_TYPE_MISMATCH")
        artifact_digest = validate_digest(
            raw.get("artifact_digest"), "source_artifact.artifact_digest"
        )
        if artifact_digest != artifact["content_digest"]:
            raise GraphError("ARTIFACT_DIGEST_MISMATCH:source_artifact")
        source_file = require_string(
            raw.get("source_file"), "source_artifact.source_file"
        )
        try:
            with stage("document.hash"):
                actual_digest = file_digest(source_file)
        except SnapshotError as exc:
            raise GraphError(f"MISSING_REF:source_artifact_file:{artifact_id}") from exc
        if actual_digest != artifact["content_digest"]:
            raise GraphError(f"SOURCE_ARTIFACT_BYTES_MUTATED:{artifact_id}")
        source_run_id = require_id(
            raw.get("source_run_id"), "source_artifact.source_run_id"
        )
        if source_run_id != artifact.get("run_id"):
            raise GraphError("ARTIFACT_RUN_MISMATCH:source_artifact")
        source_run = graph.runs.get(source_run_id)
        if source_run is None:
            raise GraphError(f"MISSING_REF:run:{source_run_id}")
        if source_run["run_type"] != "review":
            raise GraphError("MERGE_SOURCE_RUN_TYPE_MISMATCH")
        artifact_ref_set = artifact["ref_set"]
        supplied_ref_set = validate_ref_set(
            raw.get("source_ref_set"), "source_artifact.source_ref_set"
        )
        if not ref_sets_equal(supplied_ref_set, artifact_ref_set):
            raise GraphError("SOURCE_ARTIFACT_REF_MISMATCH")
        if not ref_sets_equal(supplied_ref_set, source_run["ref_set"]):
            raise GraphError("SOURCE_RUN_REF_MISMATCH")
        if not ref_sets_equal(supplied_ref_set, source_ref_set):
            raise GraphError("SOURCE_REF_SET_MISMATCH")
        prepared.append(
            {
                "artifact_id": artifact_id,
                "content_digest": artifact_digest,
                "run_id": source_run_id,
                "ref_set": supplied_ref_set,
            }
        )
    return sorted(prepared, key=lambda item: item["artifact_id"])


def _prepare_merge_presentation_rows(
    graph: Graph,
    raw_rows: Any,
    *,
    source_artifact_ids: set[str],
) -> list[dict[str, Any]]:
    """Keep presentation grouping total and traceable, never semantic."""

    if not isinstance(raw_rows, list):
        raise GraphError("INVALID_MERGE_PRESENTATION_ROWS")
    expected = {
        (artifact_id, observation_id)
        for artifact_id in source_artifact_ids
        for observation_id, observation in graph.observations.items()
        if observation["artifact_id"] == artifact_id
    }
    used: set[tuple[str, str]] = set()
    keys: set[str] = set()
    prepared: list[dict[str, Any]] = []
    for raw_row in raw_rows:
        if not isinstance(raw_row, dict):
            raise GraphError("INVALID_MERGE_PRESENTATION_ROW")
        presentation_key = require_string(
            raw_row.get("presentation_key"), "presentation_row.presentation_key"
        )
        if presentation_key in keys:
            raise GraphError("DUPLICATE_MERGE_PRESENTATION_KEY")
        keys.add(presentation_key)
        raw_observations = raw_row.get("source_observations")
        if not isinstance(raw_observations, list) or not raw_observations:
            raise GraphError("MISSING_REF:presentation_row.source_observations")
        observations: list[dict[str, str]] = []
        for raw_observation in raw_observations:
            if not isinstance(raw_observation, dict):
                raise GraphError("INVALID_MERGE_SOURCE_OBSERVATION")
            source_artifact_id = require_id(
                raw_observation.get("source_artifact_id"),
                "source_observation.source_artifact_id",
            )
            if source_artifact_id not in source_artifact_ids:
                raise GraphError("MERGE_SOURCE_OBSERVATION_OUTSIDE_SOURCE_SET")
            observation_id = require_id(
                raw_observation.get("observation_id"),
                "source_observation.observation_id",
            )
            case_id = require_id(
                raw_observation.get("case_id"), "source_observation.case_id"
            )
            observation = graph.observations.get(observation_id)
            if observation is None:
                raise GraphError(f"MISSING_REF:observation:{observation_id}")
            if (
                observation["artifact_id"] != source_artifact_id
                or observation["case_id"] != case_id
            ):
                raise GraphError("MERGE_SOURCE_OBSERVATION_MISMATCH")
            source_key = (source_artifact_id, observation_id)
            if source_key in used:
                raise GraphError("DUPLICATE_MERGE_SOURCE_OBSERVATION")
            used.add(source_key)
            observations.append(
                {
                    "source_artifact_id": source_artifact_id,
                    "case_id": case_id,
                    "observation_id": observation_id,
                }
            )
        prepared.append(
            {
                "presentation_key": presentation_key,
                "source_observations": sorted(
                    observations,
                    key=lambda item: (
                        item["source_artifact_id"],
                        item["observation_id"],
                    ),
                ),
            }
        )
    if used != expected:
        raise GraphError("MERGE_SOURCE_OBSERVATION_COVERAGE_MISMATCH")
    return sorted(prepared, key=lambda item: item["presentation_key"])


def merge_review_preflight(root: Path | str, request: dict[str, Any]) -> dict[str, Any]:
    """Read-only gate for a detached, explicit multi-source review merge."""

    if not isinstance(request, dict):
        return {"status": "invalid", "reasons": ["INVALID_REQUEST"], "warnings": []}
    if request.get("source_available") is False:
        return {
            "status": "unavailable",
            "reasons": ["SOURCE_UNAVAILABLE"],
            "warnings": [],
        }
    try:
        project_id = require_id(request.get("project_id"), "project_id")
        project_key = require_string(request.get("project_key"), "project_key")
        merge_run_id = require_id(request.get("merge_run_id"), "merge_run_id")
        artifact_id = require_id(request.get("artifact_id"), "artifact_id")
        document_ref = parse_document_ref(
            request.get("document_ref"), "document_ref"
        ).text
        source_ref_set = validate_ref_set(
            request.get("source_ref_set"), "source_ref_set"
        )
        expected_heads = normalize_heads(request.get("expected_graph_heads"))
    except GraphError as exc:
        return {"status": "invalid", "reasons": [str(exc)], "warnings": []}
    if not expected_heads:
        return {
            "status": "unavailable",
            "reasons": ["MISSING_REF:expected_graph_heads"],
            "warnings": [],
        }
    try:
        actual_heads = graph_heads(root)
    except LedgerError as exc:
        return {"status": "unavailable", "reasons": [str(exc)], "warnings": []}
    if actual_heads == (GENESIS,):
        return {
            "status": "unavailable",
            "reasons": ["MERGE_REQUIRES_SOURCE_GRAPH"],
            "warnings": [],
        }
    try:
        graph = load_graph(root)
    except LedgerError as exc:
        return {"status": "unavailable", "reasons": [str(exc)], "warnings": []}
    integrity = lint(root)
    if integrity["status"] != "complete":
        return {
            "status": integrity["status"],
            "reasons": ["MERGE_REQUIRES_COMPLETE_GRAPH", *integrity.get("errors", [])],
            "warnings": integrity.get("warnings", []),
        }
    if (
        graph.project is None
        or graph.project.get("project_id") != project_id
        or graph.project.get("project_key") != project_key
    ):
        return {
            "status": "unavailable",
            "reasons": ["PROJECT_MISMATCH"],
            "warnings": [],
        }
    if expected_heads != graph.heads:
        return {
            "status": "stale",
            "reasons": ["STALE_GRAPH_HEAD"],
            "warnings": [],
            "actual_graph_heads": list(graph.heads),
        }
    if len(graph.heads) != 1:
        return {
            "status": "ambiguous",
            "reasons": ["PARALLEL_GRAPH_HEADS_REQUIRE_RECONCILIATION"],
            "warnings": [],
            "graph_heads": list(graph.heads),
        }
    if not ref_sets_equal(source_ref_set, list(graph.current_refs.values())):
        return {
            "status": "stale",
            "reasons": ["STALE_CODE_HEAD:source_ref_set"],
            "warnings": [],
        }
    if merge_run_id in graph.runs or artifact_id in graph.artifacts:
        return {
            "status": "ambiguous",
            "reasons": ["MERGE_OUTPUT_ID_ALREADY_EXISTS"],
            "warnings": [],
        }
    try:
        # The registered repositories are known only once the graph is loaded,
        # so the locator's repository/revision binding runs here rather than
        # beside its syntax check.
        bind_document_ref(
            document_ref,
            "document_ref",
            ref_set=source_ref_set,
            repo_keys_by_repo_id={
                repo_id: repository["repo_key"]
                for repo_id, repository in graph.repositories.items()
            },
        )
        source_receipts = _prepare_merge_sources(
            graph, request.get("source_artifacts"), source_ref_set=source_ref_set
        )
        presentation_rows = _prepare_merge_presentation_rows(
            graph,
            request.get("presentation_rows"),
            source_artifact_ids={item["artifact_id"] for item in source_receipts},
        )
    except GraphError as exc:
        return {
            "status": _merge_status_for_error(exc),
            "reasons": [str(exc)],
            "warnings": [],
        }
    return {
        "status": "complete",
        "reasons": [],
        "warnings": [],
        "action": "ingest_merged_review",
        "project_id": project_id,
        "project_key": project_key,
        "merge_run_id": merge_run_id,
        "artifact_id": artifact_id,
        "document_ref": document_ref,
        "source_ref_set": source_ref_set,
        "source_receipts": source_receipts,
        "presentation_rows": presentation_rows,
        "source_artifact_ids": [item["artifact_id"] for item in source_receipts],
        "graph_heads": list(graph.heads),
    }


def ingest_merged_review(
    root: Path | str,
    *,
    artifact_file: Path | str,
    project_id: str,
    project_key: str,
    merge_run_id: str,
    artifact_id: str,
    document_ref: str,
    source_ref_set: list[dict[str, Any]],
    source_artifacts: Iterable[dict[str, Any]],
    presentation_rows: Iterable[dict[str, Any]],
    expected_graph_heads: Iterable[str] | str | None,
    source_available: bool = True,
    recorded_at: str | None = None,
) -> dict[str, Any]:
    """Deliberately left whole: one merge owns its source proof and receipt.

    Request normalization, preflight, the sealed append and the resulting
    presentation projection all settle one presentation-only operation.
    Separating their orchestration would obscure the frontier that authorizes
    the append and the persistence truth the postflight must report.
    """

    try:
        normalized_sources = list(source_artifacts)
        normalized_rows = list(presentation_rows)
        normalized_expected_heads = list(normalize_heads(expected_graph_heads))
    except (TypeError, GraphError) as exc:
        return {
            "status": "invalid",
            "reasons": [
                str(exc)
                if isinstance(exc, GraphError)
                else "INVALID_MERGED_REVIEW_REQUEST"
            ],
            "warnings": [],
            "appended": False,
        }
    request = {
        "flow": "merge-reviews",
        "project_id": project_id,
        "project_key": project_key,
        "merge_run_id": merge_run_id,
        "artifact_id": artifact_id,
        "document_ref": document_ref,
        "source_ref_set": source_ref_set,
        "source_artifacts": normalized_sources,
        "presentation_rows": normalized_rows,
        "expected_graph_heads": normalized_expected_heads,
        "source_available": source_available,
    }
    with stage("ingress.preflight"), stage("request.checks"):
        preflight = merge_review_preflight(root, request)
    if preflight["status"] != "complete":
        return {**preflight, "appended": False}
    # As on the root path: the caller's validated frontier authorizes the
    # write, never a frontier re-read after the preflight proved it.
    admission_heads = tuple(normalized_expected_heads)
    try:
        with stage("document.hash"):
            artifact_digest = file_digest(artifact_file)
        event = {
            "event_id": _stable_id("evt_", merge_run_id + "\x00" + artifact_id),
            "event_type": "review_merged",
            "project": {"project_id": project_id, "project_key": project_key},
            "scope": _scope(preflight["source_ref_set"]),
            "payload": {
                "run": {
                    "run_id": merge_run_id,
                    "run_type": "merge",
                    "ref_set": preflight["source_ref_set"],
                    "input_artifact_ids": preflight["source_artifact_ids"],
                    "status": "completed",
                },
                "artifact": {
                    "artifact_id": artifact_id,
                    "artifact_type": "merged_review",
                    "document_ref": document_ref,
                    "content_digest": artifact_digest,
                    "ref_set": preflight["source_ref_set"],
                    "run_id": merge_run_id,
                    "based_on": preflight["source_artifact_ids"],
                    "source_artifact_ids": preflight["source_artifact_ids"],
                },
                "source_receipts": preflight["source_receipts"],
                "presentation_rows": preflight["presentation_rows"],
            },
        }
        if recorded_at is not None:
            event["recorded_at"] = recorded_at
        appended = append_event(root, event, admission_heads)
    except SnapshotError as exc:
        return {
            "status": "unavailable",
            "reasons": [str(exc)],
            "warnings": [],
            "appended": False,
        }
    except LedgerError as exc:
        return {
            "status": "unavailable",
            "reasons": [str(exc)],
            "warnings": [],
            "appended": False,
        }
    except StaleGraphHead as exc:
        return {
            "status": "stale",
            "reasons": [str(exc)],
            "warnings": [],
            "appended": False,
        }
    except GraphError as exc:
        return {
            "status": _merge_status_for_error(exc),
            "reasons": [str(exc)],
            "warnings": [],
            "appended": False,
        }
    postflight = _postflight_lint(root)
    if postflight["status"] != "complete":
        return {
            **_degraded_postflight_result(
                appended,
                reason="MERGED_REVIEW_INGRESS_POSTFLIGHT_FAILED",
                postflight=postflight,
            ),
            "merge_run_id": merge_run_id,
            "artifact_id": artifact_id,
            "artifact_digest": artifact_digest,
            "source_ref_set": preflight["source_ref_set"],
            "source_artifact_ids": preflight["source_artifact_ids"],
            "graph_heads": [appended["event_id"]],
        }
    with stage("ingress.result_projection"):
        graph = load_graph(root)
        projection = {
            key: value
            for (merged_artifact_id, key), value in graph.merge_projections.items()
            if merged_artifact_id == artifact_id
        }
        return {
            "status": "complete",
            "reasons": [],
            "warnings": [],
            "appended": True,
            "merge_run_id": merge_run_id,
            "artifact_id": artifact_id,
            "artifact_digest": artifact_digest,
            "source_ref_set": preflight["source_ref_set"],
            "source_artifact_ids": preflight["source_artifact_ids"],
            "presentation_projection": projection,
            "graph_heads": list(graph.heads),
            "event_id": appended["event_id"],
            "event_digest": appended["event_digest"],
        }
