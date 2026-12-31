"""`tools/version_comparison.py`: what the verifier's report leaves out, and a lost record."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

from tools import version_comparison as subject


class UnaccountedDifferenceTests(unittest.TestCase):
    RECORD = {"old": "a" * 40, "new": "b" * 40, "differences": 4, "list": "list.txt"}

    def test_every_number_of_the_list_is_accounted_for(self) -> None:
        line = "- **Version comparison bbbbbbbbbbbb:**"
        for name, report, missing in (
            ("each", f"{line} D1 intended, IMPL-1; `D2`, D3 and D4 defect, IV-01", ""),
            ("a range", f"{line} `D1-D3` intended, IMPL-2\n  - D4 defect, IV-01", ""),
            ("one left out", f"{line} D1-D2, D4", "D3"),
            ("another line", f"{line} D1-D3\n- **Lost behaviour b:** D4", "D4"),
            ("no line", "- **Lost behaviour b:** D1-D4", "no version comparison"),
        ):
            with self.subTest(name):
                said = subject.unaccounted(self.RECORD, report)
                self.assertEqual(bool(missing), bool(said), said)
                self.assertIn(missing, said)

    def test_nothing_is_owed_without_a_list(self) -> None:
        for record in ({}, {**self.RECORD, "not_run": "no consent"}):
            self.assertEqual("", subject.unaccounted(record, "a report"))
        empty = {**self.RECORD, "differences": 0}
        self.assertEqual(
            "", subject.unaccounted(empty, "- **Version comparison b:** none")
        )

    def test_a_run_named_by_a_path_keeps_its_list_inside_git(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            subprocess.run(["git", "init", "--quiet", str(root)], check=True)
            kept = {
                name: subject.private_directory(root, name)
                for name in ("run-1", f"{root}/runs/run-1", "../../runs/run-1", "..")
            }
            for name, folder in kept.items():
                with self.subTest(name):
                    self.assertEqual(
                        root / ".git" / f"plumbrule-{subject.STEP}",
                        folder.resolve().parent,
                    )
        self.assertEqual(4, len(set(kept.values())))

    def test_a_record_that_cannot_be_read_is_said_to_the_verifier(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            lost = subject.load(root / "gone.json", root, "a" * 40, "a" * 40)
        self.assertIn("gone.json", lost["not_run"])
        self.assertIn("not compared", subject.question(lost)["answer"][0])


if __name__ == "__main__":
    unittest.main()
