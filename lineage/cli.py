#!/usr/bin/env python3
"""Command-line entrypoint for the shared V4 resolver and linter."""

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

from .findings_table import (
    COLUMNS_UNREADABLE,
    FindingRow,
    finding_producer_key,
    parse_findings_table,
)
from .linter import FINDINGS_TABLE_ARTIFACT_TYPES, lint
from .model import (
    GraphError,
    LedgerError,
    StaleGraphHead,
    append_integration_event,
    append_lifecycle_event,
    append_verification_batch,
    append_verification_event,
    init_ledger,
    load_graph,
    recover_initialization,
    recover_verification_batch,
    register_finalized_artifact,
    verify_finalized_artifact,
    write_atomic_json,
)
from .projection import project_cases, summarize_cases
from .active_planning import project_active_planning_set
from .profile_instrumentation import increment, stage
from .resolver import resolve
from .snapshot import SnapshotError, create_snapshot, file_digest, verify_snapshot
from .ingress import (
    ingest_findings,
    ingest_merged_review,
    ingest_proposal,
    ingest_review,
    review_case_fingerprint,
)
from .legacy_bootstrap import (
    bootstrap_legacy_ledger,
    legacy_detached_verify_preflight,
    legacy_bootstrap_preflight,
    recover_legacy_bootstrap,
    verify_legacy_archive,
)


EXIT_BY_STATUS = {
    "complete": 0,
    "ambiguous": 10,
    "stale": 11,
    "unavailable": 12,
    "invalid": 13,
}


def load_json(path: str) -> Any:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"INVALID_JSON:{path}") from exc


