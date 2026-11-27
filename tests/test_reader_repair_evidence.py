"""Current independent reader controls retire execution prerequisites, never IVs.

The chain is `tests.test_reader_adjudications`'s synthetic package.
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools import reader_dependencies as subject, round_evidence, report_preflight
from tools.protected_runtime_record import produce_record
from tests import test_protected_runtime_record as protected_fixtures
from tests.test_reader_adjudications import (
    EARLIER,
    GUIDE as REAL_GUIDE,
    REPORT as REAL_REPORT,
    SOURCE,
    package_texts,
)

# The package's one reader IV the later report re-emits from the earlier one, so a
# repair of it names both occurrences.
CARRIED_IV = "IV-03"
CARRIED_READER = "acceptance/probes/op_33_view_membership.py"


class CurrentReaderEvidenceTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.git("init", "-q")
        self.git("config", "user.name", "fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.write("acceptance/probes/reader.py", "reader = 1\n")
        self.write("acceptance/probes/op_27_edit_surface.py", "reader = 1\n")
        self.write("acceptance/probes/op_05_record_revision.py", "reader = 1\n")
        self.write(CARRIED_READER, "reader = 1\n")
        self.write("docs/diagnostics/reader.py", "reader = 1\n")
        self.write("src/dependency.py", "behavior = 1\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "synthetic measured tree")
        self.commit = self.git("rev-parse", "HEAD").decode().strip()
        fixture = protected_fixtures.ProtectedRuntimeRecordTests()
        fixture.HEAD = self.commit
        record_directory = self.root / "docs" / "diagnostics"
        record_directory.mkdir(parents=True, exist_ok=True)
        payload = produce_record(
            "claude",
            fixture.native_file("claude", record_directory),
            fixture.state("run-1"),
        )
        self.report = "docs/impl-guides/current-verify-report-20260923-0300.md"
        self.iv = f"{REAL_REPORT}#{CARRIED_IV}"
        self.text = (
            f"## Verification moment\n- **Impl guide:** `{REAL_GUIDE}`\n- **Commit:** `{self.commit}`\n"
            f"- **Previous verification-chain head:** `{REAL_REPORT}`\n"
            "## Repair measurement verification\n| Adjudication | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{self.iv}` | checked | Reader diff inside adjudicated scope; at_target unchanged. Positive: sweep reads valid_edit=rev+1, at target. Negative: no-processing control reads valid_edit=not_applied, off target. |\n"
            "## Protected independent admission\n```json\n" + payload + "```\n"
        )

    def git(self, *args):
        return round_evidence.git(self.root, *args)

    def write(self, path, content):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)

    def load(self, path):
        text = package_texts()[path]
        return report_preflight._guard()._artifact_from_text(path, text)[0], text

    def repaired(self, text=None):
        return subject.current_reader_repairs(
            self.root,
            self.text if text is None else text,
            self.report,
            loader=self.load,
        )

    def test_current_paired_controls_reuse_reader_but_checked_carry_and_writer_do_not(
        self,
    ):
        self.assertEqual(
            self.repaired(), frozenset({self.iv, f"{EARLIER}#{CARRIED_IV}"})
        )
        for altered in (
            self.text.replace("Positive:", "Writer says:"),
            self.text.replace("Negative:", "Unexecuted proposal:"),
            self.text.replace("at target.", "off target."),
            self.text.replace("at target.", "not at target."),
            self.text.replace("off target.", "not off target."),
            self.text.replace(
                "## Protected independent admission", "## Writer admission"
            ),
            self.text.replace("| checked |", "| carried |"),
        ):
            with self.subTest(altered=altered[:80]):
                self.assertEqual(self.repaired(altered), frozenset())
        # No status/identity mutation accompanies this derived execution reading.
        self.assertIn(f"#{CARRIED_IV}", self.iv)
        self.assertNotIn("verified", self.text)

    def test_reader_dependency_or_untracked_fixture_change_invalidates_evidence(self):
        for path in (
            "acceptance/probes/reader.py",
            "src/dependency.py",
            "fixtures/new.json",
        ):
            with self.subTest(path=path):
                target = self.root / path
                old = target.read_bytes() if target.exists() else None
                self.write(path, "changed\n")
                self.assertEqual(self.repaired(), frozenset())
                if old is None:
                    target.unlink()
                else:
                    target.write_bytes(old)
                self.assertEqual(
                    self.repaired(),
                    frozenset({self.iv, f"{EARLIER}#{CARRIED_IV}"}),
                )
        self.write("docs/impl-guides/new-report.md", "new immutable evidence\n")
        self.git("add", "docs")
        self.git("commit", "-qm", "synthetic later documentary evidence")
        self.assertEqual(
            self.repaired(), frozenset({self.iv, f"{EARLIER}#{CARRIED_IV}"})
        )

    def test_resume_carries_positive_proof_but_new_negative_reading_supersedes_it(self):
        carried_path = "docs/impl-guides/carried-verify-report-20260923-0400.md"
        carried = self.text.split("## Repair measurement verification")[0].replace(
            REAL_REPORT, self.report
        )

        def load(path):
            if path == self.report:
                return report_preflight._guard()._artifact_from_text(path, self.text)[
                    0
                ], self.text
            return self.load(path)

        first = subject.current_reader_repairs(
            self.root, carried, carried_path, loader=load
        )
        self.assertIn(self.iv, first)
        self.assertEqual(
            first,
            subject.current_reader_repairs(
                self.root, carried, carried_path, loader=load
            ),
        )
        dependency_red = carried + (
            "\n## Reader dependency verification\n| Adjudication | Reader source | Required by | Affected source | Outcome | Evidence |\n|---|---|---|---|---|---|\n"
            f"| `{self.iv}` | unknown | unknown | unknown | checked | Positive: off target. Negative: off target. |\n"
        )
        self.assertNotIn(
            self.iv,
            subject.current_reader_repairs(
                self.root, dependency_red, carried_path, loader=load
            ),
        )
        failed = self.text.replace(
            REAL_REPORT + "`\n## Repair", self.report + "`\n## Repair"
        ).replace("at target.", "off target.")
        self.assertEqual(
            subject.current_reader_repairs(
                self.root, failed, carried_path, loader=load
            ),
            frozenset(),
        )

    def test_exact_reader_under_documentation_is_never_exempt_from_invalidation(self):
        def load(path):
            artifact, text = self.load(path)
            text = text.replace(CARRIED_READER, "docs/diagnostics/reader.py")
            return report_preflight._guard()._artifact_from_text(path, text)[0], text

        self.assertIn(
            self.iv,
            subject.current_reader_repairs(
                self.root, self.text, self.report, loader=load
            ),
        )
        self.write("docs/diagnostics/reader.py", "changed = True\n")
        self.assertEqual(
            subject.current_reader_repairs(
                self.root, self.text, self.report, loader=load
            ),
            frozenset(),
        )

    def test_independent_dependency_footprint_ignores_unrelated_code_but_not_reader(
        self,
    ):
        scoped = self.text.replace(
            "Reader diff inside",
            "Dependencies: `src/dependency.py`; Reader diff inside",
        )
        self.write("src/unrelated.py", "new feature\n")
        self.assertIn(self.iv, self.repaired(scoped))
        self.assertFalse(self.repaired())
        self.write("src/dependency.py", "changed dependency\n")
        self.assertFalse(self.repaired(scoped))
        for invalid in (
            "../escape",
            "/tmp/foreign",
            "src/*",
            ".",
            "./src/dependency.py",
            "src//dependency.py",
        ):
            with self.subTest(invalid=invalid):
                self.assertFalse(
                    self.repaired(scoped.replace("`src/dependency.py`", f"`{invalid}`"))
                )

    def test_dependency_evidence_binds_reader_and_exact_affected_behavior(self):
        iv = f"{REAL_REPORT}#IV-04"
        origin, content = self.load(REAL_REPORT)
        guide = self.load(REAL_GUIDE)[0]
        expected = subject.report_dependencies(content, REAL_REPORT, guide)[iv]
        source = f"{SOURCE}#OP-05"
        proof = "Reader, positive: revisions=2 at target. Reader, negative: old reader off target. Affected OP-17, positive: pure read at target. Affected OP-17, negative: processing mutant off target."
        text = self.text.replace(self.iv, iv) + (
            "\n## Carried target IVs\n| Finding | Card |\n|---|---|\n"
            f"| `{iv}` | `{REAL_GUIDE}#IMPL-2` |\n"
            "## Reader dependency verification\n| Adjudication | Reader source | Required by | Affected source | Outcome | Evidence |\n|---|---|---|---|---|---|\n"
            f"| `{iv}` | `{source}` | `{expected['dependency_card']}` | `{expected['dependency_source']}` | checked | {proof} |\n"
        )
        self.assertIn(iv, self.repaired(text))
        for before, after in (
            (source, source.replace("OP-05", "OP-67")),
            (
                expected["dependency_card"],
                expected["dependency_card"].replace("IMPL-1", "IMPL-4"),
            ),
            (
                expected["dependency_source"],
                expected["dependency_source"].replace("OP-17", "OP-67"),
            ),
            ("Affected OP-17,", "Affected OP-67,"),
        ):
            with self.subTest(after=after):
                self.assertNotIn(iv, self.repaired(text.replace(before, after)))

    def test_dependency_requires_paired_reader_and_affected_behavior_controls(self):
        evidence = "Reader, positive: measured at target. Reader, negative: old reader off target. Affected OP-17, positive: pure read at target. Affected OP-17, negative: processing mutant reddens the test."
        self.assertTrue(subject._positive_and_negative(evidence, dependency=True))
        self.assertFalse(
            subject._positive_and_negative(
                evidence.replace("pure read at target", "pure read off target"),
                dependency=True,
            )
        )
        self.assertFalse(
            subject._positive_and_negative(
                evidence.split("Affected ")[0], dependency=True
            )
        )


if __name__ == "__main__":
    unittest.main()
