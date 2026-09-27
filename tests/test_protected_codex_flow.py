"""Public protected dispatch through a real subprocess protocol fixture, not a model."""

import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tests.test_codex_runtime import codex_runtime_fixture
from tests.test_launch_preconditions import verifier_launch_fixture
from tools import codex_thread, protected_codex, report_preflight, round_evidence
from tools.protected_runtime_record import validate_record_bytes
from tools.protected_workspace import ProtectedWorkspace


class ProtectedDispatchFlowTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        _, self.context = verifier_launch_fixture(self.directory)
        self.metadata = json.loads(self.context.read_text())
        self.root = Path(self.metadata["protected_dispatch"]["root"])
        self.binary = codex_runtime_fixture(self.directory / "runtime")
        self.tools = self.directory / "tools.json"
        self.tools.write_text(
            json.dumps([{"tool": "plumbrule_admission", "arguments": {}}])
        )
        self.environment = patch.dict(
            os.environ,
            {
                "PLUMBRULE_CODEX_BINARY": str(self.binary),
                "CODEX_FIXTURE_TOOLS": str(self.tools),
            },
        )
        self.environment.start()
        self.addCleanup(self.environment.stop)
        self.args = [
            "--task-class",
            "verification",
            "--orchestrator-runtime",
            "codex",
            "--launch-context",
            str(self.context),
            "--cd",
            str(self.root),
            "--model",
            "gpt-6-sol",
            "--effort",
            "ultra",
            "--log",
            str(self.directory / "events.jsonl"),
            "--timeout",
            "30",
        ]

    def launch(self):
        stdout, stderr = io.StringIO(), io.StringIO()
        # Boundary behavior is tested using real Codex/OS in test_protected_workspace.
        with (
            patch.object(
                ProtectedWorkspace, "readiness", return_value={"protocol_fixture": True}
            ),
            redirect_stdout(stdout),
            redirect_stderr(stderr),
        ):
            code = codex_thread.main(self.args)
        return code, stdout.getvalue(), stderr.getvalue()

    def test_generated_payload_reaches_fresh_owner_and_native_admission(self):
        code, stdout, stderr = self.launch()
        self.assertEqual(0, code, stderr)
        result = json.loads(stdout.splitlines()[-1])
        self.assertTrue(result["admission_established"])
        evidence = Path(result["protected_evidence"])
        self.assertEqual(
            [],
            validate_record_bytes(
                (evidence / "admission.json").read_text(), root=self.root
            ),
        )
        calls = round_evidence.read_calls(Path(self.metadata["calls"]))
        catalogue = json.loads((evidence / "catalogue.json").read_text())
        self.assertEqual(
            catalogue["runtime"], calls[0]["launcher"]["execution_runtime"]
        )
        messages = [
            json.loads(line)
            for line in (self.binary.parent / "fresh-messages.jsonl")
            .read_text()
            .splitlines()
        ]
        admitted = json.loads(
            next(row for row in messages if row.get("id") == "tool-0")["result"][
                "contentItems"
            ][0]["text"]
        )
        self.assertEqual(
            {
                "resolved_model": "gpt-6-sol",
                "resolved_effort": "ultra",
                "expected_base": self.metadata["protected_dispatch"]["expected_base"],
                "no_history_run_id": "thread-fixture",
                "execution_owner": "thread-fixture",
                "verdict_owner": "thread-fixture",
            },
            report_preflight.current_protected_envelope(
                "## Verification moment\n- **Protected admission:** "
                + admitted["report_envelope"]
            ),
        )
        methods = [row.get("method") for row in messages]
        self.assertLess(methods.index("model/list"), methods.index("thread/start"))
        start = next(
            row["params"] for row in messages if row.get("method") == "thread/start"
        )
        self.assertEqual("read-only", start["sandbox"])
        self.assertEqual(
            {"plumbrule_admission", "plumbrule_workspace"},
            {tool["name"] for tool in start["dynamicTools"]},
        )
        turn = next(
            row["params"] for row in messages if row.get("method") == "turn/start"
        )
        self.assertEqual(
            (evidence / "prompt.txt").read_text(), turn["input"][0]["text"]
        )

    def test_preexisting_daemon_cannot_borrow_updated_binary_identity(self):
        self.args += ["--socket", "/tmp/old-daemon.sock"]
        code, _, stderr = self.launch()
        self.assertEqual(1, code)
        self.assertIn("CODEX_RUNTIME_IDENTITY_UNAVAILABLE", stderr)
        self.assertFalse((self.binary.parent / "fresh-messages.jsonl").exists())

    def test_unavailable_required_pair_starts_no_thread(self):
        self.args[self.args.index("gpt-6-sol")] = "gpt-missing"
        code, _, stderr = self.launch()
        self.assertEqual(1, code)
        failure = stderr.removeprefix("delegated thread blocked: ").partition(":")[0]
        self.assertEqual(failure, "DELEGATED_MODEL_UNREACHABLE")
        messages = [
            json.loads(line)
            for line in (self.binary.parent / "fresh-messages.jsonl")
            .read_text()
            .splitlines()
        ]
        self.assertEqual(
            [row for row in messages if row.get("method") == "thread/start"], []
        )
        self.assertFalse(Path(self.metadata["calls"]).exists())

    def test_broker_refuses_cross_thread_and_caller_admission_objects(self):
        workspace = ProtectedWorkspace(
            self.root, self.metadata["protected_dispatch"]["expected_base"]
        )
        broker = protected_codex.AdmissionBroker(self.metadata, workspace)
        broker.thread_id = "fresh"
        with self.assertRaisesRegex(ValueError, "THREAD_MISMATCH"):
            broker.request(
                "item/tool/call",
                {"threadId": "other", "tool": "plumbrule_admission", "arguments": {}},
            )
        result = broker.request(
            "item/tool/call",
            {
                "threadId": "fresh",
                "tool": "plumbrule_admission",
                "arguments": {"record": {}},
            },
        )
        self.assertFalse(result["success"])
        self.assertIn("TAKES_NO_ARGUMENTS", result["contentItems"][0]["text"])
        result = broker.request(
            "item/tool/call",
            {
                "threadId": "fresh",
                "tool": "plumbrule_workspace",
                "arguments": {"action": "run-probes"},
            },
        )
        self.assertFalse(result["success"])
        self.assertIn("ADMISSION_REQUIRED", result["contentItems"][0]["text"])

    def test_partial_and_economy_coordinates_do_not_downgrade_owner(self):
        catalogue = {
            "runtime": {"version": "codex-cli 0.157.1"},
            "data": [
                {
                    "model": "gpt-6-luna",
                    "supportedReasoningEfforts": [{"reasoningEffort": "max"}],
                }
            ],
            "nextCursor": None,
        }
        with self.assertRaisesRegex(ValueError, "PAIR_INCOMPLETE"):
            protected_codex.protected_pair(self.metadata, catalogue, "gpt-6-sol", None)
        with self.assertRaisesRegex(ValueError, "REASONING_FLOOR"):
            protected_codex.protected_pair(
                self.metadata, catalogue, "gpt-6-luna", "max"
            )
