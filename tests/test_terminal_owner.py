"""Terminal public driver through account-free fresh stdio and CLI protocols."""

from __future__ import annotations

import hashlib
import io
import json
import os
import shlex
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import patch

from tests.claude_model_fixture import write_cache
from tests.test_codex_runtime import codex_runtime_fixture
from tests.test_launch_preconditions import launch_fixture
from tests import test_round_close as round_tests
from tests.test_round_close import git
from tests.test_round_close_outcome_resume import OutcomeResumeFixture
from tools import (
    codex_runtime,
    context_packet,
    round_close,
    round_evidence,
    terminal_owner as subject,
)
from tools.durable_projection import PROJECTION_FIELDS, project_artifact
from tools.protected_runtime_record import canonical_json, validate_record_bytes
from tools.report_preflight import _bind_cost_digest, bind_cost_receipt
from tools.worker_terminal_record import collect_receipts

TOOLKIT = Path(__file__).resolve().parents[1]
# Both native fixtures complete their owner's task at this instant.
FIXTURE_COMPLETED_AT = "2099-01-01T00:00:02Z"
BOUND_NEXT = (
    "Operator-approved continuation required; no implementation attempt admitted."
)


class CleanClosingFixture(OutcomeResumeFixture):
    """Publish achieved roots after the fixture's genuine retained observations."""

    def add_outcome(self, *, second: bool = False) -> None:
        path, source = (
            (self.second_outcome, self.sources[1])
            if second
            else (self.outcome, self.sources[0])
        )
        self.write(
            path,
            f"# Outcome review\n\n**Source report:** `{source}`\n"
            f"**Closing report:** `{self.verification}`\n**Mode:** closing\n\n"
            "## Measurements\n\n| Finding | Class | Observable | Value at emission | Value now | Read how |\n|---|---|---|---|---|---|\n"
            f"| `{source}#OP-01` | achieved | fixture behavior | red | green | independent fixture read |\n"
            + self.admission("outcome-second" if second else "outcome-first")
            + self.handoff(source, "achieved"),
        )
        self.commit("publish fresh achieved closing outcome")


def project_cli(root: Path, artifact: str, commit: str) -> subprocess.CompletedProcess:
    """The public compact-projection consumer, run as a caller runs it."""
    return subprocess.run(
        [
            sys.executable,
            str(TOOLKIT / "tools/durable_projection.py"),
            "--root",
            str(root),
            "--artifact",
            artifact,
            "--commit",
            commit,
        ],
        capture_output=True,
        text=True,
        check=False,
    )


def rebind_receipt(text: str) -> str:
    """Bind the ledger's receipt digest again, as a careful forger would."""
    payload = text.rpartition("## Runtime cost receipt\n\n```json\n")[2].split(
        "\n```", 1
    )[0]
    zeroed = canonical_json({**json.loads(payload), "artifact_sha256": "0" * 64})
    return _bind_cost_digest(text.replace(payload, zeroed, 1), zeroed)


