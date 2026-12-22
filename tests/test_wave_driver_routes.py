from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
import time
import unittest
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from unittest.mock import patch

from tests import test_wave_driver as wave_driver_tests
from tests.claude_model_fixture import write_cache
from tests.test_wave_driver import (
    GUIDE_PATH,
    drive,
    git,
    harness_task,
    launcher_receipt,
    launch_entries,
    stage_task,
)
from tools import inner_redispatch, round_evidence
from tools import wave_driver as subject


class WaveDriverRouteTests(unittest.TestCase):
    def test_verified_native_binding_only_blocks_the_unfinished_card(self) -> None:
        from tests.test_codex_native_flow import NativeFlowTests

        fixture = self.fixture(NativeFlowTests)
        fixture.setup_guide(["standard", "standard"], grouped=True)
        launch = fixture.prepare()
        call = fixture.calls[0]
        child = fixture.fake_spawn(
            call,
            final_message="IMPL-2: OK\nSANDBOX_READ_EPERM: f1.py\nTerminal state: blocked",
        )
        fixture.bind(call, child)
        failed, denied = subject._worker_failures([("one", launch)], fixture.root)
        self.assertEqual(["IMPL-1"], failed)
        self.assertEqual({"IMPL-1": ["f1.py"]}, denied)
        run = Path(launch["run_dir"])
        original = json.loads(Path(launch["launch_input"]).read_text())
        (run / subject.CLOSE_ROUND_DIRNAME).mkdir()
        args = subject._worker_redispatch_arguments(run, original, recovery=True)
        # A close record retained from the traceback parser is refused by name.
        for refusals in ({"IMPL-1": {"operation": "cat", "path": "f1.py"}}, denied):
            subject._write_close_round_record(
                run,
                1,
                {
                    "command": "close-round",
                    "status": "blocked",
                    "guide": original["guide"],
                    "wave": 1,
                    "run_id": run.name,
                    "base": original["base"],
                    "worker_environment_refusals": refusals,
                },
                (),
            )
            if refusals is not denied:
                with self.assertRaisesRegex(
                    subject.WaveDriverError, "^WORKER_SANDBOX_EPERM: .*Agent 1 has no"
                ):
                    subject.validate_worker_recovery(
                        root=fixture.root,
                        run=run,
                        dispatch=fixture.calls[0]["execution_budget"]["dispatch"],
                        record=fixture.calls[0]["execution_budget"]["record"],
                        guide=original["guide"],
                        feedback=fixture.calls[0]["execution_budget"]["feedback"],
                        wave=1,
                        agents=["Agent 1"],
                    )
        command = [
            "prepare",
            original["guide"],
            "1",
            original["base"],
            "--root",
            str(fixture.root),
            "--records-root",
            str(run.parent),
            *args,
        ]
        self.assertEqual(2, drive(*command)[0])
        code, out, err = drive(*command, "--cards", "IMPL-1")
        self.assertEqual(0, code, err)
        continued = json.loads(Path(out.strip()).read_text())
        self.assertEqual(["IMPL-1"], continued["agents"][0]["cards"])
        child.unlink()
        with self.assertRaisesRegex(ValueError, "CODEX_NATIVE_EVIDENCE"):
            subject._extract_native_return_text(Path(call["record"]))

    def test_only_the_sentinel_line_classifies_a_read_denial(self) -> None:
        for path in ("src/app.py", "src/my folder", "2026"):
            with self.subTest(path=path):
                line = f"SANDBOX_READ_EPERM: {path}"
                self.assertTrue(subject.classify_worker_sandbox_eperm(line))
                self.assertEqual({1: path}, subject._sentinel_paths(f"note\n{line}"))
        self.assertEqual(
            {3: "src", 8: "src/a.py"},
            subject._sentinel_paths(
                "```\nSANDBOX_READ_EPERM: quoted\n```\nSANDBOX_READ_EPERM: src\n"
                "~~~~\n~~~\nSANDBOX_READ_EPERM: nested\n~~~~\nSANDBOX_READ_EPERM: src/a.py"
            ),
        )
        for message in (
            "```\nSANDBOX_READ_EPERM: src/app.py\n```",
            "~~~text\nSANDBOX_READ_EPERM: src/app.py\n~~~",
            "````\n```\nSANDBOX_READ_EPERM: src/app.py\n````",
            "```\nSANDBOX_READ_EPERM: src/app.py",
            "The worker printed SANDBOX_READ_EPERM: src/app.py for it",
            "IMPL-1: FAILED — SANDBOX_READ_EPERM: src/app.py",
            "  SANDBOX_READ_EPERM: src/app.py",
            "- SANDBOX_READ_EPERM: src/app.py",
            "`SANDBOX_READ_EPERM: src/app.py`",
            "SANDBOX_READ_EPERM: ",
            "SANDBOX_READ_EPERM:",
            "SANDBOX_READ_EPERM:src/app.py",
            "SANDBOX_READ_EPERM: /etc/hosts",
            "SANDBOX_READ_EPERM: ../outside.py",
            "SANDBOX_READ_EPERM: src/../../outside.py",
            "PermissionError: [Errno 1] Operation not permitted: 'src'",
            'Traceback (most recent call last):\n  File "job.py", line 7\n'
            "    os.listdir('src')\n"
            "PermissionError: [Errno 1] Operation not permitted: 'src'",
            "opendir(src): Operation not permitted",
            "ls: src: Operation not permitted",
            "cat: src/a.py: EPERM",
            "Errno 1",
            "AssertionError: expected 1",
            "FAILED tests/test_example.py",
        ):
            with self.subTest(message=message):
                self.assertFalse(subject.classify_worker_sandbox_eperm(message))

    def test_the_coordinator_confirms_a_read_inside_its_own_checkout(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve() / "root"
            (root / "src").mkdir(parents=True)
            (root / "src" / "a.py").write_text("a\n", encoding="utf-8")
            (root.parent / "outside.py").write_text("b\n", encoding="utf-8")
            (root / "leaving").symlink_to(root.parent / "outside.py")
            for path, readable in (
                ("src", True),
                ("src/a.py", True),
                (str(root / "src" / "a.py"), True),
                ("absent", False),
                ("leaving", False),
                (str(root.parent / "outside.py"), False),
            ):
                with self.subTest(path=path):
                    self.assertEqual(
                        readable, subject._coordinator_can_read(root, root, path)
                    )

    def fixture(
        self, fixture_type=wave_driver_tests.StubToolkitFixture, method="runTest"
    ):
        value = fixture_type(method)
        value.setUp()
        self.addCleanup(value.doCleanups)
        self.addCleanup(value.tearDown)
        return value

    def test_final_commit_route_handles_empty_staged_and_skipped_indexes(self) -> None:
        fixture = self.fixture()
        # prepare leaves the ledger reservation staged; an empty index starts clean.
        git(fixture.root, "reset", "--quiet", "--", "execution.md")
        self.assertEqual("", git(fixture.root, "diff", "--cached", "--name-only"))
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

    def test_close_round_writes_one_argv_record_for_each_run(self) -> None:
        fixture = self.fixture(wave_driver_tests.CloseRoundAutomaticSkipTests)
        common = ("retain=fixture has no Workflow",)

        def run(invocation: tuple[str, ...], skips: tuple[str, ...]) -> dict:
            return subject.close_round(
                root=fixture.root,
                records_root=fixture.records_root,
                run_id="run-1",
                wave=1,
                inputs=subject.CloseInputs(
                    skip_declarations=(*common, *skips),
                ),
                workflow_dir=None,
                invocation=invocation,
                toolkit=fixture.toolkit,
            )

        first_argv = (
            "python3",
            "tools/wave_driver.py",
            "close-round",
            "1",
            "run-1",
            "--skip",
            common[0],
        )
        second_argv = (*first_argv, "--skip", "readings=record this invocation")
        first = run(first_argv, ())
        first_record = fixture.records_root / "run-1" / "close-round-1-run-1.json"
        first_bytes = first_record.read_bytes()
        second = run(second_argv, ("readings=record this invocation",))
        second_record = fixture.records_root / "run-1" / "close-round-1-run-2.json"

        self.assertEqual(("ok", "ok"), (first["status"], second["status"]))
        self.assertEqual(first_bytes, first_record.read_bytes())
        self.assertEqual(
            first_argv, tuple(json.loads(first_record.read_text())["argv"])
        )
        self.assertEqual(
            second_argv, tuple(json.loads(second_record.read_text())["argv"])
        )
        self.assertEqual(1, json.loads(first_record.read_text())["run"])
        self.assertEqual(2, json.loads(second_record.read_text())["run"])

    def test_context_fixture_absence_auto_skips_and_explicit_conflict_refuses(
        self,
    ) -> None:
        fixture = self.fixture(wave_driver_tests.CloseRoundAutomaticSkipTests)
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
                # asystent-2's committed I0a and I0b-1 guides: no colon after the lead.
                "### IMPL-4: asystent form\n\n#### Reading at guide time\n\n"
                "`docs/a.md#OP-02` — From the checkout root run `echo run`; "
                "control: `echo control` → `x`",
                "### IMPL-5: no command\n\n#### Reading at guide time\n\n"
                "`docs/a.md#OP-07` — From the checkout root runs nothing here",
            )
        )
        self.assertEqual(
            [
                ("IMPL-1", "echo old"),
                ("IMPL-2", "echo bare"),
                ("IMPL-3", "manual — the operator opens the page"),
                ("IMPL-4", "echo run"),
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

    def test_close_round_record_writer_counts_runs_and_preserves_argv(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = {"command": "close-round", "steps": [{"step": "close"}]}
            first = subject._write_close_round_record(
                root, 2, result, ("close", "first")
            )
            first_bytes = first.read_bytes()
            second = subject._write_close_round_record(
                root, 2, result, ("close", "second")
            )
            self.assertEqual("close-round-2-run-1.json", first.name)
            self.assertEqual("close-round-2-run-2.json", second.name)
            self.assertEqual(first_bytes, first.read_bytes())
            self.assertEqual(1, json.loads(first.read_text())["run"])
            self.assertEqual(
                ["close", "second"], json.loads(second.read_text())["argv"]
            )
            self.assertEqual(second, sorted(root.glob("close-round-2-run-*.json"))[-1])

    def test_launcher_resume_and_following_integrator_from_second_workflow_are_retained(
        self,
    ) -> None:
        fixture = self.fixture(
            wave_driver_tests.NativeRecordRetentionTests,
            "test_a_launcher_resume_reads_both_workflow_dirs_and_keeps_its_starting_record",
        )
        call = fixture.delegated_run_without_fix("re-measured\nREMEASUREMENT=PASS\n")
        subject.retain_workflow_records(fixture.run_dir, fixture.workflow)
        launcher_prompt = call["workflow_stages"][0]["prompt"]
        integrator_prompt = next(
            stage["prompt"]
            for stage in call["workflow_stages"]
            if stage["role"] == "integrator"
        )
        resumed = fixture.directory / "workflow-launcher-and-integrator-resume"
        resumed.mkdir()
        fixture.transcript(
            "launcher-resume",
            launcher_prompt,
            workflow_dir=resumed,
            wrapper_result="wrapper already started or complete",
            launcher_return=launcher_receipt(["delivered.txt"]),
        )
        integrator_source, integrator_bytes, _ = fixture.transcript(
            "integrator-resume",
            stage_task(integrator_prompt, "launcher returned"),
            workflow_dir=resumed,
        )
        (resumed / "journal.jsonl").write_text(
            fixture.result_event("launcher-resume")
            + "\n"
            + fixture.result_event("integrator-resume")
            + "\n",
            encoding="utf-8",
        )
        record = Path(call["record"])
        current = record.with_name(f"{record.stem}.integrator.jsonl")
        first_bytes = current.read_bytes()
        result = subject.retain_workflow_records(
            fixture.run_dir, [fixture.workflow, resumed]
        )
        # The resumed launcher's integrator is the current record; the first run's
        # integrator moves to its history name, and nothing is refused.
        self.assertEqual(integrator_bytes, current.read_bytes())
        self.assertNotEqual(integrator_source, current)
        self.assertEqual(
            first_bytes,
            record.with_name(f"{record.stem}.integrator.attempt-1.jsonl").read_bytes(),
        )
        owners = {row["owner"] for row in result["retained"]}
        self.assertIn("Agent 1/integrator attempt 1", owners)
        self.assertIn("Agent 1/launcher attempt 2", owners)

    def test_a_launcher_resume_read_from_its_own_workflow_directory_keeps_its_integrator(
        self,
    ) -> None:
        fixture = self.fixture(
            wave_driver_tests.NativeRecordRetentionTests,
            "test_retain_records_a_fix_stage_a_passing_integrator_never_started",
        )
        call = fixture.delegated_run_without_fix("re-measured\nREMEASUREMENT=PASS\n")
        subject.retain_workflow_records(fixture.run_dir, fixture.workflow)
        resumed = fixture.directory / "workflow-launcher-resume"
        resumed.mkdir()
        events = []
        for index, stage in enumerate(call["workflow_stages"], start=1):
            if stage["role"] not in {"launcher", "integrator"}:
                continue
            identity = f"resume-{index}"
            task = (
                stage["prompt"]
                if stage["role"] == "launcher"
                else stage_task(stage["prompt"], "launcher returned\n\nblank line")
            )
            path, _raw, _meta = fixture.transcript(identity, task, workflow_dir=resumed)
            rows = [json.loads(line) for line in path.read_text().splitlines()]
            rows[1]["message"]["content"][0]["text"] = "resumed: launcher-resume"
            path.write_text("".join(json.dumps(row) + "\n" for row in rows))
            events.append(fixture.result_event(identity))
        fixture.transcript(
            "writer-2", fixture.calls[1]["arguments"]["prompt"], workflow_dir=resumed
        )
        events.append(fixture.result_event("writer-2"))
        (resumed / "journal.jsonl").write_text(
            "\n".join(events) + "\n", encoding="utf-8"
        )

        result = subject.retain_workflow_records(fixture.run_dir, resumed)
        self.assertEqual(
            [
                "Agent 1/integrator",
                "Agent 1/integrator attempt 1",
                "Agent 1/launcher",
                "Agent 1/launcher attempt 2",
                "Agent 2/writer",
            ],
            sorted(row["owner"] for row in result["retained"]),
        )

    def launch_verify(self, fixture, out: Path, *extra: str, effort: str = "xhigh"):
        return drive(
            "launch-verify",
            "--root",
            str(fixture.root),
            "--toolkit",
            str(fixture.toolkit),
            "--guide",
            GUIDE_PATH,
            "--report",
            fixture.REPORT,
            "--head",
            fixture.head,
            "--wave",
            "2",
            "--collection",
            str(fixture.earlier),
            "--required-readings",
            str(fixture.readings),
            "--model",
            "opus",
            "--effort",
            effort,
            "--run-nonce",
            "route-test",
            "--out",
            str(out),
            "--claude-catalogue",
            str(fixture.claude_catalogue),
            *extra,
        )

    def test_launch_verify_derives_attempted_cards_base_and_target(self) -> None:
        fixture = self.fixture(
            wave_driver_tests.LaunchVerifyTests,
            "test_launch_verify_writes_every_launch_input_and_the_dispatch_call",
        )
        fixture.write_report_cards(("IMPL-2",))
        report_path = fixture.root / fixture.REPORT
        report_table = report_path.read_text(encoding="utf-8").split(
            "## Card results", 1
        )[1]
        verification = "docs/impl-guides/previous-verification.md"
        report_path.write_text(
            f"# report\n\n## Summary\n\n- **Source guide:** `{GUIDE_PATH}`\n"
            f"- **Previous verification-chain head:** `{verification}`\n\n"
            f"## Card results{report_table}",
            encoding="utf-8",
        )
        verification_path = fixture.root / verification
        verification_path.write_text("# Previous verification\n", encoding="utf-8")
        git(fixture.root, "add", "--", fixture.REPORT)
        git(fixture.root, "add", "--", verification)
        git(fixture.root, "commit", "--quiet", "--message", "repair subset report")
        fixture.head = git(fixture.root, "rev-parse", "HEAD")
        fixture.readings.write_text(
            json.dumps(
                [{"card": f"{GUIDE_PATH}#IMPL-2", "command": "echo 2", "result": "2"}]
            ),
            encoding="utf-8",
        )
        out = fixture.directory / "route-defaults"
        code, stdout, stderr = self.launch_verify(fixture, out)
        self.assertEqual(0, code, (stdout, stderr))
        collect = next(
            call["argv"]
            for call in fixture.calls()
            if call["tool"] == "round_evidence.py" and call["argv"][:1] == ["collect"]
        )
        self.assertEqual("IMPL-2", collect[collect.index("--cards") + 1])
        self.assertEqual(verification, collect[collect.index("--verification") + 1])
        capture = next(
            call["argv"]
            for call in fixture.calls()
            if call["tool"] == "round_evidence.py" and call["argv"][:1] == ["capture"]
        )
        self.assertEqual(fixture.head, capture[capture.index("--expected-base") + 1])
        target = subject.default_verify_target(fixture.root, out)
        self.assertFalse(target.resolve().is_relative_to(fixture.root.resolve()))
        self.assertEqual(out.resolve(), target.resolve().parent)
        self.assertEqual(fixture.head, git(target, "rev-parse", "HEAD"))
        with self.assertRaisesRegex(subject.WaveDriverError, "--target is at"):
            subject._ensure_verify_target(fixture.root, target, fixture.base)

    def test_launch_verify_checks_the_judgment_floor_before_creating_step_artifacts(
        self,
    ) -> None:
        fixture = self.fixture(
            wave_driver_tests.LaunchVerifyTests,
            "test_launch_verify_writes_every_launch_input_and_the_dispatch_call",
        )
        high_out = fixture.directory / "route-floor-high"
        high_code, high_stdout, high_stderr = self.launch_verify(
            fixture, high_out, effort="xhigh"
        )
        high_result = json.loads(high_stdout)
        self.assertTrue(high_result["steps"], high_stderr)
        self.assertNotEqual("preflight", high_result.get("failed_step"), high_stderr)

        out = fixture.directory / "route-floor-max"
        code, stdout, stderr = self.launch_verify(fixture, out, effort="max")
        result = json.loads(stdout)
        self.assertEqual(1, code, stderr)
        self.assertEqual([], result["steps"])
        self.assertEqual("preflight", result["failed_step"])
        self.assertIn("claude-opus-5-6/xhigh", result["refusal"])
        self.assertFalse(out.exists())

    def test_between_collection_commit_uses_integration_only_collect_route(
        self,
    ) -> None:
        fixture = self.fixture(
            wave_driver_tests.LaunchVerifyTests,
            "test_launch_verify_writes_every_launch_input_and_the_dispatch_call",
        )
        first_head = fixture.head
        inter_wave = fixture.root / "docs/impl-guides" / "commit-index-note.md"
        inter_wave.write_text("index commit\n", encoding="utf-8")
        git(fixture.root, "add", "--", str(inter_wave.relative_to(fixture.root)))
        git(
            fixture.root,
            "commit",
            "--quiet",
            "--message",
            "commit-index between collections",
        )
        intervening_head = git(fixture.root, "rev-parse", "HEAD")
        writer = fixture.root / "src" / "writer-route.py"
        writer.write_text("writer\n", encoding="utf-8")
        git(fixture.root, "add", "--", "src/writer-route.py")
        git(fixture.root, "commit", "--quiet", "--message", "next writer")
        writer_head = git(fixture.root, "rev-parse", "HEAD")
        first = fixture.directory / "collection-first.json"
        second = fixture.directory / "collection-second.json"
        first.write_text(
            json.dumps(
                {
                    "writers": [
                        {"owner": "integration-first", "final_head": first_head}
                    ],
                    "receipts": [
                        {
                            "owner": "integration-first",
                            "expected_base": fixture.base,
                            "final_head": first_head,
                        }
                    ],
                    "terminal_records": [
                        {
                            "owner": "integration-first",
                            "expected_base": fixture.base,
                            "final_head": first_head,
                        }
                    ],
                    "manifest": {
                        "workers": [
                            {"owner": "integration-first", "role": "integration"}
                        ]
                    },
                }
            ),
            encoding="utf-8",
        )
        second.write_text(
            json.dumps(
                {
                    "writers": [{"owner": "writer-next", "final_head": writer_head}],
                    "receipts": [
                        {
                            "owner": "writer-next",
                            "expected_base": intervening_head,
                            "final_head": writer_head,
                        }
                    ],
                    "terminal_records": [
                        {
                            "owner": "writer-next",
                            "expected_base": intervening_head,
                            "final_head": writer_head,
                        }
                    ],
                    "manifest": {
                        "workers": [{"owner": "writer-next", "role": "writer"}]
                    },
                }
            ),
            encoding="utf-8",
        )
        collected = subject._collect_between_collections(
            root=fixture.root,
            collections=(first, second),
            guide=GUIDE_PATH,
            wave=2,
            admitted_head=writer_head,
            output=fixture.directory / "between-collections",
            toolkit=subject.TOOLKIT_ROOT,
        )
        self.assertEqual(3, len(collected))
        middle = json.loads(collected[1].read_text(encoding="utf-8"))
        self.assertEqual("integration", middle["manifest"]["workers"][0]["role"])
        self.assertEqual(intervening_head, middle["receipts"][0]["final_head"])

    def test_launch_verify_fills_a_leading_product_gap_before_preflight(self) -> None:
        fixture = self.fixture(
            wave_driver_tests.LaunchVerifyTests,
            "test_launch_verify_writes_every_launch_input_and_the_dispatch_call",
        )
        product = fixture.root / "src" / "a.py"
        product.write_text("attempt-base product change\n", encoding="utf-8")
        git(fixture.root, "add", "--", "src/a.py")
        git(
            fixture.root,
            "commit",
            "--quiet",
            "--message",
            "product before first collection",
        )
        first_base = git(fixture.root, "rev-parse", "HEAD")
        report = fixture.root / fixture.REPORT
        report.write_text(
            "# report\n\n"
            f"**Source:** `{GUIDE_PATH}`, `none`\n\n"
            "## Card results\n\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"| `{GUIDE_PATH}#IMPL-1` | blocked | no writer receipt |\n",
            encoding="utf-8",
        )
        git(fixture.root, "add", "--", fixture.REPORT)
        git(fixture.root, "commit", "--quiet", "--message", "receiptless report")
        fixture.head = git(fixture.root, "rev-parse", "HEAD")
        from tools import report_preflight

        attempt_base = report_preflight.attempt_base_commit(
            report.read_text(encoding="utf-8"), fixture.root
        )
        owner = "orchestrator:prior-integration"
        fixture.earlier.write_text(
            json.dumps(
                {
                    "writers": [{"owner": owner, "final_head": first_base}],
                    "receipts": [
                        {
                            "owner": owner,
                            "expected_base": first_base,
                            "final_head": first_base,
                            "actual_changed_paths": [],
                            "cards": [],
                        }
                    ],
                    "terminal_records": [
                        {
                            "owner": owner,
                            "expected_base": first_base,
                            "final_head": first_base,
                        }
                    ],
                    "manifest": {"workers": [{"owner": owner, "role": "integration"}]},
                }
            ),
            encoding="utf-8",
        )

        code, result, stderr = fixture.launch_verify(integration_base=first_base)

        self.assertEqual((0, "ok"), (code, result["status"]), (result, stderr))
        before = next(
            row for row in result["steps"] if row["step"] == "before-verifier"
        )
        self.assertEqual(0, before["exit"])
        gap_path = (
            fixture.out / "integration-collections" / "collection-leading-gap.json"
        )
        self.assertTrue(gap_path.is_file())
        gap = json.loads(gap_path.read_text(encoding="utf-8"))
        capture = json.loads(
            (gap_path.parent / "capture-leading-gap.json").read_text(encoding="utf-8")
        )
        self.assertEqual(
            "orchestrator:launch-verify-leading-gap", gap["writers"][0]["owner"]
        )
        self.assertEqual(first_base, gap["writers"][0]["final_head"])
        self.assertEqual(attempt_base, capture["expected_base"])
        self.assertEqual(attempt_base, gap["receipts"][0]["expected_base"])

    def test_leading_gap_skips_equal_base_and_lifecycle_only_changes(self) -> None:
        fixture = self.fixture(wave_driver_tests.GitFixture)

        def collection(base: str, name: str) -> Path:
            path = fixture.directory / f"{name}.json"
            path.write_text(
                json.dumps({"terminal_records": [{"expected_base": base}]}),
                encoding="utf-8",
            )
            return path

        same = collection(fixture.base, "same-base")
        equal_output = fixture.directory / "equal-base-output"
        equal = subject._collect_between_collections(
            root=fixture.root,
            collections=(same,),
            guide=GUIDE_PATH,
            wave=1,
            admitted_head=fixture.base,
            output=equal_output,
            toolkit=subject.TOOLKIT_ROOT,
            attempt_base=fixture.base,
        )
        self.assertEqual([same], equal)
        self.assertFalse((equal_output / "collection-leading-gap.json").exists())

        lifecycle = fixture.root / "docs/impl-guides" / "lifecycle-note.md"
        lifecycle.write_text(
            "# Implementation guide\n\n"
            "### IMPL-1: Lifecycle note\n\n"
            "**Wave:** 1\n"
            "**Source:** `docs/audits/lifecycle-source.md#OP-01`\n\n"
            "#### Scope\n- Files: `src/a.py`\n- New files: none\n\n"
            "## Handoff\n"
            "- Source: `docs/audits/lifecycle-source.md`\n"
            "- Scope: `docs/audits/lifecycle-source.md#OP-01`\n"
            "- State: `planned`\n"
            "- Evidence: `fixture`\n"
            "- Next: `none`\n",
            encoding="utf-8",
        )
        git(fixture.root, "add", "--", "docs/impl-guides/lifecycle-note.md")
        git(fixture.root, "commit", "--quiet", "--message", "lifecycle only")
        lifecycle_head = git(fixture.root, "rev-parse", "HEAD")
        after_lifecycle = collection(lifecycle_head, "lifecycle-base")
        lifecycle_output = fixture.directory / "lifecycle-output"
        result = subject._collect_between_collections(
            root=fixture.root,
            collections=(after_lifecycle,),
            guide=GUIDE_PATH,
            wave=1,
            admitted_head=lifecycle_head,
            output=lifecycle_output,
            toolkit=subject.TOOLKIT_ROOT,
            attempt_base=fixture.base,
        )
        self.assertEqual([after_lifecycle], result)
        self.assertFalse((lifecycle_output / "collection-leading-gap.json").exists())

    def test_collection_start_base_is_the_ancestor_of_every_writer_base(self) -> None:
        fixture = self.fixture(wave_driver_tests.GitFixture)
        later = fixture.root / "src" / "later.py"
        later.write_text("later\n", encoding="utf-8")
        git(fixture.root, "add", "--", "src/later.py")
        git(fixture.root, "commit", "--quiet", "--message", "later")
        later_head = git(fixture.root, "rev-parse", "HEAD")
        git(fixture.root, "checkout", "--quiet", "--detach", fixture.base)
        fork = fixture.root / "src" / "fork.py"
        fork.write_text("fork\n", encoding="utf-8")
        git(fixture.root, "add", "--", "src/fork.py")
        git(fixture.root, "commit", "--quiet", "--message", "fork")
        fork_head = git(fixture.root, "rev-parse", "HEAD")

        def collection(*bases: str) -> Path:
            path = fixture.directory / f"collection-{len(bases)}-{bases[-1][:7]}.json"
            path.write_text(
                json.dumps(
                    {
                        "terminal_records": [
                            {"owner": f"writer-{index}", "expected_base": base}
                            for index, base in enumerate(bases)
                        ]
                    }
                ),
                encoding="utf-8",
            )
            return path

        self.assertEqual(
            fixture.base,
            round_evidence._gap_collection_expected_base(
                fixture.root,
                collection(later_head, fixture.base),
                error_prefix="WAVE_DRIVER_VERIFY",
            ),
        )
        with self.assertRaisesRegex(
            round_evidence.RoundEvidenceError, "multiple writer bases"
        ):
            round_evidence._gap_collection_expected_base(
                fixture.root,
                collection(later_head, fork_head),
                error_prefix="WAVE_DRIVER_VERIFY",
            )

    def test_target_iv_replan_initial_feedback_resolves_only_with_unspent_verification(
        self,
    ) -> None:
        from tools import inner_redispatch

        fixture = self.fixture()
        guide_path = (
            fixture.root / "docs/impl-guides" / "replan-impl-guide-20261022-0956.md"
        )
        verification_ref = "docs/impl-guides/replan-verify.md"
        verification_text = (
            "# Verification report\n\n"
            f"**Source:** `{GUIDE_PATH}`, `docs/impl-guides/impl-report.md`, `none`\n\n"
            "## Verification moment\n"
            f"- **Impl guide:** `{GUIDE_PATH}`\n"
            "- **Implementation report:** `docs/impl-guides/impl-report.md`\n"
            "- **Previous verification-chain head:** `none`\n"
            "\n## Handoff\n"
            f"- Source: `{GUIDE_PATH}`, `docs/impl-guides/impl-report.md`, `none`\n"
        )
        guide_path.parent.mkdir(parents=True, exist_ok=True)
        guide_path.write_text(
            "# Replan\n\n"
            "**Source:** `docs/impl-guides/replan-verify.md`\n\n"
            "## Handoff\n"
            "- Source: `docs/impl-guides/replan-verify.md`\n"
            "- Scope: target-IV replan fixture\n"
            "- State: reviewed\n"
            "- Evidence: fixture\n"
            "- Next: none\n",
            encoding="utf-8",
        )
        guide_text = guide_path.read_text(encoding="utf-8")
        (fixture.root / verification_ref).write_text(
            verification_text, encoding="utf-8"
        )
        git(
            fixture.root,
            "add",
            "--",
            "docs/impl-guides/replan-impl-guide-20261022-0956.md",
            verification_ref,
        )
        git(fixture.root, "commit", "--quiet", "--message", "target IV replan fixture")
        feedback = subject._initial_target_iv_feedback(
            fixture.root,
            guide_path,
            guide_text,
            {"feedback": "initial", "record": "execution.md"},
        )
        self.assertEqual(verification_ref, feedback)
        self.assertIsNone(
            subject._initial_target_iv_feedback(
                fixture.root,
                guide_path,
                guide_text,
                {"feedback": verification_ref, "record": "execution.md"},
            )
        )

        operator_guide = "docs/impl-guides/operator-sourced-guide.md"
        operator_source = "docs/audits/operator-findings.md"
        operator_guide_text = f"# Other guide\n\n**Source:** `{operator_source}`\n"
        (fixture.root / operator_source).parent.mkdir(parents=True, exist_ok=True)
        (fixture.root / operator_guide).write_text(
            operator_guide_text, encoding="utf-8"
        )
        (fixture.root / operator_source).write_text(
            "# Operator findings\n", encoding="utf-8"
        )
        git(fixture.root, "add", "--", operator_guide, operator_source)
        git(fixture.root, "commit", "--quiet", "--message", "operator source fixture")
        self.assertIsNone(
            subject._initial_target_iv_feedback(
                fixture.root,
                fixture.root / operator_guide,
                operator_guide_text,
                {"feedback": "initial", "record": "execution.md"},
            )
        )

        ledger_ref = "docs/cycle-state/inner-dispatch.md"
        ledger = fixture.root / ledger_ref
        ledger.parent.mkdir(parents=True, exist_ok=True)
        columns = inner_redispatch.COLUMNS
        cells = [
            "docs/impl-guides/replan-impl-guide-20261022-0956.md",
            verification_ref,
            "1",
            "0",
            "planned",
            "1",
            "1",
            "used-dispatch",
            "",
        ]
        cells[-1] = (
            "launch:"
            + hashlib.sha256(
                json.dumps(cells[:-1], separators=(",", ":")).encode()
            ).hexdigest()
        )
        ledger.write_text(
            f"{inner_redispatch.HEADING}\n\n{inner_redispatch.HEADER}\n"
            f"| {' | '.join('---' for _ in columns)} |\n"
            f"| {' | '.join(cells)} |\n",
            encoding="utf-8",
        )
        git(fixture.root, "add", "--", ledger_ref)
        git(fixture.root, "commit", "--quiet", "--message", "spent replan fixture")
        self.assertIsNone(
            subject._initial_target_iv_feedback(
                fixture.root,
                guide_path,
                guide_text,
                {"feedback": "initial", "record": ledger_ref},
            )
        )

    def test_launch_verify_collect_receives_physical_verification_with_attempt_context(
        self,
    ) -> None:
        from tools import round_evidence

        fixture = self.fixture(
            wave_driver_tests.LaunchVerifyTests,
            "test_launch_verify_reads_canonical_and_physical_paths_under_docs_plumbrule",
        )
        canonical_verification = wave_driver_tests.artifact_layout.identity(
            "docs/impl-guides/previous-verification.md"
        )
        physical_verification = canonical_verification.replace(
            wave_driver_tests.artifact_layout.identity("docs/impl-guides/"),
            "docs/plumbrule/impl-guides/",
        )
        wave_driver_tests.move_fixture_roots_to_legacy(
            fixture.root, GUIDE_PATH, fixture.REPORT
        )
        wave_driver_tests.move_fixture_roots_to_toolkit(
            fixture.root, GUIDE_PATH, fixture.REPORT
        )
        (fixture.root / physical_verification).write_text(
            "# Previous verification\n", encoding="utf-8"
        )
        git(fixture.root, "add", "--all", "--")
        git(fixture.root, "commit", "--quiet", "-m", "physical verification fixture")
        fixture.head = git(fixture.root, "rev-parse", "HEAD")
        context = fixture.directory / "attempt-context.json"
        context.write_text("{}", encoding="utf-8")
        inputs = subject.LaunchVerifyInputs(
            guide=GUIDE_PATH,
            report=fixture.REPORT,
            head=fixture.head,
            wave=2,
            integration_base=fixture.base,
            captures=(fixture.directory / "capture-1.json",),
            collections=(fixture.earlier,),
            required_readings=fixture.readings,
            model="opus",
            effort="xhigh",
            run_nonce="physical-with-context",
            out=fixture.directory / "launch-verify-physical-context",
            target=fixture.target,
            claude_catalogue=fixture.claude_catalogue,
            verification=canonical_verification,
            attempt_context=str(context),
        )
        with (
            patch.object(
                round_evidence,
                "repair_guide_text",
                return_value=wave_driver_tests.LAUNCHABLE_GUIDE,
            ),
        ):
            result = subject.launch_verify(
                root=fixture.root, inputs=inputs, toolkit=fixture.toolkit
            )

        self.assertEqual("ok", result["status"], result)
        collect = next(row for row in result["steps"] if row["step"] == "collect")
        self.assertEqual(0, collect["exit"])
        collect_argv = collect["argv"]
        self.assertIn("--verification", collect_argv)
        self.assertEqual(
            physical_verification,
            collect_argv[collect_argv.index("--verification") + 1],
        )
        self.assertIn("--attempt-context", collect_argv)
        self.assertEqual(
            str(context),
            collect_argv[collect_argv.index("--attempt-context") + 1],
        )

    def test_prepare_reports_model_evidence_expiry_used_by_launch_script(self) -> None:
        fixture = self.fixture(wave_driver_tests.GitFixture)
        result = fixture.prepare(run_id="route-stale-evidence", cards=("IMPL-1",))
        script = Path(result["launch_script"]).read_text(encoding="utf-8")
        expires = launch_entries(script)[0]["modelEvidenceExpiresAt"]
        expected = datetime.fromtimestamp(expires / 1000, UTC).strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        )
        self.assertEqual(expected, result["model_evidence_stale_at"])
        self.assertEqual("Z", result["model_evidence_stale_at"][-1])

    def overlapping_evidence_only_waves(self) -> dict[str, Any]:
        """Two writer-free waves prepared back to back and closed past both bases.

        Wave 1 reserves `r1`, wave 2 reserves `r2` before wave 1 closes, and a
        later reservation lands before either close, so both integration
        captures reach `later` and wave 2's base lies inside wave 1's reach.
        """
        from tools import round_evidence

        fixture = self.fixture(wave_driver_tests.GitFixture)
        root, out = fixture.root, fixture.directory / "overlap"
        out.mkdir()

        def lifecycle_commit(path: str, line: str) -> str:
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("a", encoding="utf-8") as handle:
                handle.write(line + "\n")
            git(root, "add", "--", path)
            git(root, "commit", "--quiet", "--message", line)
            return git(root, "rev-parse", "HEAD")

        def writer(agent: str, owner: str, base: str) -> dict[str, Any]:
            workspace = fixture.directory / f"worktree-{owner}"
            git(root, "worktree", "add", "--quiet", "--detach", str(workspace), base)
            return {
                "agent": agent,
                "owner": owner,
                "terminal_state": "complete",
                "expected_base": base,
                "observed_head": base,
                "committed": True,
                "produced_entries": {},
                "workspace": str(workspace),
                "workspace_closeout": "retained-clean",
                "worktree_list": git(root, "worktree", "list", "--porcelain"),
                "captured_at": datetime.now(UTC).isoformat(),
            }

        def collection(wave: int, card: str, agent: str, base: str, name: str):
            head = git(root, "rev-parse", "HEAD")
            integration = round_evidence.capture(
                root,
                base,
                integration_owner=f"orchestrator:integration-w{wave}-{head[:12]}",
            )
            collected = round_evidence.generate_round(
                root,
                wave_driver_tests.LAUNCHABLE_GUIDE,
                wave,
                [writer(agent, f"writer-{name}", base), integration],
                head,
                [card],
            )
            path = out / f"collect-{name}.json"
            path.write_text(json.dumps(collected), encoding="utf-8")
            return path

        ledger = "docs/cycle-state/ledger.md"
        r1 = lifecycle_commit(ledger, "| reserve wave 1 |")
        r2 = lifecycle_commit(ledger, "| reserve wave 2 |")
        later = lifecycle_commit(ledger, "| reserve a later wave |")
        first = collection(1, "IMPL-1", "Agent 1", r1, "w1")
        second = collection(2, "IMPL-3", "Agent 3", r2, "w2")
        head = lifecycle_commit("docs/impl-guides/round-report.md", "# report")
        final = round_evidence.gap_collection(
            root,
            GUIDE_PATH,
            2,
            later,
            head,
            f"orchestrator:integration-final-{head[:12]}",
            out / "collection-final.json",
        )
        tampered = json.loads(second.read_text(encoding="utf-8"))
        for row in tampered["receipts"]:
            if row["owner"] == "writer-w2":
                row.update(collector_status="normal", actual_changed_paths=["src/c.py"])
        writer_bytes = out / "collect-w2-writer-bytes.json"
        writer_bytes.write_text(json.dumps(tampered), encoding="utf-8")
        return {
            "fixture": fixture,
            "collection": collection,
            "r1": r1,
            "r2": r2,
            "later": later,
            "head": head,
            "first": first,
            "second": second,
            "final": final,
            "writer_bytes": writer_bytes,
        }

    def test_waves_prepared_before_the_previous_close_merge_only_across_lifecycle_records(
        self,
    ) -> None:
        from tools import round_evidence

        case = self.overlapping_evidence_only_waves()
        root = case["fixture"].root

        def merge(*collections: Path) -> list[str]:
            output = case["fixture"].directory / f"merge-{len(collections)}"
            return [
                path.name
                for path in subject._collect_between_collections(
                    root=root,
                    collections=collections,
                    guide=GUIDE_PATH,
                    wave=2,
                    admitted_head=case["head"],
                    output=output,
                    toolkit=subject.TOOLKIT_ROOT,
                )
            ]

        def admit(*paths: Path) -> list[str]:
            admitted = round_evidence.admitted_probe(
                root,
                [json.loads(path.read_text(encoding="utf-8")) for path in paths],
                case["head"],
                required_cards=["IMPL-1", "IMPL-3"],
            )
            return sorted(row["owner"] for row in admitted["writers"])

        self.assertEqual(
            ["collect-w1.json", "collect-w2.json"],
            merge(case["first"], case["second"]),
        )
        self.assertEqual(
            ["writer-w1", "writer-w2"],
            [
                owner
                for owner in admit(case["first"], case["second"], case["final"])
                if owner.startswith("writer-")
            ],
        )
        with self.assertRaisesRegex(
            round_evidence.RoundEvidenceError, "^missing card receipts: IMPL-1;"
        ):
            admit(case["second"], case["final"])
        with self.assertRaisesRegex(subject.WaveDriverError, "is not an ancestor of"):
            subject.operator_act_commits(root, case["later"], case["r2"])
        with self.assertRaisesRegex(subject.WaveDriverError, "no sequential base"):
            merge(case["first"], case["writer_bytes"])

        (root / "src" / "a.py").write_text("# product\n", encoding="utf-8")
        git(root, "add", "--", "src/a.py")
        git(root, "commit", "--quiet", "--message", "product inside the overlap")
        product = case["collection"](1, "IMPL-1", "Agent 1", case["r1"], "w1p")
        self.assertEqual(
            (True, False),
            (
                round_evidence._gap_lifecycle_overlap(
                    root, case["second"], case["r2"], case["later"]
                ),
                round_evidence._gap_lifecycle_overlap(
                    root, case["second"], case["r2"], git(root, "rev-parse", "HEAD")
                ),
            ),
        )
        with self.assertRaisesRegex(subject.WaveDriverError, "no sequential base"):
            merge(product, case["second"])

    def test_launch_outcome_orders_an_overlapping_writer_free_wave_without_a_reversed_gap(
        self,
    ) -> None:
        case = self.overlapping_evidence_only_waves()
        root, directory = case["fixture"].root, case["fixture"].directory

        ordered = subject._outcome_collections_with_gaps(
            root,
            [case["second"], case["first"]],
            case["head"],
            GUIDE_PATH,
            2,
            directory / "outcome",
        )
        gap = json.loads(ordered[-1].read_text(encoding="utf-8"))
        self.assertEqual(
            (
                ["collect-w1.json", "collect-w2.json", "collection-outcome-gap-3.json"],
                [(case["later"], case["head"])],
            ),
            (
                [path.name for path in ordered],
                [(row["expected_base"], row["final_head"]) for row in gap["receipts"]],
            ),
        )
        with self.assertRaisesRegex(subject.WaveDriverError, "starts before"):
            subject._outcome_collections_with_gaps(
                root,
                [case["first"], case["writer_bytes"]],
                case["head"],
                GUIDE_PATH,
                2,
                directory / "outcome-writer-bytes",
            )


class WaveDriverRefusalRouteTests(unittest.TestCase):
    """`IMPL-16` (OP-03): every refusal of the driver ends with its `Next:` tail."""

    PATH = "tools/wave_driver.py"

    def test_the_driver_holds_no_unswept_refusal_and_its_table_is_complete(
        self,
    ) -> None:
        from tests.test_refusal_route_census import (
            load_route_tables,
            refusal_route_census,
        )

        root = Path(__file__).resolve().parents[1]
        self.assertEqual(
            ([], True),
            (
                [
                    site
                    for site in refusal_route_census(root)
                    if site.startswith(f"{self.PATH}:")
                ],
                load_route_tables()[self.PATH][1],
            ),
        )

    def test_a_reserved_dispatch_and_an_existing_run_name_their_exact_routes(
        self,
    ) -> None:
        """The `InnerRedispatchError` raised here is counted in this file, and
        `DELEGATED_RUN_EXISTS` names a new run ID as `--run-id`'s argument."""

        from tests.test_refusal_route_census import raise_sites

        root = Path(__file__).resolve().parents[1]
        sites = {
            (site.function, site.message, site.tailed)
            for site in raise_sites(root)[self.PATH]
            if site.message.startswith(("INNER_REDISPATCH:", "DELEGATED_RUN_EXISTS:"))
        }
        self.assertEqual(
            {
                (
                    "_unspent_reservation",
                    "INNER_REDISPATCH: dispatch already reserved; use its existing "
                    "execution, do not relaunch; {next_step(_driver('close-round', "
                    "wave, '<the run id that reserved it>', '--workflow-dir <its "
                    "Workflow directory>'))}",
                    True,
                ),
                (
                    "prepare",
                    "DELEGATED_RUN_EXISTS: retain the existing run; choose a new run "
                    "ID; {next_step(_driver('prepare', guide, wave, base, '--run-id "
                    "<new run id>'))}",
                    True,
                ),
            },
            sites,
        )

    def test_a_route_spells_the_resolved_toolkit_path(self) -> None:
        driver = subject.TOOLKIT_ROOT / "tools" / "wave_driver.py"
        self.assertEqual(
            (
                f"Next: python3 {driver} prepare g 1 b --run-id <new run id>",
                f"python3 {subject.TOOLKIT_ROOT / 'tools' / 'round_close.py'}",
            ),
            (
                subject.next_step(
                    subject._driver("prepare", "g", 1, "b", "--run-id <new run id>")
                ),
                subject.ROUND_CLOSE_CLI,
            ),
        )


class ResumeRunTests(unittest.TestCase):
    """`resume` relaunches only the native writers of a run that never returned."""

    fixture = WaveDriverRouteTests.fixture

    def interrupted(self) -> Any:
        """A two-writer run: writer 1 returned, writer 2 cut at a tool call."""

        run = self.fixture(wave_driver_tests.NativeRecordRetentionTests)
        run.home = run.directory / "claude-home"
        self.enterContext(
            patch.dict("os.environ", {"CLAUDE_CONFIG_DIR": str(run.home)})
        )
        run.first = self.launched(run, "wf_1")
        run.prompts = [call["arguments"]["prompt"] for call in run.calls]
        run.transcript("a", run.prompts[0], workflow_dir=run.first)
        run.cut = self.cut(run, "b", run.prompts[1], run.first)
        (run.first / "journal.jsonl").write_text(run.result_event("a") + "\n")
        run.worktree = Path(run.calls[1]["worktree"])
        (run.worktree / "src" / "b.py").write_text("half finished\n")
        return run

    def launched(self, run: Any, name: str) -> Path:
        path = run.home / "projects/p/s/subagents/workflows" / name
        path.mkdir(parents=True)
        (path / "journal.jsonl").write_text("")
        return path

    def cut(
        self, run: Any, identity: str, prompt: str, workflow: Path, **coordinates: str
    ) -> Path:
        arguments = run.calls[1]["arguments"]
        model = coordinates.get("model", arguments["model"])
        rows = [
            {"type": "user", "message": {"content": harness_task(prompt)}},
            {
                "type": "assistant",
                "timestamp": "2026-12-22T18:43:13Z",
                "model": model,
                "effort": coordinates.get("effort", arguments["effort"]),
                "message": {
                    "model": model,
                    "stop_reason": "tool_use",
                    "content": [
                        {"type": "tool_use", "id": "x", "name": "Bash", "input": {}}
                    ],
                },
            },
        ]
        path = workflow / f"agent-{identity}.jsonl"
        path.write_text("".join(json.dumps(row) + "\n" for row in rows))
        path.with_suffix(".meta.json").write_text("{}")
        # Old enough that the original Workflow cannot still be writing it.
        os.utime(path, (time.time() - 3600,) * 2)
        return path

    def resume(self, run: Any, **environ: str) -> tuple[int, str, str]:
        return drive(
            "resume",
            "run-1",
            "--root",
            str(run.root),
            "--records-root",
            str(run.records_root),
            "--claude-catalogue",
            str(run.claude_catalogue),
            environ=environ or None,
        )

    def resumed(self, run: Any, **environ: str) -> dict[str, Any]:
        code, out, err = self.resume(run, **environ)
        self.assertEqual((0, ""), (code, err))
        return dict(json.loads(out))

    def state(self, run: Any) -> tuple[Any, ...]:
        return (
            {
                str(path): path.read_bytes()
                for path in run.run_dir.rglob("*")
                if path.is_file()
            },
            (run.root / "execution.md").read_bytes(),
            git(run.root, "rev-parse", "HEAD"),
            git(run.root, "diff", "--cached", "--raw"),
        )

    def assert_refused(self, run: Any, route: str, **environ: str) -> str:
        before = self.state(run)
        code, out, err = self.resume(run, **environ)
        self.assertEqual((2, ""), (code, out), err)
        self.assertEqual("wave driver: WAVE_DRIVER_RESUME: ", err[:33])
        self.assertEqual(1, err.count("Next: "), err)
        self.assertEqual(route + "\n", err.split("Next: ")[1])
        self.assertEqual(before, self.state(run))
        return err

    def repair(self, run: Any) -> str:
        return subject._driver(
            "prepare",
            GUIDE_PATH,
            1,
            git(run.root, "rev-parse", "HEAD"),
            "--execution-budget <request with kind repair>",
        )

    @contextmanager
    def changed(self, *paths: Path) -> Iterator[None]:
        """Restore each path's bytes, or its absence, after the block."""

        kept = [
            (path, path.read_bytes() if path.exists() else None, path.stat().st_mtime)
            if path.exists()
            else (path, None, 0.0)
            for path in paths
        ]
        try:
            yield
        finally:
            for path, data, mtime in kept:
                if data is None:
                    path.unlink(missing_ok=True)
                else:
                    path.write_bytes(data)
                    os.utime(path, (mtime, mtime))

    def test_only_the_writer_that_never_returned_is_relaunched(self) -> None:
        run = self.interrupted()
        # A returned writer keeps its result, whatever its card says.
        source = run.first / "agent-a.jsonl"
        source.write_text(source.read_text().replace("IMPL-1: OK", "IMPL-1: FAILED"))
        before = self.state(run)
        result = self.resumed(run)
        self.assertEqual(before[1:], self.state(run)[1:])
        self.assertEqual(before[0].items() - self.state(run)[0].items(), set())
        self.assertEqual(
            (["Agent 2"], ["Agent 1"], [str(run.first)], False),
            (
                result["relaunched"],
                result["returned"],
                result["workflow_dirs"],
                "advisory_warning" in result,
            ),
        )
        first_script = Path(result["launch_script"])
        self.assertEqual(run.run_dir / "resume-1.workflow.js", first_script)
        (entry,) = launch_entries(first_script.read_text())
        arguments = run.calls[1]["arguments"]
        self.assertEqual(
            (
                arguments["model"],
                arguments["effort"],
                arguments["cwd"],
                f"{run.prompts[1]}\n{subject.RESUME_LINE}",
            ),
            (entry["model"], entry["effort"], entry["cwd"], entry["prompt"]),
        )

        # A second interruption: the relaunched writer is cut again.
        second = self.launched(run, "wf_2")
        os.utime(self.cut(run, "c", entry["prompt"], second))
        self.assertEqual(
            2,
            len(list(inner_redispatch._workflow_launches([run.prompts[1]], 0))),
        )
        kept = first_script.read_bytes()
        again = self.resumed(run)
        self.assertEqual(
            run.run_dir / "resume-2.workflow.js", Path(again["launch_script"])
        )
        self.assertEqual(kept, first_script.read_bytes())
        self.assertEqual([str(run.first), str(second)], again["workflow_dirs"])
        self.assertEqual(
            1, len(launch_entries(Path(again["launch_script"]).read_text()))
        )

        # The completed restart is retained beside the original directory only.
        run.transcript("d", entry["prompt"], workflow_dir=second)
        (second / "journal.jsonl").write_text(run.result_event("d") + "\n")
        with self.assertRaises(subject.WaveDriverError):
            subject.retain_workflow_records(run.run_dir, run.first)
        retained = subject.retain_workflow_records(run.run_dir, [run.first, second])
        self.assertEqual(
            ["Agent 1/writer", "Agent 2/writer"],
            [row["owner"] for row in retained["retained"]],
        )

    def test_a_writer_that_never_started_is_relaunched_and_a_recent_one_named(
        self,
    ) -> None:
        run = self.interrupted()
        os.utime(run.cut)
        warned = self.resumed(run)["advisory_warning"]
        self.assertEqual(
            ("WAVE_DRIVER_RESUME_RECENT_TRANSCRIPT", False, True),
            (warned["code"], warned["blocking"], "Agent 2" in warned["detail"]),
        )
        run.cut.unlink()
        result = self.resumed(run)
        self.assertEqual(["Agent 2"], result["relaunched"])
        self.assertNotIn("advisory_warning", result)

    def test_every_run_that_may_not_continue_is_refused_with_its_route(self) -> None:
        run = self.interrupted()
        calls = run.run_dir / subject.CALLS_NAME
        journal = run.first / "journal.jsonl"
        ledger = run.root / "execution.md"
        head = git(run.root, "rev-parse", "HEAD")

        def call(**member: Any) -> None:
            declared = json.loads(calls.read_text())
            declared[1].update(member)
            calls.write_text(json.dumps(declared))

        for member, route in (
            (
                {"workflow_executor": "x.launch.json"},
                f"{subject._tool('workflow_codex.py')} run-wave --run-dir {run.run_dir}",
            ),
            ({"runtime": "codex", "transport": "native"}, self.repair(run)),
            ({"runtime": "antigravity"}, self.repair(run)),
        ):
            with self.subTest(member=member), self.changed(calls):
                call(**member)
                self.assert_refused(run, route)

        with self.subTest("unreadable launch files"), self.changed(calls):
            calls.write_text("{")
            self.assert_refused(run, subject.NEXT_REPAIR)

        with self.subTest("every writer returned"), self.changed(run.cut, journal):
            run.transcript("b", run.prompts[1], workflow_dir=run.first)
            journal.write_text(
                "".join(run.result_event(identity) + "\n" for identity in "ab")
            )
            self.assert_refused(
                run,
                subject._driver(
                    "close-round", 1, "run-1", f"--workflow-dir {run.first}"
                ),
            )
            # The directories the route names are the ones retention accepts.
            retained = subject.retain_workflow_records(run.run_dir, run.first)
            self.assertEqual(2, len(retained["retained"]))
            for declared in run.calls:
                Path(declared["record"]).unlink()
                Path(declared["record"]).with_suffix(".meta.json").unlink()

        with self.subTest("report without a result row"), self.changed(run.cut):
            run.transcript("b", run.prompts[1], workflow_dir=run.first)
            self.assert_refused(run, self.repair(run))

        with self.subTest("no journal beside it"), self.changed(journal):
            journal.unlink()
            self.assert_refused(run, self.repair(run))

        with self.subTest("another dispatch"), self.changed(calls):
            declared = json.loads(calls.read_text())
            for row in declared:
                row["execution_budget"]["dispatch"] = "other"
            calls.write_text(json.dumps(declared))
            self.assert_refused(run, self.repair(run))

        brief = Path(run.calls[1]["writer_dispatch"]["brief"])
        with self.subTest("changed brief"), self.changed(brief):
            brief.write_bytes(brief.read_bytes() + b"x")
            self.assert_refused(run, self.repair(run))

        # Another checkout's brief: admitted with the same protocol bytes only.
        toolkit = run.directory / "other-toolkit"
        protocol = toolkit / "references/worker-execution-protocol.md"
        protocol.parent.mkdir(parents=True)
        root = Path(__file__).resolve().parents[1]
        data = (root / protocol.relative_to(toolkit)).read_bytes()
        for label, contents in (("same", data), ("changed", data + b"\nchanged\n")):
            with self.subTest(protocol=label), self.changed(brief, calls):
                protocol.write_bytes(data)
                brief.write_bytes(
                    brief.read_bytes().replace(
                        f"Resolved toolkit: {root}\n".encode(),
                        f"Resolved toolkit: {toolkit}\n".encode(),
                        1,
                    )
                )
                prompt = subject.brief_instruction(
                    str(brief), hashlib.sha256(brief.read_bytes()).hexdigest()
                )
                declared = json.loads(calls.read_text())
                declared[1]["arguments"]["prompt"] = prompt
                calls.write_text(json.dumps(declared))
                protocol.write_bytes(contents)
                if label == "same":
                    before = self.state(run)
                    script = Path(self.resumed(run)["launch_script"])
                    script.unlink()
                    self.assertEqual(before, self.state(run))
                else:
                    self.assert_refused(run, self.repair(run))

        with self.subTest("another launched model"), self.changed(run.cut):
            self.cut(run, "b", run.prompts[1], run.first, model="claude-opus-5-6")
            self.assert_refused(run, self.repair(run))

        with self.subTest("another declared effort"), self.changed(calls):
            call(arguments={**run.calls[1]["arguments"], "effort": "low"})
            self.assert_refused(run, self.repair(run))

        for effort in ("low", "max"):
            with self.subTest("session effort", effort=effort):
                self.assert_refused(
                    run,
                    "env -u CLAUDE_CODE_EFFORT_LEVEL "
                    + subject._driver("resume", "run-1"),
                    CLAUDE_CODE_EFFORT_LEVEL=effort,
                )

        launch_input = run.run_dir / subject.LAUNCH_INPUT_NAME
        for environ in ({}, {"CLAUDE_CODE_EFFORT_LEVEL": "max"}):
            with (
                self.subTest("recorded override", environ=environ),
                self.changed(run.cut, launch_input),
            ):
                launch = json.loads(launch_input.read_text())
                launch["session_effort_override"] = "max"
                launch_input.write_text(json.dumps(launch))
                self.cut(run, "b", run.prompts[1], run.first, effort="max")
                Path(self.resumed(run, **environ)["launch_script"]).unlink()

        with self.subTest("cut before the first assistant row"), self.changed(run.cut):
            run.cut.write_text(run.cut.read_text().splitlines()[0] + "\n")
            Path(self.resumed(run)["launch_script"]).unlink()

        with self.subTest("standalone run"), self.changed(calls, ledger):
            declared = json.loads(calls.read_text())
            for row in declared:
                row["execution_budget"] = None
            calls.write_text(json.dumps(declared))
            Path(self.resumed(run)["launch_script"]).unlink()

        away = run.worktree.with_name("away")
        with self.subTest("missing worktree"):
            run.worktree.rename(away)
            try:
                self.assert_refused(run, self.repair(run))
            finally:
                away.rename(run.worktree)

        with self.subTest("moved worktree HEAD"):
            identity = ("-c", "user.name=x", "-c", "user.email=x@x")
            git(run.worktree, *identity, "commit", "--quiet", "-am", "moved")
            try:
                self.assert_refused(run, self.repair(run))
            finally:
                git(run.worktree, "reset", "--quiet", "HEAD~1")

        outside = run.worktree / "src" / "c.py"
        with self.subTest("outside its files"), self.changed(outside):
            outside.write_text("edited\n")
            self.assert_refused(run, self.repair(run))

        stale = write_cache(
            run.directory / "stale.json", now=time.time() * 1000 - 3_300_000
        )
        with self.subTest("expiring evidence"), self.changed(run.claude_catalogue):
            run.claude_catalogue.write_bytes(stale.read_bytes())
            self.assert_refused(run, f"{subject._tool('claude_models.py')} refresh")

        newer = write_cache(
            run.directory / "newer.json", extra={"claude-sonnet-5-7": ["high"]}
        )
        with (
            self.subTest("pair no longer admitted"),
            self.changed(run.claude_catalogue),
        ):
            run.claude_catalogue.write_bytes(newer.read_bytes())
            self.assert_refused(run, self.repair(run))

        with self.subTest("never launched, HEAD elsewhere"), self.changed(run.cut):
            (run.first / "agent-a.jsonl").rename(run.directory / "agent-a.jsonl")
            run.cut.unlink()
            git(run.root, "commit", "--quiet", "--allow-empty", "-m", "later")
            try:
                err = self.assert_refused(
                    run,
                    subject._driver(
                        "prepare",
                        GUIDE_PATH,
                        1,
                        git(run.root, "rev-parse", "HEAD"),
                        "--execution-budget <request with a new dispatch whose "
                        "abandons names fixture-wave>",
                    ),
                )
                self.assertIn(str(run.home), err)
            finally:
                git(run.root, "reset", "--quiet", "--soft", head)
                (run.directory / "agent-a.jsonl").rename(run.first / "agent-a.jsonl")

        # A real repair of the cut writer reserves a later row.
        budget = run.directory / "repair.json"
        budget.write_text(
            json.dumps(
                {**run.budget, "kind": "repair", "cycle": 1, "dispatch": "repair-1"}
            )
        )
        code, _out, err = drive(
            "prepare",
            GUIDE_PATH,
            "1",
            head,
            "--root",
            str(run.root),
            "--records-root",
            str(run.records_root),
            "--run-id",
            "run-2",
            "--execution-budget",
            str(budget),
            "--cards",
            "IMPL-2",
        )
        self.assertEqual(0, code, err)
        self.assert_refused(
            run,
            subject._driver(
                "close-round", 1, "run-2", "--workflow-dir <its Workflow directory>"
            ),
        )

    def test_a_never_launched_run_is_prepared_again_by_the_named_route(self) -> None:
        run = self.interrupted()
        shutil.rmtree(run.first)
        (run.worktree / "src" / "b.py").write_text("# b.py\n")
        route = subject._driver(
            "prepare",
            GUIDE_PATH,
            1,
            run.base,
            "--run-id",
            "run-1",
            "--execution-budget <the run's execution request>",
        )
        self.assert_refused(run, route)
        words = route.replace(
            "<the run's execution request>",
            str(run.directory / "execution-budget.json"),
        ).split()[2:]
        code, _out, err = drive(
            *words,
            "--root",
            str(run.root),
            "--records-root",
            str(run.records_root),
        )
        self.assertEqual(0, code, err)


if __name__ == "__main__":
    unittest.main()
