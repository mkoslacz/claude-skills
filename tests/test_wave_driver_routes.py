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