class TerminalOwnerTests(unittest.TestCase):
    def setUp(self) -> None:
        helper = round_tests.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.fixture, self.root = helper, helper.root
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.records = Path(scratch.name)
        self.binary, self.context = launch_fixture(self.records)
        self.base = git(self.root, "rev-parse", "HEAD")
        record = self.admission_record()
        goal = self.root / "docs/impl-guides/first-guide-goal.md"
        goal.write_text(
            goal.read_text().replace("**Round bound:** 50", "**Round bound:** 4")
        )
        for artifact in self.root.rglob("*.md"):
            artifact.write_text(
                artifact.read_text().replace(
                    "**Delivery round:** 4 of 50", "**Delivery round:** 4 of 4"
                )
            )
        self.bind_context(
            helper,
            record,
            guide=helper.guide,
            verification=helper.verification,
            reports=(helper.verification,),
            output="docs/impl-guides/first-guide-ledger-20260923-1200.md",
            evidence=helper.verification + "#IMPL-2 partial",
        )

    def admission_record(self) -> dict:
        return {
            "schema": "direct-protected-admission-v1",
            "admission_started_at": "2026-01-01T02:00:00Z",
            "verifier_resolved_model": "fixture",
            "verifier_resolved_effort": "high",
            "direct_launch_receipt": {
                "accepted_model": "fixture",
                "accepted_effort": "high",
                "admitted_writer_owners": ["fixture-writer"],
                "execution_owner": "prior-independent",
                "verdict_owner": "prior-independent",
                "expected_base": self.base,
                "issued_at": "2026-01-01T02:00:00Z",
                "no_history_run_id": "prior-independent",
            },
            "admitted_writer_rows": [
                {
                    "owner": "fixture-writer",
                    "final_head": self.base,
                    "joined_at": "2026-01-01T01:00:00Z",
                    "terminal_state": "complete",
                    "workspace_closeout": "clean",
                }
            ],
        }

    def bind_context(
        self, helper, record, *, guide, verification, reports, output, evidence
    ) -> None:
        """Inject the admission into every chain report, commit and bind one context."""
        for report in reports:
            verify = self.root / report
            verify.write_text(
                verify.read_text().replace(
                    '{"fixture": "independence validation is isolated in these chain tests"}',
                    canonical_json(record),
                )
            )
        helper.commit()
        self.head = git(self.root, "rev-parse", "HEAD")
        owner = "orchestrator-fixture"
        receipt = collect_receipts(
            [{"owner": owner, "cards": [], "owned_paths": [], "role": "integration"}],
            self.head,
            "isolated",
            [
                {
                    "owner": owner,
                    "final_head": self.head,
                    "actual_changed_paths": [],
                    "terminal_state": "complete",
                    "workspace_closeout": "clean",
                    "collector_status": "no-op",
                }
            ],
            [],
            root=self.root,
        )[0]
        collected = {
            "manifest": {
                "workers": [
                    {
                        "owner": owner,
                        "cards": [],
                        "owned_paths": [],
                        "role": "integration",
                    }
                ]
            },
            "receipts": [receipt],
            "writers": [
                {
                    "owner": owner,
                    "final_head": self.head,
                    "joined_at": "2026-01-01T03:00:00Z",
                    "workspace_closeout": "clean",
                    "terminal_receipt": receipt,
                }
            ],
        }
        (self.records / "collected.json").write_text(json.dumps(collected))
        (self.records / "commit.txt").write_text(
            "docs: independent terminal fixture ledger\n"
        )
        metadata = {
            "task_class": "verification",
            "orchestrator_runtime": "codex",
            "execution_runtime": "codex",
            "record": str(self.records / "native.json"),
            "catalogue": str(self.records / "models.json"),
            "calls": str(self.records / "calls.json"),
            "terminal_owner": {
                "schema": subject.ROLE,
                "root": str(self.root),
                "guide": guide,
                "verification": verification,
                "ledger": helper.ledger.relative_to(self.root).as_posix(),
                "outcomes": [],
                "output": output,
                "expected_base": self.head,
                "orchestrator_owner": owner,
                "collected": [str(self.records / "collected.json")],
                "message_file": str(self.records / "commit.txt"),
            },
        }
        self.context.write_text(json.dumps(metadata))
        self.output = self.root / metadata["terminal_owner"]["output"]
        self.result = {
            "schema": subject.RESULT,
            "state": "blocked",
            "assessment": "Fixture only: bound is exhausted and one card remains partial; no product success.",
            "business_criteria": [
                {
                    "id": "BC-1",
                    "passed": False,
                    "evidence": evidence,
                }
            ],
            "global_gates": [
                {
                    "id": name,
                    "passed": True,
                    "evidence": verification + " global checks PASS",
                }
                for name in ("full regression", "quality gates", "holistic audit")
            ],
            "costs": {
                "tokens": "unavailable",
                "money": "unavailable",
                "wall clock": "fixture native run, bounded 30 seconds",
                "coordination": "1 independent fixture owner launch",
            },
        }
        self.previous = Path.cwd()
        os.chdir(self.records)
        self.addCleanup(os.chdir, self.previous)
        self.addCleanup(patch.stopall)
        patch.dict(os.environ, {"CODEX_HOME": str(self.records)}).start()

    def codex_fixture(self):
        """Fresh native protocol fixture; sandbox capability is independently tested.

        Only readiness is substituted inside this in-process fixture dispatch. The
        subprocess runtime, model/list, generated payload, native admission and
        publication remain the production path; no live model is invoked.
        """
        from tools import codex_thread
        from tools.protected_workspace import ProtectedWorkspace

        self.binary = codex_runtime_fixture(self.records / "fresh-runtime")
        returned = self.records / "returned.json"
        returned.write_text(json.dumps(self.result))
        requests = self.records / "native-tools.json"
        requests.write_text(
            json.dumps([{"tool": "plumbrule_admission", "arguments": {}}])
        )
        patch.dict(
            os.environ,
            {
                "PLUMBRULE_CODEX_BINARY": str(self.binary),
                "TERMINAL_FIXTURE_RESULT": str(returned),
                "CODEX_FIXTURE_TOOLS": str(requests),
            },
        ).start()
        real = round_close.run_step

        def steps(step, argv, *, cwd=None):
            if step == "terminal/launch":
                with patch.object(
                    ProtectedWorkspace, "readiness", return_value={"fixture": True}
                ):
                    status = codex_thread.main(argv[2:])
                if status:
                    raise round_close.RoundCloseError(
                        f"fixture native launch failed: {status}"
                    )
                return "fixture fresh native transport completed"
            return real(step, argv, cwd=cwd)

        return steps

    def dispatch(self, *, gate_failure=False):
        native_steps = self.codex_fixture()

        def steps(step, argv, *, cwd=None):
            if step == "terminal/gate":
                if gate_failure:
                    raise round_close.RoundCloseError("terminal gate refused")
                # Gate classification/reader suites are tested separately. Native
                # transport, Git, admission, result collection and mint are real here.
                return "fixture staged-role gate passed"
            return native_steps(step, argv, cwd=cwd)

        with patch.object(round_close, "run_step", side_effect=steps):
            result = subject.launch(self.context, timeout=30)
        messages = [
            json.loads(line)
            for line in (self.binary.parent / "fresh-messages.jsonl")
            .read_text()
            .splitlines()
        ]
        admission_responses = [
            row for row in messages if row.get("id") == "tool-0" and "result" in row
        ]
        self.assertEqual(1, len(admission_responses))
        self.assertTrue(
            admission_responses[0]["result"]["success"], admission_responses
        )
        admitted = json.loads(
            admission_responses[0]["result"]["contentItems"][0]["text"]
        )
        self.assertEqual("thread-fixture", admitted["state"]["execution_owner"])
        return result, SimpleNamespace(messages=messages)

    def claude_fixture(
        self, *, delay=0, error=False, bootstrap=True, model_evidence=True, reads=()
    ):
        """An account-free CLI protocol fixture, never live Claude validation.

        Each ``reads`` template, ``{prefix}`` standing for the recorded read-source
        command, runs for real and is returned as one more Bash call.
        """
        metadata = json.loads(self.context.read_text())
        metadata.update(orchestrator_runtime="claude-code", execution_runtime="claude")
        metadata.pop("catalogue")
        self.context.write_text(json.dumps(metadata))
        result_path = self.records / "returned.json"
        result_path.write_text(json.dumps(self.result))
        binary = self.records / "claude"
        binary.write_text(
            f"#!{sys.executable}\n"
            + """import json, os, pathlib, re, shlex, subprocess, sys, time
assert "CLAUDE_CODE_EFFORT_LEVEL" not in os.environ
assert "CLAUDE_EFFORT" not in os.environ
if "--version" in sys.argv:
    print("2.1.280 (Claude Code protocol fixture)")
    raise SystemExit(0)
args = sys.argv
value = lambda flag: args[args.index(flag) + 1]
session = value("--session-id")
root = pathlib.Path.cwd()
native = pathlib.Path(os.environ["CLAUDE_CONFIG_DIR"]) / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(root)) / (session + ".jsonl")
prompt = sys.stdin.read()
time.sleep(float(os.environ["TERMINAL_FIXTURE_DELAY"]))
if os.environ["TERMINAL_FIXTURE_ERROR"] == "yes":
    print(json.dumps({"type": "result", "subtype": "success", "is_error": True, "session_id": session, "result": "not authenticated"}), flush=True)
    raise SystemExit(1)
envelope = json.loads(prompt.split("--- protected dispatch envelope ---\\n", 1)[1].split("\\n\\n--- protected task ---", 1)[0])
commands = envelope["envelope"]["read_only_bootstrap"]
protocol_root = prompt.split("Resolved toolkit: ", 1)[1].splitlines()[0]
assert value("--add-dir") == str(pathlib.Path(protocol_root) / "references")
assert "Bash" in value("--tools").split(",")
settings = json.loads(value("--settings"))["sandbox"]
assert settings["enabled"] and settings["failIfUnavailable"] and not settings["allowUnsandboxedCommands"]
assert str(root) in settings["filesystem"]["denyWrite"]
assert str(pathlib.Path.home()) in settings["filesystem"]["denyWrite"]
assert not settings["filesystem"]["disabled"]
assert settings["filesystem"]["denyRead"] == ["/"]
assert settings["filesystem"]["allowWrite"] == [envelope["envelope"]["runtime_scratch"], "/dev/null"]
assert os.environ["CLAUDE_CODE_TMPDIR"] == envelope["envelope"]["runtime_scratch"]
assert settings["network"]["deniedDomains"] == ["*"]
assert all("Bash(" + command + ")" in args for command in commands.values())
text = pathlib.Path(os.environ["TERMINAL_FIXTURE_RESULT"]).read_text()
rows = [
    {"type": "user", "cwd": str(root), "sessionId": session, "timestamp": "2099-01-01T00:00:00Z", "message": {"role": "user", "content": prompt}},
    {"type": "assistant", "cwd": str(root), "sessionId": session, "timestamp": "2099-01-01T00:00:02Z", "effort": value("--effort"), "message": {"model": value("--model"), "role": "assistant", "stop_reason": "end_turn", "content": [{"type": "text", "text": text}]}},
]
final = rows.pop()
for number, command in enumerate(commands.values() if os.environ["TERMINAL_FIXTURE_BOOTSTRAP"] == "yes" else []):
    checked = subprocess.run(shlex.split(command), capture_output=True, text=True, check=True)
    tool = "bootstrap-" + str(number)
    rows.append({"type": "assistant", "cwd": str(root), "sessionId": session, "timestamp": "2099-01-01T00:00:01Z", "effort": value("--effort"), "message": {"model": value("--model"), "role": "assistant", "stop_reason": "tool_use", "content": [{"type": "tool_use", "name": "Bash", "id": tool, "input": {"command": command}}]}})
    rows.append({"type": "user", "cwd": str(root), "sessionId": session, "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": tool, "content": checked.stdout, "is_error": False}]}, "toolUseResult": {"stdout": checked.stdout, "stderr": checked.stderr, "interrupted": False}})
for number, template in enumerate(json.loads(os.environ["TERMINAL_FIXTURE_READS"])):
    command = template.replace("{prefix}", envelope["envelope"].get("read_source_command", ""))
    read = subprocess.run(shlex.split(command), capture_output=True, text=True)
    tool = "read-" + str(number)
    rows.append({"type": "assistant", "cwd": str(root), "sessionId": session, "timestamp": "2099-01-01T00:00:01Z", "effort": value("--effort"), "message": {"model": value("--model"), "role": "assistant", "stop_reason": "tool_use", "content": [{"type": "tool_use", "name": "Bash", "id": tool, "input": {"command": command}}]}})
    rows.append({"type": "user", "cwd": str(root), "sessionId": session, "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": tool, "content": read.stdout, "is_error": read.returncode != 0}]}, "toolUseResult": {"stdout": read.stdout, "stderr": read.stderr, "interrupted": False}})
rows.append(final)
native.parent.mkdir(parents=True, exist_ok=True)
native.write_text("".join(json.dumps(row) + "\\n" for row in rows))
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "session_id": session, "result": text}), flush=True)
"""
        )
        binary.chmod(0o700)
        patch.dict(
            os.environ,
            {
                "PATH": str(self.records) + os.pathsep + os.environ["PATH"],
                "CLAUDE_CONFIG_DIR": str(self.records / "claude-home"),
                "TERMINAL_FIXTURE_RESULT": str(result_path),
                "TERMINAL_FIXTURE_DELAY": str(delay),
                "TERMINAL_FIXTURE_ERROR": "yes" if error else "no",
                "TERMINAL_FIXTURE_BOOTSTRAP": "yes" if bootstrap else "no",
                "TERMINAL_FIXTURE_READS": json.dumps(list(reads)),
                "CLAUDECODE": "fixture-parent-must-not-be-inherited",
            },
        ).start()
        if model_evidence:
            write_cache(self.records / ".claude/cache/model-catalog/fixture.json")
            resolved_pair = subject._resolved_pair

            def fixture_pair(metadata, machine):
                with patch("tools.claude_models.Path.home", return_value=self.records):
                    return resolved_pair(metadata, machine)

            resolver = patch.object(subject, "_resolved_pair", side_effect=fixture_pair)
            resolver.start()
            self.addCleanup(resolver.stop)

    def fixture_gate(self, step, argv, *, cwd=None):
        if step == "terminal/gate":
            return "fixture staged-role gate passed"
        return self.real_step(step, argv, cwd=cwd)

    def assert_projected(self, result: dict, *, gate_state: str, next_action: str):
        """The public consumer projects the public producer's committed ledger."""
        completed = project_cli(self.root, result["ledger"], result["ledger_commit"])
        self.assertEqual((0, ""), (completed.returncode, completed.stderr))
        projection = json.loads(completed.stdout)
        in_process = project_artifact(
            self.root, result["ledger"], result["ledger_commit"]
        )
        self.assertEqual(PROJECTION_FIELDS, tuple(in_process))
        self.assertEqual(in_process, projection)
        machine, _ = subject._subject(json.loads(self.context.read_text()))
        refs = sorted(machine.terminal_target_lineage)
        open_refs = sorted(machine.pointers.target_open_refs)
        self.assertEqual(
            {
                "count": len(refs),
                "open": len(open_refs),
                "closed": len(refs) - len(open_refs),
                "refs": refs,
                "open_refs": open_refs,
            },
            projection["target_refs_and_counts"],
        )
        self.assertEqual(
            (gate_state, next_action),
            (projection["gate_state"], projection["next_action"]),
        )
        # The last admission section is the code-rendered one: the owner's
        # assessment, above it, may quote the heading.
        admission = json.loads(
            self.output.read_text()
            .rpartition("\n## Protected independent admission\n\n```json\n")[2]
            .split("\n```", 1)[0]
        )
        binding = admission["dispatch_payload_binding"]
        # The fixture's own difference: its admission start to its completion.
        elapsed = (
            datetime.fromisoformat(FIXTURE_COMPLETED_AT)
            - datetime.fromisoformat(admission["admission_started_at"])
        ).total_seconds()
        cost = projection["cost_vector"]
        self.assertEqual(
            (
                ["coordination", "prompt_context_bytes", "wall_clock"],
                {
                    "handoffs": 0,
                    "launches": 1,
                    "provenance": "event-identities",
                    "retries": 0,
                    "waits": 0,
                },
                (1.0, 1.0),
                binding["payload_bytes"],
                binding["payload_bytes"]
                + sum(row["bytes"] for row in binding["source_tuple"]),
            ),
            (
                sorted(cost),
                cost["coordination"],
                (elapsed, cost["wall_clock"]["value"]),
                cost["prompt_context_bytes"]["prompt"]["value"],
                cost["prompt_context_bytes"]["context"]["value"],
            ),
        )
        return projection

    def _advance_with_lifecycle_tail(
        self, path: str = "docs/impl-guides/gap-note.md"
    ) -> str:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("lifecycle tail\n", encoding="utf-8")
        self.fixture.commit()
        head = git(self.root, "rev-parse", "HEAD")
        metadata = json.loads(self.context.read_text(encoding="utf-8"))
        metadata["terminal_owner"]["expected_base"] = head
        self.context.write_text(json.dumps(metadata), encoding="utf-8")
        return head

    def test_terminal_launch_collects_a_lifecycle_only_tail(self) -> None:
        self._advance_with_lifecycle_tail()
        result, _ = self.dispatch()
        metadata = json.loads(self.context.read_text(encoding="utf-8"))
        binding = metadata["terminal_owner"]["gap_collection"]
        gap_path = Path(binding["path"])
        self.assertTrue(gap_path.is_file())
        self.assertEqual(
            binding["sha256"], subject._digest(gap_path.read_text(encoding="utf-8"))
        )
        self.assertIn(str(gap_path), metadata["terminal_owner"]["collected"])
        subject.collect(self.context)
        self.assertTrue((self.root / result["ledger"]).is_file())

    def test_terminal_launch_still_refuses_a_product_tail(self) -> None:
        product = self.root / "src" / "product-after-collection.py"
        product.parent.mkdir(parents=True, exist_ok=True)
        product.write_text("value = 1\n", encoding="utf-8")
        self.fixture.commit()
        metadata = json.loads(self.context.read_text(encoding="utf-8"))
        metadata["terminal_owner"]["expected_base"] = git(
            self.root, "rev-parse", "HEAD"
        )
        self.context.write_text(json.dumps(metadata), encoding="utf-8")

        with self.assertRaisesRegex(
            ValueError, "admitted tree changed paths differ from terminal writer union"
        ):
            subject.launch(self.context)
        self.assertFalse(
            self.context.with_name(f"{self.context.stem}.gap-collection.json").exists()
        )

    def test_terminal_collect_refuses_a_gap_collection_changed_after_launch(
        self,
    ) -> None:
        self._advance_with_lifecycle_tail()
        self.claude_fixture()
        collect = subject.collect

        def tamper_then_collect(context: Path) -> dict[str, Any]:
            metadata = json.loads(context.read_text(encoding="utf-8"))
            gap_path = Path(metadata["terminal_owner"]["gap_collection"]["path"])
            gap_path.write_text("{}\n", encoding="utf-8")
            return collect(context)

        with (
            patch.object(subject, "_launch_claude"),
            patch.object(subject, "collect", side_effect=tamper_then_collect),
            self.assertRaisesRegex(
                ValueError, "launch-bound gap collection is absent or changed"
            ),
        ):
            subject.launch(self.context)

    def test_claude_public_cli_result_gate_commit_handoff_and_idempotent_collect(self):
        self.claude_fixture()
        self.real_step = round_close.run_step
        output = io.StringIO()
        with (
            patch.object(round_close, "run_step", side_effect=self.fixture_gate),
            redirect_stdout(output),
        ):
            status = round_close.main(["terminal", "--context", str(self.context)])
        self.assertEqual(0, status)
        lines = output.getvalue().splitlines()
        result = json.loads(lines[0])
        self.assertFalse(result["product_success"])
        self.assertEqual(result["goal_handoff"], lines[1])
        self.assert_projected(
            result, gate_state="blocked (round bound)", next_action=BOUND_NEXT
        )
        self.assertEqual(result, subject.collect(self.context))
        calls = json.loads((self.records / "calls.json").read_text())
        self.assertEqual(1, len(calls))
        self.assertEqual(
            ("claude-code", "claude"),
            (calls[0]["orchestrator_runtime"], calls[0]["runtime"]),
        )
        self.assertNotEqual("orchestrator-fixture", result["owner"])
        self.assertEqual(calls[0]["launcher"]["session_id"], result["owner"])
        payload, errors = round_close.report_preflight.admission_payload(
            self.output.read_text()
        )
        self.assertEqual([], errors)
        self.assertEqual("direct-protected-admission-v2", json.loads(payload)["schema"])
        resumed = round_close.resume(
            root=self.root,
            guide=self.fixture.guide,
            verification=self.fixture.verification,
            ledger=self.fixture.ledger,
        )
        self.assertEqual(
            (4, 4, False),
            (
                resumed["spent_rounds"],
                resumed["round_bound"],
                resumed["launch_admitted"],
            ),
        )

    def test_claude_protocol_refusal_preserves_reason_without_terminal_publication(
        self,
    ):
        self.claude_fixture(bootstrap=False)
        reason = (
            "BLOCKED: canonical protocol is outside cwd; cannot recompute its SHA256."
        )
        (self.records / "returned.json").write_text(reason)
        output, errors = io.StringIO(), io.StringIO()
        with redirect_stdout(output), redirect_stderr(errors):
            status = round_close.main(["terminal", "--context", str(self.context)])
        self.assertEqual(status, 1)
        self.assertEqual(output.getvalue(), "")
        self.assertEqual(
            errors.getvalue().strip(),
            "round close blocked: terminal owner: independent owner refused or returned non-JSON: "
            + json.dumps(reason),
        )
        self.assertFalse(self.output.exists())
        self.assertEqual(self.head, git(self.root, "rev-parse", "HEAD"))

    def test_claude_missing_independent_hash_execution_cannot_publish(self):
        self.claude_fixture(bootstrap=False)
        with self.assertRaisesRegex(
            ValueError, "lacks successful protocol/source hash"
        ):
            subject.launch(self.context)
        self.assertFalse(self.output.exists())
        self.assertEqual(self.head, git(self.root, "rev-parse", "HEAD"))

    def test_claude_nested_assessment_reports_actual_shape_and_cannot_publish(self):
        # Shape returned by the live owner before the prompt specified string values.
        self.result["assessment"] = {"verdict": "Bound is exhausted", "evidence": []}
        self.claude_fixture()
        output, errors = io.StringIO(), io.StringIO()
        with redirect_stdout(output), redirect_stderr(errors):
            status = round_close.main(["terminal", "--context", str(self.context)])
        self.assertEqual(1, status)
        self.assertEqual("", output.getvalue())
        self.assertEqual(
            "round close blocked: terminal owner: independent assessment must be a "
            "non-empty string; received dict",
            errors.getvalue().strip(),
        )
        self.assertFalse(self.output.exists())
        self.assertEqual(self.head, git(self.root, "rev-parse", "HEAD"))

    def test_claude_bootstrap_rejects_changed_hashes_commands_and_missing_results(self):
        self.claude_fixture()
        self.real_step = round_close.run_step
        with patch.object(round_close, "run_step", side_effect=self.fixture_gate):
            subject.launch(self.context)
        metadata = json.loads(self.context.read_text())
        call = json.loads((self.records / "calls.json").read_text())[0]
        rows = [
            json.loads(line)
            for line in Path(call["launcher"]["native_path"]).read_text().splitlines()
        ]
        binding = call["dispatch_payload_binding"]
        for mutation in ("hash", "command", "sandbox", "missing", "dirty", "head"):
            with self.subTest(mutation=mutation):
                changed = json.loads(json.dumps(rows))
                if mutation == "hash":
                    for row in changed:
                        if "toolUseResult" in row:
                            row["toolUseResult"]["stdout"] = row["toolUseResult"][
                                "stdout"
                            ].replace(binding["protocol_sha256"], "0" * 64)
                elif mutation == "command":
                    changed[1]["message"]["content"][0]["input"]["command"] += (
                        " && touch forbidden"
                    )
                elif mutation == "sandbox":
                    changed[1]["message"]["content"][0]["input"][
                        "dangerouslyDisableSandbox"
                    ] = True
                elif mutation == "missing":
                    changed[2]["message"]["content"][0]["is_error"] = True
                elif mutation == "dirty":
                    # The JSON envelope is key-sorted; commands run clean/head/sha256.
                    for row in changed:
                        if row.get("toolUseResult", {}).get("stdout") == "":
                            row["toolUseResult"]["stdout"] = " M product.py"
                else:
                    for row in changed:
                        if (
                            row.get("toolUseResult", {}).get("stdout", "").strip()
                            == self.head
                        ):
                            row["toolUseResult"]["stdout"] = "0" * 40
                with self.assertRaises(ValueError):
                    subject._validate_bootstrap(changed, metadata, binding)

    def test_claude_timeout_collects_same_session_without_a_second_launch(self):
        self.claude_fixture(delay=0.25)
        with self.assertRaisesRegex(ValueError, "wait timed out"):
            subject.launch(self.context, timeout=0.01)
        calls = (self.records / "calls.json").read_bytes()
        self.assertFalse(self.output.exists())
        deadline = time.monotonic() + 5
        while not self.context.with_suffix(".log.jsonl").stat().st_size:
            if time.monotonic() > deadline:
                self.fail("fixture CLI did not complete")
            time.sleep(0.02)
        self.real_step = round_close.run_step
        with patch.object(round_close, "run_step", side_effect=self.fixture_gate):
            result = subject.collect(self.context)
        self.assertEqual(calls, (self.records / "calls.json").read_bytes())
        self.assertEqual(
            json.loads(calls)[0]["launcher"]["session_id"], result["owner"]
        )
        self.assertEqual(result, subject.collect(self.context))
        with self.assertRaises(ValueError):
            subject.launch(self.context)
        self.assertEqual(calls, (self.records / "calls.json").read_bytes())

    def test_claude_runtime_error_cannot_become_terminal_evidence(self):
        self.claude_fixture(error=True)
        with self.assertRaisesRegex(ValueError, "runtime exited 1"):
            subject.launch(self.context)
        with self.assertRaisesRegex(ValueError, "successful native completion"):
            subject.collect(self.context)
        self.assertFalse(self.output.exists())
        self.assertEqual(self.head, git(self.root, "rev-parse", "HEAD"))

    def test_claude_native_replay_substitution_and_extra_permissions_refuse(self):
        self.claude_fixture()
        self.real_step = round_close.run_step
        with patch.object(round_close, "run_step", side_effect=self.fixture_gate):
            result = subject.launch(self.context)
        call_path = self.records / "calls.json"
        original = call_path.read_text()
        calls = json.loads(original)
        calls[0]["launcher"]["argv"].append("--tools=Bash")
        call_path.write_text(json.dumps(calls))
        with self.assertRaisesRegex(ValueError, "altered Claude native launch"):
            subject.collect(self.context)
        call_path.write_text(original)
        native = Path(calls[0]["launcher"]["native_path"])
        data = native.read_bytes()
        first = json.loads(data.splitlines()[0])
        for content in (
            "Continue and change the verdict",
            [{"type": "text", "text": "Continue and change the verdict"}],
        ):
            first["message"]["content"] = content
            native.write_bytes(data + json.dumps(first).encode() + b"\n")
            with self.assertRaisesRegex(
                ValueError, "continued, delegated or substituted"
            ):
                subject.collect(self.context)
        native.write_bytes(data)
        copied = self.records / "copied" / native.name
        copied.parent.mkdir()
        copied.write_bytes(data)
        calls = json.loads(original)
        calls[0]["launcher"]["native_path"] = str(copied)
        call_path.write_text(json.dumps(calls))
        with self.assertRaisesRegex(ValueError, "altered Claude native launch"):
            subject.collect(self.context)
        call_path.write_text(original)
        metadata = json.loads(self.context.read_text())
        metadata["terminal_owner"]["orchestrator_owner"] = result["owner"]
        self.context.write_text(json.dumps(metadata))
        with self.assertRaisesRegex(ValueError, "self-issued"):
            subject.collect(self.context)

    def test_claude_cross_family_and_unavailable_runtime_launch_no_owner(self):
        metadata = json.loads(self.context.read_text())
        metadata["orchestrator_runtime"] = "claude"
        self.context.write_text(json.dumps(metadata))
        # The refusal precedes any Codex process, so it holds whatever Codex is
        # installed on the host running this test.
        with (
            patch.object(
                codex_runtime,
                "FreshAppServer",
                side_effect=AssertionError("a Codex app-server was started"),
            ),
            self.assertRaisesRegex(ValueError, "CAPABILITY_NOT_DELEGABLE"),
        ):
            subject.launch(self.context)
        self.assertFalse((self.records / "calls.json").exists())
        metadata["execution_runtime"] = "claude"
        self.context.write_text(json.dumps(metadata))
        # An empty cache home: the absent runtime is named before any evidence is
        # read, whatever catalogue the host running this test holds.
        with (
            patch.object(subject.shutil, "which", return_value=None),
            patch("tools.claude_models.Path.home", return_value=self.records),
            self.assertRaisesRegex(ValueError, "runtime is unavailable"),
        ):
            subject.launch(self.context)
        self.assertFalse(self.output.exists())
        self.assertFalse((self.records / "calls.json").exists())

    def test_claude_promoted_floor_is_derived_from_the_existing_advisory_table(self):
        from types import SimpleNamespace

        self.claude_fixture()
        metadata = json.loads(self.context.read_text())
        machine, _ = subject._subject(metadata)
        promoted = SimpleNamespace(
            terminal_package_context=SimpleNamespace(start_profile="promoted")
        )
        # A catalogue enumerating no newer release keeps today's terminal pair.
        with patch("tools.claude_models.Path.home", return_value=self.records):
            self.assertEqual(
                ("claude-opus-5-5", "high"),
                subject._resolved_pair(metadata, machine),
            )
            self.assertEqual(
                ("claude-opus-5-5", "high"),
                subject._resolved_pair(metadata, promoted),
            )
        write_cache(
            self.records / ".claude/cache/model-catalog/newest.json",
            extra={"claude-opus-5-6": ["low", "medium", "high", "xhigh", "max"]},
        )
        with patch("tools.claude_models.Path.home", return_value=self.records):
            self.assertEqual(
                ("claude-opus-5-6", "high"),
                subject._resolved_pair(metadata, machine),
            )
            self.assertEqual(
                ("claude-opus-5-6", "high"),
                subject._resolved_pair(metadata, promoted),
            )
        changed = self.records / "runtime.md"
        changed.write_text(
            subject.RUNTIME_EXECUTION_CONTRACT.read_text()
            .replace("Opus 5.5", "Opus 5.6")
            .replace("claude-opus-5-5", "claude-opus-5-6")
        )
        with (
            patch.object(subject, "RUNTIME_EXECUTION_CONTRACT", changed),
            patch("tools.claude_models.Path.home", return_value=self.records),
        ):
            self.assertEqual(
                ("claude-opus-5-6", "high"),
                subject._resolved_pair(metadata, machine),
            )
            self.assertEqual(
                ("claude-opus-5-6", "high"),
                subject._resolved_pair(metadata, promoted),
            )

    def test_the_claude_terminal_owner_launches_the_newest_enumerated_release(self):
        self.claude_fixture()
        write_cache(
            self.records / "newest.json",
            extra={"claude-opus-5-6": ["low", "medium", "high", "xhigh", "max"]},
        )
        cache = self.records / "newest.json"
        stale = write_cache(self.records / "stale.json", now=0)
        capture = subject.claude_models.capture

        def fixture_capture(probes=None, *, now=None):
            return capture(cache, probes, now=now)

        self.real_step = round_close.run_step
        # Without fresh evidence the public launch refuses by name, owner-free.
        errors = io.StringIO()
        with (
            patch.object(
                subject.claude_models,
                "capture",
                side_effect=lambda probes=None, *, now=None: capture(
                    stale, probes, now=now
                ),
            ),
            patch.object(round_close, "run_step", side_effect=self.fixture_gate),
            redirect_stdout(io.StringIO()),
            redirect_stderr(errors),
        ):
            status = round_close.main(["terminal", "--context", str(self.context)])
        self.assertEqual(1, status)
        self.assertEqual(
            "round close blocked: CLAUDE_MODEL_EVIDENCE_REQUIRED: no fresh cache; "
            "run `python3 tools/claude_models.py refresh` or "
            "`python3 tools/claude_models.py record-probes --workflow-dir <dir>`\n",
            errors.getvalue(),
        )
        self.assertFalse((self.records / "calls.json").exists())
        output = io.StringIO()
        with (
            patch.object(subject.claude_models, "capture", side_effect=fixture_capture),
            patch.object(round_close, "run_step", side_effect=self.fixture_gate),
            redirect_stdout(output),
        ):
            status = round_close.main(["terminal", "--context", str(self.context)])
        self.assertEqual(
            0,
            status,
            self.context.with_suffix(".stderr.txt").read_text()
            if self.context.with_suffix(".stderr.txt").exists()
            else output.getvalue(),
        )
        calls = json.loads((self.records / "calls.json").read_text())
        metadata = json.loads(self.context.read_text())
        envelope = metadata["protected_dispatch"]["envelope"]
        evidence = metadata["model_evidence"]
        self.assertEqual("claude-opus-5-6", calls[0]["arguments"]["model"])
        self.assertEqual("claude-opus-5-6", envelope["model"])
        self.assertEqual(evidence, envelope["model_evidence"])
        self.assertEqual(evidence, calls[0]["model_evidence"])
        self.assertEqual(
            metadata["model_evidence_issued_at"],
            calls[0]["model_evidence_issued_at"],
        )

    def test_claude_terminal_refuses_missing_or_stale_model_evidence_by_name(self):
        from tools.claude_models import ModelRefusal

        self.claude_fixture(model_evidence=False)
        with (
            patch("tools.claude_models.Path.home", return_value=self.records),
            self.assertRaisesRegex(ModelRefusal, "CLAUDE_MODEL_EVIDENCE_REQUIRED"),
        ):
            subject.launch(self.context)
        write_cache(self.records / ".claude/cache/model-catalog/stale.json", now=0)
        with (
            patch("tools.claude_models.Path.home", return_value=self.records),
            self.assertRaisesRegex(ModelRefusal, "CLAUDE_MODEL_EVIDENCE_REQUIRED"),
        ):
            subject.launch(self.context)
        self.assertFalse((self.records / "calls.json").exists())

    def test_claude_launch_rechecks_the_pair_against_its_recorded_evidence(self):
        from tools.claude_models import ModelRefusal

        self.claude_fixture()
        write_cache(
            self.records / ".claude/cache/model-catalog/newest.json",
            extra={"claude-opus-5-6": ["low", "medium", "high", "xhigh", "max"]},
        )
        resolved = subject._resolved_pair

        def advisory_arm(metadata, machine):
            # Records evidence enumerating claude-opus-5-6, then returns the
            # advisory arm as-is: the launch must not start that older owner.
            resolved(metadata, machine)
            return "claude-opus-5-5", "high"

        self.real_step = round_close.run_step
        with (
            patch.object(subject, "_resolved_pair", side_effect=advisory_arm),
            patch.object(round_close, "run_step", side_effect=self.fixture_gate),
            self.assertRaisesRegex(ModelRefusal, "CLAUDE_MODEL_NOT_NEWEST"),
        ):
            subject.launch(self.context)
        self.assertFalse((self.records / "calls.json").exists())

    def test_claude_collection_rechecks_the_retained_model_evidence(self):
        from tools.claude_models import ModelRefusal

        self.claude_fixture()
        self.real_step = round_close.run_step
        with patch.object(round_close, "run_step", side_effect=self.fixture_gate):
            result = subject.launch(self.context)
        call_path = self.records / "calls.json"
        original = call_path.read_text()
        retained = json.loads(original)[0]
        issued_at = retained["model_evidence_issued_at"]
        for label, call in (
            ("issue time", {**retained, "model_evidence_issued_at": issued_at + 1}),
            ("evidence", {k: v for k, v in retained.items() if k != "model_evidence"}),
        ):
            with self.subTest(altered=label):
                call_path.write_text(json.dumps([call]))
                with self.assertRaisesRegex(
                    ModelRefusal, "CLAUDE_MODEL_EVIDENCE_REQUIRED"
                ):
                    subject.collect(self.context)
        call_path.write_text(original)
        self.assertEqual(result, subject.collect(self.context))

    def test_a_retained_claude_owner_without_model_evidence_remains_collectable(self):
        self.claude_fixture(model_evidence=False)
        self.real_step = round_close.run_step
        with (
            patch.object(
                subject, "_resolved_pair", return_value=("claude-opus-5-5", "high")
            ),
            patch.object(round_close, "run_step", side_effect=self.fixture_gate),
        ):
            result = subject.launch(self.context)
        self.assertEqual("blocked", result["state"])
        self.assertTrue(self.output.exists())

    def test_codex_terminal_uses_sol_at_runtime_floor_for_both_profiles(self):
        from tests.test_launch_preconditions import model_catalogue_fixture

        metadata = json.loads(self.context.read_text())
        Path(metadata["catalogue"]).write_text(json.dumps(model_catalogue_fixture()))
        for profile, expected in (
            ("default", ("gpt-6.1-sol", "ultra")),
            ("promoted", ("gpt-6.1-sol", "ultra")),
        ):
            with self.subTest(profile=profile):
                machine = SimpleNamespace(
                    terminal_package_context=SimpleNamespace(start_profile=profile)
                )
                model, effort = subject._resolved_pair(metadata, machine)
                self.assertEqual(expected, (model, effort))

    def test_judged_high_promoted_codex_route_keeps_astra(self):
        from tests.test_launch_preconditions import model_catalogue_fixture
        from tools import protected_codex

        metadata = {
            "protected_dispatch": {
                "envelope": {
                    "task_class": "independent verification",
                    "reasoning_tier": "high",
                    "required_reasoning_tier": "high",
                    "start_profile": "promoted",
                }
            }
        }
        catalogue = model_catalogue_fixture()
        self.assertEqual(
            ("gpt-6-astra", "ultra"),
            protected_codex.protected_pair(metadata, catalogue, None, None),
        )

    def test_historical_sol_terminal_remains_collectable_without_rewriting_evidence(
        self,
    ):
        from tools import launch_preconditions, protected_codex

        def old_floor(runtime, tier, profile, contract=None):
            return tier, profile

        # The simulated pre-15.4.0 launch also meets the old floor in the broker's
        # producer check, which derives its floor from `launch_preconditions` itself.
        with (
            patch.object(subject, "resolve_judgment_route", old_floor),
            patch.object(protected_codex, "resolve_judgment_route", old_floor),
            patch.object(launch_preconditions, "resolve_judgment_route", old_floor),
        ):
            first, _ = self.dispatch()
        metadata = json.loads(self.context.read_text())
        self.assertEqual(
            "gpt-6.1-sol", metadata["protected_dispatch"]["envelope"]["model"]
        )
        record = Path(metadata["record"])
        original = record.read_bytes(), self.output.read_bytes()
        second = subject.collect(self.context)
        self.assertEqual(first["owner"], second["owner"])
        self.assertEqual(original, (record.read_bytes(), self.output.read_bytes()))

    def retained_floor_fixture(self):
        """Metadata, a machine per package profile, and the catalogue file they read."""

        from tests.test_launch_preconditions import model_catalogue_fixture

        metadata = json.loads(self.context.read_text())
        Path(metadata["catalogue"]).write_text(json.dumps(model_catalogue_fixture()))

        def machine(profile):
            return SimpleNamespace(
                terminal_package_context=SimpleNamespace(start_profile=profile)
            )

        return metadata, machine

    def test_a_retained_owner_is_read_at_its_original_floor(self):
        # LCR-12: `_launched_pair_allowed` replaced pair equality with a floor and no
        # test fed it an owner below it, so `return True` survived both terminal suites.
        metadata, machine = self.retained_floor_fixture()
        claude = {**metadata, "execution_runtime": "claude"}
        for runtime, profile, pair, expected in (
            (metadata, "default", ("gpt-6.1-sol", "ultra"), True),
            (metadata, "default", ("gpt-6-astra", "ultra"), True),
            (metadata, "default", ("gpt-6-luna", "max"), False),
            (metadata, "promoted", ("gpt-6.1-sol", "ultra"), True),
            (metadata, "promoted", ("gpt-6-luna", "max"), False),
            (metadata, "promoted", ("gpt-6-astra", "high"), False),
            (claude, "default", ("claude-opus-5-5", "high"), True),
            (claude, "default", ("claude-opus-5-5", "max"), True),
            (claude, "default", ("claude-opus-5-5", "xhigh"), False),
            (claude, "promoted", ("claude-opus-5-5", "high"), True),
            (claude, "promoted", ("claude-opus-5-5", "xhigh"), True),
            (claude, "promoted", ("claude-opus-5-5", "max"), True),
            (claude, "promoted", ("claude-sonnet-5-5", "xhigh"), False),
        ):
            with self.subTest(
                runtime=runtime["execution_runtime"], profile=profile, pair=pair
            ):
                self.assertEqual(
                    expected,
                    subject._launched_pair_allowed(runtime, machine(profile), pair),
                )

    def test_an_unreadable_retained_floor_history_refuses_by_name(self) -> None:
        from types import SimpleNamespace

        metadata, machine = self.retained_floor_fixture()
        claude = {**metadata, "execution_runtime": "claude"}
        history_commit = "667c1719a47422045763759d7e077bec48920889"
        cases = (
            (
                "git returned an error",
                [SimpleNamespace(returncode=128, stdout="", stderr="missing")],
                f"terminal owner: cannot read retained floor contract at {history_commit}",
            ),
            (
                "git could not run",
                [OSError("git unavailable")],
                f"terminal owner: cannot read retained floor contract at {history_commit}: git unavailable",
            ),
            (
                "contract is unreadable",
                [SimpleNamespace(returncode=0, stdout="", stderr="")],
                f"terminal owner: invalid retained floor contract at {history_commit}",
            ),
        )
        for name, history_result, refusal in cases:
            with (
                self.subTest(name=name),
                patch.object(subject.subprocess, "run", side_effect=history_result),
                self.assertRaisesRegex(ValueError, refusal),
            ):
                subject._launched_pair_allowed(
                    claude, machine("default"), ("claude-opus-5-5", "high")
                )

    def test_an_unreadable_floor_source_is_named_not_read_as_a_low_owner(self):
        # LCR-23: a catalogue that is not JSON, or a contract with no advisory table,
        # was reported as "does not meet the protected reasoning floor".
        from tests.test_launch_preconditions import model_catalogue_fixture
        from tools import launch_preconditions

        metadata, machine = self.retained_floor_fixture()
        catalogue = Path(metadata["catalogue"])
        astra = ("gpt-6-astra", "ultra")
        catalogue.write_text("{not json")
        with self.assertRaises(json.JSONDecodeError):
            subject._launched_pair_allowed(metadata, machine("default"), astra)
        # A catalogue that is well-formed but cannot offer Astra leaves it out of the
        # set; the refusal then names the pair and what was offered.
        offered = model_catalogue_fixture()
        offered["data"] = [
            row for row in offered["data"] if row["model"] != "gpt-6-astra"
        ]
        catalogue.write_text(json.dumps(offered))
        self.assertEqual(
            [("gpt-6.1-sol", "ultra")],
            subject._launch_floor_pairs(metadata, machine("default")),
        )
        self.assertFalse(
            subject._launched_pair_allowed(metadata, machine("default"), astra)
        )
        garbled = self.records / "runtime.md"
        garbled.write_text("not a runtime contract", encoding="utf-8")
        claude = {**metadata, "execution_runtime": "claude"}
        with patch.object(subject, "RUNTIME_EXECUTION_CONTRACT", garbled):
            with self.assertRaises(launch_preconditions.AdvisoryTableError):
                subject._launched_pair_allowed(
                    claude, machine("default"), ("claude-opus-5-5", "max")
                )
            with self.assertRaises(launch_preconditions.DelegatedPairUnresolved):
                subject._launched_pair_allowed(metadata, machine("default"), astra)

    def test_collect_refuses_an_owner_below_its_original_floor_naming_the_pair(self):
        # LCR-12: the collect-level reading. The three launch-time floors (the resolved
        # pair, `protected_pair` and the producer's admission check) are bypassed here
        # on purpose: only a retained or tampered owner can reach collect below them.
        from tools import protected_codex

        luna = ("gpt-6-luna", "max")
        with (
            patch.object(subject, "_resolved_pair", return_value=luna),
            patch.object(protected_codex, "protected_pair", return_value=luna),
            patch("tools.protected_runtime_record._require_judgment_floor"),
            self.assertRaises(ValueError) as refusal,
        ):
            self.dispatch()
        self.assertEqual(
            "terminal owner: native owner does not meet the protected reasoning "
            "floor: launched gpt-6-luna/max, native gpt-6-luna/max, allowed "
            "gpt-6.1-sol/ultra, gpt-6-astra/ultra",
            str(refusal.exception),
        )

    def test_actual_public_native_launch_collect_commit_and_resume_bound(self):
        result, server = self.dispatch()
        self.assertFalse(result["product_success"])
        self.assertEqual((4, 4), (result["spent_rounds"], result["round_bound"]))
        self.assertEqual(
            [
                "review-cycle-terminal-goal-handoff/v1",
                "blocked",
                result["marker"].split(":")[2],
            ],
            result["goal_handoff"].split(":"),
        )
        start = next(
            message
            for message in server.messages
            if message["method"] == "thread/start"
        )
        self.assertEqual("read-only", start["params"]["sandbox"])
        self.assertEqual("never", start["params"]["approvalPolicy"])
        self.assertEqual("thread-fixture", result["owner"])
        payload, errors = round_close.report_preflight.admission_payload(
            self.output.read_text()
        )
        self.assertEqual([], errors)
        admission = json.loads(payload)
        self.assertEqual("direct-protected-admission-v2", admission["schema"])
        self.assertEqual(
            ("thread-fixture", "thread-fixture", self.head),
            tuple(
                admission["direct_launch_receipt"][key]
                for key in ("execution_owner", "verdict_owner", "expected_base")
            ),
        )
        self.assertEqual("", git(self.root, "status", "--porcelain"))
        self.assert_projected(
            result, gate_state="blocked (round bound)", next_action=BOUND_NEXT
        )
        self.assertEqual(result, subject.collect(self.context))
        output = io.StringIO()
        with redirect_stdout(output):
            status = round_close.main(
                ["terminal", "--collect", "--context", str(self.context)]
            )
        lines = output.getvalue().splitlines()
        self.assertEqual(0, status)
        self.assertEqual(result, json.loads(lines[0]))
        self.assertEqual([result["goal_handoff"]], lines[1:])
        resumed = round_close.resume(
            root=self.root,
            guide=self.fixture.guide,
            verification=self.fixture.verification,
            ledger=self.fixture.ledger,
        )
        self.assertEqual(
            (4, None, False),
            (
                resumed["spent_rounds"],
                resumed["next_attempt"],
                resumed["launch_admitted"],
            ),
        )
        self.assertEqual([self.fixture.guide + "#IMPL-2"], resumed["dirty"])

    def refresh_head(self):
        head = git(self.root, "rev-parse", "HEAD")
        data = json.loads(self.context.read_text())
        data["terminal_owner"]["expected_base"] = head
        self.context.write_text(json.dumps(data))
        path = self.records / "collected.json"
        collected = json.loads(path.read_text())
        receipt = collected["receipts"][0]
        receipt["expected_base"] = head
        receipt["final_head"] = head
        collected["writers"][0]["final_head"] = head
        collected["writers"][0]["terminal_receipt"] = receipt
        path.write_text(json.dumps(collected))

    def test_clean_closing_outcome_uses_same_real_transport_to_mint_success(self):
        repository = tempfile.TemporaryDirectory()
        self.addCleanup(repository.cleanup)
        fixture = CleanClosingFixture(Path(repository.name))
        fixture.add_outcome(second=True)
        self.fixture, self.root = fixture, fixture.root
        ledger_before = fixture.ledger.read_bytes()
        snapshots_before = {
            path: path.read_bytes() for path in self.root.rglob("*open-refs-*.json")
        }
        fixture.write("fixture-terminal.txt", "Account-free clean terminal fixture.\n")
        self.bind_context(
            fixture,
            {},
            guide=fixture.guide,
            verification=fixture.verification,
            reports=(),
            output="docs/impl-guides/first-guide-ledger-20260923-1200.md",
            evidence=fixture.second_outcome,
        )
        data = json.loads(self.context.read_text())
        data["terminal_owner"]["outcomes"] = [fixture.outcome, fixture.second_outcome]
        self.context.write_text(json.dumps(data))
        self.refresh_head()
        self.result["state"] = "success"
        self.result["assessment"] = (
            "Fictional fixture only: both independent readings achieved their requirements."
        )
        self.result["business_criteria"][0]["passed"] = True
        result, _ = self.dispatch()
        self.assertTrue(result["product_success"])
        self.assertEqual(
            [
                "review-cycle-terminal-goal-handoff/v1",
                "success",
                result["marker"].split(":")[2],
            ],
            result["goal_handoff"].split(":"),
        )
        self.assertEqual((1, 2), (result["spent_rounds"], result["round_bound"]))
        targets = self.assert_projected(
            result, gate_state="success", next_action="none"
        )["target_refs_and_counts"]
        # SUCCESS: every target of the lineage is closed, none is open.
        self.assertGreater(targets["count"], 0)
        self.assertEqual((0, targets["count"]), (targets["open"], targets["closed"]))
        self.assertEqual(result, subject.collect(self.context))
        self.assertEqual(fixture.ledger.read_bytes(), ledger_before)
        self.assertEqual(
            {path: path.read_bytes() for path in snapshots_before}, snapshots_before
        )

    def test_a_committed_ledger_still_projects_after_its_writer_is_pruned(self):
        # An isolated writer's own commit reaches no ref once it is cherry-picked,
        # so a fresh clone never carries it. The committed ledger's admission is
        # history: it must project there exactly as it did where it was produced.
        base = git(self.root, "rev-parse", "HEAD")
        worktree = self.records / "writer-a"
        git(
            self.root,
            "worktree",
            "add",
            "-q",
            "-b",
            "throwaway/writer-a",
            str(worktree),
            base,
        )
        (worktree / "src").mkdir(exist_ok=True)
        (worktree / "src" / "writer.py").write_text("writer = 1\n")
        git(worktree, "add", "src/writer.py")
        git(worktree, "commit", "-qm", "isolated writer")
        writer = git(worktree, "rev-parse", "HEAD")
        git(self.root, "-c", "user.name=Integrator", "cherry-pick", writer)
        admitted = git(self.root, "rev-parse", "HEAD")
        self.refresh_head()
        receipt = collect_receipts(
            [{"owner": "writer-a", "cards": [], "owned_paths": ["src/writer.py"]}],
            base,
            "isolated",
            [
                {
                    "owner": "writer-a",
                    "final_head": writer,
                    "actual_changed_paths": ["src/writer.py"],
                    "terminal_state": "complete",
                    "workspace_closeout": "clean",
                    "collector_status": "normal",
                }
            ],
            ["src/writer.py"],
            root=self.root,
        )[0]
        path = self.records / "collected.json"
        collected = json.loads(path.read_bytes())
        collected["receipts"].append(receipt)
        collected["writers"].append(
            {
                "owner": "writer-a",
                "final_head": writer,
                "joined_at": "2026-01-01T03:00:00Z",
                "workspace_closeout": "clean",
                "terminal_receipt": receipt,
            }
        )
        path.write_text(json.dumps(collected))
        result, _ = self.dispatch()
        produced = project_artifact(
            self.root, result["ledger"], result["ledger_commit"]
        )
        git(self.root, "worktree", "remove", "--force", str(worktree))
        git(self.root, "branch", "-D", "throwaway/writer-a")
        git(self.root, "reflog", "expire", "--expire=now", "--all")
        git(self.root, "gc", "-q", "--prune=now")
        missing = subprocess.run(
            ["git", "-C", str(self.root), "cat-file", "-e", f"{writer}^{{commit}}"],
            capture_output=True,
            check=False,
        )
        self.assertNotEqual(0, missing.returncode)
        # The provenance memo is per process; a fresh process after the gc starts empty.
        round_evidence.clear_derivation_cache()
        payload, _ = round_close.report_preflight.admission_payload(
            self.output.read_bytes().decode("utf-8")
        )
        self.assertEqual(
            ["writer 'writer-a' provenance commit is unreadable"],
            validate_record_bytes(payload, admitted_head=admitted, root=self.root),
        )
        self.assertEqual(
            produced,
            project_artifact(self.root, result["ledger"], result["ledger_commit"]),
        )

    def test_an_assessment_quoting_ledger_headings_still_projects(self):
        # The owner's free text may repeat any section heading or carry a JSON
        # fence; the committed, attested ledger must still project, because the
        # boundaries around the assessment are the producer's, never the model's.
        self.result["assessment"] = (
            "Fixture only: the ledger layout, quoted.\n\n## Target proof\n\n"
            "## Report inventory\n\n## Native terminal result\n\n```json\n{}\n```\n\n"
            "## Protected independent admission\n\n## Runtime cost receipt\n\n"
            "No product success."
        )
        result, _ = self.dispatch()
        self.assertEqual(result, subject.collect(self.context))
        self.assert_projected(
            result, gate_state="blocked (round bound)", next_action=BOUND_NEXT
        )

    def test_the_public_consumer_refuses_mismatched_terminal_evidence(self):
        result, _ = self.dispatch()
        ledger, original = result["ledger"], self.output.read_text()
        self.assert_projected(
            result, gate_state="blocked (round bound)", next_action=BOUND_NEXT
        )

        def refused(text: str, path: str = ledger) -> str:
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(text)
            self.fixture.commit()
            completed = project_cli(
                self.root, path, git(self.root, "rev-parse", "HEAD")
            )
            self.assertEqual((2, ""), (completed.returncode, completed.stdout))
            return completed.stderr.removeprefix("projection refused: ").rstrip("\n")

        def replaced(old: str, new: str, text: str = original) -> str:
            self.assertEqual(1, text.count(old))
            return text.replace(old, new)

        receipt_text = original.rpartition("```json\n")[2].split("\n```", 1)[0]
        receipt = json.loads(receipt_text)
        admission_text, _ = round_close.report_preflight.admission_payload(original)
        result_text = original.split("## Native terminal result\n\n```json\n")[1]
        result_text = result_text.split("\n```", 1)[0]
        proof = original.split("## Target proof\n\n")[1].split("\n\n", 1)[0]
        refs_line, open_line = proof.split("\n")
        open_refs = open_line.removeprefix("target_open_refs: [")[:-1].split(", ")
        self.assertGreater(len(open_refs), 0)
        stale = json.loads(receipt_text)
        stale["local"]["wall_clock_seconds"]["value"] = 9.0
        inflated = json.loads(receipt_text)
        inflated["local"]["prompt_bytes"]["value"] += 1
        # A value its own provenance interval does not yield.
        slowed = json.loads(receipt_text)
        slowed["local"]["wall_clock_seconds"]["value"] += 8
        handover = original[: original.index("\n\n## Target proof\n")]
        unresolved = next(
            line
            for line in handover.split("\n")
            if line.startswith("unresolved_target_refs: ")
        )
        self.assertEqual(
            ", ".join(open_refs), unresolved.removeprefix("unresolved_target_refs: ")
        )
        self.assertEqual(1, handover.split("\n").count(open_line))
        succeeded = rebind_receipt(
            replaced(
                "**State:** blocked",
                "**State:** success",
                replaced(
                    result_text,
                    result_text.replace('"state":"blocked"', '"state":"success"'),
                ),
            )
        )
        # Every handover-only line removed and the proof's open set emptied: only
        # the phase pointers rendered beside the proof still say what is open.
        stripped = "\n".join(
            line
            for line in succeeded.split("\n")
            if not line.startswith(
                (
                    "state: BLOCKED",
                    "stop_reason: ",
                    "phase_at_stop: ",
                    "triggering_evidence: ",
                    "failed_global_checks: ",
                    "cycle_target_refs: ",
                    "unresolved_target_refs: ",
                    "next_action: ",
                )
            )
        )
        moved = json.loads(admission_text)
        moved["direct_launch_receipt"]["expected_base"] = self.base
        moved_errors = validate_record_bytes(
            canonical_json(moved) + "\n", admitted_head=self.head, root=self.root
        )
        self.assertEqual(
            "launch receipt expected base differs from the report's admitted HEAD",
            moved_errors[0],
        )
        # The tampered ledger is rewritten at its own committed path, so the
        # projection's committed-report claim is not established: the writer
        # read stays strict and names why.
        self.assertEqual(
            "writer 'orchestrator-fixture' provenance HEAD is unreachable from "
            "expected base",
            moved_errors[1],
        )
        moved_errors[1] += (
            "; committed-report context not established: "
            f"{ledger} changed after the commit that added it"
        )
        assessment = "## Independent terminal assessment\n\nFixture only:"
        cases = (
            (
                "historical shape",
                original[: original.index("\n\n## Runtime cost receipt\n")] + "\n",
                "terminal ledger carries no runtime-cost-receipt-v1 of its owner's "
                "run (it predates that receipt); the full ledger is the "
                "authoritative evidence",
            ),
            (
                "unbound receipt edit",
                replaced(receipt_text, canonical_json(stale)),
                "runtime cost receipt artifact digest is stale",
            ),
            (
                "rebound wall clock",
                rebind_receipt(replaced(receipt_text, canonical_json(slowed))),
                "terminal ledger receipt wall clock is not its owner's "
                "admission-to-completion interval",
            ),
            (
                "rebound prompt bytes",
                rebind_receipt(replaced(receipt_text, canonical_json(inflated))),
                "terminal ledger receipt does not bind its owner's admitted launch",
            ),
            (
                "flipped native state",
                rebind_receipt(
                    replaced(
                        result_text,
                        result_text.replace('"state":"blocked"', '"state":"success"'),
                    )
                ),
                "terminal ledger native result does not match its header state",
            ),
            (
                "edited assessment",
                rebind_receipt(
                    replaced(assessment, assessment.replace("Fixture", "Edited"))
                ),
                "terminal ledger assessment differs from its native result",
            ),
            (
                "dropped open target",
                rebind_receipt(
                    replaced(
                        proof,
                        refs_line
                        + "\ntarget_open_refs: ["
                        + ", ".join(open_refs[:-1])
                        + "]",
                    )
                ),
                "terminal ledger target proof differs from its snapshot's "
                "target_open_refs",
            ),
            (
                "dropped unresolved target in the handover",
                rebind_receipt(
                    replaced(
                        unresolved,
                        "unresolved_target_refs: " + ", ".join(open_refs[:-1]),
                    )
                ),
                "terminal ledger target proof differs from its BLOCKED handover",
            ),
            (
                "BOUND restated as success beside its handover",
                succeeded,
                "terminal ledger success carries open targets or a BLOCKED handover",
            ),
            (
                "BOUND restated as success without its handover",
                rebind_receipt(
                    stripped.replace(
                        "## Target proof\n\n" + proof,
                        "## Target proof\n\n" + refs_line + "\ntarget_open_refs: []",
                    )
                ),
                "terminal ledger target proof differs from its snapshot's "
                "target_open_refs",
            ),
            (
                "second receipt heading in the assessment",
                rebind_receipt(
                    replaced(
                        assessment,
                        assessment.replace(
                            "Fixture", "## Runtime cost receipt\n\nFixture"
                        ),
                    )
                ),
                "terminal ledger assessment differs from its native result",
            ),
            (
                "moved admission base",
                rebind_receipt(replaced(admission_text, canonical_json(moved) + "\n")),
                "terminal ledger protected admission is invalid: "
                + "; ".join(moved_errors),
            ),
        )
        for name, text, message in cases:
            with self.subTest(name):
                self.assertNotEqual(original, text)
                self.assertEqual(message, refused(text))
        hand_authored = (
            "# Terminal ledger\n\n**Cycle plan:** `cycle.md`\n"
            "**Live register:** `ledger.md`. This artifact copies rows once.\n"
        )
        self.assertEqual(
            "authoritative artifact must contain exactly one embedded "
            "runtime-cost-receipt-v1",
            refused(hand_authored, "notes/terminal-ledger.md"),
        )
        # The exact header with a Handoff and a bound receipt is still a terminal
        # ledger, never a report whose Handoff the projection would read.
        forged = bind_cost_receipt(
            original[: original.index("state: BLOCKED")]
            + "Hand-authored.\n\n## Handoff\n- Source: `operator`\n"
            "- Scope: none\n- State: `success`\n- Evidence: `hand`\n- Next: none\n",
            artifact_path="notes/forged-ledger.md",
            cost={
                "artifact_commit": self.head,
                "events": [{"id": "launch:forged", "kind": "launch"}],
                "local": receipt["local"],
            },
        )
        self.assertEqual(
            "terminal ledger has no `## Target proof` line",
            refused(forged, "notes/forged-ledger.md"),
        )

    def test_ignored_source_context_refuses_before_any_host_write(self):
        ignored = self.root / "ignored-launch"
        ignored.mkdir()
        with (self.root / ".git/info/exclude").open("a") as stream:
            stream.write("\n/ignored-launch/\n")
        context = ignored / "terminal.json"
        original = self.context.read_bytes()
        context.write_bytes(original)
        self.assertEqual("", git(self.root, "status", "--porcelain"))
        with (
            patch.object(subject, "_subject") as reconstruct,
            self.assertRaisesRegex(ValueError, "PROTECTED_OUTPUT_PATH"),
        ):
            subject.launch(context, timeout=1)
        reconstruct.assert_not_called()
        self.assertEqual(original, context.read_bytes())
        self.assertEqual([context], list(ignored.iterdir()))
        self.assertFalse((self.records / "calls.json").exists())

    def test_terminal_generated_paths_are_checked_before_runtime_selection(self):
        from tools import codex_runtime

        original = self.context.read_text()
        for field in ("calls", "record"):
            for target in (
                self.root / "host-output.json",
                self.root / ".git/host-output.json",
                Path(subject.__file__).parent / "host-output.json",
            ):
                metadata = json.loads(original)
                metadata[field] = str(target)
                self.context.write_text(json.dumps(metadata))
                before = self.context.read_bytes()
                with (
                    self.subTest(field=field, target=target),
                    patch.object(codex_runtime, "FreshAppServer") as runtime,
                    self.assertRaisesRegex(ValueError, "PROTECTED_OUTPUT_PATH"),
                ):
                    subject.launch(self.context, timeout=1)
                runtime.assert_not_called()
                self.assertFalse(target.exists())
                self.assertEqual(before, self.context.read_bytes())
                self.assertFalse(self.context.with_suffix(".catalogue.json").exists())
        self.context.write_text(original)

    def test_terminal_ledger_name_refuses_before_catalogue_or_any_mutation(self):
        from tools import codex_runtime

        original = self.context.read_bytes()
        for output in (
            "docs/impl-guides/first-guide-terminal-ledger-20260927.md",
            "docs/impl-guides/other-guide-ledger-20260927-1200.md",
        ):
            metadata = json.loads(original)
            metadata["terminal_owner"]["output"] = output
            self.context.write_text(json.dumps(metadata))
            before = {
                path.relative_to(self.records): path.read_bytes()
                for path in self.records.rglob("*")
                if path.is_file()
            }
            with (
                self.subTest(output=output),
                patch.object(codex_runtime, "FreshAppServer") as runtime,
                patch.object(
                    round_close, "run_step", wraps=round_close.run_step
                ) as dispatch,
                self.assertRaisesRegex(
                    ValueError, "canonical parent-cycle ledger path"
                ),
            ):
                subject.launch(self.context, timeout=1)
            runtime.assert_not_called()
            self.assertNotIn(
                "terminal/launch", [call.args[0] for call in dispatch.call_args_list]
            )
            self.assertEqual(
                before,
                {
                    path.relative_to(self.records): path.read_bytes()
                    for path in self.records.rglob("*")
                    if path.is_file()
                },
            )
            self.assertFalse((self.root / output).exists())
            self.assertEqual(self.head, git(self.root, "rev-parse", "HEAD"))
            self.assertEqual("", git(self.root, "status", "--porcelain"))
        self.context.write_bytes(original)

    def test_existing_canonical_terminal_output_refuses_before_catalogue(self):
        from tools import codex_runtime

        self.output.write_text("Preserve the existing document.\n")
        self.fixture.commit()
        metadata = json.loads(self.context.read_bytes())
        metadata["terminal_owner"]["expected_base"] = git(
            self.root, "rev-parse", "HEAD"
        )
        self.context.write_text(json.dumps(metadata))
        before = {
            path.relative_to(self.records): path.read_bytes()
            for path in self.records.rglob("*")
            if path.is_file()
        }
        with (
            patch.object(codex_runtime, "FreshAppServer") as runtime,
            patch.object(
                round_close, "run_step", wraps=round_close.run_step
            ) as dispatch,
            self.assertRaisesRegex(ValueError, "output already exists before launch"),
        ):
            subject.launch(self.context, timeout=1)
        runtime.assert_not_called()
        self.assertNotIn(
            "terminal/launch", [call.args[0] for call in dispatch.call_args_list]
        )
        self.assertEqual(
            before,
            {
                path.relative_to(self.records): path.read_bytes()
                for path in self.records.rglob("*")
                if path.is_file()
            },
        )
        self.assertEqual(b"Preserve the existing document.\n", self.output.read_bytes())
        self.assertEqual(
            metadata["terminal_owner"]["expected_base"],
            git(self.root, "rev-parse", "HEAD"),
        )
        self.assertEqual("", git(self.root, "status", "--porcelain"))

    def test_terminal_output_parent_cannot_redirect_publication_into_git(self):
        metadata = json.loads(self.context.read_text())
        machine, _summary = subject._subject(metadata)
        alias_root = self.records / "aliased-source"
        (alias_root / ".git").mkdir(parents=True)
        (alias_root / "docs").mkdir()
        (alias_root / "docs/impl-guides").symlink_to(
            alias_root / ".git", target_is_directory=True
        )
        metadata["terminal_owner"]["root"] = str(alias_root)
        with self.assertRaisesRegex(ValueError, "new local ledger"):
            subject._terminal_output(metadata, machine, fresh=True)
        self.assertEqual([], list((alias_root / ".git").iterdir()))

    def test_terminal_sidecar_aliases_and_collisions_refuse_before_context_write(self):
        original = self.context.read_text()
        external = self.records / "existing-reference.txt"
        external.write_text("preserved")
        for suffix in (
            ".catalogue.json",
            ".prompt.txt",
            ".binding.json",
            ".log.jsonl",
            ".stderr.txt",
        ):
            sidecar = self.context.with_suffix(suffix)
            sidecar.symlink_to(external)
            with (
                self.subTest(suffix=suffix),
                self.assertRaisesRegex(ValueError, "PROTECTED_OUTPUT_SCOPE"),
            ):
                subject.launch(self.context, timeout=1)
            self.assertEqual("preserved", external.read_text())
            self.assertEqual(original, self.context.read_text())
            sidecar.unlink()
        metadata = json.loads(original)
        metadata["record"] = str(self.context.with_suffix(".catalogue.json"))
        self.context.write_text(json.dumps(metadata))
        before = self.context.read_text()
        with self.assertRaisesRegex(ValueError, "paths must be distinct"):
            subject.launch(self.context, timeout=1)
        self.assertEqual(before, self.context.read_text())
        self.assertFalse(self.context.with_suffix(".catalogue.json").exists())

    def test_collect_refuses_source_native_path_before_recovery_write(self):
        self.dispatch()
        metadata = json.loads(self.context.read_text())
        target = self.root / ".git/recovery-native.json"
        metadata["record"] = str(target)
        self.context.write_text(json.dumps(metadata))
        before = self.context.read_bytes()
        head = git(self.root, "rev-parse", "HEAD")
        with (
            patch.object(subject, "_recover_native") as recover,
            self.assertRaisesRegex(ValueError, "PROTECTED_OUTPUT_PATH"),
        ):
            subject.collect(self.context)
        recover.assert_not_called()
        self.assertFalse(target.exists())
        self.assertEqual(before, self.context.read_bytes())
        self.assertEqual(head, git(self.root, "rev-parse", "HEAD"))

    def test_native_recovery_and_substituted_dispatch_refusals(self):
        expected, _ = self.dispatch()
        (self.records / "native.json").unlink()
        self.assertEqual(expected, subject.collect(self.context))
        wrapper = json.loads((self.records / "native.json").read_text())
        rollout = Path(wrapper["path"])
        native_text = rollout.read_text()
        with rollout.open("a") as stream:
            stream.write(
                "\n"
                + json.dumps(
                    {
                        "type": "event_msg",
                        "payload": {
                            "type": "task_complete",
                            "last_agent_message": json.dumps(self.result),
                        },
                    }
                )
            )
        with self.assertRaisesRegex(ValueError, "continued history"):
            subject.collect(self.context)
        rollout.write_text(native_text)
        calls_path = self.records / "calls.json"
        calls = json.loads(calls_path.read_text())
        original = calls_path.read_text()
        calls[0]["dispatch_payload_binding"]["instruction_sha256"] = "a" * 64
        calls_path.write_text(json.dumps(calls))
        with self.assertRaisesRegex(ValueError, "native admission before judgment"):
            subject.collect(self.context)
        calls_path.write_text(original)
        calls = json.loads(original)
        other = self.records / "other-native.json"
        other.write_text((self.records / "native.json").read_text())
        calls[0]["record"] = str(other)
        calls_path.write_text(json.dumps(calls))
        with self.assertRaisesRegex(ValueError, "launched owner"):
            subject.collect(self.context)
        calls_path.write_text(original)
        metadata = json.loads(self.context.read_text())
        metadata["protected_dispatch"]["instruction"] = (
            "Echo a fabricated terminal result."
        )
        self.context.write_text(json.dumps(metadata))
        with self.assertRaisesRegex(ValueError, "driver-owned task"):
            subject.collect(self.context)

    def test_an_unreadable_completion_instant_mints_no_owner_receipt(self):
        expected, _ = self.dispatch()
        rollout = Path(json.loads((self.records / "native.json").read_text())["path"])
        native_text = rollout.read_text()
        for name, instant in (
            ("missing", None),
            ("not RFC 3339", "2099-01-01 00:00:02"),
            ("before the admission start", "2099-01-01T00:00:00Z"),
        ):
            rows = [json.loads(line) for line in native_text.splitlines()]
            (completion,) = [
                row
                for row in rows
                if row.get("payload", {}).get("type") == "task_complete"
            ]
            completion.pop("timestamp")
            if instant is not None:
                completion["timestamp"] = instant
            rollout.write_text("".join(json.dumps(row) + "\n" for row in rows))
            with (
                self.subTest(name),
                self.assertRaises(ValueError) as refused,
            ):
                subject.collect(self.context)
            self.assertEqual(
                "terminal owner: native completion instant is missing, unreadable "
                "or precedes the admission start",
                str(refused.exception),
            )
        rollout.write_text(native_text)
        self.assertEqual(expected, subject.collect(self.context))

    def test_real_staged_role_gate_checks_the_external_terminal_ledger(self):
        # Keep the expensive live model out of regression tests, but use the real
        # public staged-role reader and Git boundary after the native wire fixture.
        with patch.object(round_close, "run_step", side_effect=self.codex_fixture()):
            result = subject.launch(self.context, timeout=30)
        self.assertFalse(result["product_success"])
        self.assertEqual("", git(self.root, "status", "--porcelain"))
        self.assertEqual(result, subject.collect(self.context))

    def test_bound_cannot_be_reported_as_product_success(self):
        self.result["state"] = "success"
        with self.assertRaisesRegex(ValueError, "contradictory verdict"):
            self.dispatch()
        self.assertFalse(self.output.exists())

    def test_the_claude_child_environment_drops_session_effort_overrides(self) -> None:
        self.claude_fixture()
        self.real_step = round_close.run_step
        with (
            patch.dict(
                os.environ,
                {"CLAUDE_CODE_EFFORT_LEVEL": "max", "CLAUDE_EFFORT": "max"},
            ),
            patch.object(round_close, "run_step", side_effect=self.fixture_gate),
        ):
            result = subject.launch(self.context, timeout=30)
        self.assertEqual("blocked", result["state"])

    def test_orchestrator_cannot_issue_the_independent_verdict(self):
        data = json.loads(self.context.read_text())
        data["terminal_owner"]["orchestrator_owner"] = "thread-fixture"
        self.context.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "self-issued"):
            self.dispatch()
        self.assertFalse(self.output.exists())

    def test_incomplete_inventory_and_gate_contradiction_do_not_publish(self):
        self.result["business_criteria"] = []
        with self.assertRaisesRegex(ValueError, "incomplete result inventory"):
            self.dispatch()
        self.assertFalse(self.output.exists())

    def test_failed_staged_gate_emits_no_marker_and_does_not_commit(self):
        contract = round_close._phase_contract()
        with (
            patch.object(
                contract.DeliveryPhaseMachine, "mint_terminal_attestation"
            ) as mint,
            patch.object(contract, "terminal_goal_handoff") as handoff,
            self.assertRaisesRegex(round_close.RoundCloseError, "gate refused"),
        ):
            self.dispatch(gate_failure=True)
        mint.assert_not_called()
        handoff.assert_not_called()
        self.assertEqual(self.head, git(self.root, "rev-parse", "HEAD"))

    def test_nonterminal_or_cross_runtime_context_never_reaches_socket(self):
        data = json.loads(self.context.read_text())
        goal = self.root / "docs/impl-guides/first-guide-goal.md"
        goal.write_text(
            goal.read_text().replace("**Round bound:** 4", "**Round bound:** 5")
        )
        self.fixture.commit()
        data["terminal_owner"]["expected_base"] = git(self.root, "rev-parse", "HEAD")
        self.context.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "cumulative clean"):
            subject.launch(self.context, socket="nonexistent")
        self.assertFalse((self.records / "calls.json").exists())
        self.assertFalse(self.output.exists())


