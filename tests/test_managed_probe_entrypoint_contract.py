"""Adversarial contracts for the bounded managed-probe executable boundary."""

from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from typing import Any
from collections.abc import Sequence
from unittest import mock

from references import scratch_workspace
from references.scratch_workspace import (
    CapacityAdmissionError,
    CapacityLimits,
    CheckoutEstimate,
    Lease,
    ScratchWorkspace,
    ScratchWorkspaceSafetyError,
    _owner_closeout,
    _run_probes,
    audit_workspace,
    managed_root_for,
    recover_stale_workspaces,
    resolve_repository,
)
from tests.gate_scope import E2E_LEVEL, test_level
from tools import probe_runner


def _sandbox_boundary_refusal() -> str | None:
    """Probe the macOS-only managed child boundary once, not per test.

    ``ScratchWorkspace.run()`` resolves ``_child_sandbox_executable()`` before every child and
    before any worktree allocation, so a refusal here prevents allocation every time.
    """
    try:
        scratch_workspace._child_sandbox_executable()
    except ScratchWorkspaceSafetyError as error:
        return str(error)
    return None


def _sandbox_boundary_skip_reason(refusal: str | None) -> str:
    return "managed child boundary unavailable on this host: " + (refusal or "")


_SANDBOX_BOUNDARY_REFUSAL = _sandbox_boundary_refusal()
_SANDBOX_BOUNDARY_AVAILABLE = _SANDBOX_BOUNDARY_REFUSAL is None
_SANDBOX_BOUNDARY_SKIP_REASON = _sandbox_boundary_skip_reason(_SANDBOX_BOUNDARY_REFUSAL)


