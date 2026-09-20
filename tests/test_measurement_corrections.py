"""Carry adjudicated readers without reviving asystent-2's rejected criteria."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests import test_protected_runtime_record as protected_fixtures
from tools import round_evidence as evidence
from tools.protected_runtime_record import produce_record


class MeasurementCorrectionTests(unittest.TestCase):
    SOURCE = "docs/audits/operator-findings.md"
    ORIGINAL = "docs/impl-guides/alpha-impl-guide.md"
    ADJUDICATION = "docs/impl-guides/alpha-verify-report-1.md"
    CORRECTION = "docs/impl-guides/reader-impl-guide.md"
    VERIFIED = "docs/impl-guides/reader-verify-report.md"
    SUCCESSOR = "docs/impl-guides/recovery-impl-guide.md"
    CASES = (
        (
            "OP-54",
            "IMPL-78",
            "IV-04",
            "IMPL-105",
            "compare the entire stdout",
            "compare stable data",
        ),
        (
            "OP-26",
            "IMPL-11",
            "IV-01",
            "IMPL-102",
            "state must occur only inside the record",
            "read data.record.state; coverage.state remains legal",
        ),
    )

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        evidence.git(self.root, "init", "-q")
        evidence.git(self.root, "config", "user.name", "fixture")
        evidence.git(self.root, "config", "user.email", "fixture@example.invalid")
        fixture = protected_fixtures.ProtectedRuntimeRecordTests()
        native = fixture.native_file("claude", self.root)
        payload = produce_record("claude", native, fixture.state("run-1"))
        self.admission = (
            f"\n## Verification moment\n- **Commit:** `{fixture.HEAD}`\n\n## Protected independent admission\n\n```json\n"
            + payload
            + "```\n"
        )
        self.write(
            self.SOURCE,
            "## Findings\n\n| ID | Requirement |\n|---|---|\n| OP-54 | Read does not mutate module state or work counters. |\n| OP-26 | A commitment has its own lifecycle state. |\n",
        )
        self.write(
            self.ORIGINAL,
            "\n".join(
                f"### {original}: original\n\n**Source:** `{self.SOURCE}#{source}`\n\n#### Definition of Done\n- {old}\n"
                for source, original, _iv, _correction, old, _new in self.CASES
            ),
        )
        self.write(
            self.ADJUDICATION,
            f"- **Source reports:** {self.SOURCE}\n\n## Findings\n\n| ID | Problem |\n|---|---|\n"
            + "\n".join(
                f"| {iv} | {source}'s reader is defective; preserve its requirement. |"
                for source, _original, iv, _correction, _old, _new in self.CASES
            )
            + self.admission,
        )
        self.write(
            self.CORRECTION,
            "\n".join(
                f"### {correction}: reader repair\n\n**Source:** `{self.ADJUDICATION}#{iv}`\n\n#### Definition of Done\n- {new}\n"
                for _source, _original, iv, correction, _old, new in self.CASES
            ),
        )
        self.write(
            self.VERIFIED,
            "## Card verification\n\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            + "\n".join(
                f"| `{self.CORRECTION}#{correction}` | verified | Independent reading and negative control. |"
                for _source, _original, _iv, correction, _old, _new in self.CASES
            )
            + self.admission,
        )
        self.successor = (
            "### IMPL-108: continuation\n\n**Source:** "
            + ", ".join(f"`{self.SOURCE}#{source}`" for source, *_ in self.CASES)
            + "\n\n## Measurement corrections\n\n| Source | Original card | Adjudication | Correction card | Verification | Rejected reading | Adopted reading |\n|---|---|---|---|---|---|---|\n"
            + "\n".join(
                f"| `{self.SOURCE}#{source}` | `{self.ORIGINAL}#{original}` | `{self.ADJUDICATION}#{iv}` | `{self.CORRECTION}#{correction}` | `{self.VERIFIED}` | {old} | {new} |"
                for source, original, iv, correction, old, new in self.CASES
            )
            + "\n"
        )
        self.write(self.SUCCESSOR, self.successor)
        self.commit()

    def write(self, path: str, text: str) -> None:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)

    def commit(self) -> None:
        evidence.git(self.root, "add", "-A")
        evidence.git(self.root, "commit", "-qm", "fixture evidence")

    def errors(self, text: str | None = None) -> list[str]:
        return evidence.measurement_correction_errors(
            self.root, self.SUCCESSOR, self.successor if text is None else text
        )

    def assert_refused(self, diagnostic: str, text: str | None = None) -> None:
        """Run admission and inspect its diagnostic, independently of fixture authoring."""
        self.assertIn(diagnostic, " ".join(self.errors(text)))

    def test_both_adjudicated_readers_carry_without_importing_source_closure(
        self,
    ) -> None:
        self.assertEqual(self.errors(), [])
        from tools.report_preflight import _guard

        guard = _guard()
        parsed = guard.parse_artifact(self.root, self.root / self.SUCCESSOR)
        self.assertEqual(parsed.verifications, {})
        self.assertEqual(
            set(parsed.cards[0].sources),
            {f"{self.SOURCE}#OP-54", f"{self.SOURCE}#OP-26"},
        )

    def test_performer_cannot_replace_adopted_reader_or_source(self) -> None:
        for old, new, message in (
            ("compare stable data |", "always pass |", "must quote"),
            (
                f"`{self.SOURCE}#OP-54` |",
                f"`{self.SOURCE}#OP-26` |",
                "not retained by original",
            ),
            (
                f"`{self.CORRECTION}#IMPL-105` |",
                f"`{self.CORRECTION}#IMPL-102` |",
                "exact adjudication",
            ),
            (
                f"`{self.ADJUDICATION}#IV-04` |",
                f"`{self.ADJUDICATION}#IV-01` |",
                "exact adjudication",
            ),
        ):
            with self.subTest(new=new):
                self.assertIn(
                    message, " ".join(self.errors(self.successor.replace(old, new)))
                )

    def test_original_rejected_reader_cannot_be_reintroduced(self) -> None:
        text = self.successor.replace(
            "compare stable data |", "compare the entire stdout |"
        )
        self.assertIn("must quote", " ".join(self.errors(text)))

    def test_verified_card_for_an_unrelated_source_is_not_adjudication(self) -> None:
        text = (self.root / self.ADJUDICATION).read_text().replace("OP-54's", "OP-26's")
        self.write(self.ADJUDICATION, text)
        self.commit()
        self.assert_refused("does not bind")

    def test_a_partial_or_writer_claim_never_authorizes_measurement_change(
        self,
    ) -> None:
        for verdict in ("partial", "not checked", "implemented"):
            with self.subTest(verdict=verdict):
                original = (self.root / self.VERIFIED).read_text()
                self.write(
                    self.VERIFIED, original.replace("| verified |", f"| {verdict} |")
                )
                self.commit()
                self.assertTrue(self.errors())
                self.write(self.VERIFIED, original)
                self.commit()
        self.write(
            self.VERIFIED,
            (self.root / self.VERIFIED).read_text().replace(self.admission, ""),
        )
        self.commit()
        self.assert_refused("independent correction admission")

    def test_uncommitted_history_edit_and_duplicate_override_are_refused(self) -> None:
        target = self.root / self.CORRECTION
        target.write_text(target.read_text() + "\nUncommitted change\n")
        self.assert_refused("not committed unchanged")
        evidence.git(self.root, "restore", self.CORRECTION)
        row = self.successor.splitlines()[-2]
        self.assert_refused("competing", self.successor + row + "\n")

    def test_committed_legacy_prose_does_not_weaken_new_draft_admission(self) -> None:
        from tools.report_preflight import admission_payload

        legacy = (
            (self.root / self.VERIFIED)
            .read_text()
            .replace(
                "## Protected independent admission\n",
                "## Protected independent admission\nHistorical admission explanation.\n",
            )
        )
        self.write(self.VERIFIED, legacy)
        self.commit()
        self.assertEqual(self.errors(), [])
        self.assertTrue(admission_payload(legacy)[1])
        for altered in (
            legacy + "\n```json\n{}\n```\n",
            legacy.replace("```json", "```JSON"),
            legacy.replace(
                '"verifier_resolved_model":"accepted-model"',
                '"verifier_resolved_model":""',
            ),
        ):
            with self.subTest(altered=altered[-90:]):
                self.write(self.VERIFIED, altered)
                self.commit()
                self.assert_refused("independent correction admission")
                self.write(self.VERIFIED, legacy)
                self.commit()

    def test_report_commit_binds_its_independent_launch_record(self) -> None:
        original = (self.root / self.VERIFIED).read_text()
        for commit in ("b" * 40, "HEAD", ""):
            with self.subTest(commit=commit):
                self.write(
                    self.VERIFIED,
                    original.replace(
                        f"- **Commit:** `{'a' * 40}`", f"- **Commit:** `{commit}`"
                    ),
                )
                self.commit()
                self.assert_refused("independent correction")
                self.write(self.VERIFIED, original)
                self.commit()

    def test_no_correction_means_no_history_load(self) -> None:
        with patch.object(evidence, "git", side_effect=AssertionError("history read")):
            self.assertEqual(self.errors("### IMPL-1: ordinary card\n"), [])


if __name__ == "__main__":
    unittest.main()
