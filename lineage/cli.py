#!/usr/bin/env python3
"""Command-line entrypoint for the V4 graph writers, readers, and linter."""

from __future__ import annotations

import argparse
import errno
import hashlib
import json
import os
import secrets
import stat
import sys
from collections.abc import Mapping
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .digests import DigestError, file_digest
from .findings_table import (
    COLUMNS_UNREADABLE,
    FindingRow,
    finding_producer_key,
    parse_findings_table,
)
from .git_head import GitHeadError, current_git_ref_set
from .linter import FINDINGS_TABLE_ARTIFACT_TYPES, lint
from .model import (
    GraphError,
    LedgerError,
    StaleGraphHead,
    append_lifecycle_event,
    append_verification_batch,
    finalize_pipeline_artifact,
    finalize_pipeline_verification_batch,
    load_graph,
    prepare_pipeline_settlement,
    recover_initialization,
    recover_verification_batch,
    register_finalized_artifact,
)
from .storage import (
    SidecarError,
    fetch_namespace,
    impl_save_anchor_inventory,
    migrate_legacy,
    preflight_orphaned_transaction_removal,
    push_namespace,
    remove_orphaned_transaction,
    require_sidecar_write_owner,
    sidecar_status,
    sidecar_transaction_inventory,
    write_cutover_marker,
)
from .settlement import (
    cleanup_settlement_metadata,
    preflight_settlement_metadata_cleanup,
    settlement_metadata_inventory,
)
from .projection import project_cases, summarize_cases
from .active_planning import project_active_planning_set
from .ingress import (
    ingest_findings,
    ingest_merged_review,
    ingest_proposal,
    ingest_review,
    review_case_fingerprint,
)


EXIT_BY_STATUS = {
    "complete": 0,
    "ambiguous": 10,
    "stale": 11,
    "unavailable": 12,
    "invalid": 13,
}


class HostIOError(OSError):
    """A host I/O failure already reduced to a portable reason code."""


def host_io_reason(exc: OSError) -> str:
    """Name a host filesystem failure without leaking an absolute host path.

    The package's reason codes are ``CODE:context``
    (``GIT_TREE_DIRTY:<n>:<first-five-relative-paths>``,
    ``ARTIFACT_UNREADABLE:<name>``), and the context here is which operation
    failed on which name — never the full host path, which is volatile state
    that no other host can act on.
    """

    if isinstance(exc, HostIOError):
        return str(exc)
    name = Path(exc.filename).name if isinstance(exc.filename, str) else "-"
    return f"HOST_IO_UNAVAILABLE:{type(exc).__name__}:{name}"


def load_json(path: str) -> Any:
    """Read one JSON request with distinct host, decode, and parse failures."""

    name = Path(path).name or "-"
    try:
        contents = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        raise HostIOError(host_io_reason(exc)) from exc
    except UnicodeDecodeError as exc:
        raise ValueError(f"INVALID_UTF8:{name}") from exc
    try:
        return json.loads(contents)
    except json.JSONDecodeError as exc:
        raise ValueError(f"INVALID_JSON:{name}") from exc


def emit(value: Any) -> None:
    try:
        print(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2))
    except OSError:
        # A consumer closing stdout is normal CLI backpressure.  There is no
        # safe response to write after it closes, but the command can still
        # return its declared status to the parent process.
        return


def add_expected_heads_argument(sub: argparse.ArgumentParser) -> None:
    """Register both accepted spellings of the CAS precondition on one subcommand.

    The contract, every request schema, and every error string call this
    ``expected_graph_heads``; the CLI shipped only the abbreviated ``--expect``
    and nothing ever reconciled the two names (finding #8,
    docs/audits/pipeline-review-20260727.md). Both flags are optional here —
    neither is individually ``required`` — so ``resolve_expected_heads`` can
    demand at least one of them and reject a mismatched pair with one clear
    error instead of argparse silently keeping whichever came last.
    """

    sub.add_argument(
        "--expect",
        default=None,
        help="comma-separated event IDs or GENESIS; alias for --expected-heads (canonical field: expected_graph_heads)",
    )
    sub.add_argument(
        "--expected-heads",
        default=None,
        help="comma-separated event IDs or GENESIS; canonical name for expected_graph_heads (alias: --expect)",
    )


def resolve_expected_heads(args: argparse.Namespace) -> str:
    """Reconcile --expect and --expected-heads into the one value CAS writers take.

    Exactly one spelling is required; omitting both is refused. Passing both is
    accepted only when they agree — the two flags name the same
    ``expected_graph_heads`` precondition, so stating it twice consistently is
    explicit, not ambiguous. Passing both with different values is refused
    rather than silently preferring one, since a silent pick there is exactly
    the kind of CAS mistake this precondition exists to catch.
    """

    expect = args.expect
    expected_heads = args.expected_heads
    if expect is None and expected_heads is None:
        raise ValueError(
            "MISSING_ARGUMENT:one of --expect/--expected-heads is required"
        )
    if expect is not None and expected_heads is not None and expect != expected_heads:
        raise ValueError(
            "CONFLICTING_EXPECTED_HEADS:--expect and --expected-heads must match when both are given"
        )
    return expect if expect is not None else expected_heads


