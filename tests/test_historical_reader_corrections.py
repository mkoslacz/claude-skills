"""Original acceptance can receive a narrow reader correction during recovery."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tests import test_measurement_corrections as fixtures
from tests.test_finding_guard import (
    GUARD,
    GUIDE,
    IMPLEMENTATION,
    SOURCE,
    VERIFIED,
    _FindingGuardSupport,
)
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


class HistoricalAdjudicationClosureTests(_FindingGuardSupport, unittest.TestCase):
    """A replan card sourcing only the historical IV closes it with no decision row."""

    ADJUDICATION = "docs/audits/historical-reader-adjudication-op16-20260923.md"
    REPLAN = "docs/impl-guides/replan.md"
    CHECK = "docs/impl-guides/replan-verify-report-20260924-1543.md"

    def verification(self, outcome: str) -> str:
        return (
            "# Verification\n\n## Card verification\n"
            "| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{self.REPLAN}#IMPL-01` | {outcome} | fresh positive at target, "
            "negative control off target |\n\n## Handoff\n"
            f"- Source: `{self.REPLAN}`, `docs/impl-guides/replan-impl.md`\n"
            f"- Scope: `{self.REPLAN}#IMPL-01`\n- State: `{outcome}`\n"
            "- Evidence: `test:suite`\n- Next: `none`\n"
        )

    def test_verified_historical_card_closes_the_iv_and_partial_keeps_it_open(self):
        historical = f"{self.ADJUDICATION}#IV-01"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.init_git(root)
            self.write(root, "docs/audits/review.md", SOURCE)
            self.write(root, "docs/impl-guides/guide.md", GUIDE)
            self.write(root, "docs/impl-guides/impl.md", IMPLEMENTATION)
            original_closure = "docs/impl-guides/verify-report-20260917-1338.md"
            self.write(root, original_closure, VERIFIED)
            self.write(
                root,
                self.ADJUDICATION,
                "# Historical reader adjudication\n\n## Findings\n"
                "| ID | Type | Severity | Card | Problem |\n|---|---|---|---|---|\n"
                "| IV-01 | Probe defect | medium | `docs/impl-guides/guide.md#IMPL-01` "
                "| the reader misreads the original acceptance |\n\n## Handoff\n"
                "- Source: `docs/impl-guides/guide.md`\n- Scope: `IV-01`\n"
                "- State: `reviewed`\n- Evidence: `committed`\n- Next: `/impl-guide`\n",
            )
            self.assertIn(
                ("unplanned", historical, "no guide"),
                GUARD.open_findings(GUARD.analyze(root)),
            )
            self.write(
                root,
                self.REPLAN,
                f"# Replan\n\n### IMPL-01: Close the historical reader IV\n"
                f"**Source:** `{historical}`\n\n## Handoff\n"
                f"- Source: `{self.ADJUDICATION}`\n- Scope: `{historical}`\n"
                "- State: `planned`\n- Evidence: `uncommitted`\n"
                f"- Next: `/start-impl {self.REPLAN}`\n",
            )
            self.write(
                root,
                "docs/impl-guides/replan-impl.md",
                IMPLEMENTATION.replace("docs/impl-guides/guide.md", self.REPLAN)
                .replace(f"| `{self.REPLAN}#IMPL-02` | implemented | abc123 |\n", "")
                .replace("#{IMPL-01,IMPL-02}", "#IMPL-01"),
            )
            self.write(root, self.CHECK, self.verification("partial"))
            partial = GUARD.analyze(root)
            self.assertEqual(partial.errors, [])
            self.assertEqual(
                [(state, ref) for state, ref, _ in GUARD.open_findings(partial)],
                [("verification open", historical)],
            )
            self.write(root, self.CHECK, self.verification("verified"))
            verified = GUARD.analyze(root)
            self.assertEqual(verified.errors, [])
            self.assertEqual(GUARD.open_findings(verified), [])
            closed = {ref: closer for _, ref, closer in GUARD.closed_findings(verified)}
            self.assertEqual(closed[historical], self.CHECK)
            # The original requirement keeps its own untouched historical closure.
            self.assertEqual(closed["docs/audits/review.md#CR-01"], original_closure)


if __name__ == "__main__":
    unittest.main()


class PaddedHistoricalRepairTests(unittest.TestCase):
    """A historical-closure repair on a guide spelling its cards `IMPL-01`."""

    def test_either_spelling_of_the_owner_card_admits_the_repair(self) -> None:
        fixture = HistoricalReaderCorrectionTests(
            "test_exact_original_source_and_closure_survive_reader_only_projection"
        )
        write = fixture.write

        def padded(path: str, text: str) -> None:
            if path == "docs/impl-guides/recovery-impl-guide-20260923-1000.md":
                text = text.replace("IMPL-108", "IMPL-01")
            write(path, text)

        fixture.write = padded  # type: ignore[method-assign]
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        root = fixture.root.resolve()
        for cards in (
            ["IMPL-1"],
            ["IMPL-01"],
            [f"{fixture.current}#IMPL-1"],
            [f"{fixture.current}#IMPL-01"],
            # Either layout's spelling names the same guide.
            [fixture.current.replace("docs/", "docs/plumbrule/", 1) + "#IMPL-1"],
        ):
            with self.subTest(cards=cards):
                rows = evidence.repair_feasibility(
                    root, fixture.current, fixture.feedback, fixture.SUPPLEMENT, cards
                )
                self.assertEqual(
                    [fixture.closure], [row["historical_closure"] for row in rows]
                )
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "repair cards name a different guide"
        ):
            evidence.repair_feasibility(
                root,
                fixture.current,
                fixture.feedback,
                fixture.SUPPLEMENT,
                [f"{fixture.ORIGINAL}#IMPL-1"],
            )
