"""Preserved round-14 reader dependencies and the independent repair transition."""

from __future__ import annotations

import unittest
from dataclasses import replace
from pathlib import Path

from tools import reader_dependencies as subject, report_preflight, round_evidence
from tools.reader_adjudications import read_reader_adjudications
from tests.test_review_cycle_phase_contract import (
    CONTRACT,
    CARD_A,
    CARD_B,
    CARDS,
    GUIDE,
    SOURCE_OP_01,
    IMPL_1,
    IMPL_2,
    VERIFY_1,
    VERIFY_2,
    machine,
    implementation,
    verification,
    admit_and_accept_implementation,
)


FIXTURES = Path(__file__).parent / "fixtures" / "asystent-round14"
REAL_GUIDE = "docs/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md"
REAL_REPORT = REAL_GUIDE[:-3] + "-verify-report-20260921-2258.md"
SUPPLEMENT = "docs/impl-guides/reader-dependency-20260922-0100.md"


def artifact(path):
    return report_preflight._guard()._artifact_from_text(
        path, (FIXTURES / Path(path).name).read_text()
    )[0]


class PreservedReaderDependencyTests(unittest.TestCase):
    def setUp(self):
        self.text = (FIXTURES / Path(REAL_REPORT).name).read_text()
        self.guide = artifact(REAL_GUIDE)
        self.rows = read_reader_adjudications(
            self.text, artifact_path=REAL_REPORT, loader=artifact, allow_legacy=True
        )
        self.deps = subject.report_dependencies(self.text, REAL_REPORT, self.guide)
        self.corrections = [
            self.rows[f"IV-{number}"] | {"supplement": SUPPLEMENT}
            for number in (15, 16)
        ]
        self.iv = f"{REAL_REPORT}#IV-15"
        dependency = self.deps[self.iv]
        self.supplement = (
            "## Repair measurement dependencies\n\n"
            "| Adjudication | Required by | Source | Evidence |\n|---|---|---|---|\n"
            f"| `{self.iv}` | `{dependency['dependency_card']}` | "
            f"`{dependency['dependency_source']}` | {dependency['dependency_evidence']} |\n"
        )

    def test_real_2258_dependency_binds_05_and_28_to_17_and_only_reader_moves_owner(
        self,
    ):
        self.assertEqual(
            set(self.deps), {f"{REAL_REPORT}#IV-15", f"{REAL_REPORT}#IV-16"}
        )
        rows = subject.bind_dependencies(
            self.supplement, self.text, REAL_REPORT, self.guide, self.corrections
        )
        self.assertEqual(rows[0]["card"], f"{REAL_GUIDE}#IMPL-109")
        self.assertEqual(rows[0]["dependency_card"], f"{REAL_GUIDE}#IMPL-108")
        self.assertTrue(rows[0]["source"].endswith("#OP-05"))
        original = (FIXTURES / Path(REAL_GUIDE).name).read_text()
        projected = round_evidence.effective_repair_guide(original, rows)
        ownership = round_evidence.plan_ownership(projected, 1)
        before = round_evidence.plan_ownership(original, 1)
        reader = "acceptance/probes/op_05_record_revision.py"
        self.assertIn(reader, ownership["Agent 1"])
        self.assertEqual(set(ownership["Agent 1"]) - set(before["Agent 1"]), {reader})
        self.assertEqual(
            round_evidence.plan_ownership(original, 2),
            round_evidence.plan_ownership(projected, 2),
        )
        self.assertEqual(
            subject.feasibility_errors(
                self.text,
                REAL_REPORT,
                self.guide,
                (*rows, self.rows["IV-07"], self.rows["IV-08"]),
                frozenset({f"{REAL_GUIDE}#IMPL-108", f"{REAL_GUIDE}#IMPL-110"}),
            ),
            [],
        )

    def test_new_dependency_cannot_replace_independent_evidence_with_a_placeholder(
        self,
    ):
        explicit = self.supplement.replace(
            subject.SUPPLEMENT_HEADING, subject.REPORT_HEADING
        )
        evidence = self.deps[self.iv]["dependency_evidence"]
        for placeholder in ("none", "n/a", "TODO", "dependency", "—"):
            with (
                self.subTest(placeholder=placeholder),
                self.assertRaisesRegex(
                    ValueError, "missing independent dependency evidence"
                ),
            ):
                subject.report_dependencies(
                    self.text + "\n" + explicit.replace(evidence, placeholder),
                    REAL_REPORT,
                    self.guide,
                    allow_legacy=False,
                )

    def test_missing_reader_is_refused_before_dispatch_without_disappearing_card(self):
        selected = frozenset({f"{REAL_GUIDE}#IMPL-108"})
        errors = subject.feasibility_errors(
            self.text,
            REAL_REPORT,
            self.guide,
            subject.bind_dependencies(
                self.supplement,
                self.text,
                REAL_REPORT,
                self.guide,
                self.corrections[:1],
            ),
            selected,
        )
        self.assertEqual(len(errors), 1)
        self.assertIn("IV-16", errors[0])
        self.assertIn("IMPL-108", errors[0])

    def test_verified_owner_reader_requires_its_dependency_mapping_before_dispatch(
        self,
    ):
        selected = frozenset({f"{REAL_GUIDE}#IMPL-108", f"{REAL_GUIDE}#IMPL-110"})
        corrections = (*self.corrections, self.rows["IV-07"], self.rows["IV-08"])
        errors = subject.feasibility_errors(
            self.text, REAL_REPORT, self.guide, corrections, selected
        )
        self.assertEqual(len(errors), 1)
        self.assertIn("IV-15 has no admitted dependency scope", errors[0])
        bound = subject.bind_dependencies(
            self.supplement, self.text, REAL_REPORT, self.guide, corrections
        )
        self.assertEqual(
            [],
            subject.feasibility_errors(
                self.text, REAL_REPORT, self.guide, bound, selected
            ),
        )

    def test_preserved_red_readers_block_known_noop_card_before_dispatch(self):
        selected = frozenset({f"{REAL_GUIDE}#IMPL-111"})
        errors = subject.feasibility_errors(
            self.text, REAL_REPORT, self.guide, (), selected
        )
        self.assertEqual(len(errors), 3)
        for number in (9, 10, 11):
            self.assertTrue(any(f"IV-{number:02}" in error for error in errors))
        admitted = tuple(self.rows[f"IV-{number:02}"] for number in (9, 10, 11))
        self.assertEqual(
            [],
            subject.feasibility_errors(
                self.text, REAL_REPORT, self.guide, admitted, selected
            ),
        )

    def test_carried_original_readers_keep_latest_known_prerequisites(self):
        future = "docs/impl-guides/carried-head-20260922-0101.md"
        original = REAL_REPORT.replace("2258.md", "1759.md")
        carried = (
            f"## Verification moment\n- **Previous verification-chain head:** `{REAL_REPORT}`\n"
            "## Carried target IVs\n| Finding | Card |\n|---|---|\n"
            + "\n".join(
                f"| `{original}#IV-{number:02}` | `{REAL_GUIDE}#IMPL-111` |"
                for number in (9, 10, 11)
            )
        )

        def load(path):
            text = (FIXTURES / Path(path).name).read_text()
            return report_preflight._guard()._artifact_from_text(path, text)[0], text

        selected = frozenset({f"{REAL_GUIDE}#IMPL-111"})
        errors = subject.feasibility_errors(
            carried, future, self.guide, (), selected, loader=load
        )
        self.assertEqual(len(errors), 3)
        for number in (9, 10, 11):
            self.assertTrue(any(f"{REAL_REPORT}#IV-{number:02}" in e for e in errors))
        self.assertEqual(
            [],
            subject.feasibility_errors(
                carried,
                future,
                self.guide,
                tuple(self.rows[f"IV-{number:02}"] for number in (9, 10, 11)),
                selected,
                loader=load,
            ),
        )

    def test_performer_cannot_invent_dependency_or_change_evidence_or_source(self):
        for before, after in (
            ("#OP-17", "#OP-67"),
            ("#IMPL-108", "#IMPL-112"),
            ("are admitted first.", "are useful."),
            ("#IV-15", "#IV-14"),
        ):
            with self.subTest(after=after), self.assertRaises(ValueError):
                subject.bind_dependencies(
                    self.supplement.replace(before, after),
                    self.text,
                    REAL_REPORT,
                    self.guide,
                    self.corrections,
                )
        self.assertEqual(
            subject.report_dependencies(
                self.text.replace("are admitted first.", "may be related."),
                REAL_REPORT,
                self.guide,
            ),
            {},
        )

    def test_new_explicit_report_dependency_and_fresh_verification_bind_exact_scope(
        self,
    ):
        report = self.text + self.supplement.replace(
            subject.SUPPLEMENT_HEADING, subject.REPORT_HEADING
        )
        self.assertEqual(
            subject.report_dependencies(
                report, REAL_REPORT, self.guide, allow_legacy=False
            )[self.iv],
            self.deps[self.iv],
        )
        rows = subject.bind_dependencies(
            self.supplement, report, REAL_REPORT, self.guide, self.corrections
        )
        corrections = tuple(CONTRACT.RepairMeasurementCorrection(**row) for row in rows)
        row = corrections[0]
        checked = (
            "## Reader dependency verification\n\n"
            "| Adjudication | Reader source | Required by | Affected source | Outcome | Evidence |\n|---|---|---|---|---|---|\n"
            f"| `{row.adjudication}` | `{row.source}` | `{row.dependency_card}` | `{row.dependency_source}` | checked | result commit; reader diff; unchanged acceptance; positive/negative OP-05 and OP-17 controls |\n"
        )
        self.assertEqual(
            subject.checked_dependencies(checked, corrections), frozenset({self.iv})
        )
        for invalid in (
            checked.replace("#OP-17", "#OP-67"),
            checked.replace("checked |", "PASS |"),
            checked.replace("#IV-15", "#IV-16"),
            checked + "\n## Reader dependency verification\nNot checked\n",
            checked.replace(
                "result commit; reader diff; unchanged acceptance; positive/negative OP-05 and OP-17 controls",
                "—",
            ),
            checked.replace(
                "result commit; reader diff; unchanged acceptance; positive/negative OP-05 and OP-17 controls",
                "none",
            ),
        ):
            with self.assertRaises(ValueError):
                subject.checked_dependencies(invalid, corrections)


