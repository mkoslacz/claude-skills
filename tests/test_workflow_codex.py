"""The Claude Workflow owns delegated Codex work through completed returns."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from unittest.mock import patch

from tests import test_wave_driver as fixtures
from tests.test_launch_preconditions import model_catalogue_fixture
from tests.test_codex_wave import toolkit_fixture
from tools import (
    codex_wave,
    launch_preconditions,
    round_evidence,
    wave_driver,
    workflow_codex as subject,
)
from tools.protected_runtime_record import LaunchCalibrationRequest


def fake_codex(path: Path) -> Path:
    """A native protocol fixture, not a model call or a substitute gate."""
    path.write_text(
        f"#!{sys.executable}\n"
        + r"""
import datetime,json,os,pathlib,subprocess,sys,time
home=pathlib.Path(__file__).parent
if sys.argv[1:] == ['--version']:
    print('codex-cli 0.159.2'); raise SystemExit(0)
if sys.argv[1] == 'app-server':
    for line in sys.stdin:
        message=json.loads(line)
        if 'id' not in message: continue
        method=message['method']
        if method=='initialize': result={'userAgent':'codex/0.159.2'}
        elif method=='model/list': result=json.loads((home/'catalogue.json').read_text())
        elif method=='thread/read': result={'thread':{'id':'fixture-thread','path':str(home/'rollout.jsonl')}}
        else: raise AssertionError(method)
        print(json.dumps({'id':message['id'],'result':result}),flush=True)
    raise SystemExit(0)
assert sys.argv[1]=='exec',sys.argv
args=sys.argv[2:]
(home/'executed-argv.json').write_text(json.dumps(args))
prompt=sys.stdin.read(); (home/'executed-stdin.txt').write_text(prompt)
time.sleep(float(os.environ.get('FIXTURE_EXEC_SLEEP','0')))
model=args[args.index('-m')+1]
effort=next(arg.split('=',1)[1] for arg in args if arg.startswith('model_reasoning_effort='))
cwd=args[args.index('-C')+1]
base=subprocess.check_output(['git','-C',cwd,'rev-parse','HEAD'],text=True).strip()
stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
rows=[{'timestamp':stamp,'type':'session_meta','payload':{'id':'fixture-thread','cwd':cwd,'git':{'commit_hash':base}}},
 {'timestamp':stamp,'type':'turn_context','payload':{'turn_id':'fixture-turn','model':os.environ.get('FIXTURE_RECORDED_MODEL',model),'effort':effort}},
 {'timestamp':stamp,'type':'event_msg','payload':{'type':'user_message','message':prompt}},
 {'timestamp':stamp,'type':'event_msg','payload':{'type':'task_started','turn_id':'fixture-turn'}},
 {'timestamp':stamp,'type':'event_msg','payload':{'type':'task_complete','turn_id':'fixture-turn','last_agent_message':'fixture complete'}}]
