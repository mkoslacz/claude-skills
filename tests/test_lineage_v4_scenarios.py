"""Offline end-to-end scenario tests for the V4 lineage graph."""

from __future__ import annotations

import unittest

from lineage.linter import lint
from lineage.resolver import resolve

from tests.lineage_test_support import LedgerHarness, combine_ref_sets, fixture, ref_set


class LineageV4ScenarioTests(unittest.TestCase):
    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    def test_v1_fix_v2_fix_v3_returns_to_the_original_case(self) -> None:
        vector = fixture("recurrence-v1-fix-v2-fix-v3.json")
        h = self.harness()
        case_id = vector["case_id"]
        refs_a = h.base_refs
        refs_b = ref_set(h.primary_repo_id, h.primary_component, "after-fix-one")
        refs_c = ref_set(h.primary_repo_id, h.primary_component, "after-fix-two")

        h.open_case(case_id)
        _, audit_v1 = h.observe("review-v1", case_id, refs_a, "open")
        guide_v1 = h.guide("guide-v1", refs_a, inputs=[audit_v1], case_ids=[case_id])
        planning = resolve(
            h.root,
            h.request(
                "impl-guide",
                [case_id],
                source_artifact_id=audit_v1,
                source_ref_set=refs_a,
            ),
        )
        self.assertEqual("complete", planning["status"])
        self.assertEqual("create_plan_only", planning["action"])

        h.start_attempt("attempt-fix-one", guide_v1, [case_id], refs_a)
        h.progress_attempt("attempt-fix-one", refs_b)
        h.integrate(
            "merge-fix-one",
            operation="merge",
            expected_refs=refs_a,
            result_refs=refs_b,
            attempt_ids=["attempt-fix-one"],
        )
        h.verify(
            "verify-fix-one",
            guide_artifact_id=guide_v1,
            attempt_ids=["attempt-fix-one"],
            refs=refs_b,
            outcome="passed",
            case_results=[{"case_id": case_id, "result": "resolved"}],
        )

        _, audit_v2 = h.observe("review-v2", case_id, refs_b, "regressed")
        guide_v2 = h.guide("guide-v2", refs_b, inputs=[audit_v2], case_ids=[case_id])
        h.start_attempt(
            "attempt-fix-two",
            guide_v2,
            [case_id],
            refs_b,
            hypothesis="hypothesis-two",
            root_cause="root-cause-two",
        )
        h.progress_attempt("attempt-fix-two", refs_c)
        h.integrate(
            "merge-fix-two",
            operation="merge",
            expected_refs=refs_b,
            result_refs=refs_c,
            attempt_ids=["attempt-fix-two"],
        )
        h.verify(
            "verify-fix-two",
            guide_artifact_id=guide_v2,
            attempt_ids=["attempt-fix-two"],
            refs=refs_c,
            outcome="passed",
            case_results=[{"case_id": case_id, "result": "resolved"}],
        )
        h.observe("review-v3", case_id, refs_c, "regressed")

        graph = h.graph
        case = graph.cases[case_id]
        expected = vector["expected"]
        self.assertEqual(expected["observations"], len(case["observations"]))
        self.assertEqual(expected["attempts"], len(case["attempts"]))
        self.assertEqual(expected["outcome"], case["outcome"])
        self.assertEqual(
            {case_id}, {item["case_id"] for item in graph.observations.values()}
        )
        self.assertEqual("complete", lint(h.root)["status"])

    def test_one_verification_artifact_can_record_many_findings(self) -> None:
        vector = fixture("many-findings-one-verify.json")
        h = self.harness()
        case_ids = vector["case_ids"]
        refs_a = h.base_refs
        refs_b = ref_set(h.primary_repo_id, h.primary_component, "many-verify-result")
        for case_id in case_ids:
            h.open_case(case_id)
        guide = h.guide("guide-many-verify", refs_a, case_ids=case_ids)
        h.start_attempt("attempt-many-verify", guide, case_ids, refs_a)
        h.progress_attempt("attempt-many-verify", refs_b)
        h.integrate(
            "merge-many-verify",
            operation="merge",
            expected_refs=refs_a,
            result_refs=refs_b,
            attempt_ids=["attempt-many-verify"],
        )
        verify_run, verify_artifact = h.verify(
            "verify-many",
            guide_artifact_id=guide,
            attempt_ids=["attempt-many-verify"],
            refs=refs_b,
            outcome="passed",
            case_results=[
                {"case_id": case_id, "result": "resolved"} for case_id in case_ids
            ],
        )
        graph = h.graph
        expected = vector["expected"]
        verification_observations = [
            item
            for item in graph.observations.values()
            if item["artifact_id"] == verify_artifact
        ]
        self.assertEqual(
            expected["verification_observations"], len(verification_observations)
        )
        self.assertEqual(
            {verify_artifact},
            {item["artifact_id"] for item in verification_observations},
        )
        self.assertEqual(
            {verify_run}, {item["run_id"] for item in verification_observations}
        )
        self.assertEqual(
            {expected["outcome"]},
            {graph.cases[case_id]["outcome"] for case_id in case_ids},
        )

    def test_one_attempt_can_address_many_findings(self) -> None:
        vector = fixture("one-fix-many-findings.json")
        h = self.harness()
        case_ids = vector["case_ids"]
        for case_id in case_ids:
            h.open_case(case_id)
        guide = h.guide("guide-shared-fix", h.base_refs, case_ids=case_ids)
        h.start_attempt("attempt-shared-fix", guide, case_ids, h.base_refs)

        graph = h.graph
        expected = vector["expected"]
        attempt = graph.attempts["attempt-shared-fix"]
        self.assertEqual(expected["case_edges_per_attempt"], len(attempt["case_ids"]))
        self.assertEqual(expected["attempts"], len(graph.attempts))
        self.assertEqual(
            {"attempt-shared-fix"},
            {graph.cases[case_id]["attempts"][0] for case_id in case_ids},
        )

    def test_revert_keeps_verification_evidence_but_reopens_the_case(self) -> None:
        vector = fixture("revert-after-verify.json")
        h = self.harness()
        case_id = vector["case_id"]
        refs_a = h.base_refs
        refs_b = ref_set(h.primary_repo_id, h.primary_component, "verified-change")
        refs_c = ref_set(h.primary_repo_id, h.primary_component, "reverted-change")
        h.open_case(case_id)
        guide = h.guide("guide-revert", refs_a, case_ids=[case_id])
        h.start_attempt("attempt-revert", guide, [case_id], refs_a)
        h.progress_attempt("attempt-revert", refs_b)
        h.integrate(
            "merge-revert",
            operation="merge",
            expected_refs=refs_a,
            result_refs=refs_b,
            attempt_ids=["attempt-revert"],
        )
        h.verify(
            "verify-revert",
            guide_artifact_id=guide,
            attempt_ids=["attempt-revert"],
            refs=refs_b,
            outcome="passed",
            case_results=[{"case_id": case_id, "result": "resolved"}],
        )
        h.integrate(
            "revert-verified-change",
            operation="revert",
            expected_refs=refs_b,
            result_refs=refs_c,
            case_ids=[case_id],
            reason="regression discovered after the previous verification",
        )

        case = h.graph.cases[case_id]
        expected = vector["expected"]
        self.assertEqual(expected["outcome"], case["outcome"])
        self.assertEqual(expected["evidence_state"], case["evidence_state"])
        self.assertEqual(expected["integration_state"], case["integration_state"])

    def test_work_evidence_integration_and_release_states_are_not_synonyms(
        self,
    ) -> None:
        vector = fixture("state-separation.json")
        h = self.harness()
        case_id = vector["case_id"]
        refs_a = h.base_refs
        refs_b = ref_set(
            h.primary_repo_id, h.primary_component, "state-separation-result"
        )
        h.open_case(case_id)
        guide = h.guide("guide-state", refs_a, case_ids=[case_id])
        h.start_attempt("attempt-state", guide, [case_id], refs_a)
        h.progress_attempt("attempt-state", refs_b)
        before_merge = h.graph.cases[case_id]
        self.assertEqual("implemented", before_merge["work_state"])
        self.assertEqual("unverified", before_merge["evidence_state"])
        self.assertEqual("unmerged", before_merge["integration_state"])
        self.assertEqual("not-deployed", before_merge["release_state"])

        h.integrate(
            "merge-state",
            operation="merge",
            expected_refs=refs_a,
            result_refs=refs_b,
            attempt_ids=["attempt-state"],
        )
        after_merge = h.graph.cases[case_id]
        self.assertEqual("open", after_merge["outcome"])
        self.assertEqual("merged", after_merge["integration_state"])
        self.assertEqual("unverified", after_merge["evidence_state"])

        h.verify(
            "verify-state",
            guide_artifact_id=guide,
            attempt_ids=["attempt-state"],
            refs=refs_b,
            outcome="passed",
            case_results=[{"case_id": case_id, "result": "resolved"}],
        )
        after_verify = h.graph.cases[case_id]
        self.assertEqual("verified_resolved", after_verify["outcome"])
        self.assertEqual("verified", after_verify["evidence_state"])
        self.assertEqual("not-deployed", after_verify["release_state"])

        h.append(
            "evt-release-deployed-state",
            "release_recorded",
            {"release_state": "deployed", "ref_set": refs_b, "case_ids": [case_id]},
            scope=h.scope(refs_b),
        )
        self.assertEqual("deployed", h.graph.cases[case_id]["release_state"])
        h.append(
            "evt-release-live-state",
            "release_recorded",
            {
                "release_state": "live-verified",
                "ref_set": refs_b,
                "case_ids": [case_id],
                "live_evidence": "https://status.example.test/receipts/live-state",
            },
            scope=h.scope(refs_b),
        )
        case = h.graph.cases[case_id]
        expected = vector["expected"]
        for key, value in expected.items():
            self.assertEqual(value, case[key])

    def test_flaky_verification_requires_a_new_hypothesis_or_rca_before_retry(
        self,
    ) -> None:
        vector = fixture("flaky-retry.json")
        h = self.harness()
        case_id = vector["case_id"]
        refs = h.base_refs
        h.open_case(case_id)
        guide = h.guide("guide-flaky", refs, case_ids=[case_id])
        h.start_attempt("attempt-flaky-first", guide, [case_id], refs)
        h.progress_attempt("attempt-flaky-first", refs)
        h.verify(
            "verify-flaky",
            guide_artifact_id=guide,
            attempt_ids=["attempt-flaky-first"],
            refs=refs,
            outcome="flaky",
            case_results=[{"case_id": case_id, "result": "flaky"}],
        )
        with self.assertRaisesRegex(ValueError, vector["expected"]["rejected_error"]):
            h.start_attempt("attempt-flaky-blind-retry", guide, [case_id], refs)
        h.start_attempt(
            "attempt-flaky-new-rca",
            guide,
            [case_id],
            refs,
            hypothesis="hypothesis-after-clock-trace",
            root_cause="root-cause-after-environment-analysis",
        )
        graph = h.graph
        expected = vector["expected"]
        self.assertEqual(
            expected["evidence_state"], graph.cases[case_id]["evidence_state"]
        )
        self.assertEqual(expected["attempts"], len(graph.attempts))

    def test_flaky_environmental_and_inconclusive_verifies_do_not_close_cases(
        self,
    ) -> None:
        vector = fixture("nonconclusive-verifies.json")
        h = self.harness()
        refs = h.base_refs
        expected = vector["expected"]
        observed_states: list[str] = []
        for outcome in expected["evidence_states"]:
            case_id = f"case-verify-{outcome}"
            guide = f"guide-verify-{outcome}"
            attempt = f"attempt-verify-{outcome}"
            h.open_case(case_id)
            guide_artifact = h.guide(guide, refs, case_ids=[case_id])
            h.start_attempt(attempt, guide_artifact, [case_id], refs)
            h.progress_attempt(attempt, refs)
            h.verify(
                f"verify-{outcome}",
                guide_artifact_id=guide_artifact,
                attempt_ids=[attempt],
                refs=refs,
                outcome=outcome,
                case_results=[{"case_id": case_id, "result": outcome}],
            )
            case = h.graph.cases[case_id]
            self.assertEqual(expected["outcome"], case["outcome"])
            observed_states.append(case["evidence_state"])
        self.assertEqual(expected["evidence_states"], observed_states)

    def test_accepted_risk_deferred_and_regressed_are_distinct_case_outcomes(
        self,
    ) -> None:
        vector = fixture("case-outcomes.json")
        h = self.harness()
        accepted = "case-accepted-risk"
        deferred = "case-deferred"
        regressed = "case-regressed"
        for case_id in [accepted, deferred, regressed]:
            h.open_case(case_id)
        h.append(
            "evt-outcome-accepted-risk",
            "case_outcome_recorded",
            {
                "outcome": "accepted-risk",
                "case_ids": [accepted],
                "reason": "owner accepts the explicitly bounded risk",
                "review_after": "2026-08-31",
            },
        )
        h.append(
            "evt-outcome-deferred",
            "case_outcome_recorded",
            {
                "outcome": "deferred",
                "case_ids": [deferred],
                "reason": "delivery sequence makes this work intentionally later",
                "review_after": "2026-09-15",
            },
        )
        h.observe("outcome-regressed", regressed, h.base_refs, "regressed")
        expected = vector["expected"]
        graph = h.graph
        self.assertEqual(expected["accepted"], graph.cases[accepted]["outcome"])
        self.assertEqual(expected["deferred"], graph.cases[deferred]["outcome"])
        self.assertEqual(expected["regressed"], graph.cases[regressed]["outcome"])
        self.assertEqual(
            expected["regressed_evidence"], graph.cases[regressed]["evidence_state"]
        )
        accepted_gate = resolve(h.root, h.request("impl-guide", [accepted]))
        deferred_gate = resolve(h.root, h.request("impl-guide", [deferred]))
        self.assertEqual("ambiguous", accepted_gate["status"])
        self.assertEqual("ambiguous", deferred_gate["status"])

    def test_legacy_root_is_preserved_without_a_mass_migration(self) -> None:
        vector = fixture("legacy-root.json")
        h = self.harness()
        case_id = vector["case_id"]
        h.open_case(
            case_id,
            history_incomplete=True,
            legacy_root="legacy:pre-v4/code-review-v1",
        )
        _, review = h.run_and_artifact(
            "legacy-review", run_type="review", artifact_type="legacy", refs=h.base_refs
        )
        result = resolve(
            h.root,
            h.request(
                "impl-guide",
                [case_id],
                source_artifact_id=review,
                source_ref_set=h.base_refs,
            ),
        )
        lint_result = lint(h.root)
        expected = vector["expected"]
        self.assertEqual("complete", result["status"])
        self.assertIn("HISTORY_INCOMPLETE:" + case_id, result["warnings"])
        self.assertEqual(
            expected["history_incomplete"], h.graph.cases[case_id]["history_incomplete"]
        )
        self.assertEqual(expected["lint_status"], lint_result["status"])
        self.assertTrue(
            any(
                warning.startswith(expected["warning"])
                for warning in lint_result["warnings"]
            )
        )

    def test_split_merge_and_duplicate_cases_remain_explicit_relations(self) -> None:
        vector = fixture("case-relations.json")
        h = self.harness()
        for case_id in [
            "case-parent",
            "case-child-one",
            "case-child-two",
            "case-merge-source",
            "case-merge-canonical",
            "case-duplicate-source",
            "case-duplicate-canonical",
        ]:
            h.open_case(case_id)
        h.append(
            "evt-relation-split",
            "case_related",
            {
                "relation": "split",
                "source_case_id": "case-parent",
                "target_case_ids": ["case-child-one", "case-child-two"],
            },
        )
        h.append(
            "evt-relation-merge",
            "case_related",
            {
                "relation": "merged_into",
                "source_case_id": "case-merge-source",
                "target_case_ids": ["case-merge-canonical"],
            },
        )
        h.append(
            "evt-relation-duplicate",
            "case_related",
            {
                "relation": "duplicate_of",
                "source_case_id": "case-duplicate-source",
                "target_case_ids": ["case-duplicate-canonical"],
            },
        )
        graph = h.graph
        expected = vector["expected"]
        self.assertEqual(expected["split"], graph.cases["case-parent"]["outcome"])
        self.assertEqual(expected["merge"], graph.cases["case-merge-source"]["outcome"])
        self.assertEqual(
            expected["duplicate"], graph.cases["case-duplicate-source"]["outcome"]
        )
        relation_gate = resolve(h.root, h.request("impl-guide", ["case-parent"]))
        self.assertEqual("ambiguous", relation_gate["status"])
        self.assertIn(
            "CASE_RELATION_REQUIRES_CANONICAL_TARGET:case-parent",
            relation_gate["reasons"],
        )

    def test_multirepository_guide_requires_the_full_explicit_ref_set(self) -> None:
        vector = fixture("multirepo.json")
        h = self.harness()
        api_refs = ref_set("repo-api", "api", "base-api")
        worker_refs = ref_set("repo-api", "worker", "base-worker")
        api_monorepo_refs = combine_ref_sets(api_refs, worker_refs)
        h.register_repository("repo-api", "github.com/acme/api", api_monorepo_refs)
        case_id = vector["case_id"]
        h.open_case(case_id)
        all_refs = combine_ref_sets(h.base_refs, api_monorepo_refs)
        _, review = h.observe("cross-repo-review", case_id, all_refs, "open")
        complete = resolve(
            h.root,
            h.request(
                "impl-guide",
                [case_id],
                source_artifact_id=review,
                source_ref_set=all_refs,
            ),
        )
        incomplete = resolve(
            h.root,
            h.request(
                "impl-guide",
                [case_id],
                source_artifact_id=review,
                source_ref_set=h.base_refs,
            ),
        )
        expected = vector["expected"]
        self.assertEqual(expected["repositories"], len(h.graph.repositories))
        self.assertEqual(expected["ref_components"], len(all_refs))
        self.assertEqual(expected["resolver_status"], complete["status"])
        self.assertEqual("stale", incomplete["status"])
        self.assertIn("SOURCE_ARTIFACT_REF_MISMATCH", incomplete["reasons"])

    def test_manual_hotfix_and_every_integration_transition_stay_in_history(
        self,
    ) -> None:
        vector = fixture("manual-events.json")
        h = self.harness()
        case_id = vector["case_id"]
        h.open_case(case_id)
        prior = h.base_refs
        operations = [
            "manual_hotfix",
            "cherry_pick",
            "rebase",
            "override",
            "revert",
            "rollback",
        ]
        for number, operation in enumerate(operations, start=1):
            result = ref_set(h.primary_repo_id, h.primary_component, f"manual-{number}")
            h.integrate(
                f"manual-{operation}",
                operation=operation,
                expected_refs=prior,
                result_refs=result,
                case_ids=[case_id],
                reason=f"record {operation} as an immutable genealogy event",
            )
            prior = result
        graph = h.graph
        integration_events = [
            event
            for event in graph.events.values()
            if event["event_type"] == "integration_recorded"
        ]
        expected = vector["expected"]
        self.assertEqual(expected["operations"], len(integration_events))
        self.assertEqual(expected["outcome"], graph.cases[case_id]["outcome"])
        self.assertEqual(
            expected["integration_state"], graph.cases[case_id]["integration_state"]
        )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
