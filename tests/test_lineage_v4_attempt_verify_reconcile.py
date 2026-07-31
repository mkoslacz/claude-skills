"""Case-scoped implementation, verification, and recovery contract tests."""

from __future__ import annotations

import unittest
from pathlib import Path

from lineage import GraphError
from lineage.linter import lint
from lineage.model import heads_carried_into, sha256
from lineage.resolver import resolve

from tests.lineage_test_support import LedgerHarness, digest, ref_set
from tests.start_impl_test_support import read_start_impl_bundle

CAS_SECTION_START = "\n## CAS, worktrees, and manual changes\n"
CAS_SECTION_END = "\n## Legacy, split, merge, and duplicate\n"


def cas_worktree_section(raw: str) -> str:
    """The `## CAS, worktrees, and manual changes` body, and nothing else.

    The carry-forward traversal is described in three places in this contract,
    so an unscoped `assertIn` on any sentence about it would be satisfied by one
    of the other two. Every pin below reads this slice.

    Both anchors carry their surrounding newlines deliberately. This heading is
    also cited by name from `### Out-of-pipeline code movement`, and matching the
    bare string picked that citation up instead — which made the slice most of
    the document and both cross-references fall inside it.
    """

    start = raw.index(CAS_SECTION_START)
    end = raw.index(CAS_SECTION_END, start)
    return raw[start:end]


