"""Terminal public driver through account-free fresh stdio and CLI protocols."""

from __future__ import annotations

import importlib
import io
import json
import os
import re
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
    round_close,
    round_evidence,
    terminal_owner as subject,
    wave_driver,
)
from tools.durable_projection import PROJECTION_FIELDS, project_artifact
from tools.protected_runtime_record import canonical_json, validate_record_bytes
from tools.report_preflight import _bind_cost_digest, bind_cost_receipt
from tools.worker_terminal_record import collect_receipts
from tools.refusal_route import next_step

TOOLKIT = Path(__file__).resolve().parents[1]
# Both native fixtures complete their owner's task at this instant.
FIXTURE_COMPLETED_AT = "2099-01-01T00:00:02Z"
BOUND_NEXT = (
    "Operator-approved continuation required; no implementation attempt admitted."
)
#: The `Next:` tail of `wave_driver`'s refusal of a product path in a lifecycle gap.
PRODUCT_GAP_NEXT = next_step(
    wave_driver._driver(
        "close-round",
        "<wave>",
        "<run-id>",
        "--integration-path P --integration-repair 'P=REASON naming the commit'",
    )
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
                with patch.dict(
                    os.environ, {"CLAUDE_CONFIG_DIR": str(self.records / ".claude")}
                ):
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
        [binding] = metadata["terminal_owner"]["gap_collections"]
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
            ValueError,
            "^WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: "
            "src/product-after-collection.py"
            + re.escape(f"; {PRODUCT_GAP_NEXT}")
            + "$",
        ):
            subject.launch(self.context)
        self.assertEqual(
            [],
            list(
                self.context.with_name(f"{self.context.stem}.gap-collections").glob(
                    "*.json"
                )
            ),
        )

    def test_terminal_collect_refuses_a_gap_collection_changed_after_launch(
        self,
    ) -> None:
        self._advance_with_lifecycle_tail()
        self.claude_fixture()
        collect = subject.collect

        def tamper_then_collect(context: Path) -> dict[str, Any]:
            metadata = json.loads(context.read_text(encoding="utf-8"))
            gap_path = Path(metadata["terminal_owner"]["gap_collections"][0]["path"])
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
        # docs/audits/pragmatic-review-report-v132.md#CR-02: a refusal after the
        # context bound its gaps keeps them for collect and recovery.
        metadata = json.loads(self.context.read_text(encoding="utf-8"))
        self.assertEqual(
            [True],
            [
                Path(gap["path"]).is_file()
                for gap in metadata["terminal_owner"]["gap_collections"]
            ],
        )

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

    def test_claude_result_in_one_json_fence_is_collected_and_no_other_wrapping_is(
        self,
    ):
        # `docs/audits/pragmatic-review-report-v82.md#CR-01`: a Claude owner wrapped
        # its whole result in one ```json fence and `--collect` refused it as non-JSON.
        raw = json.dumps(self.result, indent=2)
        fenced = "```json\n" + raw + "\n```"
        self.claude_fixture(delay=0.25)
        (self.records / "returned.json").write_text(fenced)
        with self.assertRaisesRegex(ValueError, "wait timed out"):
            subject.launch(self.context, timeout=0.01)
        calls = (self.records / "calls.json").read_bytes()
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
        self.assertEqual(
            subject._returned_result(raw), subject._returned_result(fenced)
        )
        for label, reply in (
            ("prose before the fence", "Result:\n" + fenced),
            ("prose after the fence", fenced + "\nDone."),
            ("two fences", fenced + "\n" + fenced),
            ("another info string", fenced.replace("```json", "```python", 1)),
            ("a bare fence", fenced.replace("```json", "```", 1)),
            ("a fenced refusal", "```json\nBLOCKED: cannot recompute.\n```"),
        ):
            with (
                self.subTest(reply=label),
                self.assertRaisesRegex(
                    ValueError, "independent owner refused or returned non-JSON: "
                ),
            ):
                subject._returned_result(reply)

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
            patch.dict(
                os.environ, {"CLAUDE_CONFIG_DIR": str(self.records / ".claude")}
            ),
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
        with patch.dict(
            os.environ, {"CLAUDE_CONFIG_DIR": str(self.records / ".claude")}
        ):
            self.assertEqual(
                ("claude-opus-5-6", "high"),
                subject._resolved_pair(metadata, machine),
            )
            self.assertEqual(
                ("claude-opus-5-6", "high"),
                subject._resolved_pair(metadata, promoted),
            )
        write_cache(
            self.records / ".claude/cache/model-catalog/newest.json",
            extra={"claude-opus-5-7": ["low", "medium", "high", "xhigh", "max"]},
        )
        with patch.dict(
            os.environ, {"CLAUDE_CONFIG_DIR": str(self.records / ".claude")}
        ):
            self.assertEqual(
                ("claude-opus-5-7", "high"),
                subject._resolved_pair(metadata, machine),
            )
            self.assertEqual(
                ("claude-opus-5-7", "high"),
                subject._resolved_pair(metadata, promoted),
            )
        changed = self.records / "runtime.md"
        changed.write_text(
            subject.RUNTIME_EXECUTION_CONTRACT.read_text()
            .replace("Opus 5.6", "Opus 5.7")
            .replace("claude-opus-5-6", "claude-opus-5-7")
        )
        with (
            patch.object(subject, "RUNTIME_EXECUTION_CONTRACT", changed),
            patch.dict(
                os.environ, {"CLAUDE_CONFIG_DIR": str(self.records / ".claude")}
            ),
        ):
            self.assertEqual(
                ("claude-opus-5-7", "high"),
                subject._resolved_pair(metadata, machine),
            )
            self.assertEqual(
                ("claude-opus-5-7", "high"),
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
            "run `python3 <resolved-toolkit>/tools/claude_models.py refresh` or "
            "`python3 <resolved-toolkit>/tools/claude_models.py record-probes "
            "--workflow-dir <dir>`\n",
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
            patch.dict(
                os.environ, {"CLAUDE_CONFIG_DIR": str(self.records / ".claude")}
            ),
            self.assertRaisesRegex(ModelRefusal, "CLAUDE_MODEL_EVIDENCE_REQUIRED"),
        ):
            subject.launch(self.context)
        write_cache(self.records / ".claude/cache/model-catalog/stale.json", now=0)
        with (
            patch.dict(
                os.environ, {"CLAUDE_CONFIG_DIR": str(self.records / ".claude")}
            ),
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
                subject, "_resolved_pair", return_value=("claude-opus-5-6", "high")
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
            ("default", ("gpt-6.3-astra", "high")),
            ("promoted", ("gpt-6.3-astra", "high")),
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
            ("gpt-6.3-astra", "xhigh"),
            protected_codex.protected_pair(metadata, catalogue, None, None),
        )

    def test_historical_sol_terminal_remains_collectable_without_rewriting_evidence(
        self,
    ):
        from tools import launch_preconditions, protected_codex

        from tests.test_launch_preconditions import model_catalogue_fixture

        old_contract = self.records / "old-runtime.md"
        old_contract.write_bytes(
            subprocess.check_output(
                [
                    "git",
                    "show",
                    "667c1719a47422045763759d7e077bec48920889:references/runtime-execution.md",
                ],
                cwd=Path(subject.__file__).parent,
            )
        )
        catalogue = model_catalogue_fixture()
        catalogue["data"] = [
            row
            for row in catalogue["data"]
            if row["model"] in ("gpt-6.1-sol", "gpt-6-astra", "gpt-6-luna")
        ]
        Path(json.loads(self.context.read_text())["catalogue"]).write_text(
            json.dumps(catalogue)
        )
        pages = self.records / "older-pages.json"
        pages.write_text(json.dumps([catalogue]))

        def old_floor(runtime, tier, profile, contract=None):
            return tier, profile

        # The simulated pre-15.4.0 launch also meets the old floor in the broker's
        # producer check, which derives its floor from `launch_preconditions` itself.
        with (
            patch.object(subject, "RUNTIME_EXECUTION_CONTRACT", old_contract),
            patch.object(
                launch_preconditions, "RUNTIME_EXECUTION_CONTRACT", old_contract
            ),
            patch.dict(os.environ, {"CODEX_FIXTURE_PAGES": str(pages)}),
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
        offered = model_catalogue_fixture()
        offered["data"] = [
            row
            for row in offered["data"]
            if row["model"] in ("gpt-6.1-sol", "gpt-6-astra", "gpt-6-luna")
        ]
        Path(metadata["catalogue"]).write_text(json.dumps(offered))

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
            (claude, "default", ("claude-opus-5-5", "xhigh"), True),
            (claude, "default", ("claude-opus-5-5", "medium"), False),
            # ORCH-02 retired Fable 5.2; an owner launched under it is still read.
            (claude, "default", ("claude-fable-5-2", "medium"), True),
            (claude, "default", ("claude-fable-5-2", "low"), False),
            (claude, "promoted", ("claude-fable-5-2", "low"), True),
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

    def test_the_frozen_retained_floors_equal_the_replay_they_replaced(self) -> None:
        # Pinned from the replay this tuple replaced, run for every runtime and start
        # profile; a Git call anywhere on this path would raise instead of answer.
        from tests.test_launch_preconditions import model_catalogue_fixture

        metadata, machine = self.retained_floor_fixture()
        claude = {**metadata, "execution_runtime": "claude"}
        full = Path(metadata["catalogue"]).with_name("full-catalogue.json")
        full.write_text(json.dumps(model_catalogue_fixture()))
        expected = {
            ("claude", "default"): [
                ("claude-fable-5-2", "medium"),
                ("claude-fable-5-2", "high"),
                ("claude-opus-5-5", "xhigh"),
                ("claude-opus-5-5", "max"),
                ("claude-fable-5-1", "xhigh"),
                ("claude-fable-5-1", "high"),
                ("claude-opus-5-5", "high"),
            ],
            ("claude", "promoted"): [
                ("claude-fable-5-2", "low"),
                ("claude-fable-5-2", "medium"),
                ("claude-fable-5-2", "high"),
                ("claude-opus-5-5", "xhigh"),
                ("claude-opus-5-5", "max"),
                ("claude-fable-5-1", "xhigh"),
                ("claude-fable-5-1", "high"),
                ("claude-opus-5-5", "high"),
            ],
            ("offered sol, astra, luna", "default"): [
                ("gpt-6.1-sol", "ultra"),
                ("gpt-6-astra", "ultra"),
            ],
            ("offered sol, astra, luna", "promoted"): [
                ("gpt-6.1-sol", "ultra"),
                ("gpt-6-astra", "ultra"),
            ],
            ("every release", "default"): [
                ("gpt-6.3-astra", "high"),
                ("gpt-6.3-astra", "xhigh"),
                ("gpt-6.2-sol", "ultra"),
                ("gpt-6.3-astra", "persistent"),
            ],
            ("every release", "promoted"): [
                ("gpt-6.2-sol", "medium"),
                ("gpt-6.3-astra", "high"),
                ("gpt-6.3-astra", "xhigh"),
                ("gpt-6.2-sol", "ultra"),
                ("gpt-6.3-astra", "persistent"),
            ],
        }
        offered = Path(metadata["catalogue"])
        for (runtime, profile), pairs in expected.items():
            if runtime == "claude":
                owner = claude
            else:
                owner = {
                    **metadata,
                    "catalogue": str(full if runtime == "every release" else offered),
                }
            with (
                self.subTest(runtime=runtime, profile=profile),
                patch.object(
                    subject.subprocess, "run", side_effect=AssertionError("no Git")
                ),
            ):
                frozen = subject._legacy_floor_pairs(owner, machine(profile))
                self.assertEqual(pairs, list(dict.fromkeys(frozen)))
                self.assertLessEqual(
                    set(pairs),
                    set(subject._launch_floor_pairs(owner, machine(profile))),
                )

    def test_a_recorded_floor_is_read_alone_and_a_malformed_one_refuses(self) -> None:
        metadata, machine = self.retained_floor_fixture()
        claude = {**metadata, "execution_runtime": "claude"}
        garbled = self.records / "runtime.md"
        garbled.write_text("not a runtime contract", encoding="utf-8")
        recorded = {**claude, "launch_floor_pairs": [["claude-opus-5-5", "high"]]}
        with (
            patch.object(subject, "RUNTIME_EXECUTION_CONTRACT", garbled),
            patch.object(
                subject.subprocess, "run", side_effect=AssertionError("no Git")
            ),
        ):
            # Neither the contract nor Git is read, and the frozen floors that admit
            # opus/max for a retained record never widen a recorded one.
            self.assertEqual(
                [("claude-opus-5-5", "high")],
                subject._launch_floor_pairs(recorded, machine("default")),
            )
            for pair, expected in (
                (("claude-opus-5-5", "high"), True),
                (("claude-opus-5-5", "max"), False),
            ):
                with self.subTest(pair=pair):
                    self.assertEqual(
                        expected,
                        subject._launched_pair_allowed(
                            recorded, machine("default"), pair
                        ),
                    )
        for name, value in (
            ("none", None),
            ("empty", []),
            ("not a list", "claude-opus-5-5/high"),
            ("short pair", [["claude-opus-5-5"]]),
            ("non-string effort", [["claude-opus-5-5", 1]]),
            ("blank model", [["", "high"]]),
        ):
            with (
                self.subTest(name=name),
                self.assertRaisesRegex(
                    ValueError,
                    "terminal owner: recorded launch floor pairs are missing or malformed",
                ),
            ):
                subject._launched_pair_allowed(
                    {**claude, "launch_floor_pairs": value},
                    machine("default"),
                    ("claude-opus-5-5", "max"),
                )

    def test_a_fresh_owner_records_its_floor_and_an_altered_record_refuses(self):
        result, _ = self.dispatch()
        metadata = json.loads(self.context.read_text())
        pair = [
            metadata["protected_dispatch"]["envelope"][key]
            for key in ("model", "effort")
        ]
        self.assertIn(pair, metadata["launch_floor_pairs"])
        # The retained owner admitted at launch is read again from its own record.
        self.assertEqual(result, subject.collect(self.context))
        metadata["launch_floor_pairs"] = [["gpt-6-luna", "max"]]
        self.context.write_text(json.dumps(metadata))
        with self.assertRaisesRegex(
            ValueError,
            "does not meet the protected reasoning floor: launched .* "
            "allowed gpt-6-luna/max",
        ):
            subject.collect(self.context)
        metadata["launch_floor_pairs"] = []
        self.context.write_text(json.dumps(metadata))
        with self.assertRaisesRegex(ValueError, "missing or malformed"):
            subject.collect(self.context)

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
            row for row in offered["data"] if row["model"] == "gpt-6.1-sol"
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
            "gpt-6.3-astra/high, gpt-6.3-astra/xhigh, gpt-6.2-sol/ultra, gpt-6.3-astra/ultra",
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


if __name__ == "__main__":
    unittest.main()


def load_tests(
    loader: unittest.TestLoader,
    standard_tests: unittest.TestSuite,
    pattern: str | None,
) -> unittest.TestSuite:
    """Run only the tests this module defines.

    `docs/audits/pragmatic-review-report-v73.md#CR-02` moved whole TestCases to `tests/test_terminal_owner_3.py`; they are
    re-exported below so a committed reading naming them here still resolves, and the
    standard suite would otherwise collect them here a second time.
    """

    native = unittest.TestSuite()
    pending = [standard_tests]
    while pending:
        item = pending.pop(0)
        if isinstance(item, unittest.TestSuite):
            pending[:0] = list(item)
        elif type(item).__module__ == __name__:
            native.addTest(item)
    return native


# `docs/audits/pragmatic-review-report-v73.md#CR-02`: re-exported by attribute, never imported by name. When `test_terminal_owner_3`
# is this process's entry point it is still mid-import here and these read `None`;
# nothing in that process asks this module for them.
_shard = sys.modules.get("tests.test_terminal_owner_3")
if _shard is None:
    _shard = importlib.import_module("tests.test_terminal_owner_3")
TerminalOnDemandDispatchTests = getattr(_shard, "TerminalOnDemandDispatchTests", None)
TerminalOwnerLandedDecisionTests = getattr(
    _shard, "TerminalOwnerLandedDecisionTests", None
)
TerminalOwnerOperatorDecisionTests = getattr(
    _shard, "TerminalOwnerOperatorDecisionTests", None
)
TerminalOwnerStallTests = getattr(_shard, "TerminalOwnerStallTests", None)
