"""Real sandbox and managed-lifecycle checks for the protected host broker."""

from __future__ import annotations

import json
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import tests
from references import scratch_workspace as scratch
from tests.gate_scope import E2E_LEVEL, test_level
from tools import evidence_retention, protected_workspace
from tools.protected_workspace import (
    DEFAULT_CAPACITY_LIMITS,
    DYNAMIC_TOOLS,
    PROMPT_BRIDGE,
    ProtectedWorkspace,
    ProtectedWorkspaceError,
    TOOL_NAME,
    assert_external_paths,
)


@test_level(E2E_LEVEL)
class ProtectedWorkspaceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="protected-workspace-test-")
        self.base = Path(self.temporary.name).resolve()
        self.root = self.base / "source"
        self.root.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "Workspace test")
        self.git("config", "user.email", "workspace@example.invalid")
        (self.root / "value.py").write_text("VALUE = 1\n")
        # These assertions execute in the actual managed child sandbox. They
        # exercise writes independently of any mock or probe return payload.
        (self.root / "test_value.py").write_text(
            "import unittest\nfrom pathlib import Path\nfrom value import VALUE\n"
            "class Check(unittest.TestCase):\n"
            " def test_value(self):\n"
            "  Path('inside-child').write_text('allowed')\n"
            f"  for value in {str([str(self.root / 'source-write'), str(self.root / '.git/config'), str(self.base / 'outside-write')])}:\n"
            "   with self.assertRaises(PermissionError):\n"
            "    Path(value).write_text('denied')\n"
            "  self.assertEqual(VALUE, 1)\n"
        )
        (self.root / "probe.json").write_text(
            json.dumps(
                {
                    "probes": [
                        {
                            "probe_id": "PROBE-1",
                            "target_path": "value.py",
                            "payload_old": "VALUE = 1\n",
                            "payload_new": "VALUE = 2\n",
                            "command": f"{sys.executable} -m unittest -v test_value",
                            "predicted_reddened_tests": ["test_value"],
                        }
                    ]
                }
            )
        )
        self.git("add", ".")
        self.git("commit", "-qm", "fixture")
        self.head = self.git("rev-parse", "HEAD")
        self.workspace = ProtectedWorkspace(
            self.root, self.head, self.base / "evidence"
        )

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def git(self, *args: str) -> str:
        return subprocess.run(
            ["git", "-C", str(self.root), *args],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()

    def probe(self) -> dict[str, object]:
        return {
            "action": "run-probes",
            "specs": ["probe.json"],
            **self.workspace.capacity_limits.as_dict(),
            "timeout": 60,
        }

    def test_measurement_capability_schema_is_explicit_and_closed(self) -> None:
        """The generated public tool exposes only the two measured capabilities."""
        schema = DYNAMIC_TOOLS[0]["inputSchema"]
        self.assertIsInstance(schema, dict)
        properties = schema["properties"]
        self.assertEqual(
            properties["capabilities"],
            {
                "type": "array",
                "uniqueItems": True,
                "items": {
                    "type": "string",
                    "enum": [
                        "external-temporary-storage",
                        "process-inspection",
                    ],
                },
            },
        )
        self.assertIn("external-temporary-storage", PROMPT_BRIDGE)
        self.assertIn("process-inspection", PROMPT_BRIDGE)
        self.assertIn("only the exact `/bin/ps` child", PROMPT_BRIDGE)
        self.assertIn("max_live_owners=1", PROMPT_BRIDGE)
        self.assertIn("max_managed_bytes=1,000,000,000", PROMPT_BRIDGE)
        self.assertIn("min_free_bytes=100,000,000", PROMPT_BRIDGE)

    def test_invalid_measurement_capabilities_refuse_before_allocation(self) -> None:
        """Unknown, malformed and duplicate capabilities are rejected before a lease."""
        self.workspace.mark_admitted()
        command = [sys.executable, "-c", "raise SystemExit(0)"]
        request = {
            "action": "run-measurement",
            "kind": "reading",
            "command": command,
            **self.workspace.capacity_limits.as_dict(),
            "timeout": 1,
            "max_output_bytes": 1024,
        }
        with mock.patch.object(scratch.ScratchWorkspace, "_allocate") as allocate:
            for value in (
                ["unknown"],
                ["process-inspection", "process-inspection"],
                "process-inspection",
                None,
            ):
                with (
                    self.subTest(capabilities=value),
                    self.assertRaisesRegex(
                        ProtectedWorkspaceError, "measurement capabilities"
                    ),
                ):
                    self.workspace.handle(TOOL_NAME, {**request, "capabilities": value})
            allocate.assert_not_called()

    def test_requires_admission_and_rejects_authority_overrides(self) -> None:
        with self.assertRaisesRegex(ProtectedWorkspaceError, "ADMISSION_REQUIRED"):
            self.workspace.handle(TOOL_NAME, self.probe())
        for key, value in (
            ("root", "/tmp"),
            ("ref", "0" * 40),
            ("owner", "worker:writer"),
            ("overlays", ["value.py"]),
            ("command", "true"),
        ):
            with self.subTest(key=key), self.assertRaises(ProtectedWorkspaceError):
                self.workspace.handle(TOOL_NAME, {**self.probe(), key: value})
        with self.assertRaises(ProtectedWorkspaceError):
            self.workspace.handle("shell", {"action": "audit"})
        with self.assertRaises(ProtectedWorkspaceError):
            self.workspace.handle(TOOL_NAME, {"action": "delete"})

    def test_drafts_do_not_overwrite_evidence_or_source(self) -> None:
        evidence = self.workspace.save_evidence("admission.json", {"authentic": True})
        self.assertEqual(Path(evidence["path"]).read_text(), '{"authentic":true}\n')
        with self.assertRaises(FileExistsError):
            self.workspace.save_evidence("admission.json", {"forged": True})
        with self.assertRaises(ProtectedWorkspaceError):
            self.workspace.save_evidence("../source/value.py", {})
        draft = self.workspace.handle(
            TOOL_NAME, {"action": "save-report", "text": "draft"}
        )
        self.assertEqual(Path(draft["path"]).read_text(), "draft")
        self.assertEqual(
            json.loads(Path(evidence["path"]).read_text()), {"authentic": True}
        )
        self.assertEqual(self.git("status", "--porcelain"), "")
        for content in (None, "", "x" * (4 * 1024 * 1024 + 1)):
            with (
                self.subTest(content_type=type(content)),
                self.assertRaises(ProtectedWorkspaceError),
            ):
                self.workspace.handle(
                    TOOL_NAME, {"action": "save-report", "text": content}
                )

    def test_symlink_and_replaced_evidence_directories_refuse(self) -> None:
        target = self.base / "outside"
        target.write_text("untouched")
        (self.workspace.evidence_dir / "admission.json").symlink_to(target)
        with self.assertRaises(FileExistsError):
            self.workspace.save_evidence("admission.json", {})
        self.assertEqual(target.read_text(), "untouched")
        original = self.workspace.evidence_dir
        original.rename(self.base / "old-evidence")
        original.symlink_to(self.base / "old-evidence", target_is_directory=True)
        with self.assertRaisesRegex(ProtectedWorkspaceError, "replaced"):
            self.workspace.handle(TOOL_NAME, {"action": "save-report", "text": "draft"})

    def test_changed_or_dirty_source_refuses(self) -> None:
        (self.root / "value.py").write_text("VALUE = 3\n")
        with self.assertRaisesRegex(ProtectedWorkspaceError, "SOURCE_DIRTY"):
            self.workspace.mark_admitted()
        refusal = self.workspace.handle(
            TOOL_NAME, {"action": "save-report", "text": "pre-admission refusal draft"}
        )
        self.assertTrue(Path(refusal["path"]).is_file())
        self.git("add", ".")
        self.git("commit", "-qm", "changed")
        with self.assertRaisesRegex(ProtectedWorkspaceError, "HEAD_CHANGED"):
            self.workspace.handle(TOOL_NAME, {"action": "audit"})

    def test_invalid_probe_inputs_refuse_before_allocation(self) -> None:
        self.workspace.mark_admitted()
        for change in (
            {"specs": []},
            {"specs": [2]},
            {"specs": ["../escape"]},
            {"timeout": float("inf")},
            {"timeout": -1},
            {"timeout": True},
            {"max_live_owners": 0},
        ):
            with (
                self.subTest(change=change),
                self.assertRaises((ValueError, scratch.ScratchWorkspaceError)),
            ):
                self.workspace.handle(TOOL_NAME, {**self.probe(), **change})
        missing = self.probe()
        del missing["min_free_bytes"]
        with self.assertRaisesRegex(ProtectedWorkspaceError, "capacity"):
            self.workspace.handle(TOOL_NAME, missing)
        self.assertTrue(scratch.audit_workspace(self.root).is_ok(assert_clean=True))

    def test_run_actions_refuse_capacity_limits_outside_the_host_pin(self) -> None:
        self.workspace.mark_admitted()
        probe = self.probe()
        probe["min_free_bytes"] = int(probe["min_free_bytes"]) + 1
        with (
            mock.patch.object(scratch, "_run_probes") as run_probes,
            self.assertRaisesRegex(ProtectedWorkspaceError, "pinned workspace limits"),
        ):
            self.workspace.handle(TOOL_NAME, probe)
        run_probes.assert_not_called()

        measurement = {
            "action": "run-measurement",
            "kind": "reading",
            "command": [sys.executable, "-c", "raise SystemExit(0)"],
            **self.workspace.capacity_limits.as_dict(),
            "timeout": 1,
            "max_output_bytes": 1024,
        }
        measurement["max_managed_bytes"] = int(measurement["max_managed_bytes"]) + 1
        with (
            mock.patch.object(scratch.ScratchWorkspace, "_validate_child_command"),
            self.assertRaisesRegex(ProtectedWorkspaceError, "pinned workspace limits"),
        ):
            self.workspace.handle(TOOL_NAME, measurement)

    def test_capacity_readiness_measures_checkout_and_free_reserve(self) -> None:
        limits = scratch.CapacityLimits(1, 10**12, 1)
        admitted = self.workspace.capacity_readiness(limits)
        self.assertGreater(admitted["estimate_bytes"], 0)
        self.assertGreaterEqual(
            admitted["free_bytes"], admitted["estimate_bytes"] + limits.min_free_bytes
        )
        self.assertEqual(self.workspace.capacity_limits, DEFAULT_CAPACITY_LIMITS)

        required = (
            limits.max_live_owners * admitted["estimate_bytes"] + limits.min_free_bytes
        )
        with mock.patch.object(scratch, "_free_bytes", return_value=required):
            at_boundary = self.workspace.capacity_readiness(limits)
        self.assertEqual(at_boundary["free_bytes"], required)

        full_reserve = scratch.CapacityLimits(
            limits.max_live_owners, limits.max_managed_bytes, admitted["free_bytes"]
        )
        with (
            mock.patch.object(
                scratch, "_free_bytes", return_value=admitted["free_bytes"]
            ),
            self.assertRaisesRegex(
                ProtectedWorkspaceError, "PROTECTED_CAPACITY_UNAVAILABLE"
            ),
        ):
            self.workspace.capacity_readiness(full_reserve)

    def test_gate_wait_and_class_are_independent_of_the_command_timeout(self) -> None:
        lock = protected_workspace.host_gate_lock
        self.workspace.mark_admitted()
        request = {
            "action": "run-measurement",
            "kind": "gate",
            "command": ["node", "--test"],
            **self.workspace.capacity_limits.as_dict(),
            "timeout": 180,
            "max_output_bytes": 1024,
        }
        with (
            mock.patch.dict(os.environ, {lock.WAIT_ENVIRONMENT: ""}),
            mock.patch.object(lock, "hold") as held,
            mock.patch(
                "tools.managed_measurement.run_measurement",
                return_value={
                    "measurement_result": {"stdout": "", "stderr": "", "returncode": 0},
                    "measurement_valid": True,
                },
            ) as run,
        ):
            for kind, command, timeout, lane in (
                ("gate", ["node", "--test"], 180, "light"),
                ("acceptance", ["swift", "test"], 300, "heavy"),
                ("gate", ["python3", "-m", "unittest"], 7200, "medium"),
            ):
                explicit = {} if lane == "heavy" else {"lock_class": lane}
                self.workspace.handle(
                    TOOL_NAME,
                    {
                        **request,
                        "kind": kind,
                        "command": command,
                        "timeout": timeout,
                        **explicit,
                    },
                )
                self.assertEqual(
                    held.call_args.kwargs,
                    {
                        "wait_seconds": max(timeout, lock.DEFAULT_WAIT_SECONDS),
                        "lock_class": lane,
                    },
                )
                self.assertEqual(run.call_args.kwargs["timeout"], timeout)
            os.environ[lock.WAIT_ENVIRONMENT] = "2.5"
            self.workspace.handle(TOOL_NAME, request)
            self.assertEqual(held.call_args.kwargs["wait_seconds"], 2.5)
            for invalid in ("-1", "nan", "forever"):
                os.environ[lock.WAIT_ENVIRONMENT] = invalid
                with self.assertRaisesRegex(
                    ProtectedWorkspaceError, "measurement did not run"
                ):
                    self.workspace.handle(TOOL_NAME, request)
            with self.assertRaisesRegex(
                ProtectedWorkspaceError, "lock_class must be light, medium or heavy"
            ):
                self.workspace.handle(TOOL_NAME, {**request, "lock_class": "auto"})
            self.assertEqual(run.call_count, 4)
        self.assertEqual(
            DYNAMIC_TOOLS[0]["inputSchema"]["properties"]["lock_class"],
            {"enum": ["light", "medium", "heavy"]},
        )

    def test_workspace_accepts_host_pinned_capacity_limits(self) -> None:
        limits = scratch.CapacityLimits(2, 2_000_000_000, 250_000_000)
        workspace = ProtectedWorkspace(
            self.root,
            self.head,
            self.base / "evidence-custom-limits",
            capacity_limits=limits,
        )
        self.assertEqual(workspace.capacity_limits, limits)
        workspace.mark_admitted()
        evidence = {"path": "mock evidence", "sha256": "0" * 64}
        probe = self.probe()
        probe.update(limits.as_dict())
        measurement = {
            "action": "run-measurement",
            "kind": "reading",
            "command": [sys.executable, "-c", "pass"],
            **limits.as_dict(),
            "timeout": 1,
            "max_output_bytes": 1024,
        }
        with (
            mock.patch.object(
                scratch, "_run_probes", return_value=(0, {})
            ) as run_probes,
            mock.patch(
                "tools.managed_measurement.run_measurement",
                return_value={
                    "measurement_result": {
                        "stdout": "",
                        "stderr": "",
                        "returncode": 0,
                    },
                    "measurement_valid": True,
                },
            ) as run_measurement,
            mock.patch.object(scratch.ScratchWorkspace, "_validate_child_command"),
            mock.patch.object(workspace, "_save", return_value=evidence),
        ):
            probe_result = workspace.handle(TOOL_NAME, probe)
            measurement_result = workspace.handle(TOOL_NAME, measurement)
        self.assertEqual(probe_result["exit_code"], 0)
        self.assertEqual(measurement_result["exit_code"], 0)
        run_probes.assert_called_once()
        run_measurement.assert_called_once()

    @unittest.skipUnless(sys.platform == "darwin", "native boundary is macOS-only")
    def test_real_managed_probe_allocates_sandboxes_and_cleans(self) -> None:
        self.workspace.mark_admitted()
        before_config = (self.root / ".git/config").read_bytes()
        result = self.workspace.handle(TOOL_NAME, self.probe())
        self.assertEqual(result["exit_code"], 0, result)
        self.assertEqual(result["evidence"]["owner"], self.workspace.owner)
        self.assertTrue(result["evidence"]["allocation_created"])
        self.assertTrue(scratch.audit_workspace(self.root).is_ok(assert_clean=True))
        self.assertEqual((self.root / ".git/config").read_bytes(), before_config)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertFalse((self.base / "outside-write").exists())
        audit = self.workspace.handle(TOOL_NAME, {"action": "audit"})
        self.assertEqual(audit["managed_registered_count"], 0)

    @unittest.skipUnless(sys.platform == "darwin", "native boundary is macOS-only")
    def test_independent_generated_spec_runs_without_source_write(self) -> None:
        self.workspace.mark_admitted()
        content = (
            (self.root / "probe.json")
            .read_text()
            .replace("PROBE-1", "PROBE-INDEPENDENT")
        )
        arguments = self.probe()
        del arguments["specs"]
        arguments["spec_documents"] = {"verifier/new-probe.json": content}
        result = self.workspace.handle(TOOL_NAME, arguments)
        self.assertEqual(result["exit_code"], 0, result)
        generated = result["evidence"]["generated_specs"]["verifier/new-probe.json"]
        self.assertEqual(generated["text"], content)
        self.assertEqual(
            generated["sha256"], hashlib.sha256(content.encode()).hexdigest()
        )
        self.assertEqual(generated["byte_count"], len(content.encode()))
        self.assertFalse((self.root / "verifier").exists())
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertTrue(scratch.audit_workspace(self.root).is_ok(assert_clean=True))

    def test_generated_specs_do_not_overwrite_sources_or_bypass_validation(
        self,
    ) -> None:
        self.workspace.mark_admitted()
        content = (self.root / "probe.json").read_text()
        for path, document in (
            ("probe.json", content),
            ("new-probe.json", "invalid json"),
        ):
            with self.subTest(path=path):
                result = self.workspace.handle(
                    TOOL_NAME,
                    {
                        **self.probe(),
                        "specs": [path],
                        "spec_documents": {path: document},
                    },
                )
                self.assertEqual(result["exit_code"], 1)
                self.assertFalse(result["evidence"]["allocation_created"])
        with self.assertRaises(ProtectedWorkspaceError):
            self.workspace.handle(
                TOOL_NAME, {**self.probe(), "spec_documents": {"new.json": {}}}
            )
        self.assertEqual((self.root / "probe.json").read_text(), content)
        self.assertEqual(self.git("status", "--porcelain"), "")

    @unittest.skipUnless(sys.platform == "darwin", "native boundary is macOS-only")
    def test_public_managed_cli_accepts_generated_spec_mapping(self) -> None:
        documents = self.base / "generated.json"
        documents.write_text(
            json.dumps({"new-probe.json": (self.root / "probe.json").read_text()})
        )
        result = subprocess.run(
            [
                sys.executable,
                str(Path(scratch.__file__)),
                "run-probes",
                "--repo",
                str(self.root),
                "--ref",
                self.head,
                "--owner",
                self.workspace.owner,
                "--spec",
                "new-probe.json",
                "--generated-specs",
                str(documents),
                "--max-live-owners",
                "4",
                "--max-managed-bytes",
                str(1 << 30),
                "--min-free-bytes",
                str(1 << 20),
                "--json",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertEqual(
            list(json.loads(result.stdout)["generated_specs"]), ["new-probe.json"]
        )
        self.assertFalse((self.root / "new-probe.json").exists())
        self.assertTrue(scratch.audit_workspace(self.root).is_ok(assert_clean=True))

    @unittest.skipUnless(sys.platform == "darwin", "Codex boundary is macOS-only")
    def test_real_codex_readiness_denies_all_model_writes(self) -> None:
        binary = self.enterContext(tests.native_agent_cli("codex"))
        if binary is None:
            self.skipTest("Codex binary unavailable")
        result = self.workspace.readiness(Path(binary))
        self.assertEqual(result["source_evidence_and_outside_writes"], "denied")
        self.assertFalse(result["model_task_started"])
        self.assertTrue((self.workspace.evidence_dir / "readiness.json").is_file())
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_readiness_refuses_missing_host_process_capability(self) -> None:
        with (
            mock.patch.object(
                scratch, "_child_sandbox_executable", return_value="sandbox"
            ),
            mock.patch.object(scratch, "_child_git_executable", return_value="git"),
            mock.patch.object(scratch, "_process_start_identity", return_value=None),
            self.assertRaisesRegex(ProtectedWorkspaceError, "process identity"),
        ):
            self.workspace.readiness(Path("codex"))

    def test_evidence_directory_cannot_modify_source(self) -> None:
        with self.assertRaisesRegex(ProtectedWorkspaceError, "outside source"):
            ProtectedWorkspace(self.root, self.head, self.root / "evidence")
        self.assertEqual(self.git("status", "--porcelain"), "")
        toolkit = Path(__file__).resolve().parents[1]
        with self.assertRaisesRegex(ProtectedWorkspaceError, "toolkit"):
            assert_external_paths(
                self.root, {"native": toolkit / "refused-record.json"}
            )
        linked = self.base / "linked"
        self.git("worktree", "add", "--detach", str(linked), self.head)
        try:
            with self.assertRaisesRegex(ProtectedWorkspaceError, "shared Git"):
                assert_external_paths(linked, {"log": self.root / ".git/refused-log"})
        finally:
            self.git("worktree", "remove", str(linked))

    def test_work_root_paths_are_external_only_while_the_exclude_line_holds(
        self,
    ) -> None:
        work = self.root / ".plumbrule" / "tmp.noindex"
        evidence = {"evidence": work / "scratch" / "x"}
        with self.assertRaisesRegex(ProtectedWorkspaceError, "PROTECTED_OUTPUT_PATH"):
            assert_external_paths(self.root, evidence)
        evidence_retention.provision_kind(self.root, "scratch")
        assert_external_paths(self.root, evidence)
        for name, path in (
            ("source", self.root / "elsewhere"),
            ("shared Git", self.root / ".git" / "refused"),
            ("spelled", work / ".." / ".." / ".git" / "refused"),
        ):
            with (
                self.subTest(name=name),
                self.assertRaisesRegex(
                    ProtectedWorkspaceError, "PROTECTED_OUTPUT_PATH"
                ),
            ):
                assert_external_paths(self.root, {name: path})

    def test_toolkit_work_root_is_external_but_a_checkout_inside_it_is_not(
        self,
    ) -> None:
        toolkit = self.base / "toolkit"
        toolkit.mkdir()
        subprocess.run(["git", "-C", str(toolkit), "init", "-q"], check=True)
        work = toolkit / ".plumbrule" / "tmp.noindex"
        evidence = {"evidence": work / "evidence" / "x"}
        with mock.patch.object(protected_workspace, "TOOLKIT_ROOT", toolkit):
            with self.assertRaisesRegex(ProtectedWorkspaceError, "toolkit"):
                assert_external_paths(self.root, evidence)
            evidence_retention.provision_kind(toolkit, "evidence")
            assert_external_paths(self.root, evidence)
            with self.assertRaisesRegex(ProtectedWorkspaceError, "toolkit"):
                assert_external_paths(self.root, {"native": toolkit / "record.json"})
        # A toolkit checkout inside the source's own work root is not carved out
        # by that work root: the source's carve-out never reaches the toolkit.
        nested = evidence_retention.provision_kind(self.root, "worktrees") / "toolkit"
        self.git("worktree", "add", "--detach", str(nested), self.head)
        try:
            with (
                mock.patch.object(protected_workspace, "TOOLKIT_ROOT", nested),
                self.assertRaisesRegex(ProtectedWorkspaceError, "toolkit"),
            ):
                assert_external_paths(self.root, {"native": nested / "record.json"})
        finally:
            self.git("worktree", "remove", "--force", str(nested))

    def test_default_evidence_lands_under_the_source_work_root(self) -> None:
        workspace = ProtectedWorkspace(self.root, self.head)
        work = self.root / ".plumbrule" / "tmp.noindex" / "scratch"
        self.assertEqual(workspace.evidence_dir.parent, work)
        self.assertTrue(workspace.evidence_dir.name.startswith("protected-verifier-"))
        self.assertEqual(self.git("status", "--porcelain", "--untracked-files=all"), "")

    @unittest.skipUnless(sys.platform == "darwin", "native boundary is macOS-only")
    def test_readiness_rejects_a_runtime_that_does_not_enforce_denials(self) -> None:
        fake_binary = self.base / "unconfined-fixture"
        fake_binary.write_text('#!/bin/sh\nshift 5\nexec "$@"\n')
        fake_binary.chmod(0o700)
        with self.assertRaisesRegex(ProtectedWorkspaceError, "SANDBOX_UNAVAILABLE"):
            self.workspace.readiness(fake_binary)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertFalse((self.workspace.evidence_dir / "readiness.json").exists())

    def commit_dependency_fixture(self) -> None:
        """Commit ignore rules and a probe whose test reads an ignored directory."""
        (self.root / ".gitignore").write_text("deps/\nvendor/\n*.log\nlinked\n")
        (self.root / "test_dep.py").write_text(
            "import unittest\nfrom pathlib import Path\nfrom value import VALUE\n"
            "class Dep(unittest.TestCase):\n"
            " def test_dep(self):\n"
            "  self.assertEqual(Path('deps/flag.txt').read_text(), 'present')\n"
            "  self.assertEqual(VALUE, 1)\n"
        )
        (self.root / "probe-deps.json").write_text(
            json.dumps(
                {
                    "probes": [
                        {
                            "probe_id": "PROBE-DEPS",
                            "target_path": "value.py",
                            "payload_old": "VALUE = 1\n",
                            "payload_new": "VALUE = 2\n",
                            "command": f"{sys.executable} -m unittest -v test_dep",
                            "predicted_reddened_tests": ["test_dep"],
                        }
                    ]
                }
            )
        )
        (self.root / "vendor").mkdir()
        (self.root / "vendor" / "keep.txt").write_text("tracked\n")
        self.git("add", ".gitignore", "test_dep.py", "probe-deps.json")
        self.git("add", "-f", "vendor/keep.txt")
        self.git("commit", "-qm", "dependency fixture")
        (self.root / "deps").mkdir()
        (self.root / "deps" / "flag.txt").write_text("present")
        self.head = self.git("rev-parse", "HEAD")
        self.workspace = ProtectedWorkspace(
            self.root, self.head, self.base / "evidence-deps"
        )

    def test_dependency_overlays_admit_only_ignored_untracked_directories(
        self,
    ) -> None:
        self.commit_dependency_fixture()
        (self.root / "build.log").write_text("ignored file\n")
        (self.root / "linked").symlink_to("deps")
        (self.root / "loose").mkdir()
        (self.root / "loose" / "note.txt").write_text("not ignored\n")
        admitted = self.workspace._dependency_overlays(["deps"])
        self.assertEqual(admitted, (Path("deps"),))
        self.assertEqual(self.workspace._dependency_overlays([]), ())
        for values, message in (
            (["value.py"], "not a directory"),
            (["build.log"], "not a directory"),
            (["linked"], "crosses a symlink"),
            (["loose"], "not ignored by Git"),
            # Git does not ignore a directory that holds a tracked path.
            (["vendor"], "not ignored by Git"),
            (["missing"], "missing"),
            (["deps", "deps"], "repeats a path"),
            ("deps", "path list"),
        ):
            with (
                self.subTest(values=values),
                self.assertRaisesRegex(ProtectedWorkspaceError, message),
            ):
                self.workspace._dependency_overlays(values)
        for escaping in ("../outside", "/tmp", ".git"):
            with (
                self.subTest(escaping=escaping),
                self.assertRaises(scratch.ScratchWorkspaceSafetyError),
            ):
                self.workspace._dependency_overlays([escaping])
        # The pinned base is read on its own: a path the base tracks is refused
        # even when the ignore check reports the directory ignored.
        real_run = subprocess.run

        def ignore_everything(argv, *args, **kwargs):
            if "check-ignore" in argv:
                return subprocess.CompletedProcess(argv, 0, "", "")
            return real_run(argv, *args, **kwargs)

        with (
            mock.patch("tools.protected_workspace.subprocess.run", ignore_everything),
            self.assertRaisesRegex(ProtectedWorkspaceError, "holds a tracked path"),
        ):
            self.workspace._dependency_overlays(["vendor"])
        schema = DYNAMIC_TOOLS[0]["inputSchema"]["properties"]
        self.assertEqual(
            schema["dependency_overlays"],
            {"type": "array", "uniqueItems": True, "items": {"type": "string"}},
        )

    def test_capacity_readiness_counts_dependency_overlay_bytes(self) -> None:
        self.commit_dependency_fixture()
        limits = scratch.CapacityLimits(1, 10**12, 1)
        without_overlay = self.workspace.capacity_readiness(limits)
        with_overlay = self.workspace.capacity_readiness(
            limits, dependency_overlays=("deps",)
        )
        self.assertGreater(
            with_overlay["estimate_bytes"], without_overlay["estimate_bytes"]
        )

    def test_capacity_readiness_rejects_invalid_limits_and_overlay_paths(self) -> None:
        with self.assertRaisesRegex(
            ProtectedWorkspaceError, "invalid protected workspace capacity limits"
        ):
            ProtectedWorkspace(
                self.root,
                self.head,
                self.base / "evidence-invalid-limits",
                capacity_limits="invalid",
            )
        with self.assertRaisesRegex(
            ProtectedWorkspaceError, "explicit managed capacity limits required"
        ):
            self.workspace.capacity_readiness("invalid")
        with self.assertRaisesRegex(
            ProtectedWorkspaceError, "dependency_overlays must be a path list"
        ):
            self.workspace.capacity_readiness(
                scratch.CapacityLimits(1, 10**12, 1), dependency_overlays="deps"
            )

    @unittest.skipUnless(sys.platform == "darwin", "native boundary is macOS-only")
    def test_real_managed_probe_receives_an_ignored_dependency_directory(
        self,
    ) -> None:
        self.commit_dependency_fixture()
        self.workspace.mark_admitted()
        arguments = {**self.probe(), "specs": ["probe-deps.json"]}
        without = self.workspace.handle(TOOL_NAME, arguments)
        self.assertNotEqual(without["exit_code"], 0, without)
        result = self.workspace.handle(
            TOOL_NAME, {**arguments, "dependency_overlays": ["deps"]}
        )
        self.assertEqual(result["exit_code"], 0, result)
        self.assertEqual((self.root / "deps" / "flag.txt").read_text(), "present")
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertTrue(scratch.audit_workspace(self.root).is_ok(assert_clean=True))


if __name__ == "__main__":
    unittest.main()