def parser() -> argparse.ArgumentParser:
    """Register every subcommand and its flags. Deliberately left whole.

    This function is long — 12 ``add_parser`` calls and 30 direct
    ``add_argument`` calls — and it stays long on purpose.  It is a flat declarative
    registration block: one ``return``, no ``if``, no loop, no comprehension,
    so its length is the size of the CLI surface rather than complexity that
    could be factored out.  Splitting it per subcommand would trade one
    greppable list for a dozen indirections and introduce a failure this
    shape cannot have — a registration helper that is written but never
    called, silently unregistering a subcommand while everything still
    imports and type-checks.

    Recorded here rather than in a commit message or a report so that a reader
    measuring function length against this package finds the decision at the
    symbol it applies to.

    The rule this satisfies is a criterion, not a count: a function in
    ``lineage/`` at or over the 150-line threshold is either split at a named
    seam, or declares on its docstring's summary line that it stays whole and
    then argues why.  This paragraph used to read "it is the one function over
    the threshold", and that claim went stale the moment a fifth function grew
    past it — it was a measurement of every *other* file in the package, which
    nothing at this symbol could check.
    ``tests/test_lineage_v4_function_length.py`` derives the over-threshold set
    from the source by AST and holds each member to the criterion, so the size
    of that set may change without making any sentence here false.  It reads
    the summary line only, so prose that merely *discusses* the rule — this
    paragraph included — cannot satisfy it.

    The two call counts above are a different case and stay as counts: they
    measure the function a reader is already looking at, so the source that
    would falsify them is on the same screen.
    """

    result = argparse.ArgumentParser(description="Review-lineage V4 append-only graph")
    subparsers = result.add_subparsers(dest="command", required=True)

    recover = subparsers.add_parser(
        "recover",
        help="finish whichever interrupted journaled transaction is pending",
    )
    recover.add_argument("--root", required=True)
    recover.add_argument(
        "--artifact-file",
        help="verification report bytes, required when a verification batch is pending",
    )

    append = subparsers.add_parser(
        "append",
        help="append one ordinary lifecycle event under an exact CAS frontier",
    )
    append.add_argument("--root", required=True)
    append.add_argument(
        "--event", required=True, help="JSON event without parents/event_digest"
    )
    add_expected_heads_argument(append)

    artifact_append = subparsers.add_parser(
        "register-artifact",
        help="append an artifact event only after raw final-byte digest verification",
    )
    artifact_append.add_argument("--root", required=True)
    artifact_append.add_argument(
        "--event",
        required=True,
        help="artifact_registered JSON without parents/event_digest",
    )
    add_expected_heads_argument(artifact_append)
    artifact_append.add_argument(
        "--artifact-file",
        required=True,
        help="local finalized bytes; never persisted in the event",
    )

    ingress = subparsers.add_parser(
        "ingest-review", help="atomically ingest one finalized root or re-review source"
    )
    ingress.add_argument("--root", required=True)
    ingress.add_argument(
        "--request",
        required=True,
        help="review ingress JSON: IDs, component, document_ref and findings; the source ref set is derived from the clean git HEAD",
    )
    ingress.add_argument(
        "--artifact-file",
        required=True,
        help="finalized review bytes; path is not persisted",
    )

    proposal_ingress = subparsers.add_parser(
        "ingest-proposal",
        help="atomically ingest one finalized operator proposal and open its cases",
    )
    proposal_ingress.add_argument("--root", required=True)
    proposal_ingress.add_argument(
        "--request",
        required=True,
        help="proposal ingress JSON: IDs, component, document_ref, items and exact graph frontier; the source ref set is derived from the clean git HEAD",
    )
    proposal_ingress.add_argument(
        "--artifact-file",
        required=True,
        help="finalized proposal bytes; path is not persisted",
    )

    findings_ingress = subparsers.add_parser(
        "ingest-findings",
        help="atomically open cases from the findings table of an already-registered artifact",
    )
    findings_ingress.add_argument("--root", required=True)
    findings_ingress.add_argument(
        "--request",
        required=True,
        help="findings ingress JSON: project identity, artifact ID/digest, run ID, findings and exact graph frontier",
    )
    findings_ingress.add_argument(
        "--artifact-file",
        help=(
            "read the rows out of the registered document instead of transcribing them "
            "into the request; the request then carries `producer` and no `findings`"
        ),
    )

    merged_ingress = subparsers.add_parser(
        "ingest-merged-review",
        help="atomically ingest one finalized, explicit multi-source review merge",
    )
    merged_ingress.add_argument("--root", required=True)
    merged_ingress.add_argument(
        "--request",
        required=True,
        help="merge ingress JSON: source receipts, rows, IDs, refs and exact graph frontier",
    )
    merged_ingress.add_argument(
        "--artifact-file",
        required=True,
        help="finalized merged-review bytes; path is not persisted",
    )

    verify_batch = subparsers.add_parser(
        "impl-verify-batch",
        help="journal one fixed verification run, artifact, observations and closure",
    )
    verify_batch.add_argument("--root", required=True)
    verify_batch.add_argument(
        "--request",
        required=True,
        help="fixed verification batch JSON: run_event, artifact_event, observation_events, verification_event",
    )
    verify_batch.add_argument(
        "--artifact-file",
        required=True,
        help="finalized verification report bytes; re-hashed under the batch CAS lock",
    )
    add_expected_heads_argument(verify_batch)

    projection_parser = subparsers.add_parser(
        "project-cases",
        help="read-only per-case attempts, earliest observation and last ingress match",
    )
    projection_parser.add_argument("--root", required=True)
    projection_parser.add_argument(
        "--case-id",
        action="append",
        default=None,
        help="restrict to this case; repeatable. An unknown id answers unavailable rather than being silently absent",
    )
    projection_parser.add_argument(
        "--compact-output",
        default=None,
        metavar="PATH",
        help="write the full canonical projection to this path outside --root and emit a bounded receipt",
    )
    projection_parser.add_argument(
        "--summary",
        action="store_true",
        help="bounded whole-graph census: counts per outcome plus every active case ID, with no titles, attempts or observations",
    )

    active_planning_parser = subparsers.add_parser(
        "active-planning-set",
        help="read-only validated active-backlog planning projection",
    )
    active_planning_parser.add_argument("--root", required=True)
    active_planning_parser.add_argument("--request", required=True)

    lint_parser = subparsers.add_parser("lint", help="read-only integrity check")
    lint_parser.add_argument("--root", required=True)

    gc_parser = subparsers.add_parser(
        "gc",
        help="inventory immutable sidecar state and clean bounded host-local scratch",
    )
    gc_parser.add_argument("--root", required=True)
    gc_mode = gc_parser.add_mutually_exclusive_group()
    gc_mode.add_argument(
        "--inventory-only",
        action="store_true",
        help="read sidecar and settlement metadata state without deleting scratch",
    )
    gc_mode.add_argument(
        "--removal-preflight",
        metavar="REF",
        help=(
            "validate one operator-confirmed redundant-ref removal without "
            "changing any ref"
        ),
    )
    gc_mode.add_argument(
        "--prune-settlement-target",
        action="append",
        default=[],
        metavar="KIND:NAME:SHA256",
        help="repeatable exact settlement metadata target; requires retention and literal confirmation",
    )
    gc_parser.add_argument(
        "--settlement-retention-seconds",
        type=int,
        default=None,
        metavar="SECONDS",
        help="report graph-proven metadata old enough to prune; never deletes without exact targets",
    )
    gc_parser.add_argument(
        "--confirm-settlement-prune",
        metavar="SORTED_TARGETS",
        help="literal comma-joined sorted target list required for settlement metadata pruning",
    )
    gc_parser.add_argument(
        "--expected-object",
        metavar="OBJECT_ID",
        help="exact immutable object ID required by --removal-preflight",
    )
    gc_parser.add_argument(
        "--confirm-removal",
        metavar="REF_AT_OBJECT",
        help="literal REF@OBJECT confirmation required by --removal-preflight",
    )
    gc_parser.add_argument(
        "--remote",
        help="remote inspected by --inventory-only or required to retain an exact object for removal preflight",
    )

    remove_parser = subparsers.add_parser(
        "sidecar-remove-transaction",
        help=(
            "operator-confirmed compare-and-delete of exactly one orphaned "
            "sidecar transaction ref"
        ),
    )
    remove_parser.add_argument("--root", required=True)
    remove_parser.add_argument(
        "--ref",
        required=True,
        help="exact transaction ref to remove; never a namespace or wildcard",
    )
    remove_parser.add_argument(
        "--expected-object",
        required=True,
        metavar="OBJECT_ID",
        help="exact immutable object the ref must still point at",
    )
    remove_parser.add_argument(
        "--confirm-removal",
        required=True,
        metavar="REF_AT_OBJECT",
        help="literal REF@OBJECT confirmation restating the exact target",
    )
    remove_parser.add_argument(
        "--remote",
        required=True,
        help="remote that must retain the exact object before removal",
    )

    sidecar_status_parser = subparsers.add_parser(
        "sidecar-status",
        help="read the explicit lineage storage/cutover state without appending",
    )
    sidecar_status_parser.add_argument("--root", required=True)

    sidecar_migrate = subparsers.add_parser(
        "sidecar-migrate",
        help="copy every legacy event byte into one immutable Git-sidecar transaction",
    )
    sidecar_migrate.add_argument("--root", required=True)
    sidecar_migrate.add_argument(
        "--write-cutover-marker",
        action="store_true",
        help="write the explicit source-tree marker after a successful immutable import",
    )

    sidecar_fetch = subparsers.add_parser(
        "sidecar-fetch",
        help="explicitly fetch refs/review-lineage/v4/transactions/* from one remote",
    )
    sidecar_fetch.add_argument("--root", required=True)
    sidecar_fetch.add_argument("--remote", required=True)

    sidecar_push = subparsers.add_parser(
        "sidecar-push",
        help="create-only publish refs/review-lineage/v4/transactions/* to one remote",
    )
    sidecar_push.add_argument("--root", required=True)
    sidecar_push.add_argument("--remote", required=True)

    settlement_prepare = subparsers.add_parser(
        "prepare-pipeline-settlement",
        help="persist an owned-finalisation intent in Git common metadata",
    )
    settlement_prepare.add_argument("--root", required=True)
    settlement_prepare.add_argument(
        "--request",
        required=True,
        help="JSON: invocation_id, expected_ref_set, allowed_paths, document_bindings",
    )

    finalise_artifact = subparsers.add_parser(
        "finalize-pipeline-artifact",
        help="atomically append a document run, artifact binding and owned settlement",
    )
    finalise_artifact.add_argument("--root", required=True)
    finalise_artifact.add_argument(
        "--request",
        required=True,
        help="JSON: run_event, artifact_event, settlement_event, invocation_id",
    )
    finalise_artifact.add_argument("--artifact-file", required=True)
    add_expected_heads_argument(finalise_artifact)

    finalise_verify = subparsers.add_parser(
        "finalize-pipeline-verification-batch",
        help="atomically append a verification batch and its report settlement",
    )
    finalise_verify.add_argument("--root", required=True)
    finalise_verify.add_argument(
        "--request",
        required=True,
        help=(
            "JSON: run_event, artifact_event, observation_events, "
            "verification_event, settlement_event, invocation_id"
        ),
    )
    finalise_verify.add_argument("--artifact-file", required=True)
    add_expected_heads_argument(finalise_verify)
    return result


#: Caller-written staging the ledger never reads.  The manifest era told every
#: skill to leave its request documents here forever; the lean root treats
#: them as disposable scratch, and ``gc`` is the shovel.  The event log is
#: never under this path, so nothing authoritative can be deleted through it.
PENDING_STAGING_DIRECTORY = Path(".review-lineage") / "pending"


def run_recover(args: argparse.Namespace) -> int:
    """Finish whichever journaled transaction is pending.

    At most one journal can exist: every writer refuses to start while either
    is durable.  The verification batch is checked first because its recovery
    needs the report bytes; the initialization journal needs nothing extra.
    """

    try:
        recovered_batch = recover_verification_batch(
            args.root, artifact_file=args.artifact_file
        )
    except LedgerError as exc:
        # ``recover_verification_batch`` correctly refuses to run while an
        # initialization journal is the only durable recovery description.
        # That refusal is a routing signal for this umbrella command, not a
        # failure of initialization recovery itself.
        if str(exc) != "LEDGER_INITIALIZATION_RECOVERY_REQUIRED":
            raise
        recovered_batch = None
    recovered_initialization = (
        recover_initialization(args.root) if recovered_batch is None else None
    )
    recovered = recovered_batch or recovered_initialization
    emit(
        {
            "status": "complete",
            "recovered": recovered is not None,
            "events": recovered,
        }
    )
    return 0


def _validate_gc_arguments(args: argparse.Namespace) -> bool:
    """Validate mutually dependent gc flags and return whether pruning was requested."""

    if (
        args.settlement_retention_seconds is not None
        and args.settlement_retention_seconds < 0
    ):
        raise ValueError("PIPELINE_SETTLEMENT_RETENTION_INVALID")
    has_settlement_prune = bool(args.prune_settlement_target)
    if args.removal_preflight is None and any(
        value is not None for value in (args.expected_object, args.confirm_removal)
    ):
        raise ValueError("SIDECAR_GC_REMOVAL_PREFLIGHT_REQUIRED")
    if (
        args.removal_preflight is None
        and args.remote is not None
        and not args.inventory_only
    ):
        raise ValueError("SIDECAR_GC_REMOVAL_PREFLIGHT_REQUIRED")
    if has_settlement_prune:
        if args.settlement_retention_seconds is None:
            raise ValueError("PIPELINE_SETTLEMENT_PRUNE_RETENTION_REQUIRED")
        if args.confirm_settlement_prune is None:
            raise ValueError("PIPELINE_SETTLEMENT_PRUNE_CONFIRMATION_REQUIRED")
    elif args.confirm_settlement_prune is not None:
        raise ValueError("PIPELINE_SETTLEMENT_PRUNE_TARGETS_REQUIRED")
    return has_settlement_prune


