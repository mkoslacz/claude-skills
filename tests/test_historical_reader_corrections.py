"""Original acceptance can receive a narrow reader correction during recovery."""

from __future__ import annotations

import unittest
from dataclasses import replace

from tests import test_measurement_corrections as fixtures
from tests import test_review_cycle_phase_contract as phase
from tests.test_round_evidence import guide as execution_guide
from tools import round_evidence as evidence


class HistoricalReaderCorrectionTests(unittest.TestCase):
    SOURCE = fixtures.DirtyRepairMeasurementTests.SOURCE
    ORIGINAL = fixtures.DirtyRepairMeasurementTests.ORIGINAL
    ADJUDICATION = fixtures.DirtyRepairMeasurementTests.ADJUDICATION
    CORRECTION = fixtures.DirtyRepairMeasurementTests.CORRECTION
    VERIFIED = fixtures.DirtyRepairMeasurementTests.VERIFIED
    SUCCESSOR = fixtures.DirtyRepairMeasurementTests.SUCCESSOR
    CASES = fixtures.DirtyRepairMeasurementTests.CASES
    SUPPLEMENT = fixtures.DirtyRepairMeasurementTests.SUPPLEMENT
    READER = fixtures.DirtyRepairMeasurementTests.READER
    PRESERVED = fixtures.DirtyRepairMeasurementTests.PRESERVED
    write = fixtures.DirtyRepairMeasurementTests.write
    commit = fixtures.DirtyRepairMeasurementTests.commit

    def setUp(self):
        fixtures.DirtyRepairMeasurementTests.setUp(self)
        self.current = "docs/impl-guides/recovery-impl-guide-20260923-1000.md"
        self.feedback = "docs/impl-guides/recovery-verify-report-20260923-1001.md"
        self.goal = self.current.removesuffix(".md") + "-goal.md"
        self.closure = "docs/impl-guides/original-verify-report-20260920-1000.md"
        self.SUPPLEMENT = "docs/impl-guides/historical-reader-20260923-1002.md"
        self.write(
            self.current,
            f"**Goal doc:** `{self.goal}`\n### IMPL-108: recovery\n**Source:** `{self.SOURCE}#OP-26`\n"
            + execution_guide(("Agent 1", "IMPL-108", "src/")),
        )
        self.write(
            self.goal,
            f"**Source reports:** `{self.SOURCE}`\n## Goal\nSame unchanged original acceptance.\n",
        )
        self.write(
            self.feedback,
            self.admission.replace(
                "## Verification moment\n",
                f"## Verification moment\n- **Impl guide:** `{self.current}`\n",
            ),
        )
        self.write(
            self.closure,
            f"## Card verification\n| Card | Outcome | Evidence |\n|---|---|---|\n| `{self.ORIGINAL}#IMPL-78` | verified | original independent evidence |\n"
            + self.admission.replace(
                "## Verification moment\n",
                f"## Verification moment\n- **Impl guide:** `{self.ORIGINAL}`\n",
            ),
        )
        self.supplement = (
            "## Historical measurement corrections\n"
            "| Source | Original card | Closure | Adjudication | Owner | Reader scope | Preserved acceptance |\n|---|---|---|---|---|---|---|\n"
            f"| `{self.SOURCE}#OP-54` | `{self.ORIGINAL}#IMPL-78` | `{self.closure}` | `{self.ADJUDICATION}#IV-04` | Agent 1 | {self.READER} | {self.PRESERVED} |\n"
        )
        self.write(self.SUPPLEMENT, self.supplement)
        self.commit()

    def rows(self):
        return evidence.repair_measurement_corrections(
            self.root, self.current, self.feedback, self.SUPPLEMENT
        )

    def test_exact_original_source_and_closure_survive_reader_only_projection(self):
        before = (self.root / self.current).read_text()
        rows = self.rows()
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row["card"], f"{self.ORIGINAL}#IMPL-78")
        self.assertEqual(row["historical_closure"], self.closure)
        self.assertEqual(
            row["adopted_reading"],
            "Correct only the instruction-triggered work census. Keep at_target unchanged "
            "and repair recalc=same_source_id as product work.",
        )
        projected = evidence.effective_repair_guide(before, rows)
        self.assertEqual(
            evidence.plan_ownership(projected, 1)["Agent 1"],
            ["src/", "acceptance/probes/op_54.py"],
        )
        self.assertEqual((self.root / self.current).read_text(), before)
        self.assertEqual(
            evidence.repair_guide_text(
                self.root, self.root / self.current, self.SUPPLEMENT, self.feedback
            ),
            projected,
        )

    def test_foreign_source_invented_current_card_owner_and_scope_are_refused(self):
        for index, (before, after) in enumerate(
            (
                ("#OP-54", "#OP-26"),
                (f"{self.ORIGINAL}#IMPL-78", f"{self.current}#IMPL-108"),
                ("Agent 1", "Agent 99"),
                (self.READER, "`src/product.py::weaken`"),
                (self.PRESERVED, "accept anything"),
            )
        ):
            with self.subTest(after=after):
                self.SUPPLEMENT = f"docs/impl-guides/invalid-historical-{index}.md"
                self.write(self.SUPPLEMENT, self.supplement.replace(before, after))
                self.commit()
                with self.assertRaises(evidence.RoundEvidenceError):
                    self.rows()

    def test_legitimate_goal_history_is_pinned_to_current_committed_bytes(self):
        original_digest = self.rows()[0]["goal_sha256"]
        target = self.root / self.goal
        target.write_text(target.read_text() + "\n**Round bound:** 16\n")
        with self.assertRaisesRegex(evidence.RoundEvidenceError, "uncommitted"):
            self.rows()
        self.commit()
        row = self.rows()[0]
        self.assertNotEqual(row["goal_sha256"], original_digest)
        self.assertEqual(row["source"], f"{self.SOURCE}#OP-54")

    def test_legacy_absence_needs_fresh_proof_and_corrupt_present_admission_is_not_legacy(
        self,
    ):
        original_path = self.closure
        original = (self.root / original_path).read_text()
        for index, admission in enumerate(
            ("No record was emitted.\n", "```json\n{}\n```\n")
        ):
            with self.subTest(admission=admission):
                self.closure = (
                    f"docs/impl-guides/legacy-verify-report-20260923-12{index:02d}.md"
                )
                self.SUPPLEMENT = (
                    f"docs/impl-guides/legacy-supplement-20260923-12{index:02d}.md"
                )
                self.write(
                    self.closure,
                    original.split("## Protected independent admission")[0]
                    + "## Protected independent admission\n"
                    + admission,
                )
                self.write(
                    self.SUPPLEMENT,
                    self.supplement.replace(original_path, self.closure),
                )
                self.commit()
                with self.assertRaisesRegex(
                    evidence.RoundEvidenceError,
                    "fresh historical attestation"
                    if index == 0
                    else "independent measurement adjudication admission",
                ):
                    self.rows()

    def test_original_closure_and_adjudication_must_be_independent(self):
        self.closure = "docs/impl-guides/unverified-verify-report-20260923-1100.md"
        original = (
            (self.root / self.VERIFIED)
            .read_text()
            .replace("| verified |", "| partial |")
        )
        self.write(self.closure, original)
        self.SUPPLEMENT = "docs/impl-guides/unverified-historical-20260923-1101.md"
        self.write(
            self.SUPPLEMENT,
            self.supplement.replace(
                "docs/impl-guides/original-verify-report-20260920-1000.md", self.closure
            ),
        )
        self.commit()
        with self.assertRaises(evidence.RoundEvidenceError):
            self.rows()


