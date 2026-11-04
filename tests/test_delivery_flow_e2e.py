"""Drive the public delivery commands against disposable fixture repositories.

All writer and verifier evidence is generated locally; no runtime agent is launched.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from unittest.mock import patch

from tests.claude_model_fixture import write_cache
from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tools import (
    context_packet,
    claude_models,
    evidence_retention,
    gate_depth,
    implementation_authorship,
    report_preflight,
    round_close,
)

ROOT = Path(__file__).resolve().parents[1]


def fixture_parent() -> Path:
    """Keep long-running fixtures out of checkout status and format sweeps."""
    return evidence_retention.provision_kind(ROOT, "scratch")


SOURCE = "docs/audits/fixture-e2e-findings.md"
GUIDE = "docs/impl-guides/fixture-e2e-impl-guide-20261024-0000.md"
GOAL = "docs/impl-guides/fixture-e2e-impl-guide-20261024-0000-goal.md"
PLAN = "docs/impl-guides/review-cycle-fixture-e2e-20261024-0000.md"
PACKAGE_IDENTITY = (
    f"**Goal doc:** `{GOAL}`\n"
    f"**First guide:** `{GUIDE}`\n"
    f"**Parent cycle:** `{PLAN}`\n"
    "**Severity floor:** medium\n"
    "**Start profile:** default\n"
)
READING = (
    f"`{SOURCE}#OP-01` — From the repository root: `python3 -c \"print('fixture')\"`"
)


def git(root: Path, *args: str) -> str:
    completed = subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode:
        raise AssertionError(completed.stderr.strip() or completed.stdout.strip())
    return completed.stdout.strip()


def _new_status_lines(before: str, after: str) -> set[str]:
    return set(after.splitlines()) - set(before.splitlines())


def run_toolkit_step(
    case: unittest.TestCase | None,
    path: str,
    step: str,
    script: str,
    arguments: list[str],
    *,
    cwd: Path,
    refusal: tuple[int, str] | None = None,
    environment: dict[str, str] | None = None,
    expected_status: str = "ok",
) -> dict[str, Any]:
    argv = [sys.executable, str(ROOT / "tools" / script), *arguments]
    completed = subprocess.run(
        argv,
        cwd=cwd,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )
    stderr_lines = (completed.stderr or "").strip().splitlines()
    last_stderr = stderr_lines[-1] if stderr_lines else ""
    outcome = "ok"
    if refusal is None:
        expected_exit = 1 if expected_status == "partial" else 0
        if completed.returncode != expected_exit:
            message = (
                f"{path}/{step}: expected exit {expected_exit}, "
                f"got {completed.returncode}; "
                f"{last_stderr or completed.stdout.strip()}"
            )
            if case is None:
                raise AssertionError(message)
            case.fail(message)
        try:
            payload = json.loads(completed.stdout)
        except ValueError as error:
            message = f"{path}/{step}: expected JSON result; {error}; {last_stderr}"
            if case is None:
                raise AssertionError(message) from error
            case.fail(message)
        if not isinstance(payload, dict):
            message = f"{path}/{step}: expected a JSON object; {last_stderr}"
            if case is None:
                raise AssertionError(message)
            case.fail(message)
        actual_status = payload.get("status")
        if actual_status not in (None, expected_status) or (
            expected_status != "ok" and actual_status != expected_status
        ):
            message = (
                f"{path}/{step}: expected status={expected_status!r}, "
                f"got {actual_status!r}; {last_stderr}"
            )
            if case is None:
                raise AssertionError(message)
            case.fail(message)
    else:
        expected_exit, expected_text = refusal
        if (
            completed.returncode != expected_exit
            or expected_text not in completed.stderr
        ):
            message = (
                f"{path}/{step}: expected documented refusal exit {expected_exit} "
                f"containing {expected_text!r}; got {completed.returncode}; {last_stderr}"
            )
            if case is None:
                raise AssertionError(message)
            case.fail(message)
        outcome = "documented-refusal"
        try:
            payload = json.loads(completed.stdout)
        except ValueError:
            payload = {"refusal": completed.stderr.strip()}

    log_path = os.environ.get("PLUMBRULE_E2E_STEP_LOG")
    if log_path and script in {"wave_driver.py", "round_close.py"}:
        target = Path(log_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("a", encoding="utf-8") as stream:
            stream.write(
                json.dumps(
                    {
                        "path": path,
                        "step": step,
                        "argv": argv,
                        "exit": completed.returncode,
                        "outcome": outcome,
                    },
                    sort_keys=True,
                )
                + "\n"
            )
    return payload


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _fixture_package(root: Path) -> None:
    guide_identity = PACKAGE_IDENTITY
    source = f"""# Operator findings — fixture

## Findings

| ID | Severity | Description |
|---|---|---|
| OP-01 | medium | Deliver the first fixture product change. |
| OP-02 | medium | Deliver the second fixture product change. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `{SOURCE}#OP-01` | first fixture output | `python3 -c \"print('fixture')\"` | absent |
| `{SOURCE}#OP-02` | second fixture output | `python3 -c \"print('fixture')\"` | absent |

## Handoff
- Source: `operator request`
- Scope: `OP-01`, `OP-02`
- State: `reviewed`
- Evidence: `fixture`
- Next: `/impl-guide {SOURCE}`
"""
    guide = f"""# Implementation guide — fixture delivery flow

{guide_identity}

### IMPL-1: Write the first fixture product file

**Source:** `{SOURCE}#OP-01`
**Wave:** 1
**Reasoning tier:** standard

#### What to do

Create the first fixture product file.

#### Scope
- Files: `src/a.py`
- New files: none
- Dependencies: none

#### Reading at guide time

{READING}

Value at emission: absent

### IMPL-2: Write the second fixture product file

**Source:** `{SOURCE}#OP-02`
**Wave:** 2
**Reasoning tier:** standard

#### What to do

Create the second fixture product file.

#### Scope
- Files: `src/b.py`
- New files: none
- Dependencies: none

#### Reading at guide time

{READING}

Value at emission: absent

## Execution plan

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: fixture first** — IMPL-1 — files: `src/a.py` — complexity: S — reasoning: standard

### Guide execution wave 2 (after wave 1)
- **Agent 2 — Workstream B: fixture second** — IMPL-2 — files: `src/b.py` — complexity: S — reasoning: standard

## Handoff
- Source: `{SOURCE}`
- Scope: `{SOURCE}#OP-01`, `{SOURCE}#OP-02`
- State: `planned`
- Evidence: `fixture package`
- Next: `/start-impl {GUIDE}`
"""
    goal = f"""# Goal — fixture delivery flow

{guide_identity}
**Source reports:** `{SOURCE}`
**Round bound:** 2

## Business acceptance criteria

| ID | Criterion | How to verify |
|---|---|---|
| BC-1 | Fixture source exists. | Read the committed source report. |
"""
    plan = f"""# Cycle plan — fixture delivery flow