class AttemptVerifyReconcileTests(unittest.TestCase):
    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    def _two_rounds(
        self, h: LedgerHarness, second_operation: str
    ) -> tuple[str, str, str, list, list]:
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

        h.start_attempt(
            "attempt-round-one", guide, [case_a], h.base_refs, hypothesis="round-one"
        )
        h.progress_attempt("attempt-round-one", refs_b)
        h.integrate(
            "round-one",
            operation="cherry_pick",
            expected_refs=h.base_refs,
            result_refs=refs_b,
            attempt_ids=["attempt-round-one"],
            reason="round one",
        )

        h.start_attempt(
            "attempt-round-two", guide, [case_b], refs_b, hypothesis="round-two"
        )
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

    def test_a_round_one_attempt_stays_verifiable_after_round_two_moves_the_head(
        self,
    ) -> None:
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

    def test_a_stale_ref_set_reports_both_sides_so_movement_is_not_guessed(
        self,
    ) -> None:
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

    def _stranded_by_a_concurrent_move(
        self, h: LedgerHarness, suffix: str, *, finish_the_work: bool = True
    ) -> tuple[str, str, list, list]:
        """Reproduce the window: an attempt opens, an unrelated writer moves the head.

        Returns the guide, the case, the head the concurrent writer left, and
        the ref set the attempt's work produced. ``finish_the_work=False`` leaves
        the attempt at ``planned``, which is the only state from which it can
        still be tidied away — ``implemented`` is terminal.
        """

        case_id = f"case-window-{suffix}"
        h.open_case(case_id)
        guide = h.guide(f"guide-window-{suffix}", h.base_refs, case_ids=[case_id])
        h.start_attempt(
            f"attempt-window-{suffix}",
            guide,
            [case_id],
            h.base_refs,
            hypothesis=f"hypothesis-window-{suffix}",
            root_cause=f"root-cause-window-{suffix}",
        )
        refs_hotfix = ref_set(
            h.primary_repo_id, h.primary_component, f"window-{suffix}-hotfix"
        )
        h.integrate(
            f"concurrent-hotfix-{suffix}",
            operation="manual_hotfix",
            expected_refs=h.base_refs,
            result_refs=refs_hotfix,
            reason="a concurrent session landed an unrelated fix mid-round",
        )
        refs_round = ref_set(
            h.primary_repo_id, h.primary_component, f"window-{suffix}-round"
        )
        if finish_the_work:
            h.progress_attempt(f"attempt-window-{suffix}", refs_round)
        return guide, case_id, refs_hotfix, refs_round

    def test_a_concurrent_head_move_strands_every_open_attempt(self) -> None:
        # The window, reproduced exactly as it occurred: an attempt opens at the
        # head, an unrelated writer records a `manual_hotfix` before the round
        # integrates, and from then on no value satisfies both halves of the
        # gate. Both failures are asserted, because reporting only one of them
        # reads as a fixable request rather than a closed window.
        h = self.harness()
        _guide, case_id, refs_hotfix, refs_round = self._stranded_by_a_concurrent_move(
            h, "strand"
        )

        # The attempt's own head no longer equals `current_refs`.
        with self.assertRaises(GraphError) as at_attempt_head:
            h.integrate(
                "window-at-attempt-head",
                operation="cherry_pick",
                expected_refs=h.base_refs,
                result_refs=refs_round,
                attempt_ids=["attempt-window-strand"],
                reason="integrating at the head the attempt opened at",
            )
        self.assertIn("STALE_CODE_HEAD:integration", str(at_attempt_head.exception))

        # And `current_refs` no longer equals the attempt's head.
        with self.assertRaises(GraphError) as at_current_head:
            h.integrate(
                "window-at-current-head",
                operation="cherry_pick",
                expected_refs=refs_hotfix,
                result_refs=refs_round,
                attempt_ids=["attempt-window-strand"],
                reason="integrating at the head the concurrent writer left",
            )
        self.assertIn(
            "INTEGRATION_ATTEMPT_HEAD_MISMATCH", str(at_current_head.exception)
        )

        attempt = h.graph.attempts["attempt-window-strand"]
        self.assertEqual("candidate", attempt["integration_state"])
        self.assertEqual([], attempt["integration_records"])
        self.assertEqual("open", h.graph.cases[case_id]["outcome"])
        self.assertEqual("complete", lint(h.root)["status"])

    def test_re_binding_at_the_current_head_recovers_a_stranded_attempt(self) -> None:
        # The sanctioned recovery, run end to end. The stranded attempt is left
        # exactly as it is; a second attempt opens at the head the concurrent
        # writer left, repeating the same hypothesis and root-cause digests
        # because the work did not change, and that one integrates.
        h = self.harness()
        guide, case_id, refs_hotfix, refs_round = self._stranded_by_a_concurrent_move(
            h, "rebind"
        )

        h.start_attempt(
            "attempt-window-rebind-at-current",
            guide,
            [case_id],
            refs_hotfix,
            hypothesis="hypothesis-window-rebind",
            root_cause="root-cause-window-rebind",
        )
        h.progress_attempt("attempt-window-rebind-at-current", refs_round)
        h.integrate(
            "window-rebind-round",
            operation="cherry_pick",
            expected_refs=refs_hotfix,
            result_refs=refs_round,
            attempt_ids=["attempt-window-rebind-at-current"],
            reason="the round integrates the re-bound attempt",
        )

        stranded = h.graph.attempts["attempt-window-rebind"]
        rebound = h.graph.attempts["attempt-window-rebind-at-current"]
        self.assertEqual("cherry-picked", rebound["integration_state"])
        # Step 1 of the procedure: the stranded attempt is untouched by the
        # recovery, which is what makes it evidence rather than a loose end.
        self.assertEqual("candidate", stranded["integration_state"])
        self.assertEqual([], stranded["integration_records"])
        # Step 3: the pair is recognisable precisely because the digests match.
        self.assertEqual(stranded["hypothesis_digest"], rebound["hypothesis_digest"])
        self.assertEqual(stranded["root_cause_digest"], rebound["root_cause_digest"])
        self.assertEqual(
            ["attempt-window-rebind", "attempt-window-rebind-at-current"],
            sorted(h.graph.cases[case_id]["attempts"]),
        )
        self.assertEqual("complete", lint(h.root)["status"])

    def test_abandoning_a_stranded_attempt_first_blocks_its_own_recovery(self) -> None:
        # The documented limit on the recovery, proved rather than asserted.
        # `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` reads an abandoned prior attempt
        # carrying the same digests as a blind retry, so tidying a stranded
        # attempt away before its replacement exists removes the only route
        # back. It applies only to an attempt stranded before it finished:
        # `implemented` is terminal, so an attempt that got that far cannot be
        # abandoned at all and is safe by construction.
        h = self.harness()
        guide, case_id, refs_hotfix, refs_round = self._stranded_by_a_concurrent_move(
            h, "abandon", finish_the_work=False
        )
        self.assertEqual(
            "planned", h.graph.attempts["attempt-window-abandon"]["work_state"]
        )

        h.append(
            "evt-abandon-stranded",
            "attempt_progressed",
            {
                "attempt_id": "attempt-window-abandon",
                "case_ids": [case_id],
                "work_state": "abandoned",
                "result_ref_set": refs_round,
                "evidence_state": "inconclusive",
                "evidence_digest": digest("abandoning the stranded attempt"),
            },
            scope=h.scope(refs_round),
        )
        with self.assertRaises(GraphError) as raised:
            h.start_attempt(
                "attempt-window-abandon-at-current",
                guide,
                [case_id],
                refs_hotfix,
                hypothesis="hypothesis-window-abandon",
                root_cause="root-cause-window-abandon",
            )
        self.assertIn("BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS", str(raised.exception))

    def test_the_attempt_head_gate_still_orders_the_rounds_of_one_guide(self) -> None:
        # The second rule this same equality carries, kept here beside the
        # window so the next reader sees both at once: an attempt opened before
        # the previous round integrated is pinned to a head that integration has
        # left, and `start-impl` composes exactly this refusal into its ordering
        # rule. Relaxing the gate to the carry-forward traversal would bind this
        # attempt, because a `merge` does reach the abandoned head.
        h = self.harness()
        guide, case_a, _case_b, refs_b, refs_c = self._two_rounds(h, "cherry_pick")
        early = "attempt-opened-before-round-one-integrated"
        case_early = "case-early-attempt"
        h.open_case(case_early)
        guide_early = h.guide("guide-early-attempt", refs_c, case_ids=[case_early])
        h.start_attempt(early, guide_early, [case_early], refs_c, hypothesis="early")

        refs_d = ref_set(h.primary_repo_id, h.primary_component, "rounds-after-three")
        h.integrate(
            "round-three",
            operation="merge",
            expected_refs=refs_c,
            result_refs=refs_d,
            reason="an intervening round of the same guide",
        )
        refs_e = ref_set(h.primary_repo_id, h.primary_component, "rounds-after-four")
        h.progress_attempt(early, refs_e)
        with self.assertRaises(GraphError) as raised:
            h.integrate(
                "round-four",
                operation="merge",
                expected_refs=refs_d,
                result_refs=refs_e,
                attempt_ids=[early],
                reason="the early attempt reaches its own round's integration",
            )
        self.assertIn("INTEGRATION_ATTEMPT_HEAD_MISMATCH", str(raised.exception))
        # `merge` is a carry-forward operation, so the head the early attempt
        # opened at *is* reachable from the integration head. Reachability is
        # therefore not what this gate is asking, and that is the whole reason
        # it cannot be relaxed to the traversal.
        self.assertIn(
            refs_c,
            heads_carried_into(h.graph.head_moves, refs_d),
        )
        self.assertEqual(
            guide, h.graph.attempts["attempt-round-one"]["guide_artifact_id"]
        )
        self.assertEqual("open", h.graph.cases[case_early]["outcome"])
        self.assertEqual(case_a, h.graph.attempts["attempt-round-one"]["case_ids"][0])

    def test_subset_attempts_keep_the_rest_of_the_guide_open_and_visible(self) -> None:
        h = self.harness()
        case_a, case_b, case_c = "case-subset-a", "case-subset-b", "case-subset-c"
        for case_id in (case_a, case_b, case_c):
            h.open_case(case_id)
        guide = h.guide("guide-subset", h.base_refs, case_ids=[case_a, case_b, case_c])
        refs_after_a = ref_set(h.primary_repo_id, h.primary_component, "subset-after-a")

        h.start_attempt(
            "attempt-subset-a", guide, [case_a], h.base_refs, hypothesis="subset-a"
        )
        h.start_attempt(
            "attempt-subset-b", guide, [case_b], h.base_refs, hypothesis="subset-b"
        )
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
        self.assertIn(
            f"GUIDE_CASES_REMAIN_OUTSTANDING:{case_b},{case_c}", start_gate["warnings"]
        )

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
                verify_artifact_digest=h.graph.artifacts[verify_artifact][
                    "content_digest"
                ],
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

    def test_progress_and_integration_reject_noncanonical_or_incomplete_proof(
        self,
    ) -> None:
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
        with self.assertRaisesRegex(
            GraphError, "MISSING_REF:integration.integration_proof_run_id"
        ):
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

    def test_v1_progress_evidence_binds_literal_bytes_without_breaking_legacy(
        self,
    ) -> None:
        h = self.harness()
        legacy_case, v1_case = "case-progress-legacy", "case-progress-v1"
        h.open_case(legacy_case)
        h.open_case(v1_case)
        guide = h.guide(
            "guide-progress-contract", h.base_refs, case_ids=[legacy_case, v1_case]
        )
        h.start_attempt("attempt-progress-legacy", guide, [legacy_case], h.base_refs)
        self.assertEqual(
            "legacy",
            h.graph.attempts["attempt-progress-legacy"]["evidence_digest_contract"],
        )

        v1_attempt = "attempt-progress-v1"
        h.append(
            "evt-attempt-progress-v1",
            "attempt_started",
            {
                "attempt_id": v1_attempt,
                "guide_artifact_id": guide,
                "case_ids": [v1_case],
                "hypothesis_id": "hyp-progress-v1",
                "hypothesis_digest": digest("progress-v1-hypothesis"),
                "root_cause_digest": digest("progress-v1-root-cause"),
                "evidence_digest_contract": "attempt-progress/v1",
                "base_ref_set": h.base_refs,
                "head_ref_set": h.base_refs,
                "expected_head_set": h.base_refs,
            },
            scope=h.scope(h.base_refs),
        )
        evidence = "targeted test passed with one retained receipt"
        expected_digest = sha256(
            {
                "attempt_id": v1_attempt,
                "work_state": "implemented",
                "evidence": evidence,
            }
        )
        before = h.heads
        for event_id, payload, reason in (
            (
                "evt-progress-v1-missing-evidence",
                {
                    "attempt_id": v1_attempt,
                    "case_ids": [v1_case],
                    "work_state": "implemented",
                    "result_ref_set": h.base_refs,
                    "evidence_state": "unverified",
                    "evidence_digest": expected_digest,
                },
                "MISSING_REF:attempt_progress.evidence",
            ),
            (
                "evt-progress-v1-altered-evidence",
                {
                    "attempt_id": v1_attempt,
                    "case_ids": [v1_case],
                    "work_state": "implemented",
                    "result_ref_set": h.base_refs,
                    "evidence_state": "unverified",
                    "evidence": evidence + " altered",
                    "evidence_digest": expected_digest,
                },
                "ATTEMPT_PROGRESS_EVIDENCE_DIGEST_MISMATCH",
            ),
            (
                "evt-progress-v1-altered-state",
                {
                    "attempt_id": v1_attempt,
                    "case_ids": [v1_case],
                    "work_state": "blocked",
                    "result_ref_set": h.base_refs,
                    "evidence_state": "failed",
                    "evidence": evidence,
                    "evidence_digest": expected_digest,
                },
                "ATTEMPT_PROGRESS_EVIDENCE_DIGEST_MISMATCH",
            ),
        ):
            with (
                self.subTest(event_id=event_id),
                self.assertRaisesRegex(GraphError, reason),
            ):
                h.append(
                    event_id,
                    "attempt_progressed",
                    payload,
                    scope=h.scope(h.base_refs),
                )
            self.assertEqual(before, h.heads)

        h.append(
            "evt-progress-v1-valid",
            "attempt_progressed",
            {
                "attempt_id": v1_attempt,
                "case_ids": [v1_case],
                "work_state": "implemented",
                "result_ref_set": h.base_refs,
                "evidence_state": "unverified",
                "evidence": evidence,
                "evidence_digest": expected_digest,
            },
            scope=h.scope(h.base_refs),
        )
        v1_progress = h.graph.attempts[v1_attempt]["progress_history"][-1]
        self.assertEqual(evidence, v1_progress["evidence"])
        self.assertEqual(expected_digest, v1_progress["evidence_digest"])

        h.progress_attempt("attempt-progress-legacy", h.base_refs)
        legacy_progress = h.graph.attempts["attempt-progress-legacy"][
            "progress_history"
        ][-1]
        self.assertNotIn("evidence", legacy_progress)
        self.assertEqual("complete", lint(h.root)["status"])

    def test_attempt_start_rejects_an_explicit_non_v1_evidence_contract(self) -> None:
        h = self.harness()
        for index, (contract, reason) in enumerate(
            (("legacy", "INVALID_EVIDENCE_DIGEST_CONTRACT"), (None, "MISSING_REF"))
        ):
            with self.subTest(contract=contract):
                case_id = f"case-progress-contract-invalid-{index}"
                h.open_case(case_id)
                guide = h.guide(
                    f"guide-progress-contract-invalid-{index}",
                    h.base_refs,
                    case_ids=[case_id],
                )
                with self.assertRaisesRegex(GraphError, reason):
                    h.append(
                        f"evt-attempt-progress-contract-invalid-{index}",
                        "attempt_started",
                        {
                            "attempt_id": f"attempt-progress-contract-invalid-{index}",
                            "guide_artifact_id": guide,
                            "case_ids": [case_id],
                            "hypothesis_id": f"hyp-progress-contract-invalid-{index}",
                            "hypothesis_digest": digest(
                                f"progress-contract-invalid-hypothesis-{index}"
                            ),
                            "root_cause_digest": digest(
                                f"progress-contract-invalid-root-cause-{index}"
                            ),
                            "evidence_digest_contract": contract,
                            "base_ref_set": h.base_refs,
                            "head_ref_set": h.base_refs,
                            "expected_head_set": h.base_refs,
                        },
                        scope=h.scope(h.base_refs),
                    )
                self.assertEqual([], h.graph.cases[case_id]["attempts"])

    def test_mixed_partial_verification_resolves_only_passing_cases(self) -> None:
        h = self.harness()
        case_a, case_b = "case-mixed-a", "case-mixed-b"
        h.open_case(case_a)
        h.open_case(case_b)
        guide = h.guide("guide-mixed", h.base_refs, case_ids=[case_a, case_b])
        refs_result = ref_set(
            h.primary_repo_id, h.primary_component, "mixed-verify-result"
        )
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
                verify_artifact_digest=graph.artifacts[verify_artifact][
                    "content_digest"
                ],
            ),
        )
        self.assertEqual("complete", postflight["status"])
        self.assertEqual(
            {case_a: "verified_resolved", case_b: "open"}, postflight["case_outcomes"]
        )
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


