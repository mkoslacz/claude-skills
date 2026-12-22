"""The Claude Workflow owns delegated Codex work through completed returns."""

from __future__ import annotations

import functools
import hashlib
import io
import json
import os
import re
import shlex
import signal
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import patch

from tests import test_wave_driver as fixtures
from tests import test_delegated_pipeline_integrity as integrity
from tests.claude_model_fixture import write_cache
from tests.test_launch_preconditions import model_catalogue_fixture
from tests.test_codex_wave import CYCLE_A, CYCLE_B, EXECUTOR_ACT, toolkit_fixture
from tools import (
    claude_models,
    codex_wave,
    evidence_retention,
    launch_preconditions,
    round_evidence,
    wave_driver,
    writer_checks,
    workflow_codex as subject,
)
from tools.protected_runtime_record import LaunchCalibrationRequest
from tools.refusal_route import next_step

#: A launcher return the generated Workflow admits; only collection reads `.out`.
LAUNCHER_RETURN = (
    f"CODEX-OUT-SHA256={'0' * 64}\nCODEX-EXIT=0\nWRAPPER-EXIT=0\n"
    'CODEX-DELIVERY=["delivered.txt"]\n'
    "CODEX-FINAL-BEGIN\ncomplete\nCODEX-FINAL-END\n"
)
#: The attribution a commit carrying the fixture executor's bytes takes.
EXECUTED_BY = "Executed-by: codex gpt-6.2-sol low (delegated)"


def fake_codex(path: Path) -> Path:
    """A native protocol fixture, not a model call or a substitute gate."""
    path.write_text(
        f"#!{sys.executable}\n"
        + r"""
import datetime,json,os,pathlib,re,subprocess,sys,time
home=pathlib.Path(__file__).parent
if sys.argv[1:] == ['--version']:
    print('codex-cli 0.159.2'); raise SystemExit(0)
if sys.argv[1] == 'app-server':
    (home/'appserver-process.json').write_text(json.dumps({'pid':os.getpid(),'sid':os.getsid(0),'cwd':os.getcwd()}))
    for line in sys.stdin:
        message=json.loads(line)
        if 'id' not in message: continue
        method=message['method']
        if method=='initialize': result={'userAgent':'codex/0.159.2'}
        elif method=='model/list': result=json.loads((home/'catalogue.json').read_text())
        elif method=='thread/read':
            counter=home/'thread-read-count'; count=int(counter.read_text()) if counter.exists() else 0
            count+=1; counter.write_text(str(count))
            if count <= int(os.environ.get('FIXTURE_THREAD_READ_FAILURES','0')): raise SystemExit(0)
            result={'thread':{'id':'fixture-thread','path':str(home/'rollout.jsonl')}}
        else: raise AssertionError(method)
        print(json.dumps({'id':message['id'],'result':result}),flush=True)
    raise SystemExit(0)
assert sys.argv[1]=='exec',sys.argv
args=sys.argv[2:]
(home/'executed-argv.json').write_text(json.dumps(args))
counter=home/'exec-count'; count=int(counter.read_text()) if counter.exists() else 0
counter.write_text(str(count+1))
prompt=sys.stdin.read(); (home/'executed-stdin.txt').write_text(prompt)
time.sleep(float(os.environ.get('FIXTURE_EXEC_SLEEP','0')))
model=args[args.index('-m')+1]
effort=next(arg.split('=',1)[1] for arg in args if arg.startswith('model_reasoning_effort='))
cwd=args[args.index('-C')+1]
if os.environ.get('FIXTURE_CREATE_DELIVERY'):
    tracked=pathlib.Path(cwd)/'docs/cycle-state/decisions.md'
    tracked.write_text(tracked.read_text()+'\n# executor delivery\n')
    (pathlib.Path(cwd)/'executor-delivery.txt').write_text('delivered\n')
    if os.environ.get('FIXTURE_TOUCH_CORPUS'):
        corpus=pathlib.Path(cwd)/'tests/test_lightweight_contract.py'
        corpus.write_text(corpus.read_text()+'# executor delivery\n')
(home/'executor-process.json').write_text(json.dumps({'pid':os.getpid(),'sid':os.getsid(0),'cwd':os.getcwd(),'delegated':os.environ.get('PLUMBRULE_DELEGATED_SESSION')}))
base=subprocess.check_output(['git','-C',cwd,'rev-parse','HEAD'],text=True).strip()
stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
final='fixture complete\n'+''.join(card+': OK\n' for card in re.findall(r'^(IMPL-\d+): \{OK or FAILED\}',prompt,re.M))+'Terminal state: complete'
rows=[{'timestamp':stamp,'type':'session_meta','payload':{'id':'fixture-thread','cwd':cwd,'git':{'commit_hash':base}}},
 {'timestamp':stamp,'type':'turn_context','payload':{'turn_id':'fixture-turn','model':os.environ.get('FIXTURE_RECORDED_MODEL',model),'effort':effort}},
 {'timestamp':stamp,'type':'event_msg','payload':{'type':'user_message','message':prompt}},
 {'timestamp':stamp,'type':'event_msg','payload':{'type':'task_started','turn_id':'fixture-turn'}},
 {'timestamp':stamp,'type':'event_msg','payload':{'type':'task_complete','turn_id':'fixture-turn','last_agent_message':final}}]
(home/'rollout.jsonl').write_text(''.join(json.dumps(row)+'\n' for row in rows))
pathlib.Path(args[args.index('-o')+1]).write_text(final)
print(json.dumps({'type':'thread.started','thread_id':'fixture-thread'}))
if os.environ.get('FIXTURE_EXTRA_EVENT'): print(os.environ['FIXTURE_EXTRA_EVENT'])
print(json.dumps({'type':'turn.completed','usage':{'input_tokens':7,'output_tokens':3}}))
raise SystemExit(int(os.environ.get('FIXTURE_EXEC_EXIT','0')))
"""
    )
    path.chmod(0o755)
    (path.parent / "catalogue.json").write_text(json.dumps(model_catalogue_fixture()))
    return path


class DelegatedRunFixture(fixtures.GitFixture):
    """Prepares delegated Codex runs and executes their generated Workflow on Node."""

    def setUp(self):
        super().setUp()
        durable = tempfile.TemporaryDirectory(
            prefix=".workflow-fixture-",
            dir=evidence_retention.provision_kind(fixtures.ROOT, "scratch"),
        )
        self.addCleanup(durable.cleanup)
        self.records_root = Path(durable.name)
        self.binary = fake_codex(self.directory / "codex")
        environment = patch.dict(
            os.environ, {"PLUMBRULE_CODEX_BINARY": str(self.binary)}
        )
        environment.start()
        self.addCleanup(environment.stop)
        self.register = self.root / "docs/cycle-state/decisions.md"
        self.register.parent.mkdir(parents=True, exist_ok=True)
        self.register.write_text(
            "| Decision | Cycle invocation | Execution runtime | Delegation scope | Reason | Operator | Status |\n"
            "|---|---|---|---|---|---|---|\n"
            f"| E-01 | {CYCLE_A} | codex | economy+standard | Explicit executor | Mateusz | approved |\n"
        )
        fixtures.git(self.root, "add", "docs/cycle-state/decisions.md")
        fixtures.git(self.root, "commit", "-qm", "operator executor act")
        self.base = fixtures.git(self.root, "rev-parse", "HEAD")

    def prepare(self, *, run_id="run-1", invocation=CYCLE_A, **kwargs):
        # The historical launcher shape, unless the caller names the keyword.
        kwargs.setdefault("include_launcher", True)
        return wave_driver.prepare(
            root=self.root,
            guide=Path(fixtures.GUIDE_PATH),
            wave=kwargs.pop("wave", 1),
            base=self.base,
            records_root=kwargs.pop("records_root", self.records_root),
            run_id=run_id,
            execution_budget={**self.budget, "dispatch": run_id},
            claude_catalogue=self.claude_catalogue,
            executor_choice=EXECUTOR_ACT,
            cycle_invocation=invocation,
            orchestrator_runtime="claude",
            **kwargs,
        )

    def node_run(self, script, response, *, launched_at, advance_to=None):
        """Run the generated program on Node; every agent call returns *response*.

        The harness clock starts at *launched_at* and, when *advance_to* is given,
        jumps there once a launcher stage returns: a script reading the clock would
        see its executor outlive the evidence window. A completed run prints the
        prompts, the result and the options, one JSON line each.
        """
        launch = None if launched_at is None else {"launchedAt": launched_at}
        harness = (
            f"const args = {json.dumps(launch)}; let clock = {json.dumps(launched_at)};\n"
            "Date.now = () => clock;\n"
            f"const responses = {json.dumps(response)}; let responseIndex = 0;\n"
            "const seen = []; const prompts = []; const phase = () => {};\n"
            "const parallel = (tasks) => Promise.all(tasks.map((task) => task()));\n"
            "const agent = async (prompt, options) => { seen.push(options); prompts.push(prompt); "
            f"if ({json.dumps(advance_to)} !== null && options.label.startsWith('impl:')) "
            f"clock = {json.dumps(advance_to)}; return Array.isArray(responses) ? responses[Math.min(responseIndex++, responses.length - 1)] : responses; }};\n"
            "(async () => {\n"
            + script.replace("export const meta =", "const meta =")
            + "\n})().then((value) => { console.log(JSON.stringify(prompts)); "
            "console.log(JSON.stringify(value)); console.log(JSON.stringify(seen)); })"
            ".catch((e) => { console.log(e.message); console.log(JSON.stringify(seen)); "
            "process.exitCode = 1; });"
        )
        result = subprocess.run(["node", "-e", harness], capture_output=True, text=True)
        return result, json.loads(result.stdout.splitlines()[-1])


