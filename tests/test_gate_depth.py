"""Contract tests for the fail-closed gate-depth reader and runner seam."""

from __future__ import annotations

import ast
import io
import re
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

from tools import concurrent_test_run as runner
from tools import gate_depth


def all_members(root: Path) -> list[str]:
    """Return Python and Node members in the whole-repository universe."""

    return gate_depth.discover_python_modules(root) + [
        f"node:{path}" for path in gate_depth.discover_node_suites(root)
    ]


ROOT = Path(__file__).resolve().parents[1]

GATE_POINT_FILES = {
    "wave worker": ROOT / "references" / "worker-execution-protocol.md",
    "wave boundary": ROOT / "start-impl" / "SKILL.md",
}
"""The two files that tell an agent what to run before it may report a card."""

# Gate points the recorded recall table shows as zero-miss, and the depth each
# earned.  Empty by measurement rather than by omission: the seeded-defect
# comparison recorded in the implementation report of
# `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md` found,
# at both gate points, defects `full` caught and the candidate missed.  Adding a
# name here without a zero-miss row in that table is the defect this constant
# exists to make visible; `tools/gate_depth.py` never reads it, and no file in
# the repository records an admission verdict for a reader to consume.
ADMITTED_SHALLOW_GATE_DEPTHS: dict[str, str] = {}

SHALLOW_SELECTION = re.compile(
    r"--depth\s+(fast|wave)\b|select(?:s|ing|ed)?\s+`(fast|wave)`"
)
"""A shallower depth named as the thing a gate point runs."""

