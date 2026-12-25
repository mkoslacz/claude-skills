"""Tests for the historical and live first-found-by census."""

from __future__ import annotations

from collections import Counter
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tools.first_found_by import SEED, WORDS, _class_rows, _read_report, census

ROOT = Path(__file__).resolve().parents[1]
SEED_REPORTS = tuple(
    f"docs/audits/pragmatic-review-report-v{number}.md" for number in range(130, 158)
)
EXPECTED_WORDS = {"consumer": 21, "matrix": 3, "review": 11, "differential": 0}
EXPECTED_SUB_ORIGINS = {
    "consumer": 21,
    "matrix": 3,
    "own-cycle": 3,
    "release-gate": 2,
    "reviewer": 5,
    "verifier": 1,
}


def _seed_quote_mismatches(
    root: Path, seed: dict[str, tuple[str, str, str]]
) -> list[str]:
    mismatches = []
    for key, (_, _, quote) in seed.items():
        report, _ = key.rsplit("#", 1)
        if quote not in _read_report(root, report):
            mismatches.append(key)
    return mismatches


def _write_report(root: Path, report: str, rows: str) -> None:
    path = root / report
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(rows, encoding="utf-8")


class SeedTests(unittest.TestCase):
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_seed_quotes_occur_in_their_exact_reports(self) -> None:
        self.assertEqual([], _seed_quote_mismatches(ROOT, SEED))

    def test_seed_keys_match_every_class_row_in_the_seed_range(self) -> None:
        rows = set()
        for report in SEED_REPORTS:
            text = _read_report(ROOT, report)
            rows.update(f"{report}#{identifier}" for identifier, _ in _class_rows(text))
        self.assertEqual(set(SEED), rows)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_a_one_character_seed_quote_change_fails_by_key(self) -> None:
        changed = dict(SEED)
        key = next(iter(changed))
        word, sub_origin, quote = changed[key]
        changed[key] = (word, sub_origin, quote[:-1] + "!")
        self.assertEqual([key], _seed_quote_mismatches(ROOT, changed))

    def test_seed_word_and_sub_origin_counts_match_adjudications(self) -> None:
        words = Counter(value[0] for value in SEED.values())
        sub_origins = Counter(value[1] for value in SEED.values())
        self.assertEqual(EXPECTED_WORDS, {word: words[word] for word in WORDS})
        self.assertEqual(EXPECTED_SUB_ORIGINS, dict(sorted(sub_origins.items())))


class CensusTests(unittest.TestCase):
    def test_clause_overrides_seed_and_oldest_release_gets_the_report(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            report = "docs/audits/pragmatic-review-report-v130.md"
            _write_report(root, report, "| CR-01 | Finding. First found by: matrix |\n")
            (root / "CHANGELOG.md").write_text(
                "## [16.12.40] - later\n" + report + "\n"
                "## [16.12.38] - older\n" + report + "\n",
                encoding="utf-8",
            )
            self.assertEqual({"16.12.38": Counter({"matrix": 1})}, census(root))

    def test_both_names_of_the_series_count_and_no_other_report_does(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            row = "| CR-01 | Finding. First found by: consumer |\n"
            new = "docs/audits/toolkit-defect-report-v998.md"
            _write_report(root, new, row)
            _write_report(root, "docs/audits/pragmatic-review-report-v999.md", row)
            _write_report(root, "docs/audits/code-review-report-v997.md", row)
            (root / "CHANGELOG.md").write_text(
                f"## [16.12.38] - release\n{new}\n", encoding="utf-8"
            )
            self.assertEqual(
                {
                    "16.12.38": Counter({"consumer": 1}),
                    "uncited": Counter({"consumer": 1}),
                },
                census(root),
            )

    def test_unseeded_valid_clause_counts_and_doubled_clause_refuses_by_key(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            report = "docs/audits/pragmatic-review-report-v999.md"
            key = f"{report}#CR-01"
            _write_report(root, report, "| CR-01 | Finding. First found by: review |\n")
            (root / "CHANGELOG.md").write_text(
                "## [16.12.38] - release\n" + report + "\n", encoding="utf-8"
            )
            self.assertEqual({"16.12.38": Counter({"review": 1})}, census(root))

            _write_report(
                root,
                report,
                "| CR-01 | Finding. First found by: review; First found by: matrix |\n",
            )
            with self.assertRaisesRegex(ValueError, key):
                census(root)

            for row in (
                "| CR-01 | Finding. First found by: consumers |\n",
                "| CR-01 | Finding with no origin |\n",
                "| CR-01 | Finding. First found by: 1 |\n",
            ):
                _write_report(root, report, row)
                with self.assertRaisesRegex(ValueError, key):
                    census(root)

    def test_cli_runs_as_script_without_repository_root_on_pythonpath(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            report = "docs/audits/pragmatic-review-report-v999.md"
            uncited = "docs/audits/pragmatic-review-report-v998.md"
            _write_report(root, report, "| CR-01 | Finding. First found by: matrix |\n")
            _write_report(
                root, uncited, "| IV-02 | Finding. First found by: review |\n"
            )
            (root / "CHANGELOG.md").write_text(
                "## [16.12.40] - later\n" + report + "\n"
                "## [16.12.38] - older\n" + report + "\n",
                encoding="utf-8",
            )

            environment = dict(os.environ)
            root_path = ROOT.resolve()
            retained = [
                entry
                for entry in os.environ.get("PYTHONPATH", "").split(os.pathsep)
                if entry and Path(entry).resolve() != root_path
            ]
            if retained:
                environment["PYTHONPATH"] = os.pathsep.join(retained)
            else:
                environment.pop("PYTHONPATH", None)
            completed = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "tools/first_found_by.py"),
                    "--root",
                    str(root),
                ],
                cwd=root,
                env=environment,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(
                0, completed.returncode, completed.stderr + completed.stdout
            )
            self.assertEqual(
                "16.12.38\tconsumer=0 matrix=1 review=0 differential=0\n"
                "uncited\tconsumer=0 matrix=0 review=1 differential=0\n"
                "TOTAL\tconsumer=0 matrix=1 review=1 differential=0\n",
                completed.stdout,
            )


if __name__ == "__main__":
    unittest.main()