@test_level(E2E_LEVEL)
class ManagedProbeEntrypointContractTests(unittest.TestCase):
    """Use a foreign repository with no toolkit files as the target."""

    def test_sandbox_boundary_skip_reason_reports_the_patched_refusal(self) -> None:
        refusal = ScratchWorkspaceSafetyError(
            "generic child probes cannot nest the native filesystem-write boundary"
        )
        with mock.patch.object(
            scratch_workspace, "_child_sandbox_executable", side_effect=refusal
        ):
            observed = _sandbox_boundary_refusal()
        self.assertEqual(
            _sandbox_boundary_skip_reason(observed),
            "managed child boundary unavailable on this host: generic child probes "
            "cannot nest the native filesystem-write boundary",
        )

    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="managed-probe-entrypoint-")
        self.root = Path(self.temporary.name)
        self.repository = self.root / "foreign target"
        self.platform_temp = self.root / "platform temp"
        self.cwd = self.root / "unrelated cwd"
        self.platform_temp.mkdir()
        self.cwd.mkdir()
        self._git("init", "-q", self.repository)
        self._git(
            "-C", self.repository, "config", "user.email", "tests@example.invalid"
        )
        self._git("-C", self.repository, "config", "user.name", "Managed Probe Tests")
        (self.repository / "target.py").write_text("VALUE = 1\n", encoding="utf-8")
        (self.repository / "test_target.py").write_text(
            "import unittest\n"
            "import target\n\n"
            "class TargetTests(unittest.TestCase):\n"
            "    def test_value(self):\n"
            "        self.assertEqual(target.VALUE, 1)\n",
            encoding="utf-8",
        )
        spec = {
            "probes": [
                {
                    "probe_id": "PROBE-1",
                    "target_path": "target.py",
                    "payload_old": "VALUE = 1\n",
                    "payload_new": "VALUE = 2\n",
                    "command": f"{sys.executable} -m unittest -v test_target",
                    "predicted_reddened_tests": ["test_value"],
                }
            ]
        }
        (self.repository / "probe.json").write_text(json.dumps(spec), encoding="utf-8")
        self._git("-C", self.repository, "add", ".")
        self._git("-C", self.repository, "commit", "-qm", "base")
        self.base_sha = self._git(
            "-C", self.repository, "rev-parse", "HEAD"
        ).stdout.strip()

    def tearDown(self) -> None:
        self.temporary.cleanup()

    @staticmethod
    def _git(*args: str | Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", *(os.fspath(arg) for arg in args)],
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    @staticmethod
    def _estimate(_identity: object, _sha: str, _root: Path) -> CheckoutEstimate:
        return CheckoutEstimate(
            allocated_bytes=1 << 20,
            logical_bytes=1 << 19,
            lfs_bytes=0,
            method="injected conservative test estimate",
        )

    @staticmethod
    def _disk_usage(_path: Path) -> tuple[int, int, int]:
        return (1 << 34, 0, 1 << 34)

    @staticmethod
    def _limits(*, owners: int = 4, managed: int = 1 << 32) -> CapacityLimits:
        return CapacityLimits(
            max_live_owners=owners,
            max_managed_bytes=managed,
            min_free_bytes=1 << 20,
        )

    def _commit_fixture_change(self, message: str) -> None:
        self._git("-C", self.repository, "add", ".")
        self._git("-C", self.repository, "commit", "-qm", message)
        self.base_sha = self._git(
            "-C", self.repository, "rev-parse", "HEAD"
        ).stdout.strip()

    def _seed_node_probe(self, *, hang_when_mutated: bool = False) -> tuple[Path, ...]:
        target = self.repository / "node-value.cjs"
        test = self.repository / "node-value.test.cjs"
        spec = self.repository / "node-probe.json"
        title = "foreign Node value remains one"
        target.write_text("module.exports = 1;\n", encoding="utf-8")
        wait = (
            "  if (value !== 1) {\n"
            "    await new Promise((resolve) => setTimeout(resolve, 60000));\n"
            "  }\n"
            if hang_when_mutated
            else ""
        )
        test.write_text(
            "const { test } = require('node:test');\n"
            "const assert = require('node:assert/strict');\n"
            "const value = require('./node-value.cjs');\n"
            f"test('{title}', async () => {{\n"
            f"{wait}"
            "  assert.equal(value, 1);\n"
            "});\n",
            encoding="utf-8",
        )
        spec.write_text(
            json.dumps(
                {
                    "probes": [
                        {
                            "probe_id": "PROBE-NODE-FOREIGN",
                            "target_path": target.name,
                            "payload_old": "module.exports = 1;\n",
                            "payload_new": "module.exports = 2;\n",
                            "command": (f"node --test --test-reporter=tap {test.name}"),
                            "predicted_reddened_tests": [title],
                        }
                    ]
                }
            ),
            encoding="utf-8",
        )
        self._commit_fixture_change("foreign Node probe")
        return target, test, spec

    def _foreign_state(self, paths: tuple[Path, ...]) -> dict[str, object]:
        return {
            "head": self._git("-C", self.repository, "rev-parse", "HEAD").stdout,
            "status": self._git(
                "-C", self.repository, "status", "--porcelain=v1", "-z"
            ).stdout,
            "config": self._git(
                "-C", self.repository, "config", "--local", "--list", "--null"
            ).stdout,
            "refs": self._git("-C", self.repository, "show-ref", "--head").stdout,
            "index": (self.repository / ".git" / "index").read_bytes(),
            "worktrees": self._git(
                "-C", self.repository, "worktree", "list", "--porcelain", "-z"
            ).stdout,
            "files": {path.name: path.read_bytes() for path in paths},
        }

    def _assert_real_estimator_refuses(self, expected: str) -> None:
        identity = resolve_repository(self.repository)
        workspace = ScratchWorkspace(
            self.repository,
            "worker:unsupported-checkout",
            ref=self.base_sha,
            capacity_limits=self._limits(),
            temporary_root=self.platform_temp,
        )
        original_run_git = scratch_workspace._run_git
        adds: list[tuple[str, ...]] = []

        def observe(*args: object, **kwargs: object) -> object:
            command = args[1]
            if (
                isinstance(command, (list, tuple))
                and "worktree" in command
                and "add" in command
            ):
                adds.append(tuple(os.fspath(part) for part in command))
            return original_run_git(*args, **kwargs)  # type: ignore[arg-type]

        with (
            mock.patch.object(scratch_workspace, "_run_git", side_effect=observe),
            workspace,
            self.assertRaises(CapacityAdmissionError) as raised,
        ):
            workspace.prepare()
        self.assertIn(expected, raised.exception.evidence.refusal_reason or "")
        self.assertEqual(adds, [])
        self.assertIsNone(workspace.path)
        self.assertFalse(managed_root_for(identity, self.platform_temp).exists())

    def _assert_real_estimator_admits(self, expected_method: str) -> None:
        """A transform that only changes materialized size is bounded, never refused.

        The bound is worth having only if it is never smaller than what lands on disk,
        so this measures the checkout it just created rather than trusting the number.
        """
        with ScratchWorkspace(
            self.repository,
            "worker:bounded-checkout",
            ref=self.base_sha,
            capacity_limits=self._limits(),
            temporary_root=self.platform_temp,
        ) as workspace:
            path = workspace.prepare()
            evidence = workspace.admission_evidence
            self.assertIsNotNone(evidence)
            assert evidence is not None
            self.assertTrue(evidence.admitted, evidence.as_dict())
            self.assertIsNone(evidence.refusal_reason)
            estimate = evidence.estimate
            self.assertIsNotNone(estimate)
            assert estimate is not None
            self.assertIn(expected_method, estimate.method)
            _logical, allocated, failed = scratch_workspace._path_metadata(path)
            self.assertFalse(failed)
            self.assertIsNotNone(allocated)
            assert allocated is not None
            self.assertGreaterEqual(estimate.allocated_bytes, allocated)
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def _run_cli(
        self,
        *,
        owner: str,
        specs: tuple[str, ...],
        overlays: tuple[str, ...] = (),
        repository: Path | None = None,
        ref: str | None = None,
        managed_limit: int = 1 << 30,
        environment: dict[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        script = Path(scratch_workspace.__file__).resolve()
        command = [
            sys.executable,
            os.fspath(script),
            "run-probes",
            "--repo",
            os.fspath(repository or self.repository),
            "--ref",
            ref or self.base_sha,
            "--owner",
            owner,
        ]
        for spec in specs:
            command.extend(("--spec", spec))
        for overlay in overlays:
            command.extend(("--overlay", overlay))
        command.extend(
            (
                "--max-live-owners",
                "2",
                "--max-managed-bytes",
                str(managed_limit),
                "--min-free-bytes",
                "1",
                "--json",
            )
        )
        return subprocess.run(
            command,
            cwd=self.cwd,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=(None if environment is None else {**os.environ, **environment}),
        )

    def _scenario_runner_evidence(
        self,
    ) -> tuple[probe_runner.Spec, dict[str, Any]]:
        with tempfile.TemporaryDirectory(
            prefix="scenario-runner-evidence-"
        ) as directory:
            root = Path(directory)
            target = root / "target.txt"
            target.write_text("VALUE = 1\n", encoding="utf-8")
            executable = root / "vendor/bin/phpstan"
            executable.parent.mkdir(parents=True)
            executable.write_text(
                f"#!{sys.executable}\n"
                "from pathlib import Path\n"
                "import sys\n"
                "value = Path('target.txt').read_text(encoding='utf-8')\n"
                "if 'VALUE = 1' in value:\n"
                "    print('analysis passed')\n"
                "else:\n"
                "    print('analysis failed')\n"
                "    sys.exit(1)\n",
                encoding="utf-8",
            )
            executable.chmod(0o755)
            rows = [
                {
                    "probe_id": f"P-{identity.upper()}",
                    "target_path": "target.txt",
                    "payload_old": "VALUE = 1\n",
                    "payload_new": "VALUE = 2\n",
                    "command": "vendor/bin/phpstan analyse",
                    "predicted_reddened_tests": [identity],
                    "scenario_identity": identity,
                    "scenario_count": 6,
                }
                for identity in ("scenario-one", "scenario-two")
            ]
            spec = probe_runner.parse_spec_bytes(
                json.dumps({"probes": rows}).encode(), "scenario-pair.json"
            )
            self.assertEqual(spec.errors, [])
            batch = probe_runner.execute_with_evidence(spec, root)
            self.assertTrue(batch.ok, batch.as_dict())
            return spec, batch.as_dict()

    def _run_main_in_process(self, *args: str) -> tuple[int, str, str]:
        """Drive `scratch_workspace.main()` in this process and return (code, stdout, stderr).

        Every other case in this suite spawns a real `sys.executable` subprocess against
        the shipped script, so `main()`'s whole body reads as uncovered while being well
        tested. The shipped entry point calls `main()` with no arguments, so argparse reads
        `sys.argv[1:]` — patching `sys.argv` here exercises that exact path rather than only
        `main(argv)`'s optional parameter. `sys.argv` and both streams are restored by the
        context managers, so no patched state leaks into the next test. The subprocess cases
        stay unchanged: they prove the shipped entry point runs; this harness proves what
        `main()` itself returns and prints.
        """
        argv = ["scratch_workspace.py", *args]
        stdout = io.StringIO()
        stderr = io.StringIO()
        with (
            mock.patch.object(sys, "argv", argv),
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(stderr),
        ):
            code = scratch_workspace.main()
        return code, stdout.getvalue(), stderr.getvalue()

    def _add_fixture_worktree(self, path: Path, reason: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self._git(
            "-C",
            self.repository,
            "-c",
            "core.symlinks=true",
            "worktree",
            "add",
            "--detach",
            "--lock",
            "--reason",
            reason,
            path,
            self.base_sha,
        )

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_cli_resolves_installed_runner_and_preserves_foreign_source(self) -> None:
        """The fixed CLI works outside the toolkit and leaves source/Git bytes stable."""
        script = Path(scratch_workspace.__file__).resolve()
        live_specs = (
            self.repository / "live-probe-a.json",
            self.repository / "live-probe-b.json",
        )
        for live_spec in live_specs:
            live_spec.write_bytes((self.repository / "probe.json").read_bytes())
        before = {
            "status": self._git(
                "-C", self.repository, "status", "--porcelain=v1", "-z"
            ).stdout,
            "config": self._git(
                "-C", self.repository, "config", "--local", "--list", "--null"
            ).stdout,
            "refs": self._git("-C", self.repository, "show-ref", "--head").stdout,
            "index": (self.repository / ".git" / "index").read_bytes(),
            "target": (self.repository / "target.py").read_bytes(),
            "spec": (self.repository / "probe.json").read_bytes(),
            "live_specs": tuple(path.read_bytes() for path in live_specs),
            "worktrees_directory": (self.repository / ".git" / "worktrees").exists(),
            "worktrees": self._git(
                "-C", self.repository, "worktree", "list", "--porcelain", "-z"
            ).stdout,
        }
        completed = subprocess.run(
            [
                sys.executable,
                os.fspath(script),
                "run-probes",
                "--repo",
                os.fspath(self.repository),
                "--ref",
                self.base_sha,
                "--owner",
                "integrator:foreign-cli",
                "--spec",
                "live-probe-a.json",
                "--spec",
                "live-probe-b.json",
                "--max-live-owners",
                "2",
                "--max-managed-bytes",
                str(1 << 32),
                "--min-free-bytes",
                "1",
                "--json",
            ],
            cwd=self.cwd,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        evidence = json.loads(completed.stdout)
        self.assertTrue(evidence["success"], evidence)
        self.assertEqual(evidence["base_sha"], self.base_sha)
        self.assertEqual(evidence["specs"], ["live-probe-a.json", "live-probe-b.json"])
        self.assertTrue(evidence["admission"]["admitted"])
        self.assertTrue(evidence["owner_closeout"]["clean"])
        self.assertEqual(
            [result["returncode"] for result in evidence["results"]], [0, 0]
        )
        self.assertNotIn("tools", {path.name for path in self.repository.iterdir()})
        after = {
            "status": self._git(
                "-C", self.repository, "status", "--porcelain=v1", "-z"
            ).stdout,
            "config": self._git(
                "-C", self.repository, "config", "--local", "--list", "--null"
            ).stdout,
            "refs": self._git("-C", self.repository, "show-ref", "--head").stdout,
            "index": (self.repository / ".git" / "index").read_bytes(),
            "target": (self.repository / "target.py").read_bytes(),
            "spec": (self.repository / "probe.json").read_bytes(),
            "live_specs": tuple(path.read_bytes() for path in live_specs),
            "worktrees_directory": (self.repository / ".git" / "worktrees").exists(),
            "worktrees": self._git(
                "-C", self.repository, "worktree", "list", "--porcelain", "-z"
            ).stdout,
        }
        self.assertEqual(after, before)
        self.assertTrue(audit_workspace(self.repository).is_ok(assert_clean=True))

    @unittest.skipUnless(shutil.which("node"), "Node is required for the foreign probe")
    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_foreign_node_probe_admits_real_title_scores_match_and_refuses_unknown(
        self,
    ) -> None:
        """A package-less Node project reaches the real managed route and stays intact."""
        target, test, spec = self._seed_node_probe()
        unknown = self.repository / "node-probe-unknown.json"
        payload = json.loads(spec.read_text(encoding="utf-8"))
        payload["probes"][0]["predicted_reddened_tests"] = ["undeclared Node title"]
        unknown.write_text(json.dumps(payload), encoding="utf-8")
        before = self._foreign_state((target, test, spec, unknown))

        refused = self._run_cli(
            owner="worker:foreign-node-unknown", specs=(unknown.name,)
        )
        self.assertEqual(refused.returncode, 1, refused.stderr)
        refusal = json.loads(refused.stdout)
        self.assertEqual(
            refusal["admission"]["refusal_reason"].split(": ", 3)[:3],
            [
                "estimate-unavailable:invalid probe semantics before allocation",
                "PROBE-NODE-FOREIGN",
                "predicted-test-unknown",
            ],
        )
        self.assertFalse(refusal["allocation_attempted"])
        self.assertFalse(refusal["allocation_created"])
        self.assertTrue(refusal["owner_closeout"]["clean"])

        completed = self._run_cli(owner="worker:foreign-node-match", specs=(spec.name,))
        self.assertEqual(completed.returncode, 0, completed.stderr)
        evidence = json.loads(completed.stdout)
        result = evidence["results"][0]["evidence"]["results"][0]
        self.assertEqual(result["verdict"], "match", result)
        self.assertEqual(result["reddened"], ["foreign Node value remains one"])
        self.assertEqual(result["baseline_ran"], "1")
        self.assertEqual(result["ran"], "1")
        self.assertTrue(result["restore_verified"])
        self.assertTrue(evidence["owner_closeout"]["clean"])
        self.assertEqual(self._foreign_state((target, test, spec, unknown)), before)
        self.assertTrue(audit_workspace(self.repository).is_ok(assert_clean=True))

    def test_managed_consumer_accepts_adjacent_scenario_runner_json(self) -> None:
        spec, evidence = self._scenario_runner_evidence()

        accepted = scratch_workspace._validated_probe_evidence(
            json.dumps(evidence),
            0,
            expected_mode="singleton",
            expected_selection=spec.selection,
        )

        self.assertEqual(
            [group["scenario_identity"] for group in accepted["groups"]],
            ["scenario-one", "scenario-two"],
        )
        self.assertEqual(
            [
                group["planned_actions"]["baseline_source"]
                for group in accepted["groups"]
            ],
            ["measured", "measured"],
        )

        removed = json.loads(json.dumps(evidence))
        for group in removed["groups"]:
            group.pop("scenario_identity")
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "baseline inheritance plan is unsafe"
        ):
            scratch_workspace._validated_probe_evidence(
                json.dumps(removed),
                0,
                expected_mode="singleton",
                expected_selection=spec.selection,
            )

        missing_one = json.loads(json.dumps(evidence))
        missing_one["groups"][0].pop("scenario_identity")
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "group/result evidence disagrees"
        ):
            scratch_workspace._validated_probe_evidence(
                json.dumps(missing_one),
                0,
                expected_mode="singleton",
                expected_selection=spec.selection,
            )

        wrong_identity = json.loads(json.dumps(evidence))
        wrong_identity["groups"][0]["scenario_identity"] = "scenario-mismatch"
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "group/result evidence disagrees"
        ):
            scratch_workspace._validated_probe_evidence(
                json.dumps(wrong_identity),
                0,
                expected_mode="singleton",
                expected_selection=spec.selection,
            )

    def test_managed_consumer_treats_missing_marker_as_test_and_rejects_bad_markers(
        self,
    ) -> None:
        spec = probe_runner.load_spec(self.repository / "probe.json")
        evidence = probe_runner.BatchEvidence(
            spec,
            (
                probe_runner.Result(
                    "PROBE-1",
                    "match",
                    reddened=("test_value",),
                    ran="1",
                    baseline_ran="1",
                    baseline_source="measured",
                    restore_verified=True,
                    baseline_actions=1,
                    mutation_actions=1,
                ),
            ),
            0.0,
            0.0,
        ).as_dict()
        self.assertTrue(evidence["success"], evidence)
        self.assertIsNone(evidence["groups"][0]["scenario_identity"])
        missing = json.loads(json.dumps(evidence))
        for group in missing["groups"]:
            group.pop("scenario_identity", None)
        accepted = scratch_workspace._validated_probe_evidence(
            json.dumps(missing),
            0,
            expected_mode="singleton",
            expected_selection=spec.selection,
        )
        self.assertEqual(accepted, missing)

        marked_test = json.loads(json.dumps(evidence))
        marked_test["groups"][0]["scenario_identity"] = "misdeclared-scenario"
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "group/result evidence disagrees"
        ):
            scratch_workspace._validated_probe_evidence(
                json.dumps(marked_test),
                0,
                expected_mode="singleton",
                expected_selection=spec.selection,
            )

        malformed = json.loads(json.dumps(evidence))
        malformed["groups"][0]["scenario_identity"] = "  "
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "group action/identity evidence is invalid"
        ):
            scratch_workspace._validated_probe_evidence(
                json.dumps(malformed),
                0,
                expected_mode="singleton",
                expected_selection=spec.selection,
            )

    def test_managed_consumer_refuses_inheritance_after_unrestored_predecessor(
        self,
    ) -> None:
        probe = {
            "target_path": "target.py",
            "payload_old": "VALUE = 1\n",
            "payload_new": "VALUE = 2\n",
            "command": "python3 -m unittest -v test_target",
            "predicted_reddened_tests": ["test_value"],
        }
        spec = probe_runner.parse_spec_bytes(
            json.dumps(
                {
                    "probes": [
                        {**probe, "probe_id": "P1"},
                        {**probe, "probe_id": "P2"},
                    ]
                }
            ).encode(),
            "same-key-tests.json",
        )
        evidence = probe_runner.BatchEvidence(
            spec,
            (
                probe_runner.Result(
                    "P1",
                    "match",
                    reddened=("test_value",),
                    ran="1",
                    baseline_ran="1",
                    baseline_source="measured",
                    restore_verified=False,
                    baseline_actions=1,
                    mutation_actions=1,
                ),
                probe_runner.Result(
                    "P2",
                    "match",
                    reddened=("test_value",),
                    ran="1",
                    baseline_ran="1",
                    baseline_source="inherited",
                    restore_verified=True,
                    baseline_actions=0,
                    mutation_actions=1,
                ),
            ),
            0.0,
            0.0,
        ).as_dict()

        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError,
            "inherited baseline lacks an exact restored predecessor",
        ):
            scratch_workspace._validated_probe_evidence(
                json.dumps(evidence),
                0,
                expected_mode="singleton",
                expected_selection=spec.selection,
            )

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_managed_phpunit_fixture_collects_its_summary(self) -> None:
        executable = self.repository / "vendor/bin/phpunit"
        executable.parent.mkdir(parents=True)
        executable.write_text(
            f"#!{sys.executable}\nprint('OK (1 test, 1 assertion)')\n",
            encoding="utf-8",
        )
        executable.chmod(0o755)
        spec = self.repository / "phpunit-probe.json"
        spec.write_text(
            json.dumps(
                {
                    "probes": [
                        {
                            "probe_id": "PROBE-PHPUNIT",
                            "target_path": "target.py",
                            "payload_old": "VALUE = 1\n",
                            "payload_new": "VALUE = 2\n",
                            "command": "vendor/bin/phpunit",
                            "predicted_reddened_tests": [],
                            "green_control": "the fixture PHPUnit command is collected",
                        }
                    ]
                }
            ),
            encoding="utf-8",
        )
        self._commit_fixture_change("fixture PHPUnit probe")
        before = self._foreign_state((executable, spec, self.repository / "target.py"))

        completed = self._run_cli(owner="worker:fixture-phpunit", specs=(spec.name,))

        self.assertEqual(completed.returncode, 0, completed.stderr)
        evidence = json.loads(completed.stdout)
        result = evidence["results"][0]["evidence"]["results"][0]
        self.assertEqual(result["verdict"], "green-control", result)
        self.assertEqual(result["baseline_ran"], "1")
        self.assertEqual(result["ran"], "1")
        for step in (*result["baseline_steps"], *result["mutation_steps"]):
            self.assertEqual(step["argv"], ["vendor/bin/phpunit"])
            self.assertEqual(step["exit_status"], 0)
            self.assertIn("OK (1 test", step["stdout"]["text"])
        self.assertTrue(evidence["owner_closeout"]["clean"])
        self.assertEqual(
            self._foreign_state((executable, spec, self.repository / "target.py")),
            before,
        )
        self.assertTrue(audit_workspace(self.repository).is_ok(assert_clean=True))

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_declared_script_and_dependency_directory_use_the_managed_route(
        self,
    ) -> None:
        script = self.repository / "ci/test-mobile-mysql-smoke.sh"
        script.parent.mkdir(parents=True)
        script.write_text(
            "#!/bin/bash\n"
            "value=$(<target.py)\n"
            'case "$value" in *"VALUE = 1"*) echo "PASS baseline"; exit 0 ;; esac\n'
            'echo "FAIL mutation" >&2\n'
            "exit 1\n",
            encoding="utf-8",
        )
        script.chmod(0o755)
        scenario_spec = self.repository / "scenario-probe.json"
        scenario_spec.write_text(
            json.dumps(
                {
                    "probes": [
                        {
                            "probe_id": "PROBE-SMOKE-SCENARIO",
                            "target_path": "target.py",
                            "payload_old": "VALUE = 1\n",
                            "payload_new": "VALUE = 2\n",
                            "command": "bash ci/test-mobile-mysql-smoke.sh",
                            "predicted_reddened_tests": ["mobile-mysql-smoke"],
                            "scenario_identity": "mobile-mysql-smoke",
                            "scenario_count": 6,
                        }
                    ]
                }
            ),
            encoding="utf-8",
        )
        library = self.repository / "lib"
        library.mkdir()
        (library / ".gitignore").write_text("vendor/\n", encoding="utf-8")
        vendor_file = library / "vendor/composer/autoload_real.php"
        vendor_file.parent.mkdir(parents=True)
        vendor_file.write_bytes(b"fixture autoload bytes\n")
        vendor_asset = library / "vendor/large.bin"
        vendor_asset.write_bytes(b"x" * (2 << 20))
        target_test = self.repository / "test_target.py"
        target_test.write_text(
            "import pathlib\n"
            "import unittest\n"
            "import target\n\n"
            "class TargetTests(unittest.TestCase):\n"
            "    def test_value(self):\n"
            "        self.assertEqual(target.VALUE, 1)\n"
            "    def test_vendor_copy(self):\n"
            "        self.assertEqual(\n"
            "            pathlib.Path('lib/vendor/composer/autoload_real.php').read_bytes(),\n"
            "            b'fixture autoload bytes\\n',\n"
            "        )\n",
            encoding="utf-8",
        )
        self._commit_fixture_change("declared script and vendor fixture")
        before = self._foreign_state(
            (
                script,
                scenario_spec,
                vendor_file,
                vendor_asset,
                target_test,
                self.repository / "target.py",
            )
        )

        scenario_run = self._run_cli(
            owner="worker:fixture-scenario", specs=(scenario_spec.name,)
        )
        self.assertEqual(scenario_run.returncode, 0, scenario_run.stderr)
        scenario_evidence = json.loads(scenario_run.stdout)
        scenario_result = scenario_evidence["results"][0]["evidence"]["results"][0]
        self.assertEqual(scenario_result["verdict"], "match", scenario_result)
        self.assertEqual(scenario_result["ran"], "")
        self.assertEqual(scenario_result["baseline_ran"], "")
        self.assertEqual(
            scenario_result["baseline_scenario_result"],
            {"status": 0, "declared_scope_count": 6, "reddened": []},
        )
        self.assertEqual(
            scenario_result["scenario_result"],
            {
                "status": 1,
                "declared_scope_count": 6,
                "reddened": ["mobile-mysql-smoke"],
            },
        )
        self.assertEqual(
            scenario_result["baseline_steps"][0]["argv"],
            ["bash", "ci/test-mobile-mysql-smoke.sh"],
        )
        self.assertEqual(scenario_result["baseline_steps"][0]["exit_status"], 0)
        self.assertEqual(
            scenario_result["baseline_steps"][0]["stdout"]["text"],
            "PASS baseline\n",
        )
        self.assertEqual(scenario_result["mutation_steps"][0]["exit_status"], 1)
        self.assertEqual(
            scenario_result["mutation_steps"][0]["stderr"]["text"],
            "FAIL mutation\n",
        )
        self.assertTrue(scenario_evidence["owner_closeout"]["clean"])

        overlay_run = self._run_cli(
            owner="worker:fixture-directory-overlay",
            specs=("probe.json",),
            overlays=("lib/vendor",),
        )
        self.assertEqual(overlay_run.returncode, 0, overlay_run.stderr)
        overlay_evidence = json.loads(overlay_run.stdout)
        overlay_result = overlay_evidence["results"][0]["evidence"]["results"][0]
        self.assertEqual(overlay_result["verdict"], "match", overlay_result)
        self.assertEqual(overlay_result["baseline_ran"], "2")
        self.assertEqual(overlay_result["ran"], "2")
        self.assertTrue(overlay_evidence["owner_closeout"]["clean"])

        refused = self._run_cli(
            owner="worker:fixture-directory-capacity",
            specs=("probe.json",),
            overlays=("lib/vendor",),
            managed_limit=1 << 20,
        )
        self.assertEqual(refused.returncode, 1, refused.stderr)
        refusal_evidence = json.loads(refused.stdout)
        self.assertIn(
            "max-managed-bytes-exceeded",
            refusal_evidence["admission"]["refusal_reason"],
        )
        self.assertFalse(refusal_evidence["allocation_attempted"])
        self.assertFalse(refusal_evidence["allocation_created"])
        self.assertTrue(refusal_evidence["owner_closeout"]["clean"])
        self.assertEqual(
            self._foreign_state(
                (
                    script,
                    scenario_spec,
                    vendor_file,
                    vendor_asset,
                    target_test,
                    self.repository / "target.py",
                )
            ),
            before,
        )
        self.assertTrue(audit_workspace(self.repository).is_ok(assert_clean=True))

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_adjacent_declared_scenarios_measure_both_baselines_managed(self) -> None:
        script = self.repository / "ci/adjacent-scenarios.sh"
        script.parent.mkdir(parents=True)
        script.write_text(
            "#!/bin/bash\n"
            "value=$(<target.py)\n"
            'case "$value" in *"VALUE = 1"*) echo "PASS baseline"; exit 0 ;; esac\n'
            'echo "FAIL mutation" >&2\n'
            "exit 1\n",
            encoding="utf-8",
        )
        script.chmod(0o755)
        spec = self.repository / "adjacent-scenarios.json"
        spec.write_text(
            json.dumps(
                {
                    "probes": [
                        {
                            "probe_id": f"PROBE-{identity.upper()}",
                            "target_path": "target.py",
                            "payload_old": "VALUE = 1\n",
                            "payload_new": "VALUE = 2\n",
                            "command": "bash ci/adjacent-scenarios.sh",
                            "predicted_reddened_tests": [identity],
                            "scenario_identity": identity,
                            "scenario_count": 6,
                        }
                        for identity in ("scenario-one", "scenario-two")
                    ]
                }
            ),
            encoding="utf-8",
        )
        self._commit_fixture_change("adjacent declared scenario fixture")
        paths = (script, spec, self.repository / "target.py")
        before = self._foreign_state(paths)

        completed = self._run_cli(owner="worker:adjacent-scenarios", specs=(spec.name,))

        self.assertEqual(completed.returncode, 0, completed.stderr)
        evidence = json.loads(completed.stdout)
        batch = evidence["results"][0]["evidence"]
        self.assertTrue(batch["success"], batch)
        self.assertEqual(
            [result["baseline_source"] for result in batch["results"]],
            ["measured", "measured"],
        )
        self.assertTrue(all(result["restore_verified"] for result in batch["results"]))
        self.assertEqual(batch["counters"]["baselines_measured"], 2)
        self.assertEqual(batch["counters"]["baselines_inherited"], 0)
        self.assertEqual(batch["pre_run_action_plan"]["planned_total_actions"], 4)
        self.assertTrue(evidence["owner_closeout"]["clean"])
        self.assertEqual(self._foreign_state(paths), before)
        self.assertTrue(audit_workspace(self.repository).is_ok(assert_clean=True))

    @unittest.skipUnless(shutil.which("node"), "Node is required for the foreign probe")
    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_interrupted_foreign_node_probe_restores_source_and_git_state(self) -> None:
        """The outer child bound interrupts a mutated Node run before closeout."""
        target, test, spec = self._seed_node_probe(hang_when_mutated=True)
        before = self._foreign_state((target, test, spec))

        status, evidence = _run_probes(
            repository=self.repository,
            ref=self.base_sha,
            owner="worker:foreign-node-interrupted",
            specs=(spec.name,),
            overlays=(),
            limits=self._limits(),
            child_timeout=3.0,
            temporary_root=self.platform_temp,
            capacity_estimator=self._estimate,
            disk_usage_reader=self._disk_usage,
        )

        self.assertEqual(status, 1, evidence)
        self.assertTrue(evidence["allocation_attempted"])
        self.assertTrue(evidence["allocation_created"])
        self.assertIn("exceeded its 3s bound", evidence["error"])
        self.assertTrue(evidence["owner_closeout"]["clean"])
        self.assertEqual(self._foreign_state((target, test, spec)), before)
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_run_probes_branch_runs_in_process_and_returns_json_evidence(self) -> None:
        """`main()`'s run-probes branch, driven without a child interpreter."""
        status_before = self._git(
            "-C", self.repository, "status", "--porcelain=v1", "-z"
        ).stdout
        worktrees_before = self._git(
            "-C", self.repository, "worktree", "list", "--porcelain", "-z"
        ).stdout

        code, stdout, stderr = self._run_main_in_process(
            "run-probes",
            "--repo",
            os.fspath(self.repository),
            "--ref",
            self.base_sha,
            "--owner",
            "worker:in-process-run-probes",
            "--spec",
            "probe.json",
            "--max-live-owners",
            "2",
            "--max-managed-bytes",
            str(1 << 30),
            "--min-free-bytes",
            "1",
            "--json",
        )

        self.assertEqual(code, 0, stderr)
        self.assertEqual(stderr, "")
        evidence = json.loads(stdout)
        self.assertTrue(evidence["success"], evidence)
        self.assertEqual(evidence["base_sha"], self.base_sha)
        self.assertEqual(evidence["specs"], ["probe.json"])
        self.assertTrue(evidence["admission"]["admitted"])
        self.assertTrue(evidence["owner_closeout"]["clean"])
        self.assertEqual([result["returncode"] for result in evidence["results"]], [0])
        self.assertEqual(
            self._git("-C", self.repository, "status", "--porcelain=v1", "-z").stdout,
            status_before,
        )
        self.assertEqual(
            self._git(
                "-C", self.repository, "worktree", "list", "--porcelain", "-z"
            ).stdout,
            worktrees_before,
        )
        self.assertTrue(audit_workspace(self.repository).is_ok(assert_clean=True))

    def test_audit_branch_runs_in_process_for_json_human_and_error_paths(
        self,
    ) -> None:
        """`main()`'s audit branch covers its JSON, human-readable, and error arms."""
        identity = resolve_repository(self.repository)
        self.assertFalse(managed_root_for(identity).exists())

        code, stdout, stderr = self._run_main_in_process(
            "audit", "--repo", os.fspath(self.repository), "--json"
        )
        self.assertEqual(code, 0, stderr)
        self.assertEqual(stderr, "")
        report = json.loads(stdout)
        self.assertEqual(report["repository"], identity.value)
        self.assertEqual(report["managed_registered_count"], 0)

        code, stdout, stderr = self._run_main_in_process(
            "audit", "--repo", os.fspath(self.repository), "--assert-clean"
        )
        self.assertEqual(code, 0, stderr)
        self.assertEqual(stderr, "")
        self.assertIn("managed probe worktree audit: clean", stdout)
        self.assertFalse(stdout.lstrip().startswith("{"))

        code, stdout, stderr = self._run_main_in_process(
            "audit", "--repo", os.fspath(self.root / "not-a-repository")
        )
        self.assertEqual(code, 2, stderr)
        self.assertEqual(stdout, "")
        self.assertIn("managed probe worktree audit: error:", stderr)

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_foreign_git_hooks_cannot_escape_helper_materialization(self) -> None:
        """Per-command hook suppression prevents target hooks from writing anywhere."""
        hooks = self.repository / ".git" / "hooks"
        outside_write = self.root / "hostile-hook-outside"
        source_write = self.repository / "hostile-hook-source"
        body = (
            "#!/bin/sh\n"
            f"printf '%s\\n' hook-ran >> {shlex.quote(os.fspath(outside_write))}\n"
            f"printf '%s\\n' hook-ran >> {shlex.quote(os.fspath(source_write))}\n"
        )
        hook_paths = (
            hooks / "post-checkout",
            hooks / "post-index-change",
        )
        identity = resolve_repository(self.repository)
        config_before = identity.common_dir.joinpath("config").read_bytes()
        status_before = self._git(
            "-C", self.repository, "status", "--porcelain=v1", "-z"
        ).stdout
        for hook in hook_paths:
            hook.write_text(body, encoding="utf-8")
            hook.chmod(0o755)
        hooks_before = tuple(
            (hook.read_bytes(), stat.S_IMODE(os.lstat(hook).st_mode))
            for hook in hook_paths
        )
        self.assertFalse(outside_write.exists())
        self.assertFalse(source_write.exists())

        completed = self._run_cli(owner="worker:hostile-hooks", specs=("probe.json",))

        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertFalse(outside_write.exists())
        self.assertFalse(source_write.exists())
        self.assertEqual(
            identity.common_dir.joinpath("config").read_bytes(), config_before
        )
        self.assertEqual(
            tuple(
                (hook.read_bytes(), stat.S_IMODE(os.lstat(hook).st_mode))
                for hook in hook_paths
            ),
            hooks_before,
        )
        self.assertEqual(
            self._git(
                "-C",
                self.repository,
                "-c",
                f"core.hooksPath={os.devnull}",
                "status",
                "--porcelain=v1",
                "-z",
            ).stdout,
            status_before,
        )
        self.assertTrue(audit_workspace(self.repository).is_ok(assert_clean=True))

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_repeated_prepare_removes_live_attributes_before_reset(self) -> None:
        """A prior live `.gitattributes` leaf cannot activate a reset-time filter."""
        marker = self.root / "hostile-reset-filter-ran"
        filter_script = self.root / "hostile-reset-filter.sh"
        filter_script.write_text(
            "#!/bin/sh\n"
            f"printf '%s\\n' filter-ran >> {shlex.quote(os.fspath(marker))}\n"
            "exec /bin/cat\n",
            encoding="utf-8",
        )
        filter_script.chmod(0o755)
        self._git(
            "-C",
            self.repository,
            "config",
            "filter.hostile.smudge",
            shlex.quote(os.fspath(filter_script)),
        )
        self._git("-C", self.repository, "config", "filter.hostile.clean", "/bin/cat")
        self._git("-C", self.repository, "config", "filter.hostile.required", "true")
        reset_target = self.repository / "reset-filter-target.txt"
        reset_target.write_text("PINNED\n", encoding="utf-8")
        self._commit_fixture_change("tracked reset filter target")
        attributes = self.repository / ".gitattributes"
        attributes.write_text(
            "reset-filter-target.txt filter=hostile\n", encoding="utf-8"
        )
        specs = (
            self.repository / "live-reset-probe-a.json",
            self.repository / "live-reset-probe-b.json",
        )
        live_spec = json.loads(
            (self.repository / "probe.json").read_text(encoding="utf-8")
        )
        live_spec["probes"][0]["command"] = (
            f'{shlex.quote(sys.executable)} -c "from pathlib import Path; '
            "Path('reset-filter-target.txt').write_text('DIRTY\\n')\" && "
            f"{shlex.quote(sys.executable)} -m unittest -v test_target"
        )
        for spec in specs:
            spec.write_text(json.dumps(live_spec), encoding="utf-8")

        identity = resolve_repository(self.repository)
        before = {
            "status": self._git(
                "-C", self.repository, "status", "--porcelain=v1", "-z"
            ).stdout,
            "config": identity.common_dir.joinpath("config").read_bytes(),
            "attributes": attributes.read_bytes(),
            "specs": tuple(spec.read_bytes() for spec in specs),
            "target": self.repository.joinpath("target.py").read_bytes(),
            "reset_target": reset_target.read_bytes(),
            "worktrees": self._git(
                "-C", self.repository, "worktree", "list", "--porcelain", "-z"
            ).stdout,
        }

        completed = self._run_cli(
            owner="worker:live-attributes-reset",
            specs=tuple(spec.name for spec in specs),
            overlays=(attributes.name,),
        )

        self.assertEqual(completed.returncode, 0, completed.stderr)
        evidence = json.loads(completed.stdout)
        self.assertTrue(evidence["success"], evidence)
        self.assertEqual(len(evidence["results"]), 2)
        self.assertFalse(marker.exists())
        after = {
            "status": self._git(
                "-C", self.repository, "status", "--porcelain=v1", "-z"
            ).stdout,
            "config": identity.common_dir.joinpath("config").read_bytes(),
            "attributes": attributes.read_bytes(),
            "specs": tuple(spec.read_bytes() for spec in specs),
            "target": self.repository.joinpath("target.py").read_bytes(),
            "reset_target": reset_target.read_bytes(),
            "worktrees": self._git(
                "-C", self.repository, "worktree", "list", "--porcelain", "-z"
            ).stdout,
        }
        self.assertEqual(after, before)
        self.assertTrue(audit_workspace(self.repository).is_ok(assert_clean=True))

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_probe_created_attributes_are_sanitized_before_next_reset(self) -> None:
        """An undeclared child-created attribute file cannot arm the next reset."""
        marker = self.root / "probe-created-attributes-filter-ran"
        filter_script = self.root / "probe-created-attributes-filter.sh"
        filter_script.write_text(
            "#!/bin/sh\n"
            f"printf '%s\\n' filter-ran >> {shlex.quote(os.fspath(marker))}\n"
            "exec /bin/cat\n",
            encoding="utf-8",
        )
        filter_script.chmod(0o755)
        self._git(
            "-C",
            self.repository,
            "config",
            "filter.hostile.smudge",
            shlex.quote(os.fspath(filter_script)),
        )
        self._git("-C", self.repository, "config", "filter.hostile.clean", "/bin/cat")
        self._git("-C", self.repository, "config", "filter.hostile.required", "true")
        reset_target = self.repository / "undeclared-attr-reset-target.txt"
        reset_target.write_text("PINNED\n", encoding="utf-8")
        self._commit_fixture_change("undeclared attribute reset target")
        self.assertFalse((self.repository / ".gitattributes").exists())

        live_spec = json.loads(
            (self.repository / "probe.json").read_text(encoding="utf-8")
        )
        live_spec["probes"][0]["command"] = (
            f'{shlex.quote(sys.executable)} -c "from pathlib import Path; '
            "Path('.gitattributes').write_text('undeclared-attr-reset-target.txt "
            "filter=hostile\\n'); "
            "Path('undeclared-attr-reset-target.txt').write_text('DIRTY\\n')\" && "
            f"{shlex.quote(sys.executable)} -m unittest -v test_target"
        )
        specs = (
            self.repository / "probe-created-attrs-a.json",
            self.repository / "probe-created-attrs-b.json",
        )
        for spec in specs:
            spec.write_text(json.dumps(live_spec), encoding="utf-8")

        identity = resolve_repository(self.repository)
        before = {
            "status": self._git(
                "-C", self.repository, "status", "--porcelain=v1", "-z"
            ).stdout,
            "config": identity.common_dir.joinpath("config").read_bytes(),
            "specs": tuple(spec.read_bytes() for spec in specs),
            "target": self.repository.joinpath("target.py").read_bytes(),
            "reset_target": reset_target.read_bytes(),
            "worktrees": self._git(
                "-C", self.repository, "worktree", "list", "--porcelain", "-z"
            ).stdout,
        }

        completed = self._run_cli(
            owner="worker:probe-created-attributes",
            specs=tuple(spec.name for spec in specs),
        )

        self.assertEqual(completed.returncode, 0, completed.stderr)
        evidence = json.loads(completed.stdout)
        self.assertTrue(evidence["success"], evidence)
        self.assertEqual(len(evidence["results"]), 2)
        self.assertFalse(marker.exists())
        self.assertFalse((self.repository / ".gitattributes").exists())
        after = {
            "status": self._git(
                "-C", self.repository, "status", "--porcelain=v1", "-z"
            ).stdout,
            "config": identity.common_dir.joinpath("config").read_bytes(),
            "specs": tuple(spec.read_bytes() for spec in specs),
            "target": self.repository.joinpath("target.py").read_bytes(),
            "reset_target": reset_target.read_bytes(),
            "worktrees": self._git(
                "-C", self.repository, "worktree", "list", "--porcelain", "-z"
            ).stdout,
        }
        self.assertEqual(after, before)
        self.assertTrue(audit_workspace(self.repository).is_ok(assert_clean=True))

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_external_attributes_are_neutralized_for_estimate_and_mutation(
        self,
    ) -> None:
        """Foreign global attributes cannot attach an unbudgeted materialization filter."""
        marker = self.root / "external-attributes-filter-ran"
        filter_script = self.root / "external-attributes-filter.sh"
        filter_script.write_text(
            "#!/bin/sh\n"
            f"printf '%s\\n' filter-ran >> {shlex.quote(os.fspath(marker))}\n"
            "exec /bin/cat\n",
            encoding="utf-8",
        )
        filter_script.chmod(0o755)
        attributes = self.root / "foreign-global-attributes"
        attributes.write_text("target.py filter=hostile\n", encoding="utf-8")
        self._git(
            "-C",
            self.repository,
            "config",
            "core.attributesFile",
            os.fspath(attributes),
        )
        self._git(
            "-C",
            self.repository,
            "config",
            "filter.hostile.smudge",
            shlex.quote(os.fspath(filter_script)),
        )
        self._git("-C", self.repository, "config", "filter.hostile.clean", "/bin/cat")
        self._git("-C", self.repository, "config", "filter.hostile.required", "true")
        identity = resolve_repository(self.repository)
        before = {
            "status": self._git(
                "-C", self.repository, "status", "--porcelain=v1", "-z"
            ).stdout,
            "config": identity.common_dir.joinpath("config").read_bytes(),
            "attributes": attributes.read_bytes(),
            "target": self.repository.joinpath("target.py").read_bytes(),
        }

        completed = self._run_cli(
            owner="worker:neutral-global-attributes",
            specs=("probe.json",),
            environment={
                "GIT_ATTR_NOSYSTEM": "0",
                "GIT_CONFIG_COUNT": "1",
                "GIT_CONFIG_KEY_0": "core.attributesFile",
                "GIT_CONFIG_VALUE_0": os.fspath(attributes),
            },
        )

        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertTrue(json.loads(completed.stdout)["success"])
        self.assertFalse(marker.exists())
        after = {
            "status": self._git(
                "-C", self.repository, "status", "--porcelain=v1", "-z"
            ).stdout,
            "config": identity.common_dir.joinpath("config").read_bytes(),
            "attributes": attributes.read_bytes(),
            "target": self.repository.joinpath("target.py").read_bytes(),
        }
        self.assertEqual(after, before)
        self.assertTrue(audit_workspace(self.repository).is_ok(assert_clean=True))

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_cli_preallocation_refusal_reports_clean_owner_closeout(self) -> None:
        """An oversized live spec is budgeted and refused with exact zero-state JSON."""
        script = Path(scratch_workspace.__file__).resolve()
        oversized_spec = self.repository / "oversized-live-spec.json"
        oversized_spec.write_bytes(
            (self.repository / "probe.json").read_bytes() + b" " * (256 << 10)
        )
        source_before = oversized_spec.read_bytes()
        status_before = self._git(
            "-C", self.repository, "status", "--porcelain=v1", "-z"
        ).stdout
        completed = subprocess.run(
            [
                sys.executable,
                os.fspath(script),
                "run-probes",
                "--repo",
                os.fspath(self.repository),
                "--ref",
                self.base_sha,
                "--owner",
                "worker:oversized-cli-refusal",
                "--spec",
                "oversized-live-spec.json",
                "--max-live-owners",
                "2",
                "--max-managed-bytes",
                str(128 << 10),
                "--min-free-bytes",
                "1",
                "--json",
            ],
            cwd=self.cwd,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self.assertEqual(completed.returncode, 1, completed.stderr)
        evidence = json.loads(completed.stdout)
        self.assertEqual(
            evidence["admission"]["refusal_reason"], "max-managed-bytes-exceeded"
        )
        self.assertGreater(
            evidence["admission"]["estimate"]["allocated_bytes"], 256 << 10
        )
        self.assertTrue(evidence["owner_closeout"]["clean"])
        self.assertEqual(oversized_spec.read_bytes(), source_before)
        self.assertEqual(
            self._git("-C", self.repository, "status", "--porcelain=v1", "-z").stdout,
            status_before,
        )
        self.assertTrue(audit_workspace(self.repository).is_ok(assert_clean=True))

    def test_cli_validation_failures_emit_uniform_zero_allocation_evidence(
        self,
    ) -> None:
        """Accepted CLI grammar always returns the full envelope on validation refusal."""
        identity = resolve_repository(self.repository)
        managed_root = managed_root_for(identity)
        self.assertFalse(managed_root.exists())
        cases = (
            {
                "name": "unsafe-spec",
                "owner": "worker:unsafe-spec",
                "specs": ("../outside.json",),
                "overlays": (),
                "ref": self.base_sha,
                "closeout_clean": True,
            },
            {
                "name": "duplicate-declaration",
                "owner": "worker:duplicate-declaration",
                "specs": ("probe.json",),
                "overlays": ("probe.json",),
                "ref": self.base_sha,
                "closeout_clean": True,
            },
            {
                "name": "invalid-ref",
                "owner": "worker:invalid-ref",
                "specs": ("probe.json",),
                "overlays": (),
                "ref": "HEAD",
                "closeout_clean": True,
            },
            {
                "name": "invalid-owner",
                "owner": "invalid-owner",
                "specs": ("probe.json",),
                "overlays": (),
                "ref": self.base_sha,
                "closeout_clean": False,
            },
        )
        required_fields = {
            "repository",
            "source_root",
            "base_sha",
            "owner",
            "limits",
            "specs",
            "overlays",
            "admission",
            "results",
            "owner_closeout",
            "allocation_attempted",
            "allocation_created",
            "error",
            "success",
        }
        for case in cases:
            with self.subTest(case=case["name"]):
                completed = self._run_cli(
                    owner=str(case["owner"]),
                    specs=case["specs"],  # type: ignore[arg-type]
                    overlays=case["overlays"],  # type: ignore[arg-type]
                    ref=str(case["ref"]),
                )
                self.assertEqual(completed.returncode, 1, completed.stderr)
                evidence = json.loads(completed.stdout)
                self.assertTrue(required_fields.issubset(evidence))
                self.assertFalse(evidence["success"])
                self.assertFalse(evidence["allocation_created"])
                self.assertEqual(evidence["results"], [])
                self.assertIsNotNone(evidence["admission"])
                self.assertIn(
                    "validation-error", evidence["admission"]["refusal_reason"]
                )
                self.assertEqual(
                    evidence["owner_closeout"]["clean"], case["closeout_clean"]
                )
                if case["name"] == "invalid-owner":
                    self.assertIsNone(evidence["owner_closeout"]["path"])
                    self.assertIsNone(evidence["owner_closeout"]["registration_absent"])
                self.assertFalse(managed_root.exists())

        impossible = self._run_cli(
            repository=self.root / "not-a-repository",
            owner="worker:impossible-repository",
            specs=("probe.json",),
        )
        self.assertEqual(impossible.returncode, 1, impossible.stderr)
        evidence = json.loads(impossible.stdout)
        self.assertIsNone(evidence["repository"])
        self.assertIsNone(evidence["source_root"])
        self.assertIsNone(evidence["base_sha"])
        self.assertIsNone(evidence["owner_closeout"]["path"])
        self.assertIsNone(evidence["owner_closeout"]["lease_absent"])
        self.assertFalse(evidence["owner_closeout"]["clean"])
        self.assertFalse(evidence["allocation_created"])

    def test_cli_rejects_missing_or_symlink_specs_before_allocation(self) -> None:
        """Specs are immutable regular source files, never missing, symlinked, or sparse."""
        identity = resolve_repository(self.repository)
        managed_root = managed_root_for(identity)
        outside = self.root / "outside-probe.json"
        outside.write_bytes((self.repository / "probe.json").read_bytes())
        linked = self.repository / "linked-probe.json"
        linked.symlink_to(outside)
        sparse = self.repository / "sparse-probe.json"
        with sparse.open("wb") as stream:
            stream.seek(1 << 20)
            stream.write(b"{}")
        sparse_before = os.lstat(sparse)
        source_status = self._git(
            "-C", self.repository, "status", "--porcelain=v1", "-z"
        ).stdout
        outside_before = outside.read_bytes()
        link_before = os.readlink(linked)

        cases = [
            ("worker:symlink-spec", "linked-probe.json", "must not be a symlink"),
            ("worker:missing-spec", "missing-probe.json", "must exist"),
        ]
        if sparse_before.st_blocks * 512 < sparse_before.st_size:
            cases.append(
                ("worker:sparse-spec", "sparse-probe.json", "must not be sparse")
            )
        for owner, spec, expected in cases:
            with self.subTest(spec=spec):
                completed = self._run_cli(owner=owner, specs=(spec,))
                self.assertEqual(completed.returncode, 1, completed.stderr)
                evidence = json.loads(completed.stdout)
                self.assertIn(expected, evidence["admission"]["refusal_reason"])
                self.assertFalse(evidence["allocation_created"])
                self.assertTrue(evidence["owner_closeout"]["clean"])
                self.assertFalse(managed_root.exists())

        self.assertEqual(os.readlink(linked), link_before)
        self.assertEqual(outside.read_bytes(), outside_before)
        sparse_after = os.lstat(sparse)
        self.assertEqual(
            (sparse_after.st_size, sparse_after.st_blocks),
            (sparse_before.st_size, sparse_before.st_blocks),
        )
        self.assertEqual(
            self._git("-C", self.repository, "status", "--porcelain=v1", "-z").stdout,
            source_status,
        )

    def test_cli_rejects_invalid_spec_schema_before_allocation(self) -> None:
        """Runner-owned JSON/schema validation is pure and precedes worktree admission."""
        invalid_json = self.repository / "invalid-json-spec.json"
        invalid_json.write_bytes(b"{not valid JSON")
        invalid_schema = self.repository / "invalid-schema-spec.json"
        invalid_schema.write_text(
            json.dumps({"probes": [{"probe_id": "MISSING-FIELDS"}]}),
            encoding="utf-8",
        )
        source_before = {
            invalid_json.name: invalid_json.read_bytes(),
            invalid_schema.name: invalid_schema.read_bytes(),
            "status": self._git(
                "-C", self.repository, "status", "--porcelain=v1", "-z"
            ).stdout.encode(),
            "worktrees": self._git(
                "-C", self.repository, "worktree", "list", "--porcelain", "-z"
            ).stdout.encode(),
        }
        managed_root = managed_root_for(resolve_repository(self.repository))

        for owner, spec, expected in (
            ("worker:invalid-json-spec", invalid_json.name, "unreadable probe spec"),
            (
                "worker:invalid-schema-spec",
                invalid_schema.name,
                "malformed spec; missing",
            ),
        ):
            with self.subTest(spec=spec):
                completed = self._run_cli(owner=owner, specs=(spec,))
                self.assertEqual(completed.returncode, 1, completed.stderr)
                evidence = json.loads(completed.stdout)
                self.assertIn(expected, evidence["admission"]["refusal_reason"])
                self.assertFalse(evidence["allocation_attempted"])
                self.assertFalse(evidence["allocation_created"])
                self.assertTrue(evidence["owner_closeout"]["clean"])
                self.assertEqual(evidence["results"], [])
                self.assertFalse(managed_root.exists())

        self.assertEqual(invalid_json.read_bytes(), source_before[invalid_json.name])
        self.assertEqual(
            invalid_schema.read_bytes(), source_before[invalid_schema.name]
        )
        self.assertEqual(
            self._git(
                "-C", self.repository, "status", "--porcelain=v1", "-z"
            ).stdout.encode(),
            source_before["status"],
        )
        self.assertEqual(
            self._git(
                "-C", self.repository, "worktree", "list", "--porcelain", "-z"
            ).stdout.encode(),
            source_before["worktrees"],
        )

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_cli_rejects_semantic_probe_failures_before_allocation(self) -> None:
        """Pinned blobs plus live snapshots prove every runnable semantic precondition."""
        tests = self.repository / "tests"
        tests.mkdir()
        tests.joinpath("test_inventory.py").write_text(
            "import unittest\n\n"
            "class InventoryTests(unittest.TestCase):\n"
            "    def test_value(self):\n"
            "        pass\n",
            encoding="utf-8",
        )
        self.repository.joinpath("ambiguous-target.py").write_text(
            "TOKEN\nTOKEN\n", encoding="utf-8"
        )
        outside = self.root / "outside-semantic-target.py"
        outside.write_text("OUTSIDE\n", encoding="utf-8")
        linked_target = self.repository / "linked-target.py"
        linked_target.symlink_to(outside)
        self._commit_fixture_change("semantic preflight fixtures")

        base_probe = json.loads(
            (self.repository / "probe.json").read_text(encoding="utf-8")
        )["probes"][0]
        cases: list[tuple[str, dict[str, object], str]] = []

        absent = dict(base_probe)
        absent["payload_old"] = "VALUE = 999\n"
        cases.append(("payload-absent", {"probes": [absent]}, "payload-absent"))

        ambiguous = dict(base_probe)
        ambiguous.update(
            {
                "target_path": "ambiguous-target.py",
                "payload_old": "TOKEN\n",
                "payload_new": "REPLACED\n",
            }
        )
        cases.append(
            ("payload-ambiguous", {"probes": [ambiguous]}, "payload-ambiguous")
        )

        inert = dict(base_probe)
        inert["payload_new"] = inert["payload_old"]
        cases.append(("payload-inert", {"probes": [inert]}, "payload-inert"))

        unknown = dict(base_probe)
        unknown["predicted_reddened_tests"] = ["test_removed_prediction"]
        cases.append(
            (
                "predicted-test-unknown",
                {"probes": [unknown]},
                "predicted-test-unknown",
            )
        )

        undeclared_green = dict(base_probe)
        undeclared_green["predicted_reddened_tests"] = []
        cases.append(
            (
                "undeclared-green",
                {"probes": [undeclared_green]},
                "undeclared-green-prediction",
            )
        )

        traversal = dict(base_probe)
        traversal["target_path"] = "../outside-semantic-target.py"
        cases.append(
            (
                "target-traversal",
                {"probes": [traversal]},
                "target-outside-root",
            )
        )

        symlink_target = dict(base_probe)
        symlink_target.update(
            {
                "target_path": "linked-target.py",
                "payload_old": "OUTSIDE\n",
                "payload_new": "CHANGED\n",
            }
        )
        cases.append(
            (
                "target-symlink",
                {"probes": [symlink_target]},
                "target-missing",
            )
        )
        cases.append(("empty-spec", {"probes": []}, "no probes specified"))

        spec_bytes: dict[str, bytes] = {}
        for name, spec, _expected in cases:
            path = self.repository / f"semantic-{name}.json"
            path.write_text(json.dumps(spec), encoding="utf-8")
            spec_bytes[path.name] = path.read_bytes()

        identity = resolve_repository(self.repository)
        managed_root = managed_root_for(identity)
        status_before = self._git(
            "-C", self.repository, "status", "--porcelain=v1", "-z"
        ).stdout
        worktrees_before = self._git(
            "-C", self.repository, "worktree", "list", "--porcelain", "-z"
        ).stdout
        outside_before = outside.read_bytes()
        link_before = os.readlink(linked_target)

        for name, _spec, expected in cases:
            with self.subTest(case=name):
                spec_name = f"semantic-{name}.json"
                completed = self._run_cli(
                    owner=f"worker:semantic-{name}", specs=(spec_name,)
                )
                self.assertEqual(completed.returncode, 1, completed.stderr)
                evidence = json.loads(completed.stdout)
                self.assertIn(expected, evidence["admission"]["refusal_reason"])
                self.assertFalse(evidence["allocation_attempted"])
                self.assertFalse(evidence["allocation_created"])
                self.assertEqual(evidence["results"], [])
                self.assertTrue(evidence["owner_closeout"]["clean"])
                self.assertFalse(managed_root.exists())
                self.assertEqual(
                    self._git(
                        "-C",
                        self.repository,
                        "worktree",
                        "list",
                        "--porcelain",
                        "-z",
                    ).stdout,
                    worktrees_before,
                )

        self.assertEqual(
            {name: self.repository.joinpath(name).read_bytes() for name in spec_bytes},
            spec_bytes,
        )
        self.assertEqual(outside.read_bytes(), outside_before)
        self.assertEqual(os.readlink(linked_target), link_before)
        self.assertEqual(
            self._git("-C", self.repository, "status", "--porcelain=v1", "-z").stdout,
            status_before,
        )

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_preallocation_refusal_reports_existing_foreign_control(self) -> None:
        """Closeout never claims an untouched foreign owner-path control is absent."""
        owner = "worker:foreign-preallocation-control"
        probe = ScratchWorkspace(
            self.repository,
            owner,
            ref=self.base_sha,
            capacity_limits=self._limits(),
            temporary_root=self.platform_temp,
        )
        foreign_path = Path(_owner_closeout(probe, allocation_created=False).path)
        foreign_path.parent.mkdir(parents=True)
        foreign_path.write_bytes(b"foreign-control\x00")
        before = foreign_path.read_bytes()

        status, evidence = _run_probes(
            repository=self.repository,
            ref=self.base_sha,
            owner=owner,
            specs=("probe.json",),
            overlays=(),
            limits=self._limits(),
            temporary_root=self.platform_temp,
            capacity_estimator=self._estimate,
            disk_usage_reader=self._disk_usage,
        )

        self.assertEqual(status, 1)
        self.assertIn(
            "unsupported-managed-state", evidence["admission"]["refusal_reason"]
        )
        self.assertFalse(evidence["owner_closeout"]["path_absent"])
        self.assertFalse(evidence["owner_closeout"]["clean"])
        self.assertEqual(foreign_path.read_bytes(), before)

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_preallocation_refusal_reports_foreign_row_at_owner_path(self) -> None:
        """A foreign registry row at this owner path stays untouched and non-clean."""
        owner = "worker:foreign-owner-path-row"
        probe = ScratchWorkspace(
            self.repository,
            owner,
            ref=self.base_sha,
            capacity_limits=self._limits(),
            temporary_root=self.platform_temp,
        )
        foreign_path = Path(_owner_closeout(probe, allocation_created=False).path)
        self._add_fixture_worktree(foreign_path, "foreign-row-reason")
        control_before = (foreign_path / ".git").read_bytes()
        registry_before = self._git(
            "-C", self.repository, "worktree", "list", "--porcelain", "-z"
        ).stdout

        status, evidence = _run_probes(
            repository=self.repository,
            ref=self.base_sha,
            owner=owner,
            specs=("probe.json",),
            overlays=(),
            limits=self._limits(),
            temporary_root=self.platform_temp,
            capacity_estimator=self._estimate,
            disk_usage_reader=self._disk_usage,
        )

        self.assertEqual(status, 1)
        self.assertIn(
            "unsupported-managed-state", evidence["admission"]["refusal_reason"]
        )
        self.assertTrue(evidence["owner_closeout"]["lease_absent"])
        self.assertFalse(evidence["owner_closeout"]["registration_absent"])
        self.assertFalse(evidence["owner_closeout"]["path_absent"])
        self.assertFalse(evidence["owner_closeout"]["clean"])
        self.assertEqual((foreign_path / ".git").read_bytes(), control_before)
        self.assertEqual(
            self._git(
                "-C", self.repository, "worktree", "list", "--porcelain", "-z"
            ).stdout,
            registry_before,
        )

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_refusal_precedes_root_and_worktree_add_with_json_evidence(self) -> None:
        """Budget and failed-estimation refusals allocate no root, row, path, or bytes."""
        identity = resolve_repository(self.repository)
        managed_root = managed_root_for(identity, self.platform_temp)
        missing_limits = ScratchWorkspace(
            self.repository,
            "worker:missing-limits",
            ref=self.base_sha,
            temporary_root=self.platform_temp,
        )
        with (
            missing_limits,
            self.assertRaisesRegex(ScratchWorkspaceSafetyError, "requires explicit"),
        ):
            missing_limits.prepare()
        self.assertFalse(managed_root.exists())
        large_overlay = self.repository / "large-live-overlay.bin"
        large_overlay.write_bytes(b"live-overlay\x00" * (1 << 15))
        overlay_before = large_overlay.read_bytes()
        status_before = self._git(
            "-C", self.repository, "status", "--porcelain=v1", "-z"
        ).stdout
        original_run_git = scratch_workspace._run_git
        adds: list[tuple[str, ...]] = []

        def observe(*args: object, **kwargs: object) -> object:
            command = args[1]
            if (
                isinstance(command, (list, tuple))
                and "worktree" in command
                and "add" in command
            ):
                adds.append(tuple(os.fspath(part) for part in command))
            return original_run_git(*args, **kwargs)  # type: ignore[arg-type]

        with mock.patch.object(scratch_workspace, "_run_git", side_effect=observe):
            status, evidence = _run_probes(
                repository=self.repository,
                ref=self.base_sha,
                owner="worker:budget-refusal",
                specs=("probe.json",),
                overlays=("large-live-overlay.bin",),
                limits=self._limits(managed=(1 << 20) + (128 << 10)),
                temporary_root=self.platform_temp,
                capacity_estimator=self._estimate,
                disk_usage_reader=self._disk_usage,
            )
        self.assertEqual(status, 1)
        self.assertEqual(
            evidence["admission"]["refusal_reason"], "max-managed-bytes-exceeded"
        )
        self.assertGreater(
            evidence["admission"]["estimate"]["allocated_bytes"],
            (1 << 20) + len(overlay_before),
        )
        self.assertTrue(evidence["owner_closeout"]["clean"])
        self.assertEqual(adds, [])
        self.assertFalse(managed_root.exists())
        self.assertEqual(large_overlay.read_bytes(), overlay_before)
        self.assertEqual(
            self._git("-C", self.repository, "status", "--porcelain=v1", "-z").stdout,
            status_before,
        )
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

        def failed_estimate(
            _identity: object, _sha: str, _root: Path
        ) -> CheckoutEstimate:
            raise ScratchWorkspaceSafetyError("injected estimator failure")

        status, evidence = _run_probes(
            repository=self.repository,
            ref=self.base_sha,
            owner="worker:estimate-refusal",
            specs=("probe.json",),
            overlays=(),
            limits=self._limits(),
            temporary_root=self.platform_temp,
            capacity_estimator=failed_estimate,
            disk_usage_reader=self._disk_usage,
        )
        self.assertEqual(status, 1)
        self.assertIn("estimate-unavailable", evidence["admission"]["refusal_reason"])
        self.assertTrue(evidence["owner_closeout"]["clean"])
        self.assertFalse(managed_root.exists())

        status, evidence = _run_probes(
            repository=self.repository,
            ref=self.base_sha,
            owner="worker:free-space-refusal",
            specs=("probe.json",),
            overlays=(),
            limits=self._limits(),
            temporary_root=self.platform_temp,
            capacity_estimator=self._estimate,
            disk_usage_reader=lambda _path: (1 << 21, 0, (1 << 20) + 1),
        )
        self.assertEqual(status, 1)
        self.assertEqual(
            evidence["admission"]["refusal_reason"], "min-free-bytes-reserve"
        )
        self.assertTrue(evidence["owner_closeout"]["clean"])
        self.assertFalse(managed_root.exists())

        def underestimated(
            _identity: object, _sha: str, _root: Path
        ) -> CheckoutEstimate:
            return CheckoutEstimate(1, 1, 0, "injected under-estimate")

        status, evidence = _run_probes(
            repository=self.repository,
            ref=self.base_sha,
            owner="worker:post-allocation-refusal",
            specs=("probe.json",),
            overlays=(),
            limits=self._limits(),
            temporary_root=self.platform_temp,
            capacity_estimator=underestimated,
            disk_usage_reader=self._disk_usage,
        )
        self.assertEqual(status, 1)
        self.assertEqual(
            evidence["admission"]["refusal_reason"],
            "checkout-exceeded-conservative-estimate",
        )
        self.assertTrue(evidence["owner_closeout"]["clean"])
        self.assertFalse(managed_root.exists())
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )
        for limits in (
            (0, 1, 1),
            (1, 0, 1),
            (1, 1, 0),
        ):
            with (
                self.subTest(limits=limits),
                self.assertRaises(ScratchWorkspaceSafetyError),
            ):
                CapacityLimits(*limits)

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_post_add_overlay_setup_failure_reports_allocation_and_cleans(self) -> None:
        """An injected post-add copy failure reports the allocation it cleaned."""
        overlay = self.repository / "live-overlay.txt"
        overlay.write_bytes(b"live overlay bytes")
        source_before = overlay.read_bytes()
        status_before = self._git(
            "-C", self.repository, "status", "--porcelain=v1", "-z"
        ).stdout
        identity = resolve_repository(self.repository)
        managed_root = managed_root_for(identity, self.platform_temp)
        original_run_git = scratch_workspace._run_git
        original_copy = scratch_workspace._copy_overlay_snapshot
        adds: list[tuple[str, ...]] = []

        def observe(*args: object, **kwargs: object) -> object:
            command = args[1]
            if (
                isinstance(command, (list, tuple))
                and "worktree" in command
                and "add" in command
            ):
                adds.append(tuple(os.fspath(part) for part in command))
            return original_run_git(*args, **kwargs)  # type: ignore[arg-type]

        def fail_overlay_copy(snapshot: object, target: Path) -> None:
            if getattr(snapshot, "relative", None) == Path("live-overlay.txt"):
                raise ScratchWorkspaceSafetyError(
                    "injected post-add overlay setup failure"
                )
            original_copy(snapshot, target)  # type: ignore[arg-type]

        with (
            mock.patch.object(scratch_workspace, "_run_git", side_effect=observe),
            mock.patch.object(
                scratch_workspace,
                "_copy_overlay_snapshot",
                side_effect=fail_overlay_copy,
            ),
        ):
            status, evidence = _run_probes(
                repository=self.repository,
                ref=self.base_sha,
                owner="worker:post-add-setup-failure",
                specs=("probe.json",),
                overlays=("live-overlay.txt",),
                limits=self._limits(),
                temporary_root=self.platform_temp,
                capacity_estimator=self._estimate,
                disk_usage_reader=self._disk_usage,
            )

        self.assertEqual(status, 1)
        self.assertEqual(len(adds), 1)
        self.assertTrue(evidence["allocation_attempted"])
        self.assertTrue(evidence["allocation_created"])
        self.assertTrue(evidence["admission"]["admitted"])
        self.assertIsNotNone(evidence["admission"]["estimate"])
        self.assertIsNone(evidence["admission"]["refusal_reason"])
        self.assertIsNone(evidence["admission"]["managed_logical_bytes_after"])
        self.assertIsNone(evidence["admission"]["managed_allocated_bytes_after"])
        self.assertIsNone(evidence["admission"]["free_bytes_after"])
        self.assertIn("injected post-add overlay setup failure", evidence["error"])
        self.assertTrue(evidence["owner_closeout"]["clean"])
        self.assertEqual(evidence["results"], [])
        self.assertFalse(managed_root.exists())
        self.assertEqual(overlay.read_bytes(), source_before)
        self.assertEqual(
            self._git("-C", self.repository, "status", "--porcelain=v1", "-z").stdout,
            status_before,
        )

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_add_error_after_registration_reports_and_cleans_allocation(self) -> None:
        """A nonzero add after exact registration cannot masquerade as zero allocation."""
        identity = resolve_repository(self.repository)
        managed_root = managed_root_for(identity, self.platform_temp)
        source_before = self._git(
            "-C", self.repository, "status", "--porcelain=v1", "-z"
        ).stdout
        original_run_git = scratch_workspace._run_git
        injected = False

        def fail_after_registration(*args: object, **kwargs: object) -> object:
            nonlocal injected
            command = args[1]
            result = original_run_git(*args, **kwargs)  # type: ignore[arg-type]
            if (
                not injected
                and isinstance(command, (list, tuple))
                and "worktree" in command
                and "add" in command
            ):
                injected = True
                raise ScratchWorkspaceSafetyError(
                    "injected Git add error after registration"
                )
            return result

        with mock.patch.object(
            scratch_workspace, "_run_git", side_effect=fail_after_registration
        ):
            status, evidence = _run_probes(
                repository=self.repository,
                ref=self.base_sha,
                owner="worker:add-after-registration-error",
                specs=("probe.json",),
                overlays=(),
                limits=self._limits(),
                temporary_root=self.platform_temp,
                capacity_estimator=self._estimate,
                disk_usage_reader=self._disk_usage,
            )

        self.assertEqual(status, 1)
        self.assertTrue(injected)
        self.assertTrue(evidence["allocation_attempted"])
        self.assertTrue(evidence["allocation_created"])
        self.assertTrue(evidence["admission"]["admitted"])
        self.assertIsNone(evidence["admission"]["managed_allocated_bytes_after"])
        self.assertIn("after registration", evidence["error"])
        self.assertTrue(evidence["owner_closeout"]["clean"])
        self.assertFalse(managed_root.exists())
        self.assertEqual(
            self._git("-C", self.repository, "status", "--porcelain=v1", "-z").stdout,
            source_before,
        )

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_unsafe_or_duplicate_live_inputs_refuse_before_allocation(self) -> None:
        directory_overlay = self.repository / "directory-overlay"
        directory_overlay.mkdir()
        (directory_overlay / "unsafe-link").symlink_to(self.root)
        status, evidence = _run_probes(
            repository=self.repository,
            ref=self.base_sha,
            owner="worker:directory-overlay",
            specs=("probe.json",),
            overlays=("directory-overlay",),
            limits=self._limits(),
            temporary_root=self.platform_temp,
            capacity_estimator=self._estimate,
            disk_usage_reader=self._disk_usage,
        )
        self.assertEqual(status, 1)
        self.assertIn("absolute symlink", evidence["admission"]["refusal_reason"])
        self.assertFalse(evidence["allocation_attempted"])
        self.assertTrue(evidence["owner_closeout"]["clean"])
        root = managed_root_for(resolve_repository(self.repository), self.platform_temp)
        self.assertFalse(root.exists())
        status, evidence = _run_probes(
            repository=self.repository,
            ref=self.base_sha,
            owner="worker:duplicate-live-input",
            specs=("probe.json",),
            overlays=("probe.json",),
            limits=self._limits(),
            temporary_root=self.platform_temp,
            capacity_estimator=self._estimate,
            disk_usage_reader=self._disk_usage,
        )
        self.assertEqual(status, 1)
        self.assertIn("exactly once", evidence["admission"]["refusal_reason"])
        self.assertFalse(evidence["allocation_created"])
        self.assertTrue(evidence["owner_closeout"]["clean"])
        self.assertFalse(root.exists())

        status, evidence = _run_probes(
            repository=self.repository,
            ref=self.base_sha,
            owner="worker:prefix-collision",
            specs=("probe.json",),
            overlays=("probe.json/child",),
            limits=self._limits(),
            temporary_root=self.platform_temp,
            capacity_estimator=self._estimate,
            disk_usage_reader=self._disk_usage,
        )
        self.assertEqual(status, 1)
        self.assertIn("prefix collisions", evidence["admission"]["refusal_reason"])
        self.assertFalse(evidence["allocation_attempted"])
        self.assertFalse(evidence["allocation_created"])
        self.assertTrue(evidence["owner_closeout"]["clean"])
        self.assertFalse(root.exists())

        pinned_directory = self.repository / "pinned-overlay-directory"
        pinned_directory.mkdir()
        pinned_directory.joinpath("child.txt").write_text(
            "pinned child\n", encoding="utf-8"
        )
        self._commit_fixture_change("pinned overlay directory")
        pinned_directory.joinpath("child.txt").unlink()
        pinned_directory.rmdir()
        pinned_directory.write_text("live leaf replacement\n", encoding="utf-8")
        worktrees_before = self._git(
            "-C", self.repository, "worktree", "list", "--porcelain", "-z"
        ).stdout
        status, evidence = _run_probes(
            repository=self.repository,
            ref=self.base_sha,
            owner="worker:pinned-directory-collision",
            specs=("probe.json",),
            overlays=(pinned_directory.name,),
            limits=self._limits(),
            temporary_root=self.platform_temp,
            capacity_estimator=self._estimate,
            disk_usage_reader=self._disk_usage,
        )
        self.assertEqual(status, 1)
        self.assertIn(
            "replace a pinned directory", evidence["admission"]["refusal_reason"]
        )
        self.assertFalse(evidence["allocation_attempted"])
        self.assertFalse(evidence["allocation_created"])
        self.assertTrue(evidence["owner_closeout"]["clean"])
        self.assertFalse(root.exists())
        self.assertEqual(
            self._git(
                "-C", self.repository, "worktree", "list", "--porcelain", "-z"
            ).stdout,
            worktrees_before,
        )

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_two_live_owners_overlap_and_duplicate_or_third_refuse(self) -> None:
        """Allocation lock is short: peers execute together and owner-cap refusal is zero-state."""
        limits = self._limits(owners=2, managed=1 << 33)
        workspaces = [
            ScratchWorkspace(
                self.repository,
                f"worker:parallel-{index}",
                ref=self.base_sha,
                capacity_limits=limits,
                temporary_root=self.platform_temp,
                _capacity_estimator=self._estimate,
                _disk_usage_reader=self._disk_usage,
            )
            for index in range(2)
        ]
        errors: list[BaseException] = []
        lock = threading.Lock()

        def worker(workspace: ScratchWorkspace) -> None:
            try:
                with workspace:
                    workspace.run(
                        (
                            sys.executable,
                            "-c",
                            "from pathlib import Path; import time; "
                            "Path('started').write_text('ready', encoding='utf-8'); "
                            "\nwhile not Path('release').exists(): time.sleep(0.01)",
                        )
                    )
            except BaseException as error:
                with lock:
                    errors.append(error)

        threads = [
            threading.Thread(target=worker, args=(workspace,))
            for workspace in workspaces
        ]
        for thread in threads:
            thread.start()
        deadline = time.monotonic() + 30
        while not all(
            workspace.path is not None
            and workspace.checkout_path.joinpath("started").exists()
            for workspace in workspaces
        ):
            if time.monotonic() >= deadline:
                self.fail(f"parallel children did not overlap: {errors}")
            time.sleep(0.02)
        live = audit_workspace(self.repository, temporary_root=self.platform_temp)
        self.assertTrue(live.is_ok(), live.as_dict())
        self.assertEqual(live.managed_registered_count, 2)

        original_run_git = scratch_workspace._run_git
        adds: list[tuple[str, ...]] = []

        def observe(*args: object, **kwargs: object) -> object:
            command = args[1]
            if (
                isinstance(command, (list, tuple))
                and "worktree" in command
                and "add" in command
            ):
                adds.append(tuple(os.fspath(part) for part in command))
            return original_run_git(*args, **kwargs)  # type: ignore[arg-type]

        try:
            with mock.patch.object(scratch_workspace, "_run_git", side_effect=observe):
                for owner, reason in (
                    ("worker:parallel-0", "duplicate-owner"),
                    ("worker:parallel-third", "max-live-owners-exceeded"),
                ):
                    refused = ScratchWorkspace(
                        self.repository,
                        owner,
                        ref=self.base_sha,
                        capacity_limits=limits,
                        temporary_root=self.platform_temp,
                        _capacity_estimator=self._estimate,
                        _disk_usage_reader=self._disk_usage,
                    )
                    with refused, self.assertRaises(CapacityAdmissionError) as raised:
                        refused.prepare()
                    self.assertEqual(raised.exception.evidence.refusal_reason, reason)
            self.assertEqual(adds, [])
            unchanged = audit_workspace(
                self.repository, temporary_root=self.platform_temp
            )
            self.assertEqual(unchanged.managed_registered_count, 2)

            workspaces[0].checkout_path.joinpath("release").touch()
            threads[0].join(timeout=30)
            self.assertFalse(threads[0].is_alive())
            self.assertTrue(_owner_closeout(workspaces[0]).clean)
            peer_live = audit_workspace(
                self.repository, temporary_root=self.platform_temp
            )
            self.assertTrue(peer_live.is_ok(), peer_live.as_dict())
            self.assertEqual(peer_live.managed_registered_count, 1)
        finally:
            if workspaces[1].path is not None:
                workspaces[1].checkout_path.joinpath("release").touch()
            for thread in threads:
                thread.join(timeout=30)
        self.assertEqual(errors, [])
        self.assertTrue(_owner_closeout(workspaces[1]).clean)
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_cli_duplicate_owner_refusal_preserves_live_exact_owner(self) -> None:
        """A colliding invocation proves only its nonce absent and leaves the owner live."""
        owner = "worker:cli-duplicate-live"
        limits = CapacityLimits(2, 1 << 30, 1)
        live = ScratchWorkspace(
            self.repository,
            owner,
            ref=self.base_sha,
            capacity_limits=limits,
        )
        with live:
            path = live.prepare()
            control = path / "live-owner-control"
            control.write_bytes(b"live-owner-bytes\x00")
            control_before = control.read_bytes()
            git_before = (path / ".git").read_bytes()
            registry_before = self._git(
                "-C", self.repository, "worktree", "list", "--porcelain", "-z"
            ).stdout

            completed = self._run_cli(owner=owner, specs=("probe.json",))

            self.assertEqual(completed.returncode, 1, completed.stderr)
            evidence = json.loads(completed.stdout)
            self.assertEqual(evidence["admission"]["refusal_reason"], "duplicate-owner")
            self.assertFalse(evidence["allocation_created"])
            self.assertTrue(evidence["owner_closeout"]["lease_absent"])
            self.assertFalse(evidence["owner_closeout"]["registration_absent"])
            self.assertFalse(evidence["owner_closeout"]["path_absent"])
            self.assertFalse(evidence["owner_closeout"]["clean"])
            self.assertEqual(control.read_bytes(), control_before)
            self.assertEqual((path / ".git").read_bytes(), git_before)
            self.assertEqual(
                self._git(
                    "-C", self.repository, "worktree", "list", "--porcelain", "-z"
                ).stdout,
                registry_before,
            )
            current = audit_workspace(self.repository)
            self.assertTrue(current.is_ok(), current.as_dict())
            self.assertEqual(current.managed_registered_count, 1)
        self.assertTrue(audit_workspace(self.repository).is_ok(assert_clean=True))

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_missing_skip_worktree_overlay_refuses_before_allocation(self) -> None:
        """A sparse omission cannot be misrepresented as an intentional deletion overlay."""
        sparse = self.repository / "sparse-overlay.txt"
        sparse.write_bytes(b"tracked sparse control\n")
        self._commit_fixture_change("tracked sparse overlay")
        self._git(
            "-C",
            self.repository,
            "update-index",
            "--skip-worktree",
            "sparse-overlay.txt",
        )
        sparse.unlink()
        status_before = self._git(
            "-C", self.repository, "status", "--porcelain=v1", "-z"
        ).stdout

        status, evidence = _run_probes(
            repository=self.repository,
            ref=self.base_sha,
            owner="worker:skip-worktree-overlay",
            specs=("probe.json",),
            overlays=("sparse-overlay.txt",),
            limits=self._limits(),
            temporary_root=self.platform_temp,
            capacity_estimator=self._estimate,
            disk_usage_reader=self._disk_usage,
        )

        self.assertEqual(status, 1)
        self.assertIn("skip-worktree", evidence["admission"]["refusal_reason"])
        self.assertFalse(evidence["allocation_created"])
        self.assertTrue(evidence["owner_closeout"]["clean"])
        self.assertFalse(
            managed_root_for(
                resolve_repository(self.repository), self.platform_temp
            ).exists()
        )
        self.assertFalse(sparse.exists())
        self.assertEqual(
            self._git("-C", self.repository, "status", "--porcelain=v1", "-z").stdout,
            status_before,
        )

    def test_real_estimator_neutralizes_custom_filter_before_allocation(self) -> None:
        (self.repository / ".gitattributes").write_text(
            "target.py filter=custom\n", encoding="utf-8"
        )
        self._commit_fixture_change("custom checkout filter")
        self._assert_real_estimator_admits(
            "1 declared checkout filters neutralized per command (custom)"
        )

    def test_real_estimator_bounds_crlf_transform_before_allocation(self) -> None:
        expanded = self.repository / "expanded.txt"
        expanded.write_bytes(b"line\n" * 20_000)
        (self.repository / ".gitattributes").write_text(
            "expanded.txt text eol=crlf\n", encoding="utf-8"
        )
        self._commit_fixture_change("CRLF checkout transform")
        self._assert_real_estimator_admits("CRLF worst case")

    def test_real_estimator_bounds_autocrlf_config_before_allocation(self) -> None:
        self._git("-C", self.repository, "config", "core.autocrlf", "true")
        self._assert_real_estimator_admits("CRLF worst case")

    def test_real_estimator_neutralizes_a_non_pointer_lfs_declaration(
        self,
    ) -> None:
        """A blob declared `filter=lfs` that is not a pointer is still just a blob.

        Its size used to be unknowable because the estimator parsed the pointer to learn
        what the smudge would fetch.  With the driver neutralized nothing is fetched, so
        a malformed pointer stops being a reason to refuse the whole repository.
        """
        (self.repository / ".gitattributes").write_text(
            "target.py filter=lfs\n", encoding="utf-8"
        )
        self._git("-C", self.repository, "add", ".gitattributes")
        self._git("-C", self.repository, "commit", "-qm", "invalid lfs checkout")
        self.base_sha = self._git(
            "-C", self.repository, "rev-parse", "HEAD"
        ).stdout.strip()
        self._assert_real_estimator_admits(
            "1 declared checkout filters neutralized per command (lfs)"
        )

    def test_real_estimator_admits_valid_lfs_without_shared_admin_writes(
        self,
    ) -> None:
        """The reason LFS used to refuse was the shared write, so that is what is asserted.

        Admission is the change; `.git/lfs` staying byte-identical is the property the old
        refusal existed to protect, and it must survive the shape being admitted.
        """
        asset = self.repository / "asset.bin"
        asset.write_text(
            "version https://git-lfs.github.com/spec/v1\n"
            f"oid sha256:{'1' * 64}\n"
            "size 12345\n",
            encoding="utf-8",
        )
        self._git("-C", self.repository, "add", "asset.bin")
        (self.repository / ".gitattributes").write_text(
            "asset.bin filter=lfs -text\n", encoding="utf-8"
        )
        self._git("-C", self.repository, "add", ".gitattributes")
        self._git("-C", self.repository, "commit", "-qm", "valid LFS pointer")
        self.base_sha = self._git(
            "-C", self.repository, "rev-parse", "HEAD"
        ).stdout.strip()
        lfs_root = self.repository / ".git" / "lfs"

        def lfs_snapshot() -> tuple[tuple[str, int, bytes], ...]:
            if not lfs_root.exists():
                return ()
            rows: list[tuple[str, int, bytes]] = []
            for path in sorted(lfs_root.rglob("*"), key=os.fspath):
                info = os.lstat(path)
                data = (
                    os.fsencode(os.readlink(path))
                    if path.is_symlink()
                    else path.read_bytes()
                    if path.is_file()
                    else b""
                )
                rows.append((path.relative_to(lfs_root).as_posix(), info.st_mode, data))
            return tuple(rows)

        before = lfs_snapshot()
        self._assert_real_estimator_admits(
            "1 declared checkout filters neutralized per command (lfs)"
        )
        self.assertEqual(lfs_snapshot(), before)

    def test_real_estimator_bounds_submodule_before_allocation(self) -> None:
        self._git(
            "-C",
            self.repository,
            "update-index",
            "--add",
            "--cacheinfo",
            f"160000,{self.base_sha},vendor/submodule",
        )
        self._git("-C", self.repository, "commit", "-qm", "gitlink checkout")
        self.base_sha = self._git(
            "-C", self.repository, "rev-parse", "HEAD"
        ).stdout.strip()
        self._assert_real_estimator_admits("submodule entries counted as empty")

    def test_relocation_recovers_only_exact_stale_prior_digest_lease(self) -> None:
        """Moved-repo recovery is registry-driven and preserves live/foreign controls."""
        project_root = Path(__file__).resolve().parents[1]
        crash_script = """
from pathlib import Path
import os
import signal
import sys
from references.scratch_workspace import CapacityLimits, ScratchWorkspace

with ScratchWorkspace(
    Path(sys.argv[1]),
    'worker:relocated-crash',
    ref=sys.argv[2],
    capacity_limits=CapacityLimits(8, 1 << 32, 1),
    temporary_root=Path(sys.argv[3]),
) as workspace:
    path = workspace.prepare()
    (path / 'crash-control').write_bytes(b'exact stale bytes')
    os.kill(os.getpid(), signal.SIGKILL)
"""
        crashed = subprocess.run(
            [
                sys.executable,
                "-c",
                crash_script,
                os.fspath(self.repository),
                self.base_sha,
                os.fspath(self.platform_temp),
            ],
            cwd=project_root,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self.assertLess(crashed.returncode, 0, crashed.stderr)
        old_identity = resolve_repository(self.repository)
        old_root = managed_root_for(old_identity, self.platform_temp)
        stale_path = old_root / scratch_workspace._owner_path_name(
            "worker:relocated-crash"
        )
        self.assertEqual(
            stale_path.joinpath("crash-control").read_bytes(), b"exact stale bytes"
        )

        live_owner = "worker:relocated-live"
        live_start = ScratchWorkspace(
            self.repository,
            "worker:identity-source",
            ref=self.base_sha,
        ).lease.process_start
        live_path = old_root / scratch_workspace._owner_path_name(live_owner)
        self._add_fixture_worktree(
            live_path,
            Lease(
                old_identity.value,
                live_owner,
                os.getpid(),
                live_start,
                "a" * 32,
                self.base_sha,
            ).to_reason(),
        )
        live_path.joinpath("live-control").write_bytes(b"live bytes")
        malformed_path = old_root / "malformed-control"
        self._add_fixture_worktree(malformed_path, "not-a-managed-lease")
        malformed_path.joinpath("malformed-control").write_bytes(b"malformed bytes")
        unregistered = old_root / "unregistered-control"
        unregistered.mkdir()
        unregistered.joinpath("keep").write_bytes(b"unregistered bytes")
        foreign = self.platform_temp / "foreign-control"
        foreign.mkdir()
        foreign.joinpath("keep").write_bytes(b"foreign bytes")

        moved_repository = self.root / "moved foreign target"
        self.repository.rename(moved_repository)
        self.repository = moved_repository
        before_controls = {
            "live": live_path.joinpath("live-control").read_bytes(),
            "live-git": live_path.joinpath(".git").read_bytes(),
            "malformed": malformed_path.joinpath("malformed-control").read_bytes(),
            "malformed-git": malformed_path.joinpath(".git").read_bytes(),
            "unregistered": unregistered.joinpath("keep").read_bytes(),
            "foreign": foreign.joinpath("keep").read_bytes(),
        }
        relocated = audit_workspace(self.repository, temporary_root=self.platform_temp)
        stale_row = next(
            row for row in relocated.rows if row.path == os.fspath(stale_path)
        )
        self.assertEqual(stale_row.lease_state, "stale")
        self.assertIn("prior-digest-lease", stale_row.issues)
        live_row = next(
            row for row in relocated.rows if row.path == os.fspath(live_path)
        )
        self.assertEqual(live_row.lease_state, "live")

        recovery = recover_stale_workspaces(
            self.repository, temporary_root=self.platform_temp
        )
        self.assertEqual(recovery.reclaimed, (stale_path,))
        self.assertIn(live_path, recovery.preserved)
        self.assertFalse(stale_path.exists())
        self.assertEqual(
            {
                "live": live_path.joinpath("live-control").read_bytes(),
                "live-git": live_path.joinpath(".git").read_bytes(),
                "malformed": malformed_path.joinpath("malformed-control").read_bytes(),
                "malformed-git": malformed_path.joinpath(".git").read_bytes(),
                "unregistered": unregistered.joinpath("keep").read_bytes(),
                "foreign": foreign.joinpath("keep").read_bytes(),
            },
            before_controls,
        )

        refused = ScratchWorkspace(
            self.repository,
            "worker:after-live-relocation",
            ref=self.base_sha,
            capacity_limits=self._limits(),
            temporary_root=self.platform_temp,
            _capacity_estimator=self._estimate,
            _disk_usage_reader=self._disk_usage,
        )
        with refused, self.assertRaises(CapacityAdmissionError) as raised:
            refused.prepare()
        self.assertIn(
            "prior-digest lease is live",
            raised.exception.evidence.refusal_reason or "",
        )
        self.assertFalse(
            managed_root_for(
                resolve_repository(self.repository), self.platform_temp
            ).exists()
        )

    def test_relocation_pointer_repair_is_retryable_after_clean_failure(self) -> None:
        """An already-current exact pointer remains recoverable after interrupted cleanup."""
        project_root = Path(__file__).resolve().parents[1]
        crash_script = """
from pathlib import Path
import os
import signal
import sys
from references.scratch_workspace import CapacityLimits, ScratchWorkspace

with ScratchWorkspace(
    Path(sys.argv[1]),
    'worker:relocated-retry',
    ref=sys.argv[2],
    capacity_limits=CapacityLimits(4, 1 << 32, 1),
    temporary_root=Path(sys.argv[3]),
) as workspace:
    path = workspace.prepare()
    (path / 'retry-control').write_bytes(b'exact retry bytes')
    os.kill(os.getpid(), signal.SIGKILL)
"""
        crashed = subprocess.run(
            [
                sys.executable,
                "-c",
                crash_script,
                os.fspath(self.repository),
                self.base_sha,
                os.fspath(self.platform_temp),
            ],
            cwd=project_root,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self.assertLess(crashed.returncode, 0, crashed.stderr)
        old_identity = resolve_repository(self.repository)
        old_root = managed_root_for(old_identity, self.platform_temp)
        stale_path = old_root / scratch_workspace._owner_path_name(
            "worker:relocated-retry"
        )
        foreign = old_root / "foreign-retry-control"
        foreign.mkdir()
        foreign.joinpath("control").write_bytes(b"foreign retry bytes")
        foreign_before = foreign.joinpath("control").read_bytes()

        moved = self.root / "retry moved repository"
        self.repository.rename(moved)
        self.repository = moved
        moved_identity = resolve_repository(self.repository)
        original_run_git = scratch_workspace._run_git
        failed = False

        def fail_first_clean(*args: object, **kwargs: object) -> object:
            nonlocal failed
            source_root = Path(os.fspath(args[0]))
            command = args[1]
            if (
                not failed
                and source_root.absolute() == stale_path.absolute()
                and isinstance(command, (list, tuple))
                and tuple(command[-2:]) == ("clean", "-ffdx")
            ):
                failed = True
                raise ScratchWorkspaceSafetyError("injected relocated clean failure")
            return original_run_git(*args, **kwargs)  # type: ignore[arg-type]

        with mock.patch.object(
            scratch_workspace, "_run_git", side_effect=fail_first_clean
        ):
            interrupted = recover_stale_workspaces(
                self.repository, temporary_root=self.platform_temp
            )

        self.assertTrue(failed)
        self.assertEqual(interrupted.reclaimed, ())
        self.assertIn(stale_path, interrupted.preserved)
        self.assertTrue(stale_path.exists())
        self.assertEqual(
            stale_path.joinpath("retry-control").read_bytes(), b"exact retry bytes"
        )
        pointer = stale_path.joinpath(".git").read_bytes()
        self.assertIn(os.fsencode(moved_identity.common_dir), pointer)
        self.assertEqual(foreign.joinpath("control").read_bytes(), foreign_before)

        recovered = recover_stale_workspaces(
            self.repository, temporary_root=self.platform_temp
        )
        self.assertEqual(recovered.reclaimed, (stale_path,))
        self.assertFalse(stale_path.exists())
        self.assertEqual(foreign.joinpath("control").read_bytes(), foreign_before)
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    def _seed_committed_notes(self) -> Path:
        """Commit an ignore rule plus one tracked leaf the round can then change."""
        (self.repository / ".gitignore").write_text("ignored.txt\n", encoding="utf-8")
        notes = self.repository / "notes.txt"
        notes.write_text("committed\n", encoding="utf-8")
        self._commit_fixture_change("notes baseline")
        return notes

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_overlay_from_diff_matches_the_equivalent_explicit_overlay_run(
        self,
    ) -> None:
        """The derived set is this round's diff, and both routes run the same probe."""
        notes = self._seed_committed_notes()
        notes.write_text("modified live\n", encoding="utf-8")
        (self.repository / "untracked.txt").write_text("live\n", encoding="utf-8")
        (self.repository / "ignored.txt").write_text("build output\n", encoding="utf-8")

        derived_status, derived = _run_probes(
            repository=self.repository,
            ref=self.base_sha,
            owner="worker:overlay-from-diff",
            specs=("probe.json",),
            overlays=(),
            overlay_from_diff=self.base_sha,
            limits=self._limits(),
            temporary_root=self.platform_temp,
            capacity_estimator=self._estimate,
            disk_usage_reader=self._disk_usage,
        )
        explicit_status, explicit = _run_probes(
            repository=self.repository,
            ref=self.base_sha,
            owner="worker:overlay-explicit",
            specs=("probe.json",),
            overlays=("notes.txt", "untracked.txt"),
            limits=self._limits(),
            temporary_root=self.platform_temp,
            capacity_estimator=self._estimate,
            disk_usage_reader=self._disk_usage,
        )

        self.assertEqual(derived["overlays"], ["notes.txt", "untracked.txt"])
        self.assertEqual(derived["overlays"], explicit["overlays"])
        self.assertEqual(derived_status, explicit_status)
        self.assertEqual(derived_status, 0)
        self.assertEqual(
            [(row["spec"], row["returncode"]) for row in derived["results"]],
            [(row["spec"], row["returncode"]) for row in explicit["results"]],
        )
        self.assertEqual(
            [
                (probe["probe_id"], probe["verdict"], probe["reddened"])
                for row in derived["results"]
                for probe in row["evidence"]["results"]
            ],
            [
                (probe["probe_id"], probe["verdict"], probe["reddened"])
                for row in explicit["results"]
                for probe in row["evidence"]["results"]
            ],
        )
        self.assertTrue(derived["owner_closeout"]["clean"])
        self.assertTrue(
            audit_workspace(self.repository, temporary_root=self.platform_temp).is_ok(
                assert_clean=True
            )
        )

    @unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
    def test_overlay_from_diff_without_changes_runs_with_an_empty_overlay_set(
        self,
    ) -> None:
        """No diff and no untracked work is an ordinary run, never a refusal."""
        status, evidence = _run_probes(
            repository=self.repository,
            ref=self.base_sha,
            owner="worker:overlay-from-diff-empty",
            specs=("probe.json",),
            overlays=(),
            overlay_from_diff=self.base_sha,
            limits=self._limits(),
            temporary_root=self.platform_temp,
            capacity_estimator=self._estimate,
            disk_usage_reader=self._disk_usage,
        )

        self.assertEqual(status, 0)
        self.assertEqual(evidence["overlays"], [])
        self.assertTrue(evidence["owner_closeout"]["clean"])

    def test_overlay_from_diff_names_a_deleted_path_instead_of_dropping_it(
        self,
    ) -> None:
        """A deleted diff entry refuses by name before any allocation is attempted."""
        notes = self._seed_committed_notes()
        notes.unlink()

        status, evidence = _run_probes(
            repository=self.repository,
            ref=self.base_sha,
            owner="worker:overlay-from-diff-deleted",
            specs=("probe.json",),
            overlays=(),
            overlay_from_diff=self.base_sha,
            limits=self._limits(),
            temporary_root=self.platform_temp,
            capacity_estimator=self._estimate,
            disk_usage_reader=self._disk_usage,
        )

        self.assertEqual(status, 1)
        reason = evidence["admission"]["refusal_reason"]
        self.assertIn("no source leaf", reason)
        self.assertIn("notes.txt", reason)
        self.assertFalse(evidence["allocation_attempted"])
        self.assertTrue(evidence["owner_closeout"]["clean"])

    def test_overlay_from_diff_names_a_moved_path_instead_of_dropping_it(
        self,
    ) -> None:
        self._seed_committed_notes()
        self._git("-C", self.repository, "mv", "notes.txt", "moved-notes.txt")

        status, evidence = _run_probes(
            repository=self.repository,
            ref=self.base_sha,
            owner="worker:overlay-from-diff-moved",
            specs=("probe.json",),
            overlays=(),
            overlay_from_diff=self.base_sha,
            limits=self._limits(),
            temporary_root=self.platform_temp,
            capacity_estimator=self._estimate,
            disk_usage_reader=self._disk_usage,
        )

        self.assertEqual(status, 1)
        self.assertEqual(
            evidence["admission"]["refusal_reason"],
            "validation-error:ScratchWorkspaceSafetyError:--overlay-from-diff derived overlay paths with no source leaf: notes.txt",
        )
        self.assertFalse(evidence["allocation_attempted"])
        self.assertTrue(evidence["owner_closeout"]["clean"])

    def test_overlay_from_diff_refuses_a_path_the_caller_also_declared(self) -> None:
        """The union keeps the exactly-once rule instead of deduplicating silently."""
        notes = self._seed_committed_notes()
        notes.write_text("modified live\n", encoding="utf-8")

        status, evidence = _run_probes(
            repository=self.repository,
            ref=self.base_sha,
            owner="worker:overlay-from-diff-duplicate",
            specs=("probe.json",),
            overlays=("notes.txt",),
            overlay_from_diff=self.base_sha,
            limits=self._limits(),
            temporary_root=self.platform_temp,
            capacity_estimator=self._estimate,
            disk_usage_reader=self._disk_usage,
        )

        self.assertEqual(status, 1)
        reason = evidence["admission"]["refusal_reason"]
        self.assertIn("an overlay path may be declared only once", reason)
        self.assertIn("notes.txt", reason)
        self.assertFalse(evidence["allocation_attempted"])

    def test_derived_unsafe_path_is_named_rather_than_silently_dropped(self) -> None:
        """A derived name the leaf rules reject ends the run naming that exact path."""
        identity = resolve_repository(self.repository)

        def fake_git(
            _root: Path, args: Sequence[str], **_kwargs: object
        ) -> subprocess.CompletedProcess[str]:
            stdout = ".git/config\0" if args[0] == "diff" else ""
            return subprocess.CompletedProcess(list(args), 0, stdout, "")

        with (
            mock.patch.object(scratch_workspace, "_run_git", fake_git),
            self.assertRaises(ScratchWorkspaceSafetyError) as caught,
        ):
            scratch_workspace._derive_diff_overlay_paths(identity, self.base_sha)

        self.assertIn("unsafe overlay paths", str(caught.exception))
        self.assertIn(".git/config", str(caught.exception))

    def test_cli_accepts_overlay_from_diff_and_reaches_the_derivation(self) -> None:
        """The flag is wired from argparse through to the derived refusal."""
        notes = self._seed_committed_notes()
        notes.unlink()

        code, stdout, _stderr = self._run_main_in_process(
            "run-probes",
            "--repo",
            os.fspath(self.repository),
            "--ref",
            self.base_sha,
            "--owner",
            "worker:cli-overlay-from-diff",
            "--spec",
            "probe.json",
            "--overlay-from-diff",
            self.base_sha,
            "--max-live-owners",
            "2",
            "--max-managed-bytes",
            str(1 << 30),
            "--min-free-bytes",
            "1",
            "--json",
        )

        self.assertEqual(code, 1)
        payload = json.loads(stdout)
        self.assertIn("notes.txt", payload["admission"]["refusal_reason"])
        self.assertFalse(payload["allocation_attempted"])


@unittest.skipUnless(_SANDBOX_BOUNDARY_AVAILABLE, _SANDBOX_BOUNDARY_SKIP_REASON)
@test_level(E2E_LEVEL)
class ManagedSpecPackingTests(unittest.TestCase):
    """IMPL-04 serial spec packing, reset evidence, and cross-spec fail-stop."""

    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="managed-spec-packing-")
        self.root = Path(self.temporary.name)
        self.repository = self.root / "foreign target"
        self.platform_temp = self.root / "platform temp"
        self.platform_temp.mkdir()
        self._git("init", "-q", self.repository)
        self._git(
            "-C", self.repository, "config", "user.email", "tests@example.invalid"
        )
        self._git("-C", self.repository, "config", "user.name", "Packing Tests")
        (self.repository / "target.py").write_text("VALUE = 1\n", encoding="utf-8")
        (self.repository / "test_target.py").write_text(
            "import unittest\n"
            "import target\n\n"
            "class TargetTests(unittest.TestCase):\n"
            "    def test_value(self):\n"
            "        self.assertEqual(target.VALUE, 1)\n"
            "    def test_other(self):\n"
            "        self.assertTrue(True)\n",
            encoding="utf-8",
        )
        # A tracked line no test reads. Mutating it is a real change in the bytes
        # that the suite cannot see, which is how `IV-04`'s unobservable empty
        # difference is reproduced against the real managed child.
        (self.repository / "note.py").write_text(
            "NOTE = 'nothing reads this line'\n", encoding="utf-8"
        )
        self.command = f"{sys.executable} -m unittest -v test_target"
        self._write_spec("legacy-a.json", grouped=False)
        self._write_spec("legacy-b.json", grouped=False)
        self._write_spec("grouped-mismatch.json", grouped=True)
        successful = json.loads(
            (self.repository / "grouped-mismatch.json").read_text(encoding="utf-8")
        )
        successful["probes"][0]["predicted_reddened_tests"] = [
            "test_target.TargetTests.test_value"
        ]
        successful_plan = successful["evidence_plan"]
        successful_plan["raw_assertion_count"] = 1
        successful_plan["selected_assertions"] = ["assert-value"]
        successful_plan["groups"][0]["members"] = [
            {
                "assertion_id": "assert-value",
                "predicted_reddened_tests": ["test_target.TargetTests.test_value"],
            }
        ]
        (self.repository / "grouped-success.json").write_text(
            json.dumps(successful), encoding="utf-8"
        )
        refused = json.loads(
            (self.repository / "grouped-mismatch.json").read_text(encoding="utf-8")
        )
        refused["probes"][0]["payload_old"] = "VALUE = 9\n"
        (self.repository / "grouped-refused.json").write_text(
            json.dumps(refused), encoding="utf-8"
        )
        self._git("-C", self.repository, "add", ".")
        self._git("-C", self.repository, "commit", "-qm", "base")
        self.base_sha = self._git(
            "-C", self.repository, "rev-parse", "HEAD"
        ).stdout.strip()

    def tearDown(self) -> None:
        self.temporary.cleanup()

    @staticmethod
    def _git(*args: str | Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", *(os.fspath(arg) for arg in args)],
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    @staticmethod
    def _estimate(_identity: object, _sha: str, _root: Path) -> CheckoutEstimate:
        return CheckoutEstimate(1 << 20, 1 << 19, 0, "packing test estimate")

    @staticmethod
    def _disk_usage(_path: Path) -> tuple[int, int, int]:
        return (1 << 34, 0, 1 << 34)

    @staticmethod
    def _limits() -> CapacityLimits:
        return CapacityLimits(2, 1 << 30, 1)

    def _write_spec(self, name: str, *, grouped: bool) -> None:
        probe = {
            "probe_id": "P1",
            "target_path": "target.py",
            "payload_old": "VALUE = 1\n",
            "payload_new": "VALUE = 2\n",
            "command": self.command,
            "predicted_reddened_tests": (
                [
                    "test_target.TargetTests.test_value",
                    "test_target.TargetTests.test_other",
                ]
                if grouped
                else ["test_value"]
            ),
        }
        payload: dict[str, object] = {"probes": [probe]}
        if grouped:
            payload["evidence_plan"] = {
                "raw_assertion_count": 4,
                "selected_assertions": ["assert-value", "assert-other"],
                "pilot_group_ids": ["G1"],
                "planned_total_actions": 2,
                "groups": [
                    {
                        "group_id": "G1",
                        "probe_id": "P1",
                        "command_group_id": "C1",
                        "planned_baseline_source": "measured",
                        "planned_mutation_actions": 1,
                        "planned_total_actions": 2,
                        "pilot_compile_safety": (
                            "changes one complete assignment; the module remains parseable"
                        ),
                        "members": [
                            {
                                "assertion_id": "assert-value",
                                "predicted_reddened_tests": [
                                    "test_target.TargetTests.test_value"
                                ],
                            },
                            {
                                "assertion_id": "assert-other",
                                "predicted_reddened_tests": [
                                    "test_target.TargetTests.test_other"
                                ],
                            },
                        ],
                    }
                ],
            }
        (self.repository / name).write_text(json.dumps(payload), encoding="utf-8")

    def _run(
        self, specs: tuple[str, ...], *, capabilities: Sequence[str] = ()
    ) -> tuple[int, dict[str, Any]]:
        return _run_probes(
            repository=self.repository,
            ref=self.base_sha,
            owner="integrator:packing",
            specs=specs,
            overlays=(),
            limits=self._limits(),
            temporary_root=self.platform_temp,
            capacity_estimator=self._estimate,
            disk_usage_reader=self._disk_usage,
            capabilities=capabilities,
        )

    def test_each_safe_spec_gets_one_reset_and_validated_child_evidence(self) -> None:
        before = (self.repository / "target.py").read_bytes()

        status, evidence = self._run(("legacy-a.json", "legacy-b.json"))

        self.assertEqual(status, 0, evidence)
        rows = evidence["results"]
        self.assertEqual(len(rows), 2)
        self.assertEqual([row["reset"]["count"] for row in rows], [1, 1])
        self.assertTrue(all(row["evidence"]["mode"] == "singleton" for row in rows))
        self.assertTrue(all(json.loads(row["stdout"])["success"] for row in rows))
        batch = evidence["batch_evidence"]
        self.assertEqual(batch["reset_count"], 2)
        self.assertEqual(batch["command_actions"], 4)
        self.assertEqual(batch["specs_started"], 2)
        self.assertEqual(batch["specs_skipped"], 0)
        self.assertGreaterEqual(batch["duration_seconds"], 0.0)
        self.assertGreaterEqual(batch["reset_duration_seconds"], 0.0)
        self.assertEqual((self.repository / "target.py").read_bytes(), before)
        self.assertTrue(evidence["owner_closeout"]["clean"])

    def test_an_unobservable_empty_difference_is_refused_inside_the_child(self) -> None:
        """`IV-04`, measured through the real managed entry point.

        The child's `TMPDIR`, `TMP` and `TEMP` all point at
        `<worktree>/.scratch-child-tmp`, so a probe whose only observer cannot
        see its subject reddens nothing. That empty difference used to be
        published as a `mismatch` a verifier read as an inert assertion; it is
        now a named refusal, and the name reaches the run's JSON.
        """
        payload = {
            "probes": [
                {
                    "probe_id": "P1",
                    "target_path": "note.py",
                    "payload_old": "NOTE = 'nothing reads this line'\n",
                    "payload_new": "NOTE = 'still nothing reads this line'\n",
                    "command": self.command,
                    "predicted_reddened_tests": ["test_value"],
                }
            ]
        }
        (self.repository / "unobservable.json").write_text(
            json.dumps(payload), encoding="utf-8"
        )

        status, evidence = self._run(("unobservable.json",))

        self.assertEqual(status, 1, evidence)
        child = json.loads(evidence["results"][0]["stdout"])
        result = child["results"][0]
        self.assertEqual(result["verdict"], "refused", result)
        self.assertIn("temp-root-contained", result["reasons"][0])
        self.assertIn(".scratch-child-tmp", result["reasons"][0])
        self.assertEqual(result["reddened"], [])
        self.assertEqual(result["caveat"], "")
        self.assertTrue(evidence["owner_closeout"]["clean"])

    def test_external_temporary_storage_capability_lets_a_git_fixture_probe_observe(
        self,
    ) -> None:
        """`IMPL-1`: `run-probes` can forward `external-temporary-storage`.

        The probe subject's own test builds a Git repository under the effective
        temporary root and only trusts what it reads back from there. Without the
        capability that root is `<worktree>/.scratch-child-tmp` — inside the probe
        root — so the fixture cannot tell the mutation happened and the plan is
        refused as `temp-root-contained`, exactly like the sibling test above. With
        `external-temporary-storage` the lease-owned root sits outside the probe
        root, the fixture genuinely observes the mutation, and the run scores an
        ordinary verdict with a clean, now-absent, external directory.
        """
        (self.repository / "test_capability_fixture.py").write_text(
            "import subprocess\n"
            "import tempfile\n"
            "import unittest\n"
            "from pathlib import Path\n\n"
            "import target\n\n"
            "class CapabilityFixtureTests(unittest.TestCase):\n"
            "    def test_value_outside_a_nested_git_fixture(self):\n"
            "        probe_root = Path.cwd().resolve()\n"
            "        fixture_root = Path(\n"
            "            tempfile.mkdtemp(prefix='probe-git-fixture-')\n"
            "        ).resolve()\n"
            "        subprocess.run(\n"
            "            ['git', 'init', '-q', str(fixture_root)], check=True\n"
            "        )\n"
            "        subprocess.run(\n"
            "            ['git', '-C', str(fixture_root), 'config', 'user.email',\n"
            "             't@t.invalid'],\n"
            "            check=True,\n"
            "        )\n"
            "        subprocess.run(\n"
            "            ['git', '-C', str(fixture_root), 'config', 'user.name', 'T'],\n"
            "            check=True,\n"
            "        )\n"
            "        marker = fixture_root / 'value.txt'\n"
            "        marker.write_text(str(target.VALUE), encoding='utf-8')\n"
            "        subprocess.run(\n"
            "            ['git', '-C', str(fixture_root), 'add', '.'], check=True\n"
            "        )\n"
            "        subprocess.run(\n"
            "            ['git', '-C', str(fixture_root), 'commit', '-qm', 'probe'],\n"
            "            check=True,\n"
            "        )\n"
            "        contained = (\n"
            "            fixture_root == probe_root or probe_root in fixture_root.parents\n"
            "        )\n"
            "        observed = (\n"
            "            '1' if contained else marker.read_text(encoding='utf-8')\n"
            "        )\n"
            "        self.assertEqual(observed, '1')\n",
            encoding="utf-8",
        )
        capability_probe = {
            "probes": [
                {
                    "probe_id": "P1",
                    "target_path": "target.py",
                    "payload_old": "VALUE = 1\n",
                    "payload_new": "VALUE = 2\n",
                    "command": (
                        f"{sys.executable} -m unittest -v test_capability_fixture"
                    ),
                    "predicted_reddened_tests": [
                        "test_value_outside_a_nested_git_fixture"
                    ],
                }
            ]
        }
        (self.repository / "capability-fixture.json").write_text(
            json.dumps(capability_probe), encoding="utf-8"
        )
        self._git("-C", self.repository, "add", ".")
        self._git("-C", self.repository, "commit", "-qm", "add capability fixture")
        self.base_sha = self._git(
            "-C", self.repository, "rev-parse", "HEAD"
        ).stdout.strip()

        refused_status, refused_evidence = self._run(("capability-fixture.json",))

        self.assertEqual(refused_status, 1, refused_evidence)
        refused_child = json.loads(refused_evidence["results"][0]["stdout"])
        refused_result = refused_child["results"][0]
        self.assertEqual(refused_result["verdict"], "refused", refused_result)
        self.assertIn("temp-root-contained", refused_result["reasons"][0])
        self.assertIn(".scratch-child-tmp", refused_result["reasons"][0])
        self.assertEqual(refused_result["reddened"], [])
        self.assertTrue(refused_evidence["owner_closeout"]["clean"])

        scored_status, scored_evidence = self._run(
            ("capability-fixture.json",),
            capabilities=("external-temporary-storage",),
        )

        self.assertEqual(scored_status, 0, scored_evidence)
        self.assertEqual(
            scored_evidence["capabilities"], ["external-temporary-storage"]
        )
        scored_child = json.loads(scored_evidence["results"][0]["stdout"])
        scored_result = scored_child["results"][0]
        self.assertNotEqual(scored_result["verdict"], "refused", scored_result)
        self.assertEqual(
            scored_result["reddened"], ["test_value_outside_a_nested_git_fixture"]
        )
        closeout = scored_evidence["owner_closeout"]
        self.assertTrue(closeout["clean"])
        self.assertIsNotNone(closeout["resource_path"])
        self.assertTrue(closeout["resource_path_absent"])

    def test_a_static_invalid_plan_refuses_before_allocation(self) -> None:
        payload = json.loads(
            (self.repository / "legacy-a.json").read_text(encoding="utf-8")
        )
        payload["evidence_plan"] = None
        (self.repository / "plan-invalid.json").write_text(
            json.dumps(payload), encoding="utf-8"
        )

        status, evidence = self._run(("plan-invalid.json",))

        # No checkout is allocated for a plan that cannot run: the refusal is
        # the whole result, and no singleton batch is substituted for it.
        self.assertEqual(status, 1)
        self.assertFalse(evidence["allocation_attempted"])
        self.assertEqual(evidence["results"], [])
        selection = evidence["selections"]["plan-invalid.json"]
        self.assertEqual(selection["mode"], "refused")
        self.assertEqual(selection["reason"], "evidence-plan-invalid-before-allocation")
        self.assertNotIn("candidate-", selection["reason"])

    def test_selection_drift_refuses_before_child_or_action(self) -> None:
        """A changed source cannot swap a selected singleton for a grouped child."""
        source = self.repository / "legacy-a.json"
        replacement = (self.repository / "grouped-success.json").read_bytes()
        mutated = False

        def mutate_before_snapshot(
            _identity: object, _sha: str, _root: Path
        ) -> CheckoutEstimate:
            nonlocal mutated
            self.assertFalse(mutated, "the estimator is called once per allocation")
            source.write_bytes(replacement)
            mutated = True
            return self._estimate(_identity, _sha, _root)

        status, evidence = _run_probes(
            repository=self.repository,
            ref=self.base_sha,
            owner="integrator:selection-drift",
            specs=("legacy-a.json",),
            overlays=(),
            limits=self._limits(),
            temporary_root=self.platform_temp,
            capacity_estimator=mutate_before_snapshot,
            disk_usage_reader=self._disk_usage,
        )

        self.assertTrue(mutated)
        self.assertEqual(status, 1)
        self.assertFalse(evidence["allocation_attempted"])
        self.assertEqual(evidence["results"], [])
        self.assertEqual(evidence["batch_evidence"]["children_started"], 0)
        self.assertEqual(evidence["batch_evidence"]["known_command_actions"], 0)
        self.assertEqual(evidence["selections"]["legacy-a.json"]["mode"], "singleton")
        self.assertIn("grouping selection drifted before allocation", evidence["error"])
        self.assertTrue(evidence["owner_closeout"]["clean"])

    def test_a_retired_grouping_route_key_refuses_before_allocation(self) -> None:
        for retired in ("candidate-grouped-v3", "full-singleton", "group-everything"):
            with self.subTest(retired=retired):
                payload = json.loads(
                    (self.repository / "legacy-a.json").read_text(encoding="utf-8")
                )
                payload["grouping_route"] = retired
                (self.repository / "bad-route.json").write_text(
                    json.dumps(payload), encoding="utf-8"
                )

                status, evidence = self._run(("bad-route.json",))

                self.assertEqual(status, 1)
                self.assertFalse(evidence["allocation_attempted"])
                self.assertEqual(evidence["results"], [])
                self.assertEqual(
                    evidence["selections"]["bad-route.json"]["mode"], "refused"
                )

    def test_child_selection_must_exactly_echo_the_preallocation_digest(self) -> None:
        spec = probe_runner.load_spec(self.repository / "grouped-success.json")
        full = probe_runner.BatchEvidence(
            spec,
            (
                probe_runner.Result(
                    "P1",
                    "match",
                    reddened=spec.probes[0].predicted,
                    ran="2",
                    baseline_ran="2",
                    baseline_source="measured",
                    restore_verified=True,
                    baseline_actions=1,
                    mutation_actions=1,
                ),
            ),
            0.0,
            0.0,
        ).as_dict()
        forged = json.loads(json.dumps(full))
        forged["selection"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ScratchWorkspaceSafetyError, "selection"):
            scratch_workspace._validated_probe_evidence(
                json.dumps(forged),
                0,
                expected_mode="grouped",
                expected_selection=spec.selection,
            )

    def test_grouped_failure_skips_later_specs_without_reset_or_fallback(self) -> None:
        before = (self.repository / "target.py").read_bytes()

        status, evidence = self._run(("grouped-mismatch.json", "legacy-b.json"))

        self.assertEqual(status, 1)
        rows = evidence["results"]
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["evidence"]["mode"], "grouped")
        self.assertTrue(rows[0]["evidence"]["fail_stop"]["triggered"])
        self.assertEqual(rows[1]["returncode"], None)
        self.assertTrue(rows[1]["skipped"])
        self.assertEqual(rows[1]["reset"]["count"], 0)
        self.assertIn("singleton", rows[1]["skip_reason"])
        batch = evidence["batch_evidence"]
        self.assertEqual(batch["specs_started"], 1)
        self.assertEqual(batch["specs_skipped"], 1)
        self.assertTrue(batch["grouped_fail_stop"])
        self.assertEqual(batch["recommendation"], "singleton")
        self.assertFalse(batch["automatic_fallback_executed"])
        self.assertEqual((self.repository / "target.py").read_bytes(), before)
        self.assertTrue(evidence["owner_closeout"]["clean"])

    def test_grouped_preexecution_refusal_records_all_specs_as_skipped(self) -> None:
        status, evidence = self._run(("grouped-refused.json", "legacy-b.json"))

        self.assertEqual(status, 1)
        self.assertFalse(evidence["allocation_attempted"])
        self.assertFalse(evidence["allocation_created"])
        rows = evidence["results"]
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(row["skipped"] for row in rows))
        self.assertTrue(all(row["reset"]["count"] == 0 for row in rows))
        self.assertTrue(
            all("grouped-preexecution-refusal" in row["skip_reason"] for row in rows)
        )
        batch = evidence["batch_evidence"]
        self.assertEqual(batch["specs_started"], 0)
        self.assertEqual(batch["specs_skipped"], 2)
        self.assertEqual(batch["recommendation"], "singleton")
        self.assertFalse(batch["automatic_fallback_executed"])
        self.assertTrue(evidence["owner_closeout"]["clean"])

    def test_malformed_child_json_is_a_named_refusal(self) -> None:
        cases = (
            ("not-json", 0, "one JSON evidence object"),
            ("[]", 0, "must be an object"),
            (json.dumps({"schema_version": 1}), 0, "is missing"),
        )
        for stdout, returncode, expected in cases:
            with (
                self.subTest(stdout=stdout),
                self.assertRaisesRegex(ScratchWorkspaceSafetyError, expected),
            ):
                scratch_workspace._validated_probe_evidence(stdout, returncode)

        spec = probe_runner.load_spec(self.repository / "legacy-a.json")
        valid = probe_runner.execute_with_evidence(spec, self.repository).as_dict()
        child_returncode = 0 if valid["success"] else 1
        self.assertEqual(
            scratch_workspace._validated_probe_evidence(
                json.dumps(valid),
                child_returncode,
                expected_mode="singleton",
            ),
            valid,
        )
        malformed_nested = json.loads(json.dumps(valid))
        malformed_nested["counters"]["command_actions"] = []
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "non-negative integers"
        ):
            scratch_workspace._validated_probe_evidence(
                json.dumps(malformed_nested),
                child_returncode,
                expected_mode="singleton",
            )
        with self.assertRaisesRegex(ScratchWorkspaceSafetyError, "source spec"):
            scratch_workspace._validated_probe_evidence(
                json.dumps(valid), child_returncode, expected_mode="grouped"
            )
        deep_cases = (
            (
                "inflated group actions",
                lambda payload: payload["groups"][0]["actions"].update(total=99),
                "group action/identity",
            ),
            (
                "missing planned actions",
                lambda payload: payload["groups"][0].update(planned_actions={}),
                "group action/identity",
            ),
            (
                "malformed result row",
                lambda payload: payload.update(results=["malformed"]),
                "result row/schema",
            ),
        )
        for name, mutate, expected in deep_cases:
            malformed = json.loads(json.dumps(valid))
            mutate(malformed)
            with (
                self.subTest(case=name),
                self.assertRaisesRegex(ScratchWorkspaceSafetyError, expected),
            ):
                scratch_workspace._validated_probe_evidence(
                    json.dumps(malformed),
                    child_returncode,
                    expected_mode="singleton",
                )

        dropped = json.loads(json.dumps(valid))
        dropped["results"] = []
        dropped["counters"].update(
            {
                "groups_started": 0,
                "groups_matched": 0,
                "groups_skipped": 0,
                "baselines_measured": 0,
                "baselines_inherited": 0,
                "baseline_actions": 0,
                "mutation_actions": 0,
                "command_actions": 0,
                "restorations_verified": 0,
            }
        )
        dropped["economics"]["G"] = 0
        dropped["economics"]["observed_command_actions"] = 0
        dropped["duration"]["baseline_seconds"] = 0.0
        dropped["duration"]["mutation_seconds"] = 0.0
        dropped["success"] = True
        with self.assertRaisesRegex(ScratchWorkspaceSafetyError, "exactly cover"):
            scratch_workspace._validated_probe_evidence(
                json.dumps(dropped), 0, expected_mode="singleton"
            )

    def test_malformed_grouped_child_evidence_fail_stops_with_unknown_actions(
        self,
    ) -> None:
        refusal = ScratchWorkspaceSafetyError("injected malformed child JSON")
        with mock.patch.object(
            scratch_workspace, "_validated_probe_evidence", side_effect=refusal
        ):
            status, evidence = self._run(("grouped-success.json", "legacy-b.json"))

        self.assertEqual(status, 1)
        first, second = evidence["results"]
        self.assertTrue(first["child_started"])
        self.assertEqual(first["child_attempts"], 1)
        self.assertIsNone(first["evidence"])
        self.assertIn("malformed child JSON", first["evidence_error"])
        self.assertTrue(second["skipped"])
        batch = evidence["batch_evidence"]
        self.assertTrue(batch["grouped_fail_stop"])
        self.assertEqual(batch["recommendation"], "singleton")
        self.assertIsNone(batch["command_actions"])
        self.assertEqual(batch["known_command_actions"], 0)
        self.assertEqual(batch["children_without_validated_evidence"], 1)
        self.assertEqual(batch["failed_child_attempts"], 1)
        self.assertEqual(batch["command_action_evidence"], "partial-unavailable")

    def test_grouped_child_rederives_formula_and_full_member_discrimination(
        self,
    ) -> None:
        spec = probe_runner.load_spec(self.repository / "grouped-mismatch.json")
        self.assertEqual(spec.errors, [])
        predicted = spec.probes[0].predicted
        full = probe_runner.BatchEvidence(
            spec,
            (
                probe_runner.Result(
                    "P1",
                    "match",
                    reddened=predicted,
                    ran="2",
                    baseline_ran="2",
                    baseline_source="measured",
                    restore_verified=True,
                    baseline_actions=1,
                    mutation_actions=1,
                ),
            ),
            0.0,
            0.0,
        ).as_dict()
        self.assertEqual(
            scratch_workspace._validated_probe_evidence(
                json.dumps(full), 0, expected_mode="grouped"
            ),
            full,
        )

        wrong_formula = json.loads(json.dumps(full))
        wrong_formula["plan"]["raw_assertion_count"] = 9
        wrong_formula["economics"]["A"] = 9
        with self.assertRaisesRegex(ScratchWorkspaceSafetyError, "A/S/pilot"):
            scratch_workspace._validated_probe_evidence(
                json.dumps(wrong_formula), 0, expected_mode="grouped"
            )

        partial = probe_runner.BatchEvidence(
            spec,
            (
                probe_runner.Result(
                    "P1",
                    "match",
                    reddened=(predicted[0],),
                    baseline_source="measured",
                    restore_verified=True,
                    baseline_actions=1,
                    mutation_actions=1,
                ),
            ),
            0.0,
            0.0,
        ).as_dict()
        self.assertTrue(partial["success"])
        self.assertFalse(partial["groups"][0]["members"][1]["observed_discrimination"])
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "predictions/planned actions"
        ):
            scratch_workspace._validated_probe_evidence(
                json.dumps(partial), 0, expected_mode="grouped"
            )

        neutral = probe_runner.BatchEvidence(
            spec,
            (
                probe_runner.Result(
                    "P1",
                    "green-control",
                    baseline_source="measured",
                    restore_verified=True,
                    baseline_actions=1,
                    mutation_actions=1,
                ),
            ),
            0.0,
            0.0,
        ).as_dict()
        self.assertFalse(neutral["success"])
        self.assertTrue(neutral["fail_stop"]["triggered"])
        forged_neutral = json.loads(json.dumps(neutral))
        forged_neutral["fail_stop"].update(
            {
                "triggered": False,
                "failed_group_id": None,
                "recommendation": None,
            }
        )
        with self.assertRaisesRegex(ScratchWorkspaceSafetyError, "fail-stop"):
            scratch_workspace._validated_probe_evidence(
                json.dumps(forged_neutral), 1, expected_mode="grouped"
            )

        validate_only = probe_runner.BatchEvidence(
            spec, (probe_runner.Result("P1", "valid"),), 0.0, 0.0
        ).as_dict()
        with self.assertRaisesRegex(ScratchWorkspaceSafetyError, "validate-only"):
            scratch_workspace._validated_probe_evidence(
                json.dumps(validate_only), 0, expected_mode="grouped"
            )

        no_actions = probe_runner.BatchEvidence(
            spec,
            (
                probe_runner.Result(
                    "P1",
                    "match",
                    reddened=predicted,
                    ran="2",
                    baseline_ran="2",
                    baseline_source="measured",
                    restore_verified=True,
                ),
            ),
            0.0,
            0.0,
        ).as_dict()
        self.assertTrue(no_actions["success"])
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "complete action, restore, or collection"
        ):
            scratch_workspace._validated_probe_evidence(
                json.dumps(no_actions), 0, expected_mode="grouped"
            )

        no_collection = json.loads(json.dumps(full))
        no_collection["results"][0]["ran"] = ""
        no_collection["results"][0]["baseline_ran"] = ""
        with self.assertRaisesRegex(
            ScratchWorkspaceSafetyError, "complete action, restore, or collection"
        ):
            scratch_workspace._validated_probe_evidence(
                json.dumps(no_collection), 0, expected_mode="grouped"
            )

    def test_legacy_child_allows_repeated_bare_prediction_singletons(self) -> None:
        payload = json.loads(
            (self.repository / "legacy-a.json").read_text(encoding="utf-8")
        )
        second = json.loads(json.dumps(payload["probes"][0]))
        second["probe_id"] = "P2"
        payload["probes"].append(second)
        spec = probe_runner.parse_spec_bytes(
            json.dumps(payload).encode(), "legacy.json"
        )
        self.assertEqual(spec.errors, [])
        evidence = probe_runner.BatchEvidence(
            spec,
            (
                probe_runner.Result(
                    "P1",
                    "match",
                    reddened=("test_value",),
                    ran="1",
                    baseline_ran="1",
                    baseline_source="measured",
                    restore_verified=True,
                    baseline_actions=1,
                    mutation_actions=1,
                ),
                probe_runner.Result(
                    "P2",
                    "match",
                    reddened=("test_value",),
                    ran="1",
                    baseline_ran="1",
                    baseline_source="inherited",
                    restore_verified=True,
                    mutation_actions=1,
                ),
            ),
            0.0,
            0.0,
        ).as_dict()

        accepted = scratch_workspace._validated_probe_evidence(
            json.dumps(evidence), 0, expected_mode="singleton"
        )

        self.assertEqual(accepted["counters"]["groups_matched"], 2)
        self.assertEqual(accepted["pre_run_action_plan"]["planned_total_actions"], 3)

    def test_one_spec_grouped_failure_still_recommends_full_singleton(self) -> None:
        status, evidence = self._run(("grouped-mismatch.json",))

        self.assertEqual(status, 1)
        batch = evidence["batch_evidence"]
        self.assertTrue(batch["grouped_fail_stop"])
        self.assertEqual(batch["specs_skipped"], 0)
        self.assertEqual(batch["recommendation"], "singleton")
        self.assertFalse(batch["automatic_fallback_executed"])

    def test_reset_failure_is_recorded_before_the_grouped_child_boundary(self) -> None:
        original_run_git = scratch_workspace._run_git
        resets = 0

        def fail_second_reset(*args: object, **kwargs: object) -> object:
            nonlocal resets
            command = args[1]
            if (
                isinstance(command, (list, tuple))
                and "reset" in command
                and "--hard" in command
            ):
                resets += 1
                if resets == 2:
                    raise scratch_workspace.ScratchWorkspaceError(
                        "injected reset failure"
                    )
            return original_run_git(*args, **kwargs)  # type: ignore[arg-type]

        with mock.patch.object(
            scratch_workspace, "_run_git", side_effect=fail_second_reset
        ):
            status, evidence = self._run(
                ("legacy-a.json", "grouped-success.json", "legacy-b.json")
            )

        self.assertEqual(status, 1)
        first, failed, skipped = evidence["results"]
        self.assertTrue(first["child_started"])
        self.assertFalse(failed["child_started"])
        self.assertEqual(failed["reset"]["count"], 1)
        self.assertEqual(failed["reset"]["failures"], 1)
        self.assertIn("injected reset failure", failed["evidence_error"])
        self.assertTrue(skipped["skipped"])
        batch = evidence["batch_evidence"]
        self.assertEqual(batch["reset_count"], 2)
        self.assertEqual(batch["reset_failures"], 1)
        self.assertTrue(batch["grouped_fail_stop"])
        self.assertEqual(batch["recommendation"], "singleton")
        self.assertEqual(batch["command_actions"], 2)
        self.assertEqual(batch["command_action_evidence"], "complete")
        self.assertTrue(evidence["owner_closeout"]["clean"])


if __name__ == "__main__":
    unittest.main()
