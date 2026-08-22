from __future__ import annotations

import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import FrozenInstanceError
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from references import finding_guard
from tools import lifecycle_gate_dispatch as dispatch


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
            route=dispatch.StagedGateRoute.CANDIDATE_ROLE_AWARE_V2,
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
                finding_guard.StagedGateRoute.CANDIDATE_ROLE_AWARE_V2.value,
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
            finding_guard.StagedGateRoute.CANDIDATE_ROLE_AWARE_V2.value,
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
            route=dispatch.StagedGateRoute.CANDIDATE_ROLE_AWARE_V2,
        )
        self.assertEqual(
            candidate.route,
            dispatch.StagedGateRoute.CANDIDATE_ROLE_AWARE_V2,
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
                        dispatch.StagedGateRoute.CANDIDATE_ROLE_AWARE_V2.value,
                    ),
                    dispatch.StagedGateRoute.CANDIDATE_ROLE_AWARE_V2,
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


if __name__ == "__main__":
    unittest.main()
