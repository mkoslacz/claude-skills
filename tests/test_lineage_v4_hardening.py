"""Adversarial V4 invariants added after the first graph-contract pass."""

from __future__ import annotations

import ast
import contextlib
import hashlib
import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from collections.abc import Iterable
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from unittest import mock

from lineage import (
    GraphError,
    StaleGraphHead,
    ingest_findings,
    ingest_merged_review,
    ingest_proposal,
    ingest_review,
    load_graph,
)
from lineage.cli import main as cli_main
from lineage.digests import file_digest
from lineage.findings_table import (
    COLUMNS_UNREADABLE,
    FINGERPRINTED_COLUMNS,
    NO_FINDINGS_TABLE,
    PARSED,
    finding_producer_key,
    parse_findings_table,
    split_table_row,
)
from lineage.ingress import review_case_fingerprint
from lineage.linter import FINDINGS_TABLE_ARTIFACT_TYPES, lint
from lineage.model import (
    CASE_OPENING_ARTIFACT_TYPES,
    PROVENANCE_EVENT_WRITERS,
    RFC3339_PATTERN,
    append_event,
    append_lifecycle_event,
    append_verification_batch,
    events_path,
    graph_heads,
    init_ledger,
    register_finalized_artifact,
    utc_now,
    validate_document_ref,
    write_unchecked_event,
)
import lineage.cli as lineage_cli
import lineage.git_head as git_head
from lineage.git_head import (
    GitHeadError,
    current_git_ref_set,
    require_ref_set_matches_git,
)

from tests.lineage_test_support import LedgerHarness, digest, git_ref, ref_set


def run_cli(*argv: str) -> tuple[int, str]:
    """Invoke the shared launcher's entry point and capture its only output."""

    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        exit_code = cli_main(list(argv))
    return exit_code, captured.getvalue()