class VerifiedOwnerTransitionTests(unittest.TestCase):
    def subject(self):
        state = machine()
        admit_and_accept_implementation(state, implementation(IMPL_1, 1, CARDS))
        state.accept_verification(
            verification(
                report=VERIFY_1,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "partial"},
                target_ivs={f"{VERIFY_1}#IV-15": frozenset({CARD_A})},
            )
        )
        return state

    def correction(self, **changes):
        return CONTRACT.RepairMeasurementCorrection(
            **(
                {
                    "supplement": SUPPLEMENT,
                    "source": SOURCE_OP_01,
                    "card": CARD_A,
                    "adjudication": f"{VERIFY_1}#IV-15",
                    "reader_scope": "`acceptance/probes/reader.py::measure`",
                    "adopted_reading": "Wait for the write's effect; retain at_target and every conjunct.",
                    "dependency_card": CARD_B,
                    "dependency_source": SOURCE_OP_01,
                    "dependency_evidence": "Independent verifier measured the correction as prerequisite.",
                }
                | changes
            )
        )

    def test_verified_owner_keeps_status_and_affected_behaviors_need_independent_check(
        self,
    ):
        state = self.subject()
        state.begin_implementation_attempt(
            guide=GUIDE,
            attempted_cards=frozenset({CARD_B}),
            measurement_corrections=(self.correction(),),
        )
        self.assertEqual(
            state.cumulative_outcomes[CARD_A], CONTRACT.CardOutcome.VERIFIED
        )
        state.accept_implementation(
            implementation(IMPL_2, 2, frozenset({CARD_B}), feedback=VERIFY_1)
        )
        check = verification(
            report=VERIFY_2,
            implementation_report=IMPL_2,
            implementation_order=2,
            previous=VERIFY_1,
            outcomes={CARD_A: "not checked", CARD_B: "partial"},
            target_ivs={f"{VERIFY_1}#IV-15": frozenset({CARD_A})},
        )
        check = replace(
            check, measurement_corrections_checked=frozenset({f"{VERIFY_1}#IV-15"})
        )
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "affected reader dependencies"
        ):
            state.accept_verification(check)
        state.accept_verification(
            replace(
                check, measurement_dependencies_checked=frozenset({f"{VERIFY_1}#IV-15"})
            )
        )
        self.assertEqual(
            state.cumulative_outcomes[CARD_A], CONTRACT.CardOutcome.VERIFIED
        )
        self.assertEqual(state.required_implementation_cards(), frozenset({CARD_B}))
        self.assertIn(f"{VERIFY_1}#IV-15", state.open_target_ivs)

    def test_unjustified_dependency_and_missing_evidence_refuse_before_spending(self):
        for change in (
            {"dependency_card": CARD_A},
            {"dependency_source": "docs/audits/foreign.md#OP-17"},
            {"dependency_evidence": None},
        ):
            state = self.subject()
            with (
                self.subTest(change=change),
                self.assertRaises(CONTRACT.ContractViolation),
            ):
                state.begin_implementation_attempt(
                    guide=GUIDE,
                    attempted_cards=frozenset({CARD_B}),
                    measurement_corrections=(self.correction(**change),),
                )
            self.assertEqual(state.pointers.delivery_round, 1)
            self.assertIsNone(state.pointers.pending_implementation_attempt)


if __name__ == "__main__":
    unittest.main()