class TerminalOwnerStallTests(unittest.TestCase):
    """The public terminal over the Asystent round-20 shape: a stall the replay returns.

    The owner transport is the account-free fixture of ``TerminalOwnerTests``; these
    tests prove the driver's reconstruction and publication, never a live owner.
    """

    admission_record = TerminalOwnerTests.admission_record
    bind_context = TerminalOwnerTests.bind_context
    dispatch = TerminalOwnerTests.dispatch
    codex_fixture = TerminalOwnerTests.codex_fixture
    claude_fixture = TerminalOwnerTests.claude_fixture
    fixture_gate = TerminalOwnerTests.fixture_gate
    refresh_head = TerminalOwnerTests.refresh_head
    assert_projected = TerminalOwnerTests.assert_projected

    def setUp(self) -> None:
        # Round 4 of bound 4, verified with IMPL-2 partial; O(1) left OP-01.
        TerminalOwnerTests.setUp(self)
        self.result["assessment"] = (
            "Fixture only: global left(n) stayed empty, the stall ended the cycle "
            "with IMPL-2 partial; no product success."
        )

    def observe(self, *numbers: int, bound: int | None = None) -> None:
        """Append observations of round 4 whose global left(n) is empty."""
        still_open = {
            f"{self.fixture.fixture.SOURCE}#OP-02",
            f"{self.fixture.verification}#IV-01",
        }
        rows = "".join(
            "\n"
            + round_tests._ledger_row(
                number,
                4,
                "verify-complete",
                still_open,
                set(),
                set(),
                self.fixture.guide,
            )
            for number in numbers
        )
        ledger = self.fixture.ledger
        ledger.write_text(
            ledger.read_text().replace(
                "\n\n## A prose section", rows + "\n\n## A prose section"
            )
        )
        if bound is not None:
            goal = self.root / "docs/impl-guides/first-guide-goal.md"
            goal.write_text(
                goal.read_text().replace(
                    "**Round bound:** 4", f"**Round bound:** {bound}"
                )
            )
        self.fixture.commit()
        self.refresh_head()

    def public_claude_terminal(self) -> tuple[int, list[str], str]:
        self.claude_fixture()
        self.real_step = round_close.run_step
        output, errors = io.StringIO(), io.StringIO()
        with (
            patch.object(round_close, "run_step", side_effect=self.fixture_gate),
            redirect_stdout(output),
            redirect_stderr(errors),
        ):
            status = round_close.main(["terminal", "--context", str(self.context)])
        return status, output.getvalue().splitlines(), errors.getvalue()

    def assert_stall_terminal(self, result: dict, *, bound: int, budget: str) -> None:
        self.assertEqual(
            ("blocked", "stall", False, 4, bound),
            (
                result["state"],
                result["stop_reason"],
                result["product_success"],
                result["spent_rounds"],
                result["round_bound"],
            ),
        )
        self.assertEqual(
            ["review-cycle-terminal-goal-handoff/v1", "blocked"],
            result["goal_handoff"].split(":")[:2],
        )
        ledger = self.output.read_text()
        self.assertIn("state: BLOCKED\nstop_reason: stall\n", ledger)
        self.assertIn("next_action: operator must re-scope or end the work", ledger)
        self.assertEqual(
            ledger,
            round_close._committed_text(self.root.resolve(), result["ledger"])[1],
        )
        self.assertEqual("", git(self.root, "status", "--porcelain"))
        self.assertEqual(1, len(json.loads((self.records / "calls.json").read_text())))
        self.assert_projected(
            result,
            gate_state="blocked (stall)",
            next_action="operator must re-scope or end the work",
        )
        machine, after = round_close.resume_machine(
            root=self.root,
            guide=self.fixture.guide,
            verification=self.fixture.verification,
            ledger=self.fixture.ledger,
        )
        self.assertEqual(
            ("blocked", "stall", 4, bound, budget, None, False),
            (
                after["phase"],
                after["stop_reason"],
                after["spent_rounds"],
                after["round_bound"],
                after["budget_state"],
                after["next_attempt"],
                after["launch_admitted"],
            ),
        )
        self.assertEqual([self.fixture.guide + "#IMPL-2"], after["dirty"])
        self.assertEqual(
            "STALL: operator must re-scope or end the work; no further attempt is admitted",
            after["next_action"],
        )
        contract = round_close._phase_contract()
        with self.assertRaises(contract.TransitionViolation):
            machine.begin_implementation_attempt(
                guide=self.fixture.guide, attempted_cards=frozenset(after["dirty"])
            )

    def test_public_claude_terminal_attests_a_stall_with_budget_left(self) -> None:
        self.observe(2, 3, bound=5)
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual(0, status, errors)
        result = json.loads(lines[0])
        self.assertEqual([result["goal_handoff"]], lines[1:])
        self.assert_stall_terminal(result, bound=5, budget="available")
        self.assertEqual(result, subject.collect(self.context))

    def test_public_codex_terminal_keeps_stall_when_the_budget_is_also_spent(
        self,
    ) -> None:
        # The Asystent case: the stall fires at the observation of the last round.
        self.observe(2, 3)
        result, _ = self.dispatch()
        self.assert_stall_terminal(result, bound=4, budget="exhausted")

    def test_plain_bound_is_still_derived_when_the_replay_does_not_stop(self) -> None:
        self.observe(2)
        result, _ = self.dispatch()
        self.assertEqual(
            ("blocked", "round bound", False, 4, 4),
            (
                result["state"],
                result["stop_reason"],
                result["product_success"],
                result["spent_rounds"],
                result["round_bound"],
            ),
        )
        (reason,) = [
            line
            for line in self.output.read_text().splitlines()
            if line.startswith("stop_reason:")
        ]
        self.assertEqual("stop_reason: round bound", reason)

    def test_repair_preflight_names_the_stall_and_admits_no_attempt(self) -> None:
        for bound, budget in ((5, "available"), (None, "exhausted")):
            with self.subTest(budget=budget):
                if bound is None:
                    goal = self.root / "docs/impl-guides/first-guide-goal.md"
                    goal.write_text(
                        goal.read_text().replace(
                            "**Round bound:** 5", "**Round bound:** 4"
                        )
                    )
                    self.fixture.commit()
                else:
                    self.observe(2, 3, bound=bound)
                output = io.StringIO()
                with redirect_stdout(output):
                    status = round_evidence.main(
                        [
                            "repair-preflight",
                            "--root",
                            str(self.root),
                            "--guide",
                            self.fixture.guide,
                            "--verification",
                            self.fixture.verification,
                            "--ledger",
                            str(self.fixture.ledger),
                            "--cards",
                            "IMPL-2",
                        ]
                    )
                refused = json.loads(output.getvalue())
                self.assertEqual(
                    (1, False, "STALL", budget, None),
                    (
                        status,
                        refused["launch_admitted"],
                        refused["reason"],
                        refused["state"]["budget_state"],
                        refused["state"]["next_attempt"],
                    ),
                )

    def test_a_stall_cannot_consume_closing_outcomes(self) -> None:
        self.observe(2, 3, bound=5)
        data = json.loads(self.context.read_text())
        machine, _ = subject._subject(data)
        self.assertEqual(
            (machine.phase.value, machine.terminal_reason.value), ("blocked", "stall")
        )
        data["terminal_owner"]["outcomes"] = [self.fixture.fixture.SOURCE]
        self.context.write_text(json.dumps(data))
        # This legacy fixture rewrites O(0). Outcome replay now validates its
        # original snapshot first, so that stronger refusal precedes the stop.
        with self.assertRaisesRegex(
            ValueError, r"resume: O\(0\) changed since its committed first write"
        ):
            subject.launch(self.context, socket="nonexistent")
        self.assertFalse((self.records / "calls.json").exists())
        self.assertFalse(self.output.exists())

    def test_history_after_the_stall_refuses_before_any_owner_launch(self) -> None:
        self.observe(2, 3, 4, bound=5)
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual((1, []), (status, lines))
        self.assertEqual(
            "round close blocked: resume: O(4) follows the terminal stall stop; "
            "history after a stop is contradictory\n",
            errors,
        )
        self.assertFalse((self.records / "calls.json").exists())
        self.assertFalse(self.output.exists())

    def commit_later_attempt(self, example: str = "", wrap: str = "{}") -> str:
        """Commit round 5 fed by the stopped head, `example` above its `wrap`ped Source."""
        # Asystent's layout: the attempt under docs/plumbrule, naming its guide
        # and feedback head by their alias paths.
        alias = lambda path: path.replace("docs/", "docs/plumbrule/", 1)  # noqa: E731
        later = "docs/plumbrule/impl-guides/first-guide-impl-report-20260101-1200.md"
        (self.root / later).parent.mkdir(parents=True, exist_ok=True)
        (self.root / later).write_text(
            (self.root / self.fixture.impl)
            .read_text()
            .replace("**Delivery round:** 4 of 4", "**Delivery round:** 5 of 5")
            .replace(
                f"**Source:** `{self.fixture.guide}`, `none`",
                example
                + wrap.format(
                    f"**Source:** `{alias(self.fixture.guide)}`, "
                    f"`{alias(self.fixture.verification)}`"
                ),
            )
        )
        self.fixture.commit()
        self.refresh_head()
        return later

    def assert_refused_before_the_owner(self, later: str) -> None:
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual((1, []), (status, lines))
        self.assertEqual(
            f"round close blocked: resume: implementation report {later} follows the "
            "terminal stall stop; history after a stop is contradictory\n",
            errors,
        )
        self.assertFalse((self.records / "calls.json").exists())
        self.assertFalse(self.output.exists())

    def test_an_attempt_committed_after_the_stall_refuses(self) -> None:
        self.observe(2, 3, bound=5)
        self.assert_refused_before_the_owner(self.commit_later_attempt())

    def assert_an_example_cannot_hide_the_attempt(self, wrap: str) -> None:
        # LCR-01: the scan read the first raw Source, so an archived example of the
        # round-4 tuple above the visible one skipped the attempt and the stall
        # was attested with the attempt missing from the protected sources.
        self.observe(2, 3, bound=5)
        example = wrap.format(f"**Source:** `{self.fixture.guide}`, `none`\n")
        self.assert_refused_before_the_owner(self.commit_later_attempt(example))

    def test_a_commented_source_above_the_attempt_cannot_hide_it(self) -> None:
        self.assert_an_example_cannot_hide_the_attempt("<!-- archived example\n{}-->\n")

    def test_a_quoted_source_above_the_attempt_cannot_hide_it(self) -> None:
        self.assert_an_example_cannot_hide_the_attempt("```markdown\n{}```\n\n")

    def test_an_attempt_whose_only_source_is_not_visible_refuses(self) -> None:
        # Hiding the attempt's own Source in an HTML block leaves no Source to
        # read, never a report that is no attempt: it still names the stopped
        # guide's cards, so the terminal refuses before the owner is called.
        self.observe(2, 3, bound=5)
        later = self.commit_later_attempt(wrap="<details>\n{}\n</details>\n")
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual((1, []), (status, lines))
        self.assertEqual(
            f"round close blocked: resume: implementation report {later} records "
            "cards of the stopped guide under no reader-visible Source; after the "
            "terminal stall stop its place in the history cannot be read\n",
            errors,
        )
        self.assertFalse((self.records / "calls.json").exists())
        self.assertFalse(self.output.exists())

    def test_an_example_of_the_stopped_feedback_is_no_attempt(self) -> None:
        # The converse: a commented, quoted, struck or listed tuple is not the
        # Source the report contract binds, so an unrelated report that only
        # cites the stopped feedback leaves the legal stall to the terminal.
        self.observe(2, 3, bound=5)
        feedback = (
            f"**Source:** `{self.fixture.guide}`, `{self.fixture.verification}`\n"
        )
        other = "docs/impl-guides/other-guide-impl-report-20260101-1200.md"
        (self.root / other).write_text(
            "# Implementation Report — another guide\n\n"
            f"<!-- {feedback}-->\n```markdown\n{feedback}```\n\n"
            "**Source:** `docs/impl-guides/other-guide.md`, `none`\n\n"
            f"~~{feedback.rstrip()}~~\n\n## Inputs read\n- {feedback}"
        )
        self.fixture.commit()
        self.refresh_head()
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual(0, status, errors)
        self.assert_stall_terminal(json.loads(lines[0]), bound=5, budget="available")

    def test_a_corrupted_stall_observation_still_refuses(self) -> None:
        self.observe(2, 3, bound=5)
        ledger = self.fixture.ledger
        rows = ledger.read_text().split("\n| 3 | 4 | verify-complete | `", 1)
        ledger.write_text(
            rows[0] + "\n| 3 | 4 | verify-complete | `" + "0" * 64 + rows[1][64:]
        )
        self.fixture.commit()
        self.refresh_head()
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual((1, []), (status, lines))
        self.assertEqual(
            "round close blocked: resume: O(3) cardinality/digest does not bind the "
            "reconstructed canonical set; the open set changed "
            "since O(3); write O(4) with round_close.py observe first\n",
            errors,
        )
        self.assertFalse((self.records / "calls.json").exists())
        self.assertFalse(self.output.exists())


