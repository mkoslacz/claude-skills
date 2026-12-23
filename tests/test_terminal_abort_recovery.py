"""Account-free public terminal recovery over retained, genuinely interrupted owners."""

from __future__ import annotations

import io
import json
import os
import subprocess
import time
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta
from pathlib import Path
import unittest
from unittest.mock import patch

from tests import test_terminal_owner as terminal_tests
from tests.test_codex_runtime import codex_runtime_fixture
from tests.test_round_close import git
from tools import codex_runtime, codex_thread, round_close, terminal_recovery
from tools.durable_projection import ProjectionRefused, project_artifact
from tools.protected_workspace import ProtectedWorkspace
from tools.worker_terminal_record import collect_receipts
from tools.refusal_route import next_step
from tools import round_evidence


def abort_runtime_fixture(directory: Path) -> Path:
    """Extend the existing wire fixture with observed native abort and lost RPC paths.

    The admission request still crosses the real owned app-server pipe. In timeout
    mode the broker deadline expires while this process is waiting; close() sends
    SIGTERM and only the native process writes its interrupted terminal event.
    No fake verdict, wrapper or admission is supplied by the test caller.
    """
    binary = codex_runtime_fixture(directory)
    source = binary.read_text()
    source = source.replace(
        "import json, os, pathlib, sys, time",
        "import json, os, pathlib, signal, sys, time\n"
        'owner = os.environ.get("ABORT_FIXTURE_OWNER", "aborted-owner")\n'
        'mode = os.environ.get("ABORT_FIXTURE_MODE", "abort")\n'
        "active = False",
    ).replace('"thread-fixture"', "owner")
    source = source.replace(
        'root / "rollout.jsonl"', 'root / ("rollout-" + owner + ".jsonl")'
    )
    source = source.replace(
        '"payload":{"model":params["model"]',
        '"payload":{"turn_id":"turn-fixture","model":params["model"]',
    )
    source = source.replace(
        "for line in sys.stdin:\n",
        """def interrupted(signum=None, frame=None):
    if active:
        with rollout.open("a") as stream:
            stream.write(json.dumps({"type":"event_msg","timestamp":"2099-01-01T00:00:02Z","payload":{"type":"turn_aborted","turn_id":"turn-fixture","reason":"interrupted"}})+"\\n")
    raise SystemExit(0)
signal.signal(signal.SIGTERM, interrupted)
for line in sys.stdin:
""",
        1,
    )
    source = source.replace(
        '    elif method == "turn/start":\n',
        """    elif method == "turn/start":
        active = True
        with rollout.open("a") as stream:
            stream.write(json.dumps({"type":"event_msg","timestamp":"2099-01-01T00:00:00.500Z","payload":{"type":"task_started","turn_id":"turn-fixture","root_turn_id":"turn-fixture"}})+"\\n")
""",
        1,
    )
    source = source.replace(
        '        with rollout.open("a") as stream:\n'
        '            stream.write(json.dumps({"type":"event_msg","timestamp":"2099-01-01T00:00:02Z","payload":{"type":"task_complete"',
        '''        with rollout.open("a") as stream:
            stream.write(json.dumps({"type":"event_msg","timestamp":"2099-01-01T00:00:01.500Z","payload":{"type":"token_count","info":{"total_token_usage":{"input_tokens":40,"cached_input_tokens":10,"output_tokens":5,"reasoning_output_tokens":3,"total_tokens":45}}}})+"\\n")
        if mode == "timeout":
            while True:
                time.sleep(0.01)
        if mode == "abort":
            interrupted()
        active = False
        with rollout.open("a") as stream:
            stream.write(json.dumps({"type":"event_msg","timestamp":"2099-01-01T00:00:02Z","payload":{"type":"task_complete"''',
        1,
    )
    source = source.replace(
        '        send({"method":"turn/completed",',
        '        if mode == "complete-disconnect":\n'
        "            raise SystemExit(0)\n"
        '        send({"method":"turn/completed",',
        1,
    )
    binary.write_text(source)
    return binary


