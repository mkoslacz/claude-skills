"""Public protected dispatch through a real subprocess protocol fixture, not a model."""

import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tests.test_codex_runtime import codex_runtime_fixture
from tests.test_launch_preconditions import verifier_launch_fixture
from tools import (
    lifecycle_paths,
    codex_thread,
    protected_codex,
    report_preflight,
    round_evidence,
    wave_driver,
)
from tools.protected_runtime_record import validate_record_bytes
from tools.protected_workspace import ProtectedWorkspace


TWO_CARD_GUIDE = """**Start profile:** default

### IMPL-1: standard card

**Reasoning tier:** standard

### IMPL-2: high card

**Reasoning tier:** high

## Execution plan

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: standard card** — IMPL-1 — files: `src/standard.py` — complexity: S — reasoning: standard
- **Agent 2 — Workstream B: high card** — IMPL-2 — files: `src/high.py` — complexity: S — reasoning: high
"""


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
            "gpt-6.3-astra",
            "--effort",
            "xhigh",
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

    def launch_without_fixture_preflight(self):
        with patch.object(protected_codex, "assert_verifier_readiness"):
            return self.launch()

    def configure_verify_request(self, fields):
        request = self.metadata["protected_dispatch"]
        request["instruction"] = (
            "/impl-verify docs/impl-guides/guide.md implementation-report.md"
        )
        envelope = request["envelope"]
        envelope["task_class"] = "independent verification"
        envelope["start_profile"] = "promoted"
        envelope.pop("reasoning_tier", None)
        envelope.pop("required_reasoning_tier", None)
        envelope.update(fields)
        self.context.write_text(json.dumps(self.metadata))

    def launch_with_guide(self, guide_text):
        request = self.metadata["protected_dispatch"]
        expected_base = request["expected_base"]
        guide_path = "docs/impl-guides/guide.md"
        original_blob_at = lifecycle_paths.blob_at
        guide_reads = []

        def read_blob(root, commit, path):
            # Only the admission broker's guide read sees the fixture guide; every
            # other reader (the dispatch binding among them) keeps the real bytes.
            caller = sys._getframe(1).f_globals.get("__name__")
            if (
                caller == protected_codex.__name__
                and commit == expected_base
                and path == guide_path
            ):
                guide_reads.append(("show", f"{commit}:{path}"))
                return guide_text.encode("utf-8")
            return original_blob_at(root, commit, path)

        with (
            patch.object(lifecycle_paths, "blob_at", new=read_blob),
            patch.object(
                wave_driver,
                "judgment_tier_fields",
                wraps=wave_driver.judgment_tier_fields,
            ) as derive,
        ):
            outcome = self.launch()
        return outcome, guide_reads, derive

    def test_capacity_limit_selection_uses_envelope_or_documented_defaults(self):
        from tools.protected_workspace import DEFAULT_CAPACITY_LIMITS, scratch

        self.assertEqual(DEFAULT_CAPACITY_LIMITS, protected_codex._capacity_limits({}))
        values = {
            "max_live_owners": 2,
            "max_managed_bytes": 500_000_000,
            "min_free_bytes": 50_000_000,
        }
        self.assertEqual(
            scratch.CapacityLimits(**values),
            protected_codex._capacity_limits({"capacity_limits": values}),
        )

    def test_oversized_protected_payload_starts_no_app_server(self):
        from tools.codex_runtime import TURN_INPUT_MAX_CHARS

        with patch.object(
            protected_codex.context_packet,
            "protected_payload",
            return_value=(b"x" * (TURN_INPUT_MAX_CHARS + 1), {}),
        ):
            code, _, stderr = self.launch()
        self.assertEqual(1, code)
        self.assertIn("CODEX_INPUT_TOO_LARGE", stderr)
        self.assertFalse((self.binary.parent / "fresh-messages.jsonl").exists())
        self.assertFalse(Path(self.metadata["calls"]).exists())
        self.assertFalse(Path(self.args[self.args.index("--log") + 1]).exists())

    def test_capacity_refusal_precedes_app_server_and_launch_record(self):
        with patch.object(
            ProtectedWorkspace,
            "capacity_readiness",
            side_effect=ValueError("PROTECTED_CAPACITY_UNAVAILABLE: fixture shortfall"),
        ):
            code, _, stderr = self.launch_without_fixture_preflight()
        self.assertEqual(1, code)
        self.assertIn("PROTECTED_CAPACITY_UNAVAILABLE", stderr)
        self.assertFalse((self.binary.parent / "fresh-messages.jsonl").exists())
        self.assertFalse(Path(self.metadata["calls"]).exists())
        self.assertFalse(Path(self.args[self.args.index("--log") + 1]).exists())

    def test_existing_launch_message_names_collection_and_fresh_retry_routes(self):
        Path(self.args[self.args.index("--log") + 1]).write_text("retained launch\n")
        code, _, stderr = self.launch_without_fixture_preflight()
        self.assertEqual(1, code)
        self.assertIn("--collect-native", stderr)
        self.assertIn("aborted, failed or unknown evidence", stderr)
        self.assertIn("same implementation report with a new launch context", stderr)
        self.assertFalse((self.binary.parent / "fresh-messages.jsonl").exists())

    def test_readiness_records_the_capacity_admission_and_workspace_limits(self):
        from tools.protected_workspace import DEFAULT_CAPACITY_LIMITS

        observed = {"estimate_bytes": 123_456, "free_bytes": 789_012}

        def capacity_readiness(workspace, limits):
            self.assertEqual(DEFAULT_CAPACITY_LIMITS, workspace.capacity_limits)
            self.assertEqual(DEFAULT_CAPACITY_LIMITS, limits)
            return observed

        with patch.object(
            ProtectedWorkspace, "capacity_readiness", new=capacity_readiness
        ):
            code, stdout, stderr = self.launch_without_fixture_preflight()
        self.assertEqual((0, ""), (code, stderr))
        evidence = Path(json.loads(stdout.splitlines()[-1])["protected_evidence"])
        readiness = json.loads((evidence / "readiness.json").read_text())
        self.assertEqual(
            DEFAULT_CAPACITY_LIMITS.as_dict(), readiness["capacity_limits"]
        )
        self.assertEqual(observed["estimate_bytes"], readiness["estimate_bytes"])
        self.assertEqual(observed["free_bytes"], readiness["free_bytes"])

    def assert_missing_verify_fields_refused(self, fields):
        self.configure_verify_request(fields)
        (code, _, stderr), _, _ = self.launch_with_guide(TWO_CARD_GUIDE)
        self.assertEqual(1, code)
        self.assertIn("PROTECTED_REASONING_TIER_REQUIRED", stderr)
        self.assertIn("reasoning_tier='standard'", stderr)
        self.assertIn("required_reasoning_tier='standard'", stderr)
        self.assertFalse((self.binary.parent / "fresh-messages.jsonl").exists())

    def test_protected_pair_requires_judgment_fields_for_independent_verification(self):
        metadata = json.loads(json.dumps(self.metadata))
        envelope = metadata["protected_dispatch"]["envelope"]
        envelope["task_class"] = "independent verification"
        envelope.pop("reasoning_tier", None)
        envelope.pop("required_reasoning_tier", None)
        catalogue = {
            "runtime": {"version": "codex-cli 0.157.1"},
            "data": [
                {
                    "model": "gpt-6.3-astra",
                    "supportedReasoningEfforts": [{"reasoningEffort": "xhigh"}],
                }
            ],
            "nextCursor": None,
        }
        with self.assertRaisesRegex(ValueError, "PROTECTED_REASONING_TIER_REQUIRED"):
            protected_codex.protected_pair(metadata, catalogue, None, None)
        envelope.update(reasoning_tier=None, required_reasoning_tier=None)
        with self.assertRaisesRegex(ValueError, "PROTECTED_REASONING_TIER_REQUIRED"):
            protected_codex.protected_pair(metadata, catalogue, None, None)

    def test_nonverification_pair_keeps_the_high_default(self):
        metadata = json.loads(json.dumps(self.metadata))
        envelope = metadata["protected_dispatch"]["envelope"]
        envelope["task_class"] = "probe"
        envelope.pop("reasoning_tier", None)
        envelope.pop("required_reasoning_tier", None)
        catalogue = {
            "runtime": {"version": "codex-cli 0.157.1"},
            "data": [
                {
                    "model": "gpt-6.3-astra",
                    "supportedReasoningEfforts": [{"reasoningEffort": "high"}],
                }
            ],
            "nextCursor": None,
        }
        self.assertEqual(
            ("gpt-6.3-astra", "high"),
            protected_codex.protected_pair(metadata, catalogue, None, None),
        )

    def test_impl_verify_refuses_missing_reasoning_tier_before_thread_creation(self):
        self.assert_missing_verify_fields_refused(
            {"required_reasoning_tier": "standard"}
        )

    def test_impl_verify_refuses_missing_required_reasoning_tier_before_thread_creation(
        self,
    ):
        self.assert_missing_verify_fields_refused({"reasoning_tier": "standard"})

    def test_impl_verify_refuses_mismatched_judgment_fields_before_thread_creation(
        self,
    ):
        self.configure_verify_request(
            {"reasoning_tier": "high", "required_reasoning_tier": "high"}
        )
        (code, _, stderr), _, _ = self.launch_with_guide(TWO_CARD_GUIDE)
        self.assertEqual(1, code)
        self.assertIn("PROTECTED_REASONING_TIER_MISMATCH", stderr)
        self.assertIn("reasoning_tier='standard'", stderr)
        self.assertIn("required_reasoning_tier='standard'", stderr)
        self.assertFalse((self.binary.parent / "fresh-messages.jsonl").exists())

    def test_impl_verify_refuses_guide_outside_source_tuple_before_thread_creation(
        self,
    ):
        self.configure_verify_request(
            {"reasoning_tier": "standard", "required_reasoning_tier": "standard"}
        )
        self.metadata["protected_dispatch"]["instruction"] = (
            "/impl-verify unbound-guide.md implementation-report.md"
        )
        self.context.write_text(json.dumps(self.metadata))
        code, _, stderr = self.launch()
        self.assertEqual(1, code)
        self.assertIn("PROTECTED_VERIFY_SOURCE_UNBOUND", stderr)
        self.assertFalse((self.binary.parent / "fresh-messages.jsonl").exists())

    def test_impl_verify_refuses_guide_different_from_report_results_before_thread_creation(
        self,
    ):
        self.configure_verify_request(
            {"reasoning_tier": "standard", "required_reasoning_tier": "standard"}
        )
        self.metadata["protected_dispatch"]["instruction"] = (
            "/impl-verify implementation-report.md implementation-report.md"
        )
        self.context.write_text(json.dumps(self.metadata))
        code, _, stderr = self.launch()
        self.assertEqual(1, code)
        self.assertIn("PROTECTED_VERIFY_GUIDE_MISMATCH", stderr)
        self.assertFalse((self.binary.parent / "fresh-messages.jsonl").exists())

    def test_impl_verify_derives_tier_from_attempted_subset_of_mixed_guide(self):
        guide = TWO_CARD_GUIDE
        self.configure_verify_request(
            {"reasoning_tier": "standard", "required_reasoning_tier": "standard"}
        )
        (code, stdout, stderr), guide_reads, derive = self.launch_with_guide(guide)
        self.assertEqual(0, code, stderr)
        self.assertTrue(json.loads(stdout.splitlines()[-1])["admission_established"])
        expected_read = (
            "show",
            f"{self.metadata['protected_dispatch']['expected_base']}:docs/impl-guides/guide.md",
        )
        self.assertTrue(guide_reads)
        self.assertEqual([expected_read] * len(guide_reads), guide_reads)
        derive.assert_called_once_with(guide, ["IMPL-1"])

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
                "resolved_model": "gpt-6.3-astra",
                "resolved_effort": "xhigh",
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
        workspace_tool = next(
            tool
            for tool in start["dynamicTools"]
            if tool["name"] == "plumbrule_workspace"
        )
        self.assertEqual(
            workspace_tool["inputSchema"]["properties"]["capabilities"]["items"][
                "enum"
            ],
            ["external-temporary-storage", "process-inspection"],
        )
        turn = next(
            row["params"] for row in messages if row.get("method") == "turn/start"
        )
        self.assertEqual(
            (evidence / "prompt.txt").read_text(), turn["input"][0]["text"]
        )

    @unittest.skipUnless(sys.platform == "darwin", "native macOS write boundary")
    def test_generated_dispatch_runs_ordinary_measurement_after_admission(self):
        command = [
            sys.executable,
            "-I",
            "-B",
            "-c",
            """import json, os, pathlib, subprocess, sys, tempfile
cwd = pathlib.Path.cwd().resolve()
with tempfile.TemporaryDirectory() as temporary:
    temporary_path = pathlib.Path(temporary).resolve()
    assert not temporary_path.is_relative_to(cwd)
    (temporary_path / 'reading.txt').write_text('native temporary reading')
    reading = (temporary_path / 'reading.txt').read_text()
    git = subprocess.run(['git', '-C', str(temporary_path), 'rev-parse', '--show-toplevel'],
                         capture_output=True, text=True)
    assert git.returncode != 0, git.stdout
cache = pathlib.Path(os.environ['XDG_CACHE_HOME']).resolve()
assert cache.is_relative_to(cwd)
cache.mkdir(parents=True, exist_ok=True)
(cache / 'reading.txt').write_text('native cache reading')
build = cwd / 'measurement-build'
build.mkdir()
(build / 'reading.txt').write_text('native build reading')
try:
    (pathlib.Path(sys.argv[1]) / 'measurement-source-write').write_text('forbidden')
except PermissionError:
    source_write_denied = True
else:
    source_write_denied = False
assert source_write_denied
print(json.dumps({'reading': reading, 'cache': str(cache), 'cwd': str(cwd),
                  'build': (build / 'reading.txt').read_text(),
                  'source_write_denied': source_write_denied}))
""",
            str(self.root),
        ]
        arguments = {
            "action": "run-measurement",
            "kind": "acceptance",
            "command": command,
            "capabilities": ["external-temporary-storage"],
            "max_live_owners": 4,
            "max_managed_bytes": 100_000_000,
            "min_free_bytes": 1,
            "timeout": 15,
            "max_output_bytes": 16_384,
        }
        self.metadata["protected_dispatch"]["envelope"]["capacity_limits"] = {
            "max_live_owners": arguments["max_live_owners"],
            "max_managed_bytes": arguments["max_managed_bytes"],
            "min_free_bytes": arguments["min_free_bytes"],
        }
        self.context.write_text(json.dumps(self.metadata))
        self.tools.write_text(
            json.dumps(
                [
                    {"tool": "plumbrule_admission", "arguments": {}},
                    {"tool": "plumbrule_workspace", "arguments": arguments},
                ]
            )
        )
        code, stdout, stderr = self.launch_without_fixture_preflight()
        self.assertEqual(0, code, stderr)
        launched = json.loads(stdout.splitlines()[-1])
        self.assertTrue(launched["admission_established"])
        messages = [
            json.loads(line)
            for line in (self.binary.parent / "fresh-messages.jsonl")
            .read_text()
            .splitlines()
        ]
        response = next(row for row in messages if row.get("id") == "tool-1")["result"]
        self.assertTrue(response["success"], response)
        observed = json.loads(response["contentItems"][0]["text"])
        evidence = observed["evidence"]
        self.assertEqual("protected-measurement-v1", evidence["schema"])
        self.assertEqual(evidence["capabilities"], ["external-temporary-storage"])
        self.assertEqual("acceptance", evidence["kind"])
        self.assertEqual("thread-fixture", evidence["measurement_owner"])
        self.assertEqual(command, evidence["command"])
        self.assertEqual(
            self.metadata["protected_dispatch"]["expected_base"],
            evidence["expected_base"],
        )
        self.assertEqual(evidence, json.loads(Path(observed["path"]).read_text()))
        native = evidence["measurement_result"]
        self.assertEqual(0, native["returncode"], native["stderr"])
        self.assertEqual("", native["stderr"])
        self.assertFalse(native["timed_out"])
        self.assertFalse(native["output_limit_exceeded"])
        reading = json.loads(native["stdout"])
        self.assertEqual("native temporary reading", reading["reading"])
        self.assertEqual("native build reading", reading["build"])
        self.assertTrue(reading["source_write_denied"])
        self.assertEqual(Path(evidence["cwd"]).resolve(), Path(reading["cwd"]))
        self.assertTrue(evidence["capacity_admission"]["admitted"])
        self.assertTrue(evidence["snapshot_integrity"]["unchanged"])
        self.assertTrue(evidence["measurement_valid"])
        self.assertTrue(evidence["external_temp_placement"]["outside_git"])
        self.assertGreater(evidence["external_temp_resource_identity"]["inode"], 0)
        self.assertTrue(evidence["owner_closeout"]["resource_path_absent"])
        self.assertFalse(evidence["reusable_gate_record"])
        self.assertEqual(1, evidence["child_start_count"])
        for key in ("lease_absent", "registration_absent", "path_absent"):
            self.assertTrue(evidence["owner_closeout"][key], evidence["owner_closeout"])
        self.assertFalse(Path(evidence["cwd"]).exists())
        self.assertFalse((self.root / "measurement-source-write").exists())

    def test_model_call_with_capacity_limits_different_from_launch_is_refused(self):
        pinned = {
            "max_live_owners": 2,
            "max_managed_bytes": 500_000_000,
            "min_free_bytes": 50_000_000,
        }
        self.metadata["protected_dispatch"]["envelope"]["capacity_limits"] = pinned
        self.context.write_text(json.dumps(self.metadata))
        self.tools.write_text(
            json.dumps(
                [
                    {"tool": "plumbrule_admission", "arguments": {}},
                    {
                        "tool": "plumbrule_workspace",
                        "arguments": {
                            "action": "run-measurement",
                            "kind": "acceptance",
                            "command": [sys.executable, "-c", "pass"],
                            "capabilities": [],
                            "max_live_owners": 1,
                            "max_managed_bytes": 1_000_000_000,
                            "min_free_bytes": 100_000_000,
                            "timeout": 5,
                            "max_output_bytes": 16_384,
                        },
                    },
                ]
            )
        )
        with patch.object(
            ProtectedWorkspace,
            "capacity_readiness",
            return_value={"estimate_bytes": 1, "free_bytes": 100},
        ):
            code, _, stderr = self.launch_without_fixture_preflight()
        self.assertEqual((0, ""), (code, stderr))
        messages = [
            json.loads(line)
            for line in (self.binary.parent / "fresh-messages.jsonl")
            .read_text()
            .splitlines()
        ]
        response = next(row for row in messages if row.get("id") == "tool-1")["result"]
        self.assertFalse(response["success"])
        self.assertEqual(
            {
                "error": "run-measurement capacity limits differ from the pinned "
                "workspace limits"
            },
            json.loads(response["contentItems"][0]["text"]),
        )

    def test_preexisting_daemon_cannot_borrow_updated_binary_identity(self):
        self.args += ["--socket", "/tmp/old-daemon.sock"]
        code, _, stderr = self.launch()
        self.assertEqual(1, code)
        self.assertIn("CODEX_RUNTIME_IDENTITY_UNAVAILABLE", stderr)
        self.assertFalse((self.binary.parent / "fresh-messages.jsonl").exists())

    def test_unavailable_required_pair_starts_no_thread(self):
        self.args[self.args.index("gpt-6.3-astra")] = "gpt-missing"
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

    # Retain the original regression ID. The current policy must satisfy automatic standard judgment owner uses astra at the runtime floor.
    def test_automatic_standard_judgment_owner_uses_sol_at_the_runtime_floor(self):
        envelope = self.metadata["protected_dispatch"]["envelope"]
        envelope.update(reasoning_tier="standard", start_profile="promoted")
        self.context.write_text(json.dumps(self.metadata))
        for flag in ("--model", "--effort"):
            index = self.args.index(flag)
            del self.args[index : index + 2]
        code, stdout, stderr = self.launch()
        self.assertEqual(0, code, stderr)
        evidence = Path(json.loads(stdout.splitlines()[-1])["protected_evidence"])
        admission = json.loads((evidence / "admission.json").read_text())
        self.assertEqual("gpt-6.3-astra", admission["verifier_resolved_model"])
        self.assertEqual("high", admission["verifier_resolved_effort"])

    # Retain the original regression ID. The current policy must satisfy explicit astra high meets the judgment floor.
    def test_explicit_sol_meets_the_judgment_floor(self):
        self.args[self.args.index("xhigh")] = "high"
        code, stdout, stderr = self.launch()
        self.assertEqual((0, ""), (code, stderr))
        evidence = Path(json.loads(stdout.splitlines()[-1])["protected_evidence"])
        admission = json.loads((evidence / "admission.json").read_text())
        self.assertEqual("gpt-6.3-astra", admission["verifier_resolved_model"])

    def test_the_admission_broker_refuses_a_pair_the_launch_floor_let_through(self):
        # LCR-03: `protected_pair` floors the launch, but the broker is what mints the
        # canonical admission, so it floors the native pair against the launch context
        # itself. Here the launch floor is bypassed and a Luna owner reaches the broker.
        with patch.object(
            protected_codex, "protected_pair", return_value=("gpt-6-luna", "max")
        ):
            code, stdout, stderr = self.launch()
        # Measured: the refusal is the admission tool's answer, not the launch's exit.
        self.assertEqual((0, ""), (code, stderr))
        launched = json.loads(stdout.splitlines()[-1])
        self.assertFalse(launched["admission_established"])
        self.assertFalse(
            (Path(launched["protected_evidence"]) / "admission.json").exists()
        )
        messages = [
            json.loads(line)
            for line in (self.binary.parent / "fresh-messages.jsonl")
            .read_text()
            .splitlines()
        ]
        response = next(row for row in messages if row.get("id") == "tool-0")["result"]
        self.assertFalse(response["success"], response)
        self.assertEqual(
            {
                "error": "native verifier pair gpt-6-luna/max is below the protected "
                "judgment floor high/default: expected one of gpt-6.3-astra/high, "
                "gpt-6.3-astra/xhigh"
            },
            json.loads(response["contentItems"][0]["text"]),
        )

    # Retain the original regression ID. The current policy must satisfy missing astra does not fall back to available sol.
    def test_missing_sol_does_not_fall_back_to_available_astra(self):
        pages = self.directory / "without-astra.json"
        pages.write_text(
            json.dumps(
                [
                    {
                        "data": [
                            {
                                "model": "gpt-6.2-sol",
                                "supportedReasoningEfforts": [
                                    {"reasoningEffort": "xhigh"}
                                ],
                            }
                        ],
                        "nextCursor": None,
                    }
                ]
            )
        )
        for flag in ("--model", "--effort"):
            index = self.args.index(flag)
            del self.args[index : index + 2]
        with patch.dict(os.environ, {"CODEX_FIXTURE_PAGES": str(pages)}):
            code, _, stderr = self.launch()
        self.assertEqual(1, code)
        self.assertEqual(
            "delegated thread blocked: DELEGATED_PAIR_UNRESOLVED: "
            "advisory model 'gpt-6.3-astra' is not uniquely present in model/list\n",
            stderr,
        )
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

    def test_luna_and_submaximum_effort_do_not_downgrade_owner(self):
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
            protected_codex.protected_pair(
                self.metadata, catalogue, "gpt-6.3-astra", None
            )
        with self.assertRaisesRegex(ValueError, "REASONING_FLOOR"):
            protected_codex.protected_pair(
                self.metadata, catalogue, "gpt-6-luna", "max"
            )
        catalogue["data"] = [
            {
                "model": "gpt-6.3-astra",
                "supportedReasoningEfforts": [
                    {"reasoningEffort": "low"},
                    {"reasoningEffort": "high"},
                    {"reasoningEffort": "xhigh"},
                ],
            }
        ]
        with self.assertRaisesRegex(ValueError, "REASONING_FLOOR"):
            protected_codex.protected_pair(
                self.metadata, catalogue, "gpt-6.3-astra", "low"
            )

    def test_the_fast_tier_effort_split_leaves_the_judgment_floor_unchanged(self):
        # Luna runs `economy` at `high` and `standard` at `max`; the judgment owner
        # resolves Astra high, admits explicit Astra xhigh and refuses a
        # Luna pair as below the floor.
        def row(model, *efforts):
            return {
                "model": model,
                "supportedReasoningEfforts": [
                    {"reasoningEffort": effort} for effort in efforts
                ],
            }

        catalogue = {
            "runtime": {"version": "codex-cli 0.160.0"},
            "data": [
                row("gpt-6-luna", "low", "medium", "high", "xhigh", "max"),
                row("gpt-6.2-sol", "low", "medium"),
                row("gpt-6.3-astra", "high", "xhigh"),
            ],
            "nextCursor": None,
        }
        metadata = json.loads(json.dumps(self.metadata))
        envelope = metadata["protected_dispatch"]["envelope"]
        envelope.update(
            task_class="independent verification",
            reasoning_tier="standard",
            required_reasoning_tier="standard",
            start_profile="default",
        )
        envelope.pop("model", None)
        envelope.pop("effort", None)
        self.assertEqual(
            [
                protected_codex.protected_pair(metadata, catalogue, None, None),
                protected_codex.protected_pair(
                    metadata, catalogue, "gpt-6.3-astra", "xhigh"
                ),
            ],
            [("gpt-6.3-astra", "high"), ("gpt-6.3-astra", "xhigh")],
        )
        with self.assertRaisesRegex(ValueError, "REASONING_FLOOR"):
            protected_codex.protected_pair(metadata, catalogue, "gpt-6-luna", "high")

    # Retain the original regression ID. The current policy must satisfy judged promoted route uses astra xhigh and standard routes use astra high.
    def test_judged_promoted_route_keeps_astra_and_standard_routes_use_sol(
        self,
    ):
        # The floor is the strongest envelope field over the runtime's high/default minimum.
        def row(model):
            return {
                "model": model,
                "supportedReasoningEfforts": [
                    {"reasoningEffort": "high"},
                    {"reasoningEffort": "xhigh"},
                ],
            }

        catalogue = {
            "runtime": {"version": "codex-cli 0.157.1"},
            "data": [row("gpt-6.3-astra"), row("gpt-6.2-sol")],
            "nextCursor": None,
        }
        for fields, expected in (
            (
                {"reasoning_tier": "standard", "start_profile": "default"},
                ("gpt-6.3-astra", "high"),
            ),
            (
                {"reasoning_tier": "standard", "start_profile": "promoted"},
                ("gpt-6.3-astra", "high"),
            ),
            (
                {"reasoning_tier": "high", "start_profile": "default"},
                ("gpt-6.3-astra", "high"),
            ),
            (
                {"reasoning_tier": "high", "start_profile": "promoted"},
                ("gpt-6.3-astra", "xhigh"),
            ),
            (
                {
                    "reasoning_tier": "high",
                    "required_reasoning_tier": "standard",
                    "start_profile": "default",
                },
                ("gpt-6.3-astra", "high"),
            ),
            (
                {
                    "reasoning_tier": "standard",
                    "required_reasoning_tier": "high",
                    "start_profile": "promoted",
                },
                ("gpt-6.3-astra", "xhigh"),
            ),
        ):
            metadata = json.loads(json.dumps(self.metadata))
            envelope = metadata["protected_dispatch"]["envelope"]
            for stale in (
                "model",
                "effort",
                "reasoning_tier",
                "required_reasoning_tier",
                "start_profile",
            ):
                envelope.pop(stale, None)
            envelope.update(fields)
            with self.subTest(fields=fields):
                self.assertEqual(
                    expected,
                    protected_codex.protected_pair(metadata, catalogue, None, None),
                )
                self.assertEqual(
                    expected,
                    protected_codex.protected_pair(metadata, catalogue, *expected),
                )
                lower = (
                    ("gpt-6.3-astra", "high")
                    if expected[1] == "xhigh"
                    else ("gpt-6.2-sol", "high")
                )
                with self.assertRaisesRegex(ValueError, "PROTECTED_REASONING_FLOOR: "):
                    protected_codex.protected_pair(metadata, catalogue, *lower)

    def test_an_invalid_tier_field_refuses_whichever_field_carries_it(self):
        catalogue = {
            "runtime": {"version": "codex-cli 0.157.1"},
            "data": [],
            "nextCursor": None,
        }
        for fields in (
            {"reasoning_tier": "economy"},
            {"reasoning_tier": "high", "required_reasoning_tier": "economy"},
            {"reasoning_tier": "high", "start_profile": "inherited"},
        ):
            metadata = json.loads(json.dumps(self.metadata))
            envelope = metadata["protected_dispatch"]["envelope"]
            for stale in (
                "model",
                "effort",
                "required_reasoning_tier",
                "start_profile",
            ):
                envelope.pop(stale, None)
            envelope.update(fields)
            with (
                self.subTest(fields=fields),
                self.assertRaisesRegex(ValueError, "PROTECTED_REASONING_FLOOR_INVALID"),
            ):
                protected_codex.protected_pair(metadata, catalogue, None, None)
