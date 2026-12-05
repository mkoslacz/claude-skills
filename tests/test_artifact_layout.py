"""The layout seam `tests/artifact_layout.py`: its census on the live tree, the census
rules on planted trees, and the import hook in this process and in child processes.
"""

from __future__ import annotations

import ast
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import tests
from tests.artifact_layout import (
    LANE,
    NOT_A_LIFECYCLE_SEGMENT,
    NOT_IN_LANE,
    SELECTOR,
    LayoutFinder,
    _BUILDS_NEW_ITSELF,
    _OUTSIDE_THE_LANE,
    _SEAM_BUILDS_BOTH,
    identity,
    install_selected_layout,
    lifecycle_test_population,
    rewrite_spelling,
    rewritten_tree,
    selected_layout,
    unclassified_segments,
    unplaced_modules,
    unpaired_delivery_flow_classes,
)

ROOT = Path(__file__).resolve().parents[1]
CLASS_HISTORY_SEEDS = (
    (
        "7b6457621556d425e898d0c02e82b8887eda0c63",
        (
            ("tests/test_delivery_flow_e2e.py", "tests/test_delivery_flow_e2e.py:2866"),
            (
                "tests/test_delivery_flow_e2e_4.py",
                "tests/test_delivery_flow_e2e_4.py:12",
            ),
            (
                "tests/test_delivery_flow_e2e_6.py",
                "tests/test_delivery_flow_e2e_6.py:8",
            ),
        ),
    ),
)
REFUSAL = (
    "PLUMBRULE_TEST_ARTIFACT_LAYOUT='bogus' selects no artifact layout; "
    "use one of legacy, new"
)

# A lane-shaped module: it imports a lifecycle reader, builds a Git fixture and spells a
# lifecycle path. `{segment}` is the line under test inside `f`.
LANE_SHAPED = (
    "import subprocess\n"
    "from tools import round_close\n"
    "\n"
    "\n"
    "def f(root):\n"
    "    subprocess.run(['git', 'init'], cwd=root)\n"
    "    path = root / 'docs/audits/x.md'\n"
    "    {segment}\n"
)
SEGMENT_LINE = 8


def planted_tree(directory: str, modules: dict[str, str]) -> Path:
    """A toolkit-shaped tree: one lifecycle reader, the guard and ``modules`` under tests/."""

    root = Path(directory)
    for name in ("tools", "references", "tests"):
        (root / name).mkdir()
    (root / "tools/round_close.py").write_text(
        "from tools import lifecycle_paths\n", encoding="utf-8"
    )
    (root / "references/finding_guard.py").write_text("", encoding="utf-8")
    for name, source in modules.items():
        (root / "tests" / f"{name}.py").write_text(source, encoding="utf-8")
    return root


def class_history_sites(root: Path) -> list[str]:
    from tests.test_consumer_chain_e2e import CHAIN_MATRIX

    return unpaired_delivery_flow_classes(root, CHAIN_MATRIX)


class LiveCensusTests(unittest.TestCase):
    """Every lifecycle test module is placed, and every lane bare segment is held."""

    def test_the_lane_is_g421_q3s_eleven_modules(self) -> None:
        self.assertEqual(
            sorted(LANE),
            [
                "test_context_packet",
                "test_finding_guard",
                "test_finding_guard_2",
                "test_lifecycle_paths",
                "test_report_preflight",
                "test_round_close",
                "test_round_close_2",
                "test_round_evidence",
                "test_wave_driver",
                "test_wave_driver_2",
                "test_wave_driver_routes",
            ],
        )

    def test_every_population_module_is_in_exactly_one_table(self) -> None:
        self.assertEqual(sorted(LANE & NOT_IN_LANE.keys()), [])
        self.assertEqual(
            lifecycle_test_population(ROOT), sorted(LANE | NOT_IN_LANE.keys())
        )
        self.assertEqual(unplaced_modules(ROOT), [])

    def test_every_lane_bare_segment_is_written_out_or_classified(self) -> None:
        self.assertEqual(unclassified_segments(ROOT), [])

    def test_every_reason_is_non_blank(self) -> None:
        for table in (NOT_IN_LANE, NOT_A_LIFECYCLE_SEGMENT):
            self.assertEqual(
                [key for key, reason in table.items() if not reason.strip()], []
            )