class WorkflowCodexTests(DelegatedRunFixture):
    def test_an_npm_codex_js_launcher_is_admitted_by_prepare(self):
        binary = fake_codex(self.directory / "codex.js")
        with patch.dict(os.environ, {"PLUMBRULE_CODEX_BINARY": str(binary)}):
            prepared = self.prepare(run_id="npm-codex-js")
            call = round_evidence.read_calls(Path(prepared["calls"]))[0]
        self.assertEqual(
            call["launcher"]["installed_cli"]["binary"], str(binary.resolve())
        )
        self.assertEqual(
            round_evidence.writer_launch_pair(call), ("gpt-6.2-sol", "low")
        )

    # Retain the original regression ID. The current policy must satisfy an economy wave resolves terra low where standard uses sol low.
    def test_an_economy_wave_resolves_luna_at_high_where_standard_keeps_max(self):
        # The `standard` wave of every sibling test resolves `("gpt-6.2-sol", "low")`.
        guide = self.root / fixtures.GUIDE_PATH
        text = guide.read_text(encoding="utf-8")
        wave_one, rest = text.split("### IMPL-3:", 1)
        plan, tail = rest.split("### Guide execution wave 2", 1)
        guide.write_text(
            wave_one.replace(
                "**Reasoning tier:** standard", "**Reasoning tier:** economy"
            )
            + "### IMPL-3:"
            + plan.replace("reasoning: standard", "reasoning: economy")
            + "### Guide execution wave 2"
            + tail,
            encoding="utf-8",
        )
        fixtures.git(self.root, "commit", "-qam", "an economy wave")
        self.base = fixtures.git(self.root, "rev-parse", "HEAD")
        prepared = self.prepare(run_id="economy-wave")
        self.assertEqual(
            [(a["executor_model"], a["executor_effort"]) for a in prepared["agents"]],
            [("gpt-6.1-terra", "low")] * 2,
        )
        declared = json.loads(Path(prepared["tier_resolution"]).read_text())["agents"]
        self.assertEqual(
            [(a["declared_model"], a["declared_effort"]) for a in declared],
            [("gpt-6.1-terra", "low")] * 2,
        )

    def test_a_changed_codex_js_after_prepare_refuses_its_launcher_identity(self):
        binary = fake_codex(self.directory / "codex.js")
        with patch.dict(os.environ, {"PLUMBRULE_CODEX_BINARY": str(binary)}):
            prepared = self.prepare(run_id="changed-codex-js")
            spec_path = Path(prepared["agents"][0]["workflow_executor"])
            binary.write_bytes(binary.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "PLUMBRULE_CODEX_BINARY"):
                subject.read_spec(spec_path)

    def test_prepared_delegated_workstream_renders_canonical_launcher_and_integrator(
        self,
    ):
        prepared = self.prepare()
        stage = prepared["agents"][0]["stages"]
        self.assertEqual(
            [(s["role"], s["model"], s["effort"]) for s in stage],
            [
                ("launcher", "claude-haiku-5-5", "medium"),
                ("integrator", "claude-sonnet-5-6", "high"),
                ("fix", "claude-sonnet-5-6", "high"),
            ],
        )
        self.assertEqual(stage[0]["label"], "impl:A:standard:codex-gpt-6.2-sol-low")
        declared = json.loads(Path(prepared["tier_resolution"]).read_text())
        self.assertEqual(
            [(a["declared_model"], a["declared_effort"]) for a in declared["agents"]],
            [("gpt-6.2-sol", "low")] * 2,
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

    @unittest.skipUnless(shutil.which("node"), "Node runs the generated Workflow")
    def test_delegated_stages_launch_without_harness_worktree_isolation(self):
        script = Path(self.prepare()["launch_script"]).read_text()
        result, seen = self.node_run(
            script, LAUNCHER_RETURN, launched_at=int(time.time() * 1000)
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        # Every stage's agent() call names its label, model and effort, and nothing else.
        self.assertEqual(
            (len(seen), {tuple(sorted(options)) for options in seen}),
            (4, {("effort", "label", "model")}),
        )

    def test_every_stage_brief_states_its_real_workspace_mode(self):
        prepared = self.prepare()
        for agent in prepared["agents"]:
            spec = subject.read_spec(Path(agent["workflow_executor"]))
            for stage in agent["stages"]:
                at_base = (
                    "" if stage["role"] == "launcher" else f", at base `{spec['base']}`"
                )
                self.assertEqual(
                    [
                        line
                        for line in Path(stage["brief"]).read_text().splitlines()
                        if line.startswith("Assigned workspace:")
                    ],
                    [
                        "Assigned workspace: isolated executor worktree at "
                        f"`{spec['worktree']}`{at_base}; no other checkout; never the "
                        "primary checkout; any refused probe is left to the orchestrator."
                    ],
                    stage["role"],
                )

    def test_a_delegated_brief_carries_the_install_command_and_its_blocker_rule(self):
        command = "python -m pip install -r requirements.txt"
        prepared = self.prepare(install_command=command)
        calls = round_evidence.read_calls(Path(prepared["calls"]))
        self.assertEqual(calls[0]["install_command"], command)
        declared = (
            "## Workspace setup\nDeclared install command (verbatim):\n"
            f"```text\n{command}\n```\n"
        )
        # The mechanical launcher carries the command but never runs it.
        rules = {
            "launcher": "The Codex executor runs this command in its worktree; never "
            "run it here. An install failure is a reported blocker."
        }
        for stage in calls[0]["workflow_stages"]:
            brief = Path(stage["brief"]).read_text()
            section = brief[brief.index("## Workspace setup\n") :].split("\n\n", 1)[0]
            self.assertEqual(
                section.rstrip("\n"),
                declared
                + rules.get(
                    stage["role"],
                    "Run this command in the workspace before implementation. An "
                    "install failure is a reported blocker.",
                ),
                stage["role"],
            )

    def test_every_stage_brief_fences_off_operator_session_memory(self):
        prepared = self.prepare()
        fence = (
            "## Session memory boundary\n"
            "Read no operator vault and write no session note; the orchestrator owns operator memory."
        )
        for agent in prepared["agents"]:
            for stage in agent["stages"]:
                self.assertIn(fence, Path(stage["brief"]).read_text())

    def test_the_integrator_brief_states_that_a_record_only_card_takes_no_commit(self):
        prepared = self.prepare()
        agent = prepared["agents"][0]
        rule = (
            "A record-only card takes no commit: each of its Commit cells is "
            "`none — record-only`, and its table adds one row of Kind `measure-only` "
            "whose Observed cell gives the reason."
        )
        self.assertEqual(
            {
                stage["role"]: re.findall(
                    r"A record-only card takes no commit:[^.]*\.",
                    Path(stage["brief"]).read_text(),
                )
                for stage in agent["stages"]
                if stage["role"] in {"integrator", "fix"}
            },
            {"integrator": [rule], "fix": [rule]},
        )
        # A table written as the rule states closes that card without a commit.
        spec_path, spec, result = self.execute_agent(agent, FIXTURE_CREATE_DELIVERY="1")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.declare_cards(spec_path, spec, ["IMPL-1", "IMPL-2"])
        commit = self.card_commit(spec, "IMPL-1", EXECUTED_BY)
        record_only = "none — record-only"
        Path(spec["prefix"] + ".integration.md").write_text(
            self.integration_table(
                "IMPL-1",
                commit,
                extra_rows=[
                    f"| IMPL-2 | test | python3 -m unittest | 0 | PASS | {record_only} | {commit} |",
                    f"| IMPL-2 | reading | focused reading | 0 | PASS | {record_only} | {commit} |",
                    f"| IMPL-2 | measure-only | record-only card | 0 | no bytes | {record_only} | {commit} |",
                ],
            )
        )
        closed = subject.close_receipts({"agents": [agent]})
        self.assertEqual(
            ([row["workstream"] for row in closed], closed.refusals), (["Agent 1"], [])
        )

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

    def wrapper(self, spec_path, interpreter, *, script=None, cwd=None, **environment):
        """Start the wrapper as the launcher does, without this checkout on PYTHONPATH."""
        return subprocess.run(
            [
                "/bin/bash",
                script or str(fixtures.ROOT / "tools/workflow_codex.sh"),
                interpreter,
                "--spec",
                str(spec_path),
            ],
            capture_output=True,
            text=True,
            cwd=cwd or self.directory,
            env={
                **os.environ,
                "PYTHONPATH": os.pathsep.join(
                    part
                    for part in os.environ.get("PYTHONPATH", "").split(os.pathsep)
                    if part and Path(part).resolve() != fixtures.ROOT
                ),
                **environment,
            },
        )

    def execute(self, prepared, **environment):
        spec_path = Path(prepared["agents"][0]["workflow_executor"])
        spec = subject.read_spec(spec_path)
        shutil.copyfile(spec["brief_source"], spec["stdin"])
        return (
            spec_path,
            spec,
            self.wrapper(spec_path, spec["interpreter"], **environment),
        )

    def execute_agent(self, agent, **environment):
        spec_path = Path(agent["workflow_executor"])
        spec = subject.read_spec(spec_path)
        shutil.copyfile(spec["brief_source"], spec["stdin"])
        result = self.wrapper(spec_path, spec["interpreter"], **environment)
        if result.returncode == 0:
            Path(spec["prefix"] + ".launcher-return.txt").write_text(result.stdout)
        return spec_path, spec, result

    def launch(self, spec_path, cwd=None):
        return subprocess.run(
            [
                sys.executable,
                str(fixtures.ROOT / "tools/workflow_codex.py"),
                "launch",
                "--spec",
                str(spec_path),
            ],
            capture_output=True,
            text=True,
            cwd=cwd or self.directory,
        )

    def wait(self, spec_path, seconds="0.01"):
        return subprocess.run(
            [
                sys.executable,
                str(fixtures.ROOT / "tools/workflow_codex.py"),
                "wait",
                "--spec",
                str(spec_path),
                "--seconds",
                seconds,
            ],
            capture_output=True,
            text=True,
        )

    def wait_for_published_file(self, spec, seconds=5):
        done = Path(spec["prefix"] + ".done")
        deadline = time.monotonic() + seconds
        while not done.is_file() and time.monotonic() < deadline:
            time.sleep(0.01)
        self.assertTrue(done.is_file(), f"wrapper did not publish {done}")
        return subject._published(spec["prefix"])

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
            ("gpt-6.2-sol", "low", "workspace-write", 0),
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
        # The executor starts at the reservation commit prepare made on the base.
        launch = json.loads(Path(prepared["launch_input"]).read_text())
        self.assertEqual(
            fixtures.git(self.root, "rev-parse", f"{launch['base']}~1"), self.base
        )
        self.assertEqual(
            fixtures.git(Path(spec["worktree"]), "rev-parse", "HEAD"), launch["base"]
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
        duplicate = self.wrapper(spec_path, spec["interpreter"])
        self.assertNotEqual(duplicate.returncode, 0)

    def test_a_raw_line_separator_inside_an_event_string_keeps_the_receipt(self):
        # Codex writes U+2028 raw inside a JSON string when a command prints it;
        # measured on the legacy-card-grammar wave, whose test file carries one.
        prepared = self.prepare()
        event = '{"type":"item.completed","item":{"text":"a\u2028b"}}'
        self.assertIn("\u2028", event)
        spec_path, spec, result = self.execute(prepared, FIXTURE_EXTRA_EVENT=event)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        receipt = subject.completed(spec, result.stdout)
        self.assertEqual(
            (receipt["model"], receipt["effort"], receipt["exit"]),
            ("gpt-6.2-sol", "low", 0),
        )
        self.assertEqual(
            json.loads(receipt["usage"])["usage"],
            {"input_tokens": 7, "output_tokens": 3},
        )

    def test_the_rollout_binding_survives_the_removal_of_the_launchers_directory(self):
        prepared = self.prepare()
        spec_path = Path(prepared["agents"][0]["workflow_executor"])
        spec = subject.read_spec(spec_path)
        shutil.copyfile(spec["brief_source"], spec["stdin"])
        launcher_cwd = self.directory / "removed-launcher-cwd"
        launcher_cwd.mkdir()
        started = self.launch(spec_path, cwd=launcher_cwd)
        self.assertEqual(
            (started.returncode, started.stdout),
            (0, "wrapper started\n"),
            started.stderr,
        )
        shutil.rmtree(launcher_cwd)
        published = self.wait_for_published_file(spec)
        self.assertEqual(subject.completed(spec, published)["exit"], 0)
        executor = json.loads((self.directory / "executor-process.json").read_text())
        app_server = json.loads((self.directory / "appserver-process.json").read_text())
        self.assertEqual(executor["cwd"], str(spec_path.parent))
        self.assertEqual(executor["sid"], executor["pid"])
        self.assertEqual(executor["delegated"], "1")
        self.assertEqual(app_server["cwd"], str(spec_path.parent))
        self.assertEqual(app_server["sid"], app_server["pid"])

    def test_a_transient_rollout_disconnect_is_retried_before_the_receipt(self):
        prepared = self.prepare()
        spec_path, spec, result = self.execute(
            prepared, FIXTURE_THREAD_READ_FAILURES="1"
        )
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertEqual(subject.completed(spec, result.stdout)["wrapper_exit"], 0)
        self.assertEqual((self.directory / "thread-read-count").read_text(), "2")

    def failed_binding(self, spec_path, spec):
        """Run the executor once while its rollout binding disconnects."""
        shutil.copyfile(spec["brief_source"], spec["stdin"])
        Path(spec["prefix"] + ".started").write_text(f"{os.getpid()}\n")
        previous_cwd = Path.cwd()
        try:
            os.chdir(spec_path.parent)
            with (
                patch.object(
                    subject,
                    "_bind_rollout",
                    side_effect=ValueError(
                        "CODEX_RUNTIME_DISCONNECTED: fixture disconnect"
                    ),
                ),
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(subject.run(spec_path), 1)
        finally:
            os.chdir(previous_cwd)

    def test_rebind_republishes_only_a_binding_failure_and_keeps_the_first_receipt(
        self,
    ):
        prepared = self.prepare()
        spec_path = Path(prepared["agents"][0]["workflow_executor"])
        spec = subject.read_spec(spec_path)
        self.failed_binding(spec_path, spec)
        original_out = Path(spec["prefix"] + ".out").read_bytes()
        original_done = Path(spec["prefix"] + ".done").read_bytes()
        self.assertIn(b"CODEX-EXIT=0", original_out)
        self.assertIn(b"WRAPPER-EXIT=1", original_out)
        rebound = subject.rebind(spec_path)
        receipt = subject.completed(spec, rebound)
        self.assertEqual(
            (receipt["model"], receipt["effort"], receipt["wrapper_exit"]),
            ("gpt-6.2-sol", "low", 0),
        )
        self.assertEqual(
            Path(spec["prefix"] + ".out.attempt1").read_bytes(), original_out
        )
        self.assertEqual(
            Path(spec["prefix"] + ".done.attempt1").read_bytes(), original_done
        )
        self.assertEqual((self.directory / "exec-count").read_text(), "1")

    @staticmethod
    def report_copy(spec_path, spec):
        """`<run_dir>/reports/<record stem>.md`, where the executor's report is copied."""
        return spec_path.parent / "reports" / (Path(spec["record"]).stem + ".md")

    def test_the_wrapper_copies_each_published_out_to_its_workstream_report(self):
        specs = self.started_specs()
        for spec_path, spec in specs:
            with self.subTest(record=Path(spec["record"]).stem):
                result = self.wrapper(spec_path, spec["interpreter"])
                out = Path(spec["prefix"] + ".out")
                report = self.report_copy(spec_path, spec)
                self.assertEqual(
                    (result.returncode, out.is_file(), report.read_bytes()),
                    (0, True, out.read_bytes()),
                )
                self.assertEqual(self.published(spec_path), report.read_text())
        self.assertEqual(
            sorted(p.name for p in (specs[0][0].parent / "reports").iterdir()),
            sorted(Path(spec["record"]).stem + ".md" for _, spec in specs),
        )
        self.assertEqual(len(specs), 2)

    def assert_unchanged_receipt(self, spec_path, spec, result):
        """The wrapper's exit, stdout, `.out` and `.done` of a run with no report copy at stake."""
        out = (
            "CODEX-EXIT=0\nCODEX-MODEL=gpt-6.2-sol\nCODEX-EFFORT=low\n"
            "CODEX-SANDBOX=workspace-write\n"
            'CODEX-USAGE={"type": "turn.completed", "usage": {"input_tokens": 7, "output_tokens": 3}}\n'
            "CODEX-DELIVERY=[]\nWRAPPER-EXIT=0\nCODEX-FINAL-BEGIN\n"
            "fixture complete\nIMPL-1: OK\nTerminal state: complete\nCODEX-FINAL-END\n"
        )
        digest = hashlib.sha256(out.encode()).hexdigest()
        self.assertEqual(
            (
                result.returncode,
                result.stdout,
                Path(spec["prefix"] + ".out").read_text(),
                Path(spec["prefix"] + ".done").read_text(),
            ),
            (0, f"CODEX-OUT-SHA256={digest}\n{out}", out, digest + "\n"),
        )
        self.assertEqual(list(spec_path.parent.rglob("*.partial")), [])

    def test_the_unobstructed_receipt_is_the_one_the_obstructed_runs_keep(self):
        (spec_path, spec), *_ = self.started_specs()
        result = self.wrapper(spec_path, spec["interpreter"])
        self.assert_unchanged_receipt(spec_path, spec, result)
        self.assertEqual(
            self.report_copy(spec_path, spec).read_bytes(),
            Path(spec["prefix"] + ".out").read_bytes(),
        )

    def test_a_regular_file_at_reports_changes_nothing_the_wrapper_publishes(self):
        (spec_path, spec), *_ = self.started_specs()
        # `prepare` creates the empty `reports/`; a regular file takes its place.
        (spec_path.parent / "reports").rmdir()
        (spec_path.parent / "reports").write_text("not a directory")
        result = self.wrapper(spec_path, spec["interpreter"])
        self.assert_unchanged_receipt(spec_path, spec, result)
        self.assertEqual((spec_path.parent / "reports").read_text(), "not a directory")

    @unittest.skipIf(os.geteuid() == 0, "root ignores directory permissions")
    def test_an_unwritable_reports_directory_changes_nothing_the_wrapper_publishes(
        self,
    ):
        (spec_path, spec), *_ = self.started_specs()
        reports = spec_path.parent / "reports"
        # `prepare` created it empty; only its mode changes here.
        self.assertEqual(list(reports.iterdir()), [])
        reports.chmod(0o500)
        self.addCleanup(reports.chmod, 0o700)
        result = self.wrapper(spec_path, spec["interpreter"])
        self.assert_unchanged_receipt(spec_path, spec, result)
        self.assertEqual(list(reports.iterdir()), [])

    def test_the_report_copy_helper_names_the_record_stem_and_never_raises(self):
        run_dir = self.directory / "copy-unit"
        run_dir.mkdir()
        prefix = str(run_dir / "codex-B")
        Path(prefix + ".out").write_bytes(b"\xffreport\r\n")
        record = run_dir / "records" / "agent2-workstream-B.jsonl"
        subject._copy_report(prefix, str(record))
        self.assertEqual(
            (run_dir / "reports" / "agent2-workstream-B.md").read_bytes(),
            b"\xffreport\r\n",
        )
        for unusable in (None, "", 7, {}):
            with self.subTest(record=unusable):
                subject._copy_report(prefix, unusable)
        self.assertEqual(
            sorted(p.name for p in (run_dir / "reports").iterdir()),
            ["agent2-workstream-B.md"],
        )
        obstructed = self.directory / "copy-obstructed"
        obstructed.mkdir()
        (obstructed / "reports").write_text("file")
        Path(obstructed / "codex-B.out").write_bytes(b"x")
        subject._copy_report(str(obstructed / "codex-B"), str(record))
        # A directory already at the target makes the atomic replace fail.
        (obstructed / "reports").unlink()
        (obstructed / "reports" / "agent2-workstream-B.md").mkdir(parents=True)
        subject._copy_report(str(obstructed / "codex-B"), str(record))
        self.assertEqual(list(obstructed.rglob("*.partial")), [])
        self.assertEqual(
            (obstructed / "reports" / "agent2-workstream-B.md").is_dir(), True
        )

    def test_rebind_leaves_the_report_equal_to_the_rebound_out(self):
        spec_path = Path(self.prepare()["agents"][0]["workflow_executor"])
        spec = subject.read_spec(spec_path)
        self.failed_binding(spec_path, spec)
        out, report = Path(spec["prefix"] + ".out"), self.report_copy(spec_path, spec)
        first = out.read_bytes()
        self.assertEqual(report.read_bytes(), first)
        subject.rebind(spec_path)
        self.assertNotEqual(out.read_bytes(), first)
        self.assertEqual(report.read_bytes(), out.read_bytes())
        self.assertEqual(Path(str(out) + ".attempt1").read_bytes(), first)

    def test_rebind_refuses_a_nonzero_codex_exit(self):
        spec_path = Path(self.prepare()["agents"][0]["workflow_executor"])
        spec = subject.read_spec(spec_path)
        prefix = spec["prefix"]
        text = (
            "CODEX-EXIT=7\nCODEX-MODEL=unavailable\nCODEX-EFFORT=unavailable\n"
            "CODEX-SANDBOX=workspace-write\nCODEX-USAGE=unavailable\n"
            "CODEX-DELIVERY=[]\nWRAPPER-EXIT=1\nCODEX-FINAL-BEGIN\n"
            "ValueError: CODEX_RUNTIME_DISCONNECTED: not eligible\nCODEX-FINAL-END\n"
        )
        Path(prefix + ".out").write_text(text)
        Path(prefix + ".done").write_text(
            hashlib.sha256(text.encode()).hexdigest() + "\n"
        )
        with self.assertRaisesRegex(ValueError, "DELEGATED_REBIND_REFUSED"):
            subject.rebind(spec_path)

    def test_rebind_copies_a_backslashed_final_message_and_survives_a_retry(self):
        spec_path = Path(self.prepare()["agents"][0]["workflow_executor"])
        spec = subject.read_spec(spec_path)
        self.failed_binding(spec_path, spec)
        out, done = Path(spec["prefix"] + ".out"), Path(spec["prefix"] + ".done")
        body = 'Matched re.fullmatch(r"IMPL-\\d+") in C:\\new\\tmp; a literal \\\\ too.'
        text = out.read_text()
        start = text.index("CODEX-FINAL-BEGIN\n") + len("CODEX-FINAL-BEGIN\n")
        end = text.index("\nCODEX-FINAL-END\n")
        final = text[start:end]
        failure = final[final.index("ValueError: CODEX_RUNTIME_") :]
        statuses = "\n".join(
            line
            for line in final.splitlines()
            if line.startswith(("IMPL-", "Terminal state:"))
        )
        body += "\n" + statuses
        text = text[:start] + body + "\n" + failure + text[end:]
        out.write_text(text)
        done.write_text(hashlib.sha256(text.encode()).hexdigest() + "\n")
        # The first attempt stops after it retained the writer record.
        with (
            patch.object(subject, "_publish", side_effect=OSError("fixture disk")),
            self.assertRaises(OSError),
        ):
            subject.rebind(spec_path)
        self.assertEqual(
            (out.read_text(), Path(spec["record"]).is_file()), (text, True)
        )
        rebound = subject.rebind(spec_path)
        final = rebound.split("CODEX-FINAL-BEGIN\n", 1)[1]
        self.assertEqual(final, body + "\nCODEX-FINAL-END\n")
        self.assertEqual(subject.completed(spec, rebound)["wrapper_exit"], 0)
        self.assertEqual(Path(str(out) + ".attempt1").read_text(), text)

    def binding_raised(self, spec_path, spec, error):
        """Run the executor once while its rollout binding raises *error*."""
        shutil.copyfile(spec["brief_source"], spec["stdin"])
        Path(spec["prefix"] + ".started").write_text(f"{os.getpid()}\n")
        previous_cwd = Path.cwd()
        try:
            os.chdir(spec_path.parent)
            with (
                patch.object(subject, "_bind_rollout", side_effect=error),
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(subject.run(spec_path), 1)
        finally:
            os.chdir(previous_cwd)

    def test_rebind_admits_a_binding_stage_missing_module(self):
        # v111 CR-01: the wrapper's interpreter could not import the binding's
        # dependency after a successful exec; a fixed interpreter rebinds it.
        spec_path = Path(self.prepare()["agents"][0]["workflow_executor"])
        spec = subject.read_spec(spec_path)
        self.binding_raised(
            spec_path, spec, ModuleNotFoundError("No module named 'markdown_it'")
        )
        out, done = Path(spec["prefix"] + ".out"), Path(spec["prefix"] + ".done")
        original_out, original_done = out.read_bytes(), done.read_bytes()
        self.assertTrue(
            original_out.endswith(
                b"\nModuleNotFoundError: No module named 'markdown_it'\nCODEX-FINAL-END\n"
            )
        )
        rebound = subject.rebind(spec_path)
        receipt = subject.completed(spec, rebound)
        self.assertEqual(
            (receipt["model"], receipt["effort"], receipt["wrapper_exit"]),
            ("gpt-6.2-sol", "low", 0),
        )
        final = rebound.split("CODEX-FINAL-BEGIN\n")[1].split("\nCODEX-FINAL-END")[0]
        original_final = original_out.decode().split("CODEX-FINAL-BEGIN\n")[1]
        self.assertEqual(
            final,
            original_final.split("\nCODEX-FINAL-END")[0].removesuffix(
                "\nModuleNotFoundError: No module named 'markdown_it'"
            ),
        )
        self.assertEqual(Path(str(out) + ".attempt1").read_bytes(), original_out)
        self.assertEqual(Path(str(done) + ".attempt1").read_bytes(), original_done)
        self.assertEqual((self.directory / "exec-count").read_text(), "1")

    def assert_rebind_refuses(self, error):
        spec_path = Path(self.prepare()["agents"][0]["workflow_executor"])
        spec = subject.read_spec(spec_path)
        self.binding_raised(spec_path, spec, error)
        out = Path(spec["prefix"] + ".out")
        published = out.read_bytes()
        # Eligible in every other field: only the final exception line differs.
        self.assertIn(b"CODEX-EXIT=0\n", published)
        self.assertIn(b"WRAPPER-EXIT=1\n", published)
        with self.assertRaisesRegex(ValueError, "DELEGATED_REBIND_REFUSED"):
            subject.rebind(spec_path)
        self.assertEqual(out.read_bytes(), published)
        self.assertFalse(Path(str(out) + ".attempt1").exists())

    def test_rebind_refuses_a_near_miss_import_error(self):
        # Negative control for v111 CR-01: a missing name is a code defect.
        self.assert_rebind_refuses(
            ImportError("cannot import name 'retain_writer_record'")
        )

    def test_rebind_refuses_another_exception_class(self):
        # Negative control for v111 CR-01: the class, not the message, admits.
        self.assert_rebind_refuses(KeyError("No module named 'markdown_it'"))

    def test_a_missing_binding_dependency_refuses_before_the_exec(self):
        # v111 CR-02: the binding's imports are read before the paid exec, so an
        # interpreter without them spends no executor run.
        spec_path = Path(self.prepare()["agents"][0]["workflow_executor"])
        spec = subject.read_spec(spec_path)
        shutil.copyfile(spec["brief_source"], spec["stdin"])
        Path(spec["prefix"] + ".started").write_text(f"{os.getpid()}\n")
        previous_cwd = Path.cwd()
        try:
            os.chdir(spec_path.parent)
            with (
                patch.dict(sys.modules, {"tools.codex_thread": None}),
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(subject.run(spec_path), 1)
        finally:
            os.chdir(previous_cwd)
        out = Path(spec["prefix"] + ".out").read_text()
        self.assertEqual(
            (out.splitlines()[0], (self.directory / "exec-count").exists()),
            ("CODEX-EXIT=NOT-LAUNCHED", False),
        )

    @unittest.skipUnless(shutil.which("node"), "Node runs the generated Workflow")
    def test_an_executor_that_changed_nothing_starts_no_later_stage(self):
        prepared = self.prepare()
        script = subject.render_workflow(
            guide=Path(fixtures.GUIDE_PATH),
            wave=1,
            agents=prepared["agents"][:1],
        )
        no_delivery = LAUNCHER_RETURN.replace(
            'CODEX-DELIVERY=["delivered.txt"]', "CODEX-DELIVERY=[]"
        )
        result, seen = self.node_run(
            script, no_delivery, launched_at=int(time.time() * 1000)
        )
        returned = json.loads(result.stdout.splitlines()[-2])
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertEqual(returned[0]["status"], "DELEGATED_NO_DELIVERY")
        self.assertEqual(len(returned[0]["results"]), 1)
        self.assertEqual(len(seen), 1)

    def test_the_wrapper_receipt_counts_the_executors_changed_paths(self):
        prepared = self.prepare()
        spec_path, spec, result = self.execute(prepared, FIXTURE_CREATE_DELIVERY="1")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        receipt = subject.completed(spec, result.stdout)
        self.assertEqual(
            receipt["delivery_paths"],
            ["docs/cycle-state/decisions.md", "executor-delivery.txt"],
        )

    def test_the_wrapper_survives_a_kill_of_its_launchers_process_group(self):
        prepared = self.prepare()
        spec_path = Path(prepared["agents"][0]["workflow_executor"])
        spec = subject.read_spec(spec_path)
        shutil.copyfile(spec["brief_source"], spec["stdin"])
        launcher_cwd = self.directory / "launcher-process-group"
        launcher_cwd.mkdir()
        helper = (
            "import os,signal,sys; from pathlib import Path; "
            "sys.path.insert(0,sys.argv[2]); "
            "from tools.workflow_codex import launch_wrapper; "
            "launch_wrapper(Path(sys.argv[1])); "
            "os.killpg(os.getpgrp(),signal.SIGTERM)"
        )
        killed = subprocess.run(
            [sys.executable, "-c", helper, str(spec_path), str(fixtures.ROOT)],
            cwd=launcher_cwd,
            capture_output=True,
            text=True,
            start_new_session=True,
            timeout=15,
        )
        self.assertEqual(killed.returncode, -signal.SIGTERM, killed.stderr)
        shutil.rmtree(launcher_cwd)
        published = self.wait_for_published_file(spec)
        self.assertEqual(subject.completed(spec, published)["wrapper_exit"], 0)

    def test_launch_leaves_the_reservation_to_its_wrapper(self):
        spec_path = Path(self.prepare()["agents"][0]["workflow_executor"])
        started = Path(subject.read_spec(spec_path)["prefix"] + ".started")

        class Wrapper:
            """A started wrapper that reserves as *owner*, or exits with *code*."""

            def __init__(self, owner, code, *_argv, **_options):
                self.pid, self.returncode = 4242, code
                if owner is not None:
                    started.write_text(f"{owner}\n")

            def poll(self):
                return self.returncode

        outcomes = []
        for owner, code in ((4242, None), (5151, None), (None, 2)):
            with patch.object(
                subject.subprocess, "Popen", functools.partial(Wrapper, owner, code)
            ):
                try:
                    outcomes.append(subject.launch_wrapper(spec_path))
                except ValueError as error:
                    outcomes.append(str(error).split(";")[0])
            outcomes.append(started.read_text() if started.exists() else None)
            started.unlink(missing_ok=True)
        self.assertEqual(
            outcomes,
            [
                True,
                "4242\n",
                False,
                "5151\n",
                "DELEGATED_EXECUTOR_STARTED: wrapper exited with 2 before reserving "
                "the run",
                None,
            ],
        )

    def test_the_wrapper_starts_from_a_relative_path(self):
        spec_path = Path(self.prepare()["agents"][0]["workflow_executor"])
        spec = subject.read_spec(spec_path)
        shutil.copyfile(spec["brief_source"], spec["stdin"])
        result = self.wrapper(
            spec_path,
            spec["interpreter"],
            script="tools/workflow_codex.sh",
            cwd=fixtures.ROOT,
        )
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertEqual(subject.completed(spec, result.stdout)["wrapper_exit"], 0)

    def test_resume_renders_launcher_only_or_later_stage_from_retained_run(self):
        prepared = self.prepare()
        agent = prepared["agents"][0]
        spec_path, spec, result = self.execute_agent(agent, FIXTURE_CREATE_DELIVERY="1")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        briefs = {s["brief"]: Path(s["brief"]).read_bytes() for s in agent["stages"]}

        def rendered(path):
            script = path.read_text()
            pipeline = json.loads(
                re.search(
                    r"const PIPELINES = (\[.*?\]);\nconst INITIAL_RETURNS",
                    script,
                    re.DOTALL,
                ).group(1)
            )
            returns = re.search(r"^const INITIAL_RETURNS = (.*);$", script, re.M)
            return pipeline[0], json.loads(returns.group(1))

        launcher_path = subject.resume_workflow(
            spec_path,
            through_role="launcher",
            catalogue=self.claude_catalogue,
        )
        pipeline, returns = rendered(launcher_path)
        self.assertEqual(
            ([stage["prompt"] for stage in pipeline], returns),
            ([agent["stages"][0]["prompt"]], [None]),
        )
        later_path = subject.resume_workflow(
            spec_path,
            from_role="integrator",
            catalogue=self.claude_catalogue,
        )
        pipeline, returns = rendered(later_path)
        self.assertEqual(
            ([stage["role"] for stage in pipeline], returns),
            (["integrator", "fix"], [subject._published(spec["prefix"])]),
        )
        self.assertEqual(
            [stage["prompt"] for stage in pipeline],
            [stage["prompt"] for stage in agent["stages"][1:]],
        )
        self.assertEqual(
            (launcher_path.name, later_path.name),
            (
                "codex-A.resume-launcher-through-launcher.workflow.js",
                "codex-A.resume-integrator-through-fix.workflow.js",
            ),
        )
        self.assertEqual({path: Path(path).read_bytes() for path in briefs}, briefs)

    def test_resume_refuses_a_changed_stage_route_and_rewrites_no_brief(self):
        prepared = self.prepare()
        agent = prepared["agents"][0]
        spec_path, _, result = self.execute_agent(agent, FIXTURE_CREATE_DELIVERY="1")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        briefs = {s["brief"]: Path(s["brief"]).read_bytes() for s in agent["stages"]}
        newer = write_cache(
            self.directory / "newer-catalogue.json",
            extra={"claude-sonnet-5-7": ["low", "medium", "high", "xhigh", "max"]},
        )
        with self.assertRaises(ValueError) as refused:
            subject.resume_workflow(spec_path, from_role="fix", catalogue=newer)
        self.assertEqual(
            str(refused.exception),
            "DELEGATED_RESUME_ROUTE: the fix stage no longer renders its retained "
            "claude-sonnet-5-6 high brief (now claude-sonnet-5-7 high); prepare a "
            "successor run",
        )
        self.assertEqual({path: Path(path).read_bytes() for path in briefs}, briefs)
        self.assertEqual(
            list(Path(prepared["run_dir"]).glob("*.resume-*.workflow.js")), []
        )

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
        self.assertEqual(result.stdout.splitlines()[1], "CODEX-EXIT=7")
        with self.assertRaisesRegex(
            ValueError, "DELEGATED_EXECUTOR_FAILED: CODEX-EXIT=7"
        ):
            subject.completed(spec, result.stdout)

    def test_wrapper_refuses_native_pair_drift_despite_successful_exit(self):
        prepared = self.prepare()
        with patch.dict(os.environ, {"FIXTURE_RECORDED_MODEL": "gpt-6.1-sol"}):
            _, spec, result = self.execute(prepared)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.splitlines()[1], "CODEX-EXIT=0")
        self.assertEqual("DELEGATED_RETURN_ROUTE" in result.stdout, True)
        with self.assertRaisesRegex(ValueError, "DELEGATED_EXECUTOR_FAILED"):
            subject.completed(spec, result.stdout)

    def test_close_requires_per_card_remeasurement_and_attributed_commits(self):
        prepared = self.prepare()
        spec_path, spec, result = self.execute(prepared, FIXTURE_CREATE_DELIVERY="1")
        self.assertEqual(result.returncode, 0, result.stderr)
        Path(spec["prefix"] + ".launcher-return.txt").write_text(result.stdout)
        self.assertEqual(subject.collect(spec_path)["model"], "gpt-6.2-sol")
        launch = {"agents": prepared["agents"][:1]}
        refused = subject.close_receipts(launch)
        self.assertIn("DELEGATED_REMEASUREMENT_REQUIRED", refused.refusals[0]["reason"])
        worktree = Path(spec["worktree"])
        commit = self.card_commit(spec, "IMPL-1")
        table_path = Path(spec["prefix"] + ".integration.md")

        def table(sha, measured_at=None):
            return self.integration_table("IMPL-1", sha, measured_at)

        table_path.write_text(table(commit))
        refused = subject.close_receipts(launch)
        self.assertIn("DELEGATED_COMMIT_ATTRIBUTION", refused.refusals[0]["reason"])
        fixtures.git(
            worktree,
            "commit",
            "--amend",
            "-qm",
            "integrate IMPL-1 [IMPL-1]\n\n"
            "Executed-by: codex gpt-6.2-sol low (delegated)\n"
            "Executed-by: codex gpt-6.2-sol low (delegated)",
        )
        commit = fixtures.git(worktree, "rev-parse", "HEAD")
        table_path.write_text(table(commit))
        refused = subject.close_receipts(launch)
        self.assertIn("DELEGATED_COMMIT_ATTRIBUTION", refused.refusals[0]["reason"])
        fixtures.git(
            worktree,
            "commit",
            "--amend",
            "-qm",
            "integrate IMPL-1 [IMPL-1]\n\nExecuted-by: codex gpt-6.2-sol low (delegated)",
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
            ("claude-haiku-5-5", "gpt-6.2-sol", "low", 0),
        )
        self.assertEqual(receipt["remeasurement_table"], table(commit))
        # The Commit cell is display only (v6 CR-02): naming base there changes
        # nothing, because attribution is read from the commit's own subject.
        table_path.write_text(table(self.base, commit))
        self.assertEqual(subject.close_receipts(launch).refusals, [])

    def test_delegated_close_admits_an_environment_prefixed_corpus_row(self):
        # A base holding the corpus module, whose executor delivery touches tests/.
        (self.root / "tests").mkdir(exist_ok=True)
        (self.root / "tests/test_lightweight_contract.py").write_text("")
        fixtures.git(self.root, "add", "-A")
        fixtures.git(self.root, "commit", "-qm", "corpus module")
        self.base = fixtures.git(self.root, "rev-parse", "HEAD")
        prepared = self.prepare()
        spec_path, spec, result = self.execute(
            prepared, FIXTURE_CREATE_DELIVERY="1", FIXTURE_TOUCH_CORPUS="1"
        )
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        Path(spec["prefix"] + ".launcher-return.txt").write_text(result.stdout)
        worktree = Path(spec["worktree"])
        fixtures.git(worktree, "add", "tests/test_lightweight_contract.py")

        commit = self.card_commit(
            spec,
            "IMPL-1",
            trailer=(
                f"Executed-by: codex {spec['model']} {spec['effort']} (delegated)"
            ),
        )
        table_path = Path(spec["prefix"] + ".integration.md")

        def write_corpus_row(command, *, record=True):
            table_path.write_text(
                self.integration_table(
                    "IMPL-1",
                    commit,
                    extra_rows=[
                        f"| IMPL-1 | test | `{command}` (fix stage: remeasured) "
                        f"| 0 | PASS | {commit} | {commit} |"
                    ],
                )
            )
            if record:
                integrity.record_corpus_check(
                    spec,
                    command=shlex.split(command),
                    commit=commit,
                )
            else:
                integrity.corpus_ledger_path(spec).unlink(missing_ok=True)

        write_corpus_row(
            "env TMPDIR=/private/tmp python3 -m unittest "
            "tests.test_lightweight_contract"
        )
        admitted = subject.close_receipts({"agents": prepared["agents"][:1]})
        self.assertEqual((len(admitted), admitted.refusals), (1, []))

        write_corpus_row(
            "env TMPDIR=/private/tmp python3 -m unittest "
            "tests.test_lightweight_contract",
            record=False,
        )
        table_only = subject.close_receipts({"agents": prepared["agents"][:1]})
        self.assertEqual(len(table_only), 0)
        self.assertIn("writer_checks.py ledger", table_only.refusals[0]["reason"])

        for command in (
            "python3 -m unittest "
            "tests.test_lightweight_contract.AllowlistContractTests",
            "env LIFECYCLE_GATE_SCOPE=staged-artifact python3 -m unittest "
            "tests.test_lightweight_contract",
        ):
            with self.subTest(command=command):
                write_corpus_row(command)
                refused = subject.close_receipts({"agents": prepared["agents"][:1]})
                self.assertEqual(len(refused), 0)
                self.assertIn(
                    "DELEGATED_REMEASUREMENT_REQUIRED",
                    refused.refusals[0]["reason"],
                )

    def test_a_fix_stage_commit_is_attributed_to_its_claude_stage_not_the_executor(
        self,
    ):
        prepared = self.prepare()
        agent = prepared["agents"][0]
        _, spec, result = self.execute_agent(agent, FIXTURE_CREATE_DELIVERY="1")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        fix = next(stage for stage in agent["stages"] if stage["role"] == "fix")
        trailer = f"Fixed-by: {fix['model']} {fix['effort']} (delegated fix stage)"
        never_both = "instead of the executor's `Executed-by:` line, never both."
        brief = Path(fix["brief"]).read_text()
        self.assertEqual(brief.count(f"`{trailer}` {never_both}"), 1)
        delivered = self.card_commit(spec, "IMPL-1", EXECUTED_BY)
        repaired = self.card_commit(spec, "IMPL-1-repair", trailer, cards=("IMPL-1",))
        table_path = Path(spec["prefix"] + ".integration.md")

        def table(repair):
            return self.integration_table(
                "IMPL-1",
                delivered,
                extra_rows=[
                    f"| IMPL-1 | test | python3 -m unittest | 0 | PASS | {repair} | {repair} |"
                ],
            )

        table_path.write_text(table(repaired))
        closed = subject.close_receipts({"agents": [agent]})
        close_path = subject.write_close_record(Path(prepared["run_dir"]), closed)
        self.assertEqual(
            json.loads(close_path.read_text())["delegated_execution"][0]["commits"],
            [
                {"commit": delivered, "card": "IMPL-1", "attribution": EXECUTED_BY},
                {"commit": repaired, "card": "IMPL-1", "attribution": trailer},
            ],
        )
        # One commit carrying both lines is refused.
        fixtures.git(
            Path(spec["worktree"]),
            "commit",
            "--amend",
            "-qm",
            f"repair IMPL-1 [IMPL-1]\n\n{trailer}\n{EXECUTED_BY}",
        )
        amended = fixtures.git(Path(spec["worktree"]), "rev-parse", "HEAD")
        table_path.write_text(table(amended))
        refused = subject.close_receipts({"agents": [agent]})
        self.assertEqual(
            refused.refusals[0]["reason"],
            f"DELEGATED_COMMIT_ATTRIBUTION: commit {amended} needs exactly one "
            "executor or generated stage attribution",
        )

    def test_close_refuses_a_kept_stage_record_off_its_declared_pair(self):
        # OP-35: close copied the launcher's model from the plan and read no stage
        # transcript, so a stage that ran at another model or effort closed.
        from tests.test_tier_honouring import native_records
        from tools.delegated_routing import stage_record

        prepared = self.prepare()
        agent = prepared["agents"][0]
        _, spec, result = self.execute_agent(agent, FIXTURE_CREATE_DELIVERY="1")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        delivered = self.card_commit(spec, "IMPL-1", EXECUTED_BY)
        Path(spec["prefix"] + ".integration.md").write_text(
            self.integration_table("IMPL-1", delivered)
        )
        launch = {
            "agents": [agent],
            "executor_context": {"orchestrator_runtime": "claude"},
        }
        stage = next(s for s in agent["stages"] if s["role"] == "integrator")
        record = stage_record(Path(agent["record"]), "integrator")
        record.parent.mkdir(parents=True, exist_ok=True)

        def closed(model, effort, **inputs):
            record.write_text(
                "".join(
                    json.dumps(row) + "\n"
                    for row in native_records(model=model, effort=effort)
                )
            )
            receipts = subject.close_receipts({**launch, **inputs})
            return (
                [row["workstream"] for row in receipts],
                [row["reason"] for row in receipts.refusals],
            )

        self.assertEqual(closed(stage["model"], stage["effort"]), (["Agent 1"], []))
        for model, effort in (
            (stage["model"], "max"),
            ("claude-opus-5-6", stage["effort"]),
        ):
            with self.subTest(model=model, effort=effort):
                self.assertEqual(
                    closed(model, effort),
                    (
                        [],
                        [
                            f"STAGE_PAIR_MISMATCH: integrator stage record {record.name} "
                            f"declared model={stage['model']} effort={stage['effort']}, "
                            f"recorded model={model} effort={effort}; the launch input's "
                            "session_effort_override=none does not explain it"
                        ],
                    ),
                )
        # The launch input's own override explains the uplift, never another model.
        self.assertEqual(
            closed(stage["model"], "max", session_effort_override="max"),
            (["Agent 1"], []),
        )
        self.assertEqual(
            closed("claude-opus-5-6", "max", session_effort_override="max")[0], []
        )
        # A kept record no orchestrator runtime names the format of is refused.
        self.assertEqual(
            closed(stage["model"], stage["effort"], executor_context={}),
            (
                [],
                [
                    f"STAGE_RECORD_UNREADABLE: {record.name}: no orchestrator runtime "
                    "names its format"
                ],
            ),
        )

    def test_close_audits_every_commit_including_one_named_only_as_measured_at(self):
        prepared = self.prepare()
        agent = prepared["agents"][0]
        _, spec, result = self.execute_agent(agent, FIXTURE_CREATE_DELIVERY="1")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        delivered = self.card_commit(spec, "IMPL-1", EXECUTED_BY)
        fixup = self.card_commit(spec, "fixup")
        table_path = Path(spec["prefix"] + ".integration.md")
        table_path.write_text(self.integration_table("IMPL-1", delivered, fixup))
        refused = subject.close_receipts({"agents": [agent]})
        self.assertEqual(
            refused.refusals[0]["reason"],
            f"DELEGATED_COMMIT_ATTRIBUTION: commit {fixup} needs exactly one "
            "executor or generated stage attribution",
        )
        integrator = next(s for s in agent["stages"] if s["role"] == "integrator")
        trailer = (
            f"Fixed-by: {integrator['model']} {integrator['effort']} "
            "(delegated integrator stage)"
        )
        fixtures.git(
            Path(spec["worktree"]), "commit", "--amend", "-qm", f"fixup\n\n{trailer}"
        )
        amended = fixtures.git(Path(spec["worktree"]), "rev-parse", "HEAD")
        table_path.write_text(self.integration_table("IMPL-1", delivered, amended))
        (closed,) = subject.close_receipts({"agents": [agent]})
        self.assertEqual(
            closed["commits"],
            [
                {"commit": delivered, "card": "IMPL-1", "attribution": EXECUTED_BY},
                {"commit": amended, "card": None, "attribution": trailer},
            ],
        )

    def test_a_no_delivery_run_closes_with_its_named_result_and_no_saved_return(self):
        prepared = self.prepare()
        agent = prepared["agents"][0]
        spec_path = Path(agent["workflow_executor"])
        spec = subject.read_spec(spec_path)
        shutil.copyfile(spec["brief_source"], spec["stdin"])
        result = self.wrapper(spec_path, spec["interpreter"])
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        # The pipeline ends at its launcher, so no stage saved the launcher return.
        refused = subject.close_receipts({"agents": [agent]})
        self.assertEqual(
            refused.refusals,
            [
                {
                    "workstream": "Agent 1",
                    "cards": ["IMPL-1"],
                    "reason": "DELEGATED_NO_DELIVERY: executor delivered no changed "
                    "or untracked paths",
                }
            ],
        )

    def test_close_separates_a_shared_measured_at_head_from_each_cards_own_commit(self):
        prepared = self.prepare()
        agent = prepared["agents"][0]
        spec_path, spec, result = self.execute_agent(agent, FIXTURE_CREATE_DELIVERY="1")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.declare_cards(spec_path, spec, ["IMPL-1", "IMPL-2"])
        trailer = "Executed-by: codex gpt-6.2-sol low (delegated)"
        first = self.card_commit(spec, "IMPL-1", trailer)
        second = self.card_commit(spec, "IMPL-2", trailer)
        rows = []
        for card, commit in (("IMPL-1", first), ("IMPL-2", second)):
            rows.extend(
                [
                    f"| {card} | test | test | 0 | PASS | {commit} | {second} |",
                    f"| {card} | reading | reading | 0 | PASS | {commit} | {second} |",
                ]
            )
        table = (
            "| Card | Kind | Command / reading | Exit | Observed | Commit | Measured at |\n"
            "|---|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n"
        )
        Path(spec["prefix"] + ".integration.md").write_text(table)
        receipt = subject.close_receipts({"agents": [agent]})[0]
        self.assertEqual(
            {item["card"] for item in receipt["commits"]}, {"IMPL-1", "IMPL-2"}
        )
        self.assertEqual(
            {line.split("|")[-2].strip() for line in table.splitlines()[2:]},
            {second},
        )

    def test_close_reads_a_zero_padded_integration_row_as_its_plan_card(self):
        prepared = self.prepare()
        agent = prepared["agents"][0]
        _, spec, result = self.execute_agent(agent, FIXTURE_CREATE_DELIVERY="1")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        commit = self.card_commit(
            spec, "IMPL-1", "Executed-by: codex gpt-6.2-sol low (delegated)"
        )
        Path(spec["prefix"] + ".integration.md").write_text(
            self.integration_table("IMPL-01", commit)
        )
        receipt = subject.close_receipts({"agents": [agent]})[0]
        self.assertEqual(receipt["commits"][0]["card"], "IMPL-1")

    def test_close_ignores_a_card_range_row_when_matching_padded_ids(self):
        prepared = self.prepare()
        agent = prepared["agents"][0]
        _, spec, result = self.execute_agent(agent, FIXTURE_CREATE_DELIVERY="1")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        commit = self.card_commit(
            spec, "IMPL-1", "Executed-by: codex gpt-6.2-sol low (delegated)"
        )
        rows = [
            f"| IMPL-01 | test | test | 0 | PASS | {commit} | {commit} |",
            f"| IMPL-01 | reading | reading | 0 | PASS | {commit} | {commit} |",
            "| IMPL-01..07 | test | range data | 0 | PASS | invalid | invalid |",
        ]
        Path(spec["prefix"] + ".integration.md").write_text(
            "| Card | Kind | Command / reading | Exit | Observed | Commit | Measured at |\n"
            "|---|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n"
        )
        receipt = subject.close_receipts({"agents": [agent]})[0]
        self.assertEqual(receipt["commits"][0]["card"], "IMPL-1")

    def test_close_receipts_name_the_refused_workstream(self):
        prepared = self.prepare()
        for agent in prepared["agents"]:
            _, _, result = self.execute_agent(agent, FIXTURE_CREATE_DELIVERY="1")
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        absent = "DELEGATED_REMEASUREMENT_REQUIRED: integrator table is absent"
        refusals = [
            {"workstream": f"Agent {n}", "cards": [f"IMPL-{n}"], "reason": absent}
            for n in (1, 2)
        ]
        refused = subject.close_receipts({"agents": prepared["agents"]})
        self.assertEqual((list(refused), refused.refusals), ([], refusals))
        # A wave close that admits no workstream stops before its first step,
        # even when the operator names the refused workstreams' writers.
        record = self.records_root / "run-1" / subject.CLOSE_RECORD
        with (
            patch.object(wave_driver, "_run", return_value=(0, "patched")) as step,
            self.assertRaises(ValueError) as raised,
        ):
            wave_driver.close(
                root=self.root,
                records_root=self.records_root,
                run_id="run-1",
                wave=1,
                inputs=wave_driver.CloseInputs(
                    writers=tuple(f"Agent {n}={self.base}" for n in (1, 2))
                ),
            )
        step.assert_not_called()
        self.assertEqual(
            str(raised.exception),
            "DELEGATED_CLOSE_REFUSED: no delegated workstream was admitted; "
            f"Agent 1 (IMPL-1): {absent}; Agent 2 (IMPL-2): {absent}; "
            f"{record} records each refusal",
        )
        self.assertEqual(
            json.loads(record.read_text())["partial_result"],
            {"status": "refused", "admitted_workstreams": [], "refusals": refusals},
        )

    def test_one_refused_workstream_keeps_its_siblings_receipts(self):
        prepared = self.prepare()
        for index, agent in enumerate(prepared["agents"]):
            _, spec, result = self.execute_agent(agent, FIXTURE_CREATE_DELIVERY="1")
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            if index == 0:
                card = agent["cards"][0]
                commit = self.card_commit(
                    spec,
                    card,
                    "Executed-by: codex gpt-6.2-sol low (delegated)",
                )
                Path(spec["prefix"] + ".integration.md").write_text(
                    self.integration_table(card, commit)
                )
        closed = subject.close_receipts({"agents": prepared["agents"]})
        self.assertEqual([row["workstream"] for row in closed], ["Agent 1"])
        self.assertEqual(
            closed.refusals,
            [
                {
                    "workstream": "Agent 2",
                    "cards": ["IMPL-2"],
                    "reason": "DELEGATED_REMEASUREMENT_REQUIRED: integrator table is absent",
                }
            ],
        )
        close_path = subject.write_close_record(Path(prepared["run_dir"]), closed)
        record = json.loads(close_path.read_text())
        self.assertEqual(record["partial_result"]["status"], "partial")
        self.assertEqual(record["partial_result"]["refusals"], closed.refusals)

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
                executor_choice=EXECUTOR_ACT,
                cycle_invocation=CYCLE_A,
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
        register = self.register
        register.write_text(register.read_text().replace("economy+standard", "all"))
        fixtures.git(self.root, "add", "docs/cycle-state/decisions.md")
        fixtures.git(self.root, "commit", "-qm", "all-tier cycle scope")
        self.base = fixtures.git(self.root, "rev-parse", "HEAD")
        first = self.prepare(run_id="first")
        # The second wave starts at the first wave's reservation commit.
        self.base = json.loads(Path(first["launch_input"]).read_text())["base"]
        second = self.prepare(run_id="second", wave=2)
        self.assertEqual(
            [
                (stage["model"], stage["effort"])
                for stage in second["agents"][0]["stages"]
            ],
            [("claude-haiku-5-5", "medium"), *([("claude-opus-5-6", "high")] * 2)],
        )
        with self.assertRaisesRegex(ValueError, "EXECUTOR_INVOCATION_MISMATCH"):
            self.prepare(run_id="foreign", invocation=CYCLE_B)
        self.assertFalse((self.records_root / "foreign").exists())

    @unittest.skipUnless(shutil.which("node"), "Node runs the generated Workflow")
    def test_workflow_refuses_early_return_and_keeps_all_stages_tracked(self):
        prepared = self.prepare()
        script = Path(prepared["launch_script"]).read_text()
        # Execute the generated program; no production assertion is mocked away.
        for early in (True, False):
            response = "I will now wait" if early else LAUNCHER_RETURN
            result, seen = self.node_run(
                script, response, launched_at=int(time.time() * 1000)
            )
            if early:
                self.assertEqual(result.returncode, 1)
                self.assertEqual(
                    result.stdout.splitlines()[0],
                    "DELEGATED_RETURN_INCOMPLETE: launcher reattach bound exhausted without CODEX-EXIT",
                )
                self.assertEqual(len(seen), 2 * subject.LAUNCHER_REATTACH_ATTEMPTS)
            else:
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(len(seen), 4)
                self.assertEqual(
                    {s["model"] for s in seen},
                    {"claude-haiku-5-5", "claude-sonnet-5-6"},
                )

    @unittest.skipUnless(shutil.which("node"), "Node runs the generated Workflow")
    def test_an_early_launcher_return_reattaches_the_waiter_instead_of_ending_the_pipeline(
        self,
    ):
        prepared = self.prepare()
        script = subject.render_workflow(
            guide=Path(fixtures.GUIDE_PATH),
            wave=1,
            agents=prepared["agents"][:1],
        )
        result, seen = self.node_run(
            script,
            [
                "I will keep waiting",
                LAUNCHER_RETURN,
                "integrated\nREMEASUREMENT=FAIL",
                "fixed",
            ],
            launched_at=int(time.time() * 1000),
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(len(seen), 4)
        self.assertEqual(
            [item["label"].split(":", 1)[0] for item in seen],
            ["impl", "impl", "integrator", "fix"],
        )

    @unittest.skipUnless(shutil.which("node"), "Node runs the generated Workflow")
    def test_a_reattached_launcher_leaves_one_retainable_launcher_transcript(self):
        prepared = self.prepare()
        workflow = self.directory / "workflow"
        workflow.mkdir()
        tasks = []
        for index, agent in enumerate(prepared["agents"]):
            script = subject.render_workflow(
                guide=Path(fixtures.GUIDE_PATH), wave=1, agents=[agent]
            )
            early = ["I will keep waiting"] if index == 0 else []
            result, _ = self.node_run(
                script,
                [
                    *early,
                    LAUNCHER_RETURN,
                    "integrated\nREMEASUREMENT=FAIL",
                    "fixed",
                ],
                launched_at=int(time.time() * 1000),
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            # Each prompt exactly as the generated pipeline handed it to agent().
            tasks.extend(json.loads(result.stdout.splitlines()[-3]))
        events = []
        stage_briefs = [
            stage for agent in prepared["agents"] for stage in agent["stages"]
        ]
        for index, task in enumerate(tasks):
            identity = f"stage-{index}"
            source = workflow / f"agent-{identity}.jsonl"
            rows = [
                {
                    "type": "user",
                    "message": {"content": fixtures.harness_task(task)},
                }
            ]
            launcher_stage = next(
                (
                    stage
                    for stage in stage_briefs
                    if stage["role"] == "launcher"
                    and wave_driver._launch_attempt(task, stage["prompt"]) == 1
                ),
                None,
            )
            if launcher_stage is not None:
                for line in (
                    Path(launcher_stage["brief"])
                    .read_text(encoding="utf-8")
                    .splitlines()
                ):
                    try:
                        argv = shlex.split(line.strip())
                    except ValueError:
                        continue
                    if (
                        len(argv) >= 5
                        and Path(argv[-4]).name == "workflow_codex.py"
                        and argv[-3] == "launch"
                        and argv[-2] == "--spec"
                    ):
                        tool_id = f"launch-{identity}"
                        rows.extend(
                            [
                                {
                                    "type": "assistant",
                                    "message": {
                                        "content": [
                                            {
                                                "type": "tool_use",
                                                "name": "Bash",
                                                "id": tool_id,
                                                "input": {"command": line.strip()},
                                            }
                                        ],
                                        "stop_reason": "tool_use",
                                    },
                                },
                                {
                                    "type": "user",
                                    "message": {
                                        "content": [
                                            {
                                                "type": "tool_result",
                                                "tool_use_id": tool_id,
                                                "content": "wrapper started\n",
                                                "is_error": False,
                                            }
                                        ]
                                    },
                                },
                            ]
                        )
                        break
            launcher_task = any(
                stage["role"] == "launcher"
                and wave_driver._launch_attempt(task, stage["prompt"]) is not None
                for stage in stage_briefs
            )
            rows.append(
                {
                    "type": "assistant",
                    "message": {
                        "content": [
                            {
                                "type": "text",
                                "text": LAUNCHER_RETURN
                                if launcher_task
                                else "returned",
                            }
                        ],
                        "stop_reason": "end_turn",
                    },
                }
            )
            source.write_text("".join(json.dumps(row) + "\n" for row in rows))
            source.with_suffix(".meta.json").write_text("{}")
            events.append(json.dumps({"type": "result", "agentId": identity}))
        (workflow / "journal.jsonl").write_text("\n".join(events) + "\n")
        retained = wave_driver.retain_workflow_records(
            Path(prepared["run_dir"]), workflow
        )["retained"]
        # Agent 1's first launcher ran `launch`; its reattach is no second binding.
        self.assertEqual(
            [(row["owner"], Path(row["source"]).name) for row in retained],
            [
                ("Agent 1/launcher", "agent-stage-0.jsonl"),
                ("Agent 1/launcher attempt 2", "agent-stage-1.jsonl"),
                ("Agent 1/integrator", "agent-stage-2.jsonl"),
                ("Agent 1/fix", "agent-stage-3.jsonl"),
                ("Agent 2/launcher", "agent-stage-4.jsonl"),
                ("Agent 2/integrator", "agent-stage-5.jsonl"),
                ("Agent 2/fix", "agent-stage-6.jsonl"),
            ],
        )

    @unittest.skipUnless(shutil.which("node"), "Node runs the generated Workflow")
    def test_a_long_executor_run_keeps_its_later_stages(self):
        prepared = self.prepare()
        script = Path(prepared["launch_script"]).read_text()
        expires = min(
            claude_models.expires_at(stage["model_evidence"])
            for agent in prepared["agents"]
            for stage in agent["stages"]
        )
        # Each executor returns 45 minutes after the evidence window closed.
        result, seen = self.node_run(
            script,
            LAUNCHER_RETURN,
            launched_at=expires - 1000,
            advance_to=expires + 45 * 60 * 1000,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(
            sorted(options["label"].split(":", 1)[0] for options in seen),
            sorted(["impl", "integrator"] * 2),
        )
        # Checked once per pipeline, at launch: a stale launch starts no stage.
        result, seen = self.node_run(script, LAUNCHER_RETURN, launched_at=expires)
        self.assertEqual(
            (result.returncode, result.stdout.splitlines()[0], seen),
            (1, "CLAUDE_MODEL_EVIDENCE_STALE: prepare before launch", []),
        )

    def test_no_generated_launch_script_reads_a_clock_or_random_source(self):
        delegated = Path(self.prepare()["launch_script"]).read_text()
        native = wave_driver.render_launch_script(
            guide=Path(fixtures.GUIDE_PATH),
            wave=1,
            agents=[
                {
                    "label": "Agent 1",
                    "brief": "brief.md",
                    "prompt": "read brief.md",
                    "model": "claude-haiku-5-5",
                    "effort": "low",
                    "model_evidence": claude_models.capture(self.claude_catalogue),
                }
            ],
        )
        refused = ("Date.now(", "Math.random(", "new Date(")
        for name, script in (("delegated", delegated), ("native", native)):
            with self.subTest(script=name):
                self.assertEqual([call for call in refused if call in script], [])
                if shutil.which("node") is None:
                    continue
                result, seen = self.node_run(script, LAUNCHER_RETURN, launched_at=None)
                self.assertEqual(
                    (result.returncode, result.stdout.splitlines()[0], seen),
                    (
                        1,
                        "WORKFLOW_LAUNCH_INSTANT_REQUIRED: pass args.launchedAt in "
                        "epoch milliseconds",
                        [],
                    ),
                )

    def test_codex_wave_refuses_an_undeclared_host_inside_claude_code(self):
        arguments = {
            "root": self.root,
            "guide": self.root / fixtures.GUIDE_PATH,
            "wave": 1,
            "base": self.base,
            "records": self.records_root,
            "worktrees": self.directory,
        }
        refusal = (
            "CLAUDE_WORKFLOW_REQUIRED: delegate through wave_driver.py prepare and its "
            "tracked Workflow launcher"
        )
        with patch.dict(os.environ, {"CLAUDECODE": "1"}):
            with self.assertRaises(codex_wave.CodexWaveError) as raised:
                codex_wave.execute_wave(**arguments)
            self.assertEqual(str(raised.exception), refusal)
            err = io.StringIO()
            with redirect_stdout(io.StringIO()), redirect_stderr(err):
                code = codex_wave.main(
                    [
                        "--root",
                        str(self.root),
                        "--guide",
                        fixtures.GUIDE_PATH,
                        "--wave",
                        "1",
                        "--base",
                        self.base,
                        "--records",
                        str(self.records_root),
                        "--worktrees",
                        str(self.directory),
                        "--prompt-file",
                        str(self.directory / "agent-1.prompt"),
                        "--prompt-file",
                        str(self.directory / "agent-2.prompt"),
                    ]
                )
            self.assertEqual(
                (code, err.getvalue()), (1, f"codex wave blocked: {refusal}\n")
            )
        # Outside Claude Code the same undeclared call passes the host check.
        past = RuntimeError("past the host check")
        with (
            patch.dict(os.environ),
            patch.object(codex_wave, "parse_skip_declarations", side_effect=past),
        ):
            os.environ.pop("CLAUDECODE", None)
            with self.assertRaises(RuntimeError) as raised_past:
                codex_wave.execute_wave(**arguments)
        self.assertIs(raised_past.exception, past)

    def started_specs(self):
        """Each delegated agent's executor input, its brief copied as the launcher does."""
        specs = []
        for agent in self.prepare()["agents"]:
            spec_path = Path(agent["workflow_executor"])
            spec = subject.read_spec(spec_path)
            shutil.copyfile(spec["brief_source"], spec["stdin"])
            specs.append((spec_path, spec))
        return specs

    def published(self, spec_path):
        """The `.out` the wrapper published, after checking `.done` binds it."""
        prefix = subject.completion_prefix(spec_path)
        out = Path(prefix + ".out").read_text()
        digest = hashlib.sha256(out.encode()).hexdigest()
        self.assertEqual(Path(prefix + ".done").read_text(), digest + "\n")
        return out

    @staticmethod
    def failed_receipt(exit_code, final):
        return (
            f"CODEX-EXIT={exit_code}\nCODEX-MODEL=unavailable\n"
            "CODEX-EFFORT=unavailable\nCODEX-SANDBOX=workspace-write\n"
            "CODEX-USAGE=unavailable\nCODEX-DELIVERY=[]\nWRAPPER-EXIT=1\n"
            f"CODEX-FINAL-BEGIN\n\n{final}\nCODEX-FINAL-END\n"
        )

    @staticmethod
    def integration_table(card, commit, measured_at=None, *, extra_rows=()):
        measured_at = measured_at or commit
        rows = [
            f"| {card} | test | python3 -m unittest | 0 | PASS | {commit} | {measured_at} |",
            f"| {card} | reading | focused reading | 0 | PASS | {commit} | {measured_at} |",
            *extra_rows,
        ]
        return (
            "| Card | Kind | Command / reading | Exit | Observed | Commit | Measured at |\n"
            "|---|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n"
        )

    @staticmethod
    def declare_cards(spec_path, spec, cards):
        """Declare *cards* and give the retained executor return a status for each."""
        spec["cards"] = list(cards)
        Path(spec_path).write_text(json.dumps(spec))
        out, done = Path(spec["prefix"] + ".out"), Path(spec["prefix"] + ".done")
        text = re.sub(r"^IMPL-\d+: OK\n", "", out.read_text(), flags=re.MULTILINE)
        text = text.replace(
            "Terminal state:",
            "".join(f"{card}: OK\n" for card in cards) + "Terminal state:",
        )
        out.write_text(text)
        done.write_text(hashlib.sha256(text.encode()).hexdigest() + "\n")
        Path(spec["prefix"] + ".launcher-return.txt").write_text(
            subject._published(spec["prefix"])
        )

    def card_commit(self, spec, card, trailer=None, *, cards=None):
        """Commit *card*'s bytes; the subject ends with its card list, as close reads it.

        *cards* defaults to *card* itself when that is a card id, else to no list.
        """
        worktree = Path(spec["worktree"])
        path = f"card-{card.lower()}.txt"
        (worktree / path).write_text(f"{card} delivery\n")
        fixtures.git(worktree, "add", path)
        if cards is None:
            cards = (card,) if re.fullmatch(r"IMPL-\d+", card) else ()
        message = f"integrate {card}" + (f" [{', '.join(cards)}]" if cards else "")
        if trailer:
            message += f"\n\n{trailer}"
        fixtures.git(worktree, "commit", "-qm", message)
        return fixtures.git(worktree, "rev-parse", "HEAD")

    def test_the_wrapper_publishes_done_after_any_failure(self):
        (unexpected, spec), (minimal, minimal_spec) = self.started_specs()
        # An exception type outside every named catch still publishes its receipt.
        with patch.dict(os.environ, {"FIXTURE_EXTRA_EVENT": "[]"}):
            result = self.wrapper(unexpected, spec["interpreter"])
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(
            self.published(unexpected),
            self.failed_receipt(
                0, "AttributeError: 'list' object has no attribute 'get'"
            ),
        )
        self.assertEqual(self.wait(unexpected).stdout, result.stdout)
        # A minimal PATH cannot choose the interpreter: the recorded one starts.
        result = self.wrapper(
            minimal, minimal_spec["interpreter"], PATH="/usr/bin:/bin"
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.published(minimal)
        self.assertEqual(subject.completed(minimal_spec, result.stdout)["exit"], 0)

    def test_a_refused_spec_still_publishes_its_receipt(self):
        (spec_path, spec), _ = self.started_specs()
        tampered = json.loads(spec_path.read_text())
        tampered["argv"][tampered["argv"].index("workspace-write")] = (
            "danger-full-access"
        )
        spec_path.write_text(json.dumps(tampered))
        result = self.wrapper(spec_path, spec["interpreter"])
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(
            self.published(spec_path),
            self.failed_receipt(
                "NOT-LAUNCHED",
                "ValueError: DELEGATED_EXECUTOR_INPUT: argv or generated brief changed",
            ),
        )
        self.assertFalse((self.directory / "executed-argv.json").exists())
        self.assertEqual(self.wait(spec_path).stdout, result.stdout)

    def test_wait_ends_with_a_terminal_receipt_when_the_wrapper_died(self):
        spec_path = Path(self.prepare()["agents"][0]["workflow_executor"])
        spec = subject.read_spec(spec_path)
        prefix = spec["prefix"]

        def terminal(reason):
            return (
                "CODEX-EXIT=NOT-COMPLETED\nWRAPPER-EXIT=NOT-COMPLETED\n"
                f"CODEX-FINAL-BEGIN\n{reason}; read {prefix}.wrapper.log\n"
                "CODEX-FINAL-END\n"
            )

        # Not launched yet, then launched but still inside the start grace.
        self.assertEqual((self.wait(spec_path).returncode), 75)
        shutil.copyfile(spec["brief_source"], spec["stdin"])
        self.assertEqual((self.wait(spec_path).returncode), 75)
        # Killed before `.started`: the grace runs out, and the wait ends.
        launched = time.time() - subject.START_GRACE_SECONDS - 5
        os.utime(spec["stdin"], (launched, launched))
        never = self.wait(spec_path)
        self.assertEqual(
            (never.returncode, never.stdout),
            (
                0,
                terminal(
                    f"no wrapper process recorded in {prefix}.started within "
                    f"{subject.START_GRACE_SECONDS} s of its launch"
                ),
            ),
        )
        # A recorded wrapper process that ended without `.done`.
        ended = subprocess.run(
            [sys.executable, "-c", "import os; print(os.getpid())"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        Path(prefix + ".started").write_text(ended + "\n")
        dead = self.wait(spec_path, "5")
        self.assertEqual(
            (dead.returncode, dead.stdout),
            (
                0,
                terminal(
                    f"wrapper process {ended} ended without publishing {prefix}.done"
                ),
            ),
        )
        # A live recorded wrapper is still waited for.
        Path(prefix + ".started").write_text(f"{os.getpid()}\n")
        self.assertEqual(self.wait(spec_path).returncode, 75)

    def test_a_brief_carries_none_of_the_measured_claude_only_literals(self):
        measured = (
            "dangerouslyDisableSandbox",
            "run_in_background",
            "bypassPermissions",
        )
        path = self.root / fixtures.GUIDE_PATH
        path.write_text(
            path.read_text().replace(
                "Write the second file.",
                "Run php test with dangerouslyDisableSandbox: true, "
                "run_in_background: true and mode bypassPermissions.",
            )
        )
        fixtures.git(self.root, "add", fixtures.GUIDE_PATH)
        fixtures.git(self.root, "commit", "-qm", "measured Claude-only literals")
        self.base = fixtures.git(self.root, "rev-parse", "HEAD")
        prepared = self.prepare()
        briefs = [
            Path(
                subject.read_spec(Path(call["workflow_executor"]))["brief_source"]
            ).read_text()
            for call in round_evidence.read_calls(Path(prepared["calls"]))
        ]
        self.assertEqual(
            [
                (index, word)
                for index, text in enumerate(briefs)
                for word in measured
                if word in text
            ],
            [],
        )
        self.assertEqual(
            sum(
                "Run php test with the pinned executor sandbox" in text
                for text in briefs
            ),
            1,
        )

    def test_a_launcher_return_binds_by_output_digest(self):
        prepared = self.prepare()
        spec_path, spec, result = self.execute(prepared)
        self.assertEqual(result.returncode, 0, result.stderr)
        waited = self.wait(spec_path).stdout
        digest = hashlib.sha256(Path(spec["prefix"] + ".out").read_bytes()).hexdigest()
        self.assertEqual(waited.splitlines()[0], f"CODEX-OUT-SHA256={digest}")
        # A relay that loses only its final newline is still the same receipt.
        relayed = waited.removesuffix("\n")
        self.assertEqual(subject.completed(spec, relayed)["out_sha256"], digest)
        Path(spec["prefix"] + ".launcher-return.txt").write_text(relayed)
        self.assertEqual(subject.collect(spec_path)["exit"], 0)
        # A prose line that starts with `CODEX-EXIT=` is not a header line.
        prose = "CODEX-EXIT=0 was returned.\n\n" + waited
        self.assertEqual(subject.completed(spec, prose)["exit"], 0)
        lines = waited.splitlines(keepends=True)
        other = ("1" if digest[0] == "0" else "0") + digest[1:]
        for name, text, refusal in (
            (
                "digest absent",
                "".join(lines[1:]),
                "launcher return does not bind wrapper stdout by CODEX-OUT-SHA256",
            ),
            (
                "digest differs",
                waited.replace(digest, other),
                "launcher return does not bind wrapper stdout by CODEX-OUT-SHA256",
            ),
            (
                "exit absent",
                "".join(line for line in lines if not line.startswith("CODEX-EXIT=")),
                "launcher return lacks one CODEX-EXIT",
            ),
        ):
            with self.subTest(name), self.assertRaises(ValueError) as raised:
                subject.completed(spec, text)
            self.assertEqual(
                str(raised.exception), f"DELEGATED_RETURN_INCOMPLETE: {refusal}"
            )

    @unittest.skipUnless(shutil.which("node"), "Node runs the generated Workflow")
    def test_the_workflow_admits_a_launcher_return_only_with_its_digest_line(self):
        script = Path(self.prepare()["launch_script"]).read_text()
        unbound = LAUNCHER_RETURN.split("\n", 1)[1]
        result, seen = self.node_run(
            script, unbound, launched_at=int(time.time() * 1000)
        )
        self.assertEqual(
            (result.returncode, result.stdout.splitlines()[0], len(seen)),
            (1, "DELEGATED_RETURN_INCOMPLETE: CODEX-OUT-SHA256 absent", 2),
        )
        prose = "CODEX-EXIT=0 was returned.\n\n" + LAUNCHER_RETURN
        launched = int(time.time() * 1000)
        result, seen = self.node_run(script, prose, launched_at=launched)
        self.assertEqual((result.returncode, len(seen)), (0, 4), result.stdout)

    def test_a_failed_delegated_card_retries_once_through_prepare(self):
        failed = self.directory / "agent-1-failed.jsonl"
        failed.write_text(
            json.dumps({"type": "session_meta", "payload": {"id": "thread-sol"}})
            + "\n"
            + json.dumps(
                {
                    "type": "turn_context",
                    "timestamp": "2026-10-08T10:00:00Z",
                    "payload": {
                        "turn_id": "t",
                        "model": "gpt-6.2-sol",
                        "effort": "low",
                    },
                }
            )
        )
        failed.with_suffix(".meta.json").write_text(
            json.dumps({"description": "IMPL-1"})
        )
        retry = {"record": str(failed), "reason": "targeted test failed"}
        (self.directory / "launch-input.json").write_text(
            json.dumps(
                {
                    "schema": "wave-launch-input-v1",
                    "agents": [
                        {"name": "Agent 1", "record": str(failed), "cards": ["IMPL-1"]}
                    ],
                }
            )
        )
        with self.assertRaises(wave_driver.WaveDriverError) as raised:
            self.prepare(run_id="unknown-agent", routing_retries={"Agent 9": retry})
        self.assertEqual(
            str(raised.exception),
            "WAVE_DRIVER_RETRY: --routing-retries names Agent 9, no delegated or "
            "native Codex agent of this wave; "
            + next_step(
                wave_driver._driver(
                    "prepare",
                    fixtures.GUIDE_PATH,
                    1,
                    self.base,
                    "--routing-retries <JSON naming only this wave's delegated or "
                    "native Codex agents>",
                )
            ),
        )
        prepared = self.prepare(routing_retries={"Agent 1": retry})
        self.assertEqual(
            [(a["executor_model"], a["executor_effort"]) for a in prepared["agents"]],
            [("gpt-6.2-sol", "medium"), ("gpt-6.2-sol", "low")],
        )
        declared = json.loads(Path(prepared["tier_resolution"]).read_text())["agents"]
        self.assertEqual(
            [entry.get("routing_retry") for entry in declared], [retry, None]
        )
        spec = subject.read_spec(Path(prepared["agents"][0]["workflow_executor"]))
        self.assertEqual(
            (spec["calibration"]["tier"], spec["calibration"]["profile"]),
            ("standard", "promoted"),
        )

        self.assertEqual(spec["routing_retry"], retry)
        self.assertEqual(spec["retry_start"], ["standard", "default"])
        _, spec, result = self.execute_agent(prepared["agents"][0])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((spec["model"], spec["effort"]), ("gpt-6.2-sol", "medium"))

    def test_close_persists_its_delegated_execution_record(self):
        prepared = self.prepare()
        digests = []
        for agent in prepared["agents"]:
            spec_path, spec, result = self.execute_agent(
                agent, FIXTURE_CREATE_DELIVERY="1"
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            digests.append(
                hashlib.sha256(Path(spec["prefix"] + ".out").read_bytes()).hexdigest()
            )
            # The integrator commits the executor's bytes under the executor's line.
            (card,) = spec["cards"]
            commit = self.card_commit(spec, card, EXECUTED_BY)
            Path(spec["prefix"] + ".integration.md").write_text(
                self.integration_table(card, commit)
            )
        run_dir = Path(prepared["run_dir"])
        integrator = Path(prepared["agents"][0]["stages"][1]["brief"]).read_text()
        self.assertEqual(str(run_dir / subject.CLOSE_RECORD) in integrator, True)
        # Close now integrates every admitted delegated commit itself, so its first
        # step reaches `_run`; a refused integrate stops the run there, after the
        # record is written.
        with patch.object(wave_driver, "_run", return_value=(1, "stopped")) as step:
            closed = wave_driver.close(
                root=self.root,
                records_root=self.records_root,
                run_id="run-1",
                wave=1,
                inputs=wave_driver.CloseInputs(),
            )
        step.assert_called_once()
        argv = [str(part) for part in step.call_args.args[0]]
        self.assertEqual(
            argv[1:3],
            [str(wave_driver.TOOLKIT_ROOT / "tools/round_close.py"), "integrate"],
        )
        self.assertEqual(
            [argv[index + 1] for index, part in enumerate(argv) if part == "--writer"],
            [
                commit["commit"]
                for row in closed["delegated_execution"]
                for commit in row["commits"]
            ],
        )
        record = json.loads((run_dir / subject.CLOSE_RECORD).read_text())
        self.assertEqual(
            record,
            {
                "schema": subject.CLOSE_SCHEMA,
                "delegated_execution": closed["delegated_execution"],
                "partial_result": {
                    "status": "complete",
                    "admitted_workstreams": ["Agent 1", "Agent 2"],
                    "refusals": [],
                },
            },
        )
        self.assertEqual(
            [
                (row["codex_exit"], row["wrapper_exit"], row["out_sha256"])
                for row in record["delegated_execution"]
            ],
            [(0, 0, digest) for digest in digests],
        )

    def test_an_executor_that_changed_nothing_names_the_decisions_relaunch(self):
        prepared = self.prepare()
        script = subject.render_workflow(
            guide=Path(fixtures.GUIDE_PATH),
            wave=1,
            agents=prepared["agents"][:1],
        )
        no_delivery = LAUNCHER_RETURN.replace(
            'CODEX-DELIVERY=["delivered.txt"]', "CODEX-DELIVERY=[]"
        )
        result, _seen = self.node_run(
            script, no_delivery, launched_at=int(time.time() * 1000)
        )
        returned = json.loads(result.stdout.splitlines()[-2])
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertEqual(returned[0]["status"], "DELEGATED_NO_DELIVERY")
        self.assertEqual(
            returned[0]["next"],
            "A writer that stopped for an operator answer is relaunched with wave_driver.py prepare <guide> <wave> <base> --cards <card> --decisions <decisions.json> under a repair execution budget while the internal redispatch limit leaves its wave owner a repair cycle. At the cap no relaunch is admitted (only after an operator inner_redispatch.py --amend-request): report the card undelivered and repair it in the next delivery round with the same --decisions.",
        )
        self.assertEqual(script.count(returned[0]["next"]), 1)


class DelegatedStageTests(DelegatedRunFixture):
    """The delegated pipeline is launcher, integrator and a fix pass only after a failure."""

    def stages_of(self, prepared, index=0):
        return prepared["agents"][index]["stages"]

    def test_a_committing_stage_brief_names_the_route_that_commits_its_worktree(self):
        prepared = self.prepare()
        stages = self.stages_of(prepared)
        agent = prepared["agents"][0]
        spec = subject.read_spec(Path(agent["workflow_executor"]))
        briefs = {stage["role"]: Path(stage["brief"]).read_text() for stage in stages}
        backtick = "`"
        routes = {
            role: re.findall(
                "commit only through "
                + backtick
                + "(.+?) --message-file <file> --path <each staged path>"
                + backtick,
                brief,
            )
            for role, brief in briefs.items()
        }
        self.assertEqual(
            {role: len(route) for role, route in routes.items()},
            {"launcher": 0, "integrator": 1, "fix": 1},
        )
        self.assertEqual(routes["integrator"], routes["fix"])
        expected_route = shlex.join(
            [
                spec["interpreter"],
                str(fixtures.ROOT / "tools/lifecycle_gate_dispatch.py"),
                "--root",
                spec["worktree"],
                "--commit-index",
            ]
        )
        self.assertEqual(routes["integrator"], [expected_route])
        self.assertEqual(
            {
                role: brief.count(
                    "never `--execute --then-commit`, the orchestrator's gated route"
                )
                for role, brief in briefs.items()
            },
            {"launcher": 0, "integrator": 1, "fix": 1},
        )
        self.assertEqual(
            {
                role: brief.count(
                    "Commit one focused commit per card through that route; "
                    "split shared files by hunk."
                )
                for role, brief in briefs.items()
            },
            {"launcher": 0, "integrator": 1, "fix": 0},
        )

        quoted_worktree = shlex.quote(spec["worktree"])
        self.assertEqual(
            {
                role: (
                    brief.count(f"`cd {quoted_worktree} && `"),
                    brief.count(
                        f"`git -C {quoted_worktree} rev-parse --show-toplevel` "
                        f"prints `{spec['worktree']}`"
                    ),
                )
                for role, brief in briefs.items()
            },
            {"launcher": (0, 0), "integrator": (1, 1), "fix": (1, 1)},
        )

        worktree = Path(spec["worktree"])
        worktree.parent.mkdir(parents=True, exist_ok=True)
        fixtures.git(
            Path(spec["root"]),
            "worktree",
            "add",
            "--detach",
            str(worktree),
            spec["base"],
        )
        (worktree / "integrated.txt").write_text("integrated\n", encoding="utf-8")
        fixtures.git(worktree, "add", "--", "integrated.txt")
        message = self.directory / "integrator-message.txt"
        message.write_text("integrate [IMPL-1]\n", encoding="utf-8")
        result = subprocess.run(
            [
                *shlex.split(routes["integrator"][0]),
                "--message-file",
                str(message),
                "--path",
                "integrated.txt",
            ],
            cwd=self.directory,
            capture_output=True,
            text=True,
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(
            "integrate [IMPL-1]",
            fixtures.git(worktree, "log", "-1", "--format=%s"),
        )

    def test_the_fix_brief_names_the_card_list_grammar(self):
        prepared = self.prepare()
        stages = self.stages_of(prepared)
        sentence = (
            "End each commit subject with its card list `[IMPL-n]` (for example, "
            "`[IMPL-8]` or `[IMPL-8, IMPL-9]`); the Commit cell is for display."
        )
        by_role = {stage["role"]: Path(stage["brief"]).read_text() for stage in stages}
        self.assertEqual(by_role["integrator"].count(sentence), 1)
        self.assertEqual(by_role["fix"].count(sentence), 1)
        self.assertEqual(by_role["launcher"].count(sentence), 0)
        self.assertEqual(Path(subject.__file__).read_text().count(sentence), 1)

    def test_the_fix_stage_brief_re_measures_the_corpus_sweep_at_its_final_commit(
        self,
    ):
        # A base holding the corpus module and an agent owning a test path owe the row.
        guide = self.root / fixtures.GUIDE_PATH
        guide.write_text(
            guide.read_text().replace(
                "files: `src/a.py`", "files: `src/a.py`, `tests/test_a.py`", 1
            )
        )
        (self.root / "tests").mkdir(exist_ok=True)
        (self.root / "tests/test_lightweight_contract.py").write_text("")
        fixtures.git(self.root, "add", "-A")
        fixtures.git(self.root, "commit", "-qm", "corpus module and a test path")
        self.base = fixtures.git(self.root, "rev-parse", "HEAD")
        prepared = self.prepare()
        spec = subject.read_spec(Path(prepared["agents"][0]["workflow_executor"]))
        by_role = {
            stage["role"]: Path(stage["brief"]).read_text()
            for stage in self.stages_of(prepared)
        }
        sentence = (
            "If you commit a fix, re-run the corpus sweep at your final commit "
            f"through `{spec['interpreter']} tools/writer_checks.py --ledger "
            "<checks_ledger from the executor's Test scope> run --family "
            f"delegated-corpus -- {subject.CORPUS_CHECK}`"
        )
        self.assertEqual(
            [by_role[role].count(sentence) for role in subject.STAGE_ROLES],
            [0, 0, 1],
        )
        self.assertEqual(
            by_role["integrator"].count(
                "run the corpus sweep at the workstream's final commit through "
                f"`{spec['interpreter']} tools/writer_checks.py --ledger "
                "<checks_ledger from the executor's Test scope> run --family "
                f"delegated-corpus -- {subject.CORPUS_CHECK}`"
            ),
            1,
        )

    def test_a_delegated_card_renders_no_reviewer_and_card_tier_integrator_and_fix(
        self,
    ):
        self.assertEqual(subject.STAGE_ROLES, ("launcher", "integrator", "fix"))
        standard = self.prepare(run_id="standard-card")
        # A card of the higher tier is delegated by the all-tier scope, nothing else.
        self.register.write_text(
            self.register.read_text().replace("economy+standard", "all")
        )
        fixtures.git(self.root, "add", "docs/cycle-state/decisions.md")
        fixtures.git(self.root, "commit", "-qm", "all-tier cycle scope")
        self.base = fixtures.git(self.root, "rev-parse", "HEAD")
        high = self.prepare(run_id="high-card", wave=2)
        for name, prepared, pair in (
            ("standard", standard, ("claude-sonnet-5-6", "high")),
            ("high", high, ("claude-opus-5-6", "high")),
        ):
            with self.subTest(card=name):
                stages = self.stages_of(prepared)
                self.assertEqual(
                    [(s["role"], s["model"], s["effort"]) for s in stages],
                    [
                        ("launcher", "claude-haiku-5-5", "medium"),
                        ("integrator", *pair),
                        ("fix", *pair),
                    ],
                )
                # Every stage names its effort explicitly; none inherits the session.
                self.assertEqual(
                    [
                        bool(s["effort"]) and isinstance(s["effort"], str)
                        for s in stages
                    ],
                    [True, True, True],
                )
                self.assertEqual(
                    sorted(
                        path.name
                        for path in Path(prepared["run_dir"]).glob("*reviewer*")
                    ),
                    [],
                )
                self.assertEqual(
                    "reviewer" in Path(prepared["launch_script"]).read_text(), False
                )
        call = round_evidence.read_calls(Path(standard["calls"]))[0]
        guide = (self.root / fixtures.GUIDE_PATH).read_text()
        subject.validate_stages(call, guide, 1, None)
        reviewed = json.loads(json.dumps(call))
        reviewed["workflow_stages"].insert(
            2, {**reviewed["workflow_stages"][1], "role": "reviewer"}
        )
        with self.assertRaisesRegex(
            ValueError,
            "DELEGATED_WORKFLOW_STAGES: launcher, integrator and a conditional fix "
            "pass are required",
        ):
            subject.validate_stages(reviewed, guide, 1, None)

    @unittest.skipUnless(shutil.which("node"), "Node runs the generated Workflow")
    def test_the_fix_stage_runs_only_after_a_failed_integrator_remeasurement(self):
        prepared = self.prepare()
        script = subject.render_workflow(
            guide=Path(fixtures.GUIDE_PATH), wave=1, agents=prepared["agents"][:1]
        )
        for integrated, labels in (
            ("integrated\nREMEASUREMENT=PASS\n", ["impl", "integrator"]),
            ("integrated, every reading green", ["impl", "integrator"]),
            (
                "a prose line mentioning REMEASUREMENT=FAIL later\n",
                ["impl", "integrator"],
            ),
            ("integrated\nREMEASUREMENT=FAIL\n", ["impl", "integrator", "fix"]),
        ):
            with self.subTest(integrator=integrated):
                result, seen = self.node_run(
                    script,
                    [LAUNCHER_RETURN, integrated],
                    launched_at=int(time.time() * 1000),
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(
                    [item["label"].split(":", 1)[0] for item in seen], labels
                )


def codex_interface_lines() -> list[str]:
    """The lines of the `## Codex execution interface` a Codex writer brief ends with."""
    text = subject.executor_text("x")
    return text.split("## Codex execution interface\n", 1)[1].splitlines()


class ToolchainEscalationBriefTests(unittest.TestCase):
    """v52 CR-01 (G-166): the brief routes an allowed toolchain command to its host rule."""

    def test_the_codex_interface_runs_an_allowed_toolchain_command_directly(
        self,
    ) -> None:
        line = (
            'A command whose program a `prefix_rule` with `decision="allow"` in '
            "`${CODEX_HOME:-~/.codex}/rules/plumbrule-toolchain.rules` names (such as "
            "`flutter` or `dart`) runs outside this sandbox: run it directly as the whole "
            "shell command with the shell tool's workdir set to its package directory, "
            "never after `cd … &&` and never through the Test scope runner, whose child "
            "stays sandboxed; where the repository pins a toolchain version, call that "
            "file's absolute path of that version. Report its command and exit status "
            "verbatim."
        )
        self.assertEqual(1, codex_interface_lines().count(line))


class SandboxRefusedDeliveryTests(unittest.TestCase):
    """v52 CR-02: a refused command that writes a card's bytes fails the card, never pends."""

    def test_the_codex_interface_fails_a_card_whose_generating_command_was_refused(
        self,
    ) -> None:
        line = (
            "A refused command that writes a card's delivered bytes (a capture or golden "
            "refresh, a code generator) is not a check: end that card's status line "
            "`IMPL-n: FAILED — sandbox refused <command>`, never `OK` over bytes it did "
            "not refresh."
        )
        self.assertEqual(1, codex_interface_lines().count(line))
        status = subject._CARD_STATUS.match(
            "IMPL-3: FAILED — sandbox refused `flutter test --update-goldens`"
        )
        assert status is not None
        self.assertEqual(("IMPL-3", "FAILED"), status.groups())


class ToolchainRulesCommandTests(unittest.TestCase):
    """G-173: `toolchain-rules` writes the host rules file from declared programs only."""

    def test_toolchain_rules_writes_only_the_declared_programs_under_codex_home(
        self,
    ) -> None:
        repository = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as scratch:
            home, codex_home, bin_dir = (Path(scratch) / n for n in ("h", "c", "b"))
            home.mkdir()
            bin_dir.mkdir()
            flutter, inert = bin_dir / "flutter", bin_dir / "dart"
            flutter.write_text("#!/bin/sh\n", encoding="utf-8")
            flutter.chmod(0o755)
            inert.write_text("", encoding="utf-8")
            inherited = os.environ.get("PYTHONPATH", "").split(os.pathsep)
            env = {
                **os.environ,
                "HOME": str(home),
                "CODEX_HOME": str(codex_home),
                "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
                "PYTHONPATH": os.pathsep.join(
                    p for p in inherited if p and Path(p).resolve() != repository
                ),
            }

            def run(*programs: str) -> subprocess.CompletedProcess[str]:
                flags = [a for p in programs for a in ("--program", p)]
                return subprocess.run(
                    [sys.executable, str(repository / "tools/workflow_codex.py")]
                    + ["toolchain-rules", *flags],
                    env=env,
                    cwd=scratch,
                    capture_output=True,
                    text=True,
                )

            target = codex_home / "rules" / "plumbrule-toolchain.rules"
            written = run("flutter", str(flutter), "flutter")
            self.assertEqual(
                (0, f"written: {target}\n", ""),
                (written.returncode, written.stdout, written.stderr),
            )
            expected = (
                "# Managed by plumbrule `tools/workflow_codex.py toolchain-rules` "
                "(G-173); rerun it to refresh.\n"
                'prefix_rule(pattern=["flutter"], decision="allow")\n'
                f'prefix_rule(pattern=["{flutter}"], decision="allow")\n'
            )
            self.assertEqual(expected, target.read_text(encoding="utf-8"))
            stamp = target.stat().st_mtime_ns
            again = run("flutter", str(flutter))
            self.assertEqual(
                (0, f"unchanged: {target}\n", ""),
                (again.returncode, again.stdout, again.stderr),
            )
            for program in (str(inert), "b/flutter", "no-such-toolchain"):
                with self.subTest(program=program):
                    refused = run(program)
                    self.assertEqual(
                        (
                            2,
                            "",
                            f"CODEX_TOOLCHAIN_PROGRAM: {program} is not an executable file\n",
                        ),
                        (refused.returncode, refused.stdout, refused.stderr),
                    )
            self.assertEqual(stamp, target.stat().st_mtime_ns)
            self.assertEqual(expected, target.read_text(encoding="utf-8"))
            self.assertEqual([], list(home.rglob("*")))
            self.assertEqual(
                [target], [p for p in codex_home.rglob("*") if p.is_file()]
            )


class WorkflowStatusTests(unittest.TestCase):
    @staticmethod
    def _workstream(run_dir: Path, name: str) -> Path:
        prefix = run_dir / name
        Path(str(prefix) + subject.SPEC_SUFFIX).write_text("{}\n", encoding="utf-8")
        return prefix

    @staticmethod
    def _publish(prefix: Path, data: bytes = b"complete\n", digest: str | None = None):
        Path(str(prefix) + ".out").write_bytes(data)
        value = digest or hashlib.sha256(data).hexdigest()
        Path(str(prefix) + ".done").write_text(value + "\n", encoding="utf-8")

    def test_marker_states_and_read_only_status(self):
        with tempfile.TemporaryDirectory() as directory:
            run_dir = Path(directory)
            done = self._workstream(run_dir, "codex-a-done")
            self._publish(done)
            mismatch = self._workstream(run_dir, "codex-b-mismatch")
            self._publish(mismatch, digest="0" * 64)
            live = self._workstream(run_dir, "codex-c-live")
            Path(str(live) + ".started").write_text(str(os.getpid()), encoding="utf-8")
            stopped = self._workstream(run_dir, "codex-d-stopped")
            child = subprocess.Popen([sys.executable, "-c", "pass"])
            stopped_pid = child.pid
            self.assertEqual(0, child.wait(timeout=10))
            Path(str(stopped) + ".started").write_text(
                str(stopped_pid), encoding="utf-8"
            )
            self._workstream(run_dir, "codex-e-unstarted")
            before = sorted(path.name for path in run_dir.iterdir())
            output = io.StringIO()
            with (
                patch.object(
                    subject.subprocess,
                    "Popen",
                    side_effect=AssertionError("status started a process"),
                ) as process_start,
                redirect_stdout(output),
            ):
                code = subject.status(Path(str(done) + subject.SPEC_SUFFIX))
            process_start.assert_not_called()
            self.assertEqual(0, code)
            self.assertEqual(
                "\n".join(
                    (
                        "codex-a-done: result ready",
                        "codex-b-mismatch: state cannot be established: "
                        "DELEGATED_RETURN_INCOMPLETE: completion digest differs",
                        "codex-c-live: Luna still running",
                        "codex-d-stopped: executor stopped before publishing: "
                        f"wrapper process {stopped_pid} ended without publishing {stopped}.done",
                        "codex-e-unstarted: state cannot be established: no .started marker",
                    )
                )
                + "\n",
                output.getvalue(),
            )
            self.assertEqual(before, sorted(path.name for path in run_dir.iterdir()))

    def test_status_reads_all_workstreams_in_name_order(self):
        with tempfile.TemporaryDirectory() as directory:
            run_dir = Path(directory)
            first = self._workstream(run_dir, "codex-A")
            second = self._workstream(run_dir, "codex-B")
            self._publish(first)
            self._publish(second)
            output = io.StringIO()
            with redirect_stdout(output):
                code = subject.status(Path(str(second) + subject.SPEC_SUFFIX))
        self.assertEqual(
            (0, "codex-A: result ready\ncodex-B: result ready\n"),
            (code, output.getvalue()),
        )

    def test_status_cli_reads_all_workstreams_in_name_order(self):
        repository = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            run_dir = Path(directory)
            first = self._workstream(run_dir, "codex-A")
            second = self._workstream(run_dir, "codex-B")
            self._publish(first)
            self._publish(second)
            result = subprocess.run(
                [
                    sys.executable,
                    str(repository / "tools/workflow_codex.py"),
                    "status",
                    "--spec",
                    str(second) + subject.SPEC_SUFFIX,
                ],
                cwd=repository,
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(
            (0, "codex-A: result ready\ncodex-B: result ready\n", ""),
            (result.returncode, result.stdout, result.stderr),
        )


class CorpusSweepPredicateTests(unittest.TestCase):
    def test_environment_prefixes_preserve_only_the_complete_corpus_run(self):
        expected = subject.CORPUS_CHECK.split()
        reading = (
            (["timeout", "1800", *expected], True),
            (["env", "TMPDIR=/private/tmp", *expected], True),
            (["PATH=/opt/runtime/bin:/usr/bin", *expected], True),
            (["LIFECYCLE_GATE_SCOPE=staged-artifact", *expected], False),
            ([*expected[:-1], "-k", "x", expected[-1]], False),
            ([*expected[:-1], "tests.test_workflow_codex"], False),
        )
        for command, admitted in reading:
            with self.subTest(command=command):
                self.assertEqual(
                    writer_checks.normalise_corpus_command(command, expected),
                    admitted,
                )


class CorpusStagePromptTests(unittest.TestCase):
    def test_integrator_and_fix_briefs_name_the_ledger_route(self):
        captured = {}

        def capture(path, text, *args, **kwargs):
            captured[path.name] = text
            return len(text)

        agent = SimpleNamespace(
            workstream="workstream-g",
            label="Agent 7",
            files=["tests/test_a.py"],
            plan=SimpleNamespace(
                assigned_tier="standard",
                start_profile="default",
                cards=["IMPL-9"],
            ),
        )
        spec = {
            "prefix": "/private/tmp/workstream-g",
            "worktree": "/private/tmp/worktree-g",
            "base": "7b6457621556d425e898d0c02e82b8887eda0c63",
            "install_command": "none",
            "model": "gpt-6-luna",
            "effort": "max",
            "brief_source": "/private/tmp/executor-brief.md",
            "guide": "/private/tmp/guide.md",
            "interpreter": "python3",
            "cards": ["IMPL-9"],
        }
        with (
            patch.object(
                launch_preconditions,
                "read_runtime_contract",
                return_value="runtime contract",
            ),
            patch.object(
                launch_preconditions,
                "_task_class_routes",
                return_value=(
                    SimpleNamespace(tier="economy", profile="evidence-only"),
                ),
            ),
            patch.object(
                wave_driver,
                "resolve_launch_pair",
                return_value=("gpt-6-luna", "max"),
            ),
            patch.object(
                claude_models,
                "resolve",
                return_value=("gpt-6-luna", "max"),
            ),
            patch.object(subject, "launcher_brief", return_value="launcher brief"),
            patch.object(subject, "_corpus_owed", return_value=True),
            patch.object(Path, "write_text", new=capture),
        ):
            subject.stages(
                agent=agent,
                spec=spec,
                spec_path=Path("/private/tmp/workstream-g.launch.json"),
                model_evidence={},
                toolkit=Path(__file__).resolve().parents[1],
            )

        route = (
            "`python3 tools/writer_checks.py --ledger <checks_ledger from the "
            "executor's Test scope> run --family delegated-corpus -- "
            f"{subject.CORPUS_CHECK}`"
        )
        self.assertIn(route, captured["workstream-g.integrator.md"])
        self.assertIn(route, captured["workstream-g.fix.md"])

    def test_luna_defaults_to_fast_service_tier_with_standard_opt_out(self):
        luna_default = subject.executor_argv(
            "codex", "gpt-6-luna", "max", Path("w"), Path("p"), False, []
        )
        self.assertEqual(
            [v for v in luna_default if v.startswith("service_tier=")],
            ['service_tier="fast"'],
        )
        luna_opt_out = subject.executor_argv(
            "codex",
            "gpt-6-luna",
            "max",
            Path("w"),
            Path("p"),
            False,
            [],
            service_tier="standard",
        )
        self.assertEqual(
            [v for v in luna_opt_out if v.startswith("service_tier=")],
            [],
        )
        for model in ("gpt-6.1-sol", "gpt-6-astra"):
            argv = subject.executor_argv(
                "codex", model, "max", Path("w"), Path("p"), False, []
            )
            self.assertEqual(
                [v for v in argv if v.startswith("service_tier=")],
                [],
            )
        with self.assertRaisesRegex(ValueError, "DELEGATED_SERVICE_TIER"):
            subject.executor_argv(
                "codex",
                "gpt-6-luna",
                "max",
                Path("w"),
                Path("p"),
                False,
                [],
                service_tier="bogus",
            )

    def test_read_spec_accepts_legacy_luna_spec_without_service_tier_key(self):
        from tools import evidence_retention

        run_dir = evidence_retention.provision(
            Path(__file__).resolve().parents[1], "scratch"
        )
        self.addCleanup(shutil.rmtree, run_dir, ignore_errors=True)
        prefix = run_dir / "codex-A"
        worktree = run_dir / "worktrees" / "A"
        brief_source = Path(f"{prefix}.generated.txt")
        brief_text = "# brief\n\n## Workspace setup\n`none`\n"
        brief_source.write_text(brief_text, encoding="utf-8")
        legacy_argv = subject.executor_argv(
            "/usr/local/bin/codex",
            "gpt-6-luna",
            "max",
            worktree,
            prefix,
            False,
            [],
            service_tier="standard",
        )
        spec_path = Path(f"{prefix}{subject.SPEC_SUFFIX}")
        spec = {
            "schema": subject.SCHEMA,
            "root": str(run_dir),
            "guide": "fixture-guide.md",
            "wave": 1,
            "base": "a" * 40,
            "agent": "Agent 1",
            "cards": ["IMPL-1"],
            "prefix": str(prefix),
            "record": str(run_dir / "record.jsonl"),
            "worktree": str(worktree),
            "brief_source": str(brief_source),
            "stdin": str(Path(f"{prefix}.brief.txt")),
            "stdin_sha256": hashlib.sha256(brief_source.read_bytes()).hexdigest(),
            "model": "gpt-6-luna",
            "effort": "max",
            "install_command": "none",
            "runtime_version": "0.172.0",
            "installed_cli": {},
            "argv": legacy_argv,
            "network_access": False,
            "writable_roots": [],
            "interpreter": sys.executable,
        }
        spec_path.write_text(json.dumps(spec), encoding="utf-8")
        loaded = subject.read_spec(spec_path)
        self.assertEqual(loaded["argv"], legacy_argv)
        # New fast Luna spec also validates cleanly.
        fast_argv = subject.executor_argv(
            "/usr/local/bin/codex",
            "gpt-6-luna",
            "max",
            worktree,
            prefix,
            False,
            [],
            service_tier="fast",
        )
        spec["service_tier"] = "fast"
        spec["argv"] = fast_argv
        spec_path.write_text(json.dumps(spec), encoding="utf-8")
        self.assertEqual(subject.read_spec(spec_path)["argv"], fast_argv)


class DiskDirectCollectTests(DelegatedRunFixture):
    """A direct-runner receipt is admitted from the wrapper's own `.out` and `.done`."""

    def direct_run(self, final="IMPL-1: OK\nTerminal state: complete"):
        """A direct spec by hand: only the keys `collect` reads, no relay file."""
        prefix = self.directory / "codex-A"
        spec_path = Path(str(prefix) + subject.SPEC_SUFFIX)
        spec = {
            "schema": subject.SCHEMA,
            "prefix": str(prefix),
            "model": "gpt-6-luna",
            "effort": "high",
            "worktree": str(self.directory),
            "cards": ["IMPL-1"],
            "record": str(self.directory / "rec.jsonl"),
        }
        spec_path.write_text(json.dumps(spec), encoding="utf-8")
        out = (
            "CODEX-EXIT=0\nCODEX-MODEL=gpt-6-luna\nCODEX-EFFORT=high\n"
            "CODEX-SANDBOX=workspace-write\n"
            f"CODEX-USAGE={json.dumps({'type': 'turn.completed', 'usage': {}})}\n"
            'CODEX-DELIVERY=["a.py"]\nWRAPPER-EXIT=0\n'
            f"CODEX-FINAL-BEGIN\n{final}\nCODEX-FINAL-END\n"
        ).encode()
        Path(str(prefix) + ".out").write_bytes(out)
        digest = hashlib.sha256(out).hexdigest()
        Path(str(prefix) + ".done").write_text(digest + "\n", encoding="utf-8")
        return spec_path, spec, digest

    def test_a_direct_receipt_is_admitted_without_a_relay(self):
        spec_path, spec, digest = self.direct_run()
        receipt = subject.collect(spec_path)
        self.assertFalse(Path(spec["prefix"] + ".launcher-return.txt").exists())
        self.assertEqual(
            {
                key: receipt[key]
                for key in (
                    "exit",
                    "model",
                    "effort",
                    "out_sha256",
                    "delivery_paths",
                    "no_delivery",
                    "terminal_state",
                )
            },
            {
                "exit": 0,
                "model": "gpt-6-luna",
                "effort": "high",
                "out_sha256": digest,
                "delivery_paths": ["a.py"],
                "no_delivery": False,
                "terminal_state": "complete",
            },
        )

    def test_a_tampered_done_or_a_missing_out_is_refused(self):
        spec_path, spec, _ = self.direct_run()
        Path(spec["prefix"] + ".done").write_text("0" * 64 + "\n", encoding="utf-8")
        with self.assertRaisesRegex(
            ValueError, "DELEGATED_RETURN_INCOMPLETE: completion digest differs"
        ):
            subject.collect(spec_path)
        Path(spec["prefix"] + ".out").unlink()
        with self.assertRaisesRegex(
            ValueError, "DELEGATED_RETURN_INCOMPLETE: wrapper completion is absent"
        ):
            subject.collect(spec_path)

    def test_a_foreign_schema_or_a_prefix_the_path_does_not_name_is_refused(self):
        spec_path, spec, _ = self.direct_run()
        for changed in (
            {"schema": "workflow-codex-executor-v0"},
            {"prefix": str(self.directory / "codex-B")},
        ):
            spec_path.write_text(json.dumps({**spec, **changed}), encoding="utf-8")
            with self.assertRaisesRegex(
                ValueError, "DELEGATED_EXECUTOR_INPUT: unknown executor input"
            ):
                subject.collect(spec_path)

    def test_a_relayed_historical_return_still_binds_out_by_its_digest(self):
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(fixtures.ROOT, "scratch")
        ) as directory:
            agent, _ = integrity._close_fixture(
                Path(directory), "IMPL-8: OK\nTerminal state: complete"
            )
            spec_path = Path(agent["workflow_executor"])
            relay = Path(
                subject.read_spec(spec_path)["prefix"] + ".launcher-return.txt"
            )
            bound = relay.read_text()
            self.assertEqual(subject.collect(spec_path)["exit"], 0)
            binding = r"DELEGATED_RETURN_INCOMPLETE: launcher return does not bind wrapper stdout by CODEX-OUT-SHA256"
            for unbound in (
                bound.replace(
                    "CODEX-OUT-SHA256=", "CODEX-OUT-SHA256=" + "0" * 64 + "x", 1
                ),
                bound.split("\n", 1)[1],
            ):
                relay.write_text(unbound, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, binding):
                    subject.collect(spec_path)

    def prepared_call(self):
        prepared = self.prepare()
        call = round_evidence.read_calls(Path(prepared["calls"]))[0]
        guide = (self.root / fixtures.GUIDE_PATH).read_text()
        spec_path = Path(call["workflow_executor"])
        agent = next(
            a
            for a in wave_driver.read_wave_agents(guide, 1, None)
            if a.plan.name == call["agent"]
        )
        return call, guide, spec_path, agent

    def direct_stages(self, call, spec_path, agent):
        return subject.stages(
            agent=agent,
            spec=subject.read_spec(spec_path),
            spec_path=spec_path,
            model_evidence=call["workflow_stages"][0]["model_evidence"],
            toolkit=wave_driver.TOOLKIT_ROOT,
            write=True,
            include_launcher=False,
        )

    def test_validate_stages_admits_exactly_the_shape_its_spec_declares(self):
        call, guide, spec_path, agent = self.prepared_call()
        historical = json.loads(json.dumps(call))
        subject.validate_stages(historical, guide, 1, None)
        direct_stages = self.direct_stages(call, spec_path, agent)
        spec = subject.read_spec(spec_path)
        spec["runner"] = "direct"
        spec_path.write_text(json.dumps(spec), encoding="utf-8")
        direct = {**historical, "workflow_stages": direct_stages}
        subject.validate_stages(direct, guide, 1, None)
        wrong_shape = r"DELEGATED_WORKFLOW_STAGES: launcher, integrator and a conditional fix pass are required"
        reordered = {**direct, "workflow_stages": direct_stages[::-1]}
        digest = json.loads(json.dumps(direct))
        digest["workflow_stages"][0]["brief_sha256"] = "0" * 64
        for refused, pattern in (
            (historical, wrong_shape),
            (reordered, wrong_shape),
            (digest, "DELEGATED_WORKFLOW_ROUTE"),
        ):
            with self.assertRaisesRegex(ValueError, pattern):
                subject.validate_stages(refused, guide, 1, None)
        del spec["runner"]
        spec_path.write_text(json.dumps(spec), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, wrong_shape):
            subject.validate_stages(direct, guide, 1, None)

    def test_stages_renders_each_shape(self):
        call, _, spec_path, agent = self.prepared_call()
        prefix = Path(subject.read_spec(spec_path)["prefix"])
        launcher_file = prefix.parent / f"{prefix.name}.launcher.md"
        historical = {stage["role"]: stage for stage in call["workflow_stages"]}
        self.assertEqual(list(historical), list(subject.STAGE_ROLES))
        relay = Path(historical["integrator"]["brief"]).read_text()
        self.assertGreaterEqual(relay.count("launcher-return"), 1)
        launcher_file.unlink()
        direct = self.direct_stages(call, spec_path, agent)
        self.assertEqual(
            [stage["role"] for stage in direct], list(subject.DIRECT_STAGE_ROLES)
        )
        self.assertFalse(launcher_file.exists())
        integrator = Path(direct[0]["brief"]).read_text()
        self.assertEqual(integrator.count("launcher-return"), 0)
        self.assertEqual(integrator.count(" collect --spec "), 1)
        for stage in direct:
            self.assertEqual(
                {key: stage[key] for key in ("label", "model", "effort")},
                {
                    key: historical[stage["role"]][key]
                    for key in ("label", "model", "effort")
                },
            )


class DirectRunnerTests(DelegatedRunFixture):
    """IMPL-1: a new delegated wave is `integrator` then `fix`, behind `run-wave`."""

    def direct(self, run_id="direct-1"):
        return self.prepare(run_id=run_id, include_launcher=False)

    @staticmethod
    def specs(prepared):
        return [
            (
                Path(agent["workflow_executor"]),
                subject.read_spec(Path(agent["workflow_executor"])),
            )
            for agent in prepared["agents"]
        ]

    @staticmethod
    def runner(prepared):
        return shlex.join(
            [
                sys.executable,
                str(fixtures.ROOT / "tools/workflow_codex.py"),
                "run-wave",
                "--run-dir",
                str(Path(prepared["run_dir"]).resolve()),
            ]
        )

    @staticmethod
    def publish(spec, status="OK", *, delivery='["a.py"]', state="complete", suffix=""):
        """A published receipt and a live `.started`, as a finished wrapper leaves them."""
        prefix = spec["prefix"]
        Path(prefix + ".started").write_text(f"{os.getpid()}\n")
        cards = "".join(f"{card}: {status}{suffix}\n" for card in spec["cards"])
        usage = json.dumps({"type": "turn.completed", "usage": {}})
        out = (
            f"CODEX-EXIT=0\nCODEX-MODEL={spec['model']}\nCODEX-EFFORT={spec['effort']}\n"
            f"CODEX-SANDBOX=workspace-write\nCODEX-USAGE={usage}\n"
            f"CODEX-DELIVERY={delivery}\nWRAPPER-EXIT=0\n"
            f"CODEX-FINAL-BEGIN\n{cards}Terminal state: {state}\nCODEX-FINAL-END\n"
        ).encode()
        Path(prefix + ".out").write_bytes(out)
        Path(prefix + ".done").write_text(hashlib.sha256(out).hexdigest() + "\n")

    def run_wave(self, prepared, **options):
        return subject.run_wave(
            Path(prepared["run_dir"]),
            poll_seconds=0.05,
            catalogue=self.claude_catalogue,
            **options,
        )

    @staticmethod
    def rendered(script):
        """The script's pipelines, initial returns and executor failures."""
        pipelines = re.search(
            r"const PIPELINES = (\[.*?\]);\nconst INITIAL_RETURNS", script, re.DOTALL
        ).group(1)
        return tuple(
            json.loads(text)
            for text in (
                pipelines,
                *(
                    re.search(rf"^const {name} = (.*);$", script, re.M).group(1)
                    for name in ("INITIAL_RETURNS", "INITIAL_EXECUTOR_FAILURES")
                ),
            )
        )

    def executor_count(self):
        counter = self.directory / "exec-count"
        return counter.read_text() if counter.exists() else None

    @unittest.skipUnless(shutil.which("node"), "Node runs the generated Workflow")
    def test_a_direct_wave_prepares_integrator_and_fix_behind_the_guard(self):
        prepared = self.direct()
        runner = self.runner(prepared)
        self.assertEqual(prepared["executor_runner"], runner)
        guide = (self.root / fixtures.GUIDE_PATH).read_text()
        plans = {a.plan.name: a for a in wave_driver.read_wave_agents(guide, 1, None)}
        for agent in prepared["agents"]:
            spec_path = Path(agent["workflow_executor"])
            spec = subject.read_spec(spec_path)
            prefix = Path(spec["prefix"])
            self.assertEqual(
                (
                    [stage["role"] for stage in agent["stages"]],
                    spec["runner"],
                    (prefix.parent / f"{prefix.name}.launcher.md").exists(),
                ),
                (["integrator", "fix"], "direct", False),
            )
            historical = subject.stages(
                agent=plans[agent["name"]],
                spec=spec,
                spec_path=spec_path,
                model_evidence=agent["stages"][0]["model_evidence"],
                toolkit=wave_driver.TOOLKIT_ROOT,
                write=False,
                include_launcher=True,
            )
            # The card's tier sets each stage's label and pair, as before the flip.
            self.assertEqual(
                [(s["label"], s["model"], s["effort"]) for s in agent["stages"]],
                [(s["label"], s["model"], s["effort"]) for s in historical[1:]],
            )
        self.assertEqual(
            [
                (s["role"], s["model"], s["effort"])
                for s in prepared["agents"][0]["stages"]
            ],
            [
                ("integrator", "claude-sonnet-5-6", "high"),
                ("fix", "claude-sonnet-5-6", "high"),
            ],
        )
        declared = json.loads(Path(prepared["tier_resolution"]).read_text())
        self.assertEqual(
            declared["agents"][0]["workflow_stages"], prepared["agents"][0]["stages"]
        )
        result, seen = self.node_run(
            Path(prepared["launch_script"]).read_text(),
            "unused",
            launched_at=int(time.time() * 1000),
        )
        self.assertEqual(
            (result.returncode, result.stdout.splitlines()[0], seen),
            (
                1,
                f"DELEGATED_EXECUTOR_NOT_RUN: run `{runner}` first; it starts and "
                "waits for the Codex executors and renders this script",
                [],
            ),
        )
        self.assertEqual(self.executor_count(), None)

    @unittest.skipUnless(shutil.which("node"), "Node runs the generated Workflow")
    def test_run_wave_starts_every_executor_then_renders_each_integrator(self):
        prepared = self.direct()
        with patch.dict(
            os.environ, {"FIXTURE_EXEC_SLEEP": "2", "FIXTURE_CREATE_DELIVERY": "1"}
        ):
            code, result = self.run_wave(prepared)
        self.assertEqual(
            (code, [row["state"] for row in result["workstreams"]]),
            (0, ["ready", "ready"]),
            result,
        )
        prefixes = [spec["prefix"] for _, spec in self.specs(prepared)]
        started = [Path(prefix + ".started").stat().st_mtime for prefix in prefixes]
        published = [Path(prefix + ".out").stat().st_mtime for prefix in prefixes]
        self.assertLess(max(started), min(published))
        script = Path(result["launch_script"]).read_text()
        pipelines, returns, failures = self.rendered(script)
        self.assertEqual(
            ([[stage["role"] for stage in p] for p in pipelines], returns, failures),
            ([["integrator", "fix"]] * 2, [None, None], [False, False]),
        )
        run, seen = self.node_run(
            script, "REMEASUREMENT=PASS", launched_at=int(time.time() * 1000)
        )
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        integrators = [agent["stages"][0] for agent in prepared["agents"]]
        # Each integrator starts on its own prompt: no `.out` text is relayed.
        self.assertEqual(
            (
                sorted(json.loads(run.stdout.splitlines()[0])),
                sorted(o["label"] for o in seen),
            ),
            (
                sorted(s["prompt"] for s in integrators),
                sorted(s["label"] for s in integrators),
            ),
        )
        # A re-run neither starts an executor nor copies its brief again.
        executed = self.executor_count()
        copied = [Path(prefix + ".brief.txt").stat().st_mtime_ns for prefix in prefixes]
        rerun_code, rerun = self.run_wave(prepared)
        self.assertEqual(
            (
                rerun_code,
                [row["state"] for row in rerun["workstreams"]],
                self.executor_count(),
                [Path(prefix + ".brief.txt").stat().st_mtime_ns for prefix in prefixes],
            ),
            (0, ["ready", "ready"], executed, copied),
        )

    def test_a_dead_wrapper_is_failed_with_one_not_completed_receipt(self):
        prepared = self.direct()
        (_, dead), (_, ready) = self.specs(prepared)
        self.publish(ready)
        shutil.copyfile(dead["brief_source"], dead["stdin"])
        ended = subprocess.run(
            [sys.executable, "-c", "import os; print(os.getpid())"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        Path(dead["prefix"] + ".started").write_text(ended + "\n")
        publish = subject._publish
        calls = []

        def counted(path, data):
            if Path(path).parent.name != "reports":
                calls.append(Path(path).name)
            publish(path, data)

        with patch.object(subject, "_publish", counted):
            outcomes = [self.run_wave(prepared) for _ in range(2)]
        prefix = dead["prefix"]
        self.assertEqual(
            [
                (code, [row["state"] for row in result["workstreams"]])
                for code, result in outcomes
            ],
            [(1, ["failed", "ready"])] * 2,
        )
        self.assertEqual(calls, ["codex-A.out", "codex-A.done"])
        gone_report = (
            Path(prefix).parent / "reports" / (Path(dead["record"]).stem + ".md")
        )
        self.assertEqual(gone_report.read_bytes(), Path(prefix + ".out").read_bytes())
        self.assertEqual(
            [p.name for p in gone_report.parent.iterdir()], [gone_report.name]
        )
        self.assertEqual(
            Path(prefix + ".out").read_text(),
            subject._not_completed(
                prefix,
                f"wrapper process {ended} ended without publishing {prefix}.done",
            ),
        )
        self.assertEqual(
            outcomes[0][1]["workstreams"][0]["reason"],
            "DELEGATED_RETURN_INCOMPLETE: missing or ambiguous CODEX-MODEL",
        )
        self.assertEqual(self.executor_count(), None)

    def test_the_read_only_commands_never_copy_a_report(self):
        prepared = self.direct()
        (spec_path, spec), _ = self.specs(prepared)
        self.publish(spec)
        run_dir = spec_path.parent
        before = sorted(str(p.relative_to(run_dir)) for p in run_dir.rglob("*"))
        with redirect_stdout(io.StringIO()):
            subject.status(spec_path)
            subject.wait(spec_path, 1)
        after = sorted(str(p.relative_to(run_dir)) for p in run_dir.rglob("*"))
        self.assertEqual(
            (after, [p for p in after if p.startswith("reports/")]), (before, [])
        )

    def test_a_binding_failure_names_rebind_and_renders_after_it(self):
        prepared = self.direct()
        (bound, spec), (_, ready) = self.specs(prepared)
        self.publish(ready)
        with patch.dict(os.environ, {"FIXTURE_CREATE_DELIVERY": "1"}):
            WorkflowCodexTests.failed_binding(self, bound, spec)
        code, result = self.run_wave(prepared)
        rebind = shlex.join(
            [
                sys.executable,
                str(Path(subject.__file__).resolve()),
                "rebind",
                "--spec",
                str(bound.resolve()),
            ]
        )
        self.assertEqual(
            (code, result["workstreams"][0]["state"], result["workstreams"][0]["next"]),
            (1, "failed", f"run `{rebind}`, then re-run `{self.runner(prepared)}`"),
        )
        subject.rebind(bound)
        code, result = self.run_wave(prepared)
        pipelines, _, _ = self.rendered(Path(result["launch_script"]).read_text())
        self.assertEqual(
            (
                code,
                [row["state"] for row in result["workstreams"]],
                len(pipelines),
                self.executor_count(),
            ),
            (0, ["ready", "ready"], 2, "1"),
        )

    def test_an_empty_delivery_is_no_delivery_and_all_measure_only_ready(self):
        prepared = self.direct()
        (_, empty), (_, measured) = self.specs(prepared)
        self.publish(empty, delivery="[]")
        self.publish(measured, delivery="[]", suffix=" — measure-only")
        code, result = self.run_wave(prepared)
        self.assertEqual(
            (code, [(row["state"], row["next"]) for row in result["workstreams"]][0]),
            (0, ("no_delivery", subject.NO_DELIVERY_NEXT)),
        )
        self.assertEqual(result["workstreams"][1]["state"], "ready")
        pipelines, _, _ = self.rendered(Path(result["launch_script"]).read_text())
        self.assertEqual(
            [stage["prompt"] for stage in pipelines[0]],
            [stage["prompt"] for stage in prepared["agents"][1]["stages"]],
        )

    @unittest.skipUnless(shutil.which("node"), "Node runs the generated Workflow")
    def test_an_executor_failure_starts_fix_and_a_clean_pass_ends_without_it(self):
        prepared = self.direct()
        (_, failed), (_, blocked) = self.specs(prepared)
        fixes = [agent["stages"][1]["label"] for agent in prepared["agents"]]
        integrators = [agent["stages"][0]["label"] for agent in prepared["agents"]]
        # B-8 OP-01: a `FAILED` card whose re-runs pass ends without `fix`; a
        # `blocked` executor, rendered apart from it, still starts `fix`.
        for receipts, integrated, requires, rendered, labels in (
            (
                ("FAILED", "complete", "OK", "blocked"),
                "REMEASUREMENT=PASS",
                [True, True],
                [True, "blocked"],
                integrators + fixes[1:],
            ),
            (
                ("OK", "complete", "OK", "complete"),
                "REMEASUREMENT=FAIL",
                [False, False],
                [False, False],
                integrators + fixes,
            ),
            (
                ("OK", "complete", "OK", "complete"),
                "REMEASUREMENT=PASS",
                [False, False],
                [False, False],
                integrators,
            ),
        ):
            with self.subTest(receipts=receipts, integrator=integrated):
                self.publish(failed, receipts[0], state=receipts[1])
                self.publish(blocked, receipts[2], state=receipts[3])
                code, result = self.run_wave(prepared)
                script = Path(result["launch_script"]).read_text()
                run, seen = self.node_run(
                    script, integrated, launched_at=int(time.time() * 1000)
                )
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                self.assertEqual(
                    (
                        code,
                        [row["executor_requires_fix"] for row in result["workstreams"]],
                        self.rendered(script)[2],
                        sorted(o["label"] for o in seen),
                    ),
                    (0, requires, rendered, sorted(labels)),
                )

    def test_a_native_writer_in_the_launch_input_renders_beside_the_pipeline(self):
        prepared = self.direct()
        for _, spec in self.specs(prepared):
            self.publish(spec)
        launch_input = Path(prepared["launch_input"])
        launch = json.loads(launch_input.read_text())
        native = {
            "name": "Agent 9",
            "label": "native writer",
            "cards": ["IMPL-9"],
            "prompt": "Read the native brief.",
            "model": "claude-sonnet-5-6",
            "effort": "high",
            "model_evidence": claude_models.capture(self.claude_catalogue),
        }
        launch["agents"].append(native)
        launch_input.write_text(json.dumps(launch))
        code, result = self.run_wave(prepared)
        script = Path(result["launch_script"]).read_text()
        pipelines, _, failures = self.rendered(script)
        cards = json.loads(
            re.search(r"^const PIPELINE_CARDS = (.*);$", script, re.M).group(1)
        )
        self.assertEqual(
            (
                code,
                [[stage["role"] for stage in p] for p in pipelines],
                failures,
                cards,
            ),
            (
                0,
                [["writer"], ["integrator", "fix"], ["integrator", "fix"]],
                [False, False, False],
                [["IMPL-9"], *[agent["cards"] for agent in prepared["agents"]]],
            ),
        )
        self.assertEqual(pipelines[0][0]["prompt"], native["prompt"])

    def test_a_bounded_wait_exits_75_and_keeps_the_guard(self):
        prepared = self.direct()
        (_, running), (_, ready) = self.specs(prepared)
        self.publish(ready)
        shutil.copyfile(running["brief_source"], running["stdin"])
        Path(running["prefix"] + ".started").write_text(f"{os.getpid()}\n")
        guard = Path(prepared["launch_script"]).read_bytes()
        code, result = self.run_wave(prepared, max_wait_seconds=0.2)
        self.assertEqual(
            (
                code,
                [row["state"] for row in result["workstreams"]],
                result["launch_workflow_needed"],
            ),
            (75, ["running", "finished"], False),
        )
        self.assertEqual(Path(prepared["launch_script"]).read_bytes(), guard)
        self.assertEqual(self.executor_count(), None)

    @unittest.skipUnless(shutil.which("node"), "Node runs the generated Workflow")
    def test_nothing_runnable_writes_a_refusing_stub(self):
        prepared = self.direct()
        for _, spec in self.specs(prepared):
            self.publish(spec, delivery="[]")
        code, result = self.run_wave(prepared)
        run, seen = self.node_run(
            Path(result["launch_script"]).read_text(),
            "unused",
            launched_at=int(time.time() * 1000),
        )
        self.assertEqual(
            (code, result["launch_workflow_needed"], run.stdout.splitlines()[0], seen),
            (
                0,
                False,
                "DELEGATED_NOTHING_TO_LAUNCH: run-wave found no ready workstream; "
                "Agent 1: no_delivery; Agent 2: no_delivery",
                [],
            ),
        )

    def test_run_wave_refuses_a_launcher_run_and_keeps_its_script(self):
        historical = self.prepare()
        script = Path(historical["launch_script"]).read_bytes()
        with self.assertRaises(ValueError) as refused:
            self.run_wave(historical)
        self.assertEqual(
            (
                str(refused.exception),
                "executor_runner" in historical,
                Path(historical["launch_script"]).read_bytes(),
            ),
            (
                "DELEGATED_EXECUTOR_INPUT: run-wave drives only delegated workstreams "
                "prepared without a launcher; launch this run's own script",
                False,
                script,
            ),
        )

    def test_run_wave_refuses_a_native_run_and_absent_evidence(self):
        prepared = self.direct()
        script = Path(prepared["launch_script"]).read_bytes()
        launch_input = Path(prepared["launch_input"])
        kept = launch_input.read_text()
        refusals = []
        for catalogue, agents in (
            (self.claude_catalogue, []),
            (self.directory / "absent.json", None),
        ):
            if agents is not None:
                launch_input.write_text(
                    json.dumps({**json.loads(kept), "agents": agents})
                )
            try:
                subject.run_wave(Path(prepared["run_dir"]), catalogue=catalogue)
            except ValueError as error:
                refusals.append(str(error).split(":")[0])
            launch_input.write_text(kept)
        self.assertEqual(
            (refusals, Path(prepared["launch_script"]).read_bytes()),
            (["DELEGATED_EXECUTOR_INPUT", "CLAUDE_MODEL_EVIDENCE_REQUIRED"], script),
        )
        self.assertEqual(self.executor_count(), None)

    def test_run_wave_help_exits_zero_in_script_mode(self):
        result = subprocess.run(
            [
                sys.executable,
                str(fixtures.ROOT / "tools/workflow_codex.py"),
                "run-wave",
                "--help",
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
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_resume_starts_a_direct_run_at_integrator(self):
        prepared = self.direct()
        (spec_path, spec), _ = self.specs(prepared)
        refusals = []
        for status, delivery in (
            ("OK", '["a.py"]'),
            ("FAILED", '["a.py"]'),
            ("OK", "[]"),
        ):
            self.publish(spec, status, delivery=delivery)
            try:
                path = subject.resume_workflow(
                    spec_path, catalogue=self.claude_catalogue
                )
            except ValueError as error:
                refusals.append(str(error))
                continue
            pipelines, returns, failures = self.rendered(path.read_text())
            self.assertEqual(
                (path.name, [s["role"] for s in pipelines[0]], returns, failures),
                (
                    "codex-A.resume-integrator-through-fix.workflow.js",
                    ["integrator", "fix"],
                    [None],
                    [status == "FAILED"],
                ),
            )
        with self.assertRaises(ValueError) as unknown:
            subject.resume_workflow(
                spec_path, from_role="launcher", catalogue=self.claude_catalogue
            )
        self.assertEqual(
            (refusals, str(unknown.exception)),
            (
                ["DELEGATED_NO_DELIVERY: later stages cannot resume"],
                "DELEGATED_RESUME_INPUT: unknown workflow stage",
            ),
        )

    def test_resume_starts_a_historical_run_at_its_launcher(self):
        historical = self.prepare()
        kept = Path(historical["agents"][0]["workflow_executor"])
        path = subject.resume_workflow(kept, catalogue=self.claude_catalogue)
        pipelines, returns, _ = self.rendered(path.read_text())
        self.assertEqual(
            (path.name, [s["role"] for s in pipelines[0]], returns),
            (
                "codex-A.resume-launcher-through-fix.workflow.js",
                ["launcher", "integrator", "fix"],
                [None],
            ),
        )


class MixedWaveEvidenceTests(DelegatedRunFixture):
    """A native writer beside direct executors is rendered with the evidence run-wave captured."""

    direct = DirectRunnerTests.direct
    run_wave = DirectRunnerTests.run_wave
    rendered = staticmethod(DirectRunnerTests.rendered)

    def mixed(self, **native):
        """A direct run plus a native writer carrying prepare-time evidence, then a fresher catalogue."""
        prepared = self.direct()
        launch = Path(prepared["launch_input"])
        data = json.loads(launch.read_text())
        catalogue = json.loads(self.claude_catalogue.read_text())
        fresh = catalogue["staleAt"] + 3600000
        self.claude_catalogue.write_text(
            json.dumps(
                {
                    **catalogue,
                    "fetchedAt": catalogue["fetchedAt"] + 1000,
                    "staleAt": fresh,
                }
            )
        )
        stage = data["agents"][0]["stages"][0]
        writer = {
            "label": "native",
            "model": stage["model"],
            "effort": stage["effort"],
            "prompt": "native",
            "model_evidence": stage["model_evidence"],
            "cards": [],
            **native,
        }
        data["agents"].insert(0, writer)
        launch.write_text(json.dumps(data))
        return prepared, launch, fresh

    def test_a_native_writer_is_rendered_with_the_fresher_expiry(self):
        prepared, launch, fresh = self.mixed()
        before = launch.read_bytes()
        code, result = self.run_wave(prepared)
        pipelines, _, _ = self.rendered(Path(result["launch_script"]).read_text())
        self.assertEqual(
            (
                code,
                pipelines[0][0]["label"],
                pipelines[0][0]["expires"],
                launch.read_bytes(),
            ),
            (0, "native", fresh, before),
        )

    def test_a_native_writer_the_fresh_catalogue_does_not_admit_refuses(self):
        prepared, _, _ = self.mixed(model="claude-sonnet-5")
        script = Path(prepared["launch_script"])
        before = script.read_bytes()
        with self.assertRaisesRegex(Exception, "CLAUDE_MODEL_NOT_NEWEST"):
            self.run_wave(prepared)
        self.assertEqual(script.read_bytes(), before)

    def test_collect_refuses_a_spec_that_is_not_a_mapping(self):
        path = Path(self.direct()["run_dir"]) / ("agents" + subject.SPEC_SUFFIX)
        for text in ("[]", '"agents"', "\xff\xfe"):
            with self.subTest(text=text):
                path.write_bytes(text.encode("latin-1"))
                with self.assertRaisesRegex(ValueError, "DELEGATED_EXECUTOR_INPUT"):
                    subject.collect(path)


#: The pair every stage of `CleanRemeasurementFixSkipTests` declares.
CLEAN_PAIR = {"model": "claude-sonnet-5-6", "effort": "high"}


def _stage_briefs_for_test(*, include_launcher=False) -> dict[str, str]:
    with tempfile.TemporaryDirectory() as directory:
        run_dir = Path(directory)
        agent = SimpleNamespace(
            label="Agent 1 — Workstream A",
            workstream="A",
            files=("src/alpha_owned.py",),
            plan=SimpleNamespace(
                name="Agent 1",
                assigned_tier="high",
                start_profile="default",
                cards=("IMPL-1",),
            ),
        )
        spec = {
            "prefix": str(run_dir / "codex-A"),
            "stdin": str(run_dir / "codex-A.brief.txt"),
            "brief_source": str(run_dir / "codex-A.generated.txt"),
            "worktree": str(run_dir / "worktree"),
            "base": "b" * 40,
            "guide": str(run_dir / "guide.md"),
            "cards": ["IMPL-1"],
            "interpreter": sys.executable,
            "model": "gpt-6-luna",
            "effort": "max",
        }
        stages = subject.stages(
            agent=agent,
            spec=spec,
            spec_path=run_dir / "codex-A.launch.json",
            model_evidence=integrity.model_evidence(),
            toolkit=fixtures.ROOT,
            write=True,
            include_launcher=include_launcher,
        )
        return {
            stage["role"]: Path(stage["brief"]).read_text(encoding="utf-8")
            for stage in stages
        }


def _integrator_prompt_for_test() -> str:
    return _stage_briefs_for_test()["integrator"]


class CleanRemeasurementFixSkipTests(unittest.TestCase):
    """B-8 OP-01: a `FAILED` card the integrator's re-runs pass starts no `fix`."""

    @staticmethod
    def labels(roles, initial, responses):
        """The stage labels a rendered pipeline runs on Node, given each stage's return."""
        stages = [
            {
                **CLEAN_PAIR,
                "role": role,
                "label": f"{role}:clean",
                "model_evidence": {},
                "prompt": role,
            }
            for role in roles
        ]
        with (
            patch("tools.claude_models.require_pair"),
            patch("tools.claude_models.expires_at", return_value=3_000_000_000_000),
        ):
            script = subject.render_workflow(
                guide=Path("guide.md"),
                wave=1,
                agents=[{"cards": ["IMPL-1"], "stages": stages}],
                initial_executor_failures=None if initial is None else [initial],
            )
        harness = (
            "const args = {launchedAt: 1000000000000};\n"
            "const phase = () => {};\n"
            "const parallel = (tasks) => Promise.all(tasks.map((task) => task()));\n"
            f"const responses = {json.dumps(responses)}; let index = 0; const seen = [];\n"
            "const agent = async (prompt, options) => { seen.push(options.label); return responses[index++]; };\n"
            "(async () => {\n"
            + script.replace("export const meta =", "const meta =")
            + "\n})().then(() => console.log(JSON.stringify(seen)))"
            ".catch((error) => { console.error(error); process.exitCode = 1; });\n"
        )
        result = subprocess.run(["node", "-e", harness], capture_output=True, text=True)
        if result.returncode != 0:
            raise AssertionError(result.stderr + result.stdout)
        return [label.split(":")[0] for label in json.loads(result.stdout)]

    @unittest.skipUnless(shutil.which("node"), "Node runs the generated Workflow")
    def test_a_direct_pipeline_skips_fix_only_after_a_clean_pass(self):
        direct = ["integrator", "fix"]
        for initial, integrated, expected in (
            (True, "REMEASUREMENT=PASS", ["integrator"]),
            (True, "REMEASUREMENT=FAIL", direct),
            ("blocked", "REMEASUREMENT=PASS", direct),
            (True, "integrated", direct),
            (False, "integrated", ["integrator"]),
        ):
            with self.subTest(initial=initial, integrated=integrated):
                self.assertEqual(
                    self.labels(direct, initial, [integrated, "fixed"]), expected
                )

    @unittest.skipUnless(shutil.which("node"), "Node runs the generated Workflow")
    def test_a_launcher_pipeline_reads_blocked_apart_from_failed_cards(self):
        def relay(final):
            return LAUNCHER_RETURN.replace("complete\n", final + "\n", 1)

        roles = ["launcher", "integrator", "fix"]
        for final, integrated, expected in (
            (
                "IMPL-1: FAILED\nTerminal state: complete",
                "REMEASUREMENT=PASS",
                roles[:2],
            ),
            ("IMPL-1: FAILED\nTerminal state: blocked", "REMEASUREMENT=PASS", roles),
            ("IMPL-1: FAILED\nTerminal state: complete", "integrated", roles),
        ):
            with self.subTest(final=final, integrated=integrated):
                self.assertEqual(
                    self.labels(roles, None, [relay(final), integrated, "fixed"]),
                    expected,
                )
        no_block = LAUNCHER_RETURN.split("CODEX-FINAL-BEGIN")[0]
        self.assertEqual(
            self.labels(roles, None, [no_block, "REMEASUREMENT=PASS", "fixed"]), roles
        )

    def test_the_close_receipt_carries_the_executor_state_and_the_remeasurement(self):
        with tempfile.TemporaryDirectory(
            dir=evidence_retention.provision_kind(fixtures.ROOT, "scratch")
        ) as directory:
            agent, _ = integrity._close_fixture(
                Path(directory),
                "IMPL-8: FAILED — the sandbox refused `ps`\nTerminal state: complete",
            )
            prefix = subject.read_spec(Path(agent["workflow_executor"]))["prefix"]
            Path(prefix + ".integrator-return.txt").write_text(
                "re-ran it\nREMEASUREMENT=PASS\n", encoding="utf-8"
            )
            closed = subject.close_receipts({"agents": [agent]})
        self.assertEqual(closed.refusals, [])
        receipt = closed[0]
        self.assertEqual(
            (
                receipt["failed_cards"],
                receipt["terminal_state"],
                receipt["remeasurement"],
                receipt["integration_rows"],
            ),
            (
                ["IMPL-8"],
                "complete",
                "PASS",
                [
                    {"card": "IMPL-8", "kind": "test", "exit": 0},
                    {"card": "IMPL-8", "kind": "reading", "exit": 0},
                ],
            ),
        )
        self.assertEqual(
            wave_driver._delegated_unfixed_failed_cards(
                {"delegated_execution": [receipt]}
            ),
            [],
        )

    def test_the_integrator_brief_re_runs_a_failed_card_s_checks(self):
        prompt = _integrator_prompt_for_test()
        sentences = re.split(r"(?<=\. )", prompt)
        kept = next(
            index
            for index, sentence in enumerate(sentences)
            if sentence.startswith("Re-run each test the executor return lists")
        )
        ending = next(
            index
            for index, sentence in enumerate(sentences)
            if sentence.startswith("End your return with exactly one line")
        )
        self.assertEqual(
            (sentences[kept + 1], "".join(sentences[ending : ending + 2])),
            (
                "Re-run each failing check the executor return names for a `FAILED` "
                "card the same way. ",
                "End your return with exactly one line, `REMEASUREMENT=FAIL` if any "
                "re-run check exited non-zero, missed its card's expectation or was not "
                "run, or the executor is `blocked`, else `REMEASUREMENT=PASS`. A "
                "`blocked` executor or the FAIL line starts the fix stage; a passing "
                "`FAILED` card does not. ",
            ),
        )


class RemeasurementPassClauseTests(unittest.TestCase):
    def test_integrator_brief_places_the_pass_clause_after_the_pinned_pair(self):
        prompt = _integrator_prompt_for_test()
        sentences = re.split(r"(?<=\. )", prompt)
        pinned_pair_end = next(
            index
            for index, sentence in enumerate(sentences)
            if sentence.startswith(
                "A `blocked` executor or the FAIL line starts the fix stage;"
            )
        )
        clause = (
            "`REMEASUREMENT=PASS` after an executor-declared `FAILED` card is legal "
            "only when `.integration.md` records a `test` row with `Exit` 0 for each "
            "such card and no row with a non-zero `Exit`; otherwise end with "
            "`REMEASUREMENT=FAIL` — the rule `cleared()` applies."
        )
        self.assertEqual(sentences[pinned_pair_end + 1], clause + " ")
        self.assertEqual(prompt.count(clause), 1)


class RevertProbeRuleTests(unittest.TestCase):
    def test_integrator_rule_is_once_and_follows_the_pass_clause(self):
        prompt = _integrator_prompt_for_test()
        clause = (
            "`REMEASUREMENT=PASS` after an executor-declared `FAILED` card is legal "
            "only when `.integration.md` records a `test` row with `Exit` 0 for each "
            "such card and no row with a non-zero `Exit`; otherwise end with "
            "`REMEASUREMENT=FAIL` — the rule `cleared()` applies."
        )
        rule = (
            "The sole exception to no negative control is when a card's Definition of Done "
            "explicitly names a `revert-probe` (a revert or mutation probe): revert its change "
            "in a disposable copy, run its named test once, and record a `control` row with "
            "non-zero `Exit`; `Exit` 0 means the test cannot fail on revert, misses the "
            "expectation, and ends the return with `REMEASUREMENT=FAIL`. "
            "Non-zero `control` `Exit` never counts against `REMEASUREMENT=PASS`; every other "
            "card gets no probe."
        )
        self.assertEqual(prompt.count("`revert-probe`"), 1)
        self.assertEqual(
            prompt.count(
                clause
                + " "
                + rule
                + "\nReturn the card commits, table path and unresolved claims."
            ),
            1,
        )

    def test_only_integrator_brief_has_rule_and_copy_instructions_stay_once(self):
        briefs = _stage_briefs_for_test(include_launcher=True)
        self.assertEqual(
            {
                role: briefs[role].count("`revert-probe`")
                for role in ("launcher", "integrator", "fix")
            },
            {"launcher": 0, "integrator": 1, "fix": 0},
        )
        instructions = (
            "git clone --shared",
            "never copy",
            "vendor",
            "remove every disposable",
        )
        self.assertEqual(
            [
                briefs["integrator"].lower().count(instruction)
                for instruction in instructions
            ],
            [1, 1, 1, 1],
        )

    def test_op_05_reading_finds_the_rule_in_stages_source(self):
        reading = (
            "import pathlib as P,sys;sys.path.insert(0,'.');from markdown_it import "
            "MarkdownIt;from tools import workflow_codex as WC;import inspect;"
            "src=inspect.getsource(WC.stages);C={c.content for t in MarkdownIt().parse(src) "
            "if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};"
            "print({'revert-probe'}.issubset(C))"
        )
        result = subprocess.run(
            [sys.executable, "-c", reading],
            cwd=fixtures.ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(result.stdout.strip(), "True")

    def test_cleared_ignores_control_exit_but_still_requires_failed_card_tests(self):
        def row(card, kind, exit_code):
            return {"card": card, "kind": kind, "exit": exit_code}

        self.assertEqual(
            [
                subject.cleared(
                    "PASS",
                    [row("IMPL-1", "test", 0), row("IMPL-2", "control", 1)],
                    ["IMPL-1"],
                ),
                subject.cleared("PASS", [row("IMPL-1", "test", 1)], ["IMPL-1"]),
                subject.cleared("PASS", [row("IMPL-1", "control", 1)], ["IMPL-1"]),
                subject.cleared("FAIL", [row("IMPL-1", "test", 0)], ["IMPL-1"]),
            ],
            [True, False, False, False],
        )


if __name__ == "__main__":
    unittest.main()