class TerminalAbortRecoveryTests(unittest.TestCase):
    """The consumer stays BOUND at 2/2 with IMPL-142 blocked throughout recovery."""

    def setUp(self) -> None:
        # Composition avoids re-running the unrelated inherited terminal suite.
        self.fixture = terminal_tests.TerminalOwnerTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.root = self.fixture.root
        self.records = self.fixture.records
        self.context = self.fixture.context
        self.output = self.fixture.output
        for artifact in self.root.rglob("*.md"):
            artifact.write_text(
                artifact.read_text()
                .replace("**Round bound:** 4", "**Round bound:** 2")
                .replace("**Delivery round:** 4 of 4", "**Delivery round:** 2 of 2")
                .replace("IMPL-2", "IMPL-142")
                .replace("| partial |", "| blocked |")
            )
        ledger = self.fixture.fixture.ledger
        ledger.write_text(
            ledger.read_text()
            .replace("| 0 | 3 | intake |", "| 0 | 1 | intake |")
            .replace("| 3 | baseline |", "| 1 | baseline |")
            .replace("| 1 | 4 | verify-complete |", "| 1 | 2 | verify-complete |")
        )
        # One history: a cycle may not rewrite what it committed (R11, R12).
        self.fixture.fixture.commit(first=True)
        self.fixture.refresh_head()
        self.head = git(self.root, "rev-parse", "HEAD")
        self.result = self.fixture.result
        self.result["business_criteria"][0]["evidence"] = self.result[
            "business_criteria"
        ][0]["evidence"].replace("IMPL-2 partial", "IMPL-142 blocked")
        self.binary = abort_runtime_fixture(self.records / "abort-runtime")
        returned = self.records / "returned.json"
        returned.write_text(json.dumps(self.result))
        requests = self.records / "native-tools.json"
        requests.write_text(
            json.dumps([{"tool": "plumbrule_admission", "arguments": {}}])
        )
        self.patch_environment(
            PLUMBRULE_CODEX_BINARY=str(self.binary),
            TERMINAL_FIXTURE_RESULT=str(returned),
            CODEX_FIXTURE_TOOLS=str(requests),
            ABORT_FIXTURE_MODE="abort",
            ABORT_FIXTURE_OWNER="aborted-owner",
        )
        self.real_step = round_close.run_step
        dispatch = patch.object(round_close, "run_step", side_effect=self.steps)
        dispatch.start()
        self.addCleanup(dispatch.stop)

    def patch_environment(self, **values: str) -> None:
        temporary = patch.dict(os.environ, values)
        temporary.start()
        self.addCleanup(temporary.stop)

    def steps(self, step, argv, *, cwd=None):
        if step == "terminal/gate":
            return "fixture staged-role gate passed"
        if step == "terminal/launch":
            output, errors = io.StringIO(), io.StringIO()
            with (
                patch.object(ProtectedWorkspace, "readiness", return_value={}),
                redirect_stdout(output),
                redirect_stderr(errors),
            ):
                status = codex_thread.main(argv[2:])
            if status:
                raise round_close.RoundCloseError(errors.getvalue().strip())
            return output.getvalue()
        return self.real_step(step, argv, cwd=cwd)

    def public(self, *arguments: str) -> tuple[int, str, str]:
        output, errors = io.StringIO(), io.StringIO()
        with redirect_stdout(output), redirect_stderr(errors):
            status = round_close.main(["terminal", *arguments])
        return status, output.getvalue(), errors.getvalue()

    def abort(self, *, timeout: bool = False) -> tuple[bytes, bytes]:
        if timeout:
            self.patch_environment(ABORT_FIXTURE_MODE="timeout")
            # Expire the real deadline only after admission crossed the pipe: host
            # startup/load must not turn this into a timeout before admission.
            original = codex_runtime.FreshAppServer.receive

            def expire_after_admission(client):
                message = original(client)
                if message.get("method") == "item/tool/call":
                    client.deadline = time.monotonic() + 0.05
                return message

            with patch.object(
                codex_runtime.FreshAppServer, "receive", expire_after_admission
            ):
                status, _, errors = self.public(
                    "--context", str(self.context), "--timeout", "30"
                )
        else:
            status, _, errors = self.public(
                "--context", str(self.context), "--timeout", "30"
            )
        self.assertEqual(1, status, errors)
        if timeout:
            self.assertEqual(
                [
                    "round close blocked",
                    "delegated thread blocked",
                    "CODEX_RUNTIME_TIMEOUT",
                ],
                errors.split(": ")[:3],
            )
        messages = [
            json.loads(line)
            for line in (self.binary.parent / "fresh-messages.jsonl")
            .read_text()
            .splitlines()
        ]
        admissions = [
            row for row in messages if row.get("id") == "tool-0" and "result" in row
        ]
        self.assertEqual(1, len(admissions))
        self.assertTrue(admissions[0]["result"]["success"], admissions)
        self.assertFalse(self.output.exists())
        self.assertEqual(self.head, git(self.root, "rev-parse", "HEAD"))
        return self.context.read_bytes(), (self.records / "calls.json").read_bytes()

    def replacement(self, *, name: str = "replacement") -> Path:
        original = json.loads(self.context.read_text())
        metadata = {
            key: original[key]
            for key in ("task_class", "orchestrator_runtime", "execution_runtime")
        }
        spec = dict(original["terminal_owner"])
        spec["expected_base"] = git(self.root, "rev-parse", "HEAD")
        spec["output"] = spec["output"].replace("1200.md", "1300.md")
        metadata.update(
            terminal_owner=spec,
            record=str(self.records / (name + "-native.json")),
            calls=str(self.records / (name + "-calls.json")),
            catalogue=str(self.records / (name + "-models.json")),
        )
        context = self.records / (name + ".json")
        context.write_text(json.dumps(metadata))
        return context

    def recover(self, context: Path) -> tuple[int, str, str]:
        self.patch_environment(
            ABORT_FIXTURE_MODE="complete", ABORT_FIXTURE_OWNER="replacement-owner"
        )
        return self.public(
            "--context", str(context), "--recover-aborted", str(self.context)
        )

    def diagnostic_commit(
        self,
        context: Path,
        *,
        collect: bool,
        relative: str = "docs/context/abort-diagnosis.md",
    ) -> None:
        """A new integration receipt accounts for documentation after the abort."""
        diagnosis = self.root / relative
        diagnosis.parent.mkdir(parents=True, exist_ok=True)
        diagnosis.write_text("# Abort diagnosis\n\nNo product state changed.\n")
        self.fixture.fixture.commit()
        current = git(self.root, "rev-parse", "HEAD")
        metadata = json.loads(context.read_text())
        metadata["terminal_owner"]["expected_base"] = current
        if collect:
            owner = "recovery-integration"
            receipt = collect_receipts(
                [
                    {
                        "owner": owner,
                        "cards": [],
                        "owned_paths": [relative],
                        "role": "integration",
                    }
                ],
                self.head,
                "isolated",
                [
                    {
                        "owner": owner,
                        "final_head": current,
                        "actual_changed_paths": [relative],
                        "terminal_state": "complete",
                        "workspace_closeout": "clean",
                        "collector_status": "normal",
                    }
                ],
                [relative],
                root=self.root,
            )[0]
            collection = self.records / "recovery-collected.json"
            collection.write_text(
                json.dumps(
                    {
                        "receipts": [receipt],
                        "writers": [
                            {
                                "owner": owner,
                                "final_head": current,
                                "joined_at": "2026-01-01T04:00:00Z",
                                "workspace_closeout": "clean",
                                "terminal_receipt": receipt,
                            }
                        ],
                    }
                )
            )
            metadata["terminal_owner"]["collected"].append(str(collection))
        context.write_text(json.dumps(metadata))

    def native_rows(self) -> list[dict]:
        return [json.loads(line) for line in self.native_path.read_text().splitlines()]

    @property
    def native_path(self) -> Path:
        return self.binary.parent / "rollout-aborted-owner.jsonl"

    @property
    def claim_path(self) -> Path:
        metadata = json.loads(self.context.read_text())
        return (
            Path(
                metadata["protected_dispatch"]["envelope"]["protected_execution"][
                    "evidence_directory"
                ]
            )
            / "terminal-recovery.json"
        )

    def write_rows(self, rows: list[dict]) -> None:
        self.native_path.write_text("".join(json.dumps(row) + "\n" for row in rows))

    def assert_bound_preserved(self) -> None:
        helper = self.fixture.fixture
        resumed = round_close.resume(
            root=self.root,
            guide=helper.guide,
            verification=helper.verification,
            ledger=helper.ledger,
        )
        self.assertEqual(
            (2, 2, None, False, [helper.guide + "#IMPL-142"]),
            (
                resumed["spent_rounds"],
                resumed["round_bound"],
                resumed["next_attempt"],
                resumed["launch_admitted"],
                resumed["dirty"],
            ),
        )

    def test_native_timeout_abort_has_precise_collection_and_one_public_recovery(self):
        original, calls = self.abort(timeout=True)
        code, output, errors = self.public("--status", "--context", str(self.context))
        self.assertEqual((0, ""), (code, errors))
        aborted = json.loads(output)
        self.assertEqual("aborted", aborted["status"])
        code, output, errors = self.public("--collect", "--context", str(self.context))
        self.assertEqual((1, ""), (code, output))
        prefix, payload = errors.split(": ", 2)[1:]
        self.assertEqual("TERMINAL_OWNER_ABORTED", prefix)
        self.assertEqual(aborted, json.loads(payload))
        replacement = self.replacement()
        code, output, errors = self.recover(replacement)
        self.assertEqual((0, ""), (code, errors), output)
        result = json.loads(output.splitlines()[0])
        self.assertEqual(
            (2, 2, False),
            (result["spent_rounds"], result["round_bound"], result["product_success"]),
        )
        self.assertEqual("replacement-owner", result["owner"])
        projected = project_artifact(
            self.root, result["ledger"], result["ledger_commit"]
        )
        self.assertEqual("blocked (round bound)", projected["gate_state"])
        costs = projected["cost_vector"]
        self.assertEqual(
            (2, 1),
            (costs["coordination"]["launches"], costs["coordination"]["retries"]),
        )
        prior = costs["prior_aborted_terminal"]
        self.assertEqual(
            ("aborted-owner", 1, 1.5, False, "unavailable"),
            (
                prior["owner"],
                prior["coordination_launches"],
                prior["wall_clock_seconds"],
                prior["tokens_complete"],
                prior["money"],
            ),
        )
        self.assertEqual(
            {
                "input_tokens": 40,
                "cached_input_tokens": 10,
                "output_tokens": 5,
                "reasoning_output_tokens": 3,
                "total_tokens": 45,
            },
            prior["tokens_last_snapshot"],
        )
        self.assertEqual(original, self.context.read_bytes())
        self.assertEqual(calls, (self.records / "calls.json").read_bytes())
        self.assert_bound_preserved()
        code, _, errors = self.recover(self.replacement(name="duplicate"))
        self.assertEqual(1, code)
        self.assertEqual(
            "round close blocked: terminal recovery: already reserved or replacement already prepared\n",
            errors,
        )
        ledger = self.root / result["ledger"]
        text = ledger.read_text()
        heading = "## Prior aborted terminal execution\n\n"
        section = text.split(heading, 1)[1].split("## Runtime cost receipt", 1)[0]
        payload = section.split("```json\n", 1)[1].split("\n```", 1)[0]
        # Publication re-renders the exact ledger and refuses dropping prior cost.
        ledger.write_text(
            terminal_tests.rebind_receipt(text.replace(heading + section, ""))
        )
        code, _, _ = self.public("--collect", "--context", str(replacement))
        self.assertEqual(1, code)
        ledger.write_text(text)
        # Historical projection binds the prior section to the admitted envelope
        # and reconciles its required presence with the receipt's transport events.
        for mutation in ("erase-prior-cost", "inflate-prior-cost", "substitute-owner"):
            with self.subTest(cost=mutation):
                if mutation == "erase-prior-cost":
                    changed = text.replace(heading + section, "")
                else:
                    bound = json.loads(payload)
                    prior = bound["envelope"]["terminal_recovery"]["aborted"]
                    if mutation == "inflate-prior-cost":
                        prior["costs"]["wall_clock_seconds"] = 99
                    else:
                        prior["owner"] = "replacement-owner"
                    changed = text.replace(
                        payload, round_close.canonical_json(bound).strip()
                    )
                ledger.write_text(terminal_tests.rebind_receipt(changed))
                self.fixture.fixture.commit()
                with self.assertRaises(ProjectionRefused):
                    project_artifact(
                        self.root, result["ledger"], git(self.root, "rev-parse", "HEAD")
                    )

    def test_completed_before_disconnect_is_collected_without_replacement(self):
        self.patch_environment(ABORT_FIXTURE_MODE="complete-disconnect")
        code, _, errors = self.public("--context", str(self.context))
        self.assertEqual(1, code)
        self.assertEqual(
            "round close blocked: delegated thread blocked: CODEX_RUNTIME_DISCONNECTED: app-server closed stdout\n",
            errors,
        )
        calls = (self.records / "calls.json").read_bytes()
        code, output, errors = self.public("--collect", "--context", str(self.context))
        self.assertEqual((0, ""), (code, errors))
        self.assertFalse(json.loads(output.splitlines()[0])["product_success"])
        self.assertEqual(calls, (self.records / "calls.json").read_bytes())
        code, _, errors = self.recover(self.replacement())
        self.assertEqual(1, code)
        self.assertEqual(
            "round close blocked: terminal recovery: requires proven aborted owner, got completed\n",
            errors,
        )
        self.assert_bound_preserved()

    def test_running_and_malformed_native_states_cannot_be_replaced(self):
        self.abort()
        original = self.native_path.read_bytes()
        rows = self.native_rows()
        for name, changed, status in (
            ("lost-transport", rows[:-1], "unknown"),
            ("unknown", [], "unknown"),
            (
                "wrong-owner",
                [{**rows[0], "payload": {"id": "foreign"}}, *rows[1:]],
                "unknown",
            ),
            ("continued", [*rows, rows[-1]], "unknown"),
            (
                "wrong-turn",
                [
                    *rows[:-1],
                    {
                        **rows[-1],
                        "payload": {**rows[-1]["payload"], "turn_id": "foreign"},
                    },
                ],
                "unknown",
            ),
        ):
            with self.subTest(state=name):
                self.write_rows(changed)
                code, output, errors = self.public(
                    "--status", "--context", str(self.context)
                )
                self.assertEqual((0, ""), (code, errors))
                self.assertEqual(status, json.loads(output)["status"])
                code, _, errors = self.recover(self.replacement(name=name))
                self.assertEqual(1, code)
                self.assertEqual(
                    f"round close blocked: terminal recovery: requires proven aborted owner, got {status}\n",
                    errors,
                )
                self.assertFalse(self.claim_path.exists())
        self.native_path.write_bytes(original)

    def test_dirty_or_changed_subject_cannot_consume_a_recovery(self):
        self.abort()
        dirty = self.root / "uncommitted.txt"
        dirty.write_text("uncommitted product input\n")
        code, _, errors = self.recover(self.replacement())
        self.assertEqual(1, code)
        self.assertEqual(
            "round close blocked: terminal recovery: requires clean current head\n",
            errors,
        )
        self.assertFalse(self.claim_path.exists())
        dirty.unlink()
        goal = self.root / "docs/impl-guides/first-guide-goal.md"
        goal.write_text(goal.read_text() + "\nNew semantic acceptance requirement.\n")
        self.fixture.fixture.commit()
        code, _, errors = self.recover(self.replacement(name="changed"))
        self.assertEqual(1, code)
        self.assertEqual(
            "round close blocked: terminal recovery: bound original changed\n", errors
        )
        self.assertFalse(self.claim_path.exists())

    def test_a_replacement_cannot_change_the_budget_amendments(self):
        self.abort()
        replacement = self.replacement(name="amended")
        context = json.loads(replacement.read_text())
        context["terminal_owner"]["budget_amendments"] = [
            "docs/audits/operator-decisions-budget.md"
        ]
        replacement.write_text(json.dumps(context))
        code, _, errors = self.recover(replacement)
        self.assertEqual(1, code)
        self.assertEqual(
            "round close blocked: terminal recovery: budget_amendments changed\n",
            errors,
        )
        self.assertFalse(self.claim_path.exists())

    def test_documentation_head_advance_requires_and_accepts_fresh_integration(self):
        original, calls = self.abort()
        replacement = self.replacement()
        self.diagnostic_commit(replacement, collect=True)
        metadata = json.loads(replacement.read_text())
        collected = metadata["terminal_owner"]["collected"].pop()
        replacement.write_text(json.dumps(metadata))
        code, _, errors = self.recover(replacement)
        self.assertEqual(1, code)
        self.assertEqual(
            "round close blocked: admitted tree changed paths differ from terminal writer union: "
            "only in the admitted tree (1): docs/context/abort-diagnosis.md; "
            "only in the writer union (0): none\n",
            errors,
        )
        self.assertFalse(self.claim_path.exists())
        metadata["terminal_owner"]["collected"].append(collected)
        replacement.write_text(json.dumps(metadata))
        code, output, errors = self.recover(replacement)
        self.assertEqual((0, ""), (code, errors), output)
        self.assertEqual(original, self.context.read_bytes())
        self.assertEqual(calls, (self.records / "calls.json").read_bytes())
        self.assert_bound_preserved()

    def test_conflicting_outputs_refuse_before_reservation(self):
        self.abort()
        replacement = self.replacement()
        original = replacement.read_bytes()
        metadata = json.loads(original)
        output = self.root / metadata["terminal_owner"]["output"]
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text("# Competing terminal report\n")
        self.fixture.fixture.commit()
        metadata["terminal_owner"]["expected_base"] = git(
            self.root, "rev-parse", "HEAD"
        )
        replacement.write_text(json.dumps(metadata))
        code, _, errors = self.recover(replacement)
        self.assertEqual(1, code)
        self.assertEqual(
            "round close blocked: terminal recovery: changes outside unbound continuation documentation\n",
            errors,
        )
        self.assertFalse(self.claim_path.exists())

    def test_aborted_owner_cannot_reappear_as_new_orchestrator(self):
        self.abort()
        replacement = self.replacement()
        metadata = json.loads(replacement.read_text())
        metadata["terminal_owner"]["orchestrator_owner"] = "aborted-owner"
        replacement.write_text(json.dumps(metadata))
        code, _, errors = self.recover(replacement)
        self.assertEqual(1, code)
        self.assertEqual(
            "round close blocked: terminal recovery: orchestrator owner must differ from aborted owner\n",
            errors,
        )
        self.assertFalse(self.claim_path.exists())

    def test_second_aborted_owner_cannot_reset_the_single_recovery_allowance(self):
        self.abort()
        replacement = self.replacement()
        self.patch_environment(ABORT_FIXTURE_OWNER="replacement-owner")
        code, _, errors = self.public(
            "--context", str(replacement), "--recover-aborted", str(self.context)
        )
        self.assertEqual(1, code)
        self.assertTrue(self.claim_path.exists(), errors)
        self.assertFalse(self.output.exists())
        second = self.replacement(name="forbidden-third-owner")
        code, _, errors = self.public(
            "--context", str(second), "--recover-aborted", str(replacement)
        )
        self.assertEqual(1, code)
        self.assertEqual(
            "round close blocked: terminal recovery: replacement cannot itself be replaced\n",
            errors,
        )
        self.assertFalse((self.records / "forbidden-third-owner-calls.json").exists())
        self.assert_bound_preserved()

    def test_native_status_reads_the_verifier_log_supplied_by_collection(self):
        self.abort()
        metadata = json.loads(self.context.read_text())
        call = json.loads(Path(metadata["calls"]).read_text())[0]
        log = Path(call["argv"][call["argv"].index("--log") + 1])
        original = terminal_recovery.native_status(self.context, metadata)
        supplied_log = self.records / "supplied-verifier.log.jsonl"
        supplied_log.write_bytes(log.read_bytes())
        self.assertEqual(
            original,
            terminal_recovery.native_status(self.context, metadata, supplied_log),
        )
        self.assertEqual("aborted", original["status"])

    def test_changed_product_cannot_hide_behind_unchanged_terminal_report_inventory(
        self,
    ):
        self.abort()
        replacement = self.replacement()
        self.diagnostic_commit(replacement, collect=True, relative="src/product.py")
        code, _, errors = self.recover(replacement)
        self.assertEqual(1, code)
        self.assertEqual(
            "round close blocked: terminal recovery: changes outside unbound continuation documentation\n",
            errors,
        )
        self.assertFalse(self.claim_path.exists())
        self.assertFalse((self.records / "replacement-calls.json").exists())

    def test_corrupt_native_json_and_missing_start_are_unknown_without_consuming_recovery(
        self,
    ):
        self.abort()
        original = self.native_rows()
        for name, content in (
            ("invalid-json", "{not native JSON\n"),
            ("non-object", "[]\n"),
            (
                "missing-start",
                "".join(
                    json.dumps(row) + "\n"
                    for row in original
                    if row.get("payload", {}).get("type") != "task_started"
                ),
            ),
        ):
            with self.subTest(evidence=name):
                self.native_path.write_text(content)
                code, output, errors = self.public(
                    "--status", "--context", str(self.context)
                )
                self.assertEqual((0, ""), (code, errors))
                self.assertEqual("unknown", json.loads(output)["status"])
                code, _, errors = self.recover(self.replacement(name=name))
                self.assertEqual(1, code)
                self.assertEqual(
                    "round close blocked: terminal recovery: requires proven aborted owner, got unknown\n",
                    errors,
                )
                self.assertFalse(self.claim_path.exists())

    def test_original_admission_and_dispatch_identity_must_authenticate_the_abort(self):
        self.abort()
        admission = self.claim_path.parent / "admission.json"
        original_admission = admission.read_bytes()
        original_context = self.context.read_bytes()
        calls_path = self.records / "calls.json"
        original_calls = calls_path.read_bytes()
        for mutation, diagnostic in (
            (
                "foreign-admission-owner",
                "terminal recovery: aborted owner differs from admission",
            ),
            (
                "foreign-launch-context",
                "Codex calls require the launcher's own recorded argv; "
                + next_step(round_evidence.ROUTE_DECLARE),
            ),
            (
                "changed-original-instruction",
                "terminal recovery: original protected payload changed",
            ),
        ):
            with self.subTest(mutation=mutation):
                admission.write_bytes(original_admission)
                self.context.write_bytes(original_context)
                calls_path.write_bytes(original_calls)
                if mutation == "foreign-admission-owner":
                    changed = json.loads(original_admission)
                    changed["direct_launch_receipt"]["execution_owner"] = "foreign"
                    admission.write_text(json.dumps(changed))
                elif mutation == "foreign-launch-context":
                    changed = json.loads(original_calls)
                    argv = changed[0]["argv"]
                    argv[argv.index("--launch-context") + 1] = str(
                        self.records / "foreign.json"
                    )
                    calls_path.write_text(json.dumps(changed))
                else:
                    changed = json.loads(original_context)
                    changed["protected_dispatch"]["instruction"] = (
                        "Return a fabricated success."
                    )
                    self.context.write_text(json.dumps(changed))
                code, _, errors = self.recover(self.replacement(name=mutation))
                self.assertEqual(1, code)
                self.assertEqual(f"round close blocked: {diagnostic}\n", errors)
                self.assertFalse(self.claim_path.exists())
                admission.write_bytes(original_admission)
                self.context.write_bytes(original_context)
                calls_path.write_bytes(original_calls)

    def test_matching_live_transport_is_pending_and_foreign_process_is_unknown(self):
        self.abort()
        self.write_rows(self.native_rows()[:-1])
        native = json.loads((self.records / "calls.json").read_text())[0]["launcher"][
            "execution_runtime"
        ]
        born = datetime.fromisoformat("2099-01-01T00:00:00+00:00").astimezone()
        original_run = subprocess.run
        for name, observed_birth, binary, expected in (
            ("live", born, native["binary"], "pending"),
            ("old-process", born - timedelta(minutes=3), native["binary"], "unknown"),
            ("wrong-binary", born, "/unrelated/codex", "unknown"),
        ):
            with self.subTest(process=name):

                def observe(
                    argv, observed_birth=observed_birth, binary=binary, **kwargs
                ):
                    if argv[0] == "ps":
                        self.assertEqual(str(native["pid"]), argv[2])
                        output = (
                            observed_birth.strftime("%a %b %d %H:%M:%S %Y")
                            + f" {binary} app-server --listen stdio://\n"
                        )
                        return subprocess.CompletedProcess(argv, 0, output, "")
                    return original_run(argv, **kwargs)

                with patch.object(
                    terminal_recovery.subprocess, "run", side_effect=observe
                ):
                    code, output, errors = self.public(
                        "--status", "--context", str(self.context)
                    )
                    self.assertEqual((0, ""), (code, errors))
                    self.assertEqual(expected, json.loads(output)["status"])
                    code, _, errors = self.recover(self.replacement(name=name))
                    self.assertEqual(1, code)
                    self.assertEqual(
                        f"round close blocked: terminal recovery: requires proven aborted owner, got {expected}\n",
                        errors,
                    )
                    self.assertFalse(self.claim_path.exists())
