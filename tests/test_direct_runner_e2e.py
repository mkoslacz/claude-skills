"""Drive a direct-runner delegated wave through the real command-line chain.

`wave_driver.py prepare` writes the guard script, `workflow_codex.py run-wave` starts
the executors and renders the script, Node runs it, then `wave_driver.py retain` and
`close-round` close the round. Only the Codex binary and the Claude stages are fixtures.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
import unittest
from pathlib import Path
from typing import Any

from tests import test_delivery_flow_e2e as flow
from tests import test_workflow_codex as workflow
from tests.gate_scope import WHOLE_TREE_SCOPE, gate_scope
from tools import claude_models, workflow_codex as subject

ROOT = flow.ROOT
SESSION = "00000000-0000-4000-8000-000000000001"
CYCLE_INVOCATION = f"claude-code:{SESSION}"
DECISION = "docs/cycle-state/fixture-executor-decisions.md#E-01"
#: The file the fake executor writes into a card's worktree.
DELIVERY = {"IMPL-1": "src/a.py", "IMPL-2": "src/b.py"}
NODE = unittest.skipUnless(shutil.which("node"), "Node runs the generated Workflow")

#: What turns the shared fake into one a concurrent wave can use: each exec names its
#: own thread and rollout after its worktree, and delivers the file `FIXTURE_DELIVERY`
#: maps that worktree to. Each fragment must occur once in the fake.
FAKE_EDITS = (
    (
        "cwd=args[args.index('-C')+1]\n",
        "cwd=args[args.index('-C')+1]\n"
        "thread='fixture-thread-'+pathlib.Path(cwd).name\n"
        "target=json.loads(os.environ.get('FIXTURE_DELIVERY','{}')).get(pathlib.Path(cwd).name)\n"
        "if target: (pathlib.Path(cwd)/target).write_text('VALUE = 1\\n')\n",
    ),
    ("(home/'rollout.jsonl').write_text(", "(home/(thread+'.jsonl')).write_text("),
    ("{'id':'fixture-thread','cwd':cwd", "{'id':thread,'cwd':cwd"),
    ("'thread_id':'fixture-thread'}", "'thread_id':thread}"),
    (
        "result={'thread':{'id':'fixture-thread','path':str(home/'rollout.jsonl')}}",
        "thread=message['params']['threadId']; "
        "result={'thread':{'id':thread,'path':str(home/(thread+'.jsonl'))}}",
    ),
)


def delivering_codex(path: Path) -> Path:
    """The `test_workflow_codex` fake executor, one thread and rollout per worktree."""
    binary = workflow.fake_codex(path)
    text = binary.read_text(encoding="utf-8")
    for old, new in FAKE_EDITS:
        if text.count(old) != 1:
            raise AssertionError(f"the fake executor no longer holds {old!r} once")
        text = text.replace(old, new)
    binary.write_text(text, encoding="utf-8")
    return binary


@gate_scope(WHOLE_TREE_SCOPE)
class DirectRunnerE2ETests(flow.DeliveryFlowFixture):
    """Each test prepares its own run; none relies on another's order."""

    def setUp(self) -> None:
        super().setUp()
        self.codex = delivering_codex(self.directory / "codex")
        self._rewrite_plan(both_in_wave_one=True)
        self._write_executor_act()
        self.environment = {**os.environ, "PLUMBRULE_CODEX_BINARY": str(self.codex)}

    def prepare_direct(
        self,
        path: str,
        run_id: str,
        *,
        cards: str | None = None,
        refusal: tuple[int, str] | None = None,
    ) -> dict[str, Any]:
        """The real `prepare` CLI with an executor act and no historical keyword."""
        budget = self.directory / f"{run_id}-execution-budget.json"
        budget.write_text(
            json.dumps(
                {
                    "record": self.ledger,
                    "feedback": "initial",
                    "kind": "planned",
                    "cycle": 0,
                    "dispatch": run_id,
                }
            ),
            encoding="utf-8",
        )
        arguments = [
            "prepare",
            self.guide,
            "1",
            flow.git(self.root, "rev-parse", "HEAD"),
            "--root",
            str(self.root),
            "--records-root",
            str(self.records),
            "--run-id",
            run_id,
            "--toolkit",
            str(ROOT),
            "--execution-budget",
            str(budget),
            "--claude-catalogue",
            str(self.claude_catalogue),
            "--install-command",
            "none",
            "--json",
            "--executor-choice",
            DECISION,
            "--cycle-invocation",
            CYCLE_INVOCATION,
            "--orchestrator-runtime",
            "claude-code",
        ]
        if cards is not None:
            arguments.extend(["--cards", cards])
        return self.step(
            path,
            "prepare",
            "wave_driver.py",
            *arguments,
            refusal=refusal,
            environment=self.environment,
        )

    def specs(self, prepared: dict[str, Any]) -> list[tuple[Path, dict[str, Any]]]:
        return [
            (
                Path(agent["workflow_executor"]),
                subject.read_spec(Path(agent["workflow_executor"])),
            )
            for agent in prepared["agents"]
        ]

    def run_wave(
        self,
        prepared: dict[str, Any],
        deliver: tuple[str, ...] = ("IMPL-1", "IMPL-2"),
        **environment: str,
    ) -> tuple[int, dict[str, Any], str]:
        """The real `run-wave` CLI: its exit status, JSON result and stderr.

        `deliver` names the cards whose executors write their file.
        """
        delivery = {
            Path(spec["worktree"]).name: DELIVERY[spec["cards"][0]]
            for _, spec in self.specs(prepared)
            if spec["cards"][0] in deliver
        }
        completed = subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools" / "workflow_codex.py"),
                "run-wave",
                "--run-dir",
                prepared["run_dir"],
                "--poll-seconds",
                "0.05",
                "--claude-catalogue",
                str(self.claude_catalogue),
            ],
            cwd=self.root,
            env=flow.child_environment(
                {
                    **self.environment,
                    "FIXTURE_DELIVERY": json.dumps(delivery),
                    **environment,
                }
            ),
            capture_output=True,
            text=True,
            check=False,
        )
        return completed.returncode, json.loads(completed.stdout), completed.stderr

    def node_run(self, script_path: str, response: str) -> tuple[int, list[str], Any]:
        """The script on Node: its exit status, first output lines and agent options."""
        result, seen = workflow.DelegatedRunFixture.node_run(
            self,
            Path(script_path).read_text(encoding="utf-8"),
            response,
            launched_at=int(time.time() * 1000),
        )
        return result.returncode, result.stdout.splitlines(), seen

    def stage_transcripts(
        self,
        prepared: dict[str, Any],
        *,
        stages: tuple[str, ...] = ("integrator",),
        session: str = SESSION,
        only: tuple[str, ...] | None = None,
    ) -> list[str]:
        """One Workflow directory per stage the script ran, as `--workflow-dir` arguments."""
        arguments: list[str] = []
        for agent in prepared["agents"]:
            for stage in agent["stages"]:
                if stage["role"] not in stages or (only and agent["name"] not in only):
                    continue
                directory = (
                    self.directory
                    / f"workflow-{agent['name']}-{stage['role']}".replace(" ", "-")
                )
                arguments.extend(("--workflow-dir", str(directory)))
                if directory.exists():
                    continue
                self._workflow_transcript(
                    stage["prompt"],
                    directory,
                    f"{agent['name']}-{stage['role']}".replace(" ", "-"),
                    assistant_text="fixture stage\nREMEASUREMENT=PASS",
                    model=stage["model"],
                    effort=stage["effort"],
                    session_id=session,
                )
        return arguments

    def integrate(self, prepared: dict[str, Any]) -> None:
        """What a delivering integrator leaves: the executor's commit and its table."""
        for _, spec in self.specs(prepared):
            card, worktree = spec["cards"][0], Path(spec["worktree"])
            flow.git(worktree, "add", "--", DELIVERY[card])
            flow.git(
                worktree,
                "commit",
                "--quiet",
                "--message",
                f"fix: fixture output [{card}]\n\n"
                f"Executed-by: codex {spec['model']} {spec['effort']} (delegated)",
            )
            commit = flow.git(worktree, "rev-parse", "HEAD")
            Path(spec["prefix"] + ".integration.md").write_text(
                "| Card | Kind | Command / reading | Exit | Observed | Commit | Measured at |\n"
                "|---|---|---|---|---|---|---|\n"
                f"| {card} | test | python3 -m unittest tests.test_delivery_flow_e2e | 0 | fixture executor record | {commit} | {commit} |\n"
                f"| {card} | reading | {self.reading} | 0 | fixture reading recorded | none | {commit} |\n",
                encoding="utf-8",
            )

    def close(
        self,
        path: str,
        run_id: str,
        extra: list[str],
        *,
        refusal: tuple[int, str] | None = None,
    ) -> dict[str, Any]:
        """`close-round` for the one wave; the caller says which transcripts it keeps."""
        return self.step(
            path,
            "close-round",
            "wave_driver.py",
            "close-round",
            "1",
            run_id,
            "--gate-command",
            "python3 -m unittest discover",
            "--root",
            str(self.root),
            "--records-root",
            str(self.records),
            "--toolkit",
            str(ROOT),
            *extra,
            refusal=refusal,
        )

    def retain(
        self,
        path: str,
        run_id: str,
        extra: list[str],
        *,
        refusal: tuple[int, str] | None = None,
    ) -> dict[str, Any]:
        return self.step(
            path,
            "retain",
            "wave_driver.py",
            "retain",
            run_id,
            "--records-root",
            str(self.records),
            *extra,
            refusal=refusal,
        )

    @NODE
    def test_a_two_workstream_wave_runs_concurrently_through_close_round(self) -> None:
        prepared = self.prepare_direct("two_workstreams", "two-workstreams")
        guard, lines, seen = self.node_run(prepared["launch_script"], "unused")
        self.assertEqual(
            (guard, lines[0], seen, self.executor_count()),
            (
                1,
                f"DELEGATED_EXECUTOR_NOT_RUN: run `{prepared['executor_runner']}` first; "
                "it starts and waits for the Codex executors and renders this script",
                [],
                None,
            ),
        )
        code, result, _ = self.run_wave(prepared, FIXTURE_EXEC_SLEEP="2")
        self.assertEqual(
            (
                code,
                [row["state"] for row in result["workstreams"]],
                self.executor_count(),
            ),
            (0, ["ready", "ready"], "2"),
        )
        prefixes = [spec["prefix"] for _, spec in self.specs(prepared)]
        started = [Path(prefix + ".started").stat().st_mtime for prefix in prefixes]
        published = [Path(prefix + ".out").stat().st_mtime for prefix in prefixes]
        self.assertLess(max(started), min(published))
        status, lines, seen = self.node_run(
            result["launch_script"], "REMEASUREMENT=PASS"
        )
        integrators = [agent["stages"][0] for agent in prepared["agents"]]
        # Each integrator starts on its own prompt; no `.out` is relayed to it.
        self.assertEqual(
            (
                status,
                sorted(json.loads(lines[0])),
                sorted(option["label"] for option in seen),
                list(Path(prepared["run_dir"]).glob("*.launcher-return.txt")),
            ),
            (
                0,
                sorted(stage["prompt"] for stage in integrators),
                sorted(stage["label"] for stage in integrators),
                [],
            ),
        )
        self.integrate(prepared)
        arguments = self.stage_transcripts(prepared)
        retained = self.retain("two_workstreams", "two-workstreams", arguments)
        self.assertEqual(
            (
                [row["owner"] for row in retained["retained"]],
                sorted(row["owner"] for row in retained["not_run"]),
                retained["owed"],
            ),
            (
                ["Agent 1/integrator", "Agent 2/integrator"],
                ["Agent 1/fix", "Agent 2/fix"],
                [],
            ),
        )
        closed = self.close(
            "two_workstreams",
            "two-workstreams",
            ["--skip", "retain=kept above", *arguments],
        )
        record = json.loads((Path(prepared["run_dir"]) / "close.json").read_text())
        self.assertEqual(
            (
                closed["status"],
                [row["launcher_model"] for row in record["delegated_execution"]],
                record["partial_result"]["status"],
            ),
            ("ok", ["direct-runner", "direct-runner"], "complete"),
        )

    @NODE
    def test_a_rerun_launches_nothing_and_a_rebind_rerun_refreshes_the_script(
        self,
    ) -> None:
        prepared = self.prepare_direct("rerun", "rerun", cards="IMPL-1")
        ((spec_path, spec),) = self.specs(prepared)
        runner = prepared["executor_runner"]
        rebind = shlex.join(
            [
                sys.executable,
                str(ROOT / "tools" / "workflow_codex.py"),
                "rebind",
                "--spec",
                str(spec_path),
            ]
        )
        # Three failed rollout reads leave a published receipt that only `rebind` repairs.
        code, result, _ = self.run_wave(prepared, FIXTURE_THREAD_READ_FAILURES="3")
        failed = (
            code,
            result["workstreams"][0]["state"],
            result["workstreams"][0]["next"],
        )
        stub = self.node_run(result["launch_script"], "unused")[1][0]
        brief = Path(spec["prefix"] + ".brief.txt").stat().st_mtime_ns
        again, _, _ = self.run_wave(prepared)
        self.assertEqual(
            (
                failed,
                stub,
                again,
                self.executor_count(),
                Path(spec["prefix"] + ".brief.txt").stat().st_mtime_ns,
            ),
            (
                (1, "failed", f"run `{rebind}`, then re-run `{runner}`"),
                "DELEGATED_NOTHING_TO_LAUNCH: run-wave found no ready workstream; Agent 1: failed",
                1,
                "1",
                brief,
            ),
        )
        rebound = subprocess.run(
            shlex.split(rebind),
            cwd=self.root,
            env=flow.child_environment(self.environment),
            capture_output=True,
            text=True,
            check=False,
        )
        code, result, _ = self.run_wave(prepared)
        refreshed = Path(result["launch_script"]).read_bytes()
        status, _, seen = self.node_run(result["launch_script"], "REMEASUREMENT=PASS")
        code_again, _, _ = self.run_wave(prepared)
        self.assertEqual(
            (
                rebound.returncode,
                code,
                result["workstreams"][0]["state"],
                status,
                [option["label"] for option in seen],
                code_again,
                Path(result["launch_script"]).read_bytes() == refreshed,
                self.executor_count(),
            ),
            (
                0,
                0,
                "ready",
                0,
                [prepared["agents"][0]["stages"][0]["label"]],
                0,
                True,
                "1",
            ),
        )

    @NODE
    def test_no_delivery_and_all_measure_only_workstreams(self) -> None:
        prepared = self.prepare_direct("no_delivery", "no-delivery")
        _, measured = self.specs(prepared)[1]
        workflow.DirectRunnerTests.publish(
            measured, delivery="[]", suffix=" — measure-only"
        )
        # Agent 1's real executor delivers nothing; Agent 2 reports its card measure-only.
        code, result, _ = self.run_wave(prepared, deliver=())
        status, _, seen = self.node_run(result["launch_script"], "REMEASUREMENT=PASS")
        self.assertEqual(
            (
                code,
                [(row["state"], row.get("next")) for row in result["workstreams"][:1]],
                result["workstreams"][1]["state"],
                status,
                [option["label"] for option in seen],
            ),
            (
                0,
                [("no_delivery", subject.NO_DELIVERY_NEXT)],
                "ready",
                0,
                [prepared["agents"][1]["stages"][0]["label"]],
            ),
        )
        # The all-measure-only `integrator` is owed; the no-delivery stages never ran.
        unrelated = self.stage_transcripts(prepared, stages=("fix",), only=("Agent 2",))
        self.retain(
            "no_delivery",
            "no-delivery",
            unrelated,
            refusal=(
                2,
                "WAVE_DRIVER_RETAIN: Agent 2/integrator needs exactly one completed transcript",
            ),
        )
        retained = self.retain(
            "no_delivery",
            "no-delivery",
            self.stage_transcripts(prepared, only=("Agent 2",)),
        )
        self.assertEqual(
            (
                [row["owner"] for row in retained["retained"]],
                [(row["owner"], row["reason"]) for row in retained["not_run"]],
                retained["owed"],
            ),
            (
                ["Agent 2/integrator"],
                [
                    ("Agent 1/integrator", "DELEGATED_NO_DELIVERY"),
                    ("Agent 1/fix", "DELEGATED_NO_DELIVERY"),
                    ("Agent 2/fix", "the integrator's re-measurement passed"),
                ],
                [],
            ),
        )

    @NODE
    def test_fix_runs_after_an_executor_failure_and_after_a_failed_remeasurement(
        self,
    ) -> None:
        prepared = self.prepare_direct("fix", "fix")
        (_, first), (_, second) = self.specs(prepared)
        labels = sorted(
            stage["label"] for agent in prepared["agents"] for stage in agent["stages"]
        )
        publish = workflow.DirectRunnerTests.publish
        first_fix = next(
            stage["label"]
            for stage in prepared["agents"][0]["stages"]
            if stage["role"] == "fix"
        )
        # A `blocked` state starts `fix` however the integrator ends; a `FAILED`
        # card whose re-runs end `REMEASUREMENT=PASS` (B-8 OP-01) does not.
        publish(first, "FAILED")
        publish(second, "OK", state="blocked")
        code, result, _ = self.run_wave(prepared, deliver=())
        status, _, seen = self.node_run(result["launch_script"], "REMEASUREMENT=PASS")
        executor = (
            code,
            [row["executor_requires_fix"] for row in result["workstreams"]],
            status,
            sorted(option["label"] for option in seen),
        )
        # Retention owes `fix` its transcript, naming the first workstream's while
        # its integrator saved no clearing return, then the blocked one's.
        integrators = self.stage_transcripts(prepared)
        self.retain(
            "fix",
            "fix",
            integrators,
            refusal=(
                2,
                "WAVE_DRIVER_RETAIN: Agent 1/fix needs exactly one completed transcript",
            ),
        )
        Path(first["prefix"] + ".integrator-return.txt").write_text(
            "fixture\nREMEASUREMENT=PASS\n"
        )
        Path(first["prefix"] + ".integration.md").write_text(
            "| Card | Kind | Command / reason | Exit | Observed | Commit | Measured at |\n"
            "|---|---|---|---|---|---|---|\n"
            + "".join(
                f"| {card} | test | ps -p 1 | 0 | PASS | c | c |\n"
                for card in first["cards"]
            )
        )
        self.retain(
            "fix",
            "fix",
            integrators,
            refusal=(
                2,
                "WAVE_DRIVER_RETAIN: Agent 2/fix needs exactly one completed transcript",
            ),
        )
        # A clean executor and an integrator ending `REMEASUREMENT=FAIL` start it too.
        publish(first, "OK")
        publish(second, "OK")
        code, result, _ = self.run_wave(prepared, deliver=())
        status, _, seen = self.node_run(result["launch_script"], "REMEASUREMENT=FAIL")
        remeasured = (
            code,
            [row["executor_requires_fix"] for row in result["workstreams"]],
            status,
            sorted(option["label"] for option in seen),
        )
        for _, spec in self.specs(prepared):
            Path(spec["prefix"] + ".integrator-return.txt").write_text(
                "fixture\nREMEASUREMENT=FAIL\n"
            )
        self.retain(
            "fix",
            "fix",
            integrators,
            refusal=(
                2,
                "WAVE_DRIVER_RETAIN: Agent 1/fix needs exactly one completed transcript",
            ),
        )
        retained = self.retain(
            "fix", "fix", self.stage_transcripts(prepared, stages=("integrator", "fix"))
        )
        self.assertEqual(
            (
                executor,
                remeasured,
                [row["owner"] for row in retained["retained"]],
                retained["owed"],
            ),
            (
                (0, [True, True], 0, [label for label in labels if label != first_fix]),
                (0, [False, False], 0, labels),
                [
                    "Agent 1/integrator",
                    "Agent 1/fix",
                    "Agent 2/integrator",
                    "Agent 2/fix",
                ],
                [],
            ),
        )

    @NODE
    def test_a_mixed_wave(self) -> None:
        guide = self.root / self.guide
        text = guide.read_text(encoding="utf-8")
        mixed = re.sub(
            r"(### IMPL-2:.*?\*\*Reasoning tier:\*\*) standard",
            r"\1 high",
            text,
            count=1,
            flags=re.S,
        ).replace(
            "IMPL-2 \u2014 files: `src/b.py` \u2014 complexity: S \u2014 reasoning: standard",
            "IMPL-2 \u2014 files: `src/b.py` \u2014 complexity: S \u2014 reasoning: high",
        )
        act = self.root / "docs/cycle-state/fixture-executor-decisions.md"
        guide.write_text(mixed, encoding="utf-8")
        act.write_text(
            act.read_text(encoding="utf-8").replace("| all |", "| economy+standard |"),
            encoding="utf-8",
        )
        flow.git(self.root, "add", "--all", "--")
        flow.git(self.root, "commit", "--quiet", "--message", "fixture mixed-tier wave")
        self.prepare_direct(
            "mixed_wave", "mixed-refused", refusal=(2, "WAVE_DRIVER_MIXED_WAVE")
        )
        flow.git(self.root, "revert", "--no-edit", "HEAD")
        prepared = self.prepare_direct("mixed_wave", "mixed-rendered")
        self.run_wave(prepared)
        launch_input = Path(prepared["launch_input"])
        launch = json.loads(launch_input.read_text(encoding="utf-8"))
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
        launch_input.write_text(json.dumps(launch), encoding="utf-8")
        code, result, _ = self.run_wave(prepared)
        status, _, seen = self.node_run(result["launch_script"], "REMEASUREMENT=PASS")
        self.assertEqual(
            (
                (self.records / "mixed-refused").exists(),
                code,
                status,
                sorted(option["label"] for option in seen),
                self.executor_count(),
            ),
            (
                False,
                0,
                0,
                sorted(
                    [
                        native["label"],
                        *(a["stages"][0]["label"] for a in prepared["agents"]),
                    ]
                ),
                "2",
            ),
        )

    def test_a_tampered_done_digest_is_refused(self) -> None:
        prepared = self.prepare_direct("tampered", "tampered")
        self.run_wave(prepared)
        self.integrate(prepared)
        (_, first), _ = self.specs(prepared)
        out = Path(first["prefix"] + ".out")
        out.write_bytes(out.read_bytes() + b"tampered\n")
        code, result, _ = self.run_wave(prepared)
        closed = self.close(
            "tampered",
            "tampered",
            [
                "--skip",
                "retain=Agent 1's receipt is refused",
                *self.stage_transcripts(prepared, only=("Agent 2",)),
            ],
            refusal=(1, ""),
        )
        record = json.loads((Path(prepared["run_dir"]) / "close.json").read_text())
        self.assertEqual(
            (
                code,
                [
                    (row["state"], (row["reason"] or "").split(":")[0])
                    for row in result["workstreams"]
                ],
                closed["handover_refusals"],
                record["partial_result"]["admitted_workstreams"],
                [
                    (row["workstream"], row["reason"].split(":")[0])
                    for row in record["partial_result"]["refusals"]
                ],
            ),
            (
                1,
                [("failed", "DELEGATED_RETURN_INCOMPLETE"), ("ready", "")],
                [
                    "Agent 1 (IMPL-1): DELEGATED_RETURN_INCOMPLETE: completion digest differs"
                ],
                ["Agent 2"],
                [("Agent 1", "DELEGATED_RETURN_INCOMPLETE")],
            ),
        )

    def test_a_missing_integrator_transcript_is_refused(self) -> None:
        prepared = self.prepare_direct("missing", "missing")
        self.run_wave(prepared)
        self.integrate(prepared)
        self.retain(
            "missing",
            "missing",
            self.stage_transcripts(prepared, only=("Agent 2",)),
            refusal=(
                2,
                "WAVE_DRIVER_RETAIN: Agent 1/integrator needs exactly one completed transcript",
            ),
        )
        records = list(
            (self.records / "missing" / "records").glob("*.integrator.jsonl")
        )
        self.assertEqual(records, [])

    def test_a_wrong_session_integrator_transcript_is_refused(self) -> None:
        prepared = self.prepare_direct("wrong_session", "wrong-session")
        self.run_wave(prepared)
        self.integrate(prepared)
        arguments = self.stage_transcripts(
            prepared, session="00000000-0000-4000-8000-0000000000ff"
        )
        self.retain("wrong_session", "wrong-session", arguments)
        closed = self.close(
            "wrong_session",
            "wrong-session",
            ["--skip", "retain=kept above", *arguments],
            refusal=(1, ""),
        )
        failed = next(step for step in closed["steps"] if step["status"] == "failed")
        self.assertEqual(
            (
                closed["status"],
                closed["failed_step"],
                re.findall(r"EXECUTOR_[A-Z]+_[A-Z]+", failed["detail"]),
            ),
            (
                "failed",
                "close:honouring",
                ["EXECUTOR_CHOICE_INVALID", "EXECUTOR_INVOCATION_MISMATCH"],
            ),
        )

    def executor_count(self) -> str | None:
        counter = self.directory / "exec-count"
        return counter.read_text() if counter.exists() else None


class NewDirectRunnerE2ETests(DirectRunnerE2ETests):
    """The same chain over the `docs/plumbrule/` artifact layout."""

    artifact_root = flow.LAYOUT_NEW_ROOT