{guide_identity}
**Round bound:** 2
**Execution mode:** run
"""
    for relative, text in (
        (SOURCE, source),
        (GUIDE, guide),
        (GOAL, goal),
        (PLAN, plan),
        ("src/a.py", "VALUE = 'base-a'\n"),
        ("src/b.py", "VALUE = 'base-b'\n"),
    ):
        _write(root / relative, text)


def _package_facts(root: Path) -> dict[str, Any]:
    target_findings = [f"{SOURCE}#OP-01", f"{SOURCE}#OP-02"]
    cards = [f"{GUIDE}#IMPL-1", f"{GUIDE}#IMPL-2"]
    return {
        "pointers": {
            "root_sources": [SOURCE],
            "work_source": SOURCE,
            "closure_guide": GUIDE,
            "current_guide": GUIDE,
            "severity_floor": "medium",
            "round_bound": 2,
            "target_open_refs": target_findings,
            "global_open_set": target_findings,
        },
        "terminal_context": {
            "goal_doc": GOAL,
            "goal_sha256": hashlib.sha256((root / GOAL).read_bytes()).hexdigest(),
            "first_guide": GUIDE,
            "parent_cycle": PLAN,
            "entry_guide": GUIDE,
            "severity_floor": "medium",
            "start_profile": "default",
            "business_criterion_ids": ["BC-1"],
        },
        "target_cards": cards,
        "target_findings": target_findings,
        "attempted_cards": cards,
    }


class FixtureResidueTests(unittest.TestCase):
    def test_a_killed_runs_fixture_residue_leaves_the_checkout_clean(self) -> None:
        before = git(ROOT, "status", "--porcelain", "--untracked-files=all")
        residue = Path(
            tempfile.mkdtemp(prefix=".plumbrule-delivery-flow-", dir=fixture_parent())
        )
        try:
            (residue / "unformatted.py").write_text("value=1\n", encoding="utf-8")
            after = git(ROOT, "status", "--porcelain", "--untracked-files=all")
        finally:
            shutil.rmtree(residue)

        self.assertEqual(_new_status_lines(before, after), set())


class DeliveryFlowE2ETests(unittest.TestCase):
    """One base package, then an independent shared clone for each scenario."""

    @classmethod
    def setUpClass(cls) -> None:
        if shutil.which("git") is None:
            raise unittest.SkipTest("the delivery flow drives real git")
        if "tests.test_delivery_flow_e2e" not in gate_depth.members_for_depth(
            "full", ROOT
        ):
            raise AssertionError("delivery-flow module is absent from the full gate")
        cls.source_status = git(ROOT, "status", "--porcelain")
        cls._temporary = tempfile.TemporaryDirectory(
            prefix=".plumbrule-delivery-flow-", dir=fixture_parent()
        )
        cls.temporary_root = Path(cls._temporary.name)
        cls.fixture_runtime = cls.temporary_root / "fixture-runtime"
        cls.fixture_runtime.write_text(
            f"#!{sys.executable}\n"
            + "import json, pathlib, sys\n"
            + "if sys.argv[1:] == ['--version']:\n"
            + "    print('codex-cli 0.159.2')\n"
            + "    raise SystemExit(0)\n"
            + "if sys.argv[1:] != ['app-server', '--listen', 'stdio://']:\n"
            + "    raise SystemExit(2)\n"
            + "catalogue = pathlib.Path(__file__).with_name('catalogue.json')\n"
            + "for line in sys.stdin:\n"
            + "    message = json.loads(line)\n"
            + "    if 'id' not in message:\n"
            + "        continue\n"
            + "    if message['method'] == 'initialize':\n"
            + "        result = {'userAgent': 'codex/0.159.2'}\n"
            + "    elif message['method'] == 'model/list':\n"
            + "        result = json.loads(catalogue.read_text())\n"
            + "    else:\n"
            + "        raise SystemExit(3)\n"
            + "    print(json.dumps({'id': message['id'], 'result': result}), flush=True)\n",
            encoding="utf-8",
        )
        cls.fixture_runtime.chmod(0o755)
        efforts = ["low", "medium", "high", "xhigh", "max", "ultra"]
        cls.codex_catalogue = cls.temporary_root / "catalogue.json"
        cls.codex_catalogue.write_text(
            json.dumps(
                {
                    "data": [
                        {
                            "model": model,
                            "supportedReasoningEfforts": [
                                {"reasoningEffort": effort} for effort in efforts
                            ],
                        }
                        for model in (
                            "gpt-6-astra",
                            "gpt-6.1-sol",
                            "gpt-6-sol",
                            "gpt-6-luna",
                            "gpt-5.6-sol",
                            "gpt-5.6-terra",
                            "gpt-5.6-luna",
                            "gpt-5.5",
                            "gpt-5.4-mini",
                            "gpt-5.3-codex-spark",
                        )
                    ],
                    "nextCursor": None,
                }
            ),
            encoding="utf-8",
        )
        cls.base_repository = cls.temporary_root / "base-repository"
        cls.claude_catalogue = write_cache(cls.temporary_root / "claude-catalogue.json")
        cls.records_base = cls.temporary_root / "records"
        cls.budget_file = cls.temporary_root / "execution-budget.json"
        cls.parent_record = cls.temporary_root / "native-parent.jsonl"
        cls.native_children = cls.temporary_root / "native-children"
        cls.native_children.mkdir()
        cls.parent_record.write_text(
            json.dumps(
                {
                    "type": "session_meta",
                    "timestamp": datetime.now(UTC).isoformat(),
                    "payload": {
                        "id": "fixture-parent",
                        "cwd": str(cls.base_repository),
                    },
                }
            )
            + "\n",
            encoding="utf-8",
        )
        from tools import codex_native

        cls.native_capabilities = cls.temporary_root / "native-capabilities.json"
        cls.native_capabilities.write_text(
            json.dumps(
                {
                    "schema": codex_native.SCHEMA,
                    "tool": codex_native.TOOL,
                    "selectors": ["model", "reasoning_effort"],
                    "fork_turns": "none",
                    "evidence": "parent-call-and-child-rollout",
                    "parent_record": str(cls.parent_record),
                    "child_records": str(cls.native_children),
                    "models": {"gpt-6-luna": ["max"]},
                }
            ),
            encoding="utf-8",
        )
        _fixture_package(cls.base_repository)
        git(cls.base_repository, "init", "--quiet", "--initial-branch", "main")
        git(cls.base_repository, "config", "user.email", "fixture@example.com")
        git(cls.base_repository, "config", "user.name", "Fixture")
        git(cls.base_repository, "add", "--all", "--")
        git(cls.base_repository, "commit", "--quiet", "--message", "fixture package")
        facts = cls.temporary_root / "package-facts.json"
        facts.write_text(
            json.dumps(_package_facts(cls.base_repository)), encoding="utf-8"
        )
        package = run_toolkit_step(
            None,
            "fixture",
            "ledger-init",
            "round_close.py",
            [
                "ledger-init",
                "--root",
                str(cls.base_repository),
                "--facts",
                str(facts),
            ],
            cwd=cls.base_repository,
        )
        cls.ledger = package["ledger"]
        cls.initial_snapshot = package["snapshot"]
        git(cls.base_repository, "add", "--all", "--")
        git(
            cls.base_repository, "commit", "--quiet", "--message", "fixture live ledger"
        )
        cls.base_head = git(cls.base_repository, "rev-parse", "HEAD")
        cls.budget_file.write_text(
            json.dumps(
                {
                    "record": cls.ledger,
                    "feedback": "initial",
                    "kind": "planned",
                    "cycle": 0,
                    "dispatch": "fixture-base",
                }
            ),
            encoding="utf-8",
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls._temporary.cleanup()
        current_status = git(ROOT, "status", "--porcelain")
        new_status_lines = _new_status_lines(cls.source_status, current_status)
        if new_status_lines:
            raise AssertionError(
                "fixture run changed toolkit checkout status: "
                f"new={sorted(new_status_lines)!r}; "
                f"before={cls.source_status!r}; after={current_status!r}"
            )

    def setUp(self) -> None:
        self.directory = self.temporary_root / self._testMethodName
        self.directory.mkdir()
        self.root = self.directory / "repository"
        subprocess.run(
            [
                "git",
                "clone",
                "--shared",
                "--quiet",
                str(self.base_repository),
                str(self.root),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        git(self.root, "config", "user.email", "fixture@example.com")
        git(self.root, "config", "user.name", "Fixture")
        self.records = self.directory / "records"
        self.records.mkdir()
        self.initial_snapshot_path = self.root / self.initial_snapshot
        self.parent_record = self.directory / "native-parent.jsonl"
        self.parent_record.write_text(
            json.dumps(
                {
                    "type": "session_meta",
                    "timestamp": datetime.now(UTC).isoformat(),
                    "payload": {"id": "fixture-parent", "cwd": str(self.root)},
                }
            )
            + "\n",
            encoding="utf-8",
        )
        self.native_children = self.directory / "native-children"
        self.native_children.mkdir()
        self.native_capabilities = self.directory / "native-capabilities.json"
        self.native_capabilities.write_text(
            json.dumps(
                {
                    "schema": "codex-native-capabilities-v1",
                    "tool": "collaboration.spawn_agent",
                    "selectors": ["model", "reasoning_effort"],
                    "fork_turns": "none",
                    "evidence": "parent-call-and-child-rollout",
                    "parent_record": str(self.parent_record),
                    "child_records": str(self.native_children),
                    "models": {"gpt-6-luna": ["max"]},
                }
            ),
            encoding="utf-8",
        )

    def step(
        self,
        path: str,
        step: str,
        script: str,
        *arguments: str,
        refusal: tuple[int, str] | None = None,
        environment: dict[str, str] | None = None,
        expected_status: str = "ok",
    ) -> dict[str, Any]:
        return run_toolkit_step(
            self,
            path,
            step,
            script,
            list(arguments),
            cwd=self.root,
            refusal=refusal,
            environment=environment,
            expected_status=expected_status,
        )

    def prepare(
        self,
        path: str,
        run_id: str,
        *,
        wave: int = 1,
        cards: str | None = None,
        environment: dict[str, str] | None = None,
    ) -> dict[str, Any]:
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
        args = [
            "prepare",
            GUIDE,
            str(wave),
            git(self.root, "rev-parse", "HEAD"),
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
        ]
        if getattr(self, "_native_prepare", False):
            args.remove("--claude-catalogue")
            args.remove(str(self.claude_catalogue))
            args.extend(["--native-capabilities", str(self.native_capabilities)])
        if getattr(self, "_workflow_prepare", False):
            args.extend(
                [
                    "--executor-choice",
                    "docs/cycle-state/fixture-executor-decisions.md#E-01",
                    "--cycle-invocation",
                    "claude-code:00000000-0000-4000-8000-000000000001",
                    "--orchestrator-runtime",
                    "claude-code",
                ]
            )
        if cards is not None:
            args.extend(["--cards", cards])
        return self.step(
            path, "prepare", "wave_driver.py", *args, environment=environment
        )

    def writer_commits(
        self,
        run_id: str,
        *,
        stacked: bool = False,
        cards: tuple[str, ...] | None = None,
    ) -> list[str]:
        launch = json.loads(
            (self.records / run_id / "launch-input.json").read_text(encoding="utf-8")
        )
        heads = []
        for agent in launch["agents"]:
            if cards is not None and not set(cards).intersection(agent["cards"]):
                continue
            worktree = Path(agent["worktree"])
            for relative in agent["files"]:
                target = worktree / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(f"VALUE = {agent['name']!r}\n", encoding="utf-8")
                git(worktree, "add", "--", relative)
                if stacked:
                    git(
                        worktree,
                        "commit",
                        "--quiet",
                        "--message",
                        f"first {agent['name']}",
                    )
                    target.write_text(
                        f"VALUE = {agent['name'] + '-final'!r}\n", encoding="utf-8"
                    )
                    git(worktree, "add", "--", relative)
                git(
                    worktree,
                    "commit",
                    "--quiet",
                    "--message",
                    f"writer {agent['name']}",
                )
            if getattr(self, "_adopt_extra", False):
                extra = worktree / "src" / "adopted.py"
                extra.write_text("VALUE = 'adopted'\n", encoding="utf-8")
                git(worktree, "add", "--", "src/adopted.py")
                git(worktree, "commit", "--quiet", "--message", "writer adopted path")
            record = Path(agent["record"])
            record.parent.mkdir(parents=True, exist_ok=True)
            record.write_text(
                json.dumps(
                    {
                        "type": "assistant",
                        "agentId": f"{agent['name'].lower().replace(' ', '-')}/writer",
                        "timestamp": datetime.now(UTC).isoformat(),
                        "model": agent["model"],
                        "effort": agent["effort"],
                        "message": {
                            "content": [
                                {"type": "text", "text": "fixture writer complete"}
                            ],
                            "stop_reason": "end_turn",
                        },
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            heads.append(git(worktree, "rev-parse", "HEAD"))
        return heads

    def _rewrite_plan(
        self, *, both_in_wave_one: bool = False, measure_only: bool = False
    ) -> None:
        guide = self.root / GUIDE
        text = guide.read_text(encoding="utf-8")
        if both_in_wave_one:
            text = text.replace("**Wave:** 2", "**Wave:** 1")
            text = text.replace(
                "### Guide execution wave 2 (after wave 1)\n- **Agent 2 — Workstream B: fixture second** — IMPL-2 — files: `src/b.py` — complexity: S — reasoning: standard\n",
                "- **Agent 2 — Workstream B: fixture second** — IMPL-2 — files: `src/b.py` — complexity: S — reasoning: standard\n",
            )
        if measure_only:
            text = text.replace("- Files: `src/a.py`", "- Files: none", 1)
        guide.write_text(text, encoding="utf-8")
        git(self.root, "add", "--", GUIDE)
        git(self.root, "commit", "--quiet", "--message", "fixture plan variant")

    def _native_child(
        self, run_id: str, agent_name: str
    ) -> tuple[Path, dict[str, Any]]:
        from tools import codex_native

        launch = json.loads((self.records / run_id / "launch-input.json").read_text())
        calls = json.loads(Path(launch["calls"]).read_text(encoding="utf-8"))
        call = next(row for row in calls if row["agent"] == agent_name)
        declaration = Path(launch["tier_resolution"])
        rows = codex_native.rows(self.parent_record)
        number = (
            sum(row.get("payload", {}).get("type") == "function_call" for row in rows)
            + 1
        )
        task = "/root/" + call["arguments"]["task_name"]
        rows.extend(
            [
                {
                    "type": "response_item",
                    "timestamp": datetime.now(UTC).isoformat(),
                    "payload": {
                        "type": "function_call",
                        "namespace": "collaboration",
                        "name": "spawn_agent",
                        "call_id": f"fixture-call-{number}",
                        "arguments": json.dumps(call["arguments"]),
                    },
                },
                {
                    "type": "response_item",
                    "timestamp": datetime.now(UTC).isoformat(),
                    "payload": {
                        "type": "function_call_output",
                        "call_id": f"fixture-call-{number}",
                        "output": json.dumps({"task_name": task}),
                    },
                },
            ]
        )
        self.parent_record.write_text(
            "".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8"
        )
        # The child runs start-native after its spawn and before its terminal event.
        self.auxiliary_step(
            run_id,
            "start-native",
            "round_evidence.py",
            "start-native",
            "--root",
            str(self.root),
            "--declaration",
            str(declaration),
            "--agent",
            agent_name,
        )
        child = self.native_children / f"{run_id}-{agent_name.replace(' ', '-')}.jsonl"
        turn_id = f"fixture-turn-{number}"
        child.write_text(
            "".join(
                json.dumps(row) + "\n"
                for row in (
                    {
                        "type": "session_meta",
                        "timestamp": datetime.now(UTC).isoformat(),
                        "payload": {
                            "id": f"fixture-child-{number}",
                            "parent_thread_id": "fixture-parent",
                            "git": {"commit_hash": launch["base"]},
                            "agent_path": task,
                            "cwd": str(self.root),
                        },
                    },
                    {
                        "type": "event_msg",
                        "timestamp": datetime.now(UTC).isoformat(),
                        "payload": {"type": "task_started", "turn_id": turn_id},
                    },
                    {
                        "type": "turn_context",
                        "timestamp": datetime.now(UTC).isoformat(),
                        "payload": {
                            "model": call["arguments"]["model"],
                            "effort": call["arguments"]["reasoning_effort"],
                            "cwd": str(self.root),
                            "turn_id": turn_id,
                        },
                    },
                    {
                        "type": "event_msg",
                        "timestamp": datetime.now(UTC).isoformat(),
                        "payload": {"type": "task_complete", "turn_id": turn_id},
                    },
                )
            ),
            encoding="utf-8",
        )
        self.auxiliary_step(
            run_id,
            "bind-native",
            "round_evidence.py",
            "bind-native",
            "--declaration",
            str(declaration),
            "--agent",
            agent_name,
            "--child-record",
            str(child),
        )
        return Path(call["record"]), call

    def auxiliary_step(
        self, path: str, step: str, script: str, *arguments: str
    ) -> dict[str, Any]:
        return run_toolkit_step(
            self, path, step, script, list(arguments), cwd=self.root
        )

    def _native_capture(
        self,
        run_id: str,
        agent_name: str,
        target: str,
        contents: str,
        *,
        commit: bool = True,
    ) -> tuple[Path, str | None]:
        launch = json.loads((self.records / run_id / "launch-input.json").read_text())
        base = launch["base"]
        _record, call = self._native_child(run_id, agent_name)
        (self.root / target).write_text(contents, encoding="utf-8")
        capture = (
            self.directory / f"{run_id}-{agent_name.replace(' ', '-')}-capture.json"
        )
        captured = self.auxiliary_step(
            run_id,
            "capture",
            "round_evidence.py",
            "capture",
            "--root",
            str(self.root),
            "--expected-base",
            base,
            "--agent",
            agent_name,
            "--runtime",
            "codex",
            "--record",
            str(call["record"]),
        )
        capture.write_text(json.dumps(captured), encoding="utf-8")
        if not commit:
            return capture, None
        git(self.root, "add", "--", target)
        git(self.root, "commit", "--quiet", "--message", f"native {agent_name}")
        return capture, git(self.root, "rev-parse", "HEAD")

    def _write_executor_act(self) -> None:
        decision = self.root / "docs" / "cycle-state" / "fixture-executor-decisions.md"
        decision.parent.mkdir(parents=True, exist_ok=True)
        decision.write_text(
            "# Fixture executor decision\n\n"
            "| Decision | Cycle invocation | Execution runtime | Delegation scope | Reason | Operator | Status |\n"
            "|---|---|---|---|---|---|---|\n"
            "| E-01 | claude-code:00000000-0000-4000-8000-000000000001 | codex | all | fixture Workflow pipeline | operator fixture | approved |\n",
            encoding="utf-8",
        )
        git(self.root, "add", "--", decision.relative_to(self.root).as_posix())
        git(self.root, "commit", "--quiet", "--message", "fixture executor act")

    def _prepare_delegated_fixture(self, path: str, run_id: str) -> dict[str, Any]:
        self._rewrite_plan(measure_only=True)
        self._write_executor_act()
        self._workflow_prepare = True
        environment = dict(os.environ)
        environment["PLUMBRULE_CODEX_BINARY"] = str(self.fixture_runtime)
        try:
            return self.prepare(
                path,
                run_id,
                cards="IMPL-1",
                environment=environment,
            )
        finally:
            del self._workflow_prepare

    def _delegated_measure_only_return(self, run_id: str) -> tuple[str, str, str, str]:
        run_dir = self.records / run_id
        launch = json.loads((run_dir / "launch-input.json").read_text(encoding="utf-8"))
        calls = json.loads(Path(launch["calls"]).read_text(encoding="utf-8"))
        call = next(row for row in calls if row["agent"] == "Agent 1")
        spec = json.loads(Path(call["workflow_executor"]).read_text(encoding="utf-8"))
        worktree = Path(spec["worktree"])
        worktree.parent.mkdir(parents=True, exist_ok=True)
        git(
            self.root,
            "worktree",
            "add",
            "--quiet",
            "--detach",
            str(worktree),
            spec["base"],
        )
        body = (
            "Agent 1 — Workstream A: fixture first — complete\n"
            "IMPL-1: OK — measure-only\n"
            "Terminal state: complete"
        )
        output = (
            "CODEX-EXIT=0\n"
            f"CODEX-MODEL={spec['model']}\n"
            f"CODEX-EFFORT={spec['effort']}\n"
            "CODEX-SANDBOX=workspace-write\n"
            'CODEX-USAGE={"type":"turn.completed","usage":{}}\n'
            "WRAPPER-EXIT=0\n"
            "CODEX-DELIVERY=[]\n"
            f"CODEX-FINAL-BEGIN\n{body}\nCODEX-FINAL-END\n"
        )
        prefix = Path(spec["prefix"])
        output_path = Path(str(prefix) + ".out")
        output_path.write_text(output, encoding="utf-8")
        digest = hashlib.sha256(output.encode()).hexdigest()
        Path(str(prefix) + ".done").write_text(digest + "\n", encoding="utf-8")
        record = Path(call["record"])
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(
            "".join(
                json.dumps(row) + "\n"
                for row in (
                    {
                        "timestamp": datetime.now(UTC).isoformat(),
                        "type": "session_meta",
                        "payload": {
                            "id": "fixture-executor",
                            "cwd": spec["worktree"],
                            "git": {"commit_hash": spec["base"]},
                        },
                    },
                    {
                        "timestamp": datetime.now(UTC).isoformat(),
                        "type": "turn_context",
                        "payload": {
                            "turn_id": "fixture-turn",
                            "model": spec["model"],
                            "effort": spec["effort"],
                        },
                    },
                    {
                        "timestamp": datetime.now(UTC).isoformat(),
                        "type": "event_msg",
                        "payload": {"type": "task_started", "turn_id": "fixture-turn"},
                    },
                    {
                        "timestamp": datetime.now(UTC).isoformat(),
                        "type": "event_msg",
                        "payload": {
                            "type": "task_complete",
                            "turn_id": "fixture-turn",
                            "last_agent_message": body,
                        },
                    },
                )
            ),
            encoding="utf-8",
        )
        returned = (
            f"CODEX-OUT-SHA256={digest}\n"
            "CODEX-EXIT=0\n"
            "WRAPPER-EXIT=0\n"
            "CODEX-DELIVERY=[]\n"
            f"CODEX-FINAL-BEGIN\n{body}\nCODEX-FINAL-END\n"
        )
        Path(str(prefix) + ".launcher-return.txt").write_text(
            returned, encoding="utf-8"
        )
        Path(str(prefix) + ".integration.md").write_text(
            "| Card | Kind | Command / reading | Exit | Observed | Commit | Measured at |\n"
            "|---|---|---|---|---|---|---|\n"
            f"| IMPL-1 | no-test-owed | fixture card has no product scope | 0 | measure-only fixture | none | {spec['base']} |\n"
            f"| IMPL-1 | reading | fixture reading | 0 | no output change expected | none | {spec['base']} |\n"
            f"| IMPL-1 | measure-only | no product files are assigned | 0 | no product scope | none | {spec['base']} |\n",
            encoding="utf-8",
        )
        stage = next(
            item for item in call["workflow_stages"] if item["role"] == "launcher"
        )
        return stage["prompt"], returned, stage["model"], stage["effort"]

    def _workflow_transcript(
        self,
        prompt: str,
        directory: Path,
        identity: str,
        *,
        assistant_text: str | None = None,
        model: str | None = None,
        effort: str | None = None,
        session_id: str | None = None,
        append: bool = False,
    ) -> None:
        directory.mkdir(exist_ok=append)
        task = "[Workflow harness — computed task] The task text below was computed at runtime by a workflow script.\n"
        task += "\n".join("  " + line for line in prompt.splitlines())
        transcript = directory / f"agent-{identity}.jsonl"
        transcript.write_text(
            "\n".join(
                json.dumps(row)
                for row in (
                    {
                        "type": "user",
                        "sessionId": session_id or f"fixture-workflow-{identity}",
                        "message": {"content": task},
                    },
                    {
                        "type": "assistant",
                        **({"model": model} if model else {}),
                        **({"effort": effort} if effort else {}),
                        "message": {
                            "content": [
                                {
                                    "type": "text",
                                    "text": assistant_text
                                    or (
                                        "CODEX-OUT-SHA256="
                                        + "0" * 64
                                        + "\nCODEX-EXIT=0\nWRAPPER-EXIT=0\n"
                                        'CODEX-DELIVERY=["src/a.py"]\n'
                                        "CODEX-FINAL-BEGIN\nfixture done\nCODEX-FINAL-END"
                                    ),
                                }
                            ],
                            "stop_reason": "end_turn",
                        },
                    },
                )
            )
            + "\n",
            encoding="utf-8",
        )
        transcript.with_suffix(".meta.json").write_text(
            json.dumps({"worktreePath": str(self.root)}), encoding="utf-8"
        )
        journal = directory / "journal.jsonl"
        earlier = journal.read_text(encoding="utf-8") if append else ""
        journal.write_text(
            earlier + json.dumps({"type": "result", "agentId": identity}) + "\n",
            encoding="utf-8",
        )

    def _no_op_collection(self, path: str, run_id: str, card: str) -> Path:
        launch = json.loads((self.records / run_id / "launch-input.json").read_text())
        agent = next(row for row in launch["agents"] if card in row["cards"])
        record = Path(agent["record"])
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(
            json.dumps(
                {
                    "type": "assistant",
                    "agentId": f"{agent['name'].lower().replace(' ', '-')}/writer",
                    "timestamp": datetime.now(UTC).isoformat(),
                    "model": agent["model"],
                    "effort": agent["effort"],
                    "message": {
                        "content": [
                            {"type": "text", "text": "fixture writer complete"}
                        ],
                        "stop_reason": "end_turn",
                    },
                }
            )
            + "\n",
            encoding="utf-8",
        )
        capture = self.auxiliary_step(
            path,
            "capture",
            "round_evidence.py",
            "capture",
            "--root",
            str(self.root),
            "--expected-base",
            launch["base"],
            "--agent",
            agent["name"],
            "--runtime",
            "claude-code",
            "--record",
            str(record),
        )
        capture_path = self.directory / f"{run_id}-no-op-capture.json"
        capture_path.write_text(json.dumps(capture), encoding="utf-8")
        collection = self.auxiliary_step(
            path,
            "collect",
            "round_evidence.py",
            "collect",
            "--root",
            str(self.root),
            "--guide",
            GUIDE,
            "--wave",
            str(launch["wave"]),
            "--capture",
            str(capture_path),
            "--admitted-head",
            git(self.root, "rev-parse", "HEAD"),
            "--cards",
            card,
        )
        collection_path = self.records / run_id / "collect.json"
        collection_path.parent.mkdir(parents=True, exist_ok=True)
        collection_path.write_text(json.dumps(collection), encoding="utf-8")
        return collection_path

    def _include_report_commit(self, path: str, run_id: str, card: str) -> Path:
        launch = json.loads((self.records / run_id / "launch-input.json").read_text())
        previous = json.loads((self.records / run_id / "collect.json").read_text())
        integration_heads = [
            receipt["final_head"]
            for receipt in previous["receipts"]
            if isinstance(receipt, dict)
            and isinstance(receipt.get("owner"), str)
            and receipt["owner"].startswith("orchestrator:integration")
        ]
        self.assertTrue(
            integration_heads, "the first collection needs its integration capture"
        )
        integration_capture = self.auxiliary_step(
            path,
            "capture",
            "round_evidence.py",
            "capture",
            "--root",
            str(self.root),
            "--expected-base",
            integration_heads[-1],
            "--integration-owner",
            f"orchestrator:integration-{path}",
        )
        integration_path = self.directory / f"{run_id}-report-integration.json"
        integration_path.write_text(json.dumps(integration_capture), encoding="utf-8")
        collection = self.auxiliary_step(
            path,
            "collect",
            "round_evidence.py",
            "collect",
            "--root",
            str(self.root),
            "--guide",
            GUIDE,
            "--wave",
            str(launch["wave"]),
            "--capture",
            str(integration_path),
            "--admitted-head",
            git(self.root, "rev-parse", "HEAD"),
            "--integration-only",
            "--cards",
            card,
        )
        collection_path = self.records / run_id / "collect-report-integration.json"
        collection_path.write_text(json.dumps(collection), encoding="utf-8")
        return collection_path

    def close_round(
        self,
        path: str,
        run_id: str,
        wave: int,
        *,
        final: bool = False,
        retain: bool = False,
        extra: tuple[str, ...] = (),
        expected_status: str = "ok",
    ) -> dict[str, Any]:
        args = [
            "close-round",
            str(wave),
            run_id,
            "--root",
            str(self.root),
            "--records-root",
            str(self.records),
            "--toolkit",
            str(ROOT),
        ]
        if not retain:
            args.extend(("--skip", "retain=fixture writer did not launch a Workflow"))
        args.extend(extra)
        if final:
            args.extend(
                [
                    "--final",
                    "--gate-command",
                    "python3 -c 'print(\"fixture gate\")'",
                    "--no-context-budget",
                ]
            )
        return self.step(
            path,
            "close-round-final" if final else "close-round",
            "wave_driver.py",
            *args,
            expected_status=expected_status,
        )

    def retain_final_writer_captures(self, run_id: str) -> None:
        """Drop duplicate pre-commit snapshots before outcome capture derivation."""
        close_dir = self.records / run_id / "close-round"
        for capture in close_dir.glob("capture-*-precommit.json"):
            capture.unlink()

    def prepare_writers_close(
        self,
        path: str,
        run_id: str,
        wave: int = 1,
        *,
        stacked: bool = False,
    ) -> dict[str, Any]:
        self.prepare(path, run_id, wave=wave)
        self.writer_commits(run_id, stacked=stacked)
        return self.close_round(path, run_id, wave, final=wave == 2)

    def report_route(
        self,
        path: str,
        run_ids: tuple[str, ...],
        *,
        draft: Path | None = None,
    ) -> dict[str, Any]:
        kit = self.records / f"{path}-report-kit"
        run_dirs = [self.records / run_id for run_id in run_ids]
        collections = [run_dir / "collect.json" for run_dir in run_dirs]
        args = [
            "report-kit",
            "--root",
            str(self.root),
            "--guide",
            GUIDE,
        ]
        for run_dir in run_dirs:
            args.extend(["--run-dir", str(run_dir)])
        for collection in collections:
            args.extend(["--collection", str(collection)])
        args.extend(
            [
                "--output-dir",
                str(kit),
                "--runtime",
                "claude-code",
                "--catalogue",
                str(self.claude_catalogue),
            ]
        )
        if draft is not None:
            args.extend(["--report", str(draft)])
        return self.step(
            path,
            "report-kit",
            "round_close.py",
            *args,
        )

    def stub_implementation_report(
        self,
        path: str,
        run_ids: tuple[str, ...],
        *,
        cards: tuple[str, ...] = ("IMPL-1", "IMPL-2"),
        outcome: str = "implemented",
        wave_status: str | None = None,
        step: str = "report-publish",
    ) -> str:
        report = "docs/impl-guides/fixture-e2e-impl-report-20261024-0100.md"
        facts = self._report_facts(
            report,
            cards=cards,
            outcome=outcome,
            wave_status=wave_status
            or "wave 1: blocked — the fixture closes this wave before its final integration gate; wave 2: blocked — no second wave was attempted",
        )
        draft = self._render_implementation_draft(report, facts)
        draft_path = self.directory / f"{path}-implementation-draft.md"
        draft_path.write_text(draft, encoding="utf-8")
        kit = self.report_route(path, run_ids, draft=draft_path)
        signer_native = self._report_native(
            kit["roles"]["signer"]["route"], "signer", path
        )
        decisions = self.directory / f"{path}-signer-decisions.json"
        decisions.write_text(
            json.dumps(
                {
                    "signer_run_id": f"fixture-report-signer-{path}",
                    "report_sha256": implementation_authorship.content_digest(draft),
                    "card_outcomes": {f"{GUIDE}#{card}": outcome for card in cards},
                }
            ),
            encoding="utf-8",
        )
        required_readings = self.directory / f"{path}-required-readings.json"
        required_readings.write_text("[]\n", encoding="utf-8")
        signer = self.step(
            path,
            "report-author",
            "round_close.py",
            "report-author",
            "--role",
            "signer",
            "--resolution",
            kit["roles"]["signer"]["route"],
            "--native",
            str(signer_native),
            "--root",
            str(self.root),
            "--draft",
            str(draft_path),
            "--artifact-path",
            report,
            "--decisions",
            str(decisions),
            "--required-readings",
            str(required_readings),
        )
        facts["authorship"] = signer
        self._report_publish(path, report, facts, step=step)
        return report

    def _report_native(self, route_path: str, role: str, path: str) -> Path:
        route = json.loads(Path(route_path).read_text(encoding="utf-8"))["route"]
        native = self.directory / f"{path}-{role}-native.jsonl"
        native.write_text(
            json.dumps(
                {
                    "type": "system",
                    "subtype": "init",
                    "agentId": f"fixture-report-{role}-{path}",
                    "timestamp": datetime.now(UTC).isoformat(),
                    **route["arguments"],
                }
            )
            + "\n",
            encoding="utf-8",
        )
        return native

    def _report_facts(
        self,
        report: str,
        *,
        cards: tuple[str, ...],
        outcome: str,
        wave_status: str,
        card_outcomes: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        labels, section_names = round_close.template_shape(
            round_close.report_template(ROOT / "start-impl" / "SKILL.md")
        )
        sections = dict.fromkeys(section_names, "none")
        refs = [f"{GUIDE}#{card}" for card in cards]
        summary = dict.fromkeys(labels, "fixture evidence")
        summary.update(
            {
                "Source guide": f"`{GUIDE}`",
                "Source report": f"`{SOURCE}`",
                "Goal doc": f"`{GOAL}`",
                "First guide": f"`{GUIDE}`",
                "Parent cycle": f"`{PLAN}`",
                "Severity floor": "medium",
                "Start profile": "default",
                "Invocation mode": "initial/full",
                "Verification feedback": "`none — initial/full attempt`",
                "Previous verification-chain head": "`none`",
                "Newest prior implementation evidence": "`none — initial/full attempt`",
                "Attempted card subset": ", ".join(f"`{ref}`" for ref in refs),
                "Worker terminal receipts": "Fixture writers have complete receipts in the admitted collections.",
                "Integration writer": "Fixture integration capture follows the implementation commit.",
                "Ownership result": "Each writer's committed source file is within its declared ownership.",
                "Wave gate exit status": wave_status,
                "Installation": "not applicable — fixture install command is none",
                "Result commit": f"`{git(self.root, 'rev-parse', 'HEAD')}`",
                "Toolkit version": (ROOT / "version.txt")
                .read_text(encoding="utf-8")
                .strip(),
                "Runtime and workspace mode": "Claude fixture records; isolated worktrees.",
                "Reasoning tier applied": "Agent 1 and Agent 2: standard/default; fixture catalogue pair.",
                "Agent bases": "Each fixture writer starts from the prepared base.",
                "Routing receipt": "Fixture launch and captured writer records; no live model call.",
                "Cost vector": "Fixture runtime; local wall clock and token cost unavailable.",
                "Baseline tests": "fixture baseline",
                "Final tests": "0 new tests in fixture delivery; result commit measured locally",
                "Branch coverage (changed files)": "N/A",
                "Mutation score (changed files)": "N/A",
                "Managed-probe capacity evidence": "not applicable",
                "Managed-probe owner closeout": "not applicable",
                "Source-integrity evidence": "Fixture repository is a disposable clone; test-owned temp directory.",
                "Final post-join global audit": "not applicable to this fixture report",
                "Total cards": str(len(cards)) + f" | ✅ {len(cards)} | ❌ 0 | ⏸️ 0",
                "Cards merged (shared root cause)": "none",
            }
        )
        evidence = (
            f"fixture writer committed the card's owned bytes; reading {READING}; output: fixture"
            if outcome == "implemented"
            else f"fixture writer capture contains no product bytes; reading {READING}; output: no change"
        )
        handoff_state = "implemented" if outcome == "implemented" else "partial"
        sections["Handoff"] = (
            f"- Source: `{GUIDE}`\n"
            f"- Scope: {', '.join(f'`{ref}`' for ref in refs)}\n"
            f"- State: {handoff_state}\n- Evidence: fixture report\n- Next: verification"
        )
        sections["Card walk"] = "none — fixture card has no probe-bearing walk"
        sections["Probe results"] = "none — fixture guide names no probe"
        return {
            "title": "Fixture delivery",
            "delivery_round": "1 of 2",
            "source": f"`{GUIDE}`, `none`",
            "summary": summary,
            "cards": [
                {
                    "card": f"{GUIDE}#{card}",
                    "outcome": (card_outcomes or {}).get(card, outcome),
                    "evidence": evidence,
                }
                for card in cards
            ],
            "sections": sections,
        }

    def _render_implementation_draft(self, report: str, facts: dict[str, Any]) -> str:
        template = round_close.report_template(ROOT / "start-impl" / "SKILL.md")
        rendered = round_close.render_report(template, self.root / GUIDE, facts)
        return rendered

    def _manual_implementation_report(
        self,
        *,
        cards: tuple[str, ...],
        outcome: str = "implemented",
        wave_status: str | None = None,
        card_outcomes: dict[str, str] | None = None,
        deviations: str | None = None,
    ) -> str:
        from tests.report_authorship_fixture import signed_authorship

        report = "docs/impl-guides/fixture-e2e-impl-report-20261024-0100.md"
        facts = self._report_facts(
            report,
            cards=cards,
            outcome=outcome,
            wave_status=wave_status
            or "wave 1: blocked — the fixture closes before its final integration gate; wave 2: blocked — no second wave was attempted",
            card_outcomes=card_outcomes,
        )
        if deviations is not None:
            facts["sections"]["Deviations from plan"] = deviations
        initial = self._render_implementation_draft(report, facts)
        facts["authorship"] = signed_authorship(
            initial, self.directory, git(self.root, "rev-parse", "HEAD")
        )
        rendered = self._render_implementation_draft(report, facts)
        target = self.root / report
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered, encoding="utf-8")
        git(self.root, "add", "--", report)
        git(
            self.root, "commit", "--quiet", "--message", "fixture implementation report"
        )
        return report

    def _verification_report(
        self,
        implementation: str,
        *,
        card_outcomes: dict[str, str],
        path: str = "docs/impl-guides/fixture-e2e-impl-guide-20261024-0000-verify-report-20261024-0200.md",
        log_path: str = "verification_report",
        findings: dict[str, Any] | None = None,
    ) -> str:
        head = git(self.root, "rev-parse", "HEAD")
        admission_started = datetime.now(UTC)
        model = "claude-opus-5-5"
        self.assertIn(
            model, claude_models.models(claude_models.capture(self.claude_catalogue))
        )
        admission_envelope = {
            "resolved_model": model,
            "resolved_effort": "high",
            "expected_base": head,
            "no_history_run_id": "fixture-verifier-run",
            "execution_owner": "execution:fixture-verifier",
            "verdict_owner": "verdict:fixture-verifier",
        }
        _payload, dispatch_binding = context_packet.protected_payload(
            {
                "schema": context_packet.PROTECTED_REQUEST_SCHEMA,
                "root": str(self.root),
                "toolkit_root": str(ROOT),
                "expected_base": head,
                "source_paths": [GUIDE, implementation, SOURCE],
                "envelope": admission_envelope,
                "instruction": f"/impl-verify {GUIDE} {implementation}",
            }
        )
        admission = {
            "admission_started_at": admission_started.isoformat(),
            "admitted_writer_rows": [
                {
                    "owner": "fixture-writer",
                    "final_head": head,
                    "joined_at": (admission_started - timedelta(seconds=1)).isoformat(),
                    "terminal_state": "complete",
                    "workspace_closeout": "clean",
                }
            ],
            "direct_launch_receipt": {
                "accepted_effort": admission_envelope["resolved_effort"],
                "accepted_model": admission_envelope["resolved_model"],
                "admitted_writer_owners": ["fixture-writer"],
                "execution_owner": admission_envelope["execution_owner"],
                "expected_base": head,
                "issued_at": admission_started.isoformat(),
                "no_history_run_id": admission_envelope["no_history_run_id"],
                "verdict_owner": admission_envelope["verdict_owner"],
            },
            "dispatch_payload_binding": dispatch_binding,
            "schema": "direct-protected-admission-v2",
            "verifier_resolved_effort": admission_envelope["resolved_effort"],
            "verifier_resolved_model": admission_envelope["resolved_model"],
        }
        facts = {
            "schema": report_preflight.SCHEMA,
            "role": "verification",
            "title": "Fixture verification",
            "delivery_round": "1 of 2",
            "sources": [GUIDE, implementation, "none"],
            "source_reports": [SOURCE],
            "admission": admission,
            "sections": {
                "Verification moment": {
                    "fields": {
                        "Commit": f"`{head}`",
                        "Goal doc": f"`{GOAL}`",
                        "First guide": f"`{GUIDE}`",
                        "Parent cycle": f"`{PLAN}`",
                        "Severity floor": "medium",
                        "Start profile": "default",
                    }
                },
                "Global checks": {
                    "columns": ["Check", "Outcome", "Evidence"],
                    "rows": [
                        [
                            "full regression",
                            "PASS",
                            f"`python3 -c 'print(\"fixture regression\")'` exit 0; tests 1/1; `{head}`",
                        ],
                        [
                            "quality gates",
                            "PASS",
                            f"`python3 -c 'print(\"fixture quality\")'` exit 0; stages 1/1; `{head}`",
                        ],
                        [
                            "holistic audit",
                            "PASS",
                            "See `## Holistic audit`; completed independent fixture audit",
                        ],
                    ],
                },
                "Holistic audit": "Independent fixture audit reviewed the source paths and found no material regression.",
                "Card verification": {
                    "columns": ["Card", "Outcome", "Evidence"],
                    "rows": [
                        [
                            f"`{GUIDE}#{card}`",
                            result,
                            "independent fixture reading of the committed card output",
                        ]
                        for card, result in card_outcomes.items()
                    ],
                },
            },
            "handoff": {
                "State": "partial"
                if "partial" in card_outcomes.values()
                else "verified",
                "Evidence": "stub verifier fixture published through the report route",
                "Next": "launch outcome",
            },
        }
        if findings is not None:
            facts["sections"].update(findings)
        self._report_publish(log_path, path, facts)
        return path

    def observe_verify(self, path: str) -> dict[str, Any]:
        args = [
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(self.root / self.ledger),
            "--iter",
            "1",
            "--delivery-round",
            "1",
            "--phase",
            "verify",
            "--guide",
            GUIDE,
            "--round-cost",
            "fixture",
            "--progress-render",
            "--gate",
            "none",
            "--terminator",
            "none",
            "--previous",
            str(self.initial_snapshot_path),
        ]
        return self.step(path, "observe", "round_close.py", *args)

    def commit_observation(self, result: dict[str, Any]) -> None:
        snapshot = Path(result["snapshot"])
        git(
            self.root,
            "add",
            "--",
            self.ledger,
            snapshot.resolve().relative_to(self.root.resolve()).as_posix(),
        )
        git(self.root, "commit", "--quiet", "--message", "fixture observation")

    def resume(self, path: str, verification: str) -> dict[str, Any]:
        return self.step(
            path,
            "resume",
            "round_close.py",
            "resume",
            "--root",
            str(self.root),
            "--guide",
            GUIDE,
            "--verification",
            verification,
            "--ledger",
            str(self.root / self.ledger),
        )

    def launch_outcome(
        self,
        path: str,
        verification: str,
        collections: tuple[Path, ...] = (),
        *,
        include_ledger: bool = True,
    ) -> dict[str, Any]:
        target = self.directory / f"{path}-outcome-target"
        target.mkdir(exist_ok=True)
        args = [
            "launch-outcome",
            "--root",
            str(self.root),
            "--toolkit",
            str(ROOT),
            "--source",
            SOURCE,
            "--verification",
            verification,
            "--guide",
            GUIDE,
            "--head",
            git(self.root, "rev-parse", "HEAD"),
            "--records-root",
            str(self.records),
            "--model",
            "opus",
            "--effort",
            "high",
            "--run-nonce",
            f"fixture-{path}",
            "--target",
            str(target),
            "--out",
            str(self.records / f"outcome-{path}"),
            "--claude-catalogue",
            str(self.claude_catalogue),
        ]
        if include_ledger:
            args.extend(("--ledger", str(self.root / self.ledger)))
        for collection in collections:
            args.extend(["--collection", str(collection)])
        return self.step(path, "launch-outcome", "wave_driver.py", *args)

    def launch_verify(
        self,
        path: str,
        report: str,
        *,
        collections: tuple[Path, ...] = (),
        cards: tuple[str, ...] = (),
        wave: int = 2,
        step: str = "launch-verify",
        refusal: tuple[int, str] | None = None,
    ) -> dict[str, Any]:
        readings = self.directory / "required-readings.json"
        readings.write_text("[]\n", encoding="utf-8")
        output = self.records / f"verify-{path}"
        args = [
            "launch-verify",
            "--root",
            str(self.root),
            "--toolkit",
            str(ROOT),
            "--guide",
            GUIDE,
            "--report",
            report,
            "--head",
            git(self.root, "rev-parse", "HEAD"),
            "--wave",
            str(wave),
            "--required-readings",
            str(readings),
            "--model",
            "opus",
            "--effort",
            "high",
            "--run-nonce",
            f"fixture-{path}",
            "--out",
            str(output),
            "--claude-catalogue",
            str(self.claude_catalogue),
        ]
        for collection in collections:
            args.extend(["--collection", str(collection)])
        for card in cards:
            args.extend(["--cards", card])
        return self.step(path, step, "wave_driver.py", *args, refusal=refusal)

    def _report_publish(
        self,
        path: str,
        report: str,
        facts: dict[str, Any],
        *,
        step: str = "report-publish",
    ) -> dict[str, Any]:
        facts_path = self.directory / f"{step}-facts.json"
        facts_path.write_text(json.dumps(facts), encoding="utf-8")
        message = self.directory / f"{step}-message.txt"
        message.write_text(f"fixture {step}\n", encoding="utf-8")
        return self.step(
            path,
            step,
            "round_close.py",
            "report",
            "--root",
            str(self.root),
            "--guide",
            GUIDE,
            "--facts",
            str(facts_path),
            "--output",
            report,
            "--message-file",
            str(message),
            "--capture-base",
            git(self.root, "rev-parse", "HEAD"),
            "--capture-output",
            str(self.directory / f"{step}-{Path(report).stem}-capture.json"),
            "--skill",
            str(ROOT / "start-impl" / "SKILL.md"),
            "--capture-owner",
            f"fixture:{step}",
        )

    def test_helper_fails_without_logging_a_nonzero_toolkit_step(self) -> None:
        log = self.directory / "steps.jsonl"
        previous = os.environ.get("PLUMBRULE_E2E_STEP_LOG")
        os.environ["PLUMBRULE_E2E_STEP_LOG"] = str(log)
        try:
            with self.assertRaisesRegex(
                AssertionError, r"helper_failure/report-route: expected exit 0"
            ):
                run_toolkit_step(
                    None,
                    "helper_failure",
                    "report-route",
                    "round_close.py",
                    ["report-route", "--role", "invalid", "--runtime", "claude-code"],
                    cwd=self.root,
                )
        finally:
            if previous is None:
                os.environ.pop("PLUMBRULE_E2E_STEP_LOG", None)
            else:
                os.environ["PLUMBRULE_E2E_STEP_LOG"] = previous
        self.assertFalse(log.exists())

    def test_status_comparison_ignores_lines_removed_by_another_process(self) -> None:
        before = "?? tests/.workflow-fixture-hme74xd2/\n M tracked.py"
        after = "?? tests/.workflow-fixture-new/\n M tracked.py"

        self.assertEqual(
            {"?? tests/.workflow-fixture-new/"}, _new_status_lines(before, after)
        )

    def test_repair_round(self) -> None:
        self.prepare("repair_round", "repair-run-1", cards="IMPL-1")
        self.writer_commits("repair-run-1")
        self.close_round("repair_round", "repair-run-1", 1)
        report = self._manual_implementation_report(
            cards=("IMPL-1",),
            wave_status="wave 1: blocked — repair fixture stops before its final integration gate; wave 2: blocked — not attempted in this repair",
        )
        result = self.launch_verify(
            "repair_round",
            report,
            collections=(self.records / "repair-run-1" / "collect.json",),
            cards=("IMPL-1",),
            wave=1,
        )
        self.assertEqual("launch-verify", result["command"])
        self.assertEqual("ok", result["status"])

    def test_full_flow(self) -> None:
        self.prepare("full_flow", "run-1", wave=1)
        self.writer_commits("run-1")
        first = self.close_round("full_flow", "run-1", 1)
        self.assertEqual("ok", first["status"])
        self.retain_final_writer_captures("run-1")
        self.prepare("full_flow", "run-2", wave=2)
        self.writer_commits("run-2")
        final = self.close_round(
            "full_flow",
            "run-2",
            2,
            final=True,
        )
        self.assertEqual("ok", final["status"])
        self.retain_final_writer_captures("run-2")
        implementation = self.stub_implementation_report(
            "full_flow",
            ("run-1", "run-2"),
            wave_status=(
                "wave 1: blocked — the first wave closed before final integration; "
                "wave 2: 0 (marker present, log 13B)"
            ),
        )
        collections = tuple(
            self.records / run / "collect.json" for run in ("run-1", "run-2")
        )
        verified = self.launch_verify(
            "full_flow",
            implementation,
            collections=collections,
            cards=("IMPL-1", "IMPL-2"),
            wave=2,
        )
        self.assertEqual(
            ("ok", "launch-verify"), (verified["status"], verified["command"])
        )
        verifier_report = self._verification_report(
            implementation,
            card_outcomes={"IMPL-1": "verified", "IMPL-2": "verified"},
            log_path="full_flow",
        )
        observed = self.observe_verify("full_flow")
        self.assertEqual(
            ("round-close-observe-v1", 1),
            (observed["schema"], observed["iteration"]),
        )
        self.commit_observation(observed)
        resumed = self.resume("full_flow", verifier_report)
        self.assertEqual("verify clean", resumed["phase"])
        outcome = self.launch_outcome(
            "full_flow",
            verifier_report,
            collections=(
                *collections,
                self.records / "verify-full_flow" / "collect-final.json",
            ),
            include_ledger=False,
        )
        self.assertEqual(
            ("ok", "launch-outcome"), (outcome["status"], outcome["command"])
        )

    def test_native_uncommitted(self) -> None:
        self._native_prepare = True
        prepared = self.prepare(
            "native_uncommitted", "native-uncommitted", cards="IMPL-1"
        )
        del self._native_prepare
        capture, commit = self._native_capture(
            "native-uncommitted",
            "Agent 1",
            "src/a.py",
            "VALUE = 'native-uncommitted'\n",
        )
        assert commit is not None
        result = self.close_round(
            "native_uncommitted",
            "native-uncommitted",
            1,
            extra=(
                "--workspace-mode",
                "shared",
                "--shared-serial",
                "--capture",
                str(capture),
                "--writer",
                commit,
            ),
        )
        self.assertEqual("ok", result["status"], (prepared, result))

    def test_native_stacked(self) -> None:
        self._rewrite_plan(both_in_wave_one=True)
        self._native_prepare = True
        self.prepare("native_stacked", "native-stacked")
        del self._native_prepare
        captures: list[Path] = []
        for agent_name, target in (("Agent 1", "src/a.py"), ("Agent 2", "src/b.py")):
            capture, commit = self._native_capture(
                "native-stacked",
                agent_name,
                target,
                f"VALUE = {agent_name!r}\n",
                commit=False,
            )
            self.assertIsNone(commit)
            captures.append(capture)
        commits = []
        for agent_name, target in (("Agent 1", "src/a.py"), ("Agent 2", "src/b.py")):
            git(self.root, "add", "--", target)
            git(self.root, "commit", "--quiet", "--message", f"native {agent_name}")
            commits.append(git(self.root, "rev-parse", "HEAD"))
        extra = ["--workspace-mode", "shared", "--shared-serial"]
        for capture in captures:
            extra.extend(["--capture", str(capture)])
        for commit in commits:
            extra.extend(["--writer", commit])
        result = self.close_round(
            "native_stacked", "native-stacked", 1, extra=tuple(extra)
        )
        self.assertEqual("ok", result["status"])

    def test_launcher_relaunch(self) -> None:
        self._prepare_delegated_fixture("launcher_relaunch", "launcher-relaunch")
        launcher_prompt, returned, model, effort = self._delegated_measure_only_return(
            "launcher-relaunch"
        )
        first = self.directory / "workflow-attempt-1"
        second = self.directory / "workflow-attempt-2"
        self._workflow_transcript(
            launcher_prompt,
            first,
            "launcher-first",
            assistant_text=returned,
            model=model,
            effort=effort,
            session_id="00000000-0000-4000-8000-000000000001",
        )
        self._workflow_transcript(
            launcher_prompt,
            second,
            "launcher-second",
            assistant_text=returned,
            model=model,
            effort=effort,
            session_id="00000000-0000-4000-8000-000000000001",
        )
        # An all-measure-only executor runs on past its empty delivery: the
        # generated pipeline's integrator stage follows the launcher.
        launch = json.loads(
            (self.records / "launcher-relaunch" / "launch-input.json").read_text()
        )
        call = next(
            row
            for row in json.loads(Path(launch["calls"]).read_text())
            if row["agent"] == "Agent 1"
        )
        integrator = next(
            stage for stage in call["workflow_stages"] if stage["role"] == "integrator"
        )
        self._workflow_transcript(
            integrator["prompt"],
            second,
            "integrator",
            assistant_text="fixture integrator\nREMEASUREMENT=PASS",
            model=integrator.get("model"),
            effort=integrator.get("effort"),
            append=True,
        )
        retained = self.step(
            "launcher_relaunch",
            "retain",
            "wave_driver.py",
            "retain",
            "launcher-relaunch",
            "--records-root",
            str(self.records),
            "--workflow-dir",
            str(first),
            "--workflow-dir",
            str(second),
        )
        self.assertTrue(retained["retained"])
        self.assertTrue(
            any(
                "launcher.attempt-2.jsonl" in row["record"]
                for row in retained["retained"]
            )
        )
        result = self.close_round(
            "launcher_relaunch",
            "launcher-relaunch",
            1,
            retain=True,
            extra=(
                "--writer",
                git(self.root, "rev-parse", "HEAD"),
                "--workflow-dir",
                str(first),
                "--workflow-dir",
                str(second),
            ),
        )
        self.assertEqual("ok", result["status"])

    def test_refused_workstream(self) -> None:
        self._rewrite_plan(both_in_wave_one=True)
        self._write_executor_act()
        self._workflow_prepare = True
        environment = dict(os.environ)
        environment["PLUMBRULE_CODEX_BINARY"] = str(self.fixture_runtime)
        try:
            self.prepare(
                "refused_workstream",
                "refused-workstream",
                environment=environment,
            )
        finally:
            del self._workflow_prepare

        run_id = "refused-workstream"
        run_dir = self.records / run_id
        launch = json.loads((run_dir / "launch-input.json").read_text())
        calls = json.loads(Path(launch["calls"]).read_text(encoding="utf-8"))
        workflow_dirs = []
        for agent_name, card, target, status in (
            ("Agent 1", "IMPL-1", "src/a.py", "FAILED"),
            ("Agent 2", "IMPL-2", "src/b.py", "OK"),
        ):
            call = next(row for row in calls if row["agent"] == agent_name)
            spec = json.loads(Path(call["workflow_executor"]).read_text())
            worktree = Path(spec["worktree"])
            git(
                self.root,
                "worktree",
                "add",
                "--quiet",
                "--detach",
                str(worktree),
                spec["base"],
            )
            _write(worktree / target, f"VALUE = {agent_name!r}\n")
            git(worktree, "add", "--", target)
            git(
                worktree,
                "commit",
                "--quiet",
                "--message",
                f"fix: fixture output [{card}]\n\n"
                f"Executed-by: codex {spec['model']} {spec['effort']} (delegated)",
            )
            commit = git(worktree, "rev-parse", "HEAD")
            delivery = json.dumps([target], separators=(",", ":"))
            body = (
                f"{agent_name} — fixture workstream — complete\n"
                f"{card}: {status}\nTerminal state: complete"
            )
            output = (
                "CODEX-EXIT=0\n"
                f"CODEX-MODEL={spec['model']}\n"
                f"CODEX-EFFORT={spec['effort']}\n"
                "CODEX-SANDBOX=workspace-write\n"
                'CODEX-USAGE={"type":"turn.completed","usage":{}}\n'
                f"CODEX-DELIVERY={delivery}\nWRAPPER-EXIT=0\n"
                f"CODEX-FINAL-BEGIN\n{body}\nCODEX-FINAL-END\n"
            )
            prefix = Path(spec["prefix"])
            output_path = Path(str(prefix) + ".out")
            output_path.write_text(output, encoding="utf-8")
            digest = hashlib.sha256(output.encode()).hexdigest()
            Path(str(prefix) + ".done").write_text(digest + "\n", encoding="utf-8")
            returned = (
                f"CODEX-OUT-SHA256={digest}\nCODEX-EXIT=0\nWRAPPER-EXIT=0\n"
                f"CODEX-DELIVERY={delivery}\n"
                f"CODEX-FINAL-BEGIN\n{body}\nCODEX-FINAL-END\n"
            )
            if agent_name == "Agent 2":
                returned = "wrapper died before publishing a receipt\n"
            Path(str(prefix) + ".launcher-return.txt").write_text(
                returned, encoding="utf-8"
            )
            Path(str(prefix) + ".integration.md").write_text(
                "| Card | Kind | Command / reading | Exit | Observed | Commit | Measured at |\n"
                "|---|---|---|---|---|---|---|\n"
                f"| {card} | test | python3 -m unittest tests.test_delivery_flow_e2e | 0 | fixture executor record | {commit} | {commit} |\n"
                f"| {card} | reading | {READING} | 0 | fixture reading recorded | none | {commit} |\n",
                encoding="utf-8",
            )
            record = Path(call["record"])
            record.parent.mkdir(parents=True, exist_ok=True)
            record.write_text(
                "".join(
                    json.dumps(row) + "\n"
                    for row in (
                        {
                            "timestamp": datetime.now(UTC).isoformat(),
                            "type": "session_meta",
                            "payload": {
                                "id": f"worker:agent-{agent_name.rsplit(' ', 1)[1].lower()}",
                                "cwd": str(worktree),
                                "git": {"commit_hash": spec["base"]},
                            },
                        },
                        {
                            "timestamp": datetime.now(UTC).isoformat(),
                            "type": "turn_context",
                            "payload": {
                                "turn_id": f"fixture-turn-{card}",
                                "model": spec["model"],
                                "effort": spec["effort"],
                            },
                        },
                        {
                            "timestamp": datetime.now(UTC).isoformat(),
                            "type": "event_msg",
                            "payload": {
                                "type": "task_started",
                                "turn_id": f"fixture-turn-{card}",
                            },
                        },
                        {
                            "timestamp": datetime.now(UTC).isoformat(),
                            "type": "event_msg",
                            "payload": {
                                "type": "task_complete",
                                "turn_id": f"fixture-turn-{card}",
                                "last_agent_message": body,
                            },
                        },
                    )
                ),
                encoding="utf-8",
            )
            stage = next(
                item for item in call["workflow_stages"] if item["role"] == "launcher"
            )
            workflow_dir = (
                self.directory / f"workflow-{agent_name.replace(' ', '-')}-launcher"
            )
            self._workflow_transcript(
                stage["prompt"],
                workflow_dir,
                f"refused-{card}",
                assistant_text=returned,
                model=stage["model"],
                effort=stage["effort"],
                session_id="00000000-0000-4000-8000-000000000001",
            )
            workflow_dirs.append(workflow_dir)
            integrator = next(
                item for item in call["workflow_stages"] if item["role"] == "integrator"
            )
            integrator_dir = (
                self.directory / f"workflow-{agent_name.replace(' ', '-')}-integrator"
            )
            self._workflow_transcript(
                integrator["prompt"],
                integrator_dir,
                f"refused-{card}-integrator",
                assistant_text="Fixture remeasurement completed.\nREMEASUREMENT=PASS",
                model=integrator["model"],
                effort=integrator["effort"],
            )
            workflow_dirs.append(integrator_dir)
            if status == "FAILED":
                fix = next(
                    item for item in call["workflow_stages"] if item["role"] == "fix"
                )
                fix_dir = (
                    self.directory / f"workflow-{agent_name.replace(' ', '-')}-fix"
                )
                self._workflow_transcript(
                    fix["prompt"],
                    fix_dir,
                    f"refused-{card}-fix",
                    assistant_text="No fix commit; the failed card remains refused.",
                    model=fix["model"],
                    effort=fix["effort"],
                )
                workflow_dirs.append(fix_dir)

        retain_args = ["retain", run_id, "--records-root", str(self.records)]
        for directory in workflow_dirs:
            retain_args.extend(("--workflow-dir", str(directory)))
        retained = self.step(
            "refused_workstream", "retain", "wave_driver.py", *retain_args
        )
        self.assertTrue(retained["retained"])
        extra = tuple(
            argument
            for directory in workflow_dirs
            for argument in ("--workflow-dir", str(directory))
        )
        result = self.close_round(
            "refused_workstream",
            run_id,
            1,
            retain=True,
            extra=extra,
            expected_status="partial",
        )
        self.assertEqual("partial", result["status"])
        close = next(step for step in result["steps"] if step["step"] == "close")
        close_result = json.loads(Path(f"{close['log']}.out").read_text())
        collect = next(
            step for step in close_result["steps"] if step["step"] == "collect"
        )
        self.assertEqual(
            "ok", collect["status"], f"refused_workstream/close-round: {close_result}"
        )
        self.assertTrue(
            any(
                refusal.startswith("Agent 2 (IMPL-2):")
                for refusal in result["handover_refusals"]
            ),
            result,
        )
        collection = json.loads((run_dir / "collect.json").read_text())
        manifest = collection["manifest"]
        cards_by_agent = {
            worker.get("agent"): set(worker.get("cards", []))
            for worker in manifest["workers"]
            if worker.get("agent")
        }
        self.assertEqual({"IMPL-1"}, cards_by_agent.get("Agent 1"), collection)
        self.assertIsNone(cards_by_agent.get("Agent 2"), collection)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_an_unadmitted_writer_recovery_reaches_an_admitted_verifier_launch(
        self,
    ) -> None:
        previous_guide = GUIDE
        guide = "docs/impl-guides/fixture-e2e-unadmitted-writer-guide-20261024-0000.md"
        guide_patch = patch("tests.test_delivery_flow_e2e.GUIDE", guide)
        guide_patch.start()
        self.addCleanup(guide_patch.stop)
        for path in (guide, GOAL, PLAN):
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            contents = (
                (self.root / previous_guide).read_text(encoding="utf-8")
                if path == guide
                else target.read_text(encoding="utf-8")
            )
            target.write_text(contents.replace(previous_guide, guide), encoding="utf-8")
        git(self.root, "add", "--", guide, GOAL, PLAN)
        git(
            self.root,
            "commit",
            "--quiet",
            "--message",
            "fixture recovery guide with current round base",
        )
        with patch.object(
            self, "writer_commits", wraps=self.writer_commits
        ) as writer_stub:
            card_base = git(self.root, "rev-parse", "HEAD")
            product = self.root / "src" / "a.py"
            product.parent.mkdir(parents=True, exist_ok=True)
            product.write_text("VALUE = 'recovered'\n", encoding="utf-8")
            git(self.root, "add", "--", "src/a.py")
            git(self.root, "commit", "--quiet", "--message", "card bytes IMPL-1")
            card_commit = git(self.root, "rev-parse", "HEAD")
            self.assertEqual(card_base, git(self.root, "rev-parse", f"{card_commit}^"))

            decision = "docs/audits/operator-decisions-fixture-e2e.md#UW-01"
            register = self.root / decision.partition("#")[0]
            register.parent.mkdir(parents=True, exist_ok=True)
            register.write_text(
                "# Operator decisions\n\n"
                "| Decision | Guide | Cards | Commits | Reason | Operator | Status |\n"
                "|---|---|---|---|---|---|---|\n"
                f"| UW-01 | {GUIDE} | IMPL-1 | {card_commit} | writer return absent | "
                "Mateusz | approved |\n",
                encoding="utf-8",
            )
            git(self.root, "add", "--", register.relative_to(self.root).as_posix())
            git(self.root, "commit", "--quiet", "--message", "approved recovery act")
            act_commit = git(self.root, "rev-parse", "HEAD")

            negative_capture = self.auxiliary_step(
                "unadmitted_negative",
                "capture",
                "round_evidence.py",
                "capture",
                "--root",
                str(self.root),
                "--expected-base",
                card_base,
                "--integration-owner",
                "orchestrator:integration-negative",
            )
            negative_capture_path = self.directory / "unadmitted-negative-capture.json"
            negative_capture_path.write_text(
                json.dumps(negative_capture), encoding="utf-8"
            )
            negative_collection = self.auxiliary_step(
                "unadmitted_negative",
                "collect",
                "round_evidence.py",
                "collect",
                "--root",
                str(self.root),
                "--guide",
                GUIDE,
                "--wave",
                "1",
                "--capture",
                str(negative_capture_path),
                "--admitted-head",
                act_commit,
                "--cards",
                "IMPL-1",
                "--integration-only",
                "--integration-path",
                "src/a.py",
                "--integration-repair",
                "src/a.py=negative control carries the card commit under integration ownership",
            )
            negative_collection_path = (
                self.directory / "unadmitted-negative-collection.json"
            )
            negative_collection_path.write_text(
                json.dumps(negative_collection), encoding="utf-8"
            )

            recovered = self.auxiliary_step(
                "unadmitted_recovery",
                "capture",
                "round_evidence.py",
                "capture",
                "--root",
                str(self.root),
                "--expected-base",
                card_base,
                "--agent",
                "Agent 1",
                "--runtime",
                "codex",
                "--unadmitted",
                decision,
            )
            self.assertEqual(
                (decision, [card_commit], "none"),
                (
                    recovered["unadmitted_writer"]["decision"],
                    recovered["unadmitted_writer"]["commits"],
                    recovered["unadmitted_writer"]["native_record"],
                ),
            )
            recovery_capture_path = self.directory / "unadmitted-recovery-capture.json"
            recovery_capture_path.write_text(json.dumps(recovered), encoding="utf-8")
            act_capture = self.auxiliary_step(
                "unadmitted_recovery",
                "capture-act-integration",
                "round_evidence.py",
                "capture",
                "--root",
                str(self.root),
                "--expected-base",
                card_commit,
                "--integration-owner",
                "orchestrator:integration-unadmitted-act",
            )
            act_capture_path = self.directory / "unadmitted-act-integration.json"
            act_capture_path.write_text(json.dumps(act_capture), encoding="utf-8")
            collected = self.auxiliary_step(
                "unadmitted_recovery",
                "collect",
                "round_evidence.py",
                "collect",
                "--root",
                str(self.root),
                "--guide",
                GUIDE,
                "--wave",
                "1",
                "--capture",
                str(recovery_capture_path),
                "--capture",
                str(act_capture_path),
                "--admitted-head",
                act_commit,
                "--cards",
                "IMPL-1",
            )
            run_id = "unadmitted-recovery"
            run_dir = self.records / run_id
            run_dir.mkdir(parents=True)
            (run_dir / "launch-input.json").write_text(
                json.dumps({"wave": 1}), encoding="utf-8"
            )
            (run_dir / "collect.json").write_text(
                json.dumps(collected), encoding="utf-8"
            )
            receipt = next(
                row
                for row in collected["receipts"]
                if row["owner"] == recovered["owner"]
            )
            self.assertEqual(["IMPL-1"], receipt["cards"])
            self.assertEqual(
                [recovered["unadmitted_writer"]], collected["unadmitted_writer"]
            )

            deviation = (
                "unadmitted-writer: IMPL-1 — launch not admitted; decision `"
                + decision
                + f"`; commits `{card_commit}`; native record none; tier unknown; "
                "model unknown; effort unknown; cost unknown"
            )
            report = self._manual_implementation_report(
                cards=("IMPL-1",), deviations=f"- {deviation}"
            )
            report_collection = self._include_report_commit(
                "unadmitted_recovery", run_id, "IMPL-1"
            )

            self.assertFalse((run_dir / "Agent 1.jsonl").exists())
            self.assertFalse(
                any(path.suffix == ".jsonl" for path in run_dir.rglob("*"))
            )
            worktree_lines = git(
                self.root, "worktree", "list", "--porcelain"
            ).splitlines()
            self.assertEqual(
                1, sum(line.startswith("worktree ") for line in worktree_lines)
            )
            writer_stub.assert_not_called()

            negative = self.launch_verify(
                "unadmitted_recovery_negative",
                report,
                collections=(negative_collection_path, report_collection),
                cards=("IMPL-1",),
                wave=1,
                refusal=(1, ""),
            )
            self.assertIn(
                "missing card receipts: IMPL-1",
                json.dumps(negative),
                json.dumps(negative),
            )
            verified = self.launch_verify(
                "unadmitted_recovery_positive",
                report,
                collections=(run_dir / "collect.json", report_collection),
                cards=("IMPL-1",),
                wave=1,
            )
            self.assertEqual(
                ("ok", "launch-verify"),
                (verified["status"], verified["command"]),
            )
            unchanged = subprocess.run(
                [
                    "git",
                    "-C",
                    str(self.root),
                    "diff",
                    "--quiet",
                    card_commit,
                    "HEAD",
                    "--",
                    "src",
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(0, unchanged.returncode)

    def test_skipped_card(self) -> None:
        self._rewrite_plan(both_in_wave_one=True)
        self.prepare("skipped_card", "skipped-run")
        self._no_op_collection("skipped_card", "skipped-run", "IMPL-1")
        self.writer_commits("skipped-run", cards=("IMPL-2",))
        self.close_round("skipped_card", "skipped-run", 1)
        report = self._manual_implementation_report(
            cards=("IMPL-1", "IMPL-2"),
            outcome="implemented",
            card_outcomes={"IMPL-1": "skipped", "IMPL-2": "implemented"},
            wave_status="wave 1: blocked — skipped-card fixture does not run final integration",
        )
        report_collection = self._include_report_commit(
            "skipped_card", "skipped-run", "IMPL-2"
        )
        verified = self.launch_verify(
            "skipped_card",
            report,
            collections=(
                self.records / "skipped-run" / "collect.json",
                report_collection,
            ),
            cards=("IMPL-1", "IMPL-2"),
            wave=1,
        )
        self.assertEqual(
            ("ok", "launch-verify"), (verified["status"], verified["command"])
        )

    def test_failed_card_no_bytes(self) -> None:
        self._rewrite_plan(both_in_wave_one=True)
        self.prepare("failed_card_no_bytes", "failed-no-bytes-run")
        self._no_op_collection("failed_card_no_bytes", "failed-no-bytes-run", "IMPL-1")
        self.writer_commits("failed-no-bytes-run", cards=("IMPL-2",))
        self.close_round("failed_card_no_bytes", "failed-no-bytes-run", 1)
        report = self._manual_implementation_report(
            cards=("IMPL-1", "IMPL-2"),
            outcome="implemented",
            card_outcomes={"IMPL-1": "failed", "IMPL-2": "implemented"},
            wave_status="wave 1: blocked — failed-card fixture does not run final integration",
        )
        report_collection = self._include_report_commit(
            "failed_card_no_bytes", "failed-no-bytes-run", "IMPL-2"
        )
        verified = self.launch_verify(
            "failed_card_no_bytes",
            report,
            collections=(
                self.records / "failed-no-bytes-run" / "collect.json",
                report_collection,
            ),
            cards=("IMPL-1", "IMPL-2"),
            wave=1,
        )
        self.assertEqual(
            ("ok", "launch-verify"), (verified["status"], verified["command"])
        )

    def test_multi_collection_verify(self) -> None:
        self.prepare_writers_close("multi_collection_verify", "multi-run-1", 1)
        self.prepare_writers_close("multi_collection_verify", "multi-run-2", 2)
        report = self._manual_implementation_report(
            cards=("IMPL-1", "IMPL-2"),
            wave_status="wave 1: blocked — non-final wave close; wave 2: blocked — multi-collection verification path",
        )
        result = self.launch_verify(
            "multi_collection_verify",
            report,
            collections=tuple(
                self.records / run / "collect.json"
                for run in ("multi-run-1", "multi-run-2")
            ),
            cards=("IMPL-1", "IMPL-2"),
            wave=2,
        )
        self.assertEqual(("ok", "launch-verify"), (result["status"], result["command"]))

    def test_collect_adoption(self) -> None:
        self.prepare("collect_adoption", "adoption-run", cards="IMPL-1")
        self._adopt_extra = True
        self.writer_commits("adoption-run")
        del self._adopt_extra
        result = self.close_round(
            "collect_adoption",
            "adoption-run",
            1,
            extra=(
                "--integration-path",
                "src/adopted.py",
                "--integration-repair",
                "src/adopted.py=approved fixture adoption",
            ),
        )
        adoptions = json.loads(
            (self.records / "adoption-run" / "collect.json").read_text()
        )["integration_adoption"]
        self.assertEqual("ok", result["status"])
        self.assertEqual("src/adopted.py", adoptions[0]["path"])

    def test_measure_only(self) -> None:
        self._rewrite_plan(measure_only=True)
        self.prepare("measure_only", "measure-only-run", cards="IMPL-1")
        self.writer_commits("measure-only-run")
        result = self.close_round("measure_only", "measure-only-run", 1)
        self.assertEqual("ok", result["status"])

    def test_discharged_partial(self) -> None:
        self.prepare_writers_close("discharged_partial", "discharge-run-1", 1)
        self.prepare_writers_close("discharged_partial", "discharge-run-2", 2)
        self.retain_final_writer_captures("discharge-run-2")
        decision = (
            self.root / "docs" / "audits" / "fixture-e2e-decision-20261024-0200.md"
        )
        decision.write_text(
            "# Fixture operator decision\n\n"
            "## Finding decisions\n"
            "| Finding | Decision | Confirmed by | Reason | Revisit when | Convergence evidence |\n"
            "|---|---|---|---|---|---|\n"
            f"| `{SOURCE}#OP-01` | discharged | operator fixture | IMPL-1's DoD pins a fixture count later rounds legitimately moved, so no legal edit satisfies it | the pinned count becomes the current fixture reading again | `{GUIDE}#IMPL-1` cannot converge |\n\n"
            "## Handoff\n"
            f"- Source: `{SOURCE}`\n"
            f"- Scope: `{SOURCE}#OP-01`\n"
            "- State: `decided`\n- Evidence: `fixture decision`\n- Next: `none`\n",
            encoding="utf-8",
        )
        git(self.root, "add", "--", decision.relative_to(self.root).as_posix())
        git(self.root, "commit", "--quiet", "--message", "fixture discharge decision")
        implementation = self._manual_implementation_report(
            cards=("IMPL-1", "IMPL-2"),
            wave_status="wave 1: blocked — non-final wave close; wave 2: blocked — discharge fixture",
        )
        collections = tuple(
            self.records / run_id / "collect.json"
            for run_id in ("discharge-run-1", "discharge-run-2")
        )
        verified = self.launch_verify(
            "discharged_partial",
            implementation,
            collections=collections,
            cards=("IMPL-1", "IMPL-2"),
            wave=2,
        )
        self.assertEqual(
            ("ok", "launch-verify"), (verified["status"], verified["command"])
        )
        verification = self._verification_report(
            implementation,
            card_outcomes={"IMPL-1": "partial", "IMPL-2": "verified"},
            path="docs/impl-guides/fixture-e2e-impl-guide-20261024-0000-verify-report-20261024-0210.md",
            log_path="discharged_partial",
        )
        observed = self.observe_verify("discharged_partial")
        self.commit_observation(observed)
        resumed = self.resume("discharged_partial", verification)
        self.assertEqual(
            ("verify clean", []),
            (resumed["phase"], resumed["dirty"]),
            "discharged_partial/resume: discharged partial card stays out of dirty",
        )
        outcome = self.launch_outcome(
            "discharged_partial",
            verification,
            collections=(
                *collections,
                self.records / "verify-discharged_partial" / "collect-final.json",
            ),
            include_ledger=False,
        )
        self.assertEqual(
            ("ok", "launch-outcome"), (outcome["status"], outcome["command"])
        )

    def _mid_round_observation(self, phase: str) -> None:
        # An inner re-dispatch amendment needs an `implement` observation inside
        # round 1; resume replays it before that round's verification, whose IV
        # it could not have carried.
        self.prepare_writers_close("mid_round_observation", "mid-run-1", 1)
        self.prepare_writers_close("mid_round_observation", "mid-run-2", 2)
        targets = (f"{SOURCE}#OP-01", f"{SOURCE}#OP-02")
        ledger = str(self.root / self.ledger)
        common = ("--root", str(self.root), "--ledger", ledger, "--guide", GUIDE)
        tail = ("--progress-render", "--gate", "none", "--terminator", "none")
        mid = self.step(
            "mid_round_observation",
            "observe",
            "round_close.py",
            "observe",
            *common,
            "--iter",
            "1",
            "--delivery-round",
            "1",
            "--phase",
            phase,
            "--round-cost",
            "1",
            *tail,
            "--previous",
            str(self.initial_snapshot_path),
            *(arg for ref in targets for arg in ("--target-subset", ref)),
        )
        self.commit_observation(mid)
        implementation = self._manual_implementation_report(
            cards=("IMPL-1", "IMPL-2"),
            wave_status="wave 1: blocked — non-final wave close; wave 2: blocked — mid-round fixture",
        )
        path = "docs/impl-guides/fixture-e2e-impl-guide-20261024-0000-verify-report-20261024-0220.md"
        iv = f"{path}#IV-01"
        verification = self._verification_report(
            implementation,
            card_outcomes={"IMPL-1": "partial", "IMPL-2": "verified"},
            path=path,
            log_path="mid_round_observation",
            findings={
                "Findings": {
                    "columns": [
                        "ID",
                        "Type",
                        "Severity",
                        "Source",
                        "Location",
                        "Problem",
                        "Recommendation",
                    ],
                    "rows": [
                        [
                            "IV-01",
                            "Fixture drift",
                            "💡 low",
                            "IMPL-1",
                            "`fixture.txt`",
                            "The fixture output is stale. Reach: pipeline; trigger: fixture reading; evidence: fixture",
                            "Refresh the fixture output.",
                        ]
                    ],
                },
                "Expected effects": {
                    "columns": [
                        "Finding",
                        "Observable",
                        "Read how",
                        "Value at emission",
                    ],
                    "rows": [
                        [
                            f"`{iv}`",
                            "fixture output",
                            "`python3 -c \"print('fixture')\"`",
                            "stale",
                        ]
                    ],
                },
            },
        )
        observed = self.step(
            "mid_round_observation",
            "observe",
            "round_close.py",
            "observe",
            *common,
            "--iter",
            "2",
            "--delivery-round",
            "1",
            "--phase",
            "verify dirty",
            "--round-cost",
            "0",
            *tail,
            "--previous",
            mid["snapshot"],
            "--target-subset",
            targets[0],
            "--target-subset",
            iv,
        )
        self.commit_observation(observed)
        resumed = self.resume("mid_round_observation", verification)
        self.assertEqual(
            ("verify dirty", [f"{GUIDE}#IMPL-1"]),
            (resumed["phase"], resumed["dirty"]),
        )

    def test_mid_round_observation(self) -> None:
        self._mid_round_observation("implement")

    def test_mid_round_observation_under_another_phase_label(self) -> None:
        self._mid_round_observation("verify")

    def test_sibling_runs_close(self) -> None:
        self._rewrite_plan(both_in_wave_one=True)
        self.prepare("sibling_runs_close", "sibling-run-1", cards="IMPL-1")
        self.prepare("sibling_runs_close", "sibling-run-2", cards="IMPL-2")
        self.writer_commits("sibling-run-1")
        self.writer_commits("sibling-run-2")
        result = self.close_round(
            "sibling_runs_close",
            "sibling-run-2",
            1,
            extra=("--with-run", "sibling-run-1"),
        )
        self.assertEqual("ok", result["status"])