class HistoricalReaderTransitionTests(unittest.TestCase):
    def state(self):
        state = phase.machine()
        phase.admit_and_accept_implementation(
            state, phase.implementation(phase.IMPL_1, 1, phase.CARDS)
        )
        state.accept_verification(
            phase.verification(
                report=phase.VERIFY_1,
                implementation_report=phase.IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={phase.CARD_A: "verified", phase.CARD_B: "partial"},
            )
        )
        return state

    def correction(self, state, **changes):
        context = state.terminal_package_context
        return phase.CONTRACT.RepairMeasurementCorrection(
            **(
                {
                    "supplement": "docs/impl-guides/historical-20260923-1200.md",
                    "source": f"{phase.SOURCE}#OP-16",
                    "card": "docs/impl-guides/original.md#IMPL-16",
                    "adjudication": "docs/impl-guides/original-verify-report-20260923-1100.md#IV-01",
                    "reader_scope": "`acceptance/probes/op_16.py::measure`",
                    "adopted_reading": "Wait within unchanged 60 s intake contract; retain all acceptance.",
                    "verification_head": phase.VERIFY_1,
                    "historical_closure": "docs/impl-guides/original-verify-report-20260920-1000.md",
                    "execution_owner": "Agent 1",
                    "goal_doc": context.goal_doc,
                    "goal_sha256": context.goal_sha256,
                }
                | changes
            )
        )

    def test_history_is_preserved_and_fresh_check_is_required(self):
        state = self.state()
        correction = self.correction(state)
        before = dict(state.cumulative_outcomes)
        state.begin_implementation_attempt(
            guide=phase.GUIDE,
            attempted_cards=frozenset({phase.CARD_B}),
            measurement_corrections=(correction,),
        )
        self.assertEqual(dict(state.cumulative_outcomes), before)
        state.accept_implementation(
            phase.implementation(
                phase.IMPL_2, 2, frozenset({phase.CARD_B}), feedback=phase.VERIFY_1
            )
        )
        check = phase.verification(
            report=phase.VERIFY_2,
            implementation_report=phase.IMPL_2,
            implementation_order=2,
            previous=phase.VERIFY_1,
            outcomes={phase.CARD_A: "not checked", phase.CARD_B: "partial"},
        )
        with self.assertRaisesRegex(
            phase.CONTRACT.EvidenceViolation, "measurement corrections"
        ):
            state.accept_verification(check)
        state.accept_verification(
            replace(
                check,
                measurement_corrections_checked=frozenset({correction.adjudication}),
            )
        )
        self.assertEqual(
            state.cumulative_outcomes[phase.CARD_A], phase.CONTRACT.CardOutcome.VERIFIED
        )
        self.assertNotIn(correction.source, state.target_findings)
        self.assertEqual(state.pointers.delivery_round, 2)

    def test_changed_goal_foreign_source_or_fake_current_owner_card_refuses(self):
        for change in (
            {"goal_sha256": "0" * 64},
            {"source": "docs/audits/foreign.md#OP-16"},
            {"card": phase.CARD_A},
        ):
            state = self.state()
            with (
                self.subTest(change=change),
                self.assertRaises(phase.CONTRACT.ScopeViolation),
            ):
                state.begin_implementation_attempt(
                    guide=phase.GUIDE,
                    attempted_cards=frozenset({phase.CARD_B}),
                    measurement_corrections=(self.correction(state, **change),),
                )
            self.assertEqual(state.pointers.delivery_round, 1)


if __name__ == "__main__":
    unittest.main()
