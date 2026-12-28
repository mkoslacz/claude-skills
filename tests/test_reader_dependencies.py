"""Reader repair dependencies and the independent repair transition, on synthetic input.

The package is `tests.test_reader_adjudications`'s: a few lines per document.
"""

from __future__ import annotations

import unittest

from tools import reader_dependencies as subject, report_preflight, round_evidence
from tools.reader_adjudications import read_reader_adjudications
from tests.test_reader_adjudications import (
    EARLIER,
    GUIDE as PACKAGE_GUIDE,
    REPORT,
    guide_text,
    package_artifact,
    package_texts,
)


from tests.test_review_cycle_phase_contract import CONTRACT

PACKAGE_REPORT = REPORT
SUPPLEMENT = "docs/impl-guides/reader-dependency-20260104-0100.md"


def artifact(path):
    return package_artifact(path)


class PreservedReaderDependencyTests(unittest.TestCase):
    def setUp(self):
        self.text = package_texts()[PACKAGE_REPORT]
        self.guide = artifact(PACKAGE_GUIDE)
        self.rows = read_reader_adjudications(
            self.text,
            artifact_path=PACKAGE_REPORT,
            root=None,
            loader=artifact,
            allow_legacy=True,
        )
        self.deps = subject.report_dependencies(self.text, PACKAGE_REPORT, self.guide)
        self.corrections = [
            self.rows[f"IV-{number:02}"] | {"supplement": SUPPLEMENT}
            for number in (4, 5)
        ]
        self.iv = f"{PACKAGE_REPORT}#IV-04"
        dependency = self.deps[self.iv]
        self.supplement = (
            "## Repair measurement dependencies\n\n"
            "| Adjudication | Required by | Source | Evidence |\n|---|---|---|---|\n"
            f"| `{self.iv}` | `{dependency['dependency_card']}` | "
            f"`{dependency['dependency_source']}` | {dependency['dependency_evidence']} |\n"
        )

    def test_the_dependency_binds_05_and_28_to_17_and_only_reader_moves_owner(
        self,
    ):
        self.assertEqual(
            set(self.deps), {f"{PACKAGE_REPORT}#IV-04", f"{PACKAGE_REPORT}#IV-05"}
        )
        rows = subject.bind_dependencies(
            self.supplement, self.text, PACKAGE_REPORT, self.guide, self.corrections
        )
        self.assertEqual(rows[0]["card"], f"{PACKAGE_GUIDE}#IMPL-2")
        self.assertEqual(rows[0]["dependency_card"], f"{PACKAGE_GUIDE}#IMPL-1")
        self.assertTrue(rows[0]["source"].endswith("#OP-05"))
        original = guide_text()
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
                PACKAGE_REPORT,
                self.guide,
                (*rows, self.rows["IV-01"], self.rows["IV-02"]),
                frozenset({f"{PACKAGE_GUIDE}#IMPL-1", f"{PACKAGE_GUIDE}#IMPL-3"}),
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
                    PACKAGE_REPORT,
                    self.guide,
                    allow_legacy=False,
                )

    def test_missing_reader_is_refused_before_dispatch_without_disappearing_card(self):
        selected = frozenset({f"{PACKAGE_GUIDE}#IMPL-1"})
        errors = subject.feasibility_errors(
            self.text,
            PACKAGE_REPORT,
            self.guide,
            subject.bind_dependencies(
                self.supplement,
                self.text,
                PACKAGE_REPORT,
                self.guide,
                self.corrections[:1],
            ),
            selected,
        )
        self.assertEqual(len(errors), 1)
        self.assertIn("IV-05", errors[0])
        self.assertIn("IMPL-1", errors[0])

    def test_verified_owner_reader_requires_its_dependency_mapping_before_dispatch(
        self,
    ):
        selected = frozenset({f"{PACKAGE_GUIDE}#IMPL-1", f"{PACKAGE_GUIDE}#IMPL-3"})
        corrections = (*self.corrections, self.rows["IV-01"], self.rows["IV-02"])
        errors = subject.feasibility_errors(
            self.text, PACKAGE_REPORT, self.guide, corrections, selected
        )
        self.assertEqual(len(errors), 1)
        self.assertIn("IV-04 has no admitted dependency scope", errors[0])
        bound = subject.bind_dependencies(
            self.supplement, self.text, PACKAGE_REPORT, self.guide, corrections
        )
        self.assertEqual(
            [],
            subject.feasibility_errors(
                self.text, PACKAGE_REPORT, self.guide, bound, selected
            ),
        )

    def test_preserved_red_readers_block_known_noop_card_before_dispatch(self):
        selected = frozenset({f"{PACKAGE_GUIDE}#IMPL-4"})
        errors = subject.feasibility_errors(
            self.text, PACKAGE_REPORT, self.guide, (), selected
        )
        self.assertEqual(len(errors), 1)
        for number in (3,):
            self.assertTrue(any(f"IV-{number:02}" in error for error in errors))
        admitted = tuple(self.rows[f"IV-{number:02}"] for number in (3,))
        self.assertEqual(
            [],
            subject.feasibility_errors(
                self.text, PACKAGE_REPORT, self.guide, admitted, selected
            ),
        )

    def test_carried_original_readers_keep_latest_known_prerequisites(self):
        future = "docs/impl-guides/carried-head-20260104-0101.md"
        original = EARLIER
        carried = (
            f"## Verification moment\n- **Previous verification-chain head:** `{PACKAGE_REPORT}`\n"
            "## Carried target IVs\n| Finding | Card |\n|---|---|\n"
            + "\n".join(
                f"| `{original}#IV-{number:02}` | `{PACKAGE_GUIDE}#IMPL-4` |"
                for number in (3,)
            )
        )

        def load(path):
            text = package_texts()[path]
            return report_preflight._guard()._artifact_from_text(path, text)[0], text

        selected = frozenset({f"{PACKAGE_GUIDE}#IMPL-4"})
        errors = subject.feasibility_errors(
            carried, future, self.guide, (), selected, loader=load
        )
        self.assertEqual(len(errors), 1)
        for number in (3,):
            self.assertTrue(
                any(f"{PACKAGE_REPORT}#IV-{number:02}" in e for e in errors)
            )
        self.assertEqual(
            [],
            subject.feasibility_errors(
                carried,
                future,
                self.guide,
                tuple(self.rows[f"IV-{number:02}"] for number in (3,)),
                selected,
                loader=load,
            ),
        )

    def test_performer_cannot_invent_dependency_or_change_evidence_or_source(self):
        for before, after in (
            ("#OP-17", "#OP-67"),
            ("#IMPL-1", "#IMPL-4"),
            ("are admitted first.", "are useful."),
            ("#IV-04", "#IV-14"),
        ):
            with self.subTest(after=after), self.assertRaises(ValueError):
                subject.bind_dependencies(
                    self.supplement.replace(before, after),
                    self.text,
                    PACKAGE_REPORT,
                    self.guide,
                    self.corrections,
                )
        self.assertEqual(
            subject.report_dependencies(
                self.text.replace("are admitted first.", "may be related."),
                PACKAGE_REPORT,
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
                report, PACKAGE_REPORT, self.guide, allow_legacy=False
            )[self.iv],
            self.deps[self.iv],
        )
        rows = subject.bind_dependencies(
            self.supplement, report, PACKAGE_REPORT, self.guide, self.corrections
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
            checked.replace("#IV-04", "#IV-05"),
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


if __name__ == "__main__":
    unittest.main()