class TerminalOwnerLandedDecisionTests(unittest.TestCase):
    """A target IV a committed decision closed before the terminal, attested at HEAD.

    Asystent's owner ran the public terminal in a worktree at the pre-decision
    commit `e8f52f7` and cherry-picked its ledger onto main, because the replay
    refused every state after the decision. The same public terminal now runs on
    the current checkout, over the account-free owner transport.
    """

    admission_record = TerminalOwnerTests.admission_record
    bind_context = TerminalOwnerTests.bind_context
    codex_fixture = TerminalOwnerTests.codex_fixture
    claude_fixture = TerminalOwnerTests.claude_fixture
    fixture_gate = TerminalOwnerTests.fixture_gate
    refresh_head = TerminalOwnerTests.refresh_head
    assert_projected = TerminalOwnerTests.assert_projected
    public_claude_terminal = TerminalOwnerStallTests.public_claude_terminal

    DECISION = "docs/audits/operator-decisions-20260101-1200.md"

    def setUp(self) -> None:
        # Round 4 of bound 4, IMPL-2 partial and IV-01 carried open at O(1).
        TerminalOwnerTests.setUp(self)
        self.result["assessment"] = (
            "Fixture only: IV-01 closed by the operator's landed decision before "
            "the terminal; IMPL-2 is partial at the bound; no product success."
        )
        self.iv = f"{self.fixture.verification}#IV-01"
        self.op = f"{self.fixture.fixture.SOURCE}#OP-02"

    def observe_closure(self, *, decided: bool = True) -> str:
        """Commit the decision, then O(2) recording IV-01 leaving; return HEAD."""
        if decided:
            (self.root / self.DECISION).write_text(
                round_tests.decision_report(
                    self.iv, git(self.root, "rev-parse", "HEAD")
                )
            )
            self.fixture.commit()
        row = round_tests._ledger_row(
            2, 4, "operator decision", {self.op}, {self.iv}, set(), self.fixture.guide
        )
        ledger = self.fixture.ledger
        ledger.write_text(
            ledger.read_text().replace(
                "\n\n## A prose section", "\n" + row + "\n\n## A prose section"
            )
        )
        self.fixture.commit()
        self.refresh_head()
        return git(self.root, "rev-parse", "HEAD")

    def test_the_public_terminal_attests_the_decision_at_head(self) -> None:
        head = self.observe_closure()
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual((0, ""), (status, errors))
        result = json.loads(lines[0])
        self.assertEqual(
            ("blocked", "round bound", False, 4, 4, head),
            (
                result["state"],
                result["stop_reason"],
                result["product_success"],
                result["spent_rounds"],
                result["round_bound"],
                git(self.root, "rev-parse", f"{result['ledger_commit']}^"),
            ),
        )
        targets = self.assert_projected(
            result, gate_state="blocked (round bound)", next_action=BOUND_NEXT
        )["target_refs_and_counts"]
        self.assertEqual(
            ([self.op], True), (targets["open_refs"], self.iv in targets["refs"])
        )
        spec = json.loads(self.context.read_text())
        machine, summary = subject._subject(spec)
        self.assertIn(
            self.DECISION,
            subject._source_paths(
                self.root.resolve(), machine, summary, spec["terminal_owner"]
            ),
        )

    def test_an_omission_without_its_decision_refuses_before_any_owner(self) -> None:
        self.observe_closure(decided=False)
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual((1, []), (status, lines))
        self.assertEqual(
            "round close blocked: resume: O(2) cardinality/digest does not bind the "
            "reconstructed canonical set; the open set changed "
            "since O(2); write O(3) with round_close.py observe first\n",
            errors,
        )
        self.assertFalse((self.records / "calls.json").exists())
        self.assertFalse(self.output.exists())


