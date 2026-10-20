from __future__ import annotations

import hashlib
import importlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from tools import workflow_codex


ROOT = Path(__file__).resolve().parents[1]


def _main_output(arguments: list[str]) -> tuple[int, str]:
    stdout = io.StringIO()
    old_argv = sys.argv
    try:
        sys.argv = ["workflow_codex.py", *arguments]
        with redirect_stdout(stdout), redirect_stderr(io.StringIO()):
            code = workflow_codex.main()
    finally:
        sys.argv = old_argv
    return code, stdout.getvalue()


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
        self.assertEqual(
            [
                row
                for row in workflow_codex._table_rows(receipt["remeasurement_table"])
                if row and row[0] == "IMPL-9"
            ],
            [],
        )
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


class ThreadListingTests(unittest.TestCase):
    def test_threads_lists_both_event_names_and_pending_workers(self):
        with tempfile.TemporaryDirectory() as directory:
            run_dir = Path(directory)
            spec = run_dir / "codex-A.launch.json"
            (run_dir / "codex-A.events.jsonl").write_text(
                "{partial event\n"
                + json.dumps({"type": "thread.started", "thread_id": "TID-A"})
                + "\n"
                + json.dumps({"type": "thread.started", "thread_id": "later"})
                + "\n",
                encoding="utf-8",
            )
            (run_dir / "codex-B.events.jsonl").write_text(
                json.dumps({"type": "turn.started"}) + "\n", encoding="utf-8"
            )
            (run_dir / "agent-1-events.jsonl").write_text(
                json.dumps({"type": "thread.started", "thread_id": "TID-NATIVE"})
                + "\n",
                encoding="utf-8",
            )
            before = sorted(path.name for path in run_dir.iterdir())
            code, output = _main_output(["threads", "--spec", str(spec)])
            after = sorted(path.name for path in run_dir.iterdir())

        self.assertEqual(code, 0)
        self.assertEqual(
            output,
            "agent-1: codex://threads/TID-NATIVE\n"
            "codex-A: codex://threads/TID-A\n"
            "codex-B: pending\n",
        )
        self.assertEqual(before, after)

    def test_launch_threads_and_wait_keep_the_digest_bound_receipt(self):
        fixture_type = importlib.import_module(
            "tests.test_workflow_codex"
        ).WorkflowCodexTests
        fixture = fixture_type(
            "test_bounded_wait_requires_done_then_returns_stdout_verbatim"
        )
        fixture.setUp()
        try:
            prepared = fixture.prepare()
            spec_path = Path(prepared["agents"][0]["workflow_executor"])
            spec = workflow_codex.read_spec(spec_path)
            shutil.copyfile(spec["brief_source"], spec["stdin"])
            launch_code, launch_output = _main_output(
                ["launch", "--spec", str(spec_path)]
            )
            wait_code, wait_output = _main_output(
                ["wait", "--spec", str(spec_path), "--seconds", "30"]
            )
            threads_code, threads_output = _main_output(
                ["threads", "--spec", str(spec_path)]
            )
            spec = workflow_codex.read_spec(spec_path)
            output = Path(spec["prefix"] + ".out").read_bytes()
        finally:
            fixture.doCleanups()

        digest = hashlib.sha256(output).hexdigest()
        self.assertEqual((launch_code, launch_output), (0, "wrapper started\n"))
        self.assertEqual(wait_code, 0)
        self.assertEqual(
            wait_output, f"CODEX-OUT-SHA256={digest}\n{output.decode(errors='replace')}"
        )
        self.assertEqual(threads_code, 0)
        self.assertEqual(threads_output.count("codex://threads/"), 1)
        self.assertIn("codex://threads/fixture-thread", threads_output)


if __name__ == "__main__":
    unittest.main()