def run_gc(args: argparse.Namespace) -> int:
    # Inventory comes first: a broken marker or transaction must never be
    # hidden by deleting unrelated caller staging. Transaction refs are
    # immutable graph authority; the only related route is a non-mutating
    # preflight, never a deletion.
    has_settlement_prune = _validate_gc_arguments(args)
    sidecar_inventory = sidecar_transaction_inventory(
        args.root,
        remote=args.remote if args.inventory_only else None,
    )
    if args.inventory_only and sidecar_inventory.get("repository_state") == "git":
        sidecar_inventory["impl_save_anchors"] = impl_save_anchor_inventory(args.root)
    if args.removal_preflight is not None:
        if (
            args.expected_object is None
            or args.confirm_removal is None
            or args.remote is None
        ):
            raise ValueError(
                "SIDECAR_GC_REMOVAL_PREFLIGHT_REQUIRES_OBJECT_CONFIRMATION_AND_REMOTE"
            )
        removal_preflight = preflight_orphaned_transaction_removal(
            args.root,
            ref=args.removal_preflight,
            object_id=args.expected_object,
            confirmation=args.confirm_removal,
            remote=args.remote,
        )
        emit(
            {
                "status": "complete",
                "sidecar_inventory": sidecar_inventory,
                "removal_preflight": removal_preflight,
            }
        )
        return 0
    inspection_only = args.inventory_only or (
        args.settlement_retention_seconds is not None and not has_settlement_prune
    )
    if not inspection_only and sidecar_inventory["repository_state"] == "git":
        # Both pending-staging cleanup and exact settlement pruning mutate
        # host state.  Establish ownership before any preflight or unlink so
        # a linked checkout cannot alter either plane without a handoff.
        require_sidecar_write_owner(args.root)
    if not inspection_only:
        storage_mode = sidecar_inventory["storage_mode"]
        if storage_mode == "cutover-pending":
            raise SidecarError("SIDECAR_CUTOVER_MARKER_REQUIRED")
        if storage_mode == "cutover-broken":
            raise SidecarError("SIDECAR_CUTOVER_MISSING")
        if storage_mode in {"unreadable", "conflicting"}:
            raise SidecarError("SIDECAR_GC_STORAGE_UNAVAILABLE")
    if sidecar_inventory["repository_state"] == "git":
        metadata_before = settlement_metadata_inventory(
            args.root, retention_seconds=args.settlement_retention_seconds
        )
    else:
        metadata_before = {
            "repository_state": "not-git",
            "graph_proof": {"state": "not-applicable"},
            "intents": [],
            "receipts": [],
            "cleanup_candidates": [],
            "counts": {
                "intents": 0,
                "receipts": 0,
                "published": 0,
                "stale_intents": 0,
                "retained_receipts": 0,
                "cleanup_candidates": 0,
            },
        }
    metadata_prune_preflight: dict[str, Any] | None = None
    if has_settlement_prune:
        if sidecar_inventory["repository_state"] != "git":
            raise ValueError("PIPELINE_SETTLEMENT_PRUNE_REPOSITORY_REQUIRED")
        assert args.settlement_retention_seconds is not None
        assert args.confirm_settlement_prune is not None
        metadata_prune_preflight = preflight_settlement_metadata_cleanup(
            args.root,
            retention_seconds=args.settlement_retention_seconds,
            target_ids=args.prune_settlement_target,
            confirmation=args.confirm_settlement_prune,
        )
    metadata_cleanup: dict[str, Any] = {
        "deleted_files": 0,
        "deleted_bytes": 0,
        "skipped_changed": 0,
        "targets": [],
    }
    if has_settlement_prune:
        assert args.settlement_retention_seconds is not None
        assert args.confirm_settlement_prune is not None
        metadata_cleanup = cleanup_settlement_metadata(
            args.root,
            retention_seconds=args.settlement_retention_seconds,
            target_ids=args.prune_settlement_target,
            confirmation=args.confirm_settlement_prune,
        )
    # Exact metadata cleanup revalidates its graph proof and inode identity
    # under the common-dir lock. If that later mutation refuses, leave caller
    # staging untouched rather than returning an error after a different
    # irreversible cleanup already happened.
    staging = Path(args.root) / PENDING_STAGING_DIRECTORY
    deleted_files = 0
    deleted_bytes = 0
    if not inspection_only and staging.is_dir():
        for path in sorted(staging.rglob("*"), reverse=True):
            if path.is_file() or path.is_symlink():
                deleted_bytes += path.lstat().st_size
                path.unlink()
                deleted_files += 1
            elif path.is_dir():
                path.rmdir()
        staging.rmdir()
    if sidecar_inventory["repository_state"] == "git":
        metadata_after = settlement_metadata_inventory(
            args.root, retention_seconds=args.settlement_retention_seconds
        )
    else:
        metadata_after = metadata_before
    emit(
        {
            "status": "complete",
            "deleted_files": deleted_files,
            "deleted_bytes": deleted_bytes,
            "sidecar_inventory": sidecar_inventory,
            "settlement_metadata": {
                "before": metadata_before,
                "after": metadata_after,
                "cleanup": metadata_cleanup,
                "prune_preflight": metadata_prune_preflight,
            },
        }
    )
    return 0


def run_sidecar_remove_transaction(args: argparse.Namespace) -> int:
    removal = remove_orphaned_transaction(
        args.root,
        ref=args.ref,
        object_id=args.expected_object,
        confirmation=args.confirm_removal,
        remote=args.remote,
    )
    emit({"status": "complete", "removal": removal})
    return 0


def run_sidecar_status(args: argparse.Namespace) -> int:
    """Emit storage facts only; this command never creates/fetches refs."""

    status = sidecar_status(args.root)
    emit(
        {
            "status": "complete",
            "storage_mode": status.mode,
            "cutover_marker_present": status.cutover_marker_present,
            "legacy_event_count": status.legacy_event_count,
            "transactions": [
                {
                    "ref": transaction.ref,
                    "transaction_digest": transaction.digest,
                    "object_id": transaction.object_id,
                }
                for transaction in status.transaction_refs
            ],
        }
    )
    return 0


def run_sidecar_migrate(args: argparse.Namespace) -> int:
    """Copy legacy bytes first, then optionally create the tracked cutover flag."""

    published = migrate_legacy(args.root)
    marker_written = False
    if args.write_cutover_marker:
        marker_written = write_cutover_marker(args.root, published)
    emit(
        {
            "status": "complete",
            "transaction": {
                "ref": published.ref.ref,
                "transaction_digest": published.ref.digest,
                "object_id": published.ref.object_id,
                "event_digests": list(published.event_digests),
                "created": published.created,
            },
            "cutover_marker_written": marker_written,
        }
    )
    return 0


def run_sidecar_fetch(args: argparse.Namespace) -> int:
    """Fetch only the explicit lineage namespace, never a moving branch."""

    transactions = fetch_namespace(args.root, args.remote)
    emit(
        {
            "status": "complete",
            "transactions": [
                {
                    "ref": transaction.ref,
                    "transaction_digest": transaction.digest,
                    "object_id": transaction.object_id,
                }
                for transaction in transactions
            ],
        }
    )
    return 0


def run_sidecar_push(args: argparse.Namespace) -> int:
    """Publish only validated immutable sidecar refs to one explicit remote."""

    transactions = push_namespace(args.root, args.remote)
    emit(
        {
            "status": "complete",
            "transactions": [
                {
                    "ref": transaction.ref,
                    "transaction_digest": transaction.digest,
                    "object_id": transaction.object_id,
                }
                for transaction in transactions
            ],
        }
    )
    return 0


def run_prepare_pipeline_settlement(args: argparse.Namespace) -> int:
    request = load_json(args.request)
    required = {
        "invocation_id",
        "expected_ref_set",
        "allowed_paths",
        "document_bindings",
    }
    if not isinstance(request, dict) or set(request) != required:
        raise ValueError("INVALID_PIPELINE_SETTLEMENT_REQUEST")
    intent = prepare_pipeline_settlement(
        args.root,
        invocation_id=request["invocation_id"],
        expected_ref_set=request["expected_ref_set"],
        allowed_paths=request["allowed_paths"],
        document_bindings=request["document_bindings"],
    )
    emit({"status": "complete", "intent": intent})
    return 0


def run_finalize_pipeline_artifact(args: argparse.Namespace) -> int:
    request = load_json(args.request)
    required = {"run_event", "artifact_event", "settlement_event", "invocation_id"}
    if not isinstance(request, dict) or set(request) != required:
        raise ValueError("INVALID_PIPELINE_ARTIFACT_FINALIZATION_REQUEST")
    result = finalize_pipeline_artifact(
        args.root,
        run_event=request["run_event"],
        artifact_event=request["artifact_event"],
        settlement_event=request["settlement_event"],
        expected_heads=resolve_expected_heads(args),
        artifact_file=args.artifact_file,
        invocation_id=request["invocation_id"],
    )
    emit({"status": "complete", **result})
    return 0


def run_finalize_pipeline_verification_batch(args: argparse.Namespace) -> int:
    request = load_json(args.request)
    required = {
        "run_event",
        "artifact_event",
        "observation_events",
        "verification_event",
        "settlement_event",
        "invocation_id",
    }
    if not isinstance(request, dict) or set(request) != required:
        raise ValueError("INVALID_PIPELINE_VERIFICATION_FINALIZATION_REQUEST")
    result = finalize_pipeline_verification_batch(
        args.root,
        run_event=request["run_event"],
        artifact_event=request["artifact_event"],
        observation_events=request["observation_events"],
        verification_event=request["verification_event"],
        settlement_event=request["settlement_event"],
        expected_heads=resolve_expected_heads(args),
        artifact_file=args.artifact_file,
        invocation_id=request["invocation_id"],
    )
    emit({"status": "complete", **result})
    return 0


def run_append(args: argparse.Namespace) -> int:
    event = append_lifecycle_event(
        args.root, load_json(args.event), resolve_expected_heads(args)
    )
    emit({"status": "complete", "event": event})
    return 0


def run_register_artifact(args: argparse.Namespace) -> int:
    event = register_finalized_artifact(
        args.root,
        load_json(args.event),
        resolve_expected_heads(args),
        args.artifact_file,
    )
    emit({"status": "complete", "event": event})
    return 0


def derive_git_source_ref_set(
    root: str, request: dict[str, Any]
) -> tuple[list[dict[str, Any]] | None, int | None]:
    """Read the clean checkout's identity for one admission, or refuse.

    The request states which repository component it observed; the host, not
    the request, supplies the commit.  A dirty tree or a non-git root is a
    structured refusal here so the ingress never sees an unverifiable ref.
    """

    component = request.get("component")
    repo_id = request.get("repo_id")
    for label, value in (("component", component), ("repo_id", repo_id)):
        if not isinstance(value, str) or not value.strip():
            emit(
                {
                    "status": "unavailable",
                    "reasons": [f"MISSING_REF:{label}"],
                    "warnings": [],
                    "appended": False,
                }
            )
            return None, EXIT_BY_STATUS["unavailable"]
    try:
        ref_set = current_git_ref_set(root, repo_id=repo_id, component=component)
    except GitHeadError as exc:
        status = exc.status
        emit(
            {
                "status": status,
                "reasons": [str(exc)],
                "warnings": [],
                "appended": False,
            }
        )
        return None, EXIT_BY_STATUS[status]
    return ref_set, None


