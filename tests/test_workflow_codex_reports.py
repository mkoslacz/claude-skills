from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from tools import workflow_codex


ROOT = Path(__file__).resolve().parents[1]


def _close_fixture(root: Path, final: str):
    from tests.test_delegated_pipeline_integrity import _close_fixture as build

    return build(root, final, cards=("IMPL-8", "IMPL-9"))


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


class DelegatedCardAdmissionTests(unittest.TestCase):
    def test_close_receipts_admits_ok_card_and_refuses_only_failed_card(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "tests") as directory:
            agent, _ = _close_fixture(
                Path(directory),
                "IMPL-8: OK\nIMPL-9: FAILED\nTerminal state: complete",
            )
            closed = workflow_codex.close_receipts({"agents": [agent]})
            run_dir = Path(agent["workflow_executor"]).parent
            close_path = workflow_codex.write_close_record(run_dir, closed)
            record = json.loads(close_path.read_text(encoding="utf-8"))

        self.assertEqual(len(closed), 1)
        receipt = closed[0]
        self.assertEqual(
            {row["card"] for row in receipt["commits"] if row.get("card")},
            {"IMPL-8"},
        )
        self.assertEqual(receipt["delivery_paths"], ["delivered.txt"])
        self.assertNotIn("IMPL-9", receipt["remeasurement_table"])
        self.assertEqual(
            closed.refusals,
            [
                {
                    "workstream": "Agent 2 — Workstream B",
                    "cards": ["IMPL-9"],
                    "reason": "DELEGATED_CARD_COMMIT: IMPL-9 failed in the executor and has no Fixed-by commit",
                }
            ],
        )
        self.assertEqual(
            record["partial_result"],
            {
                "status": "partial",
                "admitted_workstreams": ["Agent 2 — Workstream B"],
                "refusals": closed.refusals,
            },
        )

    def test_close_writes_complete_all_ok_and_refused_all_failed_results(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "tests") as directory:
            agent, _ = _close_fixture(
                Path(directory),
                "IMPL-8: OK\nIMPL-9: OK\nTerminal state: complete",
            )
            closed = workflow_codex.close_receipts({"agents": [agent]})
            complete_path = workflow_codex.write_close_record(
                Path(agent["workflow_executor"]).parent, closed
            )
            complete = json.loads(complete_path.read_text(encoding="utf-8"))
        self.assertEqual(complete["partial_result"]["status"], "complete")
        self.assertEqual(
            {row["card"] for row in complete["delegated_execution"][0]["commits"]},
            {"IMPL-8", "IMPL-9"},
        )

        with tempfile.TemporaryDirectory(dir=ROOT / "tests") as directory:
            agent, _ = _close_fixture(
                Path(directory),
                "IMPL-8: FAILED\nIMPL-9: FAILED\nTerminal state: complete",
            )
            closed = workflow_codex.close_receipts({"agents": [agent]})
            self.assertEqual(closed, [])
            self.assertEqual(
                [row["cards"] for row in closed.refusals],
                [["IMPL-8"], ["IMPL-9"]],
            )
            with self.assertRaisesRegex(ValueError, "DELEGATED_CLOSE_REFUSED"):
                workflow_codex.write_close_record(
                    Path(agent["workflow_executor"]).parent, closed
                )


if __name__ == "__main__":
    unittest.main()