class LineageV4HardeningTests(unittest.TestCase):
    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    def event_count(self, h: LedgerHarness) -> int:
        directory = events_path(h.root)
        return len(list(directory.glob("*.json"))) if directory.is_dir() else 0

    def write_json(self, path: Path, value: Any) -> str:
        path.write_text(json.dumps(value), encoding="utf-8")
        return str(path)

    @staticmethod
    def references_symbol(path: Path, name: str) -> bool:
        """Report whether a module's *code* names a symbol.

        Parsed rather than grepped: a docstring that explains why a writer is
        internal must not count as reaching for it, and `_append_event` — the
        layer below — must not be mistaken for it either.
        """

        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ImportFrom | ast.Import):
                named = {alias.name.rsplit(".", 1)[-1] for alias in node.names}
            elif isinstance(node, ast.Name):
                named = {node.id}
            elif isinstance(node, ast.Attribute):
                named = {node.attr}
            else:
                continue
            if name in named:
                return True
        return False

    def unchecked_at(
        self,
        h: LedgerHarness,
        event_id: str,
        payload: dict[str, Any],
        *,
        parents: Iterable[str],
        recorded_at: datetime,
    ) -> dict[str, Any]:
        """Write one event file at a chosen instant, past the CAS writer.

        This is how the inversions on the real ledger arrived — hand-authored
        event files carrying a timestamp the writer never generated — so it is
        also how a test has to reproduce them.
        """

        raw = h.raw_event(event_id, "case_opened", payload)
        raw["parents"] = list(parents)
        raw["recorded_at"] = recorded_at.isoformat().replace("+00:00", "Z")
        return write_unchecked_event(h.root, raw)

    def movement_payload(
        self,
        *,
        expected_refs: list[dict[str, str]],
        result_refs: list[dict[str, str]],
        attempt_ids: list[str] | None = None,
        attempt_source_ref_sets: list[dict[str, Any]] | None = None,
        case_ids: list[str] | None = None,
    ) -> dict[str, Any]:
        """The out-of-pipeline movement record, as the lean contract writes it.

        The receipt-proof triplet died with the manifest era:
        `integration_recorded` is an ordinary lifecycle record now, validated
        entirely against events the graph already admitted.
        """

        return {
            "operation": "manual_hotfix",
            "expected_head_set": expected_refs,
            "result_ref_set": result_refs,
            "attempt_ids": attempt_ids or [],
            "attempt_source_ref_sets": attempt_source_ref_sets or [],
            "case_ids": case_ids or [],
            "reason": "movement, not repair: code arrived outside the pipeline",
        }

    def test_parallel_semantic_branches_are_order_independent_and_need_explicit_resolution(
        self,
    ) -> None:
        h = self.harness()
        shared = "case-parallel-shared"
        canonical = "case-parallel-canonical"
        h.open_case(shared)
        h.open_case(canonical)
        guide = h.guide("guide-parallel-semantic", h.base_refs, case_ids=[shared])
        common_parent = h.heads
        duplicate_branch = h.unchecked(
            "evt-aaa-duplicate-branch",
            "case_related",
            {
                "relation": "duplicate_of",
                "source_case_id": shared,
                "target_case_ids": [canonical],
            },
            parents=common_parent,
        )
        attempt_branch = h.unchecked(
            "evt-zzz-attempt-branch",
            "attempt_started",
            {
                "attempt_id": "attempt-parallel-semantic",
                "guide_artifact_id": guide,
                "case_ids": [shared],
                "hypothesis_id": "hypothesis-parallel-semantic",
                "hypothesis_digest": digest("hypothesis-parallel-semantic"),
                "root_cause_digest": digest("root-cause-parallel-semantic"),
                "base_ref_set": h.base_refs,
                "head_ref_set": h.base_refs,
                "expected_head_set": h.base_refs,
            },
            parents=common_parent,
            scope=h.scope(h.base_refs),
        )
        self.assertEqual("ambiguous", lint(h.root)["status"])

        h.append(
            "evt-reconcile-semantic-branches",
            "reconciliation_recorded",
            {
                "parallel_head_sets": [h.base_refs, h.base_refs],
                "result_ref_set": h.base_refs,
                "reason": "owner chose the active case interpretation after worktree conflict",
                "case_resolutions": [
                    {
                        "case_id": shared,
                        "states": {"outcome": "open", "work_state": "in_progress"},
                    }
                ],
            },
            expected_heads=[duplicate_branch["event_id"], attempt_branch["event_id"]],
            scope=h.scope(h.base_refs),
        )
        self.assertEqual("complete", lint(h.root)["status"])
        reconciled = h.graph.cases[shared]
        self.assertEqual("open", reconciled["outcome"])
        self.assertEqual("in_progress", reconciled["work_state"])

    def test_reconciliation_cannot_manufacture_a_terminal_case_state(self) -> None:
        h = self.harness()
        shared = "case-reconcile-guard-shared"
        canonical = "case-reconcile-guard-canonical"
        h.open_case(shared)
        h.open_case(canonical)
        guide = h.guide("guide-reconcile-guard", h.base_refs, case_ids=[shared])
        common_parent = h.heads
        duplicate_branch = h.unchecked(
            "evt-reconcile-guard-duplicate",
            "case_related",
            {
                "relation": "duplicate_of",
                "source_case_id": shared,
                "target_case_ids": [canonical],
            },
            parents=common_parent,
        )
        attempt_branch = h.unchecked(
            "evt-reconcile-guard-attempt",
            "attempt_started",
            {
                "attempt_id": "attempt-reconcile-guard",
                "guide_artifact_id": guide,
                "case_ids": [shared],
                "hypothesis_id": "hypothesis-reconcile-guard",
                "hypothesis_digest": digest("hypothesis-reconcile-guard"),
                "root_cause_digest": digest("root-cause-reconcile-guard"),
                "base_ref_set": h.base_refs,
                "head_ref_set": h.base_refs,
                "expected_head_set": h.base_refs,
            },
            parents=common_parent,
            scope=h.scope(h.base_refs),
        )
        h.append(
            "evt-reconcile-guard-invalid-selection",
            "reconciliation_recorded",
            {
                "parallel_head_sets": [h.base_refs, h.base_refs],
                "result_ref_set": h.base_refs,
                "reason": "a reconciliation cannot invent verification evidence",
                "case_resolutions": [
                    {
                        "case_id": shared,
                        "states": {
                            "outcome": "verified_resolved",
                            "work_state": "implemented",
                        },
                    }
                ],
            },
            expected_heads=[duplicate_branch["event_id"], attempt_branch["event_id"]],
            scope=h.scope(h.base_refs),
        )
        self.assertEqual("ambiguous", lint(h.root)["status"])
        self.assertNotEqual("verified_resolved", h.graph.cases[shared]["outcome"])

    def test_verification_needs_matching_observations_to_close_a_case(self) -> None:
        """The batch writer refuses a closure its own observations do not back.

        The two-phase route died in the lean cutover, so both refusals now live
        on `append_verification_batch`: a batch with no observation at all is
        refused at the batch shape, and one whose observation contradicts the
        claimed case result is refused by the coverage rule — and neither leaves
        a single event behind, because the batch is atomic.
        """

        h = self.harness()
        case_id = "case-observation-proof"
        h.open_case(case_id)
        guide = h.guide("guide-observation-proof", h.base_refs, case_ids=[case_id])
        h.start_attempt("attempt-observation-proof", guide, [case_id], h.base_refs)
        h.progress_attempt("attempt-observation-proof", h.base_refs)
        report = h.root / "verify-observation-proof.md"
        report.write_text("# verification\n\nNone.\n", encoding="utf-8")
        repo_key = h.graph.repositories[h.primary_repo_id]["repo_key"]
        run_event = h.raw_event(
            "evt-run-verify-observation-proof",
            "run_recorded",
            {
                "run_id": "run-verify-observation-proof",
                "run_type": "verification",
                "ref_set": h.base_refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
            scope=h.scope(h.base_refs),
        )
        artifact_event = h.raw_event(
            "evt-artifact-verify-observation-proof",
            "artifact_registered",
            {
                "artifact_id": "artifact-verify-observation-proof",
                "artifact_type": "verification_report",
                "document_ref": (
                    f"repo:{repo_key}@{h.base_refs[0]['head']}"
                    ":docs/verify-observation-proof.md"
                ),
                "content_digest": file_digest(report),
                "ref_set": h.base_refs,
                "run_id": "run-verify-observation-proof",
                "based_on": [],
            },
            scope=h.scope(h.base_refs),
        )
        verification_event = h.raw_event(
            "evt-verify-observation-proof",
            "verification_recorded",
            {
                "verify_artifact_id": "artifact-verify-observation-proof",
                "verification_run_id": "run-verify-observation-proof",
                "guide_artifact_id": guide,
                "attempt_ids": ["attempt-observation-proof"],
                "verified_ref_set": h.base_refs,
                "outcome": "passed",
                "case_results": [{"case_id": case_id, "result": "resolved"}],
            },
            scope=h.scope(h.base_refs),
        )
        before = self.event_count(h)

        with self.assertRaisesRegex(
            GraphError, "VERIFICATION_BATCH_OBSERVATIONS_REQUIRED"
        ):
            append_verification_batch(
                h.root,
                run_event=run_event,
                artifact_event=artifact_event,
                observation_events=[],
                verification_event=verification_event,
                expected_heads=h.heads,
                artifact_file=report,
            )

        contradicting_observation = h.raw_event(
            "evt-observation-verify-observation-proof",
            "observation_recorded",
            {
                "observation_id": "observation-verify-observation-proof",
                "artifact_id": "artifact-verify-observation-proof",
                "run_id": "run-verify-observation-proof",
                "case_id": case_id,
                # `resolved` needs `not_observed`; a `persists` observation says
                # the report saw the defect still there.
                "status": "persists",
                "ref_set": h.base_refs,
            },
            scope=h.scope(h.base_refs),
        )
        with self.assertRaisesRegex(GraphError, "VERIFY_OBSERVATION_COVERAGE_MISMATCH"):
            append_verification_batch(
                h.root,
                run_event=run_event,
                artifact_event=artifact_event,
                observation_events=[contradicting_observation],
                verification_event=verification_event,
                expected_heads=h.heads,
                artifact_file=report,
            )

        self.assertEqual(before, self.event_count(h))
        self.assertNotEqual("verified_resolved", h.graph.cases[case_id]["outcome"])

    def test_guide_scope_and_stale_historical_observations_cannot_restart_a_case(
        self,
    ) -> None:
        h = self.harness()
        case_a = "case-guide-a"
        case_b = "case-guide-b"
        h.open_case(case_a)
        h.open_case(case_b)
        _, source = h.observe("guide-scope-source", case_a, h.base_refs, "open")
        guide = h.guide("guide-scope", h.base_refs, inputs=[source], case_ids=[case_a])
        with self.assertRaisesRegex(GraphError, "ATTEMPT_GUIDE_CASE_SCOPE_MISMATCH"):
            h.start_attempt("attempt-wrong-guide-scope", guide, [case_b], h.base_refs)

        h.start_attempt("attempt-guide-a", guide, [case_a], h.base_refs)
        refs_b = ref_set(h.primary_repo_id, h.primary_component, "guide-scope-fixed")
        h.progress_attempt("attempt-guide-a", refs_b)
        h.integrate(
            "merge-guide-a",
            operation="merge",
            expected_refs=h.base_refs,
            result_refs=refs_b,
            attempt_ids=["attempt-guide-a"],
        )
        h.verify(
            "verify-guide-a",
            guide_artifact_id=guide,
            attempt_ids=["attempt-guide-a"],
            refs=refs_b,
            outcome="passed",
            case_results=[{"case_id": case_a, "result": "resolved"}],
        )
        old_run, old_artifact = h.run_and_artifact(
            "historical-review-a",
            run_type="review",
            artifact_type="review",
            refs=h.base_refs,
        )
        with self.assertRaises(StaleGraphHead):
            h.append(
                "evt-historical-observation-a",
                "observation_recorded",
                {
                    "observation_id": "observation-historical-a",
                    "artifact_id": old_artifact,
                    "run_id": old_run,
                    "case_id": case_a,
                    "status": "persists",
                    "ref_set": h.base_refs,
                },
                scope=h.scope(h.base_refs),
            )
        self.assertEqual("verified_resolved", h.graph.cases[case_a]["outcome"])

    def test_release_and_locator_boundaries_fail_closed(self) -> None:
        h = self.harness()
        case_id = "case-release-boundary"
        h.open_case(case_id)
        with self.assertRaisesRegex(
            GraphError, "LIVE_VERIFICATION_REQUIRES_DEPLOYMENT"
        ):
            h.append(
                "evt-live-before-deploy",
                "release_recorded",
                {
                    "release_state": "live-verified",
                    "ref_set": h.base_refs,
                    "case_ids": [case_id],
                    "live_evidence": "must not be accepted before deployment",
                },
                scope=h.scope(h.base_refs),
            )
        for locator in [
            "Artifact://docs/audits/opaque",
            "repo:/Users/alice/app@git:" + "a" * 40 + ":docs/report.md",
            "repo:github.com/acme/app@git:" + "a" * 40 + ":/Users/alice/report.md",
            "repo:github.com/acme/app@git:" + "a" * 40 + ":./docs/report.md",
        ]:
            with self.assertRaises(GraphError):
                validate_document_ref(locator, "test.document_ref")

    # ------------------------------------------------------------------
    # IMPL-6 — the generic writer emits ordinary lifecycle records only
    # ------------------------------------------------------------------

    def test_the_refused_set_is_exactly_the_provenance_establishing_event_types(
        self,
    ) -> None:
        """Pin the allowlist itself, so neither adding nor dropping a type is silent."""

        self.assertEqual(
            {
                "project_registered",
                "repository_registered",
                "artifact_registered",
                "review_ingested",
                "review_merged",
                # `attempt_started` and `integration_recorded` left this set in
                # the lean cutover: the guide-bound attempt header and the
                # integration receipt were the outside things their writers
                # checked, and both died with the manifest era.
                "verification_recorded",
                # Opening a case makes a finding in an outside document
                # authoritative inside the graph, and projection cannot check
                # that the artifact it names still carries that digest.
                "findings_observed",
                # A correction changes only a document locator, but it imports
                # a new raw-byte claim that projection cannot verify itself.
                "artifact_bindings_corrected",
            },
            set(PROVENANCE_EVENT_WRITERS),
        )

    def test_generic_append_refuses_every_provenance_event_and_names_its_writer(
        self,
    ) -> None:
        h = self.harness()
        before = self.event_count(h)
        for event_type, command in sorted(PROVENANCE_EVENT_WRITERS.items()):
            with self.subTest(event_type=event_type):
                expected = (
                    "VERIFICATION_EVENT_REQUIRES_IMPL_VERIFY_WRITER"
                    if event_type == "verification_recorded"
                    else f"PROVENANCE_EVENT_REQUIRES_DEDICATED_WRITER:{event_type}:{command}"
                )
                with self.assertRaises(GraphError) as raised:
                    append_lifecycle_event(
                        h.root,
                        h.raw_event(f"evt-refused-{event_type}", event_type, {}),
                        h.heads,
                    )
                self.assertIn(expected, str(raised.exception))
        self.assertEqual(before, self.event_count(h))

    def test_ordinary_lifecycle_events_still_reach_the_generic_writer(self) -> None:
        h = self.harness()
        case_id = "case-ordinary-lifecycle"
        append_lifecycle_event(
            h.root,
            h.raw_event(
                "evt-case-ordinary-lifecycle",
                "case_opened",
                {
                    "case_id": case_id,
                    "fingerprint": digest(f"fingerprint:{case_id}"),
                    "title": case_id,
                    "history_incomplete": False,
                },
            ),
            h.heads,
        )
        append_lifecycle_event(
            h.root,
            h.raw_event(
                "evt-run-ordinary-lifecycle",
                "run_recorded",
                {
                    "run_id": "run-ordinary-lifecycle",
                    "run_type": "integration",
                    "ref_set": h.base_refs,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
                scope=h.scope(h.base_refs),
            ),
            h.heads,
        )
        graph = h.graph
        self.assertIn(case_id, graph.cases)
        self.assertIn("run-ordinary-lifecycle", graph.runs)
        self.assertEqual("complete", lint(h.root)["status"])

    def test_out_of_pipeline_movement_route_still_runs_through_the_cli(self) -> None:
        """The documented movement route, executed as the lean contract writes it.

        Both steps are ordinary lifecycle appends now — the run record and the
        movement record go through the one generic `append` subcommand, and no
        receipt is registered anywhere on the way.
        """

        h = self.harness()
        case_id = "case-movement-untouched"
        h.open_case(case_id)
        moved = ref_set(h.primary_repo_id, h.primary_component, "moved-through-cli")

        run_event = self.write_json(
            h.root / "movement-run.json",
            h.raw_event(
                "evt-run-movement-cli",
                "run_recorded",
                {
                    "run_id": "run-movement-cli",
                    "run_type": "integration",
                    "ref_set": moved,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
                scope=h.scope(moved),
            ),
        )
        exit_code, _ = run_cli(
            "append",
            "--root",
            str(h.root),
            "--event",
            run_event,
            "--expect",
            ",".join(h.heads),
        )
        self.assertEqual(0, exit_code)

        integration_event = self.write_json(
            h.root / "movement-integration.json",
            h.raw_event(
                "evt-integration-movement-cli",
                "integration_recorded",
                {
                    "operation": "manual_hotfix",
                    "expected_head_set": h.base_refs,
                    "result_ref_set": moved,
                    "attempt_ids": [],
                    "attempt_source_ref_sets": [],
                    "case_ids": [],
                    "reason": "movement, not repair: the tree advanced outside start-impl",
                },
                scope=h.scope(moved),
            ),
        )
        exit_code, output = run_cli(
            "append",
            "--root",
            str(h.root),
            "--event",
            integration_event,
            "--expect",
            ",".join(h.heads),
        )
        self.assertEqual(0, exit_code)
        self.assertIn('"status": "complete"', output)

        graph = h.graph
        self.assertEqual(
            moved[0]["head"],
            graph.current_refs[(h.primary_repo_id, h.primary_component)]["head"],
        )
        self.assertEqual({}, dict(graph.attempts))
        self.assertEqual("open", graph.cases[case_id]["outcome"])
        self.assertEqual("complete", lint(h.root)["status"])

    # ------------------------------------------------------------------
    # IMPL-7 — an attemptless movement record may name no case
    # ------------------------------------------------------------------

    def test_attemptless_movement_may_name_no_case_while_a_repair_still_must(
        self,
    ) -> None:
        h = self.harness()
        case_id = "case-attemptless-movement"
        h.open_case(case_id)
        moved = ref_set(h.primary_repo_id, h.primary_component, "attemptless-movement")
        append_lifecycle_event(
            h.root,
            h.raw_event(
                "evt-integration-attemptless",
                "integration_recorded",
                self.movement_payload(expected_refs=h.base_refs, result_refs=moved),
                scope=h.scope(moved),
            ),
            h.heads,
        )
        graph = h.graph
        self.assertEqual(
            moved[0]["head"],
            graph.current_refs[(h.primary_repo_id, h.primary_component)]["head"],
        )
        self.assertEqual("open", graph.cases[case_id]["outcome"])
        # Naming no case is the point: the movement touched no case state at
        # all, so the case is still exactly as `case_opened` left it.
        self.assertEqual("unmerged", graph.cases[case_id]["integration_state"])
        self.assertEqual("complete", lint(h.root)["status"])

        guide = h.guide("guide-attemptless-movement", moved, case_ids=[case_id])
        h.start_attempt("attempt-attemptless-movement", guide, [case_id], moved)
        repaired = ref_set(
            h.primary_repo_id, h.primary_component, "attemptless-movement-repaired"
        )
        h.progress_attempt("attempt-attemptless-movement", repaired)
        attempt = h.graph.attempts["attempt-attemptless-movement"]
        with self.assertRaisesRegex(GraphError, "MISSING_REF:integration.case_ids"):
            append_lifecycle_event(
                h.root,
                h.raw_event(
                    "evt-integration-repair-without-cases",
                    "integration_recorded",
                    self.movement_payload(
                        expected_refs=moved,
                        result_refs=repaired,
                        attempt_ids=["attempt-attemptless-movement"],
                        attempt_source_ref_sets=[
                            {
                                "attempt_id": "attempt-attemptless-movement",
                                "result_ref_set": attempt["result_ref_set"],
                                "progress_evidence_digest": attempt["progress_history"][
                                    -1
                                ]["evidence_digest"],
                            }
                        ],
                    ),
                    scope=h.scope(repaired),
                ),
                h.heads,
            )

    def test_an_attemptless_movement_that_names_a_case_is_still_valid(self) -> None:
        """The rule relaxes; it does not retro-invalidate a record written under the old one."""

        h = self.harness()
        case_id = "case-named-by-old-rule"
        h.open_case(case_id)
        moved = ref_set(h.primary_repo_id, h.primary_component, "old-rule-movement")
        append_lifecycle_event(
            h.root,
            h.raw_event(
                "evt-integration-old-rule",
                "integration_recorded",
                self.movement_payload(
                    expected_refs=h.base_refs,
                    result_refs=moved,
                    case_ids=[case_id],
                ),
                scope=h.scope(moved),
            ),
            h.heads,
        )
        self.assertEqual("manual-hotfix", h.graph.cases[case_id]["integration_state"])
        self.assertEqual("open", h.graph.cases[case_id]["outcome"])
        self.assertEqual("complete", lint(h.root)["status"])

    # ------------------------------------------------------------------
    # IMPL-8 — the CLI answers in statuses, never in tracebacks
    # ------------------------------------------------------------------

    def test_the_cli_never_invents_a_graph_frontier_the_caller_did_not_state(
        self,
    ) -> None:
        h = self.harness()
        before = self.event_count(h)
        report = h.root / "review.md"
        report.write_text("# review\n", encoding="utf-8")
        request = self.write_json(
            h.root / "ingress.json",
            {
                "project_id": h.project["project_id"],
                "project_key": h.project["project_key"],
                "repo_id": h.primary_repo_id,
                "repo_key": "github.com/acme/web",
                "component": h.primary_component,
                "review_run_id": "run-frontier-probe",
                "artifact_id": "artifact-frontier-probe",
                "document_ref": f"repo:acme/review-lineage@{git_ref('frontier-probe')}:docs/review.md",
                "findings": [],
            },
        )
        exit_code, output = run_cli(
            "ingest-review",
            "--root",
            str(h.root),
            "--request",
            request,
            "--artifact-file",
            str(report),
        )
        self.assertEqual(12, exit_code)
        self.assertIn("MISSING_REF:expected_graph_heads", output)
        self.assertIn('"appended": false', output)
        self.assertEqual(before, self.event_count(h))

    def test_the_package_exports_one_append_writer_and_no_module_reaches_past_it(
        self,
    ) -> None:
        """Assert the boundary, not merely the export list.

        Dropping a name from `__all__` does not remove the attribute, so the
        load-bearing half of this test is the containment below: the set of
        modules under `lineage/` that touch the unguarded writer must be a
        *subset* of the two named here.  Containment, never equality against a
        count — a new module reaching for it fails, and dropping one of these
        two callers legitimately does not.
        """

        import lineage

        self.assertIn("append_lifecycle_event", lineage.__all__)
        self.assertNotIn("append_event", lineage.__all__)
        self.assertFalse(hasattr(lineage, "append_event"))

        package = Path(lineage.__file__ or "").parent
        reaching_past_the_boundary = {
            path.name
            for path in sorted(package.glob("*.py"))
            if self.references_symbol(path, "append_event")
        }
        self.assertLessEqual(
            reaching_past_the_boundary,
            {
                # Defines it, and every dedicated writer below it delegates.
                "model.py",
                # The dedicated writer for `review_ingested`, `findings_observed`
                # and `review_merged` — each runs its own admission check first.
                "ingress.py",
            },
        )

    def test_an_append_stamped_before_its_parent_is_refused_and_equality_is_accepted(
        self,
    ) -> None:
        """`recorded_at` may not contradict the chain the event descends from.

        Reading a ledger in timestamp order reconstructs a false history when it
        can, which is how the three inversions already recorded were found.  The
        refusal is strict: two events of the same second are ordinary, and
        equality is also the remedy available to a writer whose *parent* carries
        the wrong clock.
        """

        h = self.harness()
        parent = h.graph.events[h.heads[0]]
        parent_instant = datetime.fromisoformat(parent["recorded_at"])

        def case_event(suffix: str, recorded_at: datetime) -> dict[str, Any]:
            raw = h.raw_event(
                f"evt-case-clock-{suffix}",
                "case_opened",
                {
                    "case_id": f"case-clock-{suffix}",
                    "fingerprint": digest(f"clock:{suffix}"),
                    "title": f"clock {suffix}",
                    "history_incomplete": False,
                },
            )
            raw["recorded_at"] = recorded_at.isoformat().replace("+00:00", "Z")
            return raw

        before = self.event_count(h)
        with self.assertRaises(GraphError) as raised:
            append_lifecycle_event(
                h.root,
                case_event("earlier", parent_instant - timedelta(seconds=1)),
                h.heads,
            )
        self.assertIn("RECORDED_AT_PRECEDES_PARENT", str(raised.exception))
        # The operator cannot act on a refusal that does not name the parent it
        # lost to, so the offending pair is part of the reason string.
        self.assertIn(parent["event_id"], str(raised.exception))
        self.assertIn(parent["recorded_at"], str(raised.exception))
        self.assertEqual(before, self.event_count(h))

        append_lifecycle_event(h.root, case_event("equal", parent_instant), h.heads)
        append_lifecycle_event(
            h.root, case_event("later", parent_instant + timedelta(seconds=1)), h.heads
        )
        self.assertEqual(before + 2, self.event_count(h))
        self.assertEqual("complete", lint(h.root)["status"])

    def test_the_latest_of_several_parents_decides_the_clock_refusal(self) -> None:
        """A reconciliation has two parents; the maximum is what binds."""

        h = self.harness()
        common_parent = h.heads
        # Two worktrees recorded a case each; their clocks are ten seconds
        # apart, so "later than one parent, earlier than the other" is a state
        # the ledger can genuinely be in.
        early_instant = datetime.fromisoformat(
            h.graph.events[h.heads[0]]["recorded_at"]
        ) + timedelta(seconds=10)
        late_instant = early_instant + timedelta(seconds=10)
        early = self.unchecked_at(
            h,
            "evt-clock-branch-early",
            {
                "case_id": "case-clock-branch-early",
                "fingerprint": digest("clock:branch:early"),
                "title": "early branch",
                "history_incomplete": False,
            },
            parents=common_parent,
            recorded_at=early_instant,
        )
        late = self.unchecked_at(
            h,
            "evt-clock-branch-late",
            {
                "case_id": "case-clock-branch-late",
                "fingerprint": digest("clock:branch:late"),
                "title": "late branch",
                "history_incomplete": False,
            },
            parents=common_parent,
            recorded_at=late_instant,
        )

        def reconciliation(recorded_at: datetime) -> dict[str, Any]:
            raw = h.raw_event(
                "evt-clock-reconcile",
                "reconciliation_recorded",
                {
                    "parallel_head_sets": [h.base_refs, h.base_refs],
                    "result_ref_set": h.base_refs,
                    "reason": "two worktrees recorded a case before the clocks agreed",
                    "case_resolutions": [],
                },
                scope=h.scope(h.base_refs),
            )
            raw["recorded_at"] = recorded_at.isoformat().replace("+00:00", "Z")
            return raw

        heads = [early["event_id"], late["event_id"]]
        with self.assertRaises(GraphError) as raised:
            append_lifecycle_event(
                h.root, reconciliation(early_instant + timedelta(seconds=5)), heads
            )
        self.assertIn(late["event_id"], str(raised.exception))
        self.assertNotIn(early["event_id"], str(raised.exception))

        append_lifecycle_event(h.root, reconciliation(late_instant), heads)
        self.assertEqual("complete", lint(h.root)["status"])

    def test_a_parent_child_inversion_already_recorded_still_projects(self) -> None:
        """The clock check is write-time only, and provably so.

        Three inversions exist on this toolkit's own ledger.  A check in
        `validate_envelope`, `build_graph`, `load_graph` or any projection
        handler would make that graph invalid and every historical event
        unreplayable, so an inversion on disk must still materialize.
        """

        h = self.harness()
        parent = h.graph.events[h.heads[0]]
        self.unchecked_at(
            h,
            "evt-inverted-child",
            {
                "case_id": "case-inverted-child",
                "fingerprint": digest("clock:inverted"),
                "title": "child stamped before its parent",
                "history_incomplete": False,
            },
            parents=h.heads,
            recorded_at=datetime.fromisoformat(parent["recorded_at"])
            - timedelta(hours=2),
        )
        self.assertIn("case-inverted-child", load_graph(h.root).cases)
        self.assertEqual("complete", lint(h.root)["status"])


class IngressRecordedAtEscapeTests(unittest.TestCase):
    """A ledger head stamped ahead of true UTC must not freeze every ingress.

    `_append_event` refuses only a strict `recorded_at` inversion against the
    maximum parent, but an ingress builds its own event, so before `recorded_at`
    was threaded through it had no way to act on the skew its own refusal
    reported: no case could be opened until the wall clock passed the head's
    stamp. Reproduced live on this repository's own graph, which carried a head
    stamped ~1h50m ahead. Equality is accepted, so restating the parent's
    instant is always legal and never widens the skew.

    The first two tests below pin the *shape* of the escape — signature and CLI
    passthrough — and were written beside the repair itself. Neither drives an
    append, so between them a ledger could refuse every ingress while both
    passed. `test_a_future_stamped_head_refuses_an_ingress...` is the
    behavioural guard they lacked, and the rest pin the convention that decides
    what a future stamp *is*.
    """

    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    def event_count(self, h: LedgerHarness) -> int:
        directory = events_path(h.root)
        return len(list(directory.glob("*.json"))) if directory.is_dir() else 0

    def event_count_at(self, root: Path) -> int:
        """As :meth:`event_count`, for a root not wrapped in a `LedgerHarness`."""

        directory = events_path(root)
        return len(list(directory.glob("*.json"))) if directory.is_dir() else 0

    def ingress_workspace(self, name: str) -> tuple[Path, Path, list[dict[str, str]]]:
        """A temp repo with real document bytes and a stated source ref set.

        The lean ingresses verify the stated ref set against the actual git
        checkout by default (`_validate_source_identity`); these tests are
        about the *clock*, so they state a synthetic ref set and pass
        ``verify_source_head=False`` — the escape the library keeps for graph-
        semantics tests exactly like these.
        """

        temporary = tempfile.TemporaryDirectory(prefix=f"lineage-v4-hardening-{name}-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name) / "repository"
        root.mkdir()
        (root / "service.py").write_text("def run():\n    return 1\n", encoding="utf-8")
        artifacts = Path(temporary.name) / "artifacts"
        artifacts.mkdir()
        refs = ref_set(f"repo-clock-{name}", "web", f"clock-{name}")
        return root, artifacts, refs

    def skew_head_ahead_of_utc(
        self,
        root: Path,
        project: dict[str, str],
        heads: Iterable[str],
        *,
        hours: int,
        suffix: str,
    ) -> dict[str, Any]:
        """Put a head on an arbitrary ledger stamped ahead of true UTC.

        Same reproduction as :meth:`unchecked_head_ahead_of_utc` below --
        bypassing `_append_event` is how the real skew arrived, hand-authored
        event files carrying a timestamp the writer never generated --
        generalized to a root that was not built through a `LedgerHarness`.
        """

        instant = datetime.now(UTC).replace(microsecond=0) + timedelta(hours=hours)
        raw: dict[str, Any] = {
            "event_id": f"evt-head-ahead-of-utc-{suffix}",
            "event_type": "case_opened",
            "project": project,
            "scope": [],
            "payload": {
                "case_id": f"case-head-ahead-of-utc-{suffix}",
                "fingerprint": digest(f"clock:head-ahead:{suffix}"),
                "title": "a head stamped ahead of true UTC",
                "history_incomplete": False,
            },
            "parents": list(heads),
        }
        raw["recorded_at"] = instant.isoformat().replace("+00:00", "Z")
        return write_unchecked_event(root, raw)

    @staticmethod
    def docstring_of(name: str) -> str:
        """Return one `lineage/model.py` function's docstring, whitespace-folded.

        Two deliberate choices. The docstring is extracted by node rather than
        searched for in the module text, because an unscoped `assertIn` passes
        on any sentence appearing anywhere — including the sibling docstring
        that cross-references this one — which this repository has twice
        measured to pin nothing. And runs of whitespace are folded, so a pin is
        on the sentence rather than on where the formatter chose to wrap it;
        reflowing a paragraph is not a contract change.
        """

        source = (
            Path(__file__).resolve().parents[1] / "lineage" / "model.py"
        ).read_text(encoding="utf-8")
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.FunctionDef) and node.name == name:
                return " ".join((ast.get_docstring(node) or "").split())
        raise AssertionError(f"lineage/model.py no longer defines {name}")

    def test_every_ingress_accepts_a_caller_supplied_recorded_at(self) -> None:
        import inspect

        from lineage.ingress import (
            ingest_findings,
            ingest_merged_review,
            ingest_proposal,
            ingest_review,
        )

        # Containment, not equality: a new ingress added later must also carry
        # the escape hatch, and this asserts the direction rather than a count.
        required = {
            ingest_review,
            ingest_proposal,
            ingest_findings,
            ingest_merged_review,
        }
        missing = sorted(
            fn.__name__
            for fn in required
            if "recorded_at" not in inspect.signature(fn).parameters
        )
        self.assertEqual(
            [], missing, f"ingress functions with no recorded_at escape: {missing}"
        )

    def test_the_cli_passes_recorded_at_through_for_every_ingress(self) -> None:
        source = (Path(__file__).resolve().parents[1] / "lineage" / "cli.py").read_text(
            encoding="utf-8"
        )
        for handler in (
            "run_ingest_review",
            "run_ingest_proposal",
            "run_ingest_findings",
            "run_ingest_merged_review",
        ):
            start = source.index(f"def {handler}(")
            end = source.find("\ndef ", start + 1)
            body = source[start : end if end != -1 else len(source)]
            self.assertIn(
                'recorded_at=request.get("recorded_at")',
                body,
                f"{handler} drops recorded_at, so the CLI cannot reach the escape hatch",
            )

    def test_a_future_stamped_head_refuses_an_ingress_and_the_restatement_is_accepted(
        self,
    ) -> None:
        """Drive the outage end to end: refused, then accepted, on one ledger.

        This is the 1h50m block reproduced in miniature. A head two hours ahead
        of true UTC is written past the CAS writer — the way the real one
        arrived — and then the *same* ingress request is made twice: once with
        the default `utc_now()`, which is refused and writes nothing, and once
        restating the head's own instant, which opens the case. Nothing short of
        an actual append distinguishes a working escape from a parameter that is
        merely accepted and dropped.
        """

        h = self.harness()
        run_id, artifact_id = h.run_and_artifact(
            "clock-source",
            run_type="verification",
            artifact_type="verification_report",
            refs=h.base_refs,
        )
        artifact_digest = h.graph.artifacts[artifact_id]["content_digest"]

        skewed_head = self.unchecked_head_ahead_of_utc(h, hours=2)
        findings = [
            {
                "producer_key": f"{artifact_id}:finding-1",
                "fingerprint": digest("clock:ingress:finding-1"),
                "title": "a case that must be openable while the head is skewed",
            }
        ]

        def admit(recorded_at: str | None) -> dict[str, Any]:
            return ingest_findings(
                h.root,
                project_id=h.project["project_id"],
                project_key=h.project["project_key"],
                artifact_id=artifact_id,
                artifact_digest=artifact_digest,
                run_id=run_id,
                findings=findings,
                expected_graph_heads=list(h.heads),
                recorded_at=recorded_at,
            )

        before = self.event_count(h)
        refused = admit(None)
        self.assertEqual("invalid", refused["status"], refused)
        self.assertFalse(refused["appended"])
        self.assertEqual(before, self.event_count(h))
        reason = refused["reasons"][0]
        self.assertIn("RECORDED_AT_PRECEDES_PARENT", reason)
        # The documented remedy is "restate the parent's instant", so the value
        # to restate and the event to blame both have to survive as far as the
        # caller. An ingress returns reasons, not exceptions, and this is the
        # only place the operator sees them.
        self.assertIn(skewed_head["event_id"], reason)
        self.assertIn(skewed_head["recorded_at"], reason)

        accepted = admit(skewed_head["recorded_at"])
        self.assertEqual("complete", accepted["status"], accepted)
        self.assertTrue(accepted["appended"])
        self.assertEqual({"new"}, {row["match"] for row in accepted["case_mapping"]})
        self.assertEqual(before + 1, self.event_count(h))
        self.assertEqual("complete", lint(h.root)["status"])

    def test_a_future_stamped_head_refuses_ingest_review_and_the_restatement_is_accepted(
        self,
    ) -> None:
        """The same outage, for the ingress that admits its own source ref set.

        The test above proves the round trip for an artifact whose ref set is
        already on the graph. ``ingest_review`` is a different code path -- it
        admits the *stated* source ref set (`_validate_source_identity`)
        rather than trusting one already admitted -- so the escape has to be
        shown working there by execution, not inferred from the findings case.
        This was the thin spot: the existing shape tests (signature, CLI
        passthrough) cover all four ingresses, but only ``ingest_findings``
        had a behavioural round trip.
        """

        root, artifacts, refs = self.ingress_workspace("ingest-review")
        project_id, project_key = (
            "project-clock-ingest-review",
            "acme/clock-ingest-review",
        )
        repo_id, repo_key = (
            "repo-clock-ingest-review",
            "github.com/acme/clock-ingest-review",
        )
        project = {"project_id": project_id, "project_key": project_key}

        first_report = artifacts / "first.md"
        first_report.write_text("# first review\n", encoding="utf-8")
        bootstrap = ingest_review(
            root,
            source_ref_set=refs,
            verify_source_head=False,
            artifact_file=first_report,
            project_id=project_id,
            project_key=project_key,
            repo_id=repo_id,
            repo_key=repo_key,
            review_run_id="run-clock-ingest-review-1",
            artifact_id="artifact-clock-ingest-review-1",
            document_ref=f"repo:{repo_key}@{refs[0]['head']}:docs/first.md",
            findings=[],
            expected_graph_heads="GENESIS",
        )
        self.assertEqual("complete", bootstrap["status"], bootstrap)

        skewed = self.skew_head_ahead_of_utc(
            root, project, load_graph(root).heads, hours=2, suffix="ingest-review"
        )

        second_report = artifacts / "second.md"
        second_report.write_text("# second review\n", encoding="utf-8")

        def admit(recorded_at: str | None) -> dict[str, Any]:
            return ingest_review(
                root,
                source_ref_set=refs,
                verify_source_head=False,
                artifact_file=second_report,
                project_id=project_id,
                project_key=project_key,
                repo_id=repo_id,
                repo_key=repo_key,
                review_run_id="run-clock-ingest-review-2",
                artifact_id="artifact-clock-ingest-review-2",
                document_ref=f"repo:{repo_key}@{refs[0]['head']}:docs/second.md",
                findings=[
                    {
                        "producer_key": "CR-CLOCK-1",
                        "fingerprint": digest("clock:ingest-review:finding-1"),
                        "title": "a case that must be openable while the head is skewed",
                    }
                ],
                expected_graph_heads=load_graph(root).heads,
                recorded_at=recorded_at,
            )

        before = self.event_count_at(root)
        refused = admit(None)
        self.assertEqual("invalid", refused["status"], refused)
        self.assertFalse(refused["appended"])
        self.assertEqual(before, self.event_count_at(root))
        self.assertIn("RECORDED_AT_PRECEDES_PARENT", refused["reasons"][0])
        self.assertIn(skewed["event_id"], refused["reasons"][0])

        accepted = admit(skewed["recorded_at"])
        self.assertEqual("complete", accepted["status"], accepted)
        self.assertTrue(accepted["appended"])
        self.assertEqual(before + 1, self.event_count_at(root))
        self.assertEqual("complete", lint(root)["status"])

    def test_a_future_stamped_head_refuses_ingest_proposal_and_the_restatement_is_accepted(
        self,
    ) -> None:
        """The same outage, for the operator's own no-review entry point.

        ``ingest_proposal`` delegates to ``ingest_review`` internally, but it is
        a distinct public entry point with its own signature and its own
        ``INGRESS_SOURCE_KINDS`` pairing, so a caller reaching it through this
        name specifically -- as `/impl-guide`'s own feature-request path does --
        is what the ``ingest_review`` test above does not cover.
        """

        root, artifacts, refs = self.ingress_workspace("ingest-proposal")
        project_id, project_key = (
            "project-clock-ingest-proposal",
            "acme/clock-ingest-proposal",
        )
        repo_id, repo_key = (
            "repo-clock-ingest-proposal",
            "github.com/acme/clock-ingest-proposal",
        )
        project = {"project_id": project_id, "project_key": project_key}

        first_document = artifacts / "first-proposal.md"
        first_document.write_text(
            "# What to build\n\nExport bookings to CSV.\n", encoding="utf-8"
        )
        bootstrap = ingest_proposal(
            root,
            source_ref_set=refs,
            verify_source_head=False,
            artifact_file=first_document,
            project_id=project_id,
            project_key=project_key,
            repo_id=repo_id,
            repo_key=repo_key,
            proposal_run_id="run-clock-ingest-proposal-1",
            artifact_id="artifact-clock-ingest-proposal-1",
            document_ref=f"repo:{repo_key}@{refs[0]['head']}:docs/first-proposal.md",
            items=[
                {
                    "producer_key": "PROP-CLOCK-1",
                    "fingerprint": digest("clock:ingest-proposal:item-1"),
                    "title": "Export bookings to CSV",
                }
            ],
            expected_graph_heads="GENESIS",
        )
        self.assertEqual("complete", bootstrap["status"], bootstrap)

        skewed = self.skew_head_ahead_of_utc(
            root, project, load_graph(root).heads, hours=2, suffix="ingest-proposal"
        )

        second_document = artifacts / "second-proposal.md"
        second_document.write_text(
            "# What to build\n\nAdd a second thing.\n", encoding="utf-8"
        )

        def admit(recorded_at: str | None) -> dict[str, Any]:
            return ingest_proposal(
                root,
                source_ref_set=refs,
                verify_source_head=False,
                artifact_file=second_document,
                project_id=project_id,
                project_key=project_key,
                repo_id=repo_id,
                repo_key=repo_key,
                proposal_run_id="run-clock-ingest-proposal-2",
                artifact_id="artifact-clock-ingest-proposal-2",
                document_ref=f"repo:{repo_key}@{refs[0]['head']}:docs/second-proposal.md",
                items=[
                    {
                        "producer_key": "PROP-CLOCK-2",
                        "fingerprint": digest("clock:ingest-proposal:item-2"),
                        "title": "a case that must be openable while the head is skewed",
                    }
                ],
                expected_graph_heads=load_graph(root).heads,
                recorded_at=recorded_at,
            )

        before = self.event_count_at(root)
        refused = admit(None)
        self.assertEqual("invalid", refused["status"], refused)
        self.assertFalse(refused["appended"])
        self.assertEqual(before, self.event_count_at(root))
        self.assertIn("RECORDED_AT_PRECEDES_PARENT", refused["reasons"][0])
        self.assertIn(skewed["event_id"], refused["reasons"][0])

        accepted = admit(skewed["recorded_at"])
        self.assertEqual("complete", accepted["status"], accepted)
        self.assertTrue(accepted["appended"])
        self.assertEqual(before + 1, self.event_count_at(root))
        self.assertEqual("complete", lint(root)["status"])

    def test_a_future_stamped_head_refuses_ingest_merged_review_and_the_restatement_is_accepted(
        self,
    ) -> None:
        """The same outage, for the presentation-only merge receipt.

        Distinct again: `merge_review_preflight` validates two already-admitted
        source artifacts and their observation coverage rather than a stated
        source head or an artifact's own ref set, so this is a third,
        independent shape of admission for the same escape to prove itself
        against.
        """

        root, artifacts, refs = self.ingress_workspace("ingest-merged-review")
        project_id = "project-clock-ingest-merged-review"
        project_key = "acme/clock-ingest-merged-review"
        repo_id, repo_key = (
            "repo-clock-ingest-merged-review",
            "github.com/acme/clock-ingest-merged-review",
        )
        project = {"project_id": project_id, "project_key": project_key}

        def register_source(
            name: str, heads: Iterable[str] | str
        ) -> tuple[dict[str, Any], Path]:
            report = artifacts / f"{name}.md"
            report.write_text(f"# {name} review\n", encoding="utf-8")
            result = ingest_review(
                root,
                source_ref_set=refs,
                verify_source_head=False,
                artifact_file=report,
                project_id=project_id,
                project_key=project_key,
                repo_id=repo_id,
                repo_key=repo_key,
                review_run_id=f"run-clock-merge-{name}",
                artifact_id=f"artifact-clock-merge-{name}",
                document_ref=f"repo:{repo_key}@{refs[0]['head']}:docs/{name}.md",
                findings=[
                    {
                        "producer_key": f"{name.upper()}-CLOCK-1",
                        "fingerprint": digest(f"clock:merge:{name}"),
                        "title": f"{name} finding",
                    }
                ],
                expected_graph_heads=heads,
            )
            self.assertEqual("complete", result["status"], result)
            return result, report

        first_result, first_report = register_source("code", "GENESIS")
        second_result, second_report = register_source(
            "product", load_graph(root).heads
        )

        skewed = self.skew_head_ahead_of_utc(
            root,
            project,
            load_graph(root).heads,
            hours=2,
            suffix="ingest-merged-review",
        )

        source_artifacts = [
            {
                "artifact_id": result["artifact_id"],
                "artifact_digest": result["artifact_digest"],
                "source_run_id": result["review_run_id"],
                "source_ref_set": refs,
                "source_file": str(report),
            }
            for result, report in (
                (first_result, first_report),
                (second_result, second_report),
            )
        ]
        presentation_rows = [
            {
                "presentation_key": f"MR-{index:02d}",
                "source_observations": [
                    {
                        "source_artifact_id": result["artifact_id"],
                        "case_id": result["case_mapping"][0]["case_id"],
                        "observation_id": result["case_mapping"][0]["observation_id"],
                    }
                ],
            }
            for index, result in enumerate((first_result, second_result), start=1)
        ]

        merged_file = artifacts / "merged.md"
        merged_file.write_text("# merged\n", encoding="utf-8")

        def admit(recorded_at: str | None) -> dict[str, Any]:
            return ingest_merged_review(
                root,
                artifact_file=merged_file,
                project_id=project_id,
                project_key=project_key,
                merge_run_id="run-clock-merged-review",
                artifact_id="artifact-clock-merged-review",
                document_ref=f"repo:{repo_key}@{refs[0]['head']}:docs/merged.md",
                source_ref_set=refs,
                source_artifacts=source_artifacts,
                presentation_rows=presentation_rows,
                expected_graph_heads=load_graph(root).heads,
                recorded_at=recorded_at,
            )

        before = self.event_count_at(root)
        refused = admit(None)
        self.assertEqual("invalid", refused["status"], refused)
        self.assertFalse(refused["appended"])
        self.assertEqual(before, self.event_count_at(root))
        self.assertIn("RECORDED_AT_PRECEDES_PARENT", refused["reasons"][0])
        self.assertIn(skewed["event_id"], refused["reasons"][0])

        accepted = admit(skewed["recorded_at"])
        self.assertEqual("complete", accepted["status"], accepted)
        self.assertTrue(accepted["appended"])
        self.assertEqual(before + 1, self.event_count_at(root))
        self.assertEqual("complete", lint(root)["status"])

    def test_the_pipeline_stamps_the_true_utc_instant_and_not_a_local_wall_clock(
        self,
    ) -> None:
        """The convention, guarded where the pipeline writes it.

        Every stamp the pipeline produces comes from `utc_now()`, so this is the
        one assertion that stops "fix the skew" being read as "write local time
        like the hand-authored events did". It is deliberately a tolerance
        against `datetime.now(UTC)` rather than a string comparison: on a host
        already running in UTC the two are equal and there is genuinely nothing
        to catch, while on any offset host a local-as-`Z` regression fails by
        the size of the offset.
        """

        stamp = utc_now()
        self.assertTrue(RFC3339_PATTERN.fullmatch(stamp), stamp)
        self.assertTrue(stamp.endswith("Z"), f"{stamp} does not claim UTC")
        instant = datetime.fromisoformat(stamp)
        self.assertIsNotNone(instant.tzinfo, f"{stamp} parsed to a naive instant")
        self.assertLess(
            abs((instant - datetime.now(UTC)).total_seconds()),
            120,
            f"{stamp} is not the true UTC instant — a wall clock labelled Z is the defect this guards",
        )

    def test_a_wall_clock_stamp_carrying_its_real_offset_is_compared_as_an_instant(
        self,
    ) -> None:
        """The documented alternative to `Z` has to actually work.

        The convention tells a writer who wants its own wall clock to carry the
        real offset instead of relabelling it `Z`. That advice is only honest if
        an offset stamp is both admitted by the grammar and *compared as an
        instant*: the refused stamp below reads later than its parent as text
        and earlier as a moment, so a comparison that ignored the offset would
        accept it.

        The accepted stamp restates the parent's instant in `+02:00`, so it
        reads two hours later than the parent's `Z` text and is admitted
        precisely because the two are the same moment. It used to be the parent
        plus thirty minutes, which
        `_require_recorded_at_not_ahead_of_writer_clock` now refuses: on a head
        already stamped an hour ahead of true UTC, extending the skew is the
        defect that check exists to stop, and the third assertion below pins
        that. The offset-versus-text proof is untouched by the change — it lives
        in the refusal above and in the accepted stamp's spelling.
        """

        h = self.harness()
        anchor = datetime.now(UTC).replace(microsecond=0) + timedelta(hours=1)
        parent = self.unchecked_head_ahead_of_utc(h, hours=1)
        self.assertEqual(
            anchor.isoformat().replace("+00:00", "Z"), parent["recorded_at"]
        )

        def case_event(suffix: str, instant: datetime) -> dict[str, Any]:
            raw = h.raw_event(
                f"evt-case-offset-{suffix}",
                "case_opened",
                {
                    "case_id": f"case-offset-{suffix}",
                    "fingerprint": digest(f"clock:offset:{suffix}"),
                    "title": f"offset {suffix}",
                    "history_incomplete": False,
                },
            )
            # The +02:00 spelling of an instant at or either side of the parent.
            # Written as text these read 13:30, 14:00 and 14:30 against a parent
            # of 12:00, so all three look later; as instants one is earlier and
            # one is the parent itself.
            raw["recorded_at"] = instant.astimezone(
                timezone(timedelta(hours=2))
            ).isoformat()
            return raw

        with self.assertRaises(GraphError) as raised:
            append_lifecycle_event(
                h.root, case_event("earlier", anchor - timedelta(minutes=30)), h.heads
            )
        self.assertIn("RECORDED_AT_PRECEDES_PARENT", str(raised.exception))

        later = append_lifecycle_event(h.root, case_event("restated", anchor), h.heads)
        self.assertTrue(later["recorded_at"].endswith("+02:00"), later["recorded_at"])
        self.assertIn("case-offset-restated", load_graph(h.root).cases)

        with self.assertRaises(GraphError) as widened:
            append_lifecycle_event(
                h.root,
                case_event("widened", anchor + timedelta(minutes=30)),
                load_graph(h.root).heads,
            )
        self.assertIn("RECORDED_AT_AHEAD_OF_WRITER_CLOCK", str(widened.exception))
        self.assertEqual("complete", lint(h.root)["status"])

    def test_the_stamping_convention_and_the_future_head_procedure_are_written_down(
        self,
    ) -> None:
        """The decision is only decided if a reader can find it.

        The outage lasted 1h50m because the remedy existed in the code and
        nowhere a blocked operator would look, and the refusal docstring then
        spent a further round telling readers the ingress had no escape at all —
        after the escape had shipped. Both halves are pinned here, scoped to the
        exact function, and the second is an *absence*: what regressed last time
        was stale advice surviving a change, not text going missing.
        """

        convention = self.docstring_of("utc_now")
        self.assertIn("``Z`` means UTC and nothing else", convention)
        self.assertIn("wall-clock time *labelled* ``Z``", convention)
        # A decision recorded without its cost is a preference. The rejected
        # alternative — local-as-`Z` as the stated convention — has to be on the
        # record next to why it was rejected.
        self.assertIn("rejected", convention)
        self.assertIn("a zone the event does not carry", convention)

        procedure = self.docstring_of("_require_recorded_at_not_before_parents")
        self.assertIn(
            "What to do when you meet a head stamped in the future", procedure
        )
        self.assertIn("Restate the parent's own ``recorded_at`` as yours", procedure)
        self.assertIn("do not repair the parent", procedure)
        self.assertIn("data defect in the event", procedure)
        self.assertNotIn(
            "``ingest-review`` builds its own event and has no",
            procedure,
            "the docstring still claims the ingress has no recorded_at escape, which shipped one round ago",
        )

    def unchecked_head_ahead_of_utc(
        self, h: LedgerHarness, *, hours: int
    ) -> dict[str, Any]:
        """Put a head on the ledger stamped ahead of true UTC, past the writer.

        The real skew arrived exactly this way — hand-authored event files whose
        timestamp the writer never generated — so `_append_event` must be
        bypassed to reproduce it. Nothing in production reaches this path.
        """

        instant = datetime.now(UTC).replace(microsecond=0) + timedelta(hours=hours)
        raw = h.raw_event(
            "evt-head-ahead-of-utc",
            "case_opened",
            {
                "case_id": "case-head-ahead-of-utc",
                "fingerprint": digest("clock:head-ahead"),
                "title": "a head stamped ahead of true UTC",
                "history_incomplete": False,
            },
        )
        raw["parents"] = list(h.heads)
        raw["recorded_at"] = instant.isoformat().replace("+00:00", "Z")
        return write_unchecked_event(h.root, raw)


class WriterClockCeilingTests(unittest.TestCase):
    """A hand-authored stamp is now compared against the writing host's clock.

    `_require_recorded_at_not_before_parents` refuses a stamp that contradicts
    the chain, and nothing refused one that contradicted the *writer*. That is
    how every skewed stamp on this repository's ledger arrived: local CEST
    wall-clock relabelled `Z`, accepted without comment, promoted to the
    frontier, and then refusing every `utc_now()` writer for the length of the
    offset — about two hours on 2026-07-28.

    The rule these tests pin is `an event may inherit a future stamp from its
    parents, but may never add to one`. Both halves matter and only one of them
    is obvious: the card that asked for this check asserted that restating a
    parent's stamp "produces a stamp that is *not* ahead of the host clock", and
    told the implementer to verify rather than assume. It is false — restating a
    two-hour-ahead parent is two hours ahead of the host clock by definition —
    so a bare host-clock comparison would have refused the one recovery the
    contract documents. The parent ceiling is what keeps that route open, and
    `IngressRecordedAtEscapeTests` above is what proves it still runs for all
    four ingresses.
    """

    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    def event_count(self, h: LedgerHarness) -> int:
        return len(list(events_path(h.root).glob("*.json")))

    @staticmethod
    def case_event(
        h: LedgerHarness, suffix: str, recorded_at: str | None
    ) -> dict[str, Any]:
        raw = h.raw_event(
            f"evt-case-writer-clock-{suffix}",
            "case_opened",
            {
                "case_id": f"case-writer-clock-{suffix}",
                "fingerprint": digest(f"writer-clock:{suffix}"),
                "title": f"writer clock {suffix}",
                "history_incomplete": False,
            },
        )
        if recorded_at is not None:
            raw["recorded_at"] = recorded_at
        return raw

    def test_a_stamp_two_hours_ahead_of_the_writer_is_refused_naming_both_instants(
        self,
    ) -> None:
        """The defect itself: local wall-clock relabelled `Z`, caught where written.

        The refusal has to name the supplied stamp *and* the host's own, because
        those two values are the whole diagnosis — their difference is the
        writer's UTC offset, which is what tells an operator that the request
        carried a wall clock rather than an instant.
        """

        h = self.harness()
        ahead = datetime.now(UTC).replace(microsecond=0) + timedelta(hours=2)
        supplied = ahead.isoformat().replace("+00:00", "Z")

        before = self.event_count(h)
        with self.assertRaises(GraphError) as raised:
            append_lifecycle_event(
                h.root, self.case_event(h, "ahead", supplied), h.heads
            )
        reason = str(raised.exception)
        prefix = f"RECORDED_AT_AHEAD_OF_WRITER_CLOCK:{supplied}:"
        self.assertTrue(reason.startswith(prefix), reason)
        # `{supplied}` and `{host}` both contain colons, so the tolerance is
        # taken off the right-hand end rather than by splitting the whole string.
        host_stamp, _, tolerance = reason[len(prefix) :].rpartition(":")
        self.assertEqual("300", tolerance, reason)
        self.assertLess(
            abs(
                (datetime.fromisoformat(host_stamp) - datetime.now(UTC)).total_seconds()
            ),
            120,
            f"the refusal named {host_stamp}, which is not this host's own clock",
        )
        # Refused before any file is created: a rejected write must leave the
        # ledger exactly as it found it.
        self.assertEqual(before, self.event_count(h))
        self.assertEqual("complete", lint(h.root)["status"])

    def test_the_same_instant_written_with_a_real_offset_is_accepted(self) -> None:
        """The remedy the convention offers must not be refused by the guard.

        `utc_now()` and the `+02:00` spelling of the same moment are one
        instant, so the check has to compare instants. A string comparison would
        refuse this one: its text reads two hours later than the host's `Z`.
        """

        h = self.harness()
        now = datetime.now(UTC).replace(microsecond=0)
        offset_form = now.astimezone(timezone(timedelta(hours=2))).isoformat()
        self.assertTrue(offset_form.endswith("+02:00"), offset_form)

        appended = append_lifecycle_event(
            h.root, self.case_event(h, "offset", offset_form), h.heads
        )
        self.assertEqual(offset_form, appended["recorded_at"])
        self.assertIn("case-writer-clock-offset", load_graph(h.root).cases)
        self.assertEqual("complete", lint(h.root)["status"])

    def test_a_stamp_hours_in_the_past_is_accepted(self) -> None:
        """The guard is a ceiling, and only a ceiling.

        Backdating is the sibling check's business — an event may not precede
        its parents — and this one must stay out of it. The fixture puts the
        head three hours *behind* true UTC so a child two hours behind is both
        legal against the chain and unmistakably in the past, which a stamp
        merely a few milliseconds old would not prove.
        """

        h = self.harness()
        old_head = self.unchecked_head_at_offset(h, hours=-3)
        behind = (
            (datetime.now(UTC).replace(microsecond=0) - timedelta(hours=2))
            .isoformat()
            .replace("+00:00", "Z")
        )

        appended = append_lifecycle_event(
            h.root, self.case_event(h, "behind", behind), [old_head["event_id"]]
        )
        self.assertEqual(behind, appended["recorded_at"])
        self.assertLess(
            datetime.fromisoformat(appended["recorded_at"]),
            datetime.now(UTC) - timedelta(hours=1),
            "the accepted stamp was not actually in the past",
        )
        self.assertIn("case-writer-clock-behind", load_graph(h.root).cases)
        self.assertEqual("complete", lint(h.root)["status"])

    def test_a_stamp_equal_to_the_host_clock_to_the_second_is_accepted(self) -> None:
        """The ordinary case, and the one a strict-greater comparison would break.

        An honest hand-authored event carries exactly what `utc_now()` would
        have produced. The tolerance means equality is not the boundary being
        tested, so this assertion is a guard against a future tightening rather
        than against today's code — which is why it drives a real append instead
        of comparing the constant.
        """

        h = self.harness()
        appended = append_lifecycle_event(
            h.root, self.case_event(h, "equal", utc_now()), h.heads
        )
        self.assertIn("case-writer-clock-equal", load_graph(h.root).cases)
        self.assertTrue(appended["recorded_at"].endswith("Z"), appended["recorded_at"])
        self.assertEqual("complete", lint(h.root)["status"])

    def test_the_tolerance_admits_inter_host_drift_and_refuses_the_smallest_real_offset(
        self,
    ) -> None:
        """The number is a decision, so both of its bounds are asserted.

        A tolerance too small refuses ordinary machines; one at or near an hour
        admits every `UTC+01:00` host writing local-as-`Z`, which is the defect
        rather than an edge of it. This pins the window from both sides against
        `RECORDED_AT_FUTURE_TOLERANCE` itself, so changing the constant either
        keeps the argument true or fails here.
        """

        from lineage.model import RECORDED_AT_FUTURE_TOLERANCE

        self.assertGreaterEqual(
            RECORDED_AT_FUTURE_TOLERANCE,
            timedelta(minutes=1),
            "a tolerance under a minute refuses ordinary hosts whose clock has merely drifted",
        )
        self.assertLess(
            RECORDED_AT_FUTURE_TOLERANCE,
            timedelta(hours=1),
            "an hour admits every UTC+01:00 host writing a wall clock labelled Z — the defect itself",
        )

        h = self.harness()
        now = datetime.now(UTC).replace(microsecond=0)
        inside = (
            (now + RECORDED_AT_FUTURE_TOLERANCE - timedelta(seconds=30))
            .isoformat()
            .replace("+00:00", "Z")
        )
        outside = (
            (now + RECORDED_AT_FUTURE_TOLERANCE + timedelta(minutes=1))
            .isoformat()
            .replace("+00:00", "Z")
        )

        append_lifecycle_event(h.root, self.case_event(h, "inside", inside), h.heads)
        self.assertIn("case-writer-clock-inside", load_graph(h.root).cases)

        with self.assertRaises(GraphError) as raised:
            append_lifecycle_event(
                h.root, self.case_event(h, "outside", outside), load_graph(h.root).heads
            )
        self.assertIn("RECORDED_AT_AHEAD_OF_WRITER_CLOCK", str(raised.exception))
        self.assertEqual("complete", lint(h.root)["status"])

    def test_a_skewed_head_may_be_restated_but_never_extended(self) -> None:
        """The whole rule on one ledger: inherit the frontier, never add to it.

        This is the state the 2026-07-28 round left behind. Restating is the
        documented recovery and has to append; anything past the parent extends
        a defect into an append-only log and is refused with the host's clock
        named, which is where the operator should be looking.
        """

        h = self.harness()
        skewed = self.unchecked_head_at_offset(h, hours=2)

        restated = append_lifecycle_event(
            h.root,
            self.case_event(h, "restated", skewed["recorded_at"]),
            [skewed["event_id"]],
        )
        self.assertEqual(skewed["recorded_at"], restated["recorded_at"])
        self.assertIn("case-writer-clock-restated", load_graph(h.root).cases)

        widened = (
            (datetime.fromisoformat(skewed["recorded_at"]) + timedelta(seconds=1))
            .isoformat()
            .replace("+00:00", "Z")
        )
        before = self.event_count(h)
        with self.assertRaises(GraphError) as raised:
            append_lifecycle_event(
                h.root, self.case_event(h, "widened", widened), load_graph(h.root).heads
            )
        self.assertIn("RECORDED_AT_AHEAD_OF_WRITER_CLOCK", str(raised.exception))
        self.assertEqual(before, self.event_count(h))
        self.assertEqual("complete", lint(h.root)["status"])

    def unchecked_head_at_offset(
        self, h: LedgerHarness, *, hours: int
    ) -> dict[str, Any]:
        """Put a head on the ledger stamped off true UTC, past the writer.

        Same reproduction as `IngressRecordedAtEscapeTests.unchecked_head_ahead_of_utc`
        — the real skew arrived through hand-authored event files, so
        `_append_event` has to be bypassed to build one — generalized to accept
        a negative offset, because the ceiling this class tests has to be shown
        *not* firing on an old head as well as firing on a future one. It is
        repeated rather than shared because the two classes test different sides
        of the same skew and neither should be able to change the other's
        fixture.
        """

        instant = datetime.now(UTC).replace(microsecond=0) + timedelta(hours=hours)
        raw = h.raw_event(
            "evt-writer-clock-skewed-head",
            "case_opened",
            {
                "case_id": "case-writer-clock-skewed-head",
                "fingerprint": digest("writer-clock:skewed-head"),
                "title": "a head stamped off true UTC",
                "history_incomplete": False,
            },
        )
        raw["parents"] = list(h.heads)
        raw["recorded_at"] = instant.isoformat().replace("+00:00", "Z")
        return write_unchecked_event(h.root, raw)

    def test_the_initialization_receipt_is_checked_against_the_writer_clock_too(
        self,
    ) -> None:
        """The second write site, which is not reached through `_append_event`.

        `_initialize_ledger` seals the root review's receipt inside its own
        batch, so a guard added only to the CAS writer would leave the very
        first event of a ledger free to carry a future stamp — and that stamp
        becomes the frontier every later event inherits. A refusal here must
        also leave nothing behind, because a half-written genesis is the failure
        `case_90ded47282637a0fc9000cb4` is about.
        """

        directory = Path(tempfile.mkdtemp(prefix="lineage-writer-clock-"))
        self.addCleanup(__import__("shutil").rmtree, directory, True)
        artifacts = directory / "docs"
        artifacts.mkdir(parents=True, exist_ok=True)
        report = artifacts / "root-review.md"
        report.write_text("# root review\n", encoding="utf-8")
        refs = ref_set("repo-writer-clock", "web", "writer-clock")
        ahead = datetime.now(UTC).replace(microsecond=0) + timedelta(hours=2)

        result = ingest_review(
            directory,
            source_ref_set=refs,
            verify_source_head=False,
            artifact_file=report,
            project_id="project-writer-clock",
            project_key="acme/writer-clock",
            repo_id="repo-writer-clock",
            repo_key="github.com/acme/writer-clock",
            review_run_id="run-writer-clock",
            artifact_id="artifact-writer-clock",
            document_ref=f"repo:github.com/acme/writer-clock@{refs[0]['head']}:docs/root-review.md",
            findings=[],
            expected_graph_heads="GENESIS",
            recorded_at=ahead.isoformat().replace("+00:00", "Z"),
        )
        self.assertEqual("invalid", result["status"], result)
        self.assertFalse(result["appended"])
        self.assertIn("RECORDED_AT_AHEAD_OF_WRITER_CLOCK", result["reasons"][0])
        self.assertFalse(
            list(events_path(directory).glob("*.json")),
            "the refused batch left a partially initialized ledger behind",
        )


class WriterClockGuardInventoryTests(unittest.TestCase):
    """No write path in `lineage/model.py` may seal an event past both clock checks.

    This repository has hit "a fix that names its sites will be incomplete" four
    times, and the shape that finally held is an inventory derived from the
    source rather than a list of names: classify every candidate site, assert no
    unguarded one survives, and separately assert the classifier is not
    vacuously empty. `SilentRequestDefaultInventoryTests` is the model.

    The candidate class here is every function in `lineage/model.py` that calls
    `seal_event`, because sealing is what turns a caller's dict — including a
    caller-supplied `recorded_at` — into an event that can be written. Three
    must run both guards; two are exemptions that state their reason at the symbol.
    A new sealing function is a new row and fails until it is classified.
    """

    MODEL = Path(__file__).resolve().parents[1] / "lineage" / "model.py"

    GUARDS = (
        "_require_recorded_at_not_before_parents",
        "_require_recorded_at_not_ahead_of_writer_clock",
    )

    # Every function here seals a *caller-supplied* event and writes it durably.
    MUST_GUARD = {
        "_append_event",
        "_append_sidecar_event",
        "_initialize_ledger",
        "_seal_verification_batch",
        "finalize_pipeline_artifact",
        "finalize_pipeline_verification_batch",
    }

    # Exempt, with the reason recorded on each function's own docstring.
    # `write_unchecked_event` exists to reproduce the states the guards refuse;
    # `_expected_initialization_events` builds both of its events with no
    # `recorded_at` key, so `seal_event` stamps them with `utc_now()` and there
    # is no caller value to check.
    EXEMPT = {"write_unchecked_event", "_expected_initialization_events"}

    def sealing_functions(self) -> dict[str, set[str]]:
        """Map every `seal_event` caller in `lineage/model.py` to the guards it runs.

        Read from the AST rather than by string search, so a call inside a
        docstring or a comment cannot enter the inventory and a rename cannot
        quietly leave it.
        """

        tree = ast.parse(self.MODEL.read_text(encoding="utf-8"))
        found: dict[str, set[str]] = {}
        for node in ast.walk(tree):
            if not isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                continue
            called = {
                inner.func.id
                for inner in ast.walk(node)
                if isinstance(inner, ast.Call) and isinstance(inner.func, ast.Name)
            }
            if "seal_event" in called:
                found[node.name] = called & set(self.GUARDS)
        return found

    def test_every_sealing_site_is_either_guarded_or_a_recorded_exemption(self) -> None:
        inventory = self.sealing_functions()
        unclassified = sorted(set(inventory) - self.MUST_GUARD - self.EXEMPT)
        self.assertEqual(
            [],
            unclassified,
            "these functions in `lineage/model.py` seal an event and are classified neither "
            f"as guarded nor as exempt: {unclassified}. Run both clock checks beside the "
            "seal, or record at the symbol why the stamp cannot be caller-supplied.",
        )
        unguarded = sorted(
            name
            for name in self.MUST_GUARD
            if inventory.get(name, set()) != set(self.GUARDS)
        )
        self.assertEqual(
            [],
            unguarded,
            f"these write paths do not run both clock checks: {unguarded}",
        )

    def test_the_inventory_is_read_from_the_source_and_is_not_vacuously_empty(
        self,
    ) -> None:
        """A classifier that finds nothing passes the test above for the wrong reason.

        Both halves are needed: a broken AST walk, a renamed `seal_event` or a
        moved module all make the inventory empty, and an empty inventory has no
        unclassified members and no unguarded ones.
        """

        inventory = self.sealing_functions()
        self.assertGreaterEqual(
            len(inventory),
            4,
            f"the walk found implausibly few sealing sites: {sorted(inventory)}",
        )
        missing = sorted((self.MUST_GUARD | self.EXEMPT) - set(inventory))
        self.assertEqual(
            [],
            missing,
            f"these classified functions no longer seal an event — the inventory is stale: {missing}",
        )

    def test_the_tolerance_argument_and_the_write_time_only_reason_live_at_the_refusal(
        self,
    ) -> None:
        """The decision has to be readable where it is enforced, not only in a guide.

        Scoped to the one function's docstring by AST node, and asserting the
        cross-reference is *absent* from the scoped region — this repository's
        recorded failure is an unscoped pin satisfied by a sentence that merely
        points at the rule.
        """

        procedure = IngressRecordedAtEscapeTests.docstring_of(
            "_require_recorded_at_not_ahead_of_writer_clock"
        )
        self.assertIn(
            "an event may inherit a future stamp from its parents, but may never add to one",
            procedure,
        )
        self.assertIn("write-time only, and it cannot be retroactive", procedure)
        self.assertIn("digest covers its ``recorded_at``", procedure)
        # What a refused caller should do instead, at the refusal rather than
        # only in the contract document.
        self.assertIn("carries its real offset", procedure)
        self.assertNotIn(
            "an order of magnitude above the drift",
            procedure,
            "the tolerance derivation is restated here instead of living once at the constant",
        )

        source = self.MODEL.read_text(encoding="utf-8")
        start = source.index("# How far ahead of the writing host's own UTC clock")
        end = source.index("RECORDED_AT_FUTURE_TOLERANCE = ")
        argument = source[start:end]
        self.assertIn("smallest non-zero offset in civil use is\n# one hour", argument)
        self.assertIn("under a minute would refuse ordinary writes", argument)


class RegisteredDocumentIntegrityTests(unittest.TestCase):
    """`lint` compares a registered artifact's bound digest against its file.

    Mutating a finalized artifact was detectable and undetected: only
    `verify-artifact` compared the bytes, only when a person remembered to run
    it and only for the one path they typed. Reproduced on this repository's own
    ledger by an orchestrator editing a registered integration receipt, which
    stood undetected through every subsequent `lint` and `resolve`.

    The check is a **warning** and never an error. `lint` must stay `complete`
    for a mutated artifact, because the graph is still internally consistent —
    the recorded digest is intact and it is the local file that moved away from
    it — and because an absent document is an ordinary state that must never be
    fatal.
    """

    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    def registered_document(
        self,
        h: LedgerHarness,
        prefix: str,
        refs: list[dict[str, str]],
        *,
        relative_path: str,
        text: str,
        repo_key: str | None = None,
    ) -> tuple[str, Path]:
        """Register an artifact whose document really sits at its locator's path.

        `LedgerHarness.run_and_artifact` deliberately does not build this
        arrangement: its locators name `docs/…` paths no file sits at, which is
        the *absent* case and is why every other test in this file lints
        without a document warning. The byte check needs the other arrangement —
        a locator that resolves to a real file under the lint root — so it gets
        its own constructor. The artifact is an `implementation_report` with no
        findings table, so the byte census is exercised without the unadmitted-
        findings census joining in.
        """

        document = h.root.joinpath(*relative_path.split("/"))
        document.parent.mkdir(parents=True, exist_ok=True)
        document.write_text(text, encoding="utf-8")
        run_id = f"run-{prefix}"
        artifact_id = f"artifact-{prefix}"
        h.append(
            f"evt-run-{prefix}",
            "run_recorded",
            {
                "run_id": run_id,
                "run_type": "implementation",
                "ref_set": refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
            scope=h.scope(refs),
        )
        key = (
            h.graph.repositories[refs[0]["repo_id"]]["repo_key"]
            if repo_key is None
            else repo_key
        )
        register_finalized_artifact(
            h.root,
            h.raw_event(
                f"evt-artifact-{prefix}",
                "artifact_registered",
                {
                    "artifact_id": artifact_id,
                    "artifact_type": "implementation_report",
                    "document_ref": f"repo:{key}@{refs[0]['head']}:{relative_path}",
                    "content_digest": file_digest(document),
                    "ref_set": refs,
                    "run_id": run_id,
                    "based_on": [],
                },
                scope=h.scope(refs),
            ),
            h.heads,
            document,
        )
        return artifact_id, document

    @staticmethod
    def document_warnings(result: dict[str, Any]) -> list[str]:
        return [
            warning
            for warning in result["warnings"]
            if warning.startswith("ARTIFACT_BYTES_MUTATED:")
        ]

    def test_a_matching_document_is_verified_and_warns_about_nothing(self) -> None:
        h = self.harness()
        self.registered_document(
            h,
            "integrity-match",
            h.base_refs,
            relative_path="docs/impl-guides/integrity-match.md",
            text="# integration receipt\n\nRound 1 merged.\n",
        )
        result = lint(h.root)
        self.assertEqual("complete", result["status"])
        self.assertEqual([], result["warnings"])
        self.assertEqual(1, result["document_integrity"]["verified"])
        self.assertEqual(0, result["document_integrity"]["mutated"])

    def test_one_changed_byte_warns_by_artifact_id_and_leaves_lint_usable(self) -> None:
        h = self.harness()
        artifact_id, document = self.registered_document(
            h,
            "integrity-mutated",
            h.base_refs,
            relative_path="docs/impl-guides/integrity-mutated.md",
            text="# integration receipt\n\nRound 1 merged.\n",
        )
        document.write_text(
            "# integration receipt\n\nRound 2 merged.\n", encoding="utf-8"
        )
        result = lint(h.root)
        self.assertEqual(
            [f"ARTIFACT_BYTES_MUTATED:{artifact_id}"], self.document_warnings(result)
        )
        self.assertEqual(
            "complete",
            result["status"],
            "a mutated document is a warning, not an error: the graph is still consistent",
        )
        self.assertEqual(1, result["document_integrity"]["mutated"])
        self.assertEqual(0, result["document_integrity"]["verified"])

    def test_an_absent_document_is_neither_an_error_nor_a_mutation_warning(
        self,
    ) -> None:
        """A worktree without `docs/`, or an archived artifact, is an ordinary state.

        Warning here would fire on every lint of a growing ledger forever and
        train a reader to skim past the one warning that means something, so the
        absent case is counted and silent. `verify_finalized_artifact` already
        calls this same condition `unavailable` rather than invalid.
        """

        h = self.harness()
        _artifact_id, document = self.registered_document(
            h,
            "integrity-absent",
            h.base_refs,
            relative_path="docs/impl-guides/integrity-absent.md",
            text="# integration receipt\n\nRound 1 merged.\n",
        )
        document.unlink()
        result = lint(h.root)
        self.assertEqual("complete", result["status"])
        self.assertEqual([], self.document_warnings(result))
        self.assertEqual([], result["errors"])
        self.assertEqual(1, result["document_integrity"]["unavailable"])
        self.assertEqual(0, result["document_integrity"]["mutated"])

    def test_a_directory_at_the_locators_path_is_unavailable_not_mutated(self) -> None:
        """The second way "the bytes are not here" arrives, through the same seam.

        A locator that now names a directory must not be a mutation and must not
        be an error either. It reaches `unavailable` through `file_digest`'s
        `OSError` wrapper rather than through a separate existence check, which
        is why the linter needs only one branch for the whole condition.
        """

        h = self.harness()
        _artifact_id, document = self.registered_document(
            h,
            "integrity-directory",
            h.base_refs,
            relative_path="docs/impl-guides/integrity-directory.md",
            text="# integration receipt\n\nRound 1 merged.\n",
        )
        document.unlink()
        document.mkdir()
        result = lint(h.root)
        self.assertEqual([], self.document_warnings(result))
        self.assertEqual(1, result["document_integrity"]["unavailable"])

    def test_a_locator_naming_another_repository_is_not_checked_against_this_tree(
        self,
    ) -> None:
        """The edge case most likely to produce a false mutation report.

        `document_ref` is a portable locator, not a filesystem path. Two
        repositories of one project routinely hold the same relative paths —
        this toolkit names `docs/audits/code-review-report-v4.md` by convention —
        so a root that cannot be established as one repository's checkout must
        compare nothing. Here the second repository's document *does* exist
        locally and holds different bytes, which is exactly the shape that would
        make a guessing implementation report a mutation that never happened.

        The primary repository's own artifact is registered alongside it and is
        not checked either, which is the design's stated cost: once a root cannot
        be established as one repository's checkout, `lint` resolves nothing
        rather than resolving the half it could guess at.
        """

        h = self.harness()
        self.registered_document(
            h,
            "integrity-primary-repo",
            h.base_refs,
            relative_path="docs/impl-guides/integrity-primary-repo.md",
            text="# the primary repository's receipt\n",
        )
        other_refs = ref_set("repo-mobile", "app", "integrity-other-repo")
        h.register_repository("repo-mobile", "github.com/acme/mobile", other_refs)
        artifact_id, document = self.registered_document(
            h,
            "integrity-other-repo",
            other_refs,
            relative_path="docs/audits/code-review-report-v4.md",
            text="# the mobile repository's report\n",
        )
        document.write_text(
            "# this checkout's own file at the same path\n", encoding="utf-8"
        )
        result = lint(h.root)
        self.assertEqual(
            [],
            self.document_warnings(result),
            f"{artifact_id} is not checkable from this root",
        )
        self.assertEqual(0, result["document_integrity"]["verified"])
        self.assertEqual(
            len(load_graph(h.root).artifacts),
            result["document_integrity"]["other_repository"],
        )
        self.assertGreater(result["document_integrity"]["other_repository"], 1)

    def test_the_census_accounts_for_every_registered_artifact(self) -> None:
        """Assert the direction, not a count: a ledger only ever grows.

        Every artifact lands in exactly one bucket, so the census sums to the
        number of registered artifacts whatever that number becomes. A hard-coded
        total would be a measurement of one tree rather than the invariant.
        """

        h = self.harness()
        self.registered_document(
            h,
            "integrity-census-present",
            h.base_refs,
            relative_path="docs/impl-guides/integrity-census-present.md",
            text="# present and matching\n",
        )
        _absent_id, absent = self.registered_document(
            h,
            "integrity-census-absent",
            h.base_refs,
            relative_path="docs/impl-guides/integrity-census-absent.md",
            text="# about to be archived\n",
        )
        absent.unlink()
        result = lint(h.root)
        census = result["document_integrity"]
        self.assertEqual(len(load_graph(h.root).artifacts), sum(census.values()))
        self.assertEqual(
            {"verified", "mutated", "unavailable", "other_repository"}, set(census)
        )

    def test_a_mutation_is_reported_on_an_ambiguous_graph_too(self) -> None:
        """A divergent frontier and a mutated document are independent facts.

        The census is computed once, before the status branches, so an operator
        reconciling a fork still learns that an artifact's bytes moved. Losing
        the report exactly when the graph is in trouble would be the worst time
        to lose it.
        """

        h = self.harness()
        artifact_id, document = self.registered_document(
            h,
            "integrity-ambiguous",
            h.base_refs,
            relative_path="docs/impl-guides/integrity-ambiguous.md",
            text="# integration receipt\n",
        )
        document.write_text("# edited after registration\n", encoding="utf-8")
        common_parent = h.heads
        for branch in ("aaa", "zzz"):
            h.unchecked(
                f"evt-{branch}-integrity-fork",
                "case_opened",
                {
                    "case_id": f"case-{branch}-integrity-fork",
                    "fingerprint": digest(f"integrity fork {branch}"),
                    "title": "a fork raised beside a mutated artifact",
                    "history_incomplete": False,
                },
                parents=common_parent,
            )
        result = lint(h.root)
        self.assertEqual("ambiguous", result["status"])
        self.assertIn(f"ARTIFACT_BYTES_MUTATED:{artifact_id}", result["warnings"])
        self.assertEqual(1, result["document_integrity"]["mutated"])

    def test_the_cli_surfaces_the_warning_and_the_census(self) -> None:
        h = self.harness()
        artifact_id, document = self.registered_document(
            h,
            "integrity-cli",
            h.base_refs,
            relative_path="docs/impl-guides/integrity-cli.md",
            text="# integration receipt\n",
        )
        document.write_text("# integration receipt.\n", encoding="utf-8")
        exit_code, output = run_cli("lint", "--root", str(h.root))
        payload = json.loads(output)
        self.assertEqual(
            0, exit_code, "a mutated document must not make the lint subcommand fail"
        )
        self.assertIn(f"ARTIFACT_BYTES_MUTATED:{artifact_id}", payload["warnings"])
        self.assertEqual(1, payload["document_integrity"]["mutated"])


@unittest.skipUnless(shutil.which("git"), "Git is required")
class BoundRevisionDocumentIntegrityTests(unittest.TestCase):
    """Modern artifact checks read immutable Git blobs, never the worktree."""

    repo_id = "repo-bound"
    repo_key = "github.com/acme/bound"
    component = "toolkit"

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="lineage-bound-bytes-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / "docs").mkdir()
        self.document = self.root / "docs" / "report.md"
        self.document.write_bytes(b"# Bound report\n")
        # Keep this fixture on the legacy event-file storage plane.  The
        # document reader is deliberately a real Git checkout, while the
        # artifact writer below models old invalid registrations that predate
        # the sidecar's strict finalization route.
        init_ledger(
            self.root,
            project_id="project-bound",
            project_key="acme/bound",
            initiative_id="initiative-bound",
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            initial_ref_set=ref_set(self.repo_id, self.component, "bound-root"),
        )
        self.git("init", "-q")
        self.git("add", "docs/report.md", ".review-lineage")
        self.git("commit", "-qm", "bound source")
        self.bound_refs = current_git_ref_set(
            self.root, repo_id=self.repo_id, component=self.component
        )

    def git(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                "git",
                "-C",
                str(self.root),
                "-c",
                "user.name=Lineage Tests",
                "-c",
                "user.email=lineage-tests@example.invalid",
                "-c",
                "commit.gpgsign=false",
                *args,
            ],
            check=True,
            capture_output=True,
            text=True,
        )

    def scope(self, refs: list[dict[str, str]]) -> list[dict[str, str]]:
        return [
            {"repo_id": ref["repo_id"], "component": ref["component"]} for ref in refs
        ]

    def event(
        self, event_id: str, event_type: str, payload: dict[str, Any]
    ) -> dict[str, Any]:
        return {
            "event_id": event_id,
            "event_type": event_type,
            "project": {
                "project_id": "project-bound",
                "project_key": "acme/bound",
                "initiative_id": "initiative-bound",
            },
            "scope": self.scope(self.bound_refs),
            "payload": payload,
        }

    def register(
        self,
        prefix: str,
        *,
        locator_path: str,
        artifact_file: Path,
        document_ref_set: list[dict[str, str]] | None = None,
    ) -> str:
        target_refs = document_ref_set or self.bound_refs
        run_id = f"run-{prefix}"
        artifact_id = f"artifact-{prefix}"
        append_event(
            self.root,
            self.event(
                f"evt-run-{prefix}",
                "run_recorded",
                {
                    "run_id": run_id,
                    "run_type": "implementation",
                    "ref_set": self.bound_refs,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
            ),
            graph_heads(self.root),
        )
        register_finalized_artifact(
            self.root,
            self.event(
                f"evt-artifact-{prefix}",
                "artifact_registered",
                {
                    "artifact_id": artifact_id,
                    "artifact_type": "implementation_report",
                    "document_ref": (
                        f"repo:{self.repo_key}@{target_refs[0]['head']}:{locator_path}"
                    ),
                    "content_digest": file_digest(artifact_file),
                    "ref_set": self.bound_refs,
                    "document_ref_set": target_refs,
                    "run_id": run_id,
                    "based_on": [],
                },
            ),
            graph_heads(self.root),
            artifact_file,
        )
        return artifact_id

    def test_dirty_worktree_cannot_replace_the_bytes_at_the_bound_revision(
        self,
    ) -> None:
        artifact_id = self.register(
            "bound-worktree", locator_path="docs/report.md", artifact_file=self.document
        )
        self.document.write_bytes(b"# Edited only in the worktree\n")

        result = lint(self.root)

        self.assertEqual("complete", result["status"])
        self.assertEqual([], self.document_warnings(result))
        self.assertEqual(1, result["artifact_binding_integrity"]["verified_bytes"])
        row = result["artifact_bindings"][0]
        self.assertEqual(artifact_id, row["artifact_id"])
        self.assertEqual("bound_revision", row["verification_mode"])
        self.assertEqual("verified_bytes", row["integrity"])

    @staticmethod
    def document_warnings(result: dict[str, Any]) -> list[str]:
        return [
            warning
            for warning in result["warnings"]
            if warning.startswith("ARTIFACT_BYTES_MUTATED:")
        ]

    def test_bound_statuses_distinguish_missing_digest_mismatch_and_unavailable_repository(
        self,
    ) -> None:
        missing_file = self.root / "scratch-missing.md"
        missing_file.write_bytes(b"# Missing at the bound revision\n")
        missing = self.register(
            "bound-missing",
            locator_path="docs/absent.md",
            artifact_file=missing_file,
        )
        mismatched_file = self.root / "scratch-mismatch.md"
        mismatched_file.write_bytes(b"# Different finalized bytes\n")
        mismatched = self.register(
            "bound-mismatch",
            locator_path="docs/report.md",
            artifact_file=mismatched_file,
        )
        unavailable_file = self.root / "scratch-unavailable.md"
        unavailable_file.write_bytes(b"# Revision object is not local\n")
        unavailable_refs = [
            {**self.bound_refs[0], "head": git_ref("bound-revision-unavailable")}
        ]
        unavailable = self.register(
            "bound-unavailable",
            locator_path="docs/report.md",
            artifact_file=unavailable_file,
            document_ref_set=unavailable_refs,
        )

        result = lint(self.root)
        by_id = {row["artifact_id"]: row for row in result["artifact_bindings"]}

        self.assertEqual("missing_at_bound_revision", by_id[missing]["integrity"])
        self.assertEqual("digest_mismatch", by_id[mismatched]["integrity"])
        self.assertEqual("unavailable_repository", by_id[unavailable]["integrity"])
        self.assertEqual(
            1, result["artifact_binding_integrity"]["missing_at_bound_revision"]
        )
        self.assertEqual(1, result["artifact_binding_integrity"]["digest_mismatch"])
        self.assertEqual(
            1, result["artifact_binding_integrity"]["unavailable_repository"]
        )
        self.assertEqual(
            [f"ARTIFACT_BYTES_MUTATED:{mismatched}"], self.document_warnings(result)
        )


class UnadmittedFindingsCensusTests(unittest.TestCase):
    """A finding written into a registered artifact but never admitted.

    The state this closes was real and silent: `/impl-verify` observed five
    findings, wrote them into two registered `verification_report` artifacts,
    and could not admit them.  The rows existed, were bound to immutable bytes,
    and were on the graph in no form at all — `project-cases` could not see
    them, no event carried their text, and their only pointer was a paragraph
    in `CLAUDE.md`, inside the section whose own preamble mandates deleting it.
    Nothing could answer "does this artifact hold rows the graph has no case
    for", so "already admitted?" was answered from memory.

    `lint` already re-reads every registered document to compare its bytes, so
    the question is answered on a walk that was happening anyway.  The answer is
    a **warning and never an error**: an unadmitted finding is a fact about work
    in progress, not a defect in the ledger, and a run that writes its report
    and admits a moment later must not fail its own postflight in between.
    """

    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    def registered_document(
        self,
        h: LedgerHarness,
        prefix: str,
        *,
        relative_path: str,
        text: str,
        artifact_type: str,
        run_type: str,
    ) -> tuple[str, str, str]:
        """Register an artifact whose document really sits at its locator's path.

        The findings scan can only read a document it can resolve, so — like
        the byte check beside it — these tests need the arrangement
        `LedgerHarness.run_and_artifact` deliberately does not build.  Returns
        the run ID, the artifact ID and the artifact's bound digest, because
        `ingest_findings` needs all three.
        """

        document = h.root.joinpath(*relative_path.split("/"))
        document.parent.mkdir(parents=True, exist_ok=True)
        document.write_text(text, encoding="utf-8")
        refs = h.base_refs
        run_id = f"run-{prefix}"
        artifact_id = f"artifact-{prefix}"
        h.append(
            f"evt-run-{prefix}",
            "run_recorded",
            {
                "run_id": run_id,
                "run_type": run_type,
                "ref_set": refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
            scope=h.scope(refs),
        )
        content_digest = file_digest(document)
        register_finalized_artifact(
            h.root,
            h.raw_event(
                f"evt-artifact-{prefix}",
                "artifact_registered",
                {
                    "artifact_id": artifact_id,
                    "artifact_type": artifact_type,
                    "document_ref": (
                        f"repo:{h.graph.repositories[refs[0]['repo_id']]['repo_key']}"
                        f"@{refs[0]['head']}:{relative_path}"
                    ),
                    "content_digest": content_digest,
                    "ref_set": refs,
                    "run_id": run_id,
                    "based_on": [],
                },
                scope=h.scope(refs),
            ),
            h.heads,
            document,
        )
        return run_id, artifact_id, content_digest

    @staticmethod
    def findings_document(rows: list[tuple[str, str, str, str]]) -> str:
        header = "| # | Type | Severity | Location | Problem | Recommendation |\n"
        separator = "|---|------|----------|----------|---------|----------------|\n"
        body = "".join(
            f"| {number} | {type_} | {severity} | {location} | {problem} | do the thing |\n"
            for number, (type_, severity, location, problem) in enumerate(rows, start=1)
        )
        return (
            "# report\n\n## Findings\n\n"
            + header
            + separator
            + body
            + "\n## Recommendation\n\nDone.\n"
        )

    def admit(
        self,
        h: LedgerHarness,
        artifact_id: str,
        digest_value: str,
        run_id: str,
        numbers: list[int],
    ) -> None:
        ingest_findings(
            h.root,
            project_id=h.project["project_id"],
            project_key=h.project["project_key"],
            artifact_id=artifact_id,
            artifact_digest=digest_value,
            run_id=run_id,
            findings=[
                {
                    "producer_key": finding_producer_key(artifact_id, number),
                    "fingerprint": review_case_fingerprint(
                        "impl-verify", {"row": number}
                    ),
                    "title": f"row {number}",
                }
                for number in numbers
            ],
            expected_graph_heads=list(h.heads),
        )

    @staticmethod
    def unadmitted_warnings(result: dict[str, Any]) -> list[str]:
        return [
            warning
            for warning in result["warnings"]
            if warning.startswith("ARTIFACT_FINDINGS_UNADMITTED:")
        ]

    def test_three_rows_with_one_admitted_report_the_other_two_by_row_number(
        self,
    ) -> None:
        h = self.harness()
        run_id, artifact_id, digest_value = self.registered_document(
            h,
            "unadmitted-three",
            relative_path="docs/impl-guides/unadmitted-three.md",
            artifact_type="verification_report",
            run_type="verification",
            text=self.findings_document(
                [
                    (
                        "Contract gap",
                        "⚠️ medium",
                        "`lineage/model.py`",
                        "the first problem",
                    ),
                    (
                        "Process defect",
                        "💡 low",
                        "`references/lineage-v4.md`",
                        "the second problem",
                    ),
                    (
                        "Clock defect",
                        "⚠️ medium",
                        "`lineage/cli.py`",
                        "the third problem",
                    ),
                ]
            ),
        )
        self.admit(h, artifact_id, digest_value, run_id, [2])

        result = lint(h.root)
        self.assertEqual("complete", result["status"], result)
        self.assertEqual(
            [f"ARTIFACT_FINDINGS_UNADMITTED:{artifact_id}"],
            self.unadmitted_warnings(result),
        )
        self.assertEqual(1, result["unadmitted_findings"]["rows_unadmitted"])
        # By row number, not only a count: the whole point is reaching the row.
        self.assertEqual(
            [1, 3], [row["row_number"] for row in result["unadmitted_findings_rows"]]
        )

    def test_admitting_every_row_leaves_no_warning_and_a_clean_bucket(self) -> None:
        h = self.harness()
        run_id, artifact_id, digest_value = self.registered_document(
            h,
            "unadmitted-none",
            relative_path="docs/impl-guides/unadmitted-none.md",
            artifact_type="verification_report",
            run_type="verification",
            text=self.findings_document(
                [("Contract gap", "⚠️ medium", "`lineage/model.py`", "the only problem")]
            ),
        )
        self.admit(h, artifact_id, digest_value, run_id, [1])

        result = lint(h.root)
        self.assertEqual("complete", result["status"], result)
        self.assertEqual([], self.unadmitted_warnings(result))
        self.assertEqual([], result["unadmitted_findings_rows"])
        # Told apart from "scanned nothing" by the bucket, not by the silence.
        self.assertEqual(1, result["unadmitted_findings"]["all_rows_admitted"])
        self.assertEqual(0, result["unadmitted_findings"]["rows_unadmitted"])

    def test_an_unadmitted_row_keeps_lint_complete(self) -> None:
        # The load-bearing half of the design: this is a fact about work, not a
        # defect in the ledger. A run that writes its report and admits a moment
        # later would otherwise fail its own postflight in between.
        h = self.harness()
        self.registered_document(
            h,
            "unadmitted-complete",
            relative_path="docs/impl-guides/unadmitted-complete.md",
            artifact_type="implementation_report",
            run_type="implementation",
            text=self.findings_document(
                [("Contract gap", "⚠️ medium", "`lineage/cli.py`", "never admitted")]
            ),
        )
        result = lint(h.root)
        self.assertEqual("complete", result["status"], result)
        self.assertEqual([], result["errors"])
        self.assertEqual(1, len(result["unadmitted_findings_rows"]))

    def test_a_guide_is_not_scanned_even_when_its_bytes_hold_a_findings_table(
        self,
    ) -> None:
        """A plan states intent nobody observed against code.

        The guide's document here holds a findings table in the exact shape the
        parser reads, and it sits at a locator that resolves — so the only thing
        standing between it and a fabricated case is the type check.  Its cards
        are not findings, and the boundary must not erode into "well, it parsed".
        """

        h = self.harness()
        run_id, source_id, digest_value = self.registered_document(
            h,
            "unadmitted-guide-source",
            relative_path="docs/impl-guides/unadmitted-guide-source.md",
            artifact_type="verification_report",
            run_type="verification",
            text=self.findings_document(
                [("Contract gap", "⚠️ medium", "`lineage/model.py`", "a real finding")]
            ),
        )
        self.admit(h, source_id, digest_value, run_id, [1])
        case_ids = sorted(load_graph(h.root).cases)

        guide_path = "docs/impl-guides/unadmitted-guide.md"
        document = h.root.joinpath(*guide_path.split("/"))
        document.write_text(
            self.findings_document(
                [
                    (
                        "Contract gap",
                        "⚠️ medium",
                        "`lineage/cli.py`",
                        "a card, not a finding",
                    )
                ]
            ),
            encoding="utf-8",
        )
        repo_key = h.graph.repositories[h.base_refs[0]["repo_id"]]["repo_key"]
        h.guide(
            "unadmitted-guide",
            h.base_refs,
            inputs=[source_id],
            case_ids=case_ids,
            document_ref=f"repo:{repo_key}@{h.base_refs[0]['head']}:{guide_path}",
            content_digest=file_digest(document),
        )

        result = lint(h.root)
        self.assertEqual("complete", result["status"], result)
        self.assertEqual(
            [], result["unadmitted_findings_rows"], "a guide's cards became findings"
        )
        self.assertEqual(1, result["unadmitted_findings"]["not_case_opening"])
        self.assertEqual(0, result["unadmitted_findings"]["rows_unadmitted"])
        # The guide's document really is readable and really does parse — so the
        # assertion above is about the type check, not about a failed read.
        self.assertEqual(
            2,
            result["document_integrity"]["verified"],
            "both documents resolved and matched",
        )
        self.assertEqual(
            PARSED, parse_findings_table(document.read_text(encoding="utf-8")).state
        )
        self.assertNotIn("guide", FINDINGS_TABLE_ARTIFACT_TYPES)

    def test_a_document_with_no_findings_section_is_zero_rows_and_not_an_error(
        self,
    ) -> None:
        # The common case by a wide margin: measured over this repository's own
        # `docs/`, 71 of 97 committed documents have no findings table at all.
        h = self.harness()
        self.registered_document(
            h,
            "unadmitted-absent-section",
            relative_path="docs/impl-guides/unadmitted-absent-section.md",
            artifact_type="verification_report",
            run_type="verification",
            text="# report\n\n## Recommendation\n\nNothing to see.\n",
        )
        result = lint(h.root)
        self.assertEqual("complete", result["status"], result)
        self.assertEqual([], result["errors"])
        self.assertEqual([], self.unadmitted_warnings(result))
        self.assertEqual(1, result["unadmitted_findings"]["no_findings_table"])

    def test_a_findings_section_saying_none_in_prose_opens_nothing(self) -> None:
        # What the 2026-07-28 verification reports actually do when they found
        # nothing: the word "None." as prose under the heading, no table.
        h = self.harness()
        self.registered_document(
            h,
            "unadmitted-none-prose",
            relative_path="docs/impl-guides/unadmitted-none-prose.md",
            artifact_type="verification_report",
            run_type="verification",
            text=(
                "# report\n\n## Findings (sorted by severity)\n\nNone. The round-wide findings are"
                " recorded once, elsewhere.\n\n## Case outcomes\n\n| Case | Attempts |\n|---|---|\n| c1 | 0 |\n"
            ),
        )
        result = lint(h.root)
        self.assertEqual("complete", result["status"], result)
        self.assertEqual([], result["unadmitted_findings_rows"])
        # And in particular the `## Case outcomes` table below it is not read as
        # a findings table: the section ends at the next heading.
        self.assertEqual(1, result["unadmitted_findings"]["no_findings_table"])

    def test_a_table_without_the_fingerprinted_columns_is_counted_not_skipped(
        self,
    ) -> None:
        # Collapsing this into `no_findings_table` would let a table full of
        # real findings report as "nothing here", which is the exact
        # detectable-but-not-detected shape this check exists to close.
        h = self.harness()
        self.registered_document(
            h,
            "unadmitted-columns",
            relative_path="docs/impl-guides/unadmitted-columns.md",
            artifact_type="review",
            run_type="review",
            text=(
                "# report\n\n## Findings (sorted by severity)\n\n"
                "| # | Area | Severity | Problem | Proposed Fix |\n"
                "|---|------|----------|---------|---------------|\n"
                "| 1 | 5 | medium | something | something else |\n"
            ),
        )
        result = lint(h.root)
        self.assertEqual("complete", result["status"], result)
        self.assertEqual(1, result["unadmitted_findings"]["columns_unreadable"])
        self.assertEqual([], result["unadmitted_findings_rows"])

    def test_an_absent_document_is_unavailable_in_both_censuses(self) -> None:
        # The choice stated where a reader meets it: a document that is not here
        # cannot be scanned, and "cannot be scanned" already has a name. It is
        # neither an error nor a warning, exactly as the byte check treats it.
        h = self.harness()
        document = h.root / "docs" / "impl-guides" / "unadmitted-absent-doc.md"
        self.registered_document(
            h,
            "unadmitted-absent-doc",
            relative_path="docs/impl-guides/unadmitted-absent-doc.md",
            artifact_type="verification_report",
            run_type="verification",
            text=self.findings_document(
                [("Contract gap", "⚠️ medium", "`a.py`", "archived away")]
            ),
        )
        # Archived, moved, or simply a worktree without `docs/` — the ordinary
        # states, which is why this must warn about nothing.
        document.unlink()
        result = lint(h.root)
        self.assertEqual("complete", result["status"], result)
        self.assertEqual([], result["warnings"])
        self.assertEqual([], result["unadmitted_findings_rows"])
        self.assertEqual(
            result["document_integrity"]["unavailable"],
            result["unadmitted_findings"]["unavailable"],
            "one file, one fact: the two censuses must not disagree about presence",
        )
        self.assertEqual(1, result["unadmitted_findings"]["unavailable"])

    def test_a_document_that_is_not_utf8_is_unavailable_rather_than_fatal(self) -> None:
        # Its bytes digest fine — `file_digest` never decodes — so this is the
        # one condition the byte check passes and the scan cannot. It resolves
        # to "cannot be scanned", which already has a name, rather than raising
        # out of a read-only linter.
        h = self.harness()
        document = h.root / "docs" / "impl-guides" / "unadmitted-binary.md"
        self.registered_document(
            h,
            "unadmitted-binary",
            relative_path="docs/impl-guides/unadmitted-binary.md",
            artifact_type="verification_report",
            run_type="verification",
            text="# placeholder\n",
        )
        document.write_bytes(b"## Findings\n\xff\xfe not utf-8 at all\n")
        result = lint(h.root)
        self.assertEqual("complete", result["status"], result)
        self.assertEqual(1, result["unadmitted_findings"]["unavailable"])
        # The byte check still sees it — and reports the edit, which is real.
        self.assertEqual(1, result["document_integrity"]["mutated"])
        self.assertEqual([], result["unadmitted_findings_rows"])

    def test_the_census_sums_to_every_registered_artifact(self) -> None:
        """The non-vacuity guard, in the shape `document_integrity` established.

        Two assertions, and both are needed.  The sum alone passes when the
        scanner resolves nothing at all — every artifact landing in one skip
        bucket sums just as well as every artifact being read.  The second
        assertion is what makes the first mean something: at least one artifact
        must have reached a *scanned* bucket, so a clean census is provably
        distinct from one that scanned nothing.
        """

        h = self.harness()
        self.registered_document(
            h,
            "unadmitted-sum-scanned",
            relative_path="docs/impl-guides/unadmitted-sum-scanned.md",
            artifact_type="verification_report",
            run_type="verification",
            text=self.findings_document(
                [("Contract gap", "⚠️ medium", "`lineage/model.py`", "a problem")]
            ),
        )
        # An artifact whose document is absent, so both a scanned and a skipped
        # bucket are populated and neither total is trivially the other.
        absent = h.root / "docs" / "impl-guides" / "unadmitted-sum-absent.md"
        self.registered_document(
            h,
            "unadmitted-sum-absent",
            relative_path="docs/impl-guides/unadmitted-sum-absent.md",
            artifact_type="review",
            run_type="review",
            text="# archived\n",
        )
        absent.unlink()
        result = lint(h.root)
        artifacts = result["counts"]["artifacts"]
        self.assertEqual(artifacts, sum(result["unadmitted_findings"].values()))
        self.assertEqual(artifacts, sum(result["document_integrity"].values()))
        scanned = (
            result["unadmitted_findings"]["all_rows_admitted"]
            + result["unadmitted_findings"]["rows_unadmitted"]
            + result["unadmitted_findings"]["no_findings_table"]
            + result["unadmitted_findings"]["columns_unreadable"]
        )
        self.assertGreater(
            scanned, 0, "the census sums correctly while having scanned nothing"
        )
        self.assertLess(
            scanned,
            artifacts,
            "no artifact reached a skip bucket; the partition is untested",
        )

    def test_the_census_still_partitions_when_no_document_is_checkable(self) -> None:
        """The `other_repository` branch of the partition, which the sum needs.

        Added because the sum test above could not reach this branch and a
        mutation proved it: deleting the `other_repository` increment left that
        test green.  A second registered repository makes the root
        un-establishable as any one checkout, so `lint` resolves *nothing* —
        which is precisely the state where "summed correctly" and "scanned
        something" must stay distinguishable.
        """

        h = self.harness()
        self.registered_document(
            h,
            "unadmitted-two-repos",
            relative_path="docs/impl-guides/unadmitted-two-repos.md",
            artifact_type="verification_report",
            run_type="verification",
            text=self.findings_document(
                [("Contract gap", "⚠️ medium", "`a.py`", "unreachable from here")]
            ),
        )
        other_refs = ref_set("repo-mobile", "app", "unadmitted-other-repo")
        h.register_repository("repo-mobile", "github.com/acme/mobile", other_refs)

        result = lint(h.root)
        artifacts = result["counts"]["artifacts"]
        self.assertEqual(artifacts, sum(result["unadmitted_findings"].values()))
        self.assertEqual(artifacts, result["unadmitted_findings"]["other_repository"])
        self.assertEqual(
            result["document_integrity"]["other_repository"],
            result["unadmitted_findings"]["other_repository"],
            "one file, one fact: the two censuses must not disagree about reachability",
        )
        # Nothing was scanned, and the census says so rather than looking clean.
        self.assertEqual(0, result["unadmitted_findings"]["all_rows_admitted"])
        self.assertEqual(0, result["unadmitted_findings"]["no_findings_table"])
        self.assertEqual([], result["unadmitted_findings_rows"])

    def test_the_scanned_types_are_derived_from_the_case_opening_set(self) -> None:
        """Containment, not equality — the direction that fails safe.

        `CASE_OPENING_ARTIFACT_TYPES` and a hand-listed copy of it are how this
        package has twice shipped two sets that disagreed.  Deriving by
        subtraction means a type added to the case-opening set is scanned from
        that moment on; asserting equality here would instead demand that this
        file be edited in the same commit, which is the coupling that failed.
        """

        self.assertLess(FINDINGS_TABLE_ARTIFACT_TYPES, CASE_OPENING_ARTIFACT_TYPES)
        self.assertEqual(
            {"proposal"}, CASE_OPENING_ARTIFACT_TYPES - FINDINGS_TABLE_ARTIFACT_TYPES
        )
        # Guard the derivation itself: were the subtraction ever to empty the
        # set, every assertion above would still pass while nothing was scanned.
        self.assertGreater(len(FINDINGS_TABLE_ARTIFACT_TYPES), 0)

    def test_each_reported_row_can_be_opened_without_searching_the_repository(
        self,
    ) -> None:
        # IMPL-2's whole subject: "nie trzeba było pamiętać gdzie w jakim pliku".
        h = self.harness()
        _, artifact_id, _ = self.registered_document(
            h,
            "unadmitted-reachable",
            relative_path="docs/impl-guides/unadmitted-reachable.md",
            artifact_type="verification_report",
            run_type="verification",
            text=self.findings_document(
                [("Contract gap", "⚠️ medium", "`lineage/model.py`", "reach me")]
            ),
        )
        (row,) = lint(h.root)["unadmitted_findings_rows"]
        self.assertEqual(artifact_id, row["artifact_id"])
        self.assertEqual(1, row["row_number"])
        self.assertEqual(finding_producer_key(artifact_id, 1), row["producer_key"])
        # The portable locator, not this checkout's path: it stays true elsewhere.
        self.assertEqual(
            load_graph(h.root).artifacts[artifact_id]["document_ref"],
            row["document_ref"],
        )
        self.assertTrue(
            row["document_ref"].endswith(":docs/impl-guides/unadmitted-reachable.md")
        )

    def test_the_cli_surfaces_the_unadmitted_warning_and_its_census(self) -> None:
        h = self.harness()
        _, artifact_id, _ = self.registered_document(
            h,
            "unadmitted-cli",
            relative_path="docs/impl-guides/unadmitted-cli.md",
            artifact_type="verification_report",
            run_type="verification",
            text=self.findings_document(
                [("Contract gap", "⚠️ medium", "`lineage/cli.py`", "surfaced")]
            ),
        )
        exit_code, output = run_cli("lint", "--root", str(h.root))
        payload = json.loads(output)
        self.assertEqual(
            0, exit_code, "an unadmitted finding must not make the lint subcommand fail"
        )
        self.assertIn(
            f"ARTIFACT_FINDINGS_UNADMITTED:{artifact_id}", payload["warnings"]
        )
        self.assertEqual(1, payload["unadmitted_findings"]["rows_unadmitted"])
        self.assertEqual(1, payload["unadmitted_findings_rows"][0]["row_number"])


class GitHeadResidualHardeningTests(unittest.TestCase):
    """Residual pointer-hygiene guards for Git source identity."""

    @staticmethod
    def _git(root: Path, *args: str) -> str:
        completed = subprocess.run(
            [
                "git",
                "-C",
                str(root),
                "-c",
                "user.name=lineage-test",
                "-c",
                "user.email=lineage-test@example.invalid",
                *args,
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        return completed.stdout.strip()

    def _repository_pair(self) -> tuple[Path, Path]:
        temporary = tempfile.TemporaryDirectory(prefix="lineage-git-residual-")
        self.addCleanup(temporary.cleanup)
        source = Path(temporary.name) / "source"
        foreign = Path(temporary.name) / "foreign"
        for root, text in ((source, "source\n"), (foreign, "foreign\n")):
            root.mkdir()
            self._git(root, "init", "-q")
            (root / "docs").mkdir()
            (root / "docs" / "report.md").write_text(text, encoding="utf-8")
            self._git(root, "add", "-A")
            self._git(root, "commit", "-qm", f"commit {root.name}")
        return source, foreign

    def test_every_git_head_raise_declares_a_closed_typed_status(self) -> None:
        source = (
            Path(__file__).resolve().parents[1] / "lineage" / "git_head.py"
        ).read_text(encoding="utf-8")
        raises = [
            node.exc
            for node in ast.walk(ast.parse(source))
            if isinstance(node, ast.Raise)
            and isinstance(node.exc, ast.Call)
            and isinstance(node.exc.func, ast.Name)
            and node.exc.func.id == "GitHeadError"
        ]
        self.assertTrue(raises, "the raise-site inventory must not be vacuous")
        statuses = []
        for call in raises:
            values = [
                keyword.value for keyword in call.keywords if keyword.arg == "status"
            ]
            self.assertEqual(1, len(values), ast.unparse(call))
            self.assertIsInstance(values[0], ast.Constant, ast.unparse(call))
            status = values[0].value
            self.assertIn(status, {"stale", "unavailable", "invalid"})
            statuses.append(status)
        self.assertEqual(
            {"stale", "unavailable", "invalid"},
            set(statuses),
            "the inventory must exercise every CLI status the Git boundary emits",
        )

    def test_cli_routes_typed_status_not_a_diagnostic_substring(self) -> None:
        completed = subprocess.CompletedProcess(
            ["git", "rev-parse", "HEAD"],
            128,
            stdout="",
            stderr="fatal: foreign host said DIRTY although this is not a tree state\n",
        )
        with (
            mock.patch.object(git_head.subprocess, "run", return_value=completed),
            self.assertRaises(GitHeadError) as refusal,
        ):
            git_head._git("/private/source", "rev-parse", "HEAD")
        self.assertEqual("unavailable", refusal.exception.status)
        self.assertIn("DIRTY", str(refusal.exception))

        cases = (
            (
                refusal.exception,
                "unavailable",
                lineage_cli.EXIT_BY_STATUS["unavailable"],
            ),
            (
                GitHeadError("GIT_TREE_DIRTY:1:docs/report.md", status="stale"),
                "stale",
                lineage_cli.EXIT_BY_STATUS["stale"],
            ),
        )
        for refusal, status, exit_code in cases:
            with self.subTest(status=status):
                captured = io.StringIO()
                with (
                    mock.patch.object(
                        lineage_cli,
                        "current_git_ref_set",
                        side_effect=refusal,
                    ),
                    contextlib.redirect_stdout(captured),
                ):
                    ref_set, actual_exit_code = lineage_cli.derive_git_source_ref_set(
                        "/private/source",
                        {"repo_id": "repo-source", "component": "toolkit"},
                    )
                result = json.loads(captured.getvalue())
                self.assertIsNone(ref_set)
                self.assertEqual(exit_code, actual_exit_code)
                self.assertEqual(status, result["status"])
                self.assertEqual(str(refusal), result["reasons"][0])

    def test_live_ingress_checks_one_exact_repository_component_pair(self) -> None:
        source, _ = self._repository_pair()
        repository_id = "repo-source"
        component = "toolkit"
        refs = current_git_ref_set(source, repo_id=repository_id, component=component)
        head = refs[0]["head"]

        require_ref_set_matches_git(
            source, refs, repo_id=repository_id, component=component
        )
        for changed, reason in (
            ({"repo_id": "repo-foreign"}, "SOURCE_REF_SET_REPOSITORY_MISMATCH"),
            ({"component": "foreign-component"}, "SOURCE_REF_SET_COMPONENT_MISMATCH"),
        ):
            with self.subTest(reason=reason):
                with self.assertRaises(GitHeadError) as refusal:
                    require_ref_set_matches_git(
                        source,
                        [{**refs[0], **changed}],
                        repo_id=repository_id,
                        component=component,
                    )
                self.assertEqual(reason, str(refusal.exception))
                self.assertEqual("invalid", refusal.exception.status)

        def ingest(
            ref_set: list[dict[str, Any]], claimed_component: str
        ) -> dict[str, Any]:
            return ingest_review(
                source,
                source_ref_set=ref_set,
                artifact_file=source / "docs" / "report.md",
                project_id="project-source",
                project_key="example/source",
                repo_id=repository_id,
                repo_key="github.com/example/source",
                component=claimed_component,
                review_run_id=f"run-{claimed_component}",
                artifact_id=f"artifact-{claimed_component}",
                document_ref=(f"repo:github.com/example/source@{head}:docs/report.md"),
                findings=[],
                expected_graph_heads="GENESIS",
            )

        for changed, reason in (
            ({"repo_id": "repo-foreign"}, "SOURCE_REF_SET_REPOSITORY_MISMATCH"),
            ({"component": "foreign-component"}, "SOURCE_REF_SET_COMPONENT_MISMATCH"),
        ):
            with self.subTest(live_reason=reason):
                refused = ingest([{**refs[0], **changed}], component)
                self.assertEqual("invalid", refused["status"])
                self.assertFalse(refused["appended"])
                self.assertEqual([reason], refused["reasons"])

        admitted = ingest(refs, component)
        self.assertEqual("complete", admitted["status"], admitted)
        self.assertTrue(admitted["appended"])

    def test_complete_selector_filter_preserves_the_source_head(self) -> None:
        selector_values = {
            "GIT_DIR": "/private/foreign/.git",
            "GIT_WORK_TREE": "/private/foreign",
            "GIT_INDEX_FILE": "/private/foreign/index",
            "GIT_COMMON_DIR": "/private/foreign/.git",
            "GIT_NAMESPACE": "foreign",
            "GIT_OBJECT_DIRECTORY": "/private/foreign/objects",
            "GIT_ALTERNATE_OBJECT_DIRECTORIES": "/private/foreign/alternate",
            "GIT_CEILING_DIRECTORIES": "/private/foreign",
            "GIT_DISCOVERY_ACROSS_FILESYSTEM": "1",
            "GIT_CONFIG_COUNT": "38",
            "GIT_CONFIG_KEY_37": "core.worktree",
            "GIT_CONFIG_VALUE_37": "/private/foreign",
            "GIT_CONFIG_PARAMETERS": "'core.worktree=/private/foreign'",
            "GIT_CONFIG_GLOBAL": "/private/foreign/config",
            "GIT_CONFIG_SYSTEM": "/private/foreign/system-config",
        }
        retained = {
            "HOME": "/private/home-for-git",
            "PATH": "/private/git-bin",
            "LC_ALL": "C",
            "LINEAGE_GIT_TEST_CONTEXT": "kept",
        }
        with mock.patch.dict(os.environ, {**selector_values, **retained}, clear=True):
            isolated = git_head._isolated_git_environment()
        for key in selector_values:
            self.assertNotIn(key, isolated)
        for key, value in retained.items():
            self.assertEqual(value, isolated[key])

        source, foreign = self._repository_pair()
        expected_head = self._git(source, "rev-parse", "HEAD")
        foreign_git_directory = str(foreign / ".git")
        foreign_objects = str(foreign / ".git" / "objects")
        vectors = (
            ("GIT_DIR", {"GIT_DIR": foreign_git_directory}),
            ("GIT_WORK_TREE", {"GIT_WORK_TREE": str(foreign)}),
            ("GIT_INDEX_FILE", {"GIT_INDEX_FILE": str(foreign / ".git" / "index")}),
            ("GIT_COMMON_DIR", {"GIT_COMMON_DIR": foreign_git_directory}),
            ("GIT_NAMESPACE", {"GIT_NAMESPACE": "foreign"}),
            ("GIT_OBJECT_DIRECTORY", {"GIT_OBJECT_DIRECTORY": foreign_objects}),
            (
                "GIT_ALTERNATE_OBJECT_DIRECTORIES",
                {"GIT_ALTERNATE_OBJECT_DIRECTORIES": foreign_objects},
            ),
            (
                "GIT_CEILING_DIRECTORIES",
                {"GIT_CEILING_DIRECTORIES": str(source.parent)},
            ),
            (
                "GIT_DISCOVERY_ACROSS_FILESYSTEM",
                {"GIT_DISCOVERY_ACROSS_FILESYSTEM": "1"},
            ),
            (
                "GIT_CONFIG_COUNT + sparse key/value",
                {
                    "GIT_CONFIG_COUNT": "38",
                    "GIT_CONFIG_KEY_37": "core.worktree",
                    "GIT_CONFIG_VALUE_37": str(foreign),
                },
            ),
            (
                "GIT_CONFIG_PARAMETERS",
                {"GIT_CONFIG_PARAMETERS": f"'core.worktree={foreign}'"},
            ),
            (
                "GIT_CONFIG_GLOBAL",
                {"GIT_CONFIG_GLOBAL": str(foreign / ".git" / "config")},
            ),
            (
                "GIT_CONFIG_SYSTEM",
                {"GIT_CONFIG_SYSTEM": str(foreign / ".git" / "config")},
            ),
        )
        for label, injection in vectors:
            with (
                self.subTest(vector=label),
                mock.patch.dict(os.environ, injection, clear=False),
            ):
                resolved = current_git_ref_set(
                    source, repo_id="repo-source", component="toolkit"
                )
                self.assertEqual(f"git:{expected_head}", resolved[0]["head"])


class FindingsTableParserTests(unittest.TestCase):
    """The parser, checked against this repository's own committed documents.

    Synthetic tables prove a parser reads what its author imagined.  These pin
    it against files that are in git, were registered on the real ledger, and
    whose rows opened cases whose IDs are written down in this repository's own
    guides — so a normalization that drifts from the one that actually admitted
    them fails here rather than in a year's silent under-reporting.
    """

    DOCS = Path(__file__).resolve().parents[1] / "docs" / "impl-guides"
    # The one committed findings row containing an escaped pipe.
    ESCAPED_PIPE_DOCUMENT = DOCS / "v5-process-verify-art_pd_v5p_verify_20260728.md"

    def test_an_escaped_pipe_in_a_real_committed_row_parses_as_one_cell(self) -> None:
        table = parse_findings_table(
            self.ESCAPED_PIPE_DOCUMENT.read_text(encoding="utf-8")
        )
        self.assertEqual(PARSED, table.state)
        row = table.rows[0]
        self.assertEqual(1, row.row_number)
        # Seven columns, not eight: the `\|` inside the Problem cell is content.
        self.assertEqual(
            [
                "#",
                "Type",
                "Severity",
                "Source",
                "Location",
                "Problem",
                "Recommendation",
            ],
            list(row.cells),
        )
        self.assertIn(r"--sort=-version:refname \| head -1", row.cells["Problem"])
        # The neighbouring cells are intact, which is what a mis-split destroys.
        self.assertEqual("Release-step gap", row.cells["Type"])
        self.assertEqual("holistic", row.cells["Source"])
        self.assertEqual(
            "`version.txt`; `CHANGELOG.md`; git tags", row.cells["Location"]
        )
        # A naive split on every pipe would have produced one cell more.
        raw = self.ESCAPED_PIPE_DOCUMENT.read_text(encoding="utf-8").splitlines()
        header_index = next(
            i
            for i, line in enumerate(raw)
            if line.startswith("| # | Type | Severity | Source |")
        )
        self.assertEqual(8, len(raw[header_index + 2].strip().strip("|").split("|")))
        self.assertEqual(7, len(split_table_row(raw[header_index + 2])))

    def test_the_normalization_reproduces_cases_admitted_on_2026_07_29(self) -> None:
        """The parser and `review_case_fingerprint` agree, proved by case ID.

        Every one of these five cases is on this repository's ledger, admitted
        on 2026-07-29 from the two verification reports named below.  A case ID
        is `"case_" + sha256(fingerprint)[:24]`, so reproducing the ID end to
        end from the committed bytes proves the whole chain: the cell split, the
        trim, the lowercasing, the four-column selection and the producer.

        This is also what pins the escaped pipe.  `case_37e0b5cce794ca5901964b22`
        comes from the one row containing `\\|`, and it reproduces **only** when
        those two characters are kept verbatim — unescaping them to a bare pipe
        yields a different fingerprint, and the row that is admitted would be
        reported unadmitted forever.
        """

        expected = {
            "v5-process-verify-art_pd_v5p_verify_20260728.md": [
                (1, "case_37e0b5cce794ca5901964b22"),
                (2, "case_2b2500b718c6d3c90f70ab52"),
                (3, "case_7c7c1489131de208f998f70c"),
                (4, "case_c25f6650f2b5f0a740705e2a"),
            ],
            "pc-process-verify-art_pd_pcp_verify_20260728.md": [
                (1, "case_f2fd8b33bf4217d8309b2f49")
            ],
        }
        for name, rows in expected.items():
            table = parse_findings_table((self.DOCS / name).read_text(encoding="utf-8"))
            self.assertEqual(PARSED, table.state, name)
            by_number = {row.row_number: row for row in table.rows}
            for row_number, case_id in rows:
                with self.subTest(document=name, row=row_number):
                    fingerprint = review_case_fingerprint(
                        "impl-verify", by_number[row_number].normalized
                    )
                    derived = (
                        "case_"
                        + hashlib.sha256(fingerprint.encode("utf-8")).hexdigest()[:24]
                    )
                    self.assertEqual(case_id, derived)

    def test_the_normalized_object_is_exactly_the_four_contract_columns(self) -> None:
        table = parse_findings_table(
            (self.DOCS / "v5-process-verify-art_pd_v5p_verify_20260728.md").read_text(
                "utf-8"
            )
        )
        self.assertEqual(
            ("type", "severity", "location", "problem"), FINGERPRINTED_COLUMNS
        )
        for row in table.rows:
            self.assertEqual(set(FINGERPRINTED_COLUMNS), set(row.normalized))
            for value in row.normalized.values():
                self.assertEqual(value, value.strip().lower())
        # The row number and the recommendation stay out of the fingerprint, so
        # a re-measurement that changes a number does not open a second case.
        self.assertNotIn("recommendation", table.rows[0].normalized)

    def test_duplicate_normalized_required_headers_are_unreadable(self) -> None:
        """A duplicate must fail before one consumer can choose another cell."""

        displayed = {
            "type": "Type",
            "severity": "Severity",
            "location": "Location",
            "problem": "Problem",
        }
        for duplicate in FINGERPRINTED_COLUMNS:
            with self.subTest(duplicate=duplicate):
                header = list(displayed.values())
                position = header.index(displayed[duplicate])
                # This is the same heading after the parser's case/whitespace
                # normalization, rather than merely a byte-identical duplicate.
                header.insert(position + 1, f" {displayed[duplicate].upper()} ")
                row = ["Contract gap", "medium", "`lineage/x.py`", "real"]
                row.insert(position + 1, "conflicting value")
                table = parse_findings_table(
                    "\n".join(
                        [
                            "## Findings",
                            "",
                            "| " + " | ".join(header) + " |",
                            "| " + " | ".join("---" for _ in header) + " |",
                            "| " + " | ".join(row) + " |",
                        ]
                    )
                )

                self.assertEqual(COLUMNS_UNREADABLE, table.state)
                self.assertEqual((), table.rows)

    def test_unique_normalized_required_headers_still_parse(self) -> None:
        table = parse_findings_table(
            "## Findings\n\n"
            "| TYPE | severity | Location | problem | Recommendation |\n"
            "|---|---|---|---|---|\n"
            "| Contract gap | medium | `lineage/x.py` | real | fix it |\n"
        )

        self.assertEqual(PARSED, table.state)
        self.assertEqual(
            {
                "type": "contract gap",
                "severity": "medium",
                "location": "`lineage/x.py`",
                "problem": "real",
            },
            table.rows[0].normalized,
        )

    def test_a_prose_only_findings_section_yields_no_table(self) -> None:
        for name in (
            "pc-verify-findings-art_pd_pcv_verify_20260728.md",
            "v5-verify-findings-art_pd_v5v_verify_20260728.md",
        ):
            with self.subTest(document=name):
                table = parse_findings_table(
                    (self.DOCS / name).read_text(encoding="utf-8")
                )
                self.assertEqual(NO_FINDINGS_TABLE, table.state)
                self.assertEqual((), table.rows)

    def test_the_producer_key_matches_the_scheme_the_contract_fixes(self) -> None:
        self.assertEqual("art_x:finding-1", finding_producer_key("art_x", 1))
        self.assertEqual("art_x:finding-12", finding_producer_key("art_x", 12))

    def test_a_row_too_short_to_carry_the_columns_is_counted_but_not_returned(
        self,
    ) -> None:
        # `| None. |` is a sentence someone wrote in a table, not an
        # observation. Counting it keeps the later row numbers equal to the
        # document's own, which is what the graph's producer keys were built on.
        table = parse_findings_table(
            "## Findings\n\n"
            "| # | Type | Severity | Location | Problem |\n"
            "|---|------|----------|----------|---------|\n"
            "| None. |\n"
            "| 2 | Contract gap | medium | `a.py` | real |\n"
        )
        self.assertEqual(PARSED, table.state)
        self.assertEqual([2], [row.row_number for row in table.rows])

    def test_a_findings_heading_with_no_table_at_all_is_not_an_error(self) -> None:
        table = parse_findings_table(
            "## Findings\n\nNone.\n\n## Next\n\n| a | b |\n|---|---|\n| 1 | 2 |\n"
        )
        self.assertEqual(NO_FINDINGS_TABLE, table.state)

    def test_a_pipe_line_with_no_separator_under_it_is_not_read_as_a_table(
        self,
    ) -> None:
        # A prose line or a fenced example that happens to start with `|` must
        # not be mistaken for a header; a Markdown table is header *plus*
        # separator, and only the pair makes one.
        table = parse_findings_table(
            "## Findings\n\n"
            "| this line looks like a table but nothing separates it\n\n"
            "| # | Type | Severity | Location | Problem |\n"
            "|---|------|----------|----------|---------|\n"
            "| 1 | Contract gap | medium | `a.py` | the real one |\n"
        )
        self.assertEqual(PARSED, table.state)
        self.assertEqual(1, len(table.rows))
        self.assertEqual("the real one", table.rows[0].cells["Problem"])

    def test_a_row_whose_fingerprinted_cells_are_all_empty_is_not_a_finding(
        self,
    ) -> None:
        table = parse_findings_table(
            "## Findings\n\n"
            "| # | Type | Severity | Location | Problem |\n"
            "|---|------|----------|----------|---------|\n"
            "| 1 |  |  |  |  |\n"
            "| 2 | Contract gap | medium | `a.py` | real |\n"
        )
        self.assertEqual([2], [row.row_number for row in table.rows])

    def test_a_cell_ending_in_an_escaped_pipe_keeps_its_trailing_escape(self) -> None:
        # The closing `|` of a row and an escaped `\|` that happens to sit at
        # the very end of the last cell are different characters, and stripping
        # the wrong one would silently corrupt the fingerprinted text.
        cells = split_table_row(r"| a | b\|")
        self.assertEqual(["a", r"b\|"], cells)

    def test_a_row_without_a_leading_pipe_still_splits(self) -> None:
        self.assertEqual(["a", "b", "c"], split_table_row("a | b | c"))


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