class IntegrationAttemptWindowContractTests(unittest.TestCase):
    """IMPL-3: the attempt-to-integration window (case_4e0c85827db37be81461a3b9).

    The graph fixtures above exercise the rule; this pins the contract text an
    agent reads, scoped to `## CAS, worktrees, and manual changes` the way
    `MergeReviewsMatchColumnContractTests` scopes its own.
    """

    def setUp(self) -> None:
        root = Path(__file__).resolve().parents[1]
        self.raw = (root / "references" / "lineage-v4.md").read_text(encoding="utf-8")
        self.section = cas_worktree_section(self.raw)

    def test_the_window_is_stated_as_closed_rather_than_as_a_defect(self) -> None:
        for fragment in (
            "### A concurrent head move strands every open attempt",
            "separates those two values permanently, and from then on **no value satisfies\nboth**",
            "Every attempt open at that moment is stranded at\n`integration_state: candidate`",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.section)

    def test_the_rejected_route_is_recorded_with_the_rule_it_would_repeal(self) -> None:
        for fragment in (
            "**This is a stated cost, not an oversight.** Relaxing the attempt half to the\ncarry-forward traversal was rejected",
            "it is the middle of the three rules `start-impl` composes into *open a\nround's attempts after the previous round's integration, never before*",
            "traversal does reach the abandoned head, so relaxing it would silently turn that\nordering rule back into a preference",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.section)

    def test_the_recovery_is_a_numbered_procedure_that_keeps_the_stranded_attempt(
        self,
    ) -> None:
        for fragment in (
            "**The sanctioned recovery is to re-bind at the current head.** It is a\nprocedure, not an improvisation:",
            "1. Do **not** rewrite, retro-date, or delete the stranded attempt. It stays on\n   the ledger at `integration_state: candidate` as the record of what happened.",
            "3. Append a new `attempt_started` at that current head, for the same guide and\n   the same case IDs, carrying the **same** `hypothesis_id`, hypothesis digest\n   and root-cause digest as the stranded attempt.",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.section)

    def test_both_consequences_of_the_recovery_are_stated(self) -> None:
        for fragment in (
            "`project-cases` reports an `attempt_count`\none higher than the number of distinct repairs — read the pair, not the count.",
            "step 3 is refused with `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` if the stranded\nattempt was already moved to `blocked` or `abandoned`",
            "An attempt stranded at `implemented` is safe, because `implemented` is a\nterminal work state",
            "do not close out a stranded attempt until its replacement has integrated.",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.section)

    def test_the_other_two_carry_forward_statements_are_outside_this_scope(
        self,
    ) -> None:
        # This contract states the carry-forward traversal twice elsewhere, for
        # verification and for findings admission. Both must be absent from the
        # slice, so a pointer to either provably cannot satisfy the pins above —
        # the failure mode that anchors alone still allow. This assertion has
        # already earned its place once: the section heading is cited by name
        # from `### Out-of-pipeline code movement`, the first anchor matched
        # that citation, and the resulting slice was most of the document.
        for elsewhere in (
            "**An attempt stays verifiable after a later round moves the head.**",
            "A registered report admits its findings while the head chain carries its ref set",
        ):
            with self.subTest(elsewhere=elsewhere):
                self.assertIn(elsewhere, self.raw)
                self.assertNotIn(elsewhere, self.section)