def run_ingest_review(args: argparse.Namespace) -> int:
    request = load_json(args.request)
    if not isinstance(request, dict):
        raise ValueError("INVALID_REVIEW_INGRESS_REQUEST")
    # A frontier is stated, never inferred. It remains first because no other
    # request interpretation is meaningful without its compare-and-swap claim.
    refusal = refuse_missing_request_keys(request, "expected_graph_heads")
    if refusal is not None:
        return refusal
    unread_keys = review_request_key_reasons(request)
    if unread_keys:
        return emit_unread_request_key_refusal(unread_keys)
    # Every remaining value with a local default is asserted before that
    # default can invent one. Explicit empty findings remain a valid review
    # result; only their absence is refused. The whitelist precedes this check
    # so a list sent under the wrong name gets its actionable correction rather
    # than a less specific missing-key answer.
    refusal = refuse_missing_request_keys(request, "findings", "source_available")
    if refusal is not None:
        return refusal
    ref_set, refusal = derive_git_source_ref_set(args.root, request)
    if ref_set is None:
        assert refusal is not None
        return refusal
    result = ingest_review(
        args.root,
        source_ref_set=ref_set,
        artifact_file=args.artifact_file,
        project_id=request.get("project_id"),
        project_key=request.get("project_key"),
        repo_id=request.get("repo_id"),
        repo_key=request.get("repo_key"),
        component=request.get("component"),
        review_run_id=request.get("review_run_id"),
        artifact_id=request.get("artifact_id"),
        document_ref=request.get("document_ref"),
        findings=request.get("findings", []),
        expected_graph_heads=request.get("expected_graph_heads"),
        source_available=request.get("source_available", True),
        bootstrap=request.get("bootstrap"),
        recorded_at=request.get("recorded_at"),
    )
    emit(result)
    return EXIT_BY_STATUS[result["status"]]


# One whitelist mechanism, parameterized per ingress handler.  An unread request
# key is refused rather than read past, because an unread key is
# indistinguishable from an absent one: the operator's entire list can arrive,
# be dropped, and the command still report `complete` with an artifact and a run
# on the graph and no case anywhere.
#
# A whitelist rather than a special case for the one wrong key that was
# observed.  The likeliest spelling of the mistake is not the only one, and this
# project has recorded five times that a fix naming its sites leaves the defect
# live.  The cost of the whitelist is bounded because these request documents are
# written by pipeline skills against closed schemas — they are not hand-edited
# config files that need room for keys nobody reads.
#
# Applied to all four request-document ingresses: `ingest-review`,
# `ingest-proposal`, `ingest-findings` and `ingest-merged-review`.  The last two
# were added under `case_afa70a753ea3422cdc8a4763` as three constants and one
# call each, which is what "reuse the mechanism" had to mean for the claim to be
# worth anything.
#
# `request` is the only receiver in this module that a silent default can lose
# an operator's data through, and that is a property of what it is rather than a
# coincidence: every other `.get(key, [])` in `lineage/` reads a structure this
# codebase built itself — a graph payload, a preflight result, a validated event
# — where an absent key is the code's own business.  `request` is the one that
# arrives from outside.  `tests/test_lineage_v4_validation.py`
# `SilentRequestDefaultInventoryTests` asserts that across the whole file.
def unread_request_key_reasons(
    request: dict[str, Any],
    *,
    read_keys: frozenset[str],
    corrections: Mapping[str, str],
    unknown_reason: str,
    misplaced_reason: str,
) -> list[str]:
    """Name every request key this handler would otherwise silently drop.

    Two different mistakes, so two different reasons: a value under the name a
    *sibling* ingress reads is answered by naming the key this one expects,
    anything else by naming the offending key itself.  Collapsing them would
    leave the operator unable to tell which mistake they made — and only the
    first can name a correction, because for an unrecognized key there is no
    expected spelling to name.
    """

    reasons = []
    for key in sorted(request):
        if key in read_keys:
            continue
        correction = corrections.get(key)
        if correction is None:
            reasons.append(f"{unknown_reason}:{key}")
        else:
            reasons.append(f"{misplaced_reason}:{key}:{correction}")
    return reasons


def emit_unread_request_key_refusal(reasons: list[str]) -> int:
    """Emit the one refusal shape every ingress handler answers with.

    The shape is contract-visible — an operator reads `appended: false` to know
    the graph is untouched — so it lives in one place rather than being restated
    per handler.
    """

    emit(
        {
            "status": "invalid",
            "reasons": reasons,
            "warnings": [],
            "appended": False,
        }
    )
    return EXIT_BY_STATUS["invalid"]


def refuse_missing_request_keys(request: dict[str, Any], *keys: str) -> int | None:
    """Refuse defaulted ingress fields that the caller never actually sent."""

    missing = [key for key in keys if key not in request]
    if not missing:
        return None
    emit(
        {
            "status": "unavailable",
            "reasons": [f"MISSING_REF:{key}" for key in missing],
            "warnings": [],
            "appended": False,
        }
    )
    return EXIT_BY_STATUS["unavailable"]


# Every key `run_ingest_review` reads, and nothing else.
#
# The empty half of the proposal's rule deliberately does **not** come across.
# A review that found nothing is a real result the contract admits, so
# `findings: []` stays legal here while `items: []` stays illegal there; only
# the unknown-key half is shared.  What made the review path the same defect is
# that a list arriving under a name this handler does not read is
# indistinguishable from no list at all — reproduced on a clean graph as
# `status: complete`, `appended: true`, one artifact, one run, zero cases
# (docs/impl-guides/pipeline-contract-impl-artifact_pc_impl_report_20260728.md#3).
REVIEW_REQUEST_KEYS = frozenset(
    {
        "artifact_id",
        "bootstrap",
        "component",
        "document_ref",
        "expected_graph_heads",
        "findings",
        "project_id",
        "project_key",
        "recorded_at",
        "repo_id",
        "repo_key",
        "review_run_id",
        "source_available",
    }
)

# Keys a *sibling* ingress reads that this one does not, mapped to the spelling
# this one expects.  `items` is `ingest-proposal`'s list; `expect` is the
# abbreviated frontier alias `run_ingest_proposal` accepts and this handler
# never did.  Both are cross-command confusion, and naming the expected key is
# the difference between an operator who repairs the request and one who reads
# "unknown" and guesses.  An unrecognized key outside this map has no expected
# spelling to name, so its reason names the offending key instead — that is the
# most actionable answer available, not an omission.
REVIEW_REQUEST_KEY_CORRECTIONS = {"items": "findings", "expect": "expected_graph_heads"}


def review_request_key_reasons(request: dict[str, Any]) -> list[str]:
    """Name every request key `ingest-review` would otherwise silently drop."""

    return unread_request_key_reasons(
        request,
        read_keys=REVIEW_REQUEST_KEYS,
        corrections=REVIEW_REQUEST_KEY_CORRECTIONS,
        unknown_reason="UNKNOWN_REVIEW_REQUEST_KEY",
        misplaced_reason="REVIEW_VALUE_UNDER_WRONG_KEY",
    )


# Every key `run_ingest_proposal` reads, and nothing else.
PROPOSAL_REQUEST_KEYS = frozenset(
    {
        "artifact_id",
        "bootstrap",
        "component",
        "document_ref",
        "expect",
        "expected_graph_heads",
        "items",
        "project_id",
        "project_key",
        "proposal_run_id",
        "recorded_at",
        "repo_id",
        "repo_key",
        "source_available",
    }
)

# The key every *other* ingress in this toolkit reads for its own list, mapped
# to the one this command reads.  Naming the right key is the difference between
# an operator who repairs the request and one who reads "unknown" and guesses.
PROPOSAL_REQUEST_KEY_CORRECTIONS = {"findings": "items"}


def proposal_request_key_reasons(request: dict[str, Any]) -> list[str]:
    """Name every request key `ingest-proposal` would otherwise silently drop."""

    return unread_request_key_reasons(
        request,
        read_keys=PROPOSAL_REQUEST_KEYS,
        corrections=PROPOSAL_REQUEST_KEY_CORRECTIONS,
        unknown_reason="UNKNOWN_PROPOSAL_REQUEST_KEY",
        misplaced_reason="PROPOSAL_ITEMS_UNDER_WRONG_KEY",
    )


def run_ingest_proposal(args: argparse.Namespace) -> int:
    request = load_json(args.request)
    if not isinstance(request, dict):
        raise ValueError("INVALID_PROPOSAL_INGRESS_REQUEST")
    # Same rule as `ingest-review`: a frontier is stated, never inferred.
    if "expected_graph_heads" not in request and "expect" not in request:
        refusal = refuse_missing_request_keys(request, "expected_graph_heads")
        assert refusal is not None
        return refusal
    unread_keys = proposal_request_key_reasons(request)
    if unread_keys:
        return emit_unread_request_key_refusal(unread_keys)
    # `items: []` still reaches the proposal-specific no-items refusal. The
    # fail-closed boundary distinguishes that explicit answer from a key the
    # caller forgot to send. As on review ingress, a wrong-key list receives
    # its actionable vocabulary before the missing-key check runs.
    refusal = refuse_missing_request_keys(request, "items", "source_available")
    if refusal is not None:
        return refusal
    ref_set, refusal = derive_git_source_ref_set(args.root, request)
    if ref_set is None:
        assert refusal is not None
        return refusal
    result = ingest_proposal(
        args.root,
        source_ref_set=ref_set,
        artifact_file=args.artifact_file,
        project_id=request.get("project_id"),
        project_key=request.get("project_key"),
        repo_id=request.get("repo_id"),
        repo_key=request.get("repo_key"),
        component=request.get("component"),
        proposal_run_id=request.get("proposal_run_id"),
        artifact_id=request.get("artifact_id"),
        document_ref=request.get("document_ref"),
        # The default keeps the downstream type stable after the boundary above
        # established that `items` was actually sent. An explicit `items: []`
        # remains the proposal-specific no-items mistake; an omitted key is a
        # missing assertion and has already been refused.
        items=request.get("items", []),
        expected_graph_heads=request.get("expected_graph_heads", request.get("expect")),
        recorded_at=request.get("recorded_at"),
        source_available=request.get("source_available", True),
        bootstrap=request.get("bootstrap"),
    )
    emit(result)
    return EXIT_BY_STATUS[result["status"]]


