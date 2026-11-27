from __future__ import annotations

import hashlib
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from references.learning_report_guard import (
    FINGERPRINT_PREFIX,
    HEADER,
    NO_REPETITIONS,
    SEPARATOR,
    canonical_fingerprint,
    check_corpus,
    check_path,
    gfm_cells,
    main,
    validate_document,
)


ROOT = Path(__file__).resolve().parents[1]
LEARNING = "docs/learnings/session-learnings-20260830-1200-fixture.md"


def row(label: str = "Entry 1", command: str = "`printf x &#124; wc -c`") -> str:
    return (
        f"| {label} | validated emission | `session-learnings/SKILL.md` | {command} | "
        "1 defect | verification | add a code-owned guard | zero malformed rows | "
        "`python3 references/learning_report_guard.py check --root . --corpus` | 1 |"
    )


def report(*rows: str, separator: str = SEPARATOR) -> bytes:
    body = "\n".join(rows)
    return (
        "# Session learnings — fixture\n\n"
        "## Candidate learning entries\n\n"
        f"{HEADER}\n{separator}\n{body}\n\n"
        "## Empty lenses\n\n- None\n"
    ).encode()


class LearningReportGuardTests(unittest.TestCase):
    def codes(self, data: bytes, *, strict: bool = False) -> set[str]:
        result = validate_document(LEARNING, data, strict_emission=strict)
        return {defect.code for defect in result.defects}

    def test_canonical_populated_report_passes_strict_emission(self) -> None:
        result = validate_document(LEARNING, report(row()), strict_emission=True)
        self.assertEqual((), result.defects)
        self.assertEqual(["Entry 1"], [item.entry for item in result.candidates])

    def test_empty_report_uses_the_explicit_sentinel(self) -> None:
        data = (
            "# Session learnings — empty\n\n"
            "## Candidate learning entries\n\n"
            f"{NO_REPETITIONS}\n\n"
            "## Empty lenses\n\n- gate duplication\n"
        ).encode()
        result = validate_document(LEARNING, data, strict_emission=True)
        self.assertEqual((), result.defects)
        self.assertEqual((), result.candidates)

    def test_aligned_separator_is_not_the_byte_exact_contract(self) -> None:
        aligned = "|---|---|---|---|---:|---|---|---|---|---|"
        self.assertIn(
            "candidate-separator", self.codes(report(row(), separator=aligned))
        )

    def test_raw_pipe_creates_an_extra_gfm_cell(self) -> None:
        malformed = row(command="`printf x | wc -c`")
        self.assertIn("candidate-cell-count", self.codes(report(malformed)))

    def test_backslash_pipe_is_ingestable_but_not_a_strict_producer_row(self) -> None:
        escaped = row(command=r"`rg 'left\|right' file`")
        self.assertEqual(set(), self.codes(report(escaped)))
        self.assertIn("literal-pipe", self.codes(report(escaped), strict=True))

    def test_non_table_and_escaped_final_delimiters_are_not_rows(self) -> None:
        self.assertIsNone(gfm_cells("not a table row"))
        self.assertIsNone(gfm_cells(r"| escaped final\|"))

    def test_entity_encoded_pipe_passes_and_fingerprint_hashes_stored_bytes(
        self,
    ) -> None:
        stored = row(command="`printf x &#124; wc -c`")
        result = validate_document(LEARNING, report(stored), strict_emission=True)
        expected = (
            "sha256:v1:"
            + hashlib.sha256(FINGERPRINT_PREFIX + stored.encode()).hexdigest()
        )
        self.assertEqual(expected, canonical_fingerprint(stored))
        self.assertEqual(expected, result.candidates[0].fingerprint)

    def test_nine_and_eleven_cell_rows_are_rejected(self) -> None:
        nine = "| Entry 1 | a | b | c | d | e | f | g | h |"
        eleven = "| Entry 1 | a | b | c | d | e | f | g | h | i | j |"
        self.assertIn("candidate-cell-count", self.codes(report(nine)))
        self.assertIn("candidate-cell-count", self.codes(report(eleven)))

    def test_empty_cell_and_duplicate_label_are_rejected(self) -> None:
        empty = row().replace("| verification |", "|  |", 1)
        self.assertIn("empty-candidate-cell", self.codes(report(empty)))
        result = validate_document(LEARNING, report(row(), row()), strict_emission=True)
        self.assertIn(
            "duplicate-entry-label", {defect.code for defect in result.defects}
        )

    def test_invalid_utf8_and_missing_final_lf_are_rejected(self) -> None:
        self.assertIn("invalid-utf8", self.codes(b"\xff"))
        self.assertIn("missing-final-lf", self.codes(report(row()).rstrip(b"\n")))

    def test_oversized_report_is_bounded_before_decode(self) -> None:
        data = b"x" * 1_000_001
        self.assertEqual({"report-too-large"}, self.codes(data))

    def test_a_noncanonical_entry_label_is_rejected(self) -> None:
        self.assertIn("entry-label", self.codes(report(row(label="Learning 1"))))

    def test_duplicate_heading_is_rejected_before_table_selection(self) -> None:
        data = report(row()).replace(
            b"## Empty lenses", b"## Candidate learning entries\n\n## Empty lenses"
        )
        self.assertIn("candidate-heading-count", self.codes(data))

    def test_sentinel_cannot_coexist_with_a_candidate_table(self) -> None:
        data = report(row()).replace(
            HEADER.encode(), f"{NO_REPETITIONS}\n\n{HEADER}".encode()
        )
        self.assertIn("empty-candidate-shape", self.codes(data))

    def test_missing_header_and_empty_table_are_rejected(self) -> None:
        missing_header = report(row()).replace(HEADER.encode(), b"| Wrong | Header |")
        self.assertIn("candidate-header-count", self.codes(missing_header))
        self.assertIn("missing-candidate-row", self.codes(report()))

    def test_non_data_lines_are_ignored_but_malformed_rows_fail(self) -> None:
        prose = report(row()).replace(row().encode(), b"prose only")
        self.assertIn("missing-candidate-row", self.codes(prose))
        malformed = report(row()).replace(row().encode(), b"| escaped final\\|")
        self.assertIn("candidate-row-shape", self.codes(malformed))

    def test_entry_spacing_is_byte_exact(self) -> None:
        bad = row().replace("| Entry 1 |", "|Entry 1 |", 1)
        self.assertIn("entry-spacing", self.codes(report(bad)))

    def test_crlf_is_the_only_normalization_before_validation(self) -> None:
        crlf = report(row()).replace(b"\n", b"\r\n")
        self.assertEqual(set(), self.codes(crlf, strict=True))

    def test_fixture_corpus_reports_each_file_without_executing_cells(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            learning_dir = root / "docs" / "learnings"
            learning_dir.mkdir(parents=True)
            (learning_dir / "session-learnings-20260830-1200-one.md").write_bytes(
                report(row())
            )
            (learning_dir / "session-learnings-20260830-1201-two.md").write_bytes(
                report(row(command="`printf x | wc -c`"))
            )
            results = check_corpus(root)
            self.assertEqual(2, len(results))
            self.assertEqual(
                ["candidate-cell-count"],
                [defect.code for result in results for defect in result.defects],
            )

    def test_check_path_rejects_noncanonical_and_missing_paths(self) -> None:
        with self.assertRaisesRegex(ValueError, "not a canonical learning report path"):
            check_path(ROOT, ROOT / "docs" / "learnings" / "wrong.md")
        missing = (
            ROOT / "docs" / "learnings" / "session-learnings-20260830-2359-missing.md"
        )
        with self.assertRaisesRegex(ValueError, "does not exist"):
            check_path(ROOT, missing)

    def test_cli_path_and_corpus_modes_emit_machine_readable_inventory(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            # The two markers `_root` accepts as a toolkit root, and nothing else.
            (root / "version.txt").write_text("0.0.0\n", encoding="utf-8")
            (root / "references").mkdir()
            (root / "references" / "finding_guard.py").write_text("", encoding="utf-8")
            learning = root / LEARNING
            learning.parent.mkdir(parents=True)
            learning.write_bytes(report(row()))

            output = io.StringIO()
            with redirect_stdout(output):
                status = main(
                    ["check", "--root", str(root), "--path", str(learning), "--json"]
                )
            payload = json.loads(output.getvalue())
            self.assertEqual(0, status)
            self.assertEqual(1, payload["files"])
            self.assertEqual([], payload["defects"])

            output = io.StringIO()
            with redirect_stdout(output):
                status = main(
                    ["check", "--root", str(root), "--corpus", "--strict-emission"]
                )
            self.assertEqual(0, status)
            self.assertIn("learning report guard: ok", output.getvalue())

    def test_cli_stdin_mode_reports_defects_and_refusals(self) -> None:
        bad = report(row(command="`printf x | wc -c`"))
        stdin = io.TextIOWrapper(io.BytesIO(bad), encoding="utf-8")
        stderr = io.StringIO()
        with patch("sys.stdin", stdin), redirect_stderr(stderr):
            status = main(
                [
                    "check",
                    "--root",
                    str(ROOT),
                    "--stdin-path",
                    LEARNING,
                    "--strict-emission",
                ]
            )
        self.assertEqual(1, status)
        self.assertIn("candidate-cell-count", stderr.getvalue())

        stderr = io.StringIO()
        with redirect_stderr(stderr):
            status = main(
                [
                    "check",
                    "--root",
                    str(ROOT / "missing-root"),
                    "--corpus",
                ]
            )
        self.assertEqual(2, status)
        self.assertIn("learning report guard: refused", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
