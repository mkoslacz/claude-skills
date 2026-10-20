from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools import workflow_codex


class ExecutorReportTests(unittest.TestCase):
    def test_executor_report_reads_trailing_and_repeated_headers(self):
        body = "**IMPL-1 — OK.** Did it.\n**IMPL-2 — OK.** Did that.\n"
        for report in (
            "**Agent 1 — Workstream A: complete.** The six-file change is ready for integration\n"
            + body,
            "Agent 1 — Workstream A: complete\n"
            + body
            + "\nSummary\nAgent 1 — Workstream A: complete\n",
        ):
            with self.subTest(report=report):
                statuses, state = workflow_codex._executor_report_lines(
                    report, ["IMPL-1", "IMPL-2"]
                )
                self.assertEqual(statuses, {"IMPL-1": "OK", "IMPL-2": "OK"})
                self.assertEqual(state, "complete")

    def test_executor_report_preserves_conflict_refusals(self):
        cases = (
            (
                "IMPL-1: OK\nIMPL-1: FAILED\nTerminal state: complete",
                "DELEGATED_EXECUTOR_STATUS: duplicate card status IMPL-1",
            ),
            (
                "Agent 1 — Workstream A: complete\n"
                "Agent 1 — Workstream A: blocked\n"
                "IMPL-1: OK",
                "DELEGATED_EXECUTOR_STATUS: duplicate terminal state",
            ),
            (
                "IMPL-1: OK\nTerminal state: complete\nTerminal state: blocked",
                "DELEGATED_EXECUTOR_STATUS: duplicate terminal state",
            ),
        )
        for report, expected in cases:
            with (
                self.subTest(report=report),
                self.assertRaisesRegex(ValueError, expected),
            ):
                workflow_codex._executor_report_lines(report, ["IMPL-1"])

    def test_final_block_lines_reads_a_relayed_out_header(self):
        final = (
            "**Agent 1 — Workstream A: complete.** The change is ready for integration\n"
            "IMPL-1: OK\nIMPL-2: OK\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "codex-A.out"
            output.write_text(
                "launcher output\nCODEX-FINAL-BEGIN\n"
                + final
                + "CODEX-FINAL-END\nlauncher footer\n",
                encoding="utf-8",
            )
            result = workflow_codex.final_block_lines(
                output.read_text(encoding="utf-8"),
                ["IMPL-1", "IMPL-2"],
                require_complete=True,
            )
        self.assertEqual(result, ({"IMPL-1": "OK", "IMPL-2": "OK"}, "complete"))


if __name__ == "__main__":
    unittest.main()
