from __future__ import annotations

import hashlib
import json
import re
import sys
import tempfile
import unittest
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch

from tests.test_wave_driver import (
    GUIDE_PATH,
    CloseRoundAutomaticSkipTests,
    LaunchVerifyTests,
    NativeRecordRetentionTests,
    StubToolkitFixture,
    drive,
    git,
    launcher_receipt,
    launch_entries,
    stage_task,
)
from tools import wave_driver as subject


class WaveDriverRouteTests(unittest.TestCase):
    def fixture(self, fixture_type=StubToolkitFixture, method="runTest"):
        value = fixture_type(method)
        value.setUp()
        self.addCleanup(value.doCleanups)
        self.addCleanup(value.tearDown)
        return value

    def test_final_commit_route_handles_empty_staged_and_skipped_indexes(self) -> None:
        fixture = self.fixture()
        skipped_steps = tuple(
            f"{name}=fixture omission"
            for name in subject.CLOSE_STEPS
            if name != "commit"
        )

        empty = subject.close(
            root=fixture.root,
            records_root=fixture.records_root,
            run_id="run-1",
            wave=1,
            inputs=subject.CloseInputs(final=True, skip_declarations=skipped_steps),
            toolkit=fixture.toolkit,
        )
        commit = next(row for row in empty["steps"] if row["step"] == "commit")
        self.assertEqual(
            ("ok", "done: nothing is staged, the commit is already in the tree"),
            (commit["status"], commit["detail"]),
        )

        (fixture.root / "src" / "a.py").write_text("staged\n", encoding="utf-8")
        git(fixture.root, "add", "--", "src/a.py")
        staged = subject.close(
            root=fixture.root,
            records_root=fixture.records_root,
            run_id="run-1",
            wave=1,
            inputs=subject.CloseInputs(final=True, skip_declarations=skipped_steps),
            toolkit=fixture.toolkit,
        )
        commit = next(row for row in staged["steps"] if row["step"] == "commit")
        self.assertEqual("failed", commit["status"])
        self.assertIn("src/a.py", commit["detail"])

        skipped = subject.close(
            root=fixture.root,
            records_root=fixture.records_root,
            run_id="run-1",
            wave=1,
            inputs=subject.CloseInputs(
                final=True,
                skip_declarations=(*skipped_steps, "commit=legacy"),
            ),
            toolkit=fixture.toolkit,
        )
        commit = next(row for row in skipped["steps"] if row["step"] == "commit")
        self.assertEqual(
            ("skipped", "legacy"), (commit["status"], commit["skip_reason"])
        )

    def test_consumer_integration_lane_skips_without_a_runner_and_honours_a_gate(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skipped, _, _ = subject.run_integration_lane(root, ("src/a.py",))
            self.assertEqual(
                ("skipped", "the target declares no integration lane"),
                (skipped.status, skipped.skip_reason),
            )
            with patch.object(
                subject.host_gate_lock, "call", side_effect=lambda _name, run: run()
            ):
                passed, _, _ = subject.run_integration_lane(
                    root, ("src/a.py",), (sys.executable, "-c", "pass")
                )
                failed, _, _ = subject.run_integration_lane(
                    root,
                    ("src/a.py",),
                    (sys.executable, "-c", "raise SystemExit(1)"),
                )
            self.assertEqual(("ok", 0), (passed.status, passed.exit_code))
            self.assertEqual(("failed", 1), (failed.status, failed.exit_code))

    def test_context_fixture_absence_auto_skips_and_explicit_conflict_refuses(
        self,
    ) -> None:
        fixture = self.fixture(CloseRoundAutomaticSkipTests)
        self.assertFalse((fixture.root / subject.CONTEXT_BUDGET_FIXTURE).exists())
        result = subject.close_round(
            root=fixture.root,
            records_root=fixture.records_root,
            run_id="run-1",
            wave=1,
            inputs=subject.CloseInputs(
                final=True,
                has_context_budget=False,
                skip_declarations=("retain=fixture has no Workflow",),
            ),
            workflow_dir=None,
            toolkit=fixture.toolkit,
        )
        inner = fixture.inner_close(result)
        context = next(row for row in inner["steps"] if row["step"] == "context")
        self.assertEqual(
            ("skipped", "the target declares no context budget"),
            (context["status"], context["skip_reason"]),
        )
        conflict = subject.close_round(
            root=fixture.root,
            records_root=fixture.records_root,
            run_id="run-1",
            wave=1,
            inputs=subject.CloseInputs(
                final=True,
                has_context_budget=False,
                no_context_budget=True,
                skip_declarations=(
                    "retain=fixture has no Workflow",
                    "context=operator chose this reason",
                ),
            ),
            workflow_dir=None,
            toolkit=fixture.toolkit,
        )
        self.assertEqual("failed", conflict["status"])
        close = next(row for row in conflict["steps"] if row["step"] == "close")
        self.assertIn(
            "--no-context-budget conflicts with --skip context", close["detail"]
        )
        explicit_skip = subject.close_round(
            root=fixture.root,
            records_root=fixture.records_root,
            run_id="run-1",
            wave=1,
            inputs=subject.CloseInputs(
                final=True,
                has_context_budget=False,
                skip_declarations=(
                    "retain=fixture has no Workflow",
                    "context=operator recorded this omission",
                ),
            ),
            workflow_dir=None,
            toolkit=fixture.toolkit,
        )
        inner = fixture.inner_close(explicit_skip)
        context = next(row for row in inner["steps"] if row["step"] == "context")
        self.assertEqual("operator recorded this omission", context["skip_reason"])

    def test_reading_grammar_accepts_all_three_leads_inside_reading_blocks(
        self,
    ) -> None:
        guide = "\n\n".join(
            (
                "### IMPL-1: old form\n\n#### Reading at guide time\n\n"
                "`docs/a.md#IV-01` — From the toolkit repository root: `echo old`",
                "### IMPL-2: bare form\n\n#### Reading at guide time\n\n"
                "Read how: `echo bare`; proxy: x\nRead how: `echo bare`; proxy: x",
                "### IMPL-3: SPA form\n\n#### Reading at guide time\n\n"
                "- **Read how (verbatim):** the operator opens the page",
            )
        )
        self.assertEqual(
            [
                ("IMPL-1", "echo old"),
                ("IMPL-2", "echo bare"),
                ("IMPL-3", "manual — the operator opens the page"),
            ],
            subject.guide_readings(guide),
        )

    def test_gate_artifacts_are_archived_without_changing_their_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first = {
                ".log": b"first log",
                ".record.json": b"first record",
                ".log.environment.json": b"first environment",
            }
            for suffix, value in first.items():
                (root / f"target-gate{suffix}").write_bytes(value)
            subject._archive_gate_artifacts(root, "target-gate")
            self.assertEqual(
                first,
                {
                    path.name.removeprefix("target-gate.run-1"): path.read_bytes()
                    for path in root.glob("target-gate.run-1.*")
                },
            )
            (root / "target-gate.log").write_bytes(b"second log")
            subject._archive_gate_artifacts(root, "target-gate")
            self.assertEqual(
                b"first log", (root / "target-gate.run-1.log").read_bytes()
            )
            self.assertEqual(
                b"second log", (root / "target-gate.run-2.log").read_bytes()
            )

