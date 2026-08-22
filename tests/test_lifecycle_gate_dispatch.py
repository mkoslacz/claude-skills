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
from tests import test_report_content_contract as report_contract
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