# Every key `run_ingest_findings` reads, and nothing else.
#
# Reproduced on a clean graph before the whitelist: a findings table under
# `Findings` returned `status: complete`, exit `0`, `case_mapping: []` and — the
# part that makes this the worst of the three sites — the warning
# `FINDINGS_ALREADY_ADMITTED`.  The command did not merely lose the list
# quietly; it told the operator the findings were already on the graph.  Zero
# cases and zero observations were written.
FINDINGS_REQUEST_KEYS = frozenset(
    {
        "artifact_digest",
        "artifact_id",
        "expected_graph_heads",
        "findings",
        "producer",
        "project_id",
        "project_key",
        "recorded_at",
        "run_id",
    }
)

# Keys a *sibling* ingress reads that this one does not, mapped to the spelling
# this one expects.  Derived rather than guessed: a key earns an entry when a
# sibling ingress reads it *and* this handler has a counterpart to name.  Three
# run identifiers qualify, because "which run?" is the confusion an operator
# arriving from any other ingress actually makes.  `repo_id`, `document_ref`,
# `bootstrap` and `source_available` have no counterpart here, so they stay
# `UNKNOWN` — inventing a correction for them would send the operator somewhere
# wrong, which is worse than naming the offending key.
FINDINGS_REQUEST_KEY_CORRECTIONS = {
    "expect": "expected_graph_heads",
    "items": "findings",
    "merge_run_id": "run_id",
    "proposal_run_id": "run_id",
    "review_run_id": "run_id",
}


def findings_request_key_reasons(request: dict[str, Any]) -> list[str]:
    """Name every request key `ingest-findings` would otherwise silently drop."""

    return unread_request_key_reasons(
        request,
        read_keys=FINDINGS_REQUEST_KEYS,
        corrections=FINDINGS_REQUEST_KEY_CORRECTIONS,
        unknown_reason="UNKNOWN_FINDINGS_REQUEST_KEY",
        misplaced_reason="FINDINGS_VALUE_UNDER_WRONG_KEY",
    )


#: Every row of a table this parser reads carried no findings the scheme could
#: admit.  A warning and a `complete`, never a refusal: a verification report
#: whose findings table says "None." is a real result, and the run that produced
#: it must not fail its own finalization for having found nothing.  It is a
#: *distinct* answer from `FINDINGS_ALREADY_ADMITTED`, which is what an empty
#: list would otherwise return — and telling those two apart is the whole point,
#: because "you wrote no findings" and "every finding you wrote is already a
#: case" call for opposite reactions from the operator reading the output.
FINDINGS_DOCUMENT_HAS_NO_ROWS = "FINDINGS_DOCUMENT_HAS_NO_ROWS"

#: One row of the table states no problem, so there is no text to name the case
#: it would open.  `review_case_fingerprint` would still produce a value and
#: `_prepare_case_operations` would still refuse it — as
#: `MISSING_REF:review.finding.title`, which names neither the row nor the
#: document.  Named here instead, with the row number, because that is the only
#: form of the answer an operator can act on.  No committed document in this
#: repository has such a row; the state is reachable and the message is what
#: makes it cheap to fix.
FINDINGS_ROW_HAS_NO_PROBLEM_TEXT = "FINDINGS_ROW_HAS_NO_PROBLEM_TEXT"


def _row_cell(row: FindingRow, column: str) -> str:
    """One fingerprinted cell as the document wrote it, not lowercased.

    :attr:`FindingRow.cells` is keyed by the header exactly as the table spells
    it, and :attr:`FindingRow.normalized` by the four canonical names — so the
    original casing of a column is reachable only by matching the header
    case-insensitively, which is what :func:`_column_positions` did to find it.
    The normalized value is the fallback rather than an error: it is the same
    text, and a title in lower case is a worse title, not a wrong one.
    """

    for header, value in row.cells.items():
        if header.strip().lower() == column:
            return value
    return row.normalized[column]


def findings_from_registered_document(
    root: str,
    artifact_file: str,
    *,
    artifact_id: Any,
    artifact_digest: Any,
    producer: Any,
) -> dict[str, Any]:
    """Deliberately left whole: compose one artifact's findings from its registered bytes.

    The validation and derivation sequence is one admission boundary: splitting
    it would either duplicate the file-to-artifact proof or let an intermediate
    findings list cross that proof boundary without its validation context.

    **This is the seam the whole card is about.** `ingest-findings` could always
    open cases from a report; what it could not do was *read* one. Every
    `producer_key`, every `fingerprint` and every `title` had to be transcribed
    into the request by hand — and a `fingerprint` is a sha256 over a canonical
    object, which is not something a skill composes reliably from a document it
    is looking at. So the command existed, the authority existed, and admission
    was a step a human had to remember; the five findings that produced this
    card were admitted a day late for exactly that reason.

    Two checks run here and neither is redundant with the ingress below:

    ``the file is the registered artifact's bytes``
        :func:`lineage.ingress._admit_findings_ingress` compares the *stated*
        ``artifact_digest`` against the graph's. That leaves the document
        unchecked: a request naming the right digest while the rows are read out
        of an edited file would admit findings nobody registered. Digesting the
        file and requiring it to equal the stated value closes it, and it is
        precisely the shape of check `### Which events the generic writer may
        emit` says a dedicated writer exists to run — a fact about bytes outside
        the event log that projection cannot see.
    ``the artifact type may open cases from a findings table``
        :data:`lineage.linter.FINDINGS_TABLE_ARTIFACT_TYPES`, imported rather
        than restated, so the set the detector scans and the set the admitter
        admits from cannot drift apart. A `guide` and a `proposal` are each
        refused by name. The `proposal` half is not cosmetic: it *is* in
        ``CASE_OPENING_ARTIFACT_TYPES``, so nothing downstream would stop it,
        and its items are admitted under producer keys of an entirely different
        shape — deriving `<artifact_id>:finding-<n>` from one would open cases
        that no re-admission could ever match.

    ``MISSING_REF:artifact:<id>`` is reused verbatim from the ingress rather than
    given a second name. It is one fact about one artifact, and the linter's
    census already sets the precedent of reusing a state's name instead of
    answering it a second way.

    **What derivation does not do: declare a relation.** A row carried forward
    from another producer admits as `related` only when the request names
    `related_case_ids`, and a document has no way to say which case a row
    continues. Such a row is admitted here as an independent observation. A run
    that needs the relation composes that findings list explicitly, which is the
    route this one sits beside rather than replaces.
    """

    if not isinstance(producer, str) or not producer.strip():
        return {
            "status": "invalid",
            "reasons": ["MISSING_REF:producer"],
            "warnings": [],
        }
    if not isinstance(artifact_id, str) or not artifact_id.strip():
        return {
            "status": "invalid",
            "reasons": ["MISSING_REF:artifact_id"],
            "warnings": [],
        }
    try:
        actual_digest = file_digest(artifact_file)
    except DigestError as exc:
        return {"status": "unavailable", "reasons": [str(exc)], "warnings": []}
    if actual_digest != artifact_digest:
        return {
            "status": "stale",
            "reasons": ["FINDINGS_ARTIFACT_FILE_DIGEST_MISMATCH"],
            "warnings": [],
        }
    try:
        artifact = load_graph(root).artifacts.get(artifact_id)
    except (GraphError, LedgerError) as exc:
        return {"status": "unavailable", "reasons": [str(exc)], "warnings": []}
    if artifact is None:
        return {
            "status": "unavailable",
            "reasons": [f"MISSING_REF:artifact:{artifact_id}"],
            "warnings": [],
        }
    artifact_type = artifact["artifact_type"]
    if artifact_type not in FINDINGS_TABLE_ARTIFACT_TYPES:
        return {
            "status": "invalid",
            "reasons": [f"ARTIFACT_TYPE_HAS_NO_FINDINGS_TABLE:{artifact_type}"],
            "warnings": [],
        }
    try:
        text = Path(artifact_file).read_text(encoding="utf-8")
        table = parse_findings_table(text)
    except (OSError, UnicodeDecodeError) as exc:
        return {
            "status": "unavailable",
            "reasons": [f"ARTIFACT_FILE_UNREADABLE:{exc.__class__.__name__}"],
            "warnings": [],
        }
    if table.state == COLUMNS_UNREADABLE:
        # The one parse state that is refused rather than reported as empty. A
        # table sitting under a findings heading without the four columns plainly
        # holds findings; admitting zero from it would be the silent loss this
        # command's whole request-key whitelist exists to prevent, one layer up.
        return {
            "status": "invalid",
            "reasons": ["FINDINGS_DOCUMENT_COLUMNS_UNREADABLE"],
            "warnings": [],
        }
    findings = []
    warnings = []
    for row in table.rows:
        title = _row_cell(row, "problem")
        if not title.strip():
            # Skipped and named, not refused, and the difference matters. An
            # artifact is immutable, so refusing the whole admission over one
            # malformed row would strand every real finding beside it forever.
            # Skipping strands only the row that says nothing — and `lint` goes
            # on reporting that row as unadmitted, which is the truth: it has no
            # case, and it should not have one. The row numbers of everything
            # else are untouched, because the parser fixed them by position
            # before this loop ran.
            warnings.append(f"{FINDINGS_ROW_HAS_NO_PROBLEM_TEXT}:{row.row_number}")
            continue
        findings.append(
            {
                # The same function the detector keys on, so a row `lint` reports as
                # unadmitted is the row this admits — the card's requirement taken
                # literally, rather than by two implementations happening to agree.
                "producer_key": finding_producer_key(artifact_id, row.row_number),
                "fingerprint": review_case_fingerprint(producer, row.normalized),
                # The `problem` cell whole, and deliberately not cut short. Every
                # title an ingesting skill wrote by hand was truncated to ~110
                # characters, which is why `project-cases` needs `TITLE_TRUNCATED` at
                # all and why such a case can be matched to a described subject only
                # by opening its artifact. Nothing in this package caps a title; the
                # cost of keeping it whole is output size, and the cost of the
                # alternative is a case whose subject is unrecoverable.
                "title": title,
            }
        )
    if not findings:
        warnings.append(FINDINGS_DOCUMENT_HAS_NO_ROWS)
    return {
        "status": "complete",
        "reasons": [],
        "warnings": warnings,
        "findings": findings,
    }


