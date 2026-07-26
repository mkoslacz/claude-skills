"""Adversarial V4 invariants added after the first graph-contract pass."""

from __future__ import annotations

import unittest

from lineage import GraphError, StaleGraphHead
from lineage.linter import lint
from lineage.model import append_verification_event, validate_document_ref
from lineage.resolver import resolve

from tests.lineage_test_support import LedgerHarness, digest, ref_set


class LineageV4HardeningTests(unittest.TestCase):
    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    def test_parallel_semantic_branches_are_order_independent_and_need_explicit_resolution(self) -> None:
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
                    {"case_id": shared, "states": {"outcome": "open", "work_state": "in_progress"}}
                ],
            },
            expected_heads=[duplicate_branch["event_id"], attempt_branch["event_id"]],
            scope=h.scope(h.base_refs),
        )
        self.assertEqual("complete", lint(h.root)["status"])
        gate = resolve(
            h.root,
            h.request(
                "start-impl",
                [shared],
                guide_artifact_id=guide,
                attempt_id="attempt-parallel-semantic",
                mode="resume",
                expected_head_set=h.base_refs,
            ),
        )
        self.assertEqual("complete", gate["status"])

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
                    {"case_id": shared, "states": {"outcome": "verified_resolved", "work_state": "implemented"}}
                ],
            },
            expected_heads=[duplicate_branch["event_id"], attempt_branch["event_id"]],
            scope=h.scope(h.base_refs),
        )
        self.assertEqual("ambiguous", lint(h.root)["status"])
        self.assertNotEqual("verified_resolved", h.graph.cases[shared]["outcome"])

    def test_verification_needs_matching_observations_and_cannot_close_from_a_mismatched_artifact_ref(self) -> None:
        h = self.harness()
        case_id = "case-observation-proof"
        h.open_case(case_id)
        guide = h.guide("guide-observation-proof", h.base_refs, case_ids=[case_id])
        h.start_attempt("attempt-observation-proof", guide, [case_id], h.base_refs)
        h.progress_attempt("attempt-observation-proof", h.base_refs)
        verify_run, verify_artifact = h.run_and_artifact(
            "verify-without-observation",
            run_type="verification",
            artifact_type="verification_report",
            refs=h.base_refs,
        )
        with self.assertRaisesRegex(GraphError, "VERIFY_OBSERVATION_COVERAGE_MISMATCH"):
            append_verification_event(
                h.root,
                h.raw_event(
                    "evt-verify-without-observation",
                    "verification_recorded",
                    {
                        "verify_artifact_id": verify_artifact,
                        "verification_run_id": verify_run,
                        "guide_artifact_id": guide,
                        "attempt_ids": ["attempt-observation-proof"],
                        "verified_ref_set": h.base_refs,
                        "outcome": "passed",
                        "case_results": [{"case_id": case_id, "result": "resolved"}],
                    },
                    scope=h.scope(h.base_refs),
                ),
                h.heads,
            )
        self.assertIn(verify_run, h.graph.runs)

    def test_guide_scope_and_stale_historical_observations_cannot_restart_a_case(self) -> None:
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
            "historical-review-a", run_type="review", artifact_type="review", refs=h.base_refs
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
        with self.assertRaisesRegex(GraphError, "LIVE_VERIFICATION_REQUIRES_DEPLOYMENT"):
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


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
