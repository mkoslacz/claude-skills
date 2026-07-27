"""Case-scoped implementation, verification, and recovery contract tests."""

from __future__ import annotations

import unittest

from lineage import GraphError
from lineage.linter import lint
from lineage.resolver import resolve

from tests.lineage_test_support import LedgerHarness, digest, ref_set


class AttemptVerifyReconcileTests(unittest.TestCase):
    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    def _two_rounds(self, h: LedgerHarness, second_operation: str) -> tuple[str, str, str, list, list]:
        """One guide, two rounds, each integration naming only its own round.

        This is the shape `/start-impl` produces by construction: a round-level
        integration is mandatory before the next round starts, and it names the
        attempts of that round.
        """

        case_a, case_b = "case-round-one", "case-round-two"
        for case_id in (case_a, case_b):
            h.open_case(case_id)
        guide = h.guide("guide-rounds", h.base_refs, case_ids=[case_a, case_b])
        refs_b = ref_set(h.primary_repo_id, h.primary_component, "rounds-after-one")
        refs_c = ref_set(h.primary_repo_id, h.primary_component, "rounds-after-two")

        h.start_attempt("attempt-round-one", guide, [case_a], h.base_refs, hypothesis="round-one")
        h.progress_attempt("attempt-round-one", refs_b)
        h.integrate(
            "round-one",
            operation="cherry_pick",
            expected_refs=h.base_refs,
            result_refs=refs_b,
            attempt_ids=["attempt-round-one"],
            reason="round one",
        )

        h.start_attempt("attempt-round-two", guide, [case_b], refs_b, hypothesis="round-two")
        h.progress_attempt("attempt-round-two", refs_c)
        h.integrate(
            "round-two",
            operation=second_operation,
            expected_refs=refs_b,
            result_refs=refs_c,
            attempt_ids=["attempt-round-two"],
            reason="round two",
        )
        return guide, case_a, case_b, refs_b, refs_c

    def test_a_round_one_attempt_stays_verifiable_after_round_two_moves_the_head(self) -> None:
        # Round one's attempt is bound to the head round one produced. Round two
        # advances that head and names only its own attempt, so requiring an
        # exact ref match made every earlier round permanently unverifiable.
        # The move itself is recorded, so the ledger can already answer this.
        h = self.harness()
        guide, case_a, case_b, _refs_b, refs_c = self._two_rounds(h, "cherry_pick")

        gate = resolve(
            h.root,
            h.request(
                "impl-verify",
                [case_a, case_b],
                guide_artifact_id=guide,
                attempt_ids=["attempt-round-one", "attempt-round-two"],
                verified_ref_set=refs_c,
            ),
        )
        self.assertEqual("complete", gate["status"], gate)
        self.assertEqual([case_a, case_b], sorted(gate["case_ids"]))
        self.assertEqual([], gate["outstanding_if_covered_cases_pass"])

        # The resolver gates the preflight; `_apply_verification` gates the
        # append. The rule lived in both and only the resolver was exercised,
        # so a run could pass its preflight and still be refused at the write.
        # Both now call `heads_carried_into`, and this closes the case for real.
        h.verify(
            "verify-rounds",
            guide_artifact_id=guide,
            attempt_ids=["attempt-round-one", "attempt-round-two"],
            refs=refs_c,
            outcome="passed",
            case_results=[
                {"case_id": case_a, "result": "resolved"},
                {"case_id": case_b, "result": "resolved"},
            ],
        )
        self.assertEqual("verified_resolved", h.graph.cases[case_a]["outcome"])
        self.assertEqual("verified_resolved", h.graph.cases[case_b]["outcome"])
        self.assertEqual("complete", lint(h.root)["status"])

    def test_a_stale_ref_set_reports_both_sides_so_movement_is_not_guessed(self) -> None:
        # `STALE_CODE_HEAD` covers two states with opposite remedies: the graph
        # is behind the tree (record a movement) or the caller's value is behind
        # the graph (fix the request). Returning only the error string made them
        # indistinguishable, and following the movement carve-out in the second
        # state appends an identity movement the model accepts.
        h = self.harness()
        guide, case_a, case_b, refs_b, refs_c = self._two_rounds(h, "cherry_pick")

        gate = resolve(
            h.root,
            h.request(
                "impl-verify",
                [case_a, case_b],
                guide_artifact_id=guide,
                attempt_ids=["attempt-round-one", "attempt-round-two"],
                verified_ref_set=refs_b,
            ),
        )
        self.assertEqual("stale", gate["status"], gate)
        self.assertIn("STALE_CODE_HEAD:verified_ref_set", gate["reasons"])
        self.assertEqual(refs_b, gate["expected_ref_set"])
        self.assertEqual(
            [ref["head"] for ref in refs_c],
            [ref["head"] for ref in gate["actual_ref_set"]],
        )

    def test_a_revert_does_not_carry_earlier_work_forward(self) -> None:
        # The conservative half of the same rule. `revert` exists to remove
        # work, so a head reached through one cannot be assumed to still carry
        # what an earlier round integrated — the traversal stops there and the
        # caller gets the stale it deserves rather than a fabricated pass.
        h = self.harness()
        guide, case_a, case_b, _refs_b, refs_c = self._two_rounds(h, "revert")

        gate = resolve(
            h.root,
            h.request(
                "impl-verify",
                [case_a, case_b],
                guide_artifact_id=guide,
                attempt_ids=["attempt-round-one", "attempt-round-two"],
                verified_ref_set=refs_c,
            ),
        )
        self.assertEqual("stale", gate["status"], gate)
        self.assertIn("VERIFY_REF_ATTEMPT_MISMATCH", gate["reasons"])

    def test_subset_attempts_keep_the_rest_of_the_guide_open_and_visible(self) -> None:
        h = self.harness()
        case_a, case_b, case_c = "case-subset-a", "case-subset-b", "case-subset-c"
        for case_id in (case_a, case_b, case_c):
            h.open_case(case_id)
        guide = h.guide("guide-subset", h.base_refs, case_ids=[case_a, case_b, case_c])
        refs_after_a = ref_set(h.primary_repo_id, h.primary_component, "subset-after-a")

        h.start_attempt("attempt-subset-a", guide, [case_a], h.base_refs, hypothesis="subset-a")
        h.start_attempt("attempt-subset-b", guide, [case_b], h.base_refs, hypothesis="subset-b")
        start_gate = resolve(
            h.root,
            h.request(
                "start-impl",
                [case_a],
                guide_artifact_id=guide,
                attempt_id="attempt-subset-a",
                mode="resume",
                expected_head_set=h.base_refs,
            ),
        )
        self.assertEqual("complete", start_gate["status"])
        self.assertEqual([case_a, case_b, case_c], start_gate["outstanding_case_ids"])
        self.assertIn(f"GUIDE_CASES_REMAIN_OUTSTANDING:{case_b},{case_c}", start_gate["warnings"])

        h.progress_attempt("attempt-subset-a", h.base_refs)
        h.progress_attempt("attempt-subset-b", h.base_refs)
        h.integrate(
            "subset-a-only",
            operation="merge",
            expected_refs=h.base_refs,
            result_refs=refs_after_a,
            attempt_ids=["attempt-subset-a"],
        )
        verify_run, verify_artifact = h.verify(
            "verify-subset-a",
            guide_artifact_id=guide,
            attempt_ids=["attempt-subset-a"],
            refs=refs_after_a,
            outcome="passed",
            case_results=[{"case_id": case_a, "result": "resolved"}],
        )
        postflight = resolve(
            h.root,
            h.request(
                "impl-verify",
                [case_a],
                guide_artifact_id=guide,
                attempt_ids=["attempt-subset-a"],
                verified_ref_set=refs_after_a,
                verification_phase="recorded",
                verification_run_id=verify_run,
                verify_artifact_id=verify_artifact,
                verify_artifact_digest=h.graph.artifacts[verify_artifact]["content_digest"],
            ),
        )
        self.assertEqual("complete", postflight["status"])
        self.assertEqual("partial", postflight["verification_completeness"])
        self.assertEqual([case_b, case_c], postflight["outstanding_case_ids"])
        self.assertEqual("verified_resolved", h.graph.cases[case_a]["outcome"])
        self.assertEqual("open", h.graph.cases[case_b]["outcome"])
        self.assertEqual("open", h.graph.cases[case_c]["outcome"])

        # A retry at the newer integrated head is legal only with a changed
        # strategy; it does not erase case C from the immutable guide scope.
        h.start_attempt(
            "attempt-subset-b-retry",
            guide,
            [case_b],
            refs_after_a,
            hypothesis="subset-b-after-merge",
            root_cause="subset-b-new-rca",
        )
        h.progress_attempt("attempt-subset-b-retry", refs_after_a)
        self.assertEqual("open", h.graph.cases[case_c]["outcome"])

    def test_narrowed_retry_cannot_blindly_hide_an_unresolved_case(self) -> None:
        h = self.harness()
        case_a, case_b = "case-retry-a", "case-retry-b"
        h.open_case(case_a)
        h.open_case(case_b)
        guide = h.guide("guide-retry", h.base_refs, case_ids=[case_a, case_b])
        h.start_attempt("attempt-retry-full", guide, [case_a, case_b], h.base_refs)
        h.append(
            "evt-progress-attempt-retry-full-blocked",
            "attempt_progressed",
            {
                "attempt_id": "attempt-retry-full",
                "case_ids": [case_a, case_b],
                "work_state": "blocked",
                "result_ref_set": h.base_refs,
                "evidence_state": "failed",
                "evidence_digest": digest("retry-full-failed-proof"),
            },
            scope=h.scope(h.base_refs),
        )
        with self.assertRaisesRegex(GraphError, "BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS"):
            h.start_attempt("attempt-retry-narrow-blind", guide, [case_a], h.base_refs)
        h.start_attempt(
            "attempt-retry-narrow-new-rca",
            guide,
            [case_a],
            h.base_refs,
            hypothesis="retry-after-observation",
            root_cause="retry-new-rca",
        )
        gate = resolve(
            h.root,
            h.request(
                "start-impl",
                [case_a],
                guide_artifact_id=guide,
                attempt_id="attempt-retry-narrow-new-rca",
                mode="resume",
                expected_head_set=h.base_refs,
            ),
        )
        self.assertEqual("complete", gate["status"])
        self.assertEqual([case_a, case_b], gate["outstanding_case_ids"])
        self.assertIn(f"GUIDE_CASES_REMAIN_OUTSTANDING:{case_b}", gate["warnings"])

    def test_progress_and_integration_reject_noncanonical_or_incomplete_proof(self) -> None:
        h = self.harness()
        case_a, case_b = "case-progress-a", "case-progress-b"
        h.open_case(case_a)
        h.open_case(case_b)
        guide = h.guide("guide-progress", h.base_refs, case_ids=[case_a, case_b])
        h.start_attempt("attempt-progress", guide, [case_a, case_b], h.base_refs)
        before = h.heads
        with self.assertRaisesRegex(GraphError, "ATTEMPT_PROGRESS_SCOPE_MISMATCH"):
            h.append(
                "evt-progress-wrong-scope",
                "attempt_progressed",
                {
                    "attempt_id": "attempt-progress",
                    "case_ids": [case_a],
                    "work_state": "in_progress",
                    "result_ref_set": h.base_refs,
                    "evidence_state": "unverified",
                    "evidence_digest": digest("wrong-scope"),
                },
                scope=h.scope(h.base_refs),
            )
        self.assertEqual(before, h.heads)
        with self.assertRaisesRegex(GraphError, "INVALID_EVIDENCE_STATE"):
            h.append(
                "evt-progress-noncanonical-evidence",
                "attempt_progressed",
                {
                    "attempt_id": "attempt-progress",
                    "case_ids": [case_a, case_b],
                    "work_state": "blocked",
                    "result_ref_set": h.base_refs,
                    "evidence_state": "unresolved",
                    "evidence_digest": digest("noncanonical-evidence"),
                },
                scope=h.scope(h.base_refs),
            )
        self.assertEqual(before, h.heads)
        with self.assertRaisesRegex(GraphError, "MISSING_REF:integration.integration_proof_run_id"):
            h.append(
                "evt-integration-without-proof",
                "integration_recorded",
                {
                    "operation": "manual_hotfix",
                    "expected_head_set": h.base_refs,
                    "result_ref_set": h.base_refs,
                    "attempt_ids": [],
                    "attempt_source_ref_sets": [],
                    "case_ids": [case_a],
                    "reason": "proof is mandatory even for a manual hotfix",
                },
                scope=h.scope(h.base_refs),
            )
        self.assertEqual(before, h.heads)

    def test_mixed_partial_verification_resolves_only_passing_cases(self) -> None:
        h = self.harness()
        case_a, case_b = "case-mixed-a", "case-mixed-b"
        h.open_case(case_a)
        h.open_case(case_b)
        guide = h.guide("guide-mixed", h.base_refs, case_ids=[case_a, case_b])
        refs_result = ref_set(h.primary_repo_id, h.primary_component, "mixed-verify-result")
        h.start_attempt("attempt-mixed", guide, [case_a, case_b], h.base_refs)
        h.progress_attempt("attempt-mixed", refs_result)
        h.integrate(
            "mixed",
            operation="merge",
            expected_refs=h.base_refs,
            result_refs=refs_result,
            attempt_ids=["attempt-mixed"],
        )
        verify_run, verify_artifact = h.verify(
            "mixed",
            guide_artifact_id=guide,
            attempt_ids=["attempt-mixed"],
            refs=refs_result,
            outcome="partial",
            case_results=[
                {"case_id": case_a, "result": "resolved"},
                {"case_id": case_b, "result": "unresolved"},
            ],
        )
        graph = h.graph
        self.assertEqual("verified_resolved", graph.cases[case_a]["outcome"])
        self.assertEqual("verified", graph.cases[case_a]["evidence_state"])
        self.assertEqual("open", graph.cases[case_b]["outcome"])
        self.assertEqual("failed", graph.cases[case_b]["evidence_state"])
        self.assertEqual("failed", graph.attempts["attempt-mixed"]["evidence_state"])
        postflight = resolve(
            h.root,
            h.request(
                "impl-verify",
                [case_a, case_b],
                guide_artifact_id=guide,
                attempt_ids=["attempt-mixed"],
                verified_ref_set=refs_result,
                verification_phase="recorded",
                verification_run_id=verify_run,
                verify_artifact_id=verify_artifact,
                verify_artifact_digest=graph.artifacts[verify_artifact]["content_digest"],
            ),
        )
        self.assertEqual("complete", postflight["status"])
        self.assertEqual({case_a: "verified_resolved", case_b: "open"}, postflight["case_outcomes"])
        self.assertEqual([case_b], postflight["outstanding_case_ids"])

    def test_single_head_recovery_is_explicit_and_preserves_open_state(self) -> None:
        h = self.harness()
        case_id = "case-single-head-recovery"
        h.open_case(case_id)
        parent_id = h.heads[0]
        parent_event = h.graph.events[parent_id]
        recovery = h.append(
            "evt-single-head-recovery",
            "reconciliation_recorded",
            {
                "mode": "single_head_recovery",
                "result_ref_set": h.base_refs,
                "reason": "a recovered worktree retained only one verified event head",
                "recovery_proof_digest": digest("single-head-recovery-proof"),
                "recovery_provenance": [
                    {
                        "event_id": parent_id,
                        "event_digest": parent_event["event_digest"],
                        "ref_set": h.base_refs,
                        "availability": "surviving",
                    },
                    {
                        "event_id": "evt-lost-worktree-head",
                        "event_digest": digest("lost-worktree-head"),
                        "ref_set": h.base_refs,
                        "availability": "unavailable",
                    },
                ],
            },
            scope=h.scope(h.base_refs),
        )
        self.assertEqual((recovery["event_id"],), h.heads)
        self.assertEqual("open", h.graph.cases[case_id]["outcome"])
        self.assertEqual("complete", lint(h.root)["status"])


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