def run_ingest_findings(args: argparse.Namespace) -> int:
    request = load_json(args.request)
    if not isinstance(request, dict):
        raise ValueError("INVALID_FINDINGS_INGRESS_REQUEST")
    # No frontier pre-check, deliberately, and this is where the two pairs of
    # handlers diverge.  `ingest-review` and `ingest-proposal` build their own
    # events, so an omitted frontier had to be caught here; `ingest-findings`
    # hands `expected_graph_heads` to `_admit_findings_ingress`, which already
    # answers an empty one with `MISSING_REF:expected_graph_heads`.  Restating
    # that rule here would be the second copy that drifts.
    unread_keys = findings_request_key_reasons(request)
    if unread_keys:
        return emit_unread_request_key_refusal(unread_keys)
    # Two ways in, and they are mutually exclusive rather than layered.  A
    # request that both lists rows and names a file to read them from has stated
    # two answers to one question, and picking either silently is how a
    # transcription drifts from the document it was supposed to copy.
    #
    # **The route this repository rejected is recorded here, beside the code that
    # invites it.**  The alternative was to admit the rows inside
    # `register-artifact`, so nothing would ever have to run this at all.  It was
    # refused on the criterion `### Which events the generic writer may emit`
    # states: a dedicated writer exists to run exactly *one* check the graph
    # cannot run for itself, and `register-artifact`'s is "these bytes are this
    # digest, at an admitted revision".  Folding admission in would put a second
    # provenance-establishing event type behind that one command and make
    # `_apply_artifact` — which asserts nothing about cases today — a
    # case-opening handler for every artifact type that exists, `guide`,
    # `merged_review`, `session_note` and `legacy` included.  Registration is
    # also the one step no flow can skip, so admission would become unavoidable
    # exactly where it is sometimes wrong: `merge-reviews` registers a document
    # over observations whose cases already exist.  `references/lineage-v4.md`
    # `#### Reading the rows out of the registered document` carries the same
    # decision in the contract.
    derived_warnings: list[str] = []
    if args.artifact_file is None:
        # This is the explicit-list route.  Its default only normalizes a list
        # the caller actually supplied; treating an omitted key as `[]` made a
        # missing admission claim indistinguishable from an idempotent empty
        # one.  The artifact-file route below deliberately has no such
        # requirement because it derives its list from registered bytes.
        refusal = refuse_missing_request_keys(request, "findings")
        if refusal is not None:
            return refusal
        findings = request.get("findings", [])
        if "producer" in request:
            return emit_unread_request_key_refusal(
                ["FINDINGS_PRODUCER_REQUIRES_ARTIFACT_FILE:producer"]
            )
    else:
        if "findings" in request:
            return emit_unread_request_key_refusal(
                ["FINDINGS_LIST_CONFLICTS_WITH_ARTIFACT_FILE:findings"]
            )
        derived = findings_from_registered_document(
            args.root,
            args.artifact_file,
            artifact_id=request.get("artifact_id"),
            artifact_digest=request.get("artifact_digest"),
            producer=request.get("producer"),
        )
        if derived["status"] != "complete":
            emit({**derived, "appended": False})
            return EXIT_BY_STATUS[derived["status"]]
        findings = derived["findings"]
        derived_warnings = derived["warnings"]
        if not findings:
            # Short-circuited rather than passed down as `[]`, because `[]` is
            # the one input `ingest_findings` answers with
            # `FINDINGS_ALREADY_ADMITTED` — true for a re-admitted report and a
            # falsehood for a report that found nothing.
            emit(
                {
                    "status": "complete",
                    "reasons": [],
                    "warnings": derived_warnings,
                    "appended": False,
                    "case_mapping": [],
                }
            )
            return 0
    result = ingest_findings(
        args.root,
        project_id=request.get("project_id"),
        project_key=request.get("project_key"),
        artifact_id=request.get("artifact_id"),
        artifact_digest=request.get("artifact_digest"),
        run_id=request.get("run_id"),
        # The emptiness half is deliberately not copied from the proposal path.
        # An empty retained set is a truthful answer here — re-admitting a
        # report whose rows all have cases is the documented common case, and
        # `FINDINGS_ALREADY_ADMITTED` is correct for it.  What the whitelist
        # above removes is the other reading of the same `[]`: that the list
        # arrived under a name this handler does not look at.  That `ingress`
        # cannot yet tell "you sent nothing" from "everything you sent was
        # already there" is a separate defect in `lineage/ingress.py`, reported
        # rather than smuggled in here.  The derived route above answers that
        # question before it reaches this call, and only for itself: it knows
        # whether the document held rows, so it never sends `[]` down at all.
        findings=findings,
        expected_graph_heads=request.get("expected_graph_heads"),
        recorded_at=request.get("recorded_at"),
    )
    # A row the derivation could not admit is the operator's to know about
    # whatever the ingress then did, so it is carried through rather than
    # replaced by the ingress's own list.  `## Required preflight and postflight`
    # is explicit that suppressing a warning to present a clean result is the one
    # thing the contract cannot detect.
    emit({**result, "warnings": derived_warnings + list(result.get("warnings", []))})
    return EXIT_BY_STATUS[result["status"]]


# Every key `run_ingest_merged_review` reads, and nothing else.
#
# The two lists behave differently under a misspelling, which is why the
# inventory had to reproduce them separately rather than answer by analogy.
# `source_artifacts` fails closed on its own: `_prepare_merge_sources` refuses
# any list shorter than two with `MISSING_REF:source_artifacts`, because a merge
# of fewer than two sources is not a merge — measured `unavailable`, exit 12,
# nothing written.  `presentation_rows` does **not**: the coverage check
# compares the rows against the observations the sources carry, so two reviews
# that each found nothing make the expected set empty and zero rows satisfy it.
# Reproduced on a clean graph: rows renamed to `presentation_row` returned
# `status: complete`, `appended: true`, exit `0`, and a merge receipt with an
# empty presentation projection — a presentation-only merge carrying no
# presentation.
MERGED_REVIEW_REQUEST_KEYS = frozenset(
    {
        "artifact_id",
        "document_ref",
        "expected_graph_heads",
        "merge_run_id",
        "presentation_rows",
        "project_id",
        "project_key",
        "recorded_at",
        "source_artifacts",
        "source_available",
        "source_ref_set",
    }
)

# Same derivation as the findings map, with one deliberate omission: `findings`
# and `items` get **no** correction here.  This handler reads two lists, so a
# correction would have to pick one of them, and sending an operator to
# `presentation_rows` when they meant `source_artifacts` is a worse answer than
# naming the key they actually wrote.  Where the mapping is unambiguous — the
# frontier alias and the three sibling run identifiers — it is stated.
MERGED_REVIEW_REQUEST_KEY_CORRECTIONS = {
    "expect": "expected_graph_heads",
    "proposal_run_id": "merge_run_id",
    "review_run_id": "merge_run_id",
    "run_id": "merge_run_id",
}


def merged_review_request_key_reasons(request: dict[str, Any]) -> list[str]:
    """Name every request key `ingest-merged-review` would otherwise drop."""

    return unread_request_key_reasons(
        request,
        read_keys=MERGED_REVIEW_REQUEST_KEYS,
        corrections=MERGED_REVIEW_REQUEST_KEY_CORRECTIONS,
        unknown_reason="UNKNOWN_MERGED_REVIEW_REQUEST_KEY",
        misplaced_reason="MERGED_REVIEW_VALUE_UNDER_WRONG_KEY",
    )


def run_ingest_merged_review(args: argparse.Namespace) -> int:
    request = load_json(args.request)
    if not isinstance(request, dict):
        raise ValueError("INVALID_MERGED_REVIEW_INGRESS_REQUEST")
    # As on the findings path: `merge_review_preflight` already answers an empty
    # frontier with `MISSING_REF:expected_graph_heads`, so the whitelist is the
    # only check this entry point adds.
    unread_keys = merged_review_request_key_reasons(request)
    if unread_keys:
        return emit_unread_request_key_refusal(unread_keys)
    # A merge of two reviews with no observations may intentionally send empty
    # lists. It must still send those lists: silently inventing either one
    # turns an absent assertion into a presentation-only merge. The whitelist
    # runs first so a misspelled list key is reported by name.
    refusal = refuse_missing_request_keys(
        request, "source_artifacts", "presentation_rows", "source_available"
    )
    if refusal is not None:
        return refusal
    result = ingest_merged_review(
        args.root,
        artifact_file=args.artifact_file,
        project_id=request.get("project_id"),
        project_key=request.get("project_key"),
        merge_run_id=request.get("merge_run_id"),
        artifact_id=request.get("artifact_id"),
        document_ref=request.get("document_ref"),
        source_ref_set=request.get("source_ref_set"),
        # Both defaults preserve the downstream type only after the boundary
        # above establishes that the lists were sent. An explicit empty
        # `source_artifacts` still fails as not-a-merge; an explicit empty
        # `presentation_rows` remains valid when sources found nothing. The
        # whitelist removes the third reading — a list sent under a name this
        # handler does not read.
        source_artifacts=request.get("source_artifacts", []),
        presentation_rows=request.get("presentation_rows", []),
        expected_graph_heads=request.get("expected_graph_heads"),
        source_available=request.get("source_available", True),
        recorded_at=request.get("recorded_at"),
    )
    emit(result)
    return EXIT_BY_STATUS[result["status"]]