class RouteChangeProvenanceContractTests(unittest.TestCase):
    """IMPL-1, attempt-hypothesis-provenance guide (`case_f2fd8b33bf4217d8309b2f49`).

    An attempt's `hypothesis_digest` is fixed when it opens, and
    `attempt_pcp_c_integration_window` shipped a route its own recorded
    hypothesis does not describe. The contract now says the hypothesis is what
    was tried and `start-impl` requires the divergence in the attempt's last
    progress evidence; these pin both statements inside their own sections, in
    the shape `IntegrationAttemptWindowContractTests` above uses.
    """

    CONTRACT_START = (
        "\n## Case-scoped attempts, integration proof, and partial verification\n"
    )
    CONTRACT_END = "\n## Required preflight and postflight\n"
    MERGE_START = "\n**After merging all agents in a round:**\n"
    MERGE_END = "\n### Worktree loss incident reporting\n"

    def setUp(self) -> None:
        root = Path(__file__).resolve().parents[1]
        self.contract_raw = (root / "references" / "lineage-v4.md").read_text(
            encoding="utf-8"
        )
        self.impl_raw = read_start_impl_bundle(root)
        self.contract = self._slice(
            self.contract_raw, self.CONTRACT_START, self.CONTRACT_END
        )
        self.merge = self._slice(self.impl_raw, self.MERGE_START, self.MERGE_END)

    @staticmethod
    def _slice(raw: str, start_anchor: str, end_anchor: str) -> str:
        # Both anchors keep their newlines: the contract's own table of contents
        # repeats the section title as a bold list item, and matching the bare
        # string would start the slice there instead.
        start = raw.index(start_anchor)
        return raw[start : raw.index(end_anchor, start)]

    def test_the_contract_says_the_hypothesis_is_what_was_tried(self) -> None:
        for fragment in (
            "**The hypothesis is what was tried, not necessarily what shipped.**",
            "so an attempt whose strategy execution\nrefutes can neither correct it nor hand the correction to a second attempt",
            "The\ndivergence belongs in that attempt's **last** `attempt_progressed` evidence",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.contract)

    def test_the_contract_refuses_a_second_attempt_with_the_attempt_count_reason(
        self,
    ) -> None:
        for fragment in (
            "**A route change never mints a second attempt.**",
            "splitting it makes `attempt_count` count routes instead of repairs",
            "would also need a *different*\nhypothesis to clear `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS`",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.contract)

    def test_the_rejected_schema_field_is_recorded_beside_the_digest_rules(
        self,
    ) -> None:
        for fragment in (
            "**Rejected: a structured route-change field on `attempt_progressed`.**",
            "Outside\nthe digested object it is the one part of the event no digest covers, unbound on\nan append-only ledger.",
            'so its absence would mean "not recorded" and never "no divergence", which is a\nfield no check can read',
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.contract)

    def test_start_impl_requires_the_clause_in_the_last_progress_evidence(self) -> None:
        for fragment in (
            "**Where the shipped strategy differs from that attempt's own hypothesis, its\n"
            "   last progress evidence must say so**",
            "a clause opening `ROUTE CHANGE from the\n   recorded hypothesis:` that names the rejected route and what refuted it",
            "an attempt appending only one has\n   appended its last, so a route change settled before any progress event still\n"
            "   has a carrier",
            "**Never open a second attempt for a route change**: one repair is one attempt,\n"
            "   and splitting it makes `attempt_count` count routes instead of repairs.",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.merge)

    def test_the_report_restatement_is_outside_both_scoped_regions(self) -> None:
        # `start-impl` states the rule twice on purpose — once where the event is
        # appended, once where the report reprints the clause — and the contract
        # states it twice for the re-bind pair. Each restatement must be absent
        # from the slice its counterpart is pinned in, so a cross-reference
        # provably cannot satisfy the pins above.
        for elsewhere in (
            "**The route-change line is a reprint, not a summary.**",
            "What the\nclause must contain, and why a route change never opens a second attempt, is\n"
            "step 9 of `**After merging all agents in a round:**`.",
        ):
            with self.subTest(elsewhere=elsewhere):
                self.assertIn(elsewhere, self.impl_raw)
                self.assertNotIn(elsewhere, self.merge)

        contract_elsewhere = (
            "A re-bound attempt that then ships a different strategy from the one it\n"
            "inherited has changed route, not repair: the hypothesis is what was tried, and\n"
            "the divergence goes in its progress evidence"
        )
        self.assertIn(contract_elsewhere, self.contract_raw)
        self.assertNotIn(contract_elsewhere, self.contract)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