class TerminalOwnerOperatorDecisionTests(unittest.TestCase):
    admission_record = TerminalOwnerTests.admission_record
    bind_context = TerminalOwnerTests.bind_context
    claude_fixture = TerminalOwnerTests.claude_fixture
    fixture_gate = TerminalOwnerTests.fixture_gate
    public_claude_terminal = TerminalOwnerStallTests.public_claude_terminal
    refresh_head = TerminalOwnerTests.refresh_head

    DECISION = "docs/cycle-state/first-guide-decisions-20260101-1200.md"
    DESTINATION = "docs/audits/follow-up-source.md"

    def setUp(self) -> None:
        TerminalOwnerTests.setUp(self)
        self._add_second_dirty_card()
        self.fixture.commit()
        self._write_decision_register()
        self.fixture.commit()
        self.row_commit = git(self.root, "rev-parse", "HEAD")
        (self.root / "docs/cycle-state/admission-capture.md").write_text(
            "# Admission capture\n\nCommitted after the transfer row.\n"
        )
        self.fixture.commit()
        self.refresh_head()
        self._set_gate()

    def _add_second_dirty_card(self) -> None:
        source = self.fixture.fixture.SOURCE
        source_path = self.root / source
        source_path.write_text(
            source_path.read_text()
            .replace(
                "| OP-02 | medium | remaining requirement |\n",
                "| OP-02 | medium | remaining requirement |\n"
                "| OP-03 | medium | another remaining requirement |\n",
            )
            .replace(
                "- Scope: OP-01, OP-02\n",
                "- Scope: OP-01, OP-02, OP-03\n",
            )
        )
        guide_path = self.root / self.fixture.guide
        guide_path.write_text(
            guide_path.read_text()
            .replace(
                "\n## Handoff\n",
                f"\n### IMPL-3: Another dirty card\n\n**Source:** `{source}#OP-03`\n\n"
                "#### Scope\n- Files: `src/another.py`\n\n## Handoff\n",
                1,
            )
            .replace(
                f"- Scope: `{source}#OP-01`, `{source}#OP-02`\n",
                f"- Scope: `{source}#OP-01`, `{source}#OP-02`, `{source}#OP-03`\n",
                1,
            )
        )
        card = f"`{self.fixture.guide}#IMPL-3`"
        for report in (
            self.fixture.impl,
            self.fixture.impl.replace("1000", "0950"),
        ):
            path = self.root / report
            path.write_text(
                path.read_text()
                .replace(
                    f"| `{self.fixture.guide}#IMPL-2` | implemented | remaining product gap |\n",
                    f"| `{self.fixture.guide}#IMPL-2` | implemented | remaining product gap |\n"
                    f"| {card} | implemented | another remaining product gap |\n",
                )
                .replace(
                    f"- Scope: `{self.fixture.guide}#IMPL-1`, `{self.fixture.guide}#IMPL-2`\n",
                    f"- Scope: `{self.fixture.guide}#IMPL-1`, `{self.fixture.guide}#IMPL-2`, {card}\n",
                )
            )
        verification = self.root / self.fixture.verification
        verification.write_text(
            verification.read_text()
            .replace(
                f"| `{self.fixture.guide}#IMPL-2` | partial | independent remaining product gap |\n",
                f"| `{self.fixture.guide}#IMPL-2` | partial | independent remaining product gap |\n"
                f"| {card} | partial | another independently observed gap |\n",
            )
            .replace(
                f"- Scope: `{self.fixture.guide}#IMPL-1`, `{self.fixture.guide}#IMPL-2`, IV-01\n",
                f"- Scope: `{self.fixture.guide}#IMPL-1`, `{self.fixture.guide}#IMPL-2`, {card}, IV-01\n",
            )
        )
        dirty_refs = [
            f"{source}#OP-02",
            f"{source}#OP-03",
            f"{self.fixture.verification}#IV-01",
        ]
        initial_refs = [f"{source}#OP-01", f"{source}#OP-02", f"{source}#OP-03"]

        def cell(refs: list[str]) -> str:
            return ", ".join(f"`{ref}`" for ref in sorted(refs))

        ledger = self.fixture.ledger.read_text().splitlines()
        for index, line in enumerate(ledger):
            if line.startswith("| 0 |"):
                ledger[index] = (
                    f"| 0 | 3 | intake | `{round_close.open_set_digest(initial_refs)}` · 3 | "
                    f"none | none | {cell(initial_refs)} | `{self.fixture.guide}` | 3 | baseline | none | none |"
                )
            elif line.startswith("| 1 |"):
                ledger[index] = (
                    f"| 1 | 4 | verify-complete | `{round_close.open_set_digest(dirty_refs)}` · 3 | "
                    f"`{source}#OP-01` | `{self.fixture.verification}#IV-01` | {cell(dirty_refs)} | "
                    f"`{self.fixture.guide}` | 1 | verified | none | none |"
                )
        self.fixture.ledger.write_text("\n".join(ledger) + "\n")
        self.dirty_cards = [
            f"{self.fixture.guide}#IMPL-2",
            f"{self.fixture.guide}#IMPL-3",
        ]
        self.target_open_refs = dirty_refs

    def _write_decision_register(
        self,
        *,
        cards: list[str] | None = None,
        refs: list[str] | None = None,
        destination: str = DESTINATION,
        status: str = "answered 2026-10-09",
    ) -> None:
        cards = self.dirty_cards if cards is None else cards
        refs = self.target_open_refs if refs is None else refs
        goal = Path(self.fixture.guide).with_name(
            f"{Path(self.fixture.guide).stem}-goal.md"
        )
        card_cell = ", ".join(f"`{value}`" for value in cards)
        ref_cell = ", ".join(f"`{value}`" for value in refs)
        text = (
            "# Decision register\n\n"
            f"**Goal doc:** `{goal.as_posix()}`\n"
            f"**First guide:** `{self.fixture.guide}`\n"
            "**Parent cycle:** `none — standalone goal`\n\n"
            "| # | Gate / card ref | The exact question | Conservative default held while unanswered | Re-test command | Transfer cards | Target-open refs | Destination | Status |\n"
            "|---|---|---|---|---|---|---|---|---|\n"
            f"| D-01 | transfer of dirty work | Move the replayed dirty work to the follow-up cycle? | Leave it in this cycle | `none` | {card_cell} | {ref_cell} | `{destination}` | {status} |\n"
        )
        path = self.root / self.DECISION
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def _set_gate(self, entry: str = "D-01") -> None:
        path = self.root / self.DECISION
        data = json.loads(self.context.read_text())
        data["terminal_owner"]["operator_gate"] = {
            "schema": "committed-operator-decision-v1",
            "decision": {
                "path": self.DECISION,
                "entry": entry,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            },
        }
        self.context.write_text(json.dumps(data))

    def _commit_decision_before_base(self, capture_name: str) -> None:
        self.fixture.commit()
        (self.root / "docs/cycle-state" / capture_name).write_text(
            "# Admission capture\n\nCommitted after the transfer row.\n"
        )
        self.fixture.commit()
        self.refresh_head()
        self._set_gate()

    def _set_owner_adjudication(self) -> None:
        metadata = json.loads(self.context.read_text())
        _, summary = subject._subject(metadata)
        proof = summary["operator_gate_evidence"]
        self.result["assessment"] = (
            "Fixture only: the committed transfer decision names both dirty cards "
            "and every open target ref; the cycle remains blocked."
        )
        self.result["operator_gate"] = {
            "dirty_cards_match": True,
            "target_open_refs_match": True,
            "destination_is_explicit": True,
            "material_decision_blocks": True,
            "evidence_sha256": subject._digest(round_close.canonical_json(proof)),
            "reason": "The bound answered row transfers the exact replayed sets to its named destination.",
        }

    def test_a_committed_transfer_decision_attests_blocked_material_decision(
        self,
    ) -> None:
        self._set_owner_adjudication()
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual((0, ""), (status, errors))
        result = json.loads(lines[0])
        self.assertEqual(
            ("blocked", "material decision", False),
            (result["state"], result["stop_reason"], result["product_success"]),
        )
        metadata = json.loads(self.context.read_text())
        proof = metadata["protected_dispatch"]["envelope"]["operator_gate_evidence"]
        self.assertIn(self.DECISION, metadata["protected_dispatch"]["source_paths"])
        register = (self.root / self.DECISION).read_text().splitlines(keepends=True)
        self.assertEqual(
            [line for line in register if line.startswith("| D-01 |")],
            [proof["decision_row"]],
        )
        evidence = round_close.canonical_json(proof)
        self.assertEqual(
            1, metadata["protected_dispatch"]["instruction"].count(evidence)
        )
        self.assertEqual(
            1,
            self.output.read_text().count(
                "\n\n## Operator gate evidence\n\n```json\n" + evidence + "```\n"
            ),
        )

    def test_a_transfer_decision_must_name_exactly_the_replayed_dirty_cards(
        self,
    ) -> None:
        self._write_decision_register(cards=self.dirty_cards[:-1])
        self._commit_decision_before_base("card-set-capture.md")
        metadata = json.loads(self.context.read_text())
        with self.assertRaisesRegex(
            ValueError,
            f"exactly replayed dirty cards; missing {self.dirty_cards[-1]}",
        ):
            subject._subject(metadata)

    def test_a_transfer_decision_must_name_exactly_replayed_open_target_refs(
        self,
    ) -> None:
        self._write_decision_register(refs=self.target_open_refs[:-1])
        self._commit_decision_before_base("target-ref-capture.md")
        metadata = json.loads(self.context.read_text())
        with self.assertRaisesRegex(
            ValueError,
            f"exactly replayed open target refs; missing {self.target_open_refs[-1]}",
        ):
            subject._subject(metadata)

    def test_an_uncommitted_transfer_decision_is_refused_by_name(self) -> None:
        self._write_decision_register(destination="docs/audits/edited-after-base.md")
        self._set_gate()
        metadata = json.loads(self.context.read_text())
        with self.assertRaisesRegex(
            ValueError, "transfer decision .* has uncommitted changes"
        ):
            subject._subject(metadata)

    def test_a_transfer_decision_committed_after_expected_base_is_refused_by_name(
        self,
    ) -> None:
        self._write_decision_register(destination="docs/audits/committed-after-base.md")
        self.fixture.commit()
        self._set_gate()
        metadata = json.loads(self.context.read_text())
        with self.assertRaisesRegex(
            ValueError, "transfer decision .* was committed after expected_base"
        ):
            subject._subject(metadata)

    def test_a_transfer_decision_committed_at_expected_base_is_admitted(
        self,
    ) -> None:
        metadata = json.loads(self.context.read_text())
        metadata["terminal_owner"]["expected_base"] = self.row_commit
        machine, summary = subject._subject(metadata)
        self.assertEqual(
            ("blocked", "material decision", self.row_commit),
            (
                machine.phase.value,
                str(machine.terminal_reason),
                summary["operator_gate_evidence"]["expected_base"],
            ),
        )

    def test_a_transfer_row_added_after_expected_base_is_refused_by_name(
        self,
    ) -> None:
        path = self.root / self.DECISION
        text = path.read_text()
        row = next(
            line
            for line in text.splitlines(keepends=True)
            if line.startswith("| D-01 |")
        )
        path.write_text(text + row.replace("| D-01 |", "| D-02 |", 1))
        self.fixture.commit()
        self._set_gate("D-02")
        metadata = json.loads(self.context.read_text())
        with self.assertRaisesRegex(
            ValueError, "transfer decision .*#D-02 was committed after expected_base"
        ):
            subject._subject(metadata)

    def test_the_bound_row_is_the_checked_row_never_a_fenced_copy(self) -> None:
        path = self.root / self.DECISION
        lines = [
            f"> {line}" if line.startswith("|") else line
            for line in path.read_text().splitlines(keepends=True)
        ]
        path.write_text(
            "".join(lines)
            + "\n```text\n| D-01 | quoted copy: keep every card in this cycle | declined |\n```\n"
        )
        self._commit_decision_before_base("fenced-copy-capture.md")
        _, summary = subject._subject(json.loads(self.context.read_text()))
        self.assertEqual(
            [line for line in lines if line.startswith("> | D-01 |")],
            [summary["operator_gate_evidence"]["decision_row"]],
        )

    def test_an_unanswered_transfer_decision_is_refused_by_name(self) -> None:
        self._write_decision_register(status="open")
        self._commit_decision_before_base("unanswered-capture.md")
        with self.assertRaisesRegex(
            ValueError, "transfer decision .* is not an answered row"
        ):
            subject._subject(json.loads(self.context.read_text()))

    def test_a_transfer_decision_of_another_goal_package_is_refused_by_name(
        self,
    ) -> None:
        path = self.root / self.DECISION
        original = path.read_text().splitlines(keepends=True)
        for index, (field, value) in enumerate(
            (
                ("Goal doc", "docs/impl-guides/another-guide-goal.md"),
                ("First guide", "docs/impl-guides/another-guide.md"),
                ("Parent cycle", "docs/impl-guides/another-cycle.md"),
            )
        ):
            with self.subTest(field=field):
                path.write_text(
                    "".join(
                        f"**{field}:** `{value}`\n"
                        if line.startswith(f"**{field}:**")
                        else line
                        for line in original
                    )
                )
                self._commit_decision_before_base(f"package-{index}-capture.md")
                with self.assertRaisesRegex(
                    ValueError, "transfer decision .* is not in this Goal package"
                ):
                    subject._subject(json.loads(self.context.read_text()))

    def test_a_transfer_destination_must_be_another_cycles_markdown_path(
        self,
    ) -> None:
        own = "must move the work to another cycle; .* is this cycle's own artifact"
        for index, (destination, refusal) in enumerate(
            (
                (self.fixture.fixture.SOURCE, own),
                (self.fixture.verification, own),
                ("/tmp/elsewhere.md", "needs one repository-relative destination"),
            )
        ):
            with self.subTest(destination=destination):
                self._write_decision_register(destination=destination)
                self._commit_decision_before_base(f"destination-{index}-capture.md")
                with self.assertRaisesRegex(ValueError, refusal):
                    subject._subject(json.loads(self.context.read_text()))

    def test_a_contradictory_transfer_adjudication_cannot_publish(self) -> None:
        self._set_owner_adjudication()
        self.result["operator_gate"]["dirty_cards_match"] = False
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual(
            (
                1,
                [],
                "round close blocked: terminal owner: missing or contradictory "
                "independent operator gate adjudication\n",
            ),
            (status, lines, errors),
        )
        self.assertFalse(self.output.exists())

    def test_a_transfer_decision_below_the_round_bound_attests_material_decision(
        self,
    ) -> None:
        goal = self.root / "docs/impl-guides/first-guide-goal.md"
        goal.write_text(
            goal.read_text().replace("**Round bound:** 4", "**Round bound:** 10")
        )
        self.fixture.commit()
        self.refresh_head()
        self._set_gate()
        self._set_owner_adjudication()
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual((0, ""), (status, errors))
        result = json.loads(lines[0])
        self.assertEqual(
            ("blocked", "material decision", False, 4, 10),
            (
                result["state"],
                result["stop_reason"],
                result["product_success"],
                result["spent_rounds"],
                result["round_bound"],
            ),
        )


