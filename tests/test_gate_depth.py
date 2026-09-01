"""Contract tests for the fail-closed gate-depth reader and runner seam."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

from tools import concurrent_test_run as runner
from tools import gate_depth


ROOT = Path(__file__).resolve().parents[1]


class GateDepthReaderTests(unittest.TestCase):
    def test_full_is_the_complete_python_discovery_set(self) -> None:
        self.assertEqual(
            gate_depth.modules_for_depth("full", ROOT),
            runner.discover_modules(ROOT),
        )

    def test_every_live_module_resolves_to_one_depth(self) -> None:
        modules = runner.discover_modules(ROOT)
        for module in modules:
            with self.subTest(module=module):
                memberships = sum(
                    module in gate_depth.PYTHON_DEPTH_MEMBERS.get(depth, ())
                    for depth in gate_depth.SHALLOW_DEPTHS
                )
                self.assertLessEqual(memberships, 1)
                self.assertIn(gate_depth.depth_for_module(module), gate_depth.DEPTHS)
        self.assertEqual(
            {gate_depth.depth_for_module(module) for module in modules},
            {"fast", "wave", "full"},
        )

    def test_an_undeclared_module_is_fail_closed_to_full(self) -> None:
        declaration: dict[str, frozenset[str]] = {
            "fast": frozenset(),
            "wave": frozenset(),
        }
        self.assertEqual(
            gate_depth.depth_for_module(
                "tests.test_added_later", declaration=declaration
            ),
            "full",
        )

    def test_stale_declaration_is_refused_by_name(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tests").mkdir()
            (root / "tests" / "test_present.py").write_text("", encoding="utf-8")
            declaration: dict[str, frozenset[str]] = {
                "fast": frozenset({"tests.test_removed"})
            }
            with self.assertRaisesRegex(
                gate_depth.GateDepthRefused, "tests.test_removed"
            ):
                gate_depth.validate_declaration(root, declaration=declaration)

    def test_duplicate_shallow_membership_is_refused(self) -> None:
        declaration: dict[str, frozenset[str]] = {
            "fast": frozenset({"tests.test_present"}),
            "wave": frozenset({"tests.test_present"}),
        }
        with self.assertRaisesRegex(gate_depth.GateDepthRefused, "tests.test_present"):
            gate_depth.depth_for_module("tests.test_present", declaration=declaration)

    def test_unknown_depth_is_refused_and_names_the_value(self) -> None:
        with self.assertRaisesRegex(gate_depth.GateDepthRefused, "tier"):
            gate_depth.modules_for_depth("tier", ROOT)

    def test_node_suites_are_whole_repository_members_at_full_only(self) -> None:
        node = gate_depth.discover_node_suites(ROOT)
        self.assertTrue(node)
        self.assertEqual(gate_depth.node_suites_for_depth("fast", ROOT), [])
        self.assertEqual(gate_depth.node_suites_for_depth("wave", ROOT), [])
        self.assertEqual(gate_depth.node_suites_for_depth("full", ROOT), node)
        self.assertTrue(
            all(
                member.startswith("node:")
                for member in gate_depth.all_members(ROOT)
                if member.startswith("node:")
            )
        )

    def test_reader_does_not_create_a_result_store(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tests").mkdir()
            (root / "tests" / "test_fixture.py").write_text("", encoding="utf-8")
            before = sorted(root.rglob("*"))
            gate_depth.members_for_depth("full", root)
            self.assertEqual(sorted(root.rglob("*")), before)


class RunnerDepthContractTests(unittest.TestCase):
    def test_runner_defaults_to_full_without_selecting_a_shallower_depth(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tests").mkdir()
            selected = ["tests.test_fixture"]
            with (
                mock.patch.object(
                    runner, "modules_for_depth", return_value=selected
                ) as pick,
                mock.patch.object(runner, "run_coverage", return_value=0),
                mock.patch.object(runner, "run_modules", return_value=[]),
                mock.patch.object(runner, "missing_shards", return_value=[]),
                redirect_stdout(io.StringIO()),
                redirect_stderr(io.StringIO()),
            ):
                self.assertEqual(runner.main(["--root", str(root)]), 0)
            pick.assert_called_once_with("full", root.resolve())

    def test_runner_passes_an_explicit_depth_to_the_reader(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tests").mkdir()
            with (
                mock.patch.object(
                    runner, "modules_for_depth", return_value=["tests.test_fixture"]
                ) as pick,
                mock.patch.object(runner, "run_coverage", return_value=0),
                mock.patch.object(runner, "run_modules", return_value=[]),
                mock.patch.object(runner, "missing_shards", return_value=[]),
                redirect_stdout(io.StringIO()),
                redirect_stderr(io.StringIO()),
            ):
                self.assertEqual(
                    runner.main(["--root", str(root), "--depth", "fast"]), 0
                )
            pick.assert_called_once_with("fast", root.resolve())

    def test_runner_refuses_an_unknown_depth_before_running_anything(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tests").mkdir()
            err = io.StringIO()
            with redirect_stdout(io.StringIO()), redirect_stderr(err):
                code = runner.main(["--root", str(root), "--depth", "not-a-depth"])
            self.assertEqual(code, 2)
            self.assertIn("not-a-depth", err.getvalue())

    def test_fast_selection_is_strictly_smaller_than_full_on_this_repository(
        self,
    ) -> None:
        fast = gate_depth.modules_for_depth("fast", ROOT)
        full = gate_depth.modules_for_depth("full", ROOT)
        self.assertTrue(fast)
        self.assertLess(len(fast), len(full))


if __name__ == "__main__":
    unittest.main()