def run_impl_verify_batch(args: argparse.Namespace) -> int:
    request = load_json(args.request)
    required = {
        "run_event",
        "artifact_event",
        "observation_events",
        "verification_event",
    }
    if not isinstance(request, dict) or set(request) != required:
        raise ValueError("INVALID_VERIFICATION_BATCH_REQUEST")
    events = append_verification_batch(
        args.root,
        run_event=request["run_event"],
        artifact_event=request["artifact_event"],
        observation_events=request["observation_events"],
        verification_event=request["verification_event"],
        expected_heads=resolve_expected_heads(args),
        artifact_file=args.artifact_file,
    )
    emit({"status": "complete", "events": events})
    return 0


PROJECT_CASES_COMPACT_RECEIPT_SCHEMA = "lineage-project-cases-compact-receipt/v1"


@dataclass(frozen=True)
class _ProjectCasesCompactOutputAnchor:
    """One verified parent-to-child link kept live by directory descriptors."""

    parent_fd: int
    name: str
    device: int
    inode: int


@dataclass
class ProjectCasesCompactOutput:
    """An output name tied to the no-follow directory chain that owns it.

    The display path is deliberately retained for the receipt only.  All
    publication operations use ``parent_fd`` and ``name``; reopening the
    display path would turn a parent rename or symlink swap into a write route.
    """

    output: Path
    name: str
    parent_fd: int
    anchors: tuple[_ProjectCasesCompactOutputAnchor, ...]
    descriptors: list[int]

    def close(self) -> None:
        """Release every retained directory descriptor exactly once."""

        _close_project_cases_compact_output_descriptors(self.descriptors)


def _close_project_cases_compact_output_descriptors(descriptors: list[int]) -> None:
    """Release local directory capabilities without masking the real failure."""

    while descriptors:
        descriptor = descriptors.pop()
        with suppress(OSError):
            os.close(descriptor)


def require_new_project_cases_compact_output(
    name: str,
    *,
    dir_fd: int,
) -> None:
    """Refuse every pre-existing final target without following any pathname."""

    try:
        os.lstat(name, dir_fd=dir_fd)
    except FileNotFoundError:
        return
    except OSError as exc:
        raise ValueError("PROJECT_CASES_COMPACT_OUTPUT_INVALID") from exc
    raise ValueError(f"PROJECT_CASES_COMPACT_OUTPUT_ALREADY_EXISTS:{name}")


def project_cases_compact_output_path(root: Path | str, output: str) -> Path:
    """Resolve an external compact-projection target before any output write.

    The full projection can be large enough that callers need to keep it out of
    an agent context.  Letting that convenience path write inside the checkout
    would make a read command alter the tree it describes (and could place an
    arbitrary file beside the ledger), so the resolved destination must be
    outside the resolved root. Resolve first to reject a symlinked route back
    into the checkout, then use ``lstat`` on the caller's final path so an
    existing regular file or symlink is never followed or replaced.
    """

    try:
        supplied = Path(output).expanduser()
        if not supplied.is_absolute():
            raise ValueError("PROJECT_CASES_COMPACT_OUTPUT_MUST_BE_ABSOLUTE")
        # ``abspath`` normalizes only lexical ``.`` and ``..`` components; it
        # does not follow a parent.  The descriptor walk below is the only
        # route used to reach the final parent for publication.
        candidate = Path(os.path.abspath(supplied))
        supplied_root = Path(os.path.abspath(Path(root).expanduser()))
        resolved_root = supplied_root.resolve()
        _reject_untrusted_project_cases_compact_output_parent_symlink(candidate)
        resolved_candidate = candidate.resolve()
    except (OSError, RuntimeError) as exc:
        raise ValueError("PROJECT_CASES_COMPACT_OUTPUT_INVALID") from exc

    for root_path in (supplied_root, resolved_root):
        try:
            candidate.relative_to(root_path)
        except ValueError:
            pass
        else:
            raise ValueError("PROJECT_CASES_COMPACT_OUTPUT_MUST_BE_OUTSIDE_ROOT")
    try:
        resolved_candidate.relative_to(resolved_root)
    except ValueError:
        try:
            os.lstat(candidate)
        except FileNotFoundError:
            pass
        except OSError as exc:
            raise ValueError("PROJECT_CASES_COMPACT_OUTPUT_INVALID") from exc
        else:
            raise ValueError(
                f"PROJECT_CASES_COMPACT_OUTPUT_ALREADY_EXISTS:{candidate.name}"
            )
        return resolved_candidate
    raise ValueError("PROJECT_CASES_COMPACT_OUTPUT_MUST_BE_OUTSIDE_ROOT")


def _reject_untrusted_project_cases_compact_output_parent_symlink(
    candidate: Path,
) -> None:
    """Reject an existing symlink below the immutable filesystem root.

    macOS exposes the system-owned ``/tmp`` and ``/var`` aliases as first-level
    symlinks. Canonicalizing that one root-owned alias preserves ordinary
    absolute temporary paths; any symbolic component below it is caller- or
    workspace-controlled and is refused before the descriptor walk begins.
    """

    current = Path(candidate.anchor)
    for position, component in enumerate(candidate.parts[1:-1]):
        current /= component
        try:
            metadata = os.lstat(current)
        except FileNotFoundError:
            return
        except OSError as exc:
            raise ValueError("PROJECT_CASES_COMPACT_OUTPUT_INVALID") from exc
        if stat.S_ISLNK(metadata.st_mode) and position != 0:
            raise ValueError(f"PROJECT_CASES_COMPACT_OUTPUT_UNSAFE_PARENT:{component}")


def _project_cases_compact_output_directory_flags() -> int:
    """Return the primitives required for a no-follow directory walk.

    A compact projection is optional.  On a platform that cannot bind every
    parent lookup to a directory descriptor, refusing the optional mode is
    safer than quietly restoring a pathname race.
    """

    no_follow = getattr(os, "O_NOFOLLOW", 0)
    directory = getattr(os, "O_DIRECTORY", 0)
    if not no_follow or not directory:
        raise LedgerError("PROJECT_CASES_COMPACT_OUTPUT_SAFE_DESCRIPTORS_UNAVAILABLE")
    return os.O_RDONLY | no_follow | directory


def _open_or_create_project_cases_compact_output_directory(
    parent_fd: int,
    name: str,
    flags: int,
) -> int:
    """Open one child directory, creating it through the retained parent fd."""

    try:
        return os.open(name, flags, dir_fd=parent_fd)
    except FileNotFoundError:
        with suppress(FileExistsError):
            os.mkdir(name, mode=0o777, dir_fd=parent_fd)
        # A concurrent creator is fine only if the second no-follow open
        # proves that it made a real directory rather than a symlink.
        return os.open(name, flags, dir_fd=parent_fd)
    except OSError as exc:
        if exc.errno in (errno.ELOOP, errno.ENOTDIR):
            raise ValueError(
                f"PROJECT_CASES_COMPACT_OUTPUT_UNSAFE_PARENT:{name}"
            ) from exc
        raise


def _assert_project_cases_compact_output_directory_chain(
    output: ProjectCasesCompactOutput,
) -> None:
    """Fail closed if a retained parent link no longer names the same directory.

    Each check is relative to the already-open parent descriptor and uses
    ``follow_symlinks=False``.  It therefore validates a directory entry
    without reopening the caller-controlled absolute route.
    """

    for anchor in output.anchors:
        try:
            current = os.stat(
                anchor.name,
                dir_fd=anchor.parent_fd,
                follow_symlinks=False,
            )
        except OSError as exc:
            raise ValueError(
                f"PROJECT_CASES_COMPACT_OUTPUT_PARENT_CHANGED:{anchor.name}"
            ) from exc
        if (
            not stat.S_ISDIR(current.st_mode)
            or current.st_dev != anchor.device
            or current.st_ino != anchor.inode
        ):
            raise ValueError(
                f"PROJECT_CASES_COMPACT_OUTPUT_PARENT_CHANGED:{anchor.name}"
            )


def open_project_cases_compact_output(output: Path) -> ProjectCasesCompactOutput:
    """Bind a new output name to an entire no-follow external parent chain."""

    parts = output.parts
    if len(parts) < 2 or not output.name:
        raise ValueError("PROJECT_CASES_COMPACT_OUTPUT_INVALID")

    flags = _project_cases_compact_output_directory_flags()
    descriptors: list[int] = []
    try:
        # An absolute output always has an anchor.  Opening that anchor begins
        # the traversal from a trusted directory descriptor rather than from a
        # later-resolved parent pathname.
        current_fd = os.open(output.anchor, flags)
        descriptors.append(current_fd)
        anchors: list[_ProjectCasesCompactOutputAnchor] = []
        for component in parts[1:-1]:
            child_fd = _open_or_create_project_cases_compact_output_directory(
                current_fd,
                component,
                flags,
            )
            child_stat = os.fstat(child_fd)
            anchors.append(
                _ProjectCasesCompactOutputAnchor(
                    parent_fd=current_fd,
                    name=component,
                    device=child_stat.st_dev,
                    inode=child_stat.st_ino,
                )
            )
            descriptors.append(child_fd)
            current_fd = child_fd
        prepared = ProjectCasesCompactOutput(
            output=output,
            name=output.name,
            parent_fd=current_fd,
            anchors=tuple(anchors),
            descriptors=descriptors,
        )
        _assert_project_cases_compact_output_directory_chain(prepared)
        require_new_project_cases_compact_output(
            prepared.name, dir_fd=prepared.parent_fd
        )
        return prepared
    except (OSError, TypeError) as exc:
        _close_project_cases_compact_output_descriptors(descriptors)
        raise LedgerError(
            f"PROJECT_CASES_COMPACT_OUTPUT_UNWRITABLE:{output.name}"
        ) from exc
    except Exception:
        _close_project_cases_compact_output_descriptors(descriptors)
        raise