class TerminalOnDemandDispatchTests(unittest.TestCase):
    """OP-01: the Claude terminal owner reads its bound originals on demand.

    A long cycle's originals overflow one native session, so the owner fetches each
    through ``context_packet.py read-source``. The transport is the account-free
    fixture of ``TerminalOwnerTests``, never a live owner.
    """

    admission_record = TerminalOwnerTests.admission_record
    bind_context = TerminalOwnerTests.bind_context
    dispatch = TerminalOwnerTests.dispatch
    codex_fixture = TerminalOwnerTests.codex_fixture
    claude_fixture = TerminalOwnerTests.claude_fixture
    fixture_gate = TerminalOwnerTests.fixture_gate
    setUp = TerminalOwnerTests.setUp

    SOURCE = "docs/audits/source.md"

    def launch_claude(self, *, reads=()):
        self.claude_fixture(reads=reads)
        self.real_step = round_close.run_step
        with patch.object(round_close, "run_step", side_effect=self.fixture_gate):
            return subject.launch(self.context)

    def launched(self):
        """The retained context, its one recorded call and the native rows."""
        metadata = json.loads(self.context.read_text())
        call = json.loads((self.records / "calls.json").read_text())[0]
        native = Path(call["launcher"]["native_path"]).read_text().splitlines()
        return metadata, call, [json.loads(line) for line in native]

    @staticmethod
    def bash_rules(call):
        argv = call["launcher"]["argv"]
        rules = argv[argv.index("--allowedTools") + 1 : argv.index("--settings")]
        return [rule.removeprefix("Bash(").removesuffix(")") for rule in rules]

    @staticmethod
    def with_read(rows, command, **flags):
        """The native rows with one more Bash call before the final answer."""
        read = {
            "type": "assistant",
            "message": {
                "role": "assistant",
                "stop_reason": "tool_use",
                "content": [
                    {
                        "type": "tool_use",
                        "name": "Bash",
                        "id": "read-0",
                        "input": {"command": command, **flags},
                    }
                ],
            },
        }
        return [*rows[:-1], read, rows[-1]]

    def test_the_terminal_dispatch_is_the_on_demand_request(self):
        # The launch binds its payload while HEAD is still the admitted base; the
        # collected output then advances HEAD, so the real recomputation is recorded.
        recomputed = []
        real = context_packet.validate_protected_payload

        def recording(request, payload, binding):
            bound = real(request, payload, binding)
            recomputed.append((request["schema"], payload, bound))
            return bound

        with patch.object(
            context_packet, "validate_protected_payload", side_effect=recording
        ):
            self.launch_claude()
        request = json.loads(self.context.read_text())["protected_dispatch"]
        on_demand = context_packet.PROTECTED_ON_DEMAND_REQUEST_SCHEMA
        self.assertEqual(on_demand, request["schema"])
        binding = json.loads(self.context.with_suffix(".binding.json").read_text())
        payload = self.context.with_suffix(".prompt.txt").read_bytes()
        self.assertEqual([(on_demand, payload, binding)], recomputed)
        self.assertEqual(
            request["source_paths"], [row["path"] for row in binding["source_tuple"]]
        )
        self.assertNotEqual(
            subject.BOOTSTRAP_GUIDANCE, subject.ON_DEMAND_BOOTSTRAP_GUIDANCE
        )
        self.assertEqual(
            subject.ON_DEMAND_BOOTSTRAP_GUIDANCE,
            request["envelope"]["bootstrap_guidance"],
        )

    def test_the_claude_owner_may_run_read_source_for_its_bound_originals(self):
        self.launch_claude()
        metadata, call, _ = self.launched()
        request = metadata["protected_dispatch"]
        grants = [rule for rule in self.bash_rules(call) if "read-source" in rule]
        self.assertEqual(2 * len(request["source_paths"]), len(grants))
        command = request["envelope"]["read_source_command"]
        binding = self.context.with_suffix(".binding.json")
        self.assertEqual(
            [
                "--context",
                str(self.context.resolve()),
                "--payload-binding",
                str(binding.resolve()),
            ],
            shlex.split(command)[-4:],
        )
        self.assertEqual(
            [
                rule
                for path in request["source_paths"]
                for rule in (
                    f"{command} --source {path}",
                    f"{command} --source {path} --selector *",
                )
            ],
            grants,
        )

    def test_a_read_source_naming_another_context_binding_or_source_is_refused(self):
        self.launch_claude()
        metadata, call, rows = self.launched()
        binding = call["dispatch_payload_binding"]
        command = metadata["protected_dispatch"]["envelope"]["read_source_command"]
        context = str(self.context.resolve())
        bound = str(self.context.with_suffix(".binding.json").resolve())
        other = str(self.records / "other")
        for name, tail in (
            ("whole original", f" --source {self.SOURCE}"),
            ("ID selector", f" --source {self.SOURCE} --selector OP-01"),
            ("heading selector", f" --source {self.SOURCE} --selector '## Findings'"),
            ("quoted apostrophe", f' --source {self.SOURCE} --selector "## Owner\'s"'),
        ):
            with self.subTest(admitted=name):
                subject._validate_bootstrap(
                    self.with_read(rows, command + tail), metadata, binding
                )
        for name, refused in (
            (
                "another launch context",
                command.replace(context, other + "/context.json")
                + f" --source {self.SOURCE}",
            ),
            (
                "another payload binding",
                command.replace(bound, other + "/binding.json")
                + f" --source {self.SOURCE}",
            ),
            ("an unbound source", f"{command} --source docs/audits/not-bound.md"),
            ("a path outside the root", f"{command} --source ../{self.SOURCE}"),
            ("no source", command),
            ("a second context", f"{command} --source {self.SOURCE} --context {other}"),
            (
                "a command after the selector",
                f"{command} --source {self.SOURCE} --selector 'OP-01'; touch forbidden",
            ),
            (
                "a substitution in the selector",
                f'{command} --source {self.SOURCE} --selector "$(touch forbidden)"',
            ),
            (
                "a chained command",
                f"{command} --source {self.SOURCE} && touch forbidden",
            ),
        ):
            with (
                self.subTest(refused=name),
                self.assertRaisesRegex(ValueError, "exceeded the read-only bootstrap"),
            ):
                subject._validate_bootstrap(
                    self.with_read(rows, refused), metadata, binding
                )
        for flag in ("dangerouslyDisableSandbox", "run_in_background"):
            with (
                self.subTest(refused=flag),
                self.assertRaisesRegex(ValueError, "exceeded the read-only bootstrap"),
            ):
                subject._validate_bootstrap(
                    self.with_read(
                        rows, f"{command} --source {self.SOURCE}", **{flag: True}
                    ),
                    metadata,
                    binding,
                )

    def test_a_bound_read_source_cannot_stand_in_for_the_bootstrap_checks(self):
        self.launch_claude()
        metadata, call, rows = self.launched()
        command = metadata["protected_dispatch"]["envelope"]["read_source_command"]
        only_reads = self.with_read(
            [rows[0], rows[-1]], f"{command} --source {self.SOURCE}"
        )
        with self.assertRaisesRegex(
            ValueError, "lacks successful protocol/source hash"
        ):
            subject._validate_bootstrap(
                only_reads, metadata, call["dispatch_payload_binding"]
            )

    def test_a_native_return_with_bound_read_source_calls_passes_collection(self):
        reads = (
            "{prefix} --source " + self.SOURCE + " --selector '## Findings'",
            "{prefix} --source docs/impl-guides/first-guide-goal.md",
            "{prefix} --source " + self.SOURCE + ' --selector "## Handoff"',
        )
        result = self.launch_claude(reads=reads)
        self.assertEqual(result, subject.collect(self.context))
        self.assertTrue(self.output.exists())
        metadata, call, rows = self.launched()
        command = metadata["protected_dispatch"]["envelope"]["read_source_command"]
        rules = self.bash_rules(call)
        for template in reads:
            run = template.replace("{prefix}", command)
            self.assertTrue(
                run in rules
                or any(
                    rule.endswith(" --selector *") and run.startswith(rule[:-1])
                    for rule in rules
                ),
                run,
            )
        returned = {
            block["tool_use_id"]: block
            for row in rows
            if isinstance(row["message"]["content"], list)
            for block in row["message"]["content"]
            if block["type"] == "tool_result"
        }
        readings = [
            (
                returned[f"read-{number}"]["is_error"],
                json.loads(returned[f"read-{number}"]["content"].splitlines()[0])[
                    "decision"
                ],
            )
            for number in range(len(reads))
        ]
        self.assertEqual(
            [
                (False, "selected-original"),
                (False, "full-read"),
                (False, "selected-original"),
            ],
            readings,
        )

    def test_an_unbound_read_source_call_in_the_native_return_cannot_publish(self):
        with self.assertRaisesRegex(ValueError, "exceeded the read-only bootstrap"):
            self.launch_claude(reads=("{prefix} --source docs/audits/not-bound.md",))
        self.assertFalse(self.output.exists())
        self.assertEqual(self.head, git(self.root, "rev-parse", "HEAD"))

    def test_a_dispatch_without_its_read_source_grant_is_refused_at_collection(self):
        self.launch_claude()
        metadata = json.loads(self.context.read_text())
        del metadata["protected_dispatch"]["envelope"]["read_source_command"]
        self.context.write_text(json.dumps(metadata))
        with self.assertRaisesRegex(ValueError, "read-source grant"):
            subject.collect(self.context)

    def test_a_retained_complete_reads_claude_context_stays_valid(self):
        self.launch_claude()
        metadata, call, rows = self.launched()
        command = metadata["protected_dispatch"]["envelope"]["read_source_command"]
        legacy = json.loads(json.dumps(metadata))
        request = legacy["protected_dispatch"]
        machine, summary = subject._subject(legacy)
        request["schema"] = context_packet.PROTECTED_REQUEST_SCHEMA
        request["instruction"] = subject.instruction(
            machine,
            summary.get("operator_gate_evidence"),
            summary.get("outcome_accounting"),
        )
        del request["envelope"]["read_source_command"]
        request["envelope"]["bootstrap_guidance"] = subject.BOOTSTRAP_GUIDANCE
        subject.validate_context(legacy)
        binding = call["dispatch_payload_binding"]
        subject._validate_bootstrap(rows, legacy, binding)
        with self.assertRaisesRegex(ValueError, "exceeded the read-only bootstrap"):
            subject._validate_bootstrap(
                self.with_read(rows, f"{command} --source {self.SOURCE}"),
                legacy,
                binding,
            )

    def test_the_codex_terminal_keeps_the_complete_reads_dispatch(self):
        self.dispatch()
        request = json.loads(self.context.read_text())["protected_dispatch"]
        self.assertEqual(context_packet.PROTECTED_REQUEST_SCHEMA, request["schema"])
        self.assertIsNone(request["envelope"].get("read_source_command"))


if __name__ == "__main__":
    unittest.main()