(home/'rollout.jsonl').write_text(''.join(json.dumps(row)+'\n' for row in rows))
pathlib.Path(args[args.index('-o')+1]).write_text('fixture complete')
print(json.dumps({'type':'thread.started','thread_id':'fixture-thread'}))
print(json.dumps({'type':'turn.completed','usage':{'input_tokens':7,'output_tokens':3}}))
raise SystemExit(int(os.environ.get('FIXTURE_EXEC_EXIT','0')))
"""
    )
    path.chmod(0o755)
    (path.parent / "catalogue.json").write_text(json.dumps(model_catalogue_fixture()))
    return path


class WorkflowCodexTests(fixtures.GitFixture):
    def setUp(self):
        super().setUp()
        durable = tempfile.TemporaryDirectory(
            prefix=".workflow-fixture-", dir=fixtures.ROOT / "tests"
        )
        self.addCleanup(durable.cleanup)
        self.records_root = Path(durable.name)
        self.binary = fake_codex(self.directory / "codex")
        environment = patch.dict(
            os.environ, {"PLUMBRULE_CODEX_BINARY": str(self.binary)}
        )
        environment.start()
        self.addCleanup(environment.stop)
        (self.root / "decisions.md").write_text(
            "| Decision | Cycle invocation | Execution runtime | Delegation scope | Reason | Operator | Status |\n"
            "|---|---|---|---|---|---|---|\n"
            "| E-01 | cycle-A | codex | economy+standard | Explicit executor | Mateusz | approved |\n"
        )
        fixtures.git(self.root, "add", "decisions.md")
        fixtures.git(self.root, "commit", "-qm", "operator executor act")
        self.base = fixtures.git(self.root, "rev-parse", "HEAD")

    def prepare(self, *, run_id="run-1", invocation="cycle-A", **kwargs):
        return wave_driver.prepare(
            root=self.root,
            guide=Path(fixtures.GUIDE_PATH),
            wave=kwargs.pop("wave", 1),
            base=self.base,
            records_root=kwargs.pop("records_root", self.records_root),
            run_id=run_id,
            execution_budget={**self.budget, "dispatch": run_id},
            claude_catalogue=self.claude_catalogue,
            executor_choice="decisions.md#E-01",
            cycle_invocation=invocation,
            orchestrator_runtime="claude",
            **kwargs,
        )

    def test_prepared_delegated_workstream_renders_canonical_launcher_and_integrator(
        self,
    ):
        prepared = self.prepare()
        stage = prepared["agents"][0]["stages"]
        self.assertEqual(
            [(s["role"], s["model"], s["effort"]) for s in stage],
            [
                ("launcher", "claude-haiku-5-5", "low"),
                ("integrator", "claude-opus-5-5", "xhigh"),
                ("reviewer", "claude-opus-5-5", "xhigh"),
                ("fix", "claude-opus-5-5", "xhigh"),
            ],
        )
        self.assertEqual(stage[0]["label"], "impl:A:standard:codex-gpt-6-luna-max")
        declared = json.loads(Path(prepared["tier_resolution"]).read_text())
        self.assertEqual(
            [(a["declared_model"], a["declared_effort"]) for a in declared["agents"]],
            [("gpt-6-luna", "max")] * 2,
        )
        self.assertEqual(declared["agents"][0]["workflow_stages"], stage)
        self.assertFalse((self.directory / "executed-argv.json").exists())

    def test_launcher_brief_names_durable_artifacts_and_bounded_wait(self):
        prepared = self.prepare()
        agent = prepared["agents"][0]
        spec = subject.read_spec(Path(agent["workflow_executor"]))
        brief = Path(agent["stages"][0]["brief"]).read_text()
        self.assertEqual(str(self.records_root.resolve()) in brief, True)
        self.assertEqual(
            (
                "--seconds 50" in brief,
                "Exit 75" in brief,
                spec["prefix"] + ".done" in brief,
            ),
            (True, True, True),
        )
        with self.assertRaisesRegex(ValueError, "DELEGATED_RUN_NOT_DURABLE"):
            subject.durable(Path("/private/tmp/wave/records"))
        with self.assertRaisesRegex(ValueError, "DELEGATED_RUN_NOT_DURABLE"):
            self.prepare(run_id="temporary", records_root=self.directory / "bad")

    def test_delegated_brief_has_no_claude_only_tool_parameters(self):
        path = self.root / fixtures.GUIDE_PATH
        path.write_text(
            path.read_text().replace(
                "Write the second file.",
                "Run php test with dangerouslyDisableSandbox: true and run_in_background: true.",
            )
        )
        fixtures.git(self.root, "add", fixtures.GUIDE_PATH)
        fixtures.git(self.root, "commit", "-qm", "executor-specific test command")
        self.base = fixtures.git(self.root, "rev-parse", "HEAD")
        prepared = self.prepare()
        calls = round_evidence.read_calls(Path(prepared["calls"]))
        for call in calls:
            spec = subject.read_spec(Path(call["workflow_executor"]))
            text = Path(spec["brief_source"]).read_text()
            self.assertEqual(
                [name for name in subject.CLAUDE_ONLY_PARAMETERS if name in text], []
            )
            self.assertEqual("refused command and its refusal verbatim" in text, True)
        self.assertEqual("Run php test" in text, True)

    def execute(self, prepared):
        spec_path = Path(prepared["agents"][0]["workflow_executor"])
        spec = subject.read_spec(spec_path)
        shutil.copyfile(spec["brief_source"], spec["stdin"])
        result = subprocess.run(
            [
                "/bin/bash",
                str(fixtures.ROOT / "tools/workflow_codex.sh"),
                "--spec",
                str(spec_path),
            ],
            capture_output=True,
            text=True,
            cwd=self.directory,
            env={
                **os.environ,
                "PYTHONPATH": os.pathsep.join(
                    part
                    for part in os.environ.get("PYTHONPATH", "").split(os.pathsep)
                    if part and Path(part).resolve() != fixtures.ROOT
                ),
            },
        )
        return spec_path, spec, result

    def test_wrapper_exec_pins_sandbox_and_returns_native_usage_and_pair(self):
        prepared = self.prepare(
            codex_network_access=True,
            codex_writable_roots=[str(self.directory / "db-lock")],
        )
        spec_path, spec, result = self.execute(prepared)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        receipt = subject.completed(spec, result.stdout)
        self.assertEqual(
            (receipt["model"], receipt["effort"], receipt["sandbox"], receipt["exit"]),
            ("gpt-6-luna", "max", "workspace-write", 0),
        )
        self.assertEqual(
            json.loads(receipt["usage"])["usage"],
            {"input_tokens": 7, "output_tokens": 3},
        )
        argv = json.loads((self.directory / "executed-argv.json").read_text())
        self.assertEqual(argv[argv.index("-s") + 1], "workspace-write")
        self.assertEqual("sandbox_workspace_write.network_access=true" in argv, True)
        self.assertEqual(
            (self.directory / "executed-stdin.txt").read_bytes(),
            Path(spec["brief_source"]).read_bytes(),
        )
        self.assertEqual(
            fixtures.git(Path(spec["worktree"]), "rev-parse", "HEAD"), self.base
        )
        flags = subject.exec_flags(
            round_evidence.read_calls(Path(prepared["calls"]))[0]["launcher"]
        )
        self.assertEqual(flags["--prompt"], Path(spec["stdin"]).read_text())
        waited = subprocess.run(
            [
                sys.executable,
                str(fixtures.ROOT / "tools/workflow_codex.py"),
                "wait",
                "--spec",
                str(spec_path),
                "--seconds",
                "0.01",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual((waited.returncode, waited.stdout), (0, result.stdout))
        duplicate = subprocess.run(
            [
                "/bin/bash",
                str(fixtures.ROOT / "tools/workflow_codex.sh"),
                "--spec",
                str(spec_path),
            ],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(duplicate.returncode, 0)

    def test_launcher_return_missing_exit_is_refused_before_empty_tree_close(self):
        prepared = self.prepare()
        _, spec, result = self.execute(prepared)
        self.assertEqual(result.returncode, 0, result.stderr)
        early = "I will now wait for Codex."
        with self.assertRaisesRegex(ValueError, "DELEGATED_RETURN_INCOMPLETE"):
            subject.completed(spec, early)
        Path(spec["prefix"] + ".launcher-return.txt").write_text(early)
        with (
            patch.object(wave_driver, "_run") as step,
            self.assertRaisesRegex(ValueError, "DELEGATED_RETURN_INCOMPLETE"),
        ):
            wave_driver.close(
                root=self.root,
                records_root=self.records_root,
                run_id="run-1",
                wave=1,
                inputs=wave_driver.CloseInputs(),
            )
        step.assert_not_called()

    def test_native_exec_receipt_binds_calibration_and_rejects_changed_prompt(self):
        toolkit = toolkit_fixture(self.directory)
        prepared = self.prepare()
        _, spec, result = self.execute(prepared)
        self.assertEqual(result.returncode, 0, result.stderr)
        declaration = Path(prepared["tier_resolution"])
        declared = json.loads(declaration.read_text())
        request = LaunchCalibrationRequest(
            record=Path(spec["record"]),
            entry=declared["agents"][0],
            declaration=declaration,
            declared_at=datetime.fromisoformat(declared["declared_at"]),
            declared_guide=declared["guide"],
            guide=self.root / fixtures.GUIDE_PATH,
            tier="standard",
            profile="default",
            cards=tuple(spec["cards"]),
        )
        verified, note = launch_preconditions.verify_codex_launch_calibration(
            request, toolkit_root=toolkit
        )
        self.assertEqual(verified, ("standard", "default"), note)
        rollout = self.directory / "rollout.jsonl"
        rows = [json.loads(line) for line in rollout.read_text().splitlines()]
        rows[2]["payload"]["message"] += "mutated after launch"
        rollout.write_text("".join(json.dumps(row) + "\n" for row in rows))
        verified, note = launch_preconditions.verify_codex_launch_calibration(
            request, toolkit_root=toolkit
        )
        self.assertIsNone(verified)
        self.assertEqual("prompt" in note, True)

    def test_failed_executor_publishes_completion_but_is_never_empty_success(self):
        prepared = self.prepare()
        with patch.dict(os.environ, {"FIXTURE_EXEC_EXIT": "7"}):
            _, spec, result = self.execute(prepared)
        self.assertEqual(result.returncode, 1)
        self.assertTrue(Path(spec["prefix"] + ".done").is_file())
        self.assertEqual(result.stdout.splitlines()[0], "CODEX-EXIT=7")
        with self.assertRaisesRegex(
            ValueError, "DELEGATED_EXECUTOR_FAILED: CODEX-EXIT=7"
        ):
            subject.completed(spec, result.stdout)

    def test_wrapper_refuses_native_pair_drift_despite_successful_exit(self):
        prepared = self.prepare()
        with patch.dict(os.environ, {"FIXTURE_RECORDED_MODEL": "gpt-6.1-sol"}):
            _, spec, result = self.execute(prepared)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.splitlines()[0], "CODEX-EXIT=0")
        self.assertEqual("DELEGATED_RETURN_ROUTE" in result.stdout, True)
        with self.assertRaisesRegex(ValueError, "DELEGATED_EXECUTOR_FAILED"):
            subject.completed(spec, result.stdout)

    def test_close_requires_per_card_remeasurement_and_attributed_commits(self):
        prepared = self.prepare()
        spec_path, spec, result = self.execute(prepared)
        self.assertEqual(result.returncode, 0, result.stderr)
        Path(spec["prefix"] + ".launcher-return.txt").write_text(result.stdout)
        self.assertEqual(subject.collect(spec_path)["model"], "gpt-6-luna")
        launch = {"agents": prepared["agents"][:1]}
        with self.assertRaisesRegex(ValueError, "DELEGATED_REMEASUREMENT_REQUIRED"):
            subject.close_receipts(launch)
        worktree = Path(spec["worktree"])
        (worktree / "a.txt").write_text("integrated change\n")
        fixtures.git(worktree, "add", "a.txt")
        fixtures.git(worktree, "commit", "-qm", "integrate card")
        commit = fixtures.git(worktree, "rev-parse", "HEAD")
        table_path = Path(spec["prefix"] + ".integration.md")

        def table(sha):
            return (
                "| Card | Kind | Command / reading | Exit | Observed | Commit |\n"
                "|---|---|---|---|---|---|\n"
                f"| IMPL-1 | test | python3 -m unittest | 0 | PASS | {sha} |\n"
                f"| IMPL-1 | reading | cat a.txt | 0 | integrated change | {sha} |\n"
            )

        table_path.write_text(table(commit))
        with self.assertRaisesRegex(ValueError, "DELEGATED_COMMIT_TRAILER"):
            subject.close_receipts(launch)
        fixtures.git(
            worktree,
            "commit",
            "--amend",
            "-qm",
            "integrate card\n\nExecuted-by: codex gpt-6-luna max (delegated)",
        )
        commit = fixtures.git(worktree, "rev-parse", "HEAD")
        table_path.write_text(table(commit))
        receipt = subject.close_receipts(launch)[0]
        self.assertEqual(
            (
                receipt["launcher_model"],
                receipt["executor_model"],
                receipt["executor_effort"],
                receipt["wrapper_exit"],
            ),
            ("claude-haiku-5-5", "gpt-6-luna", "max", 0),
        )
        self.assertEqual(receipt["remeasurement_table"], table(commit))
        table_path.write_text(table(self.base))
        with self.assertRaisesRegex(ValueError, "DELEGATED_CARD_COMMIT"):
            subject.close_receipts(launch)

    def test_existing_durable_run_and_altered_wrapper_inputs_are_refused(self):
        prepared = self.prepare()
        spec_path = Path(prepared["agents"][0]["workflow_executor"])
        original = spec_path.read_bytes()
        with self.assertRaisesRegex(
            wave_driver.WaveDriverError, "DELEGATED_RUN_EXISTS"
        ):
            self.prepare()
        self.assertEqual(spec_path.read_bytes(), original)
        spec = subject.read_spec(spec_path)
        spec["argv"][spec["argv"].index("workspace-write")] = "danger-full-access"
        spec_path.write_text(json.dumps(spec))
        with self.assertRaisesRegex(ValueError, "DELEGATED_EXECUTOR_INPUT"):
            subject.read_spec(spec_path)
        spec_path.write_bytes(original)
        Path(spec["brief_source"]).write_text("substituted prompt")
        with self.assertRaisesRegex(ValueError, "DELEGATED_EXECUTOR_INPUT"):
            subject.read_spec(spec_path)

    def test_launcher_alias_and_integrator_floor_mutations_are_refused(self):
        prepared = self.prepare()
        call = round_evidence.read_calls(Path(prepared["calls"]))[0]
        guide = (self.root / fixtures.GUIDE_PATH).read_text()
        subject.validate_stages(call, guide, 1, None)
        for role, model in ((0, "haiku"), (1, "claude-haiku-5-5")):
            changed = json.loads(json.dumps(call))
            changed["workflow_stages"][role]["model"] = model
            with self.assertRaisesRegex(ValueError, "DELEGATED_WORKFLOW_ROUTE"):
                subject.validate_stages(changed, guide, 1, None)

    def test_claude_cannot_start_a_second_codex_wave_scheduler(self):
        with self.assertRaisesRegex(
            codex_wave.CodexWaveError, "CLAUDE_WORKFLOW_REQUIRED"
        ):
            codex_wave.execute_wave(
                root=self.root,
                guide=self.root / fixtures.GUIDE_PATH,
                wave=1,
                base=self.base,
                records=self.records_root,
                worktrees=self.directory,
                orchestrator_runtime="claude",
                executor_choice="decisions.md#E-01",
                cycle_invocation="cycle-A",
            )

    def test_bounded_wait_requires_done_then_returns_stdout_verbatim(self):
        prepared = self.prepare()
        spec_path = Path(prepared["agents"][0]["workflow_executor"])
        command = [
            sys.executable,
            str(fixtures.ROOT / "tools/workflow_codex.py"),
            "wait",
            "--spec",
            str(spec_path),
            "--seconds",
            "0.02",
        ]
        waiting = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual((waiting.returncode, waiting.stdout), (75, ""))
        _, _, result = self.execute(prepared)
        self.assertEqual(result.returncode, 0, result.stderr)
        waited = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual((waited.returncode, waited.stdout), (0, result.stdout))

    def test_cycle_choice_admits_second_dispatch_and_refuses_new_invocation(self):
        register = self.root / "decisions.md"
        register.write_text(register.read_text().replace("economy+standard", "all"))
        fixtures.git(self.root, "add", "decisions.md")
        fixtures.git(self.root, "commit", "-qm", "all-tier cycle scope")
        self.base = fixtures.git(self.root, "rev-parse", "HEAD")
        self.prepare(run_id="first")
        second = self.prepare(run_id="second", wave=2)
        self.assertEqual(
            [
                (stage["model"], stage["effort"])
                for stage in second["agents"][0]["stages"]
            ],
            [("claude-haiku-5-5", "low"), *([("claude-opus-5-5", "max")] * 3)],
        )
        with self.assertRaisesRegex(ValueError, "EXECUTOR_INVOCATION_MISMATCH"):
            self.prepare(run_id="foreign", invocation="cycle-B")
        self.assertFalse((self.records_root / "foreign").exists())

    @unittest.skipUnless(shutil.which("node"), "Node runs the generated Workflow")
    def test_workflow_refuses_early_return_and_keeps_all_stages_tracked(self):
        prepared = self.prepare()
        script = (
            Path(prepared["launch_script"])
            .read_text()
            .replace("export const meta =", "const meta =")
        )
        # Execute the generated program; no production assertion is mocked away.
        for early in (True, False):
            harness = "const seen=[]; const phase=()=>{}; const parallel=(tasks)=>Promise.all(tasks.map(t=>t()));\n"
            response = (
                "I will now wait"
                if early
                else "CODEX-EXIT=0\nWRAPPER-EXIT=0\nCODEX-FINAL-BEGIN\ncomplete\nCODEX-FINAL-END\n"
            )
            harness += f"const agent=async(prompt, options)=>{{seen.push(options); return {json.dumps(response)};}};\n"
            harness += (
                "(async()=>{\n"
                + script
                + "\n})().then(()=>console.log(JSON.stringify(seen))).catch(e=>{console.log(e.message);console.log(JSON.stringify(seen));process.exitCode=1;});"
            )
            result = subprocess.run(
                ["node", "-e", harness], capture_output=True, text=True
            )
            seen = json.loads(result.stdout.splitlines()[-1])
            if early:
                self.assertEqual(result.returncode, 1)
                self.assertEqual(
                    result.stdout.splitlines()[0],
                    "DELEGATED_RETURN_INCOMPLETE: CODEX-EXIT absent",
                )
                self.assertEqual(len(seen), 2)
            else:
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(len(seen), 8)
                self.assertEqual(
                    {s["model"] for s in seen}, {"claude-haiku-5-5", "claude-opus-5-5"}
                )


if __name__ == "__main__":
    unittest.main()
