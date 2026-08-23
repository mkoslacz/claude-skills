from __future__ import annotations

import base64
import hashlib
import io
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import FrozenInstanceError
from pathlib import Path
from types import SimpleNamespace
from typing import cast
from unittest.mock import patch

from references import finding_guard
from tests import test_report_content_contract as report_contract
from tools import lifecycle_gate_dispatch as dispatch


ROOT = Path(__file__).resolve().parents[1]
SOURCE_WITH_MARKER = """# Review

## Findings
| ID | Severity | Problem |
|---|---|---|
| OP-01 | medium | staged role |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/review.md#OP-01` | marker | `python3 -c \"open('MARKER', 'w').write('ran')\"` | absent |

## Handoff
- Source: `operator request`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `/impl-guide docs/audits/review.md`
"""


class LifecycleGateDispatchTests(unittest.TestCase):
    def git(self, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", "-C", str(root), *args],
            check=True,
            capture_output=True,
            text=True,
        )

    def staged_source(self) -> tuple[tempfile.TemporaryDirectory[str], Path]:
        directory = tempfile.TemporaryDirectory()
        root = Path(directory.name)
        self.git(root, "init", "-q")
        self.git(root, "config", "user.email", "test@example.com")
        self.git(root, "config", "user.name", "Test")
        path = root / "docs/audits/review.md"
        path.parent.mkdir(parents=True)
        path.write_text(SOURCE_WITH_MARKER, encoding="utf-8")
        self.git(root, "add", "--", "docs/audits/review.md")
        return directory, root

    def staged_lifecycle_package(
        self, *, omit_start_profile: bool = False
    ) -> tuple[tempfile.TemporaryDirectory[str], Path, Path]:
        """One staged source → guide → report package for both V3 arms."""

        directory = tempfile.TemporaryDirectory()
        root = Path(directory.name)
        self.git(root, "init", "-q")
        self.git(root, "config", "user.email", "test@example.com")
        self.git(root, "config", "user.name", "Test")
        documents = {
            "docs/audits/review.md": """# Review

## Findings
| ID | Severity | Problem |
|---|---|---|
| OP-01 | medium | staged package |

## Handoff
- Source: `operator request`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `/impl-guide docs/audits/review.md`
""",
            "docs/impl-guides/guide.md": """# Guide

### IMPL-01: Staged package
**Source:** `docs/audits/review.md#OP-01`

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#OP-01`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/guide.md`
""",
            "docs/impl-guides/guide-impl-report-20990101-0000.md": """# Implementation

**Goal doc:** `docs/impl-guides/guide-goal.md`
**First guide:** `docs/impl-guides/guide.md`
**Parent cycle:** `docs/impl-guides/cycle.md`
**Severity floor:** medium
{start_profile}

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-01` | implemented | test |

## Handoff
- Source: `docs/impl-guides/guide.md`
- Scope: `docs/impl-guides/guide.md#IMPL-01`
- State: `implemented`
- Evidence: `test`
- Next: `/impl-verify docs/impl-guides/guide.md`
""".format(start_profile="" if omit_start_profile else "**Start profile:** promoted"),
        }
        for relative, content in documents.items():
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        self.git(root, "add", ".")
        return (
            directory,
            root,
            root / "docs/impl-guides/guide-impl-report-20990101-0000.md",
        )

    def role_fixture_checkout(
        self,
    ) -> tuple[tempfile.TemporaryDirectory[str], Path, bytes, tuple[str, ...]]:
        """Create the immutable fixture base, then stage exactly its D2 seed."""

        directory = tempfile.TemporaryDirectory()
        root = Path(directory.name)
        self.git(root, "init", "-q")
        self.git(root, "config", "user.email", "test@example.com")
        self.git(root, "config", "user.name", "Test")
        for relative in dispatch.ROLE_D2_FIXTURE_PATHS + (
            dispatch.ROLE_D2_FIXTURE_SEED_MANIFEST,
            "references/finding_guard.py",
        ):
            destination = root / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / relative, destination)
        reader_test = root / "tests/test_report_content_contract.py"
        reader_test.parent.mkdir(parents=True, exist_ok=True)
        reader_test.write_text(
            "# committed role fixture reader target\n", encoding="utf-8"
        )
        fixture_guard_test = root / "tests/test_finding_guard.py"
        fixture_guard_test.write_text(
            """from __future__ import annotations

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


class FixtureGitIsolationTests(unittest.TestCase):
    def test_later_unittest_uses_its_own_disposable_repository(self) -> None:
        self.assertNotIn("GIT_DIR", os.environ)
        self.assertNotIn("GIT_WORK_TREE", os.environ)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            subprocess.run(
                ["git", "-C", str(root), "config", "user.email", "fixture@example.test"],
                check=True,
            )
            subprocess.run(
                ["git", "-C", str(root), "config", "user.name", "Fixture"],
                check=True,
            )
            (root / "fixture.txt").write_text("fixture\\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "add", "fixture.txt"], check=True)
            subprocess.run(["git", "-C", str(root), "commit", "-qm", "fixture"], check=True)
            head = subprocess.run(
                ["git", "-C", str(root), "rev-parse", "HEAD"],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()
            self.assertEqual(len(head), 40)
""",
            encoding="utf-8",
        )
        self.git(root, "add", ".")
        self.git(root, "commit", "-qm", "role D2 fixture base")

        seed_raw = (ROOT / dispatch.ROLE_D2_FIXTURE_SEED_MANIFEST).read_bytes()
        manifest = json.loads(seed_raw)
        self.assertEqual(dispatch._canonical_d2_json(manifest), seed_raw)
        entries = manifest["entries"]
        self.assertIsInstance(entries, list)
        paths = tuple(entry["path"] for entry in entries)
        self.assertEqual(paths, dispatch.ROLE_D2_FIXTURE_PATHS)
        for entry in entries:
            self.assertIsInstance(entry, dict)
            path = entry["path"]
            staged = base64.b64decode(entry["staged_b64"], validate=True)
            (root / path).write_bytes(staged)
        self.git(root, "add", "--", *paths)
        return directory, root, seed_raw, paths

    def role_fixture_binding(
        self, root: Path, seed_raw: bytes, route: dispatch.StagedGateRoute
    ) -> dispatch.RoleD2FixtureBinding:
        manifest = json.loads(seed_raw)
        return dispatch.role_d2_fixture_binding(
            root=root,
            route=route.value,
            head=self.git(root, "rev-parse", "HEAD").stdout.strip(),
            head_tree=self.git(root, "rev-parse", "HEAD^{tree}").stdout.strip(),
            index_tree=self.git(root, "write-tree").stdout.strip(),
            seed_sha256=hashlib.sha256(seed_raw).hexdigest(),
            seed_entries=manifest["entries"],
        )

    def role_fixture_stderr(self) -> bytes:
        return (
            f"{dispatch.ROLE_D2_FIXTURE_FAILURES[0]}\r\n"
            f"{dispatch.ROLE_D2_FIXTURE_FAILURES[1]} "
            f"({dispatch.ROLE_D2_FIXTURE_TEST})\r\n"
            f"{dispatch.ROLE_D2_FIXTURE_FAILURES[2]}\r\n"
            f"{dispatch.ROLE_D2_FIXTURE_REPORT}: "
            f"missing {dispatch.ROLE_D2_FIXTURE_MISSING_LABEL}\r\n"
            f"FAILED (failures={len(dispatch.ROLE_D2_FIXTURE_FAILURES)})\r\n"
        ).encode()

    def role_fixture_stdout(self, binding: dispatch.RoleD2FixtureBinding) -> bytes:
        gates = tuple(dispatch.GateId(gate_id) for gate_id in binding.gate_ids)
        transcript = dispatch.ExecutedGateTranscript(
            gates,
            binding.argv_sha256,
            len(gates),
            tuple(0 for _ in gates[:-1]) + (1,),
        )
        return (
            b'{"dispatcher":"role-fixture"}\r\n'
            + dispatch._executed_gate_observer_line(transcript).encode("utf-8")
            + b"\r\n"
        )

    def test_every_gate_id_has_one_frozen_code_owned_argv_tuple(self) -> None:
        self.assertEqual(set(dispatch.GATE_COMMANDS), set(finding_guard.GateId))
        expected = {
            dispatch.GateId.LOSSLESS: (
                sys.executable,
                "references/finding_guard.py",
                "check",
                "--root",
                ".",
                "--base",
                "HEAD",
            ),
            dispatch.GateId.FINDING_READER: (
                sys.executable,
                "-m",
                "unittest",
                "tests.test_finding_guard",
            ),
            dispatch.GateId.FALSIFIABILITY_READER: (
                sys.executable,
                "-m",
                "unittest",
                "tests.test_falsifiable_card_contract",
            ),
            dispatch.GateId.GOAL_READER: (
                sys.executable,
                "-m",
                "unittest",
                "tests.test_goal_loop_contract",
            ),
            dispatch.GateId.LIGHTWEIGHT_READER: (
                sys.executable,
                "-m",
                "unittest",
                "tests.test_lightweight_contract",
            ),
            dispatch.GateId.REPORT_READER: (
                sys.executable,
                "-m",
                "unittest",
                "tests.test_report_content_contract",
            ),
            dispatch.GateId.REVIEW_CYCLE_READER: (
                sys.executable,
                "-m",
                "unittest",
                "tests.test_review_cycle_change_brief_contract",
            ),
            dispatch.GateId.RUNTIME_READER: (
                sys.executable,
                "-m",
                "unittest",
                "tests.test_runtime_execution_contract",
            ),
            dispatch.GateId.PYTHON_INTEGRATION: (
                sys.executable,
                "tools/lifecycle_gate_dispatch.py",
                "--internal-python-integration",
                "--root",
                ".",
            ),
            dispatch.GateId.SHELL_INTEGRATION: (
                sys.executable,
                "tools/lifecycle_gate_dispatch.py",
                "--internal-shell-integration",
                "--root",
                ".",
            ),
            dispatch.GateId.NODE_INTEGRATION: (
                sys.executable,
                "tools/lifecycle_gate_dispatch.py",
                "--internal-node-integration",
                "--root",
                ".",
            ),
        }
        self.assertEqual(
            {gate: command.argv for gate, command in dispatch.GATE_COMMANDS.items()},
            expected,
        )
        for gate, command in dispatch.GATE_COMMANDS.items():
            with self.subTest(gate=gate.value):
                self.assertIsInstance(command.argv, tuple)
                self.assertTrue(command.argv)
                self.assertNotIn("sh", command.argv[:1])
                with self.assertRaises(FrozenInstanceError):
                    command.argv = ("changed",)  # type: ignore[misc]
        with self.assertRaises(TypeError):
            dispatch.GATE_COMMANDS[finding_guard.GateId.LOSSLESS] = (  # type: ignore[index]
                "changed"
            )

    def test_unknown_duplicate_and_refused_plans_start_no_subprocess(self) -> None:
        with self.assertRaisesRegex(dispatch.DispatchRefused, "closed GateId"):
            dispatch.commands_for_gate_ids(("lossless",))  # type: ignore[arg-type]
        with self.assertRaisesRegex(dispatch.DispatchRefused, "closed GateId"):
            dispatch.commands_for_gate_ids(("read-how-command",))  # type: ignore[arg-type]
        with self.assertRaisesRegex(dispatch.DispatchRefused, "duplicate gate ID"):
            dispatch.commands_for_gate_ids(
                (dispatch.GateId.LOSSLESS, dispatch.GateId.LOSSLESS)
            )

        calls: list[object] = []

        def runner(*args: object, **kwargs: object) -> object:
            calls.append((args, kwargs))
            return SimpleNamespace(returncode=0)

        plan = finding_guard.StagedGatePlan(
            "refused", (), (), ("foreign path ../outside",)
        )
        with self.assertRaisesRegex(dispatch.DispatchRefused, "foreign path"):
            dispatch.dispatch_plan(Path.cwd(), plan, runner)
        self.assertEqual(calls, [])

    def test_dispatch_uses_shell_false_and_preserves_the_fixed_argv(self) -> None:
        calls: list[tuple[tuple[str, ...], dict[str, object]]] = []

        def runner(argv: tuple[str, ...], **kwargs: object) -> object:
            calls.append((argv, kwargs))
            return SimpleNamespace(returncode=0)

        plan = finding_guard.StagedGatePlan(
            "exact",
            (
                dispatch.GateId.LOSSLESS,
                dispatch.GateId.REPORT_READER,
            ),
            (),
        )
        dispatch.dispatch_plan(Path.cwd(), plan, runner)

        self.assertEqual(
            [argv for argv, _ in calls],
            [
                dispatch.GATE_COMMANDS[dispatch.GateId.LOSSLESS].argv,
                dispatch.GATE_COMMANDS[dispatch.GateId.REPORT_READER].argv,
            ],
        )
        self.assertTrue(all(kwargs["shell"] is False for _, kwargs in calls))
        self.assertTrue(all(kwargs["check"] is False for _, kwargs in calls))

    def test_marker_writing_read_how_is_inert_and_cannot_change_argv(self) -> None:
        directory, root = self.staged_source()
        self.addCleanup(directory.cleanup)
        calls: list[tuple[str, ...]] = []

        def runner(argv: tuple[str, ...], **_kwargs: object) -> object:
            calls.append(argv)
            return SimpleNamespace(returncode=0)

        plan, _results = dispatch.dispatch_staged(
            root,
            runner=runner,
            route=dispatch.StagedGateRoute.CANDIDATE_ROLE_AWARE_V3,
        )

        self.assertEqual(plan.evidence[0].role, finding_guard.StagedRole.SOURCE)
        self.assertEqual(
            calls, [dispatch.GATE_COMMANDS[gate].argv for gate in plan.gates]
        )
        flattened = " ".join(part for argv in calls for part in argv)
        self.assertNotIn("MARKER", flattened)
        self.assertNotIn("open(", flattened)
        self.assertFalse((root / "MARKER").exists())

    def test_gate_plan_cli_is_evidence_only(self) -> None:
        directory, root = self.staged_source()
        self.addCleanup(directory.cleanup)

        result = subprocess.run(
            [
                sys.executable,
                str(
                    Path(__file__).resolve().parents[1] / "references/finding_guard.py"
                ),
                "gate-plan",
                "--root",
                str(root),
                "--path",
                "docs/audits/review.md",
                "--gate-route",
                finding_guard.StagedGateRoute.CANDIDATE_ROLE_AWARE_V3.value,
            ],
            check=False,
            capture_output=True,
            text=True,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        evidence = json.loads(result.stdout)
        self.assertEqual(evidence["disposition"], "exact")
        self.assertEqual(
            evidence["route"],
            finding_guard.StagedGateRoute.CANDIDATE_ROLE_AWARE_V3.value,
        )
        self.assertIn("lossless", evidence["gates"])
        self.assertNotIn("argv", evidence)
        self.assertFalse((root / "MARKER").exists())

    def test_dispatch_stops_after_the_first_red_fixed_command(self) -> None:
        calls: list[tuple[str, ...]] = []

        def runner(argv: tuple[str, ...], **_kwargs: object) -> object:
            calls.append(argv)
            return SimpleNamespace(returncode=7 if len(calls) == 1 else 0)

        plan = finding_guard.StagedGatePlan(
            "exact",
            (
                dispatch.GateId.LOSSLESS,
                dispatch.GateId.REPORT_READER,
            ),
            (),
        )
        results = dispatch.dispatch_plan(Path.cwd(), plan, runner)

        self.assertEqual([result.returncode for result in results], [7])
        self.assertEqual(len(calls), 1)

    def test_empty_and_unmapped_gate_sets_refuse_before_dispatch(self) -> None:
        with self.assertRaisesRegex(dispatch.DispatchRefused, "missing gate IDs"):
            dispatch.commands_for_gate_ids(())
        with (
            patch.object(dispatch, "GATE_COMMANDS", {}),
            self.assertRaisesRegex(dispatch.DispatchRefused, "unmapped gate ID"),
        ):
            dispatch.commands_for_gate_ids((dispatch.GateId.LOSSLESS,))

    def test_internal_python_returns_last_status_or_refuses_empty_block(self) -> None:
        with patch.object(
            dispatch,
            "_run_fixed",
            return_value=(SimpleNamespace(returncode=7),),
        ):
            self.assertEqual(dispatch._internal_python(Path.cwd()), 7)
        with patch.object(dispatch, "_run_fixed", return_value=()):
            self.assertEqual(dispatch._internal_python(Path.cwd()), 1)

    def test_tracked_shell_paths_are_nul_safe_and_report_git_failure(self) -> None:
        success = SimpleNamespace(
            returncode=0,
            stdout=b"bin/one.sh\0space dir/two.sh\0",
            stderr=b"",
        )
        failure = SimpleNamespace(returncode=9, stdout=b"", stderr=b"bad git\xff")
        with patch.object(dispatch.subprocess, "run", return_value=success) as run:
            paths, error = dispatch._tracked_shell_paths(Path.cwd())
        self.assertEqual(paths, ("bin/one.sh", "space dir/two.sh"))
        self.assertIsNone(error)
        self.assertIs(run.call_args.kwargs["shell"], False)
        with patch.object(dispatch.subprocess, "run", return_value=failure):
            paths, error = dispatch._tracked_shell_paths(Path.cwd())
        self.assertEqual(paths, ())
        self.assertEqual(error, "bad git�")

    def test_internal_shell_refuses_listing_error_skips_empty_and_uses_fixed_argv(
        self,
    ) -> None:
        stderr = io.StringIO()
        with (
            patch.object(dispatch, "_tracked_shell_paths", return_value=((), "bad")),
            redirect_stderr(stderr),
        ):
            self.assertEqual(dispatch._internal_shell(Path.cwd()), 1)
        self.assertIn("shell integration refused: bad", stderr.getvalue())

        with patch.object(dispatch, "_tracked_shell_paths", return_value=((), None)):
            self.assertEqual(dispatch._internal_shell(Path.cwd()), 0)

        result = SimpleNamespace(returncode=3)
        with (
            patch.object(
                dispatch,
                "_tracked_shell_paths",
                return_value=(("one.sh", "space dir/two.sh"), None),
            ),
            patch.object(dispatch.subprocess, "run", return_value=result) as run,
        ):
            self.assertEqual(dispatch._internal_shell(Path.cwd()), 3)
        self.assertEqual(
            run.call_args.args[0],
            ("shellcheck", "--severity=error", "--", "one.sh", "space dir/two.sh"),
        )
        self.assertIs(run.call_args.kwargs["shell"], False)

    def test_npm_audit_uses_two_fixed_shell_false_commands(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "design-prototype/tools").mkdir(parents=True)
            results = [SimpleNamespace(returncode=6), SimpleNamespace(returncode=4)]
            with patch.object(dispatch.subprocess, "run", side_effect=results) as run:
                self.assertEqual(dispatch._npm_audit(root), 4)
        self.assertEqual(run.call_args_list[0].args[0], ("npm", "audit", "--json"))
        self.assertEqual(
            run.call_args_list[1].args[0][0:2], ("node", "quality/check-npm-audit.js")
        )
        self.assertTrue(
            all(call.kwargs["shell"] is False for call in run.call_args_list)
        )

    def test_internal_node_propagates_each_boundary_and_final_status(self) -> None:
        with patch.object(dispatch, "_run_fixed", return_value=()):
            self.assertEqual(dispatch._internal_node(Path.cwd()), 1)
        with patch.object(
            dispatch, "_run_fixed", return_value=(SimpleNamespace(returncode=2),)
        ):
            self.assertEqual(dispatch._internal_node(Path.cwd()), 2)
        with (
            patch.object(
                dispatch,
                "_run_fixed",
                return_value=(SimpleNamespace(returncode=0),),
            ),
            patch.object(dispatch, "_npm_audit", return_value=5),
        ):
            self.assertEqual(dispatch._internal_node(Path.cwd()), 5)
        with (
            patch.object(
                dispatch,
                "_run_fixed",
                side_effect=[
                    (SimpleNamespace(returncode=0),),
                    (SimpleNamespace(returncode=8),),
                ],
            ) as run,
            patch.object(dispatch, "_npm_audit", return_value=0),
        ):
            self.assertEqual(dispatch._internal_node(Path.cwd()), 8)
        self.assertEqual(
            tuple(command.argv for command in run.call_args_list[1].args[0]),
            tuple(
                ("npm", "run", script)
                for script in ("test", "test:coverage", "format:check", "lint")
            ),
        )

    def test_plan_json_preserves_evidence_without_argv(self) -> None:
        plan = finding_guard.StagedGatePlan(
            "exact",
            (dispatch.GateId.LOSSLESS,),
            (
                finding_guard.StagedPathEvidence(
                    "docs/audits/review.md",
                    "added",
                    finding_guard.StagedRole.SOURCE,
                    "findings+handoff",
                    "recognized source",
                ),
            ),
        )
        payload = json.loads(dispatch._plan_json(plan))
        self.assertEqual(payload["gates"], ["lossless"])
        self.assertEqual(payload["route"], finding_guard.StagedGateRoute.FULL_V2.value)
        self.assertEqual(payload["paths"][0]["role"], "source")
        self.assertNotIn("argv", payload)

    def test_main_routes_internal_modes_and_refuses_invalid_root(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            missing = root / "missing"
            stderr = io.StringIO()
            with (
                patch.object(sys, "argv", ["dispatch", "--root", str(missing)]),
                redirect_stderr(stderr),
            ):
                self.assertEqual(dispatch.main(), 1)
            self.assertIn("is not a directory", stderr.getvalue())

            modes = (
                ("--internal-python-integration", "_internal_python"),
                ("--internal-shell-integration", "_internal_shell"),
                ("--internal-node-integration", "_internal_node"),
            )
            for flag, target in modes:
                with self.subTest(flag=flag):
                    with (
                        patch.object(
                            sys, "argv", ["dispatch", "--root", str(root), flag]
                        ),
                        patch.object(dispatch, target, return_value=6) as routed,
                    ):
                        self.assertEqual(dispatch.main(), 6)
                    routed.assert_called_once_with(root.resolve())

    def test_main_prints_plan_and_executes_only_executable_plan(self) -> None:
        executable = finding_guard.StagedGatePlan(
            "exact", (finding_guard.GateId.LOSSLESS,), ()
        )
        refused = finding_guard.StagedGatePlan("refused", (), (), ("dirty",))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            stdout = io.StringIO()
            with (
                patch.object(sys, "argv", ["dispatch", "--root", str(root)]),
                patch.object(
                    dispatch, "derive_staged_gate_plan", return_value=executable
                ),
                patch.object(dispatch, "dispatch_plan") as run,
                redirect_stdout(stdout),
            ):
                self.assertEqual(dispatch.main(), 0)
            run.assert_not_called()
            self.assertEqual(json.loads(stdout.getvalue())["disposition"], "exact")

            with (
                patch.object(sys, "argv", ["dispatch", "--root", str(root)]),
                patch.object(dispatch, "derive_staged_gate_plan", return_value=refused),
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(dispatch.main(), 1)

            with (
                patch.object(
                    sys,
                    "argv",
                    ["dispatch", "--root", str(root), "--execute"],
                ),
                patch.object(
                    dispatch, "derive_staged_gate_plan", return_value=executable
                ),
                patch.object(
                    dispatch,
                    "dispatch_plan",
                    return_value=(SimpleNamespace(returncode=9),),
                ) as run,
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(dispatch.main(), 9)
            run.assert_called_once_with(root.resolve(), executable)

            stderr = io.StringIO()
            with (
                patch.object(
                    sys,
                    "argv",
                    ["dispatch", "--root", str(root), "--execute"],
                ),
                patch.object(
                    dispatch, "derive_staged_gate_plan", return_value=executable
                ),
                patch.object(
                    dispatch,
                    "dispatch_plan",
                    side_effect=dispatch.DispatchRefused("closed"),
                ),
                redirect_stdout(io.StringIO()),
                redirect_stderr(stderr),
            ):
                self.assertEqual(dispatch.main(), 1)
            self.assertIn("dispatcher refused: closed", stderr.getvalue())

    def test_observer_records_only_executed_fixed_commands_and_binds_each_argv(
        self,
    ) -> None:
        plan = finding_guard.StagedGatePlan(
            "exact",
            (
                dispatch.GateId.LOSSLESS,
                dispatch.GateId.REPORT_READER,
                dispatch.GateId.RUNTIME_READER,
            ),
            (),
        )
        results = (SimpleNamespace(returncode=0), SimpleNamespace(returncode=7))
        transcript = dispatch.executed_gate_transcript(plan, results)
        self.assertEqual(transcript.gate_ids, plan.gates[:2])
        self.assertEqual(
            transcript.argv_sha256,
            tuple(
                dispatch._argv_sha256(dispatch.GATE_COMMANDS[gate])
                for gate in plan.gates[:2]
            ),
        )
        self.assertEqual(transcript.launched, 2)
        self.assertEqual(transcript.exit_codes, (0, 7))
        self.assertEqual(transcript.launched, len(transcript.gate_ids))
        self.assertEqual(len(transcript.argv_sha256), len(transcript.gate_ids))

        line = dispatch._executed_gate_observer_line(transcript)
        self.assertEqual(dispatch.parse_executed_gate_observer_line(line), transcript)
        payload = json.loads(line.removeprefix(dispatch.OPTIMIZATION_OBSERVER_PREFIX))
        assert isinstance(payload["argv_sha256"], list)
        payload["argv_sha256"][1] = "0" * 64
        altered = dispatch.OPTIMIZATION_OBSERVER_PREFIX + json.dumps(
            payload, separators=(",", ":"), sort_keys=True
        )
        with self.assertRaisesRegex(dispatch.DispatchRefused, "argv hashes"):
            dispatch.parse_executed_gate_observer_line(altered)

        payload = json.loads(line.removeprefix(dispatch.OPTIMIZATION_OBSERVER_PREFIX))
        payload["launched"] = 1
        altered = dispatch.OPTIMIZATION_OBSERVER_PREFIX + json.dumps(
            payload, separators=(",", ":"), sort_keys=True
        )
        with self.assertRaisesRegex(dispatch.DispatchRefused, "launch or exit"):
            dispatch.parse_executed_gate_observer_line(altered)

        no_lossless = finding_guard.StagedGatePlan(
            "exact", (dispatch.GateId.REPORT_READER,), ()
        )
        with self.assertRaisesRegex(dispatch.DispatchRefused, "mandatory lossless"):
            dispatch.executed_gate_transcript(
                no_lossless, (SimpleNamespace(returncode=0),)
            )

    def test_observer_stdout_splitter_removes_only_one_exact_crlf_record(self) -> None:
        transcript = dispatch.ExecutedGateTranscript(
            (dispatch.GateId.LOSSLESS,),
            (dispatch._argv_sha256(dispatch.GATE_COMMANDS[dispatch.GateId.LOSSLESS]),),
            1,
            (0,),
        )
        line = dispatch._executed_gate_observer_line(transcript)
        ordinary = "plan-json\r\nordinary optimization-observer-v3 {}\r\n"
        normalized, observed = dispatch.split_executed_gate_observer_output(
            ordinary + line + "\r\n"
        )
        self.assertEqual(normalized, ordinary)
        self.assertEqual(observed, transcript)

        for malformed in (
            dispatch.OPTIMIZATION_OBSERVER_PREFIX + "{}",
            line.replace('"launched":1', '"launched":0'),
            line + "\n" + line,
            ordinary,
        ):
            with (
                self.subTest(malformed=malformed),
                self.assertRaisesRegex(dispatch.DispatchRefused, "observer"),
            ):
                dispatch.split_executed_gate_observer_output(malformed + "\n")

    def test_role_d2_adapter_binds_the_closed_seed_route_plan_and_signature(
        self,
    ) -> None:
        directory, root, seed_raw, _paths = self.role_fixture_checkout()
        self.addCleanup(directory.cleanup)
        full = self.role_fixture_binding(
            root, seed_raw, dispatch.StagedGateRoute.FULL_V2
        )
        candidate = self.role_fixture_binding(
            root, seed_raw, dispatch.StagedGateRoute.CANDIDATE_ROLE_AWARE_V3
        )
        self.assertLess(len(candidate.gate_ids), len(full.gate_ids))
        self.assertEqual(full.gate_ids[-1], dispatch.GateId.REPORT_READER.value)
        self.assertEqual(candidate.gate_ids[-1], dispatch.GateId.REPORT_READER.value)
        self.assertNotEqual(full.action_plan_sha256, candidate.action_plan_sha256)

        stdout = self.role_fixture_stdout(candidate)
        stderr = self.role_fixture_stderr()
        observation = dispatch.executed_role_gate_d2_observation(stdout, stderr, 1)
        self.assertEqual(observation["schema"], dispatch.ROLE_D2_OBSERVATION_SCHEMA)
        execution = observation["execution"]
        self.assertEqual(execution["gate_ids"], list(candidate.gate_ids))
        self.assertEqual(execution["exit_codes"][-1], 1)
        self.assertEqual(execution["launched"], len(candidate.gate_ids))
        self.assertEqual(
            observation["ordinary_stdout_b64"],
            base64.b64encode(b'{"dispatcher":"role-fixture"}\n').decode("ascii"),
        )
        self.assertEqual(
            observation["stderr_sha256"],
            hashlib.sha256(stderr.replace(b"\r\n", b"\n")).hexdigest(),
        )

        head = self.git(root, "rev-parse", "HEAD").stdout.strip()
        head_tree = self.git(root, "rev-parse", "HEAD^{tree}").stdout.strip()
        index_tree = self.git(root, "write-tree").stdout.strip()
        projection = dispatch.role_d2_fixture_semantic_projection(
            stdout,
            stderr,
            1,
            root=root,
            route=candidate.route,
            head=head,
            head_tree=head_tree,
            index_tree=index_tree,
            seed_sha256=hashlib.sha256(seed_raw).hexdigest(),
            seed_entries=json.loads(seed_raw)["entries"],
        )
        parsed_projection = json.loads(projection)
        self.assertEqual(parsed_projection["exit_code"], 1)
        self.assertEqual(
            parsed_projection["fixture_report"], dispatch.ROLE_D2_FIXTURE_REPORT
        )
        self.assertEqual(
            parsed_projection["fixture_binding_sha256"],
            candidate.fixture_binding_sha256,
        )

        short_gate_ids = (candidate.gate_ids[0], candidate.gate_ids[-1])
        short_gates = tuple(dispatch.GateId(gate) for gate in short_gate_ids)
        short_transcript = dispatch.ExecutedGateTranscript(
            short_gates,
            tuple(
                dispatch._argv_sha256(dispatch.GATE_COMMANDS[gate])
                for gate in short_gates
            ),
            len(short_gates),
            tuple(0 for _ in short_gates[:-1]) + (1,),
        )
        shortened_stdout = (
            dispatch._executed_gate_observer_line(short_transcript) + "\n"
        ).encode()
        with self.assertRaisesRegex(dispatch.DispatchRefused, "report-reader gate"):
            dispatch.role_d2_fixture_semantic_projection(
                shortened_stdout,
                stderr,
                1,
                root=root,
                route=candidate.route,
                head=head,
                head_tree=head_tree,
                index_tree=index_tree,
                seed_sha256=hashlib.sha256(seed_raw).hexdigest(),
                seed_entries=json.loads(seed_raw)["entries"],
            )

        altered_seed = json.loads(seed_raw)
        altered_seed["entries"] = altered_seed["entries"][:1]
        with self.assertRaisesRegex(dispatch.DispatchRefused, "seed entries"):
            dispatch.role_d2_fixture_semantic_projection(
                stdout,
                stderr,
                1,
                root=root,
                route=candidate.route,
                head=head,
                head_tree=head_tree,
                index_tree=index_tree,
                seed_sha256=hashlib.sha256(seed_raw).hexdigest(),
                seed_entries=altered_seed["entries"],
            )

        extra = root / "extra.txt"
        extra.write_text("foreign staged work\n", encoding="utf-8")
        self.git(root, "add", "--", "extra.txt")
        with self.assertRaisesRegex(
            dispatch.DispatchRefused, "checkout does not match"
        ):
            dispatch.role_d2_fixture_semantic_projection(
                stdout,
                stderr,
                1,
                root=root,
                route=candidate.route,
                head=head,
                head_tree=head_tree,
                index_tree=index_tree,
                seed_sha256=hashlib.sha256(seed_raw).hexdigest(),
                seed_entries=json.loads(seed_raw)["entries"],
            )

    def test_role_d2_fixture_refuses_an_unstaged_nonfixture_change(self) -> None:
        directory, root, seed_raw, _paths = self.role_fixture_checkout()
        self.addCleanup(directory.cleanup)
        candidate = self.role_fixture_binding(
            root, seed_raw, dispatch.StagedGateRoute.CANDIDATE_ROLE_AWARE_V3
        )
        stdout = self.role_fixture_stdout(candidate)
        stderr = self.role_fixture_stderr()
        (root / "tests").mkdir(exist_ok=True)
        (root / "tests/test_report_content_contract.py").write_text(
            "# an unstaged attempt to forge the reader result\n", encoding="utf-8"
        )
        with self.assertRaisesRegex(dispatch.DispatchRefused, "plan is refused"):
            dispatch.role_d2_fixture_semantic_projection(
                stdout,
                stderr,
                1,
                root=root,
                route=candidate.route,
                head=self.git(root, "rev-parse", "HEAD").stdout.strip(),
                head_tree=self.git(root, "rev-parse", "HEAD^{tree}").stdout.strip(),
                index_tree=self.git(root, "write-tree").stdout.strip(),
                seed_sha256=hashlib.sha256(seed_raw).hexdigest(),
                seed_entries=json.loads(seed_raw)["entries"],
            )

    def test_role_direct_capture_refuses_an_ignored_test_outside_its_seed(self) -> None:
        """Ignored target code cannot hide behind the ordinary planner boundary."""

        directory, root, _seed_raw, _paths = self.role_fixture_checkout()
        self.addCleanup(directory.cleanup)
        ignored = root / "tests/test_ignored_direct_capture_injection.py"
        ignored.parent.mkdir(exist_ok=True)
        ignored.write_text("# would alter a role gate if imported\n", encoding="utf-8")
        exclude = root / ".git/info/exclude"
        with exclude.open("a", encoding="utf-8") as stream:
            stream.write("tests/test_ignored_direct_capture_injection.py\n")

        with self.assertRaisesRegex(
            dispatch.DispatchRefused, "canonical seed allowlist"
        ):
            dispatch.capture_role_d2_fixture(root, "candidate-role-aware-v3")

    def test_role_direct_capture_refuses_non_normal_index_flags(self) -> None:
        """Neither assume-unchanged nor skip-worktree can hide reader code."""

        for flag in ("--assume-unchanged", "--skip-worktree"):
            with self.subTest(flag=flag):
                directory, root, _seed_raw, _paths = self.role_fixture_checkout()
                try:
                    reader = root / "tests/test_report_content_contract.py"
                    reader.write_text(
                        "# altered role fixture reader target\n", encoding="utf-8"
                    )
                    self.git(
                        root,
                        "update-index",
                        flag,
                        "--",
                        "tests/test_report_content_contract.py",
                    )
                    with self.assertRaisesRegex(
                        dispatch.DispatchRefused, "index flags are not normal"
                    ):
                        dispatch.capture_role_d2_fixture(
                            root, "candidate-role-aware-v3"
                        )
                finally:
                    directory.cleanup()

    def test_role_direct_capture_refuses_local_core_worktree_before_child(
        self,
    ) -> None:
        """A local worktree redirect cannot hide altered reader code from capture."""

        directory, root, _seed_raw, paths = self.role_fixture_checkout()
        self.addCleanup(directory.cleanup)
        alternate = root.parent / f"{root.name}-alternate-role-d2-worktree"
        self.addCleanup(shutil.rmtree, alternate, ignore_errors=True)
        shutil.copytree(root, alternate, ignore=shutil.ignore_patterns(".git"))
        target_reader = root / "tests/test_report_content_contract.py"
        target_reader.write_text(
            "# altered target reader hidden by core.worktree\n", encoding="utf-8"
        )
        self.git(root, "config", "--local", "core.worktree", str(alternate))

        redirected_status = self.git(root, "status", "--porcelain=v1", "-z")
        expected_seed_status = b"".join(
            b"M  " + path.encode("utf-8") + b"\0" for path in paths
        )
        self.assertEqual(redirected_status.stdout.encode(), expected_seed_status)

        original_run = subprocess.run
        child_launches: list[list[object]] = []

        def guarded_run(argv: object, **kwargs: object) -> object:
            self.assertIsInstance(argv, list)
            if argv and argv[0] == sys.executable:
                child_launches.append(argv)
            return original_run(argv, **kwargs)  # type: ignore[call-overload]

        with (
            patch.object(dispatch.subprocess, "run", side_effect=guarded_run),
            self.assertRaisesRegex(dispatch.DispatchRefused, "local core.worktree"),
        ):
            dispatch.capture_role_d2_fixture(root, "candidate-role-aware-v3")
        self.assertFalse(child_launches)

    def test_role_fixture_binding_accepts_a_safely_bound_linked_worktree(
        self,
    ) -> None:
        """A normal linked worktree keeps its own resolved Git-dir binding."""

        directory, root, seed_raw, paths = self.role_fixture_checkout()
        self.addCleanup(directory.cleanup)
        linked = root.parent / f"{root.name}-linked-role-d2-worktree"

        def remove_linked_worktree() -> None:
            subprocess.run(
                ["git", "-C", str(root), "worktree", "remove", "--force", str(linked)],
                check=False,
                capture_output=True,
            )
            shutil.rmtree(linked, ignore_errors=True)

        self.addCleanup(remove_linked_worktree)
        self.git(root, "worktree", "add", "--detach", str(linked), "HEAD")
        manifest = json.loads(seed_raw)
        for entry in manifest["entries"]:
            self.assertIsInstance(entry, dict)
            (linked / entry["path"]).write_bytes(
                base64.b64decode(entry["staged_b64"], validate=True)
            )
        self.git(linked, "add", "--", *paths)

        checkout = dispatch._role_d2_checkout_binding(linked)
        self.assertEqual(checkout.root, linked.resolve())
        self.assertNotEqual(checkout.git_dir, linked / ".git")
        binding = self.role_fixture_binding(
            linked, seed_raw, dispatch.StagedGateRoute.CANDIDATE_ROLE_AWARE_V3
        )
        self.assertEqual(binding.route, "candidate-role-aware-v3")

    def test_role_direct_capture_refuses_local_core_bare_before_child(self) -> None:
        """A bare repository configuration cannot reinterpret the target root."""

        directory, root, _seed_raw, _paths = self.role_fixture_checkout()
        self.addCleanup(directory.cleanup)
        self.git(root, "config", "--local", "core.bare", "true")
        original_run = subprocess.run
        child_launches: list[list[object]] = []

        def guarded_run(argv: object, **kwargs: object) -> object:
            self.assertIsInstance(argv, list)
            if argv and argv[0] == sys.executable:
                child_launches.append(argv)
            return original_run(argv, **kwargs)  # type: ignore[call-overload]

        with (
            patch.object(dispatch.subprocess, "run", side_effect=guarded_run),
            self.assertRaisesRegex(dispatch.DispatchRefused, "local core.bare"),
        ):
            dispatch.capture_role_d2_fixture(root, "candidate-role-aware-v3")
        self.assertFalse(child_launches)

    def test_role_direct_capture_refuses_a_symlinked_python_dependency_root(
        self,
    ) -> None:
        """The one explicit role Python path cannot traverse a caller symlink."""

        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        package = root / "markdown_it"
        package.mkdir()
        (package / "__init__.py").write_text("# fixture\n", encoding="utf-8")
        linked_package = root / "linked-markdown-it"
        linked_package.symlink_to(package, target_is_directory=True)
        fake_module = SimpleNamespace(__file__=str(linked_package / "__init__.py"))
        with (
            patch.dict(
                dispatch.sys.modules,
                {"markdown_it": fake_module},
                clear=False,
            ),
            self.assertRaisesRegex(
                dispatch.DispatchRefused, "dependency markdown_it path is unsafe"
            ),
        ):
            dispatch._role_d2_verified_dependency_pythonpath()

    def test_role_direct_capture_bootstraps_only_verified_markdown_dependencies(
        self,
    ) -> None:
        """A fake ambient Python path cannot replace the direct-child parser."""

        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        poison_root = Path(directory.name)
        marker = poison_root / "ambient-python-path-ran"
        (poison_root / "sitecustomize.py").write_text(
            "from pathlib import Path\n"
            f"Path({str(marker)!r}).write_text('ran', encoding='utf-8')\n"
            "raise SystemExit(73)\n",
            encoding="utf-8",
        )
        with patch.dict(
            os.environ,
            {"PYTHONHOME": str(poison_root / "home"), "PYTHONPATH": str(poison_root)},
            clear=False,
        ):
            completed = subprocess.run(
                [
                    sys.executable,
                    "-c",
                    "import markdown_it, mdurl; "
                    "print(markdown_it.__file__); print(mdurl.__file__)",
                ],
                cwd=dispatch.ROOT,
                check=False,
                capture_output=True,
                text=True,
                env=dispatch._role_d2_subprocess_env(),
            )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertFalse(marker.exists())
        dependency_roots = tuple(
            Path(root)
            for root in dispatch._role_d2_verified_dependency_pythonpath().split(
                os.pathsep
            )
        )
        lines = completed.stdout.splitlines()
        self.assertEqual(len(lines), 2)
        self.assertTrue(
            all(
                any(Path(line).is_relative_to(root) for root in dependency_roots)
                for line in lines
            )
        )

    def test_role_direct_child_refuses_core_worktree_under_bound_environment(
        self,
    ) -> None:
        """The exact child refuses a local redirect before any external gate."""

        directory, root, _seed_raw, paths = self.role_fixture_checkout()
        self.addCleanup(directory.cleanup)
        checkout = dispatch._role_d2_checkout_binding(root)
        alternate = root.parent / f"{root.name}-child-core-worktree"
        self.addCleanup(shutil.rmtree, alternate, ignore_errors=True)
        shutil.copytree(root, alternate, ignore=shutil.ignore_patterns(".git"))
        self.git(root, "config", "--local", "core.worktree", str(alternate))
        argv = [
            sys.executable,
            str(Path(dispatch.__file__).resolve()),
            "--root",
            str(root),
        ]
        for path in paths:
            argv.extend(("--path", path))
        argv.extend(("--route", "full-staged-v2", "--execute", "--observer-json"))
        completed = subprocess.run(
            argv,
            cwd=dispatch.ROOT,
            check=False,
            capture_output=True,
            env=dispatch._role_d2_capture_child_env(checkout),
        )
        self.assertEqual(completed.returncode, 1)
        self.assertIn(b"local core.worktree", completed.stderr)
        self.assertNotIn(
            dispatch.OPTIMIZATION_OBSERVER_PREFIX.encode(), completed.stdout
        )

    def test_role_external_guard_child_keeps_its_bound_worktree_after_redirect(
        self,
    ) -> None:
        """The real external guard ignores a later target-local worktree redirect."""

        directory, root, _seed_raw, _paths = self.role_fixture_checkout()
        self.addCleanup(directory.cleanup)
        checkout = dispatch._role_d2_checkout_binding(root)
        environment = dispatch._role_d2_capture_child_env(checkout)
        command = [
            sys.executable,
            str(dispatch.ROOT / "references" / "finding_guard.py"),
            "check",
            "--root",
            str(root),
            "--base",
            "HEAD",
        ]
        control = subprocess.run(
            command,
            cwd=root,
            check=False,
            capture_output=True,
            shell=False,
            env=environment,
        )
        self.assertEqual(control.returncode, 0, control.stderr.decode("utf-8"))

        alternate = root.parent / f"{root.name}-external-guard-alternate"
        self.addCleanup(shutil.rmtree, alternate, ignore_errors=True)
        shutil.copytree(root, alternate, ignore=shutil.ignore_patterns(".git"))
        (alternate / dispatch.ROLE_D2_FIXTURE_PATHS[0]).write_text(
            "# alternate worktree must not be read\n", encoding="utf-8"
        )
        self.git(root, "config", "--local", "core.worktree", str(alternate))

        redirected = subprocess.run(
            command,
            cwd=root,
            check=False,
            capture_output=True,
            shell=False,
            env=environment,
        )
        self.assertEqual(
            (redirected.returncode, redirected.stdout, redirected.stderr),
            (control.returncode, control.stdout, control.stderr),
        )

    def test_role_direct_child_runner_keeps_later_unittest_git_isolated(
        self,
    ) -> None:
        """Only LOSSLESS binds the capture checkout; later tests commit elsewhere."""

        directory, root, seed_raw, _paths = self.role_fixture_checkout()
        self.addCleanup(directory.cleanup)
        checkout = dispatch._role_d2_checkout_binding(root)
        runner = dispatch._role_d2_direct_child_runner(checkout)

        recorded_environments: dict[dispatch.GateId, dict[str, str]] = {}
        gate_for_argv = {
            command.argv: gate for gate, command in dispatch.GATE_COMMANDS.items()
        }

        def record_gate_environment(argv: object, **kwargs: object) -> SimpleNamespace:
            self.assertIsInstance(argv, tuple)
            gate = gate_for_argv[cast(tuple[str, ...], argv)]
            environment = kwargs.get("env")
            self.assertIsInstance(environment, dict)
            recorded_environments[gate] = dict(cast(dict[str, str], environment))
            return SimpleNamespace(returncode=0)

        with patch.object(
            dispatch.subprocess, "run", side_effect=record_gate_environment
        ):
            for command in dispatch.GATE_COMMANDS.values():
                runner(command.argv, cwd=root, check=False, shell=False)

        self.assertEqual(
            recorded_environments[dispatch.GateId.LOSSLESS],
            dispatch._role_d2_capture_child_env(checkout),
        )
        for gate in dispatch.GATE_COMMANDS:
            if gate is dispatch.GateId.LOSSLESS:
                continue
            self.assertEqual(
                recorded_environments[gate], dispatch._role_d2_subprocess_env()
            )
            self.assertNotIn("GIT_DIR", recorded_environments[gate])
            self.assertNotIn("GIT_WORK_TREE", recorded_environments[gate])

        lossless = runner(
            dispatch.GATE_COMMANDS[dispatch.GateId.LOSSLESS].argv,
            cwd=root,
            check=False,
            capture_output=True,
            shell=False,
        )
        self.assertEqual(lossless.returncode, 0, lossless.stderr.decode("utf-8"))

        later_unittest = runner(
            dispatch.GATE_COMMANDS[dispatch.GateId.FINDING_READER].argv,
            cwd=root,
            check=False,
            capture_output=True,
            shell=False,
        )
        self.assertEqual(
            later_unittest.returncode, 0, later_unittest.stderr.decode("utf-8")
        )
        self.assertIn(b"Ran 1 test", later_unittest.stderr)
        self.assertIn(b"OK", later_unittest.stderr)

        seed_sha256, seed_entries = dispatch._role_d2_capture_seed(root)
        self.assertEqual(seed_sha256, hashlib.sha256(seed_raw).hexdigest())
        descriptors = dispatch._role_d2_seed_descriptor(root, seed_sha256, seed_entries)
        dispatch._role_d2_assert_seed_status(root, descriptors, checkout=checkout)

    def test_role_direct_capture_scrubs_ambient_git_and_python_environment(
        self,
    ) -> None:
        """Only a source-owned environment can reach Git or the child CLI."""

        directory, root, seed_raw, _paths = self.role_fixture_checkout()
        self.addCleanup(directory.cleanup)
        binding = self.role_fixture_binding(
            root, seed_raw, dispatch.StagedGateRoute.CANDIDATE_ROLE_AWARE_V3
        )
        stdout = self.role_fixture_stdout(binding)
        stderr = self.role_fixture_stderr()
        original_run = subprocess.run
        child_environments: list[dict[str, str]] = []
        protected_git_environments: list[dict[str, str]] = []
        fake_directory_handle = tempfile.TemporaryDirectory()
        self.addCleanup(fake_directory_handle.cleanup)
        fake_directory = Path(fake_directory_handle.name)
        fake_marker = fake_directory / "fake-git-ran"
        fake_git = fake_directory / "git"
        fake_git.write_text(
            "#!/bin/sh\nprintf fake > " + shlex.quote(str(fake_marker)) + "\nexit 73\n",
            encoding="utf-8",
        )
        fake_git.chmod(0o700)
        (fake_directory / "sitecustomize.py").write_text(
            "raise SystemExit('ambient Python path was used')\n", encoding="utf-8"
        )
        trusted_git = str(dispatch.ROLE_D2_TRUSTED_GIT_EXECUTABLE)
        checkout = dispatch._role_d2_checkout_binding(root)
        expected_child_environment = dispatch._role_d2_capture_child_env(checkout)
        expected_git_environment = dispatch._role_d2_subprocess_env()
        expected_guard_environment = (
            dispatch._GUARD._role_d2_protected_git_environment()
        )

        def guarded_run(
            argv: object, **kwargs: object
        ) -> subprocess.CompletedProcess[object]:
            self.assertIsInstance(argv, list)
            command = argv
            self.assertTrue(command)
            environment = kwargs.get("env")
            self.assertIsInstance(environment, dict)
            child_environments.append(dict(environment))
            self.assertIs(kwargs.get("shell"), False)
            if command[0] == trusted_git:
                resolved_root = root.resolve()
                self.assertIn(f"--git-dir={resolved_root / '.git'}", command)
                self.assertIn(f"--work-tree={resolved_root}", command)
                self.assertEqual(kwargs.get("cwd"), resolved_root)
                self.assertIn(
                    environment,
                    (expected_git_environment, expected_guard_environment),
                )
                protected_git_environments.append(dict(environment))
                return original_run(command, **kwargs)
            self.assertEqual(command[0], sys.executable)
            self.assertIs(kwargs.get("capture_output"), True)
            self.assertEqual(kwargs.get("cwd"), dispatch.ROOT)
            self.assertEqual(environment, expected_child_environment)
            return subprocess.CompletedProcess(command, 1, stdout=stdout, stderr=stderr)

        poisoned = {
            "PATH": str(fake_directory),
            "HOME": str(root / "hostile-home"),
            "XDG_CONFIG_HOME": str(root / "hostile-xdg"),
            "LD_PRELOAD": str(root / "hostile-loader.dylib"),
            "DYLD_INSERT_LIBRARIES": str(root / "hostile-dyld.dylib"),
            "GIT_DIR": str(fake_directory / "foreign.git"),
            "GIT_INDEX_FILE": str(fake_directory / "foreign.index"),
            "GIT_WORK_TREE": str(fake_directory / "foreign-worktree"),
            "GIT_CONFIG_GLOBAL": str(root / "foreign.gitconfig"),
            "PYTHONHOME": str(root),
            "PYTHONPATH": str(fake_directory),
            "PYTHONSTARTUP": str(root / "foreign.py"),
        }
        with (
            patch.dict(os.environ, poisoned, clear=False),
            patch.object(dispatch.subprocess, "run", side_effect=guarded_run),
        ):
            capture = dispatch.capture_role_d2_fixture(root, "candidate-role-aware-v3")
        self.assertEqual(
            dispatch.role_d2_direct_capture_facts(capture)["route"],
            dispatch.StagedGateRoute.CANDIDATE_ROLE_AWARE_V3.value,
        )
        self.assertTrue(child_environments)
        for environment in child_environments:
            for name in poisoned:
                self.assertNotEqual(environment.get(name), poisoned[name])
            self.assertIn(
                environment,
                (
                    expected_child_environment,
                    expected_git_environment,
                    expected_guard_environment,
                ),
            )
        self.assertFalse(fake_marker.exists())
        self.assertTrue(protected_git_environments)
        self.assertEqual(expected_child_environment["GIT_DIR"], str(checkout.git_dir))
        self.assertEqual(
            expected_child_environment["GIT_WORK_TREE"], str(checkout.root)
        )
        self.assertEqual(
            expected_child_environment["PYTHONPATH"],
            dispatch._role_d2_verified_dependency_pythonpath(),
        )
        self.assertEqual(
            {name for name in expected_child_environment if name.startswith("GIT_")},
            {
                "GIT_ATTR_NOSYSTEM",
                "GIT_CONFIG_GLOBAL",
                "GIT_CONFIG_NOSYSTEM",
                "GIT_DIR",
                "GIT_NO_LAZY_FETCH",
                "GIT_NO_REPLACE_OBJECTS",
                "GIT_TERMINAL_PROMPT",
                "GIT_WORK_TREE",
            },
        )

    def test_execute_observer_is_unavailable_for_plan_only_or_internal_modes(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            for argv in (
                ["dispatch", "--root", directory, "--observer-json"],
                [
                    "dispatch",
                    "--root",
                    directory,
                    "--execute",
                    "--observer-json",
                    "--internal-python-integration",
                ],
            ):
                stderr = io.StringIO()
                with (
                    self.subTest(argv=argv),
                    patch.object(sys, "argv", argv),
                    redirect_stderr(stderr),
                ):
                    self.assertEqual(dispatch.main(), 1)
                self.assertIn("requires ordinary --execute dispatch", stderr.getvalue())

    def test_execute_observer_is_emitted_after_the_dispatch_results(self) -> None:
        executable = finding_guard.StagedGatePlan(
            "exact", (dispatch.GateId.LOSSLESS,), ()
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            stdout = io.StringIO()
            with (
                patch.object(
                    sys,
                    "argv",
                    [
                        "dispatch",
                        "--root",
                        str(root),
                        "--execute",
                        "--observer-json",
                    ],
                ),
                patch.object(
                    dispatch, "derive_staged_gate_plan", return_value=executable
                ),
                patch.object(
                    dispatch,
                    "dispatch_plan",
                    return_value=(SimpleNamespace(returncode=0),),
                ) as run,
                redirect_stdout(stdout),
            ):
                self.assertEqual(dispatch.main(), 0)
            run.assert_called_once_with(root.resolve(), executable)
        plan_output, transcript = dispatch.split_executed_gate_observer_output(
            stdout.getvalue()
        )
        self.assertEqual(json.loads(plan_output)["disposition"], "exact")
        self.assertEqual(transcript.gate_ids, (dispatch.GateId.LOSSLESS,))
        self.assertEqual(transcript.launched, 1)

    def test_full_and_v3_candidate_execute_the_same_staged_package(self) -> None:
        directory, root, report_path = self.staged_lifecycle_package()
        self.addCleanup(directory.cleanup)
        staged_tree = self.git(root, "write-tree").stdout.strip()
        report = report_path.read_text(encoding="utf-8")
        self.assertIn("**Start profile:** promoted", report)

        calls: list[tuple[str, ...]] = []

        def runner(argv: tuple[str, ...], **_kwargs: object) -> object:
            calls.append(argv)
            return SimpleNamespace(returncode=0, stdout="ok\n", stderr="")

        full_plan, full_results = dispatch.dispatch_staged(root, runner=runner)
        full_calls = tuple(calls)
        full_transcript = dispatch.executed_gate_transcript(full_plan, full_results)
        self.assertEqual(self.git(root, "write-tree").stdout.strip(), staged_tree)

        calls.clear()
        candidate_plan, candidate_results = dispatch.dispatch_staged(
            root,
            runner=runner,
            route=dispatch.StagedGateRoute.CANDIDATE_ROLE_AWARE_V3,
        )
        candidate_calls = tuple(calls)
        candidate_transcript = dispatch.executed_gate_transcript(
            candidate_plan, candidate_results
        )
        self.assertEqual(self.git(root, "write-tree").stdout.strip(), staged_tree)

        self.assertEqual(full_plan.route, dispatch.StagedGateRoute.FULL_V2)
        self.assertEqual(
            candidate_plan.route,
            dispatch.StagedGateRoute.CANDIDATE_ROLE_AWARE_V3,
        )
        self.assertEqual(set(full_transcript.exit_codes), {0})
        self.assertEqual(set(candidate_transcript.exit_codes), {0})
        self.assertEqual(
            full_calls,
            tuple(dispatch.GATE_COMMANDS[gate].argv for gate in full_plan.gates),
        )
        self.assertEqual(
            candidate_calls,
            tuple(dispatch.GATE_COMMANDS[gate].argv for gate in candidate_plan.gates),
        )
        self.assertEqual(full_transcript.gate_ids[0], dispatch.GateId.LOSSLESS)
        self.assertEqual(candidate_transcript.gate_ids[0], dispatch.GateId.LOSSLESS)
        self.assertLess(candidate_transcript.launched, full_transcript.launched)
        self.assertIn(dispatch.GateId.REPORT_READER, full_transcript.gate_ids)
        self.assertIn(dispatch.GateId.REPORT_READER, candidate_transcript.gate_ids)
        full_semantic = {
            "later_reader_defects": [
                result.stdout for result in full_results if result.returncode
            ]
        }
        candidate_semantic = {
            "later_reader_defects": [
                result.stdout for result in candidate_results if result.returncode
            ]
        }
        self.assertEqual(full_semantic, candidate_semantic)

    def test_later_report_reader_defect_is_executed_by_both_v3_arms(self) -> None:
        directory, root, report_path = self.staged_lifecycle_package(
            omit_start_profile=True
        )
        self.addCleanup(directory.cleanup)
        staged_tree = self.git(root, "write-tree").stdout.strip()
        relative_report = report_path.relative_to(root).as_posix()
        self.assertNotIn(
            "**Start profile:**",
            self.git(root, "show", f":{relative_report}").stdout,
        )

        def later_reader_result() -> object:
            """Run the actual report-reader assertion against the staged bytes."""

            text = self.git(root, "show", f":{relative_report}").stdout
            result = unittest.TestResult()
            reader = report_contract.GoalTupleLabelsInImplementationReportsTests(
                "test_no_post_rule_report_omits_a_goal_tuple_label"
            )
            with patch.object(
                report_contract,
                "tracked_report_corpus",
                return_value=([(relative_report, text)], []),
            ):
                reader.run(result)
            self.assertEqual(result.errors, [])
            self.assertEqual(len(result.failures), 1)
            failure = result.failures[0][1]
            self.assertIn("Start profile", failure)
            self.assertIn(relative_report, failure)
            return SimpleNamespace(returncode=17, stdout="", stderr=failure)

        def later_reader_runner(argv: tuple[str, ...], **_kwargs: object) -> object:
            if argv == dispatch.GATE_COMMANDS[dispatch.GateId.REPORT_READER].argv:
                return later_reader_result()
            return SimpleNamespace(returncode=0, stdout="ok\n", stderr="")

        full_plan, full_results = dispatch.dispatch_staged(
            root, runner=later_reader_runner
        )
        self.assertEqual(self.git(root, "write-tree").stdout.strip(), staged_tree)
        candidate_plan, candidate_results = dispatch.dispatch_staged(
            root,
            runner=later_reader_runner,
            route=dispatch.StagedGateRoute.CANDIDATE_ROLE_AWARE_V3,
        )
        self.assertEqual(self.git(root, "write-tree").stdout.strip(), staged_tree)

        for plan, results in (
            (full_plan, full_results),
            (candidate_plan, candidate_results),
        ):
            with self.subTest(route=plan.route.value):
                transcript = dispatch.executed_gate_transcript(plan, results)
                self.assertEqual(transcript.gate_ids[0], dispatch.GateId.LOSSLESS)
                self.assertEqual(transcript.gate_ids[-1], dispatch.GateId.REPORT_READER)
                self.assertEqual(transcript.exit_codes[-1], 17)
                self.assertIn("Start profile", results[-1].stderr)
                self.assertEqual(transcript.launched, len(transcript.gate_ids))
                self.assertEqual(len(transcript.argv_sha256), len(transcript.gate_ids))
                self.assertLess(transcript.launched, len(plan.gates))
                self.assertEqual(
                    transcript.gate_ids,
                    plan.gates[: transcript.launched],
                )
                observer = dispatch._executed_gate_observer_line(transcript)
                payload = json.loads(
                    observer.removeprefix(dispatch.OPTIMIZATION_OBSERVER_PREFIX)
                )
                self.assertEqual(payload["launched"], len(payload["gate_ids"]))
                self.assertEqual(
                    dispatch.parse_executed_gate_observer_line(observer), transcript
                )

        self.assertEqual(
            [
                (result.returncode, result.stdout, result.stderr)
                for result in full_results
                if result.returncode
            ],
            [
                (result.returncode, result.stdout, result.stderr)
                for result in candidate_results
                if result.returncode
            ],
        )

    def test_dispatch_default_is_full_and_candidate_requires_explicit_route(
        self,
    ) -> None:
        directory, root = self.staged_source()
        self.addCleanup(directory.cleanup)
        calls: list[tuple[str, ...]] = []

        def runner(argv: tuple[str, ...], **_kwargs: object) -> object:
            calls.append(argv)
            return SimpleNamespace(returncode=0)

        control, _ = dispatch.dispatch_staged(root, runner=runner)
        self.assertEqual(control.route, dispatch.StagedGateRoute.FULL_V2)
        expected_full = (
            dispatch.GateId.LOSSLESS,
            dispatch.GateId.FINDING_READER,
            dispatch.GateId.FALSIFIABILITY_READER,
            dispatch.GateId.GOAL_READER,
            dispatch.GateId.LIGHTWEIGHT_READER,
            dispatch.GateId.REPORT_READER,
            dispatch.GateId.REVIEW_CYCLE_READER,
            dispatch.GateId.RUNTIME_READER,
        )
        self.assertEqual(control.gates, expected_full)
        control_calls = len(calls)

        calls.clear()
        candidate, _ = dispatch.dispatch_staged(
            root,
            runner=runner,
            route=dispatch.StagedGateRoute.CANDIDATE_ROLE_AWARE_V3,
        )
        self.assertEqual(
            candidate.route,
            dispatch.StagedGateRoute.CANDIDATE_ROLE_AWARE_V3,
        )
        self.assertEqual(candidate.evidence[0].role, finding_guard.StagedRole.SOURCE)
        self.assertLess(len(calls), control_calls)

    def test_dispatch_cli_omission_selects_full_and_candidate_needs_a_flag(
        self,
    ) -> None:
        observed: list[object] = []

        def derive(_root: Path, _paths: object, *, route: object) -> object:
            observed.append(route)
            return finding_guard.StagedGatePlan("refused", (), (), ("control",), route)

        with tempfile.TemporaryDirectory() as directory:
            for extra, expected in (
                ((), dispatch.StagedGateRoute.FULL_V2),
                (
                    (
                        "--route",
                        dispatch.StagedGateRoute.CANDIDATE_ROLE_AWARE_V3.value,
                    ),
                    dispatch.StagedGateRoute.CANDIDATE_ROLE_AWARE_V3,
                ),
            ):
                with (
                    self.subTest(extra=extra),
                    patch.object(
                        sys,
                        "argv",
                        ["dispatch", "--root", directory, *extra],
                    ),
                    patch.object(
                        dispatch, "derive_staged_gate_plan", side_effect=derive
                    ),
                    redirect_stdout(io.StringIO()),
                    redirect_stderr(io.StringIO()),
                ):
                    self.assertEqual(dispatch.main(), 1)
                self.assertIs(observed[-1], expected)


class DefaultOptimizationAdmissionTests(unittest.TestCase):
    """OP-02: running a V3 candidate cannot make it the omitted route."""

    def test_role_aware_default_requires_admitted_execution_shadow(self) -> None:
        self.assertEqual(
            tuple(route.value for route in dispatch.StagedGateRoute),
            ("full-staged-v2", "candidate-role-aware-v3"),
        )
        self.assertNotIn(
            "candidate-role-aware-v2",
            tuple(route.value for route in dispatch.StagedGateRoute),
        )

    def test_retired_v2_dispatch_flag_is_rejected_not_aliased(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [
                    sys.executable,
                    str(
                        Path(__file__).resolve().parents[1]
                        / "tools/lifecycle_gate_dispatch.py"
                    ),
                    "--root",
                    directory,
                    "--route",
                    "candidate-role-aware-v2",
                ],
                check=False,
                capture_output=True,
                text=True,
            )
        self.assertEqual(result.returncode, 2)
        self.assertIn("invalid choice", result.stderr)


if __name__ == "__main__":
    unittest.main()