def emit(value: Any) -> None:
    print(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2))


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

    This function is long — 22 ``add_parser`` calls and 64 ``add_argument``
    calls — and it stays long on purpose.  It is a flat declarative
    registration block: one ``return``, no ``if``, no loop, no comprehension,
    so its length is the size of the CLI surface rather than complexity that
    could be factored out.  Splitting it per subcommand would trade one
    greppable list for twenty-one indirections and introduce a failure this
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

    init = subparsers.add_parser(
        "init",
        help="recovery only: create project/repository root events outside any review ingest",
    )
    init.add_argument("--root", required=True)
    init.add_argument(
        "--confirm-standalone-init",
        action="store_true",
        help="required: a review's own ingest initializes the graph atomically; use ingest-review instead",
    )
    init.add_argument("--project-id", required=True)
    init.add_argument("--project-key", required=True)
    init.add_argument("--initiative-id")
    init.add_argument("--repo-id", required=True)
    init.add_argument("--repo-key", required=True)
    init.add_argument(
        "--initial-ref-set", required=True, help="JSON file with immutable ref_set"
    )

    recover_init = subparsers.add_parser(
        "recover-init", help="finish an interrupted initialization batch"
    )
    recover_init.add_argument("--root", required=True)

    recover_verification = subparsers.add_parser(
        "recover-verification-batch",
        help="finish only the exact pending verification run/artifact/observation batch",
    )
    recover_verification.add_argument("--root", required=True)
    recover_verification.add_argument(
        "--artifact-file",
        help="verification report bytes required when a pending batch exists",
    )

    snapshot = subparsers.add_parser(
        "snapshot", help="write a canonical dirty-worktree snapshot manifest"
    )
    snapshot.add_argument("--root", required=True)
    snapshot.add_argument("--repo-id", required=True)
    snapshot.add_argument("--repo-key", required=True)
    snapshot.add_argument("--component", required=True)
    snapshot.add_argument("--output", required=True)
    snapshot.add_argument(
        "--exclude",
        action="append",
        default=None,
        help="relative directory to exclude; repeatable",
    )

    verify_snapshot_parser = subparsers.add_parser(
        "verify-snapshot", help="verify a canonical snapshot manifest"
    )
    verify_snapshot_parser.add_argument("--root", required=True)
    verify_snapshot_parser.add_argument("--manifest", required=True)

    append = subparsers.add_parser(
        "append",
        help="append one ordinary lifecycle event under an exact CAS frontier",
    )
    append.add_argument("--root", required=True)
    append.add_argument(
        "--event", required=True, help="JSON event without parents/event_digest"
    )
    add_expected_heads_argument(append)

    integration_append = subparsers.add_parser(
        "record-integration",
        help="append an integration only after re-reading its receipt's raw bytes",
    )
    integration_append.add_argument("--root", required=True)
    integration_append.add_argument(
        "--event",
        required=True,
        help="integration_recorded JSON without parents/event_digest",
    )
    add_expected_heads_argument(integration_append)
    integration_append.add_argument(
        "--receipt-file",
        required=True,
        help="local integration_receipt bytes; re-hashed here, never persisted in the event",
    )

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

    artifact_verify = subparsers.add_parser(
        "verify-artifact", help="detect mutation of a registered artifact"
    )
    artifact_verify.add_argument("--root", required=True)
    artifact_verify.add_argument("--artifact-id", required=True)
    artifact_verify.add_argument("--artifact-file", required=True)

    ingress = subparsers.add_parser(
        "ingest-review", help="atomically ingest one finalized root or re-review source"
    )
    ingress.add_argument("--root", required=True)
    ingress.add_argument(
        "--snapshot", required=True, help="canonical snapshot manifest JSON"
    )
    ingress.add_argument(
        "--request",
        required=True,
        help="review ingress JSON: IDs, document_ref and findings",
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
        "--snapshot", required=True, help="canonical snapshot manifest JSON"
    )
    proposal_ingress.add_argument(
        "--request",
        required=True,
        help="proposal ingress JSON: IDs, document_ref, items and exact graph frontier",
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

    legacy_preflight = subparsers.add_parser(
        "legacy-bootstrap-preflight",
        help="read-only admission for archiving a recognized incompatible V4 ledger",
    )
    legacy_preflight.add_argument("--root", required=True)
    legacy_preflight.add_argument(
        "--snapshot", required=True, help="current canonical snapshot manifest JSON"
    )
    legacy_preflight.add_argument(
        "--request", required=True, help="fresh-root identity and legacy profile JSON"
    )

    legacy_bootstrap = subparsers.add_parser(
        "bootstrap-legacy-ledger",
        help="archive a recognized legacy V4 ledger and activate a fresh root",
    )
    legacy_bootstrap.add_argument("--root", required=True)
    legacy_bootstrap.add_argument(
        "--snapshot", required=True, help="current canonical snapshot manifest JSON"
    )
    legacy_bootstrap.add_argument(
        "--request",
        required=True,
        help="pinned legacy inventory and fresh-root identity JSON",
    )
    legacy_bootstrap.add_argument(
        "--confirm-fresh-root",
        action="store_true",
        help="required: old guide/attempt/proof authority will not continue",
    )

    recover_legacy = subparsers.add_parser(
        "recover-legacy-bootstrap",
        help="finish only the exact legacy cutover recorded in its recovery journal",
    )
    recover_legacy.add_argument("--root", required=True)

    verify_legacy = subparsers.add_parser(
        "verify-legacy-archive",
        help="verify archived legacy event bytes and the archive-only receipt",
    )
    verify_legacy.add_argument("--root", required=True)
    verify_legacy.add_argument("--archive-id", required=True)

    detached_verify = subparsers.add_parser(
        "legacy-detached-verify-preflight",
        help="read-only admission for a historical guide assessment after a verified fresh-root cutover",
    )
    detached_verify.add_argument("--root", required=True)
    detached_verify.add_argument(
        "--snapshot", required=True, help="current canonical snapshot manifest JSON"
    )
    detached_verify.add_argument(
        "--guide-file",
        required=True,
        help="explicit current guide path; must equal the archived git blob",
    )
    detached_verify.add_argument(
        "--archive-id",
        help="optional pinned archive; omit only when exactly one byte-proven archive guide matches",
    )

    verify_append = subparsers.add_parser(
        "impl-verify-record",
        help="append the verification-only closure event from impl-verify",
    )
    verify_append.add_argument("--root", required=True)
    verify_append.add_argument(
        "--event",
        required=True,
        help="verification_recorded JSON without parents/event_digest",
    )
    add_expected_heads_argument(verify_append)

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

    resolve_parser = subparsers.add_parser(
        "resolve", help="resolve one explicit flow request"
    )
    resolve_parser.add_argument("--root", required=True)
    resolve_parser.add_argument("--request", required=True)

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
    return result


def run_init(args: argparse.Namespace) -> int:
    if not args.confirm_standalone_init:
        raise ValueError("STANDALONE_INIT_REQUIRES_CONFIRMATION:use ingest-review")
    project_event, repo_event = init_ledger(
        args.root,
        project_id=args.project_id,
        project_key=args.project_key,
        initiative_id=args.initiative_id,
        repo_id=args.repo_id,
        repo_key=args.repo_key,
        initial_ref_set=load_json(args.initial_ref_set),
    )
    emit(
        {
            "status": "complete",
            "project_event": project_event,
            "repository_event": repo_event,
        }
    )
    return 0


def run_recover_init(args: argparse.Namespace) -> int:
    recovered = recover_initialization(args.root)
    emit(
        {"status": "complete", "recovered": recovered is not None, "events": recovered}
    )
    return 0


def run_recover_verification_batch(args: argparse.Namespace) -> int:
    recovered = recover_verification_batch(args.root, artifact_file=args.artifact_file)
    emit(
        {
            "status": "complete",
            "recovered": recovered is not None,
            "events": recovered,
        }
    )
    return 0


def run_snapshot(args: argparse.Namespace) -> int:
    manifest = create_snapshot(
        args.root,
        repo_id=args.repo_id,
        repo_key=args.repo_key,
        component=args.component,
        exclusions=args.exclude,
    )
    output = Path(args.output)
    write_atomic_json(
        output,
        manifest,
        error=f"SNAPSHOT_MANIFEST_UNWRITABLE:{output.name}",
        mode=0o644,
    )
    emit(
        {
            "status": "complete",
            "manifest": str(output),
            "snapshot_digest": manifest["snapshot_digest"],
            "ref_set": manifest["ref_set"],
        }
    )
    return 0


def run_verify_snapshot(args: argparse.Namespace) -> int:
    result = verify_snapshot(args.root, load_json(args.manifest))
    emit(result)
    return EXIT_BY_STATUS[result["status"]]


def run_append(args: argparse.Namespace) -> int:
    event = append_lifecycle_event(
        args.root, load_json(args.event), resolve_expected_heads(args)
    )
    emit({"status": "complete", "event": event})
    return 0


def run_record_integration(args: argparse.Namespace) -> int:
    event = append_integration_event(
        args.root,
        load_json(args.event),
        resolve_expected_heads(args),
        args.receipt_file,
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


def run_verify_artifact(args: argparse.Namespace) -> int:
    result = verify_finalized_artifact(args.root, args.artifact_id, args.artifact_file)
    emit(result)
    return EXIT_BY_STATUS[result["status"]]


def run_ingest_review(args: argparse.Namespace) -> int:
    request = load_json(args.request)
    if not isinstance(request, dict):
        raise ValueError("INVALID_REVIEW_INGRESS_REQUEST")
    # A frontier is something the caller states.  The preflight beside
    # this entry point already demands it explicitly, so an omitted
    # field is a missing assertion, never an implied empty graph.
    if "expected_graph_heads" not in request:
        emit(
            {
                "status": "unavailable",
                "reasons": ["MISSING_REF:expected_graph_heads"],
                "warnings": [],
                "appended": False,
            }
        )
        return EXIT_BY_STATUS["unavailable"]
    # After the frontier check, exactly as `run_ingest_proposal` orders it: a
    # caller who stated no frontier is answered about the frontier first.
    unread_keys = review_request_key_reasons(request)
    if unread_keys:
        return emit_unread_request_key_refusal(unread_keys)
    result = ingest_review(
        args.root,
        snapshot_manifest=load_json(args.snapshot),
        artifact_file=args.artifact_file,
        project_id=request.get("project_id"),
        project_key=request.get("project_key"),
        repo_id=request.get("repo_id"),
        repo_key=request.get("repo_key"),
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
        emit(
            {
                "status": "unavailable",
                "reasons": ["MISSING_REF:expected_graph_heads"],
                "warnings": [],
                "appended": False,
            }
        )
        return EXIT_BY_STATUS["unavailable"]
    unread_keys = proposal_request_key_reasons(request)
    if unread_keys:
        return emit_unread_request_key_refusal(unread_keys)
    result = ingest_proposal(
        args.root,
        snapshot_manifest=load_json(args.snapshot),
        artifact_file=args.artifact_file,
        project_id=request.get("project_id"),
        project_key=request.get("project_key"),
        repo_id=request.get("repo_id"),
        repo_key=request.get("repo_key"),
        proposal_run_id=request.get("proposal_run_id"),
        artifact_id=request.get("artifact_id"),
        document_ref=request.get("document_ref"),
        # The default is what *reaches* the refusal, not what hides it. An
        # absent `items` and an explicit `items: []` are the same operator
        # mistake — no item was named — and `ingest_proposal` answers both with
        # `PROPOSAL_HAS_NO_ITEMS`. Every key that could have carried the list
        # under another name was refused above, so this `[]` can no longer mean
        # "the list went somewhere this handler does not look".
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
        with stage("document.hash"):
            actual_digest = file_digest(artifact_file)
    except SnapshotError as exc:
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
        with stage("document.findings_parse"):
            text = Path(artifact_file).read_text(encoding="utf-8")
            increment("document.findings_bytes", len(text.encode("utf-8")))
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
    findings = request.get("findings", [])
    derived_warnings: list[str] = []
    if args.artifact_file is None:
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
    result = ingest_merged_review(
        args.root,
        artifact_file=args.artifact_file,
        project_id=request.get("project_id"),
        project_key=request.get("project_key"),
        merge_run_id=request.get("merge_run_id"),
        artifact_id=request.get("artifact_id"),
        document_ref=request.get("document_ref"),
        source_ref_set=request.get("source_ref_set"),
        # Both defaults stay, and for two different reasons that the
        # reproductions above settle.  An absent `source_artifacts` can never
        # reach `complete`, so its `[]` was never the exploitable half.  An
        # absent `presentation_rows` legitimately can, and must: a merge of
        # sources that found nothing has nothing to project, and refusing it
        # would break a path the coverage rule calls correct.  What the
        # whitelist removes from both is the third reading — that the list
        # arrived under a name this handler does not look at.
        source_artifacts=request.get("source_artifacts", []),
        presentation_rows=request.get("presentation_rows", []),
        expected_graph_heads=request.get("expected_graph_heads"),
        source_available=request.get("source_available", True),
        recorded_at=request.get("recorded_at"),
    )
    emit(result)
    return EXIT_BY_STATUS[result["status"]]


def run_legacy_bootstrap_preflight(args: argparse.Namespace) -> int:
    request = load_json(args.request)
    result = legacy_bootstrap_preflight(
        args.root,
        snapshot_manifest=load_json(args.snapshot),
        request=request,
    )
    emit(result)
    return EXIT_BY_STATUS[result["status"]]


def run_bootstrap_legacy_ledger(args: argparse.Namespace) -> int:
    request = load_json(args.request)
    result = bootstrap_legacy_ledger(
        args.root,
        snapshot_manifest=load_json(args.snapshot),
        request=request,
        confirmed_fresh_root=args.confirm_fresh_root,
    )
    emit(result)
    return EXIT_BY_STATUS[result["status"]]


def run_recover_legacy_bootstrap(args: argparse.Namespace) -> int:
    result = recover_legacy_bootstrap(args.root)
    emit(result)
    return EXIT_BY_STATUS[result["status"]]


def run_verify_legacy_archive(args: argparse.Namespace) -> int:
    result = verify_legacy_archive(args.root, args.archive_id)
    emit(result)
    return EXIT_BY_STATUS[result["status"]]


def run_legacy_detached_verify_preflight(args: argparse.Namespace) -> int:
    result = legacy_detached_verify_preflight(
        args.root,
        snapshot_manifest=load_json(args.snapshot),
        guide_file=args.guide_file,
        archive_id=args.archive_id,
    )
    emit(result)
    return EXIT_BY_STATUS[result["status"]]


def run_impl_verify_record(args: argparse.Namespace) -> int:
    event = append_verification_event(
        args.root, load_json(args.event), resolve_expected_heads(args)
    )
    emit({"status": "complete", "event": event})
    return 0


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


def run_resolve(args: argparse.Namespace) -> int:
    result = resolve(args.root, load_json(args.request))
    emit(result)
    return EXIT_BY_STATUS[result["status"]]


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
    "init": run_init,
    "recover-init": run_recover_init,
    "recover-verification-batch": run_recover_verification_batch,
    "snapshot": run_snapshot,
    "verify-snapshot": run_verify_snapshot,
    "append": run_append,
    "record-integration": run_record_integration,
    "register-artifact": run_register_artifact,
    "verify-artifact": run_verify_artifact,
    "ingest-review": run_ingest_review,
    "ingest-proposal": run_ingest_proposal,
    "ingest-findings": run_ingest_findings,
    "ingest-merged-review": run_ingest_merged_review,
    "legacy-bootstrap-preflight": run_legacy_bootstrap_preflight,
    "bootstrap-legacy-ledger": run_bootstrap_legacy_ledger,
    "recover-legacy-bootstrap": run_recover_legacy_bootstrap,
    "verify-legacy-archive": run_verify_legacy_archive,
    "legacy-detached-verify-preflight": run_legacy_detached_verify_preflight,
    "impl-verify-record": run_impl_verify_record,
    "impl-verify-batch": run_impl_verify_batch,
    "resolve": run_resolve,
    "project-cases": run_project_cases,
    "active-planning-set": run_active_planning_set,
    "lint": run_lint,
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
    except (GraphError, SnapshotError, ValueError) as exc:
        emit({"status": "invalid", "reasons": [str(exc)], "warnings": []})
        return EXIT_BY_STATUS["invalid"]


if __name__ == "__main__":
    sys.exit(main())