NO_WHOLE_REPOSITORY_SELECTION = (
    "`node_suites_for_depth` returns nothing below `full`, so no shallow depth "
    "is a whole-repository selection until a Node membership is admitted."
)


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
        # design-prototype's own Node suite left this repository in round 13
        # (`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-01`),
        # so the declared glob discovers nothing today; asserted explicitly rather
        # than assumed non-empty, so a future Node suite reappearing under the
        # declared glob is what turns this back into a real non-vacuity check.
        node = gate_depth.discover_node_suites(ROOT)
        self.assertEqual(node, [])
        self.assertEqual(gate_depth.node_suites_for_depth("fast", ROOT), [])
        self.assertEqual(gate_depth.node_suites_for_depth("wave", ROOT), [])
        self.assertEqual(gate_depth.node_suites_for_depth("full", ROOT), node)
        self.assertTrue(
            all(
                member.startswith("node:")
                for member in all_members(ROOT)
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
            gate_depth.test_reach(root, ())
            self.assertEqual(sorted(root.rglob("*")), before)


class LaneIntersectionReachTests(unittest.TestCase):
    def test_the_repository_new_reach_is_bound_to_the_lane(self) -> None:
        from tests import artifact_layout

        lane = {f"tests.{stem}" for stem in artifact_layout.LANE}
        reach = gate_depth.test_reach(ROOT, ("tools/wave_driver.py",))
        self.assertTrue(set(reach["new"]) <= lane)
        self.assertIn("tests.test_wave_driver", reach["new"])
        self.assertNotIn("tests.test_review_cycle_phase_contract", reach["new"])

    def _reach_for_layout(self, layout: str) -> dict[str, list[str]]:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            tests = root / "tests"
            tests.mkdir()
            for stem in ("test_a", "test_b"):
                (tests / f"{stem}.py").write_text("", encoding="utf-8")
            (tests / "artifact_layout.py").write_text(layout, encoding="utf-8")
            return gate_depth.test_reach(root, ("tests/test_a.py", "tests/test_b.py"))

    def test_a_frozenset_lane_restricts_new(self) -> None:
        reach = self._reach_for_layout('LANE = frozenset({"test_a"})\n')
        self.assertEqual(reach["default"], ["tests.test_a", "tests.test_b"])
        self.assertEqual(reach["new"], ["tests.test_a"])

    def test_a_plain_set_literal_lane_restricts_new(self) -> None:
        reach = self._reach_for_layout('LANE = {"test_b"}\n')
        self.assertEqual(reach["new"], ["tests.test_b"])

    def test_an_annotated_lane_restricts_new(self) -> None:
        reach = self._reach_for_layout('LANE: frozenset[str] = frozenset({"test_a"})\n')
        self.assertEqual(reach["new"], ["tests.test_a"])

    def test_a_declared_empty_lane_restricts_new_to_nothing(self) -> None:
        reach = self._reach_for_layout("LANE = frozenset()\n")
        self.assertEqual(reach["new"], [])

    def test_a_lane_built_from_a_name_falls_back_to_subtraction(self) -> None:
        reach = self._reach_for_layout(
            'NAMES = {"test_a"}\nLANE = frozenset(NAMES)\n'
            'NOT_IN_LANE = {"test_b": "reason"}\n'
        )
        self.assertEqual(reach["new"], ["tests.test_a"])

    def test_a_not_in_lane_only_layout_keeps_the_fallback(self) -> None:
        reach = self._reach_for_layout('NOT_IN_LANE = {"test_b": "reason"}\n')
        self.assertEqual(reach["new"], ["tests.test_a"])

    def test_a_layout_that_raises_at_import_is_still_read_as_syntax(self) -> None:
        reach = self._reach_for_layout(
            'raise RuntimeError("never imported")\nLANE = {"test_b"}\n'
        )
        self.assertEqual(reach["new"], ["tests.test_b"])


class TestReachTests(unittest.TestCase):
    def test_r1_reach_keeps_delivery_flow_in_default_and_out_of_new(self) -> None:
        reach = gate_depth.test_reach(
            ROOT, ("tools/wave_driver.py", "tests/test_wave_driver_2.py")
        )
        self.assertIn("tests.test_delivery_flow_e2e", reach["default"])
        self.assertNotIn("tests.test_delivery_flow_e2e", reach["new"])

    def test_a_spelled_message_selects_its_test_module_alone(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            tests = root / "tests"
            tests.mkdir()
            (tests / "test_message.py").write_text(
                'REFUSAL = "TARGETED_GATE_SELECTS_NOTHING"\n', encoding="utf-8"
            )
            (tests / "test_other.py").write_text("VALUE = 1\n", encoding="utf-8")

            self.assertEqual(
                {"default": ["tests.test_message"], "new": ["tests.test_message"]},
                gate_depth.test_reach(
                    root, (), messages=("TARGETED_GATE_SELECTS_NOTHING",)
                ),
            )
            self.assertEqual(
                {"default": [], "new": []},
                gate_depth.test_reach(root, (), messages=("not spelled",)),
            )

    def test_new_layout_reads_not_in_lane_as_syntax_and_excludes_the_selector(
        self,
    ) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            tests = root / "tests"
            tests.mkdir()
            (tests / "artifact_layout.py").write_text(
                'raise RuntimeError("must not import")\n'
                'NOT_IN_LANE: dict[str, str] = {"test_outside": "outside reason"}\n',
                encoding="utf-8",
            )
            (tests / "test_outside.py").write_text("VALUE = 1\n", encoding="utf-8")
            (tests / "test_artifact_layout.py").write_text(
                "VALUE = 2\n", encoding="utf-8"
            )

            reach = gate_depth.test_reach(
                root,
                ("tests/test_outside.py", "tests/test_artifact_layout.py"),
            )
            self.assertIn("tests.test_outside", reach["default"])
            self.assertIn("tests.test_artifact_layout", reach["default"])
            self.assertNotIn("tests.test_outside", reach["new"])
            self.assertNotIn("tests.test_artifact_layout", reach["new"])

    def test_a_lane_module_stays_in_both_layouts(self) -> None:
        reach = gate_depth.test_reach(ROOT, ("tests/test_round_close.py",))
        self.assertIn("tests.test_round_close", reach["default"])
        self.assertIn("tests.test_round_close", reach["new"])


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


class CumulativeDepthTests(unittest.TestCase):
    """`wave` may never skip what the worker gate before it already ran."""

    def test_wave_selection_contains_every_fast_member(self) -> None:
        fast = set(gate_depth.modules_for_depth("fast", ROOT))
        wave = set(gate_depth.modules_for_depth("wave", ROOT))
        self.assertTrue(fast)
        self.assertEqual(set(), fast - wave)
        self.assertTrue(wave - fast)

    def test_the_cumulative_map_is_monotone_over_every_depth(self) -> None:
        self.assertEqual(set(gate_depth.CUMULATIVE_DEPTHS), set(gate_depth.DEPTHS))
        previous: set[str] = set()
        for depth in gate_depth.DEPTHS:
            with self.subTest(depth=depth):
                included = set(gate_depth.CUMULATIVE_DEPTHS[depth])
                self.assertIn(depth, included)
                self.assertLessEqual(previous, included)
                previous = included

    def test_each_shallow_depth_stays_strictly_smaller_than_full(self) -> None:
        full = gate_depth.modules_for_depth("full", ROOT)
        for depth in gate_depth.SHALLOW_DEPTHS:
            with self.subTest(depth=depth):
                selected = gate_depth.modules_for_depth(depth, ROOT)
                self.assertTrue(selected)
                self.assertLess(len(selected), len(full))

    def test_no_shallow_depth_is_a_whole_repository_selection(self) -> None:
        # See `GateDepthReaderTests.test_node_suites_are_whole_repository_members_
        # at_full_only` above: design-prototype's own Node suite left this
        # repository in round 13 (OP-01), so the declared glob discovers nothing
        # today. Named explicitly rather than assumed non-empty.
        self.assertEqual(gate_depth.discover_node_suites(ROOT), [])
        for depth in gate_depth.SHALLOW_DEPTHS:
            with self.subTest(depth=depth):
                self.assertEqual([], gate_depth.node_suites_for_depth(depth, ROOT))
        contract = " ".join(
            (ROOT / "references" / "gate-depth.md").read_text(encoding="utf-8").split()
        )
        self.assertIn(NO_WHOLE_REPOSITORY_SELECTION, contract)


class AdmittedGateDepthTests(unittest.TestCase):
    """A gate point may name a shallower depth only where recall admitted it."""

    def test_no_gate_point_names_an_unadmitted_shallow_depth(self) -> None:
        for gate_point, path in GATE_POINT_FILES.items():
            with self.subTest(gate_point=gate_point):
                text = path.read_text(encoding="utf-8")
                self.assertIn("`full`", text)
                named = {
                    match.group(1) or match.group(2)
                    for match in SHALLOW_SELECTION.finditer(text)
                }
                admitted = {
                    depth
                    for point, depth in ADMITTED_SHALLOW_GATE_DEPTHS.items()
                    if point == gate_point
                }
                self.assertEqual(set(), named - admitted)

    def test_every_admitted_gate_point_is_one_this_module_reads(self) -> None:
        self.assertEqual(
            set(),
            set(ADMITTED_SHALLOW_GATE_DEPTHS) - set(GATE_POINT_FILES),
        )
        self.assertEqual(
            set(),
            set(ADMITTED_SHALLOW_GATE_DEPTHS.values()) - set(gate_depth.SHALLOW_DEPTHS),
        )

    def test_the_reader_does_not_store_a_gate_outcome(self) -> None:
        tree = ast.parse((ROOT / "tools" / "gate_depth.py").read_text(encoding="utf-8"))
        names = {
            node.func.id
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        }
        attributes = {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        self.assertEqual(set(), names & {"open"})
        self.assertEqual(
            set(),
            attributes & {"write_text", "write_bytes", "open", "dump", "dumps"},
        )
        imports = {
            alias.name
            for node in ast.walk(tree)
            if isinstance(node, ast.Import)
            for alias in node.names
        } | {
            node.module
            for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom) and node.module is not None
        }
        self.assertFalse(
            any(name == "tests" or name.startswith("tests.") for name in imports)
        )


if __name__ == "__main__":
    unittest.main()