def _unlink_project_cases_compact_output_if_owned(
    parent_fd: int,
    name: str,
    *,
    device: int,
    inode: int,
) -> None:
    """Remove only a name that still denotes this command's own inode."""

    try:
        current = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
    except OSError:
        return
    if current.st_dev != device or current.st_ino != inode:
        return
    with suppress(OSError):
        os.unlink(name, dir_fd=parent_fd)


def write_new_project_cases_compact_output(
    output: ProjectCasesCompactOutput,
    projection_bytes: bytes,
) -> None:
    """Atomically publish one new full projection without replacing a target.

    ``os.replace`` is atomic but intentionally overwrites. The compact transport
    needs the opposite collision policy: write and fsync a private temporary
    inode, then atomically link that complete inode to a destination that must
    still not exist. A concurrent creator therefore wins safely and receives a
    structured collision instead of having its evidence replaced.
    """

    temporary_name = f".{output.name}.{os.getpid()}.{secrets.token_hex(16)}.tmp"
    temporary_identity: tuple[int, int] | None = None
    final_created = False
    try:
        # The chain check and final-name check are both descriptor-relative.
        # Repeating them immediately before the temporary create narrows a
        # concurrent swap to a clean refusal instead of a redirected write.
        _assert_project_cases_compact_output_directory_chain(output)
        require_new_project_cases_compact_output(output.name, dir_fd=output.parent_fd)
        descriptor = os.open(
            temporary_name,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0),
            0o644,
            dir_fd=output.parent_fd,
        )
        temporary_stat = os.fstat(descriptor)
        temporary_identity = (temporary_stat.st_dev, temporary_stat.st_ino)
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(projection_bytes)
            handle.flush()
            os.fsync(handle.fileno())
        try:
            # `link` does not replace an existing destination. The source is
            # the regular file just created with O_EXCL, so no symlink is ever
            # followed on either end of this publication step.
            _assert_project_cases_compact_output_directory_chain(output)
            os.link(
                temporary_name,
                output.name,
                src_dir_fd=output.parent_fd,
                dst_dir_fd=output.parent_fd,
                follow_symlinks=False,
            )
            final_created = True
        except FileExistsError as exc:
            raise ValueError(
                f"PROJECT_CASES_COMPACT_OUTPUT_ALREADY_EXISTS:{output.name}"
            ) from exc
        try:
            # Catch a deterministic parent swap that lands during publication;
            # remove the owned hard link through the retained descriptor before
            # returning the refusal.
            _assert_project_cases_compact_output_directory_chain(output)
            os.fsync(output.parent_fd)
        except Exception:
            if final_created and temporary_identity is not None:
                _unlink_project_cases_compact_output_if_owned(
                    output.parent_fd,
                    output.name,
                    device=temporary_identity[0],
                    inode=temporary_identity[1],
                )
            raise
    except OSError as exc:
        raise LedgerError(
            f"PROJECT_CASES_COMPACT_OUTPUT_UNWRITABLE:{output.name}"
        ) from exc
    finally:
        if temporary_identity is not None:
            _unlink_project_cases_compact_output_if_owned(
                output.parent_fd,
                temporary_name,
                device=temporary_identity[0],
                inode=temporary_identity[1],
            )


def project_cases_compact_receipt(
    result: dict[str, Any],
    *,
    requested_case_ids: list[str] | None,
    output: Path,
    projection_bytes: bytes,
) -> dict[str, Any]:
    """Return the bounded stdout receipt for one external full projection."""

    projected_cases = result.get("cases")
    return {
        "schema": PROJECT_CASES_COMPACT_RECEIPT_SCHEMA,
        "status": result["status"],
        "selection": {
            "mode": "all_cases" if requested_case_ids is None else "case_ids",
            "requested_case_count": len(requested_case_ids or []),
            "returned_case_count": (
                len(projected_cases) if isinstance(projected_cases, list) else 0
            ),
        },
        "projection_file": {
            "path": str(output),
            # Hash the exact canonical bytes before the atomic replacement.
            # Reading after the fact would make the receipt describe a later
            # external mutation rather than the projection this command wrote.
            "content_digest": "sha256:" + hashlib.sha256(projection_bytes).hexdigest(),
            "byte_count": len(projection_bytes),
        },
    }


def run_project_cases(args: argparse.Namespace) -> int:
    # Read-only: no writer lock, no append. `load_graph` is side-effect
    # free, so this is safe to run against a live ledger.
    if args.summary:
        # Both refusals are about what the answer would be mistaken for. The
        # census is whole-graph by definition, so a `--case-id` restriction has
        # no census to report; and `--compact-output` exists because the full
        # projection is too large for a bounded transport, which is the one
        # thing the census already is. Answering either combination would hand
        # back a document that reads like something it is not.
        if args.case_id is not None:
            raise ValueError("PROJECT_CASES_SUMMARY_REJECTS_CASE_ID")
        if args.compact_output is not None:
            raise ValueError("PROJECT_CASES_SUMMARY_REJECTS_COMPACT_OUTPUT")
        summary = summarize_cases(args.root)
        emit(summary)
        return EXIT_BY_STATUS[summary["status"]]
    output_path = (
        project_cases_compact_output_path(args.root, args.compact_output)
        if args.compact_output is not None
        else None
    )
    result = project_cases(args.root, args.case_id)
    if output_path is None:
        # This branch deliberately retains the original stdout bytes for every
        # caller that did not opt into the external transport.
        emit(result)
    else:
        projection_bytes = (
            json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
        ).encode("utf-8")
        output = open_project_cases_compact_output(output_path)
        try:
            write_new_project_cases_compact_output(
                output,
                projection_bytes,
            )
            emit(
                project_cases_compact_receipt(
                    result,
                    requested_case_ids=args.case_id,
                    output=output.output,
                    projection_bytes=projection_bytes,
                )
            )
        finally:
            output.close()
    return EXIT_BY_STATUS[result["status"]]


def run_active_planning_set(args: argparse.Namespace) -> int:
    # Like project-cases, this only replays and validates graph facts. The
    # detached companion is written by the calling review, never by this CLI.
    result = project_active_planning_set(args.root, load_json(args.request))
    emit(result)
    return EXIT_BY_STATUS[result["status"]]


def run_lint(args: argparse.Namespace) -> int:
    result = lint(args.root)
    emit(result)
    return EXIT_BY_STATUS[result["status"]]


# One handler per subcommand, keyed by the `dest="command"` value argparse
# produces. Deliberately unannotated: every value has the same
# `(argparse.Namespace) -> int` signature so the inferred type is exact, and
# importing `Callable` to say so would push `emit` off line 50, which
# `tests/test_lineage_v4_projection.py` cites by number.
SUBCOMMAND_HANDLERS = {
    "recover": run_recover,
    "append": run_append,
    "register-artifact": run_register_artifact,
    "ingest-review": run_ingest_review,
    "ingest-proposal": run_ingest_proposal,
    "ingest-findings": run_ingest_findings,
    "ingest-merged-review": run_ingest_merged_review,
    "impl-verify-batch": run_impl_verify_batch,
    "project-cases": run_project_cases,
    "active-planning-set": run_active_planning_set,
    "lint": run_lint,
    "gc": run_gc,
    "sidecar-remove-transaction": run_sidecar_remove_transaction,
    "sidecar-status": run_sidecar_status,
    "sidecar-migrate": run_sidecar_migrate,
    "sidecar-fetch": run_sidecar_fetch,
    "sidecar-push": run_sidecar_push,
    "prepare-pipeline-settlement": run_prepare_pipeline_settlement,
    "finalize-pipeline-artifact": run_finalize_pipeline_artifact,
    "finalize-pipeline-verification-batch": run_finalize_pipeline_verification_batch,
}


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        # `run_lint` is the default rather than a lookup failure because that is
        # what the `if`/`elif` chain this table replaced did: `lint` was the one
        # subcommand with no branch of its own, so anything unmatched fell
        # through to it. `required=True` on the subparser means only a
        # registered command can arrive here, so the default is unreachable
        # today — it is kept so the refactor changes no behaviour at all.
        return SUBCOMMAND_HANDLERS.get(args.command, run_lint)(args)
    except StaleGraphHead as exc:
        emit({"status": "stale", "reasons": [str(exc)], "warnings": []})
        return EXIT_BY_STATUS["stale"]
    except LedgerError as exc:
        emit({"status": "unavailable", "reasons": [str(exc)], "warnings": []})
        return EXIT_BY_STATUS["unavailable"]
    except GitHeadError as exc:
        emit({"status": exc.status, "reasons": [str(exc)], "warnings": []})
        return EXIT_BY_STATUS[exc.status]
    except (GraphError, DigestError, ValueError) as exc:
        emit({"status": "invalid", "reasons": [str(exc)], "warnings": []})
        return EXIT_BY_STATUS["invalid"]
    except OSError as exc:
        # Last, so no named family above can be shadowed — none of them is an
        # `OSError` subclass today, and this ordering keeps that true if one
        # ever becomes one.
        #
        # Without this clause the host filesystem is the one failure the status
        # contract does not cover: `run_gc` unlinks staging files outside a
        # `try`, and `lineage/model.py` creates the ledger's directories and
        # lock files the same way, so a read-only mount or a permission-denied
        # directory escaped as a traceback with **nothing on stdout** and exit
        # `1` — a code outside `EXIT_BY_STATUS` entirely, which every skill
        # reading these results keys off.
        # `emit` normally contains a broken pipe itself.  Keeping this local
        # suppression makes the error boundary durable if a caller replaces the
        # output seam (for example, a test harness or a future formatter).
        with suppress(BrokenPipeError):
            emit(
                {
                    "status": "unavailable",
                    "reasons": [host_io_reason(exc)],
                    "warnings": [],
                }
            )
        return EXIT_BY_STATUS["unavailable"]


if __name__ == "__main__":
    sys.exit(main())