class PlantedCensusTests(unittest.TestCase):
    """The census rules, each driven by one planted tree."""

    def test_a_bare_segment_is_unclassified_until_its_function_is_keyed(self) -> None:
        source = LANE_SHAPED.format(segment="return path, root / 'docs' / 'audits'")
        with tempfile.TemporaryDirectory() as directory:
            root = planted_tree(directory, {"test_x": source})
            self.assertEqual(
                unclassified_segments(root, segments={}, not_in_lane={}),
                [f"tests/test_x.py:{SEGMENT_LINE}"],
            )
            keyed = {"tests/test_x.py:f": "names no fixture path"}
            self.assertEqual(
                unclassified_segments(root, segments=keyed, not_in_lane={}), []
            )
            blank = {"tests/test_x.py:f": "  "}
            self.assertEqual(
                unclassified_segments(root, segments=blank, not_in_lane={}),
                [f"tests/test_x.py:{SEGMENT_LINE}"],
            )
            placed_outside = {"test_x": "outside the lane"}
            self.assertEqual(
                unclassified_segments(root, segments={}, not_in_lane=placed_outside),
                [],
            )

    def test_a_key_whose_function_holds_no_bare_segment_is_stale(self) -> None:
        source = LANE_SHAPED.format(segment="return path")
        with tempfile.TemporaryDirectory() as directory:
            root = planted_tree(directory, {"test_x": source})
            keyed = {"tests/test_x.py:f": "names no fixture path"}
            self.assertEqual(
                unclassified_segments(root, segments=keyed, not_in_lane={}),
                ["tests/test_x.py:f"],
            )

    def test_a_module_level_bare_segment_keys_as_the_module(self) -> None:
        source = (
            LANE_SHAPED.format(segment="return path") + "SEGMENT = 'impl-guides/'\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            root = planted_tree(directory, {"test_x": source})
            self.assertEqual(
                unclassified_segments(root, segments={}, not_in_lane={}),
                ["tests/test_x.py:9"],
            )
            keyed = {"tests/test_x.py:<module>": "a module-level segment"}
            self.assertEqual(
                unclassified_segments(root, segments=keyed, not_in_lane={}), []
            )

    def test_a_lifecycle_module_is_unplaced_until_it_is_placed_with_a_reason(
        self,
    ) -> None:
        source = LANE_SHAPED.format(segment="return path")
        with tempfile.TemporaryDirectory() as directory:
            root = planted_tree(directory, {"test_x": source, "test_plain": "X = 1\n"})
            self.assertEqual(lifecycle_test_population(root), ["test_x"])
            self.assertEqual(unplaced_modules(root, not_in_lane={}), ["test_x"])
            self.assertEqual(
                unplaced_modules(root, not_in_lane={"test_x": "a reason"}), []
            )
            self.assertEqual(
                unplaced_modules(root, not_in_lane={"test_x": " "}), ["test_x"]
            )
            self.assertEqual(
                unplaced_modules(
                    root, not_in_lane={"test_x": "a reason", "test_gone": "r"}
                ),
                ["test_gone"],
            )

    def test_each_population_predicate_is_required(self) -> None:
        variants = {
            "no_reader": LANE_SHAPED.replace(
                "from tools import round_close", "import os"
            ),
            "no_fixture": LANE_SHAPED.replace("['git', 'init']", "['git', 'status']"),
            "no_path": LANE_SHAPED.replace("docs/audits/x.md", "docs/audit-trail/x.md"),
        }
        with tempfile.TemporaryDirectory() as directory:
            modules = {
                f"test_{name}": source.format(segment="return path")
                for name, source in variants.items()
            }
            modules["test_helper_fixture"] = (
                "from tests import helper\nfrom tools import round_close\n"
                "PATH = 'docs/impl-guides/g.md'\n"
            )
            modules["helper"] = "import subprocess\nsubprocess.run(('git', 'init'))\n"
            root = planted_tree(directory, modules)
            self.assertEqual(lifecycle_test_population(root), ["test_helper_fixture"])


class DeliveryFlowLayoutCensusTests(unittest.TestCase):
    def test_delivery_flow_classes_have_a_layout_new_route(self) -> None:
        self.assertEqual(class_history_sites(ROOT), [])

    def test_both_layout_reasons_require_a_sibling_or_matrix_cell(self) -> None:
        source = (
            "class DeliveryFlowFixture: pass\n\n"
            "class FamilyRoot(DeliveryFlowFixture): pass\n\n"
            "class Planted(FamilyRoot):\n"
            "    def test_cell(self): pass\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tests").mkdir()
            (root / "tests/test_planted_flow.py").write_text(source, encoding="utf-8")
            for reason in (_SEAM_BUILDS_BOTH, _BUILDS_NEW_ITSELF):
                self.assertEqual(
                    unpaired_delivery_flow_classes(
                        root,
                        (),
                        {"test_planted_flow": reason},
                    ),
                    ["tests/test_planted_flow.py:3"],
                )
            self.assertEqual(
                unpaired_delivery_flow_classes(
                    root,
                    (),
                    {"test_planted_flow": "an unapproved route"},
                ),
                ["tests/test_planted_flow.py:3"],
            )
            self.assertEqual(
                unpaired_delivery_flow_classes(
                    root,
                    (),
                    {"test_planted_flow": _OUTSIDE_THE_LANE},
                ),
                [],
            )
            self.assertEqual(
                unpaired_delivery_flow_classes(
                    root,
                    [
                        SimpleNamespace(
                            module="tests.test_planted_flow",
                            test="Planted.test_cell",
                        )
                    ],
                    {"test_planted_flow": _SEAM_BUILDS_BOTH},
                ),
                [],
            )
            (root / "tests/test_planted_flow.py").write_text(
                source
                + "\nclass NewPlanted(Planted):\n"
                + "    artifact_root = LAYOUT_NEW_ROOT\n",
                encoding="utf-8",
            )
            self.assertEqual(
                unpaired_delivery_flow_classes(
                    root,
                    (),
                    {"test_planted_flow": _SEAM_BUILDS_BOTH},
                ),
                [],
            )

    def test_class_census_reads_its_historical_base(self) -> None:
        commit, rows = CLASS_HISTORY_SEEDS[0]
        expected = []
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for path, site in rows:
                source = subprocess.check_output(
                    ["git", "show", f"{commit}:{path}"],
                    cwd=ROOT,
                )
                destination = root / path
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(source)
                expected.append(site)
            self.assertEqual(class_history_sites(root), sorted(expected))


class RewriteTests(unittest.TestCase):
    """The hook's rewrite, read in this process without installing it."""

    def test_only_a_root_occurrence_moves_under_the_toolkit_root(self) -> None:
        cases = {
            "docs/audits": "docs/plumbrule/audits",
            "docs/impl-guides/": "docs/plumbrule/impl-guides/",
            "see docs/audits/x.md#OP-01 here": "see docs/plumbrule/audits/x.md#OP-01 here",
            "docs/plumbrule/audits/x.md": "docs/plumbrule/audits/x.md",
            "docs/audit-trail/x.md": "docs/audit-trail/x.md",
            "docs/auditsy": "docs/auditsy",
            "docs/audits-old/x.md": "docs/audits-old/x.md",
            "/tmp/repo/docs/audits/x.md": "/tmp/repo/docs/audits/x.md",
            "mydocs/audits/x.md": "mydocs/audits/x.md",
        }
        self.assertEqual({text: rewrite_spelling(text) for text in cases}, cases)

    def test_every_str_constant_but_identitys_own_arguments_is_rewritten(self) -> None:
        source = (
            "A = 'docs/audits/x.md'\n"
            "B = 'docs/impl-guides'\n"
            "C = f'see docs/audits/{k}.md#OP-01 here'\n"
            "D = identity('docs/audits/x.md#OP-01')\n"
            "E = layout.identity('docs/impl-guides/g.md#IMPL-1', 'docs/audits/y.md')\n"
            "F = identity(other('docs/audits/z.md'))\n"
            "G = b'docs/audits/x.md'\n"
        )
        self.assertEqual(
            ast.unparse(rewritten_tree(source)).splitlines(),
            [
                "A = 'docs/plumbrule/audits/x.md'",
                "B = 'docs/plumbrule/impl-guides'",
                "C = f'see docs/plumbrule/audits/{k}.md#OP-01 here'",
                "D = identity('docs/audits/x.md#OP-01')",
                "E = layout.identity('docs/impl-guides/g.md#IMPL-1', 'docs/audits/y.md')",
                "F = identity(other('docs/plumbrule/audits/z.md'))",
                "G = b'docs/audits/x.md'",
            ],
        )

    def test_identity_folds_either_spelling_to_the_legacy_identity(self) -> None:
        legacy_audit = (Path("docs") / "audits" / "x.md").as_posix()
        legacy_guide = (Path("docs") / "impl-guides" / "g.md").as_posix()
        self.assertEqual(
            [
                identity("docs/plumbrule/audits/x.md#OP-01"),
                identity("docs/audits/x.md#OP-01"),
                identity(rewrite_spelling(f"{legacy_guide}#IMPL-1")),
                identity("docs/plumbrule/README.md"),
            ],
            [
                f"{legacy_audit}#OP-01",
                f"{legacy_audit}#OP-01",
                f"{legacy_guide}#IMPL-1",
                "docs/plumbrule/README.md",
            ],
        )

    def test_the_finder_takes_only_tests_modules_outside_the_seam(self) -> None:
        finder = LayoutFinder()
        loaders = {
            name: type(spec.loader).__name__ if spec else None
            for name in (
                "tests.artifact_layout",
                "tests.gate_scope",
                "tests.test_artifact_layout",
                "tests.support",
                "tools.lifecycle_paths",
                "tests",
            )
            for spec in [finder.find_spec(name, list(tests.__path__))]
        }
        self.assertEqual(
            loaders,
            {
                "tests.artifact_layout": None,
                "tests.gate_scope": None,
                "tests.test_artifact_layout": "_LayoutLoader",
                "tests.support": "_LayoutLoader",
                "tools.lifecycle_paths": None,
                "tests": None,
            },
        )


class SelectorTests(unittest.TestCase):
    """The selector, read from a mapping in this process."""

    def test_absent_legacy_and_new_select_their_layout(self) -> None:
        self.assertEqual(
            [
                selected_layout({}),
                selected_layout({SELECTOR: "legacy"}),
                selected_layout({SELECTOR: "new"}),
            ],
            ["legacy", "legacy", "new"],
        )

    def test_an_unknown_value_refuses_by_name(self) -> None:
        with self.assertRaises(SystemExit) as refused:
            selected_layout({SELECTOR: "bogus"})
        self.assertEqual(str(refused.exception), REFUSAL)

    def test_installing_legacy_hides_the_selector_and_hooks_nothing(self) -> None:
        environ = {SELECTOR: "legacy", "OTHER": "kept"}
        finders = list(sys.meta_path)
        self.assertEqual(install_selected_layout(environ), "legacy")
        self.assertEqual(environ, {"OTHER": "kept"})
        self.assertEqual(sys.meta_path, finders)


def child_environment(layout: str | None) -> dict[str, str]:
    environ = {
        key: value
        for key, value in os.environ.items()
        if key not in {SELECTOR, "PYTHONDONTWRITEBYTECODE"}
    }
    if layout is not None:
        environ[SELECTOR] = layout
    return environ


def run_child(
    code: str, layout: str | None, *arguments: str
) -> subprocess.CompletedProcess[str]:
    """``code`` in a fresh interpreter with the toolkit root first on ``sys.path``."""

    return subprocess.run(
        [sys.executable, "-c", f"import sys; sys.path.insert(0, sys.argv[1]); {code}"]
        + [str(ROOT), *arguments],
        cwd=ROOT,
        env=child_environment(layout),
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )


PLANTED = (
    "from tests.artifact_layout import identity\n"
    "VALUES = (\n"
    "    '{audit_x}',\n"
    "    '{guide}',\n"
    "    f'{audit_root}/{{0}}.md',\n"
    "    identity('{audit_x}#OP-01'),\n"
    "    'docs/audit-trail/x.md docs/auditsy',\n"
    ")\n"
).format(
    audit_x="docs/" + "audits/x.md",
    guide="docs/" + "impl-guides",
    audit_root="docs/" + "audits",
)
# Imports the planted `tests` module from `sys.argv[2]` and prints its values.
IMPORT_PLANTED = (
    "import tests; tests.__path__.append(sys.argv[2]); "
    "import tests.test_planted_layout_seam as m; print('|'.join(m.VALUES))"
)
LEGACY_VALUES = "|".join(
    (
        identity("docs/plumbrule/audits/x.md"),
        (Path("docs") / "impl-guides").as_posix(),
        identity("docs/plumbrule/audits/0.md"),
        identity("docs/plumbrule/audits/x.md#OP-01"),
        identity("docs/audit-trail/x.md docs/auditsy"),
    )
)
NEW_VALUES = "|".join(
    (
        "docs/plumbrule/audits/x.md",
        "docs/plumbrule/impl-guides",
        "docs/plumbrule/audits/0.md",
        identity("docs/plumbrule/audits/x.md#OP-01"),
        "docs/audit-trail/x.md docs/auditsy",
    )
)


class ChildProcessHookTests(unittest.TestCase):
    """The hook as `tests/__init__.py` installs it, one fresh interpreter per layout."""

    def test_legacy_new_legacy_imports_of_one_module_never_share_bytecode(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, "test_planted_layout_seam.py").write_text(
                PLANTED, encoding="utf-8"
            )
            cache = Path(directory, "__pycache__")
            readings = [run_child(IMPORT_PLANTED, None, directory)]
            legacy_bytecode = {path.name: path.read_bytes() for path in cache.iterdir()}
            readings.append(run_child(IMPORT_PLANTED, "new", directory))
            after_new = {path.name: path.read_bytes() for path in cache.iterdir()}
            readings.append(run_child(IMPORT_PLANTED, "legacy", directory))
        self.assertEqual(
            [(reading.returncode, reading.stdout.strip()) for reading in readings],
            [(0, LEGACY_VALUES), (0, NEW_VALUES), (0, LEGACY_VALUES)],
        )
        self.assertEqual(len(legacy_bytecode), 1)
        self.assertEqual(after_new, legacy_bytecode)

    def test_a_child_of_a_layout_new_process_sees_no_selector(self) -> None:
        code = (
            "import os, subprocess, tests; "
            "print(tests.ARTIFACT_LAYOUT, os.environ.get(sys.argv[2]), flush=True); "
            "subprocess.run([sys.executable, '-c', "
            "'import os, sys; print(os.environ.get(sys.argv[1]))', sys.argv[2]], check=True)"
        )
        reading = run_child(code, "new", SELECTOR)
        self.assertEqual(
            (reading.returncode, reading.stdout.splitlines()), (0, ["new None", "None"])
        )

    def test_nothing_outside_tests_is_rewritten_under_new(self) -> None:
        code = (
            "import tests; sys.path.insert(0, sys.argv[2]); "
            "import planted_outside_tests as m; print(m.VALUE)"
        )
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, "planted_outside_tests.py").write_text(
                "VALUE = 'docs/audits/x.md'\n", encoding="utf-8"
            )
            reading = run_child(code, "new", directory)
        self.assertEqual(
            (reading.returncode, reading.stdout.strip()), (0, "docs/audits/x.md")
        )

    def test_an_unknown_selector_stops_the_suite_by_name(self) -> None:
        reading = run_child("import tests", "bogus")
        self.assertEqual(
            (reading.returncode, reading.stderr.strip().splitlines()[-1:]),
            (1, [REFUSAL]),
        )


if __name__ == "__main__":
    unittest.main()
