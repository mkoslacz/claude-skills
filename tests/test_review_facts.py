from __future__ import annotations

import ast
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

from tools import layout_census, review_facts, review_perf_facts

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools/review_facts.py"
SECTIONS = {
    "layout",
    "import_cycles",
    "file_sizes",
    "naming_smells",
    "readability_outliers",
    "readability_outliers_total",
    "layer_imports",
    "conditional_and_scripts",
    "module_test_map",
    "perf_hotspots",
}
EMPTY = {
    "layout": {"flat": []},
    "import_cycles": [],
    "file_sizes": {"production": [], "tests": []},
    "naming_smells": [],
    "readability_outliers": [],
    "readability_outliers_total": 0,
    "layer_imports": [],
    "conditional_and_scripts": {"directives": [], "scripts": []},
    "module_test_map": {"mentions": {}, "zero_test_mentions": []},
    "perf_hotspots": {
        "loop_io": [],
        "nested_loops": [],
        "nested_loops_total": 0,
        "serial_external_loops": [],
        "wrappers": [],
        "wrappers_total": 0,
    },
}


def repository(directory: Path, files: dict[str, str]) -> Path:
    subprocess.run(["git", "init", "-q"], cwd=directory, check=True)
    for relative, text in files.items():
        path = directory / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    subprocess.run(["git", "add", "."], cwd=directory, check=True)
    return directory


def packet(files: dict[str, str]) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as name:
        root = repository(Path(name), files)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            status = review_facts.main(["--root", str(root)])
        assert status == 0, status
        return json.loads(out.getvalue())


def lines(count: int, first: str = "", filler: str = "let x = 1") -> str:
    return (
        "\n".join([first, *[filler] * (count - 1)] if first else [filler] * count)
        + "\n"
    )


def nested(levels: int) -> str:
    opens = [f"if x{i} {{" for i in range(levels)]
    return "\n".join(["func f() {", *opens, "}" * levels, "}"]) + "\n"


def class_history_sites(root: Path) -> list[str]:
    """Each raw-suffix membership test over SOURCE_SUFFIXES, as `path:line`."""

    sites = []
    for directory, names, files in os.walk(root):
        names[:] = [name for name in names if not name.startswith(".")]
        for name in files:
            if not name.endswith(".py"):
                continue
            path = Path(directory) / name
            relative = path.relative_to(root).as_posix()
            tree = ast.parse(path.read_text(encoding="utf-8"))
            sites.extend(
                f"{relative}:{node.lineno}"
                for node in ast.walk(tree)
                if isinstance(node, ast.Compare)
                and any(isinstance(op, (ast.In, ast.NotIn)) for op in node.ops)
                and any(
                    getattr(c, "id", getattr(c, "attr", None)) == "SOURCE_SUFFIXES"
                    for c in node.comparators
                )
                and isinstance(node.left, ast.Attribute)
                and node.left.attr == "suffix"
            )
    return sorted(sites)


CLASS_HISTORY_SEEDS = (
    {
        "commit": "3eafeafe5795a0a41ad4a4518a39c63f07ffccb8",
        "paths": ("tools/review_facts.py",),
        "sites": ("tools/review_facts.py:166",),
    },
)


class ReviewFactsTests(unittest.TestCase):
    def test_every_smell_token_and_a_non_smell_stem(self) -> None:
        tokens = [
            "CR12",
            "IV3",
            "OP4",
            "EFF5",
            "V3",
            "Phase2",
            "Round9",
            "Sprint1",
            "PR77",
            "Fix8",
            "Bug9",
            "Ticket10",
            "Regression",
            "Misc",
        ]
        files = {f"src/Config{token}Tests.swift": "let x = 1\n" for token in tokens}
        files.update(
            {
                "src/Overview.swift": "",
                "src/Miscellaneous.swift": "",
                "src/Dev3.swift": "",
            }
        )
        files["src/snake_PR12_case.py"] = "x = 1\n"
        smells = packet(files)["naming_smells"]
        expected = [{"path": f"src/Config{t}Tests.swift", "token": t} for t in tokens]
        expected.append({"path": "src/snake_PR12_case.py", "token": "PR12"})
        self.assertEqual(
            sorted(smells, key=lambda r: r["path"]),
            sorted(expected, key=lambda r: r["path"]),
        )

    def test_size_bands_and_the_test_threshold(self) -> None:
        body = "struct S {}\nfunc f() {}\n" + lines(499)
        files = {
            "src/Edge.swift": lines(500),
            "src/Mid.swift": body,
            "src/Big.swift": body + lines(500),
            "Tests/Edge.swift": lines(800),
            "Tests/Long.swift": lines(801),
        }
        sizes = packet(files)["file_sizes"]
        self.assertEqual(
            sizes["production"],
            [
                {
                    "path": "src/Big.swift",
                    "lines": 1001,
                    "band": ">1000",
                    "types": 1,
                    "members": 1,
                },
                {
                    "path": "src/Mid.swift",
                    "lines": 501,
                    "band": "500-1000",
                    "types": 1,
                    "members": 1,
                },
            ],
        )
        self.assertEqual(sizes["tests"], [{"path": "Tests/Long.swift", "lines": 801}])

    def test_nesting_four_is_reported_and_three_is_not(self) -> None:
        rows = packet({"a.swift": nested(3), "b.swift": nested(4)})[
            "readability_outliers"
        ]
        self.assertEqual(
            rows,
            [
                {
                    "path": "b.swift",
                    "line": 1,
                    "name": "f",
                    "lines": 7,
                    "max_nesting": 4,
                    "param_count": 0,
                    "bool_flags": 0,
                    "declarative_builder": False,
                }
            ],
        )

    def test_six_parameters_are_reported_and_five_are_not(self) -> None:
        def func(count: int) -> str:
            return "func f(" + ", ".join(f"p{i}: Int" for i in range(count)) + ") {}\n"

        rows = packet({"five.swift": func(5), "six.swift": func(6)})[
            "readability_outliers"
        ]
        self.assertEqual(
            [(r["path"], r["param_count"]) for r in rows], [("six.swift", 6)]
        )

    def test_boolean_flags_in_each_spelling(self) -> None:
        rows = packet(
            {
                "a.swift": "func f(flag: Bool) {}\n",
                "b.dart": "void g(bool flag, int n) {}\n",
                "c.py": "def h(a, flag: bool = False, *, other=True):\n    pass\n",
                "d.swift": "func plain(n: Int) {}\n",
            }
        )["readability_outliers"]
        self.assertEqual(
            [(r["path"], r["name"], r["bool_flags"]) for r in rows],
            [("c.py", "h", 2), ("b.dart", "g", 1), ("a.swift", "f", 1)],
        )

    def test_length_over_fifty_lines_in_both_parsers(self) -> None:
        def python(count: int) -> str:
            return "def f():\n" + "    x = 1\n" * (count - 1)

        def swift(count: int) -> str:
            return "func f() {\n" + "let x = 1\n" * (count - 2) + "}\n"

        rows = packet(
            {
                "a.py": python(50),
                "b.py": python(51),
                "c.swift": swift(50),
                "d.swift": swift(51),
            }
        )["readability_outliers"]
        self.assertEqual(
            [(r["path"], r["lines"]) for r in rows], [("b.py", 51), ("d.swift", 51)]
        )

    def test_an_elif_chain_is_not_nesting_and_a_broken_file_is_skipped(self) -> None:
        chain = "def f(x):\n    if x == 0:\n        pass\n" + "".join(
            f"    elif x == {i}:\n        pass\n" for i in range(1, 6)
        )
        deep = (
            "def g(x):\n"
            + "".join(f"{'    ' * (i + 1)}if x:\n" for i in range(4))
            + f"{'    ' * 5}pass\n"
        )
        rows = packet(
            {
                "chain.py": chain,
                "broken.py": "def (:\n",
                "deep.py": deep,
            }
        )
        self.assertEqual(
            [(r["path"], r["max_nesting"]) for r in rows["readability_outliers"]],
            [("deep.py", 4)],
        )

    def test_a_declarative_builder_is_marked_not_reported_for_nesting(self) -> None:
        swift = (
            "struct V: View {\n var body: some View {\n"
            + " if a {\n" * 4
            + " }\n" * 4
            + " }\n}\n"
        )
        dart = (
            "Widget build(BuildContext context) {\n"
            + "  if (a) {\n" * 4
            + "  }\n" * 4
            + "}\n"
        )
        long_dart = (
            "Widget build(BuildContext context) {\n" + "  var x = 1;\n" * 60 + "}\n"
        )
        jsx = (
            "function Card() {\n  return (\n    <div>\n"
            + "      <p/>\n" * 60
            + "    </div>\n  );\n}\n"
        )
        rows = packet(
            {"V.swift": swift, "w.dart": dart, "long.dart": long_dart, "Card.jsx": jsx}
        )["readability_outliers"]
        self.assertEqual(
            [
                (r["path"], r["name"], r["max_nesting"], r["declarative_builder"])
                for r in rows
            ],
            [("Card.jsx", "Card", None, True), ("long.dart", "build", None, True)],
        )

    def test_ui_imports_inside_and_outside_a_core_directory(self) -> None:
        imports = packet(
            {
                "Sources/Core/A.swift": "import SwiftUI\n",
                "app/domain/Deep/x.py": "from tkinter import ttk\nimport PyQt5.QtWidgets\n",
                "core/c.ts": "import React from 'react'\nimport d from 'react-dom'\n",
                "lib/Model/m.dart": "import 'package:flutter/material.dart';\n",
                "app/ui/V.swift": "import SwiftUI\n",
                "lib/services/s.ts": "import x from 'vue'\n",
                "core/plain.py": "import json\n",
            }
        )["layer_imports"]
        self.assertEqual(
            imports,
            [
                {"path": "Sources/Core/A.swift", "line": 1, "import": "SwiftUI"},
                {"path": "app/domain/Deep/x.py", "line": 1, "import": "tkinter"},
                {"path": "app/domain/Deep/x.py", "line": 2, "import": "PyQt5"},
                {"path": "core/c.ts", "line": 1, "import": "react"},
                {
                    "path": "lib/Model/m.dart",
                    "line": 1,
                    "import": "package:flutter/material",
                },
                {"path": "lib/services/s.ts", "line": 1, "import": "vue"},
            ],
        )

    def test_each_conditional_directive_is_counted(self) -> None:
        section = packet(
            {
                "a.c": "#if X\n#if Y\n",
                "b.rs": "#[cfg(test)]\n",
                "c.go": "//go:build linux\n",
                "d.py": "x = 1\n",
            }
        )["conditional_and_scripts"]
        self.assertEqual(
            section["directives"],
            [
                {"path": "a.c", "if": 2, "cfg": 0, "go_build": 0},
                {"path": "b.rs", "if": 0, "cfg": 1, "go_build": 0},
                {"path": "c.go", "if": 0, "cfg": 0, "go_build": 1},
            ],
        )

    def test_a_referenced_and_an_orphan_script(self) -> None:
        section = packet(
            {
                "scripts/used.sh": "echo used.sh\n",
                "scripts/orphan.sh": "echo hi\n",
                "Makefile": "all:\n\tsh scripts/used.sh\n",
                "src/a.py": "RUN = 'used.sh'\n",
                "README.md": "orphan.sh\n",
                "docs/guide.txt": "orphan.sh\n",
            }
        )["conditional_and_scripts"]
        self.assertEqual(
            section["scripts"],
            [
                {"path": "scripts/orphan.sh", "inbound": 0},
                {"path": "scripts/used.sh", "inbound": 2},
            ],
        )

    def test_a_tested_and_an_untested_module(self) -> None:
        section = packet(
            {
                "src/Widget.swift": "struct Widget {}\n",
                "src/Orphan.swift": "struct Orphan {}\n",
                "src/engine.py": "class Motor:\n    pass\n",
                "Tests/WidgetTests.swift": "let w = Widget()\nlet m = Motor()\n",
                "tests/test_other.py": "Widget = 1\n",
            }
        )["module_test_map"]
        self.assertEqual(
            section,
            {
                "mentions": {
                    "src/Orphan.swift": {"by_stem": 0, "by_type": 0},
                    "src/Widget.swift": {"by_stem": 2, "by_type": 2},
                    "src/engine.py": {"by_stem": 0, "by_type": 1},
                },
                "zero_test_mentions": ["src/Orphan.swift"],
            },
        )

    def test_verify_filename_prefixes_and_controls(self) -> None:
        for path in (
            "verify-controls.cjs",
            "verify_profiles.py",
            "nested/verify-controls.cjs",
            "nested/deeper/verify_profiles.py",
        ):
            with self.subTest(path=path):
                self.assertTrue(review_facts._is_test(path))

        for path in (
            "verify",
            "src/check-verify_controls.py",
            "src/verifier.py",
            "verify-generated/opendeck-plugin.cjs",
        ):
            with self.subTest(path=path):
                self.assertFalse(review_facts._is_test(path))

        for path in ("test_helper.py", "src/WidgetTests.swift"):
            with self.subTest(path=path):
                self.assertTrue(review_facts._is_test(path))

    def test_verify_scripts_are_tests_in_the_public_facts_packet(self) -> None:
        controls = lines(801, "const control = 'opendeck-plugin Verifier';")
        profiles = lines(801, "profile = 'opendeck-plugin Verifier'")
        plugin = lines(501, "const plugin = true;")
        verifier = lines(501, "class Verifier:", "value = 1")
        sections = packet(
            {
                "fixtures/nested/verify-controls.cjs": controls,
                "fixtures/nested/deeper/verify_profiles.py": profiles,
                "verify-generated/opendeck-plugin.cjs": plugin,
                "verify-output/verifier.py": verifier,
            }
        )

        self.assertEqual(
            [row["path"] for row in sections["file_sizes"]["tests"]],
            [
                "fixtures/nested/deeper/verify_profiles.py",
                "fixtures/nested/verify-controls.cjs",
            ],
        )
        self.assertEqual(
            [row["path"] for row in sections["file_sizes"]["production"]],
            [
                "verify-generated/opendeck-plugin.cjs",
                "verify-output/verifier.py",
            ],
        )
        mentions = sections["module_test_map"]["mentions"]
        self.assertGreater(
            mentions["verify-generated/opendeck-plugin.cjs"]["by_stem"], 0
        )
        self.assertGreater(mentions["verify-output/verifier.py"]["by_type"], 0)
        self.assertEqual(sections["module_test_map"]["zero_test_mentions"], [])

    def test_a_prior_audit_is_never_opened_or_counted(self) -> None:
        files = {
            "docs/audits/code-review-report-v1.md": "PRIORAUDITMARKER scripts/tool.sh\n",
            "docs/helper.py": "PRIORAUDITMARKER = 'tool.sh'\n",
            "scripts/tool.sh": "echo 1\n",
            "src/app.py": "x = 1\n",
        }
        with tempfile.TemporaryDirectory() as name:
            root = repository(Path(name), files)
            before = sorted(str(p) for p in root.rglob("*") if ".git" not in p.parts)
            result = subprocess.run(
                [sys.executable, str(TOOL), "--root", str(root)],
                capture_output=True,
                text=True,
                check=False,
            )
            after = sorted(str(p) for p in root.rglob("*") if ".git" not in p.parts)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            [
                m
                for m in ("PRIORAUDITMARKER", "code-review-report", "helper.py")
                if m in result.stdout
            ],
            [],
        )
        self.assertEqual(
            json.loads(result.stdout)["conditional_and_scripts"]["scripts"],
            [{"path": "scripts/tool.sh", "inbound": 0}],
        )
        self.assertEqual(before, after)

    def test_output_is_byte_identical_on_a_second_run(self) -> None:
        files = {
            "src/A.swift": lines(600),
            "scripts/x.sh": "echo\n",
            "src/Fix3.py": "x = 1\n",
        }
        with tempfile.TemporaryDirectory() as name:
            root = repository(Path(name), files)
            runs = [
                subprocess.run(
                    [sys.executable, str(TOOL), "--root", str(root)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                for _ in range(2)
            ]
        self.assertEqual([r.returncode for r in runs], [0, 0])
        self.assertEqual(runs[0].stdout, runs[1].stdout)
        self.assertEqual(set(json.loads(runs[0].stdout)), SECTIONS)

    def test_layout_is_the_census_over_the_tracked_paths(self) -> None:
        paths = [f"lib/views/{chr(97 + i)}_view.dart" for i in range(16)]
        result = packet(dict.fromkeys(paths, "x\n"))
        self.assertEqual(result["layout"], layout_census.census(paths))
        self.assertEqual(result["layout"]["flat"][0]["triggers"], ["size"])

    def test_a_repository_with_no_tracked_file_prints_every_key_empty(self) -> None:
        self.assertEqual(packet({}), EMPTY)

    def test_a_listed_but_missing_file_and_a_non_utf8_file_are_not_errors(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            root = repository(Path(name), {"gone.swift": "func f() {}\n"})
            (root / "gone.swift").unlink()
            (root / "odd.swift").write_bytes(b"\xff\xfe\nfunc g(flag: Bool) {}\n")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                status = review_facts.main(["--root", str(root)])
        self.assertEqual(status, 0)
        rows = json.loads(out.getvalue())["readability_outliers"]
        self.assertEqual([(r["path"], r["name"]) for r in rows], [("odd.swift", "g")])

    def test_a_root_outside_git_exits_nonzero_with_one_stderr_line(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            ceiling = {**os.environ, "GIT_CEILING_DIRECTORIES": str(Path(name).parent)}
            result = subprocess.run(
                [sys.executable, str(TOOL), "--root", name],
                env=ceiling,
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertEqual(len(result.stderr.splitlines()), 1)

    def test_script_mode_runs_without_repository_pythonpath(self) -> None:
        environment = os.environ.copy()
        root = ROOT.resolve()
        pythonpath = [
            value
            for value in environment.get("PYTHONPATH", "").split(os.pathsep)
            if value and Path(value).resolve() != root
        ]
        if pythonpath:
            environment["PYTHONPATH"] = os.pathsep.join(pythonpath)
        else:
            environment.pop("PYTHONPATH", None)
        with (
            tempfile.TemporaryDirectory() as name,
            tempfile.TemporaryDirectory() as cwd,
        ):
            repo = repository(Path(name), {"src/Fix7.py": "x = 1\n"})
            result = subprocess.run(
                [sys.executable, str(TOOL), "--root", str(repo)],
                cwd=cwd,
                env=environment,
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout)["naming_smells"],
            [{"path": "src/Fix7.py", "token": "Fix7"}],
        )


class ImportCycleTests(unittest.TestCase):
    def test_function_local_back_edge_and_acyclic_module(self) -> None:
        cycles = packet(
            {
                "pkg/a.py": "import b\n",
                "pkg/b.py": "def f():\n    import a\n",
                "pkg/c.py": "value = 1\n",
            }
        )["import_cycles"]
        self.assertEqual(cycles, [["pkg/a.py", "pkg/b.py"]])

    def test_dotted_first_party_path_named_like_stdlib_resolves(self) -> None:
        cycles = packet(
            {
                "platform/__init__.py": "",
                "platform/core.py": "from platform.util import helper\n",
                "platform/util.py": "def f():\n    import platform.core\n",
            }
        )["import_cycles"]
        self.assertEqual(cycles, [["platform/core.py", "platform/util.py"]])

    def test_dotted_stdlib_import_adds_no_stem_edge(self) -> None:
        cycles = packet(
            {
                "util/a.py": "import os.path\nimport xml.etree\n",
                "util/path.py": "import a\n",
                "lib/etree.py": "import util.a\n",
            }
        )["import_cycles"]
        self.assertEqual(cycles, [])

    def test_dotted_third_party_import_adds_no_stem_edge(self) -> None:
        cycles = packet(
            {
                "shop/models.py": "from django.db import models\n",
                "shop/urls.py": "from django.urls import path\nfrom . import views\n",
                "shop/views.py": "from django.urls import reverse\nfrom .models import Item\n",
                "util/a.py": "import numpy.linalg\n",
                "util/linalg.py": "import a\n",
                "svc/db.py": "from sqlalchemy.orm import Session\n",
                "app/orm.py": "import svc.db\n",
            }
        )["import_cycles"]
        self.assertEqual(cycles, [])

    def test_src_layout_dotted_import_adds_no_edge(self) -> None:
        cycles = packet(
            {
                "src/pkg/mod.py": "import pkg.other\n",
                "src/pkg/other.py": "import pkg.mod\n",
            }
        )["import_cycles"]
        self.assertEqual(cycles, [])

    def test_relative_from_import_resolves_against_its_package(self) -> None:
        cycles = packet(
            {
                "pkg/__init__.py": "",
                "pkg/a.py": "from . import b\n",
                "pkg/b.py": "from . import a\n",
            }
        )["import_cycles"]
        self.assertEqual(cycles, [["pkg/a.py", "pkg/b.py"]])

    def test_multiple_sorted_components(self) -> None:
        cycles = packet(
            {
                "pkg/a.py": "import b\n",
                "pkg/b.py": "import c\n",
                "pkg/c.py": "import a\n",
                "pkg/x.py": "import y\n",
                "pkg/y.py": "import x\n",
            }
        )["import_cycles"]
        self.assertEqual(
            cycles,
            [["pkg/a.py", "pkg/b.py", "pkg/c.py"], ["pkg/x.py", "pkg/y.py"]],
        )

    def test_long_cycle_does_not_use_python_recursion(self) -> None:
        count = 1200
        texts = {
            f"pkg/m{i:04}.py": f"import pkg.m{(i + 1) % count:04}\n"
            for i in range(count)
        }
        self.assertEqual(review_facts._import_cycles(texts), [sorted(texts)])

    def test_javascript_extensionless_relative_cycle(self) -> None:
        cycles = packet({"src/a.js": 'import "./b";\n', "src/b.js": 'import "./a";\n'})[
            "import_cycles"
        ]
        self.assertEqual(cycles, [["src/a.js", "src/b.js"]])

    def test_javascript_index_and_parent_relative_paths_resolve(self) -> None:
        cycles = packet(
            {
                "src/a.ts": 'import "./b";\n',
                "src/b/index.ts": 'export "../a";\n',
            }
        )["import_cycles"]
        self.assertEqual(cycles, [["src/a.ts", "src/b/index.ts"]])

    def test_dart_go_and_rust_path_imports(self) -> None:
        cycles = packet(
            {
                "dart/a.dart": "import './b.dart';\n",
                "dart/b.dart": "export './a.dart';\n",
                "go/a.go": 'package a\nimport "./b"\n',
                "go/b.go": 'package b\nimport "./a"\n',
                "rust/a.rs": '#[path = "b.rs"] mod b;\n',
                "rust/b.rs": '#[path = "a.rs"] mod a;\n',
            }
        )["import_cycles"]
        self.assertEqual(
            cycles,
            [
                ["dart/a.dart", "dart/b.dart"],
                ["go/a.go", "go/b.go"],
                ["rust/a.rs", "rust/b.rs"],
            ],
        )

    def test_grouped_go_imports(self) -> None:
        cycles = packet(
            {
                "go/a.go": 'package a\nimport (\n "fmt"\n "./b"\n)\n',
                "go/b.go": 'package b\nimport (\n "./a"\n)\n',
            }
        )["import_cycles"]
        self.assertEqual(cycles, [["go/a.go", "go/b.go"]])

    def test_rust_mod_declaration_resolves_module_file(self) -> None:
        cycles = packet(
            {
                "rust/main.rs": "mod a;\n",
                "rust/a.rs": '#[path = "main.rs"] mod back;\n',
            }
        )["import_cycles"]
        self.assertEqual(cycles, [["rust/a.rs", "rust/main.rs"]])

    def test_external_ambiguous_and_invalid_imports_add_no_edges(self) -> None:
        cycles = packet(
            {
                "app/a.py": "import requests\nimport missing\nimport common\nimport json\n",
                "json.py": "import app.a\n",
                "one/common.py": "import app.a\n",
                "two/common.py": "import app.a\n",
                "app/bad.py": "def (:\n",
                "solo/self.py": "import self\n",
                "web/a.js": "import React from 'react';\nimport './missing';\n",
                "web/React.js": "import './a';\n",
                "swift/A.swift": "import B\n",
                "swift/B.swift": "import A\n",
            }
        )["import_cycles"]
        self.assertEqual(cycles, [])

    def test_packet_bytes_are_repeatable(self) -> None:
        files = {"pkg/a.py": "import b\n", "pkg/b.py": "import a\n"}
        with tempfile.TemporaryDirectory() as name:
            root = repository(Path(name), files)
            runs = [
                subprocess.run(
                    [sys.executable, str(TOOL), "--root", str(root)],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                for _ in range(2)
            ]
        self.assertEqual(runs[0].stdout, runs[1].stdout)


class OutlierCapAndPluralLayerTests(unittest.TestCase):
    def test_outliers_are_capped_worst_first_with_full_total(self) -> None:
        files = {
            f"src/{index:02}.py": "def f(a, b, c, d, e, f):\n"
            + "    pass\n" * (index + 1)
            for index in range(51)
        }

        result = packet(files)
        rows = result["readability_outliers"]

        self.assertEqual(len(rows), 50)
        self.assertEqual(result["readability_outliers_total"], 51)
        self.assertEqual(
            [(row["path"], row["lines"]) for row in rows[:2]],
            [("src/50.py", 52), ("src/49.py", 51)],
        )
        self.assertEqual(rows[-1]["path"], "src/01.py")

    def test_tied_outliers_sort_by_path_then_line(self) -> None:
        files = {
            "zeta.py": "def z(a, b, c, d, e, f):\n    pass\n",
            "alpha.py": (
                "def first(a, b, c, d, e, f):\n    pass\n\n"
                "def second(a, b, c, d, e, f):\n    pass\n"
            ),
        }

        rows = packet(files)["readability_outliers"]

        self.assertEqual(
            [(row["path"], row["line"]) for row in rows],
            [("alpha.py", 1), ("alpha.py", 4), ("zeta.py", 1)],
        )

    def test_models_and_domains_are_layer_import_directories(self) -> None:
        imports = packet(
            {
                "models/item.py": "from tkinter import ttk\n",
                "domains/item.ts": "import React from 'react'\n",
            }
        )["layer_imports"]

        self.assertEqual(
            [(row["path"], row["import"]) for row in imports],
            [("domains/item.ts", "react"), ("models/item.py", "tkinter")],
        )


class PerfHotspotsTests(unittest.TestCase):
    SUFFIXES = ("py", "js", "ts", "swift", "dart", "go", "rs")
    POSITIVE = {
        "io": {
            "py": "def collect(items):\n    for item in items:\n        subprocess.run(item)\n",
            "js": "async function collect(items) {\n  for (const item of items) {\n    await fetch(item);\n  }\n}\n",
            "ts": "async function collect(items: string[]) {\n  for (const item of items) {\n    await fetch(item);\n  }\n}\n",
            "swift": "func collect(items: [String]) {\n  for item in items {\n    _ = try String(contentsOf: url)\n  }\n}\n",
            "dart": "void collect(List<String> items) {\n  for (final item in items) {\n    File(item).readAsString();\n  }\n}\n",
            "go": "func collect(items []string) {\n  for _, item := range items {\n    os.ReadFile(item)\n  }\n}\n",
            "rs": "fn collect(items: Vec<String>) {\n  for item in items {\n    std::fs::read_to_string(item);\n  }\n}\n",
        },
        "io-control": {
            "py": "def collect(path, items):\n    json.loads(open(path).read())\n    for item in items:\n        keep(item)\n",
            "js": "async function collect(url, items) {\n  const response = await fetch(url);\n  for (const item of items) { keep(item); }\n}\n",
            "ts": "function collect(path: string, items: string[]) {\n  fs.readFileSync(path);\n  for (const item of items) { keep(item); }\n}\n",
            "swift": "func collect(path: String, items: [String]) throws {\n  _ = try String(contentsOf: url)\n  for item in items { keep(item) }\n}\n",
            "dart": "void collect(String path, List<String> items) {\n  File(path).readAsString();\n  for (final item in items) { keep(item); }\n}\n",
            "go": "func collect(path string, items []string) {\n  os.ReadFile(path)\n  for _, item := range items { keep(item) }\n}\n",
            "rs": "fn collect(path: String, items: Vec<String>) {\n  std::fs::read_to_string(path);\n  for item in items { keep(item); }\n}\n",
        },
        "nested": {
            "py": "def collect(left, right):\n    for item in left:\n        for other in right:\n            keep(item, other)\n",
            "js": "function collect(left, right) {\n  for (const item of left) {\n    for (const other of right) { keep(item, other); }\n  }\n}\n",
            "ts": "function collect(left: number[], right: number[]) {\n  for (const item of left) {\n    for (const other of right) { keep(item, other); }\n  }\n}\n",
            "swift": "func collect(left: [Int], right: [Int]) {\n  for item in left {\n    for other in right { keep(item, other) }\n  }\n}\n",
            "dart": "void collect(List<int> left, List<int> right) {\n  for (final item in left) {\n    for (final other in right) { keep(item, other); }\n  }\n}\n",
            "go": "func collect(left []int, right []int) {\n  for _, item := range left {\n    for _, other := range right { keep(item, other) }\n  }\n}\n",
            "rs": "fn collect(left: Vec<i32>, right: Vec<i32>) {\n  for item in left {\n    for other in right { keep(item, other); }\n  }\n}\n",
        },
        "nested-control": {
            "py": "def collect(left, right):\n    for item in left:\n        keep(item)\n    for other in right:\n        keep(other)\n",
            "js": "function collect(left, right) {\n  for (const item of left) { keep(item); }\n  for (const other of right) { keep(other); }\n}\n",
            "ts": "function collect(left: number[], right: number[]) {\n  for (const item of left) { keep(item); }\n  for (const other of right) { keep(other); }\n}\n",
            "swift": "func collect(left: [Int], right: [Int]) {\n  for item in left { keep(item) }\n  for other in right { keep(other) }\n}\n",
            "dart": "void collect(List<int> left, List<int> right) {\n  for (final item in left) { keep(item); }\n  for (final other in right) { keep(other); }\n}\n",
            "go": "func collect(left []int, right []int) {\n  for _, item := range left { keep(item) }\n  for _, other := range right { keep(other) }\n}\n",
            "rs": "fn collect(left: Vec<i32>, right: Vec<i32>) {\n  for item in left { keep(item); }\n  for other in right { keep(other); }\n}\n",
        },
        "serial": {
            "py": "def collect(items):\n    for item in items:\n        subprocess.run(item)\n",
            "js": "async function collect(items) {\n  for (const item of items) { await fetch(item); }\n}\n",
            "ts": "async function collect(items: string[]) {\n  for (const item of items) { await fetch(item); }\n}\n",
            "swift": "func collect(items: [URL]) async {\n  for item in items { await URLSession.shared.data(from: item) }\n}\n",
            "dart": "Future<void> collect(List<Uri> items) async {\n  for (final item in items) { await http.get(item); }\n}\n",
            "go": "func collect(items []string) {\n  for _, item := range items { exec.Command(item).Run() }\n}\n",
            "rs": "async fn collect(items: Vec<String>) {\n  for item in items { fetch_one(item).await; }\n}\n",
        },
        "serial-control": {
            "py": "def collect(items):\n    for item in items:\n        subprocess.check_call(item)\n    ThreadPoolExecutor()\n",
            "js": "function collect(items) {\n  for (const item of items) { fetch(item); }\n  Promise.all([]);\n}\n",
            "ts": "function collect(items: string[]) {\n  for (const item of items) { fetch(item); }\n  Promise.allSettled([]);\n}\n",
            "swift": "func collect(items: [URL]) async {\n  async let task = load(1)\n  for item in items { await URLSession.shared.data(from: item) }\n}\n",
            "dart": "Future<void> collect(List<Uri> items) async {\n  Future.wait([]);\n  for (final item in items) { await http.get(item); }\n}\n",
            "go": "func collect(items []string) {\n  var group sync.WaitGroup\n  for _, item := range items { exec.Command(item).Run() }\n}\n",
            "rs": "async fn collect(items: Vec<String>) {\n  join_all([])\n  for item in items { fetch_one(item).await; }\n}\n",
        },
        "wrapper": {
            "py": "def forward(value):\n    return inner(value)\n",
            "js": "function forward(value) { return inner(value); }\n",
            "ts": "function forward(value: number): number { return inner(value); }\n",
            "swift": "func forward(_ value: Int) -> Int { return inner(value) }\n",
            "dart": "int forward(int value) => inner(value);\n",
            "go": "func forward(value int) int { return inner(value) }\n",
            "rs": "fn forward(value: i32) -> i32 { inner(value) }\n",
        },
        "wrapper-control": {
            "py": "def twice(value):\n    return inner(value)\ndef transform(value):\n    return inner(value + 1)\ndef use():\n    return twice(1) + twice(2) + transform(3)\n",
            "js": "function twice(value) { return inner(value); }\nfunction transform(value) { return inner(value + 1); }\nfunction use() { return twice(1) + twice(2) + transform(3); }\n",
            "ts": "function twice(value: number): number { return inner(value); }\nfunction transform(value: number): number { return inner(value + 1); }\nfunction use(): number { return twice(1) + twice(2) + transform(3); }\n",
            "swift": "func twice(_ value: Int) -> Int { return inner(value) }\nfunc transform(_ value: Int) -> Int { return inner(value + 1) }\nfunc use() -> Int { return twice(1) + twice(2) + transform(3) }\n",
            "dart": "int twice(int value) => inner(value);\nint transform(int value) => inner(value + 1);\nint use() => twice(1) + twice(2) + transform(3);\n",
            "go": "func twice(value int) int { return inner(value) }\nfunc transform(value int) int { return inner(value + 1) }\nfunc use() int { return twice(1) + twice(2) + transform(3) }\n",
            "rs": "fn twice(value: i32) -> i32 { inner(value) }\nfn transform(value: i32) -> i32 { inner(value + 1) }\nfn use() -> i32 { twice(1) + twice(2) + transform(3) }\n",
        },
    }

    def sources(self, group: str) -> dict[str, str]:
        return {
            f"{group}/{suffix}.{suffix}": self.POSITIVE[group][suffix]
            for suffix in self.SUFFIXES
        }

    def controls(self, group: str) -> dict[str, str]:
        return {
            f"{group}/{suffix}.{suffix}": self.POSITIVE[group][suffix]
            for suffix in self.SUFFIXES
        }

    def test_loop_io_markers_and_outside_loop_controls_cover_every_language(
        self,
    ) -> None:
        source = self.sources("io") | self.controls("io-control")
        result = review_perf_facts.perf_hotspots(source)
        markers = {
            "py": ["subprocess.run"],
            "js": ["await", "fetch("],
            "ts": ["await", "fetch("],
            "swift": ["String(contentsOf"],
            "dart": ["readAsString"],
            "go": ["os.ReadFile("],
            "rs": ["fs::read_to_string("],
        }
        expected = [
            {
                "path": f"io/{suffix}.{suffix}",
                "line": 3,
                "loop_line": 2,
                "call": marker,
            }
            for suffix in self.SUFFIXES
            for marker in sorted(markers[suffix])
        ]
        self.assertEqual(
            result["loop_io"],
            sorted(expected, key=lambda row: (row["path"], row["line"], row["call"])),
        )

    def test_nested_loop_depth_and_sequential_controls_cover_every_language(
        self,
    ) -> None:
        source = self.sources("nested") | self.controls("nested-control")
        result = review_perf_facts.perf_hotspots(source)
        expected = [
            {
                "path": f"nested/{suffix}.{suffix}",
                "line": 2,
                "function": "collect",
                "depth": 2,
            }
            for suffix in sorted(self.SUFFIXES)
        ]
        self.assertEqual(result["nested_loops"], expected)
        self.assertEqual(result["nested_loops_total"], 7)

    def test_serial_external_loops_and_concurrency_controls_cover_every_language(
        self,
    ) -> None:
        source = self.sources("serial") | self.controls("serial-control")
        result = review_perf_facts.perf_hotspots(source)
        calls = {
            "py": ["subprocess.run"],
            "js": ["await", "fetch("],
            "ts": ["await", "fetch("],
            "swift": ["URLSession", "await"],
            "dart": ["await", "http.get("],
            "go": ["exec.Command("],
            "rs": [".await"],
        }
        expected = [
            {
                "path": f"serial/{suffix}.{suffix}",
                "line": 2,
                "function": "collect",
                "calls": sorted(calls[suffix]),
            }
            for suffix in sorted(self.SUFFIXES)
        ]
        self.assertEqual(result["serial_external_loops"], expected)

    def test_forwarders_and_transform_controls_cover_every_language(self) -> None:
        source = self.sources("wrapper") | self.controls("wrapper-control")
        result = review_perf_facts.perf_hotspots(source)
        expected = [
            {
                "path": f"wrapper/{suffix}.{suffix}",
                "line": 1,
                "name": "forward",
                "target": "inner",
                "call_sites": 0,
            }
            for suffix in sorted(self.SUFFIXES)
        ]
        self.assertEqual(result["wrappers"], expected)
        self.assertEqual(result["wrappers_total"], 7)

    def test_empty_source_returns_exact_packet_shape(self) -> None:
        self.assertEqual(
            review_perf_facts.perf_hotspots({}),
            {
                "loop_io": [],
                "nested_loops": [],
                "nested_loops_total": 0,
                "serial_external_loops": [],
                "wrappers": [],
                "wrappers_total": 0,
            },
        )

    def test_python_comprehensions_iterables_and_passed_calls_are_not_loop_io(
        self,
    ) -> None:
        result = review_perf_facts.perf_hotspots(
            {
                "comprehension.py": (
                    "items = [json.loads(value) for value in values]\n"
                    "nested = [value for left in values for value in left]\n"
                    "for item in json.loads(source):\n    pool.submit(subprocess.run, item)\n"
                    "while json.loads(next_value()):\n    keep()\n"
                )
            }
        )
        self.assertEqual(
            result["loop_io"],
            [
                {
                    "path": "comprehension.py",
                    "line": 5,
                    "loop_line": 5,
                    "call": "json.loads",
                }
            ],
        )
        self.assertEqual(result["nested_loops"], [])
        self.assertEqual(result["serial_external_loops"], [])

    def test_python_for_else_loops_start_a_separate_nesting_count(self) -> None:
        result = review_perf_facts.perf_hotspots(
            {
                "for-else.py": (
                    "def collect(items, others, more):\n"
                    "    for item in items:\n"
                    "        keep(item)\n"
                    "    else:\n"
                    "        for other in others:\n"
                    "            for value in more:\n"
                    "                keep(other, value)\n"
                )
            }
        )
        self.assertEqual(
            result["nested_loops"],
            [{"path": "for-else.py", "line": 5, "function": "collect", "depth": 2}],
        )

    def test_qualified_python_concurrency_primitives_cover_the_enclosing_scope(
        self,
    ) -> None:
        result = review_perf_facts.perf_hotspots(
            {
                "qualified.py": (
                    "async def grouped(urls):\n"
                    "    async with asyncio.TaskGroup() as group:\n"
                    "        for url in urls:\n"
                    "            await fetch(url)\n"
                    "def threaded(commands):\n"
                    "    with concurrent.futures.ThreadPoolExecutor() as pool:\n"
                    "        for command in commands:\n"
                    "            subprocess.run(command)\n"
                    "async def imported(urls):\n"
                    "    async with TaskGroup() as group:\n"
                    "        for url in urls:\n"
                    "            await fetch(url)\n"
                )
            }
        )
        self.assertEqual(result["serial_external_loops"], [])

    def test_braced_method_owners_and_dart_else_if_scopes_are_correct(self) -> None:
        result = review_perf_facts.perf_hotspots(
            {
                "owners.go": (
                    "func (s *S) h(cmds []string) {\n"
                    "  for _, c := range cmds {\n"
                    "    for _, d := range cmds {\n"
                    "      exec.Command(c, d).Run()\n"
                    "    }\n"
                    "  }\n"
                    "}\n"
                    "func other() { go run() }\n"
                    "func g(cmds []string) {\n"
                    "  ergo := 1\n"
                    "  for _, c := range cmds { exec.Command(c).Run() }\n"
                    "}\n"
                ),
                "owners.js": (
                    "class Worker {\n"
                    "  async collect(urls) {\n"
                    "    for (const url of urls) { await fetch(url); }\n"
                    "  }\n"
                    "  static unrelated() { Promise.all([]); }\n"
                    "}\n"
                ),
                "owners.dart": (
                    "Future<void> batched(List<Uri> urls) async {\n"
                    "  if (urls.isEmpty) { keep(); } else if (urls.isNotEmpty) {\n"
                    "    for (final url in urls) { await http.get(url); }\n"
                    "  }\n"
                    "  await Future.wait([]);\n"
                    "}\n"
                    "Future<void> serial(List<Uri> urls) async {\n"
                    "  if (urls.isEmpty) { keep(); } else if (urls.isNotEmpty) {\n"
                    "    for (final url in urls) { await http.get(url); }\n"
                    "  }\n"
                    "}\n"
                ),
            }
        )
        self.assertEqual(
            result["nested_loops"],
            [{"path": "owners.go", "line": 2, "function": "h", "depth": 2}],
        )
        self.assertEqual(
            result["serial_external_loops"],
            [
                {
                    "path": "owners.dart",
                    "line": 9,
                    "function": "serial",
                    "calls": ["await", "http.get("],
                },
                {
                    "path": "owners.go",
                    "line": 2,
                    "function": "h",
                    "calls": ["exec.Command("],
                },
                {
                    "path": "owners.go",
                    "line": 3,
                    "function": "h",
                    "calls": ["exec.Command("],
                },
                {
                    "path": "owners.go",
                    "line": 11,
                    "function": "g",
                    "calls": ["exec.Command("],
                },
                {
                    "path": "owners.js",
                    "line": 3,
                    "function": "collect",
                    "calls": ["await", "fetch("],
                },
            ],
        )

    def test_lexical_markers_do_not_match_identifier_substrings(self) -> None:
        result = review_perf_facts.perf_hotspots(
            {
                "markers.js": (
                    "async function count(values) {\n"
                    "  for (const value of values) { awaitingCount += 1; }\n"
                    "}\n"
                ),
                "markers.go": (
                    "func count(commands []string) {\n"
                    "  ergo := 1\n"
                    "  for _, command := range commands {\n"
                    "    exec.Command(command).Run()\n"
                    "  }\n"
                    "}\n"
                ),
            }
        )
        self.assertEqual(
            result["loop_io"],
            [
                {
                    "path": "markers.go",
                    "line": 4,
                    "loop_line": 3,
                    "call": "exec.Command(",
                }
            ],
        )
        self.assertEqual(
            result["serial_external_loops"],
            [
                {
                    "path": "markers.go",
                    "line": 3,
                    "function": "count",
                    "calls": ["exec.Command("],
                }
            ],
        )

    def test_swift_argument_labels_forward_unchanged_parameters(self) -> None:
        result = review_perf_facts.perf_hotspots(
            {
                "labelled.swift": (
                    "func fwd(value: Int) -> Int { return inner(value: value) }\n"
                    "func use() -> Int { return fwd(value: 1) }\n"
                )
            }
        )
        self.assertEqual(
            result["wrappers"],
            [
                {
                    "path": "labelled.swift",
                    "line": 1,
                    "name": "fwd",
                    "target": "inner",
                    "call_sites": 1,
                }
            ],
        )

    def test_suffix_matching_is_case_insensitive(self) -> None:
        result = review_perf_facts.perf_hotspots(
            {
                "upper.PY": "def collect(items):\n    for item in items:\n        open(item)\n"
            }
        )
        self.assertEqual(
            result["loop_io"],
            [{"path": "upper.PY", "line": 3, "loop_line": 2, "call": "open"}],
        )

    def test_nested_python_scopes_do_not_leak_into_the_parent_loop(self) -> None:
        result = review_perf_facts.perf_hotspots(
            {
                "scopes.py": (
                    "def outer(items):\n"
                    "    for item in items:\n"
                    "        def inner(values):\n"
                    "            for left in values:\n"
                    "                for right in values:\n"
                    "                    keep(left, right)\n"
                    "        callback = lambda: open(item).read()\n"
                    "        class Nested:\n"
                    "            value = open('outside')\n"
                )
            }
        )
        self.assertEqual(result["loop_io"], [])
        self.assertEqual(
            result["nested_loops"],
            [{"path": "scopes.py", "line": 4, "function": "inner", "depth": 2}],
        )

    def test_invalid_python_is_skipped(self) -> None:
        self.assertEqual(
            review_perf_facts.perf_hotspots(
                {
                    "broken.py": "def broken(:\n    for item in items:\n        open(item)\n"
                }
            ),
            {
                "loop_io": [],
                "nested_loops": [],
                "nested_loops_total": 0,
                "serial_external_loops": [],
                "wrappers": [],
                "wrappers_total": 0,
            },
        )

    def test_brace_less_do_repeat_and_callback_bodies_are_not_loops(self) -> None:
        result = review_perf_facts.perf_hotspots(
            {
                "callback.js": (
                    "async function work(items) {\n"
                    "  items.forEach(async item => { await fetch(item); });\n"
                    "  for (const item of items) keep(item);\n"
                    "  do { await fetch('once'); } while (ready);\n"
                    "}\n"
                ),
                "callback.dart": (
                    "void work(List<int> items) {\n"
                    "  items.map((item) { readAsString(); return item; });\n"
                    "  for (final item in items) keep(item);\n"
                    "}\n"
                ),
                "callback.swift": (
                    "func work(items: [Int]) {\n  repeat { fetch() } while ready\n}\n"
                ),
            }
        )
        self.assertEqual(result["loop_io"], [])
        self.assertEqual(result["nested_loops"], [])
        self.assertEqual(result["serial_external_loops"], [])

    def test_brace_less_loops_cannot_claim_following_if_blocks(self) -> None:
        result = review_perf_facts.perf_hotspots(
            {
                "braceless.js": (
                    "async function forWork(items, enabled, url) {\n"
                    "  for (const item of items) keep(item);\n"
                    "  if (enabled) { await fetch(url); }\n"
                    "}\n"
                    "async function whileWork(items, enabled, url) {\n"
                    "  while (items.length) items.pop();\n"
                    "  if (enabled) { await fetch(url); }\n"
                    "}\n"
                ),
                "braceless.dart": (
                    "Future<void> work(List<Uri> items, bool enabled, Uri url) { "
                    "for(final item in items) keep(item); "
                    "if (enabled) { await http.get(url); } }\n"
                ),
            }
        )
        self.assertEqual(result["loop_io"], [])
        self.assertEqual(result["nested_loops"], [])
        self.assertEqual(result["serial_external_loops"], [])

    def test_braced_for_await_and_compact_dart_loops_are_detected(self) -> None:
        result = review_perf_facts.perf_hotspots(
            {
                "async.js": (
                    "async function collect(stream) {\n"
                    "  for await (const item of stream) { await fetch(item); }\n"
                    "}\n"
                ),
                "compact.dart": (
                    "void collect(List<String> items) {\n"
                    "  for(final item in items) { File(item).readAsString(); }\n"
                    "}\n"
                ),
            }
        )
        self.assertEqual(
            result["loop_io"],
            [
                {
                    "path": "async.js",
                    "line": 2,
                    "loop_line": 2,
                    "call": "await",
                },
                {
                    "path": "async.js",
                    "line": 2,
                    "loop_line": 2,
                    "call": "fetch(",
                },
                {
                    "path": "compact.dart",
                    "line": 2,
                    "loop_line": 2,
                    "call": "readAsString",
                },
            ],
        )
        self.assertEqual(
            result["serial_external_loops"],
            [
                {
                    "path": "async.js",
                    "line": 2,
                    "function": "collect",
                    "calls": ["await", "fetch("],
                }
            ],
        )

    def test_generic_and_async_functions_own_loop_scopes(self) -> None:
        result = review_perf_facts.perf_hotspots(
            {
                "generic.js": (
                    "const genericJs = async (items) => {\n"
                    "  for (const item of items) { await fetch(item); }\n"
                    "};\n"
                    "function poolJs() { Promise.all([]); }\n"
                ),
                "generic.ts": (
                    "async function genericTs<T>(items: T[]) {\n"
                    "  for (const item of items) { await fetch(item); }\n"
                    "}\n"
                    "function poolTs() { Promise.allSettled([]); }\n"
                ),
                "generic.swift": (
                    "func genericSwift<T>(items: [T]) async {\n"
                    "  for item in items { await URLSession.shared.data(from: item) }\n"
                    "}\n"
                    "func poolSwift() { withTaskGroup(of: Void.self) { _ in } }\n"
                ),
                "generic.go": (
                    "func genericGo[T any](items []string) {\n"
                    "  for _, item := range items { exec.Command(item).Run() }\n"
                    "}\n"
                    "func poolGo() { go run() }\n"
                ),
                "generic.rs": (
                    "async fn genericRs<T: Into<String>>(items: Vec<T>) {\n"
                    "  for item in items {\n"
                    "    for other in items { fetch_one(item, other).await; }\n"
                    "  }\n"
                    "}\n"
                    "fn poolRs() { join_all([]); }\n"
                ),
            }
        )
        self.assertEqual(
            result["nested_loops"],
            [
                {
                    "path": "generic.rs",
                    "line": 2,
                    "function": "genericRs",
                    "depth": 2,
                }
            ],
        )
        self.assertEqual(
            result["serial_external_loops"],
            [
                {
                    "path": "generic.go",
                    "line": 2,
                    "function": "genericGo",
                    "calls": ["exec.Command("],
                },
                {
                    "path": "generic.js",
                    "line": 2,
                    "function": "genericJs",
                    "calls": ["await", "fetch("],
                },
                {
                    "path": "generic.rs",
                    "line": 2,
                    "function": "genericRs",
                    "calls": [".await"],
                },
                {
                    "path": "generic.rs",
                    "line": 3,
                    "function": "genericRs",
                    "calls": [".await"],
                },
                {
                    "path": "generic.swift",
                    "line": 2,
                    "function": "genericSwift",
                    "calls": ["URLSession", "await"],
                },
                {
                    "path": "generic.ts",
                    "line": 2,
                    "function": "genericTs",
                    "calls": ["await", "fetch("],
                },
            ],
        )

    def test_dart_await_for_and_catch_share_the_enclosing_scope(self) -> None:
        result = review_perf_facts.perf_hotspots(
            {
                "dart-scopes.dart": (
                    "Future<void> collect(Stream<int> source, List<int> items) async {\n"
                    "  try {\n"
                    "    await for (final item in source) {\n"
                    "      for(final next in items) { await http.get(item); }\n"
                    "    }\n"
                    "  } on Exception catch (error) {\n"
                    "    for(final item in items) { await http.get(item); }\n"
                    "  }\n"
                    "  await Future.wait([]);\n"
                    "}\n"
                )
            }
        )
        self.assertEqual(
            result["nested_loops"],
            [
                {
                    "path": "dart-scopes.dart",
                    "line": 3,
                    "function": "collect",
                    "depth": 2,
                }
            ],
        )
        self.assertEqual(result["serial_external_loops"], [])

    def test_anonymous_callbacks_do_not_name_enclosing_loop_scopes(self) -> None:
        result = review_perf_facts.perf_hotspots(
            {
                "callbacks.js": (
                    "items.forEach(function (value) {\n"
                    "  for (const item of items) {\n"
                    "    for (const other of items) { keep(item, other); }\n"
                    "  }\n"
                    "});\n"
                    "describe('sample', async function () {\n"
                    "  for (const value of items) { await fetch(value); }\n"
                    "});\n"
                )
            }
        )
        self.assertEqual(
            result["nested_loops"],
            [
                {
                    "path": "callbacks.js",
                    "line": 2,
                    "function": "<module>",
                    "depth": 2,
                }
            ],
        )
        self.assertEqual(
            result["serial_external_loops"],
            [
                {
                    "path": "callbacks.js",
                    "line": 7,
                    "function": "<module>",
                    "calls": ["await", "fetch("],
                }
            ],
        )

    def test_python_and_rust_method_forwarders_drop_the_receiver(self) -> None:
        result = review_perf_facts.perf_hotspots(
            {
                "methods.py": (
                    "class Worker:\n"
                    "    def forward(self, value):\n"
                    "        return self._send(value)\n"
                    "def exists(path):\n"
                    "    return os.path.exists(path)\n"
                ),
                "methods.rs": (
                    "impl Worker {\n"
                    "    fn forward(&self, value: i32) -> i32 { self.send(value) }\n"
                    "}\n"
                ),
            }
        )
        self.assertEqual(
            result["wrappers"],
            [
                {
                    "path": "methods.py",
                    "line": 2,
                    "name": "forward",
                    "target": "_send",
                    "call_sites": 0,
                },
                {
                    "path": "methods.py",
                    "line": 4,
                    "name": "exists",
                    "target": "exists",
                    "call_sites": 0,
                },
                {
                    "path": "methods.rs",
                    "line": 2,
                    "name": "forward",
                    "target": "send",
                    "call_sites": 0,
                },
            ],
        )

    def test_keyword_led_blocks_preserve_nested_loop_owners(self) -> None:
        cases = {
            "condition.go": (
                "func collect(items []int) {\n"
                "  for _, item := range items {\n"
                "    if valid(item) { for _, other := range items { keep(other) } }\n"
                "  }\n}"
            ),
            "condition.rs": (
                "fn collect(items: Vec<i32>) {\n"
                "  for item in items {\n"
                "    if is_ok(item) { for other in items { keep(other); } }\n"
                "  }\n}"
            ),
            "condition.swift": (
                "func collect(items: [Int]) {\n"
                "  for item in items {\n"
                "    if isValid(item) { for other in items { keep(other) } }\n"
                "  }\n}"
            ),
            "while-let.rs": (
                "fn collect(stack: Vec<Vec<i32>>) {\n"
                "  while let Some(items) = stack.pop() {\n"
                "    for item in items { keep(item); }\n"
                "  }\n}"
            ),
            "match-arm.rs": (
                "fn collect(items: Vec<i32>) {\n"
                "  for item in items {\n"
                "    match item { Ok(value) => { for other in value { keep(other); } } }\n"
                "  }\n}"
            ),
            "stride.swift": (
                "func collect(limit: Int) {\n"
                "  for item in stride(from: 0, to: limit, by: 1) {\n"
                "    for other in 0..<limit { keep(other) }\n"
                "  }\n}"
            ),
            "goroutine.go": (
                "func collect(items []int) {\n"
                "  for _, item := range items {\n"
                "    go func() { for _, other := range items { keep(other) } }()\n"
                "  }\n}"
            ),
        }
        for path, source in cases.items():
            with self.subTest(path=path):
                self.assertEqual(
                    review_perf_facts.perf_hotspots({path: source})["nested_loops"],
                    [{"path": path, "line": 2, "function": "collect", "depth": 2}],
                )

    def test_keyword_led_blocks_share_enclosing_concurrency_primitives(self) -> None:
        cases = {
            "task-group.swift": (
                "func collect(urls: [URL]) async {\n"
                "  await withTaskGroup(of: Void.self) { group in\n"
                "    for url in urls { group.addTask { await load(url) } }\n"
                "  }\n}"
            ),
            "if-let.rs": (
                "async fn collect(urls: Option<Vec<URL>>) {\n"
                "  if let Some(list) = urls {\n"
                "    for url in list { fetch_one(url).await; }\n"
                "  }\n  join_all([]).await;\n}"
            ),
            "ready.go": (
                "func collect(cmds []string) {\n"
                "  if ready(cmds) {\n"
                "    for _, cmd := range cmds { exec.Command(cmd).Run() }\n"
                "  }\n  var group sync.WaitGroup\n}"
            ),
        }
        for path, source in cases.items():
            with self.subTest(path=path):
                result = review_perf_facts.perf_hotspots({path: source})
                self.assertEqual(result["serial_external_loops"], [])
                self.assertEqual({row["line"] for row in result["loop_io"]}, {3})
        for path, primitive in [
            ("if-let.rs", "join_all([]).await;"),
            ("ready.go", "var group sync.WaitGroup"),
        ]:
            with self.subTest(path=path):
                calls = [".await"] if path.endswith(".rs") else ["exec.Command("]
                self.assertEqual(
                    review_perf_facts.perf_hotspots(
                        {path: cases[path].replace(primitive, "")}
                    )["serial_external_loops"],
                    [{"path": path, "line": 3, "function": "collect", "calls": calls}],
                )

    def test_wrappers_count_receiver_and_module_qualified_calls(self) -> None:
        cases = {
            "receiver.py": (
                "class Worker:\n"
                "    def forward(self, value):\n"
                "        return self.send(value)\n",
                "self.forward",
            ),
            "receiver.js": (
                "class Worker { forward(value) { return this.send(value); } }",
                "this.forward",
            ),
            "module.py": (
                "def forward(value):\n    return inner(value)\n",
                "helpers.forward",
            ),
            "receiver.go": (
                "func (s *S) forward(value int) int { return inner(value) }",
                "s.forward",
            ),
            "namespace.rs": (
                "fn forward(value: i32) -> i32 { inner(value) }",
                "Worker::forward",
            ),
            "same-name.py": (
                "def forward(value):\n    return helpers.forward(value)\n",
                "worker.forward",
            ),
        }
        for path, (source, called) in cases.items():
            caller = f"caller.{path.rsplit('.', 1)[-1]}"
            with self.subTest(path=path):
                one = review_perf_facts.perf_hotspots(
                    {path: source, caller: f"{called}(1)"}
                )
                self.assertEqual([row["call_sites"] for row in one["wrappers"]], [1])
                self.assertEqual(
                    review_perf_facts.perf_hotspots(
                        {path: source, caller: f"{called}(1) + {called}(2)"}
                    )["wrappers"],
                    [],
                )

    def test_conditional_calls_are_not_forwarder_definitions(self) -> None:
        self.assertEqual(
            review_perf_facts.perf_hotspots(
                {
                    "guard.go": (
                        "func valid(item int) bool { return check(item) }\n"
                        "func collect(first int, second int) {\n"
                        "  if valid(first) { use(first) }\n"
                        "  if valid(second) { use(second) }\n"
                        "}"
                    )
                }
            )["wrappers"],
            [],
        )

    def test_typed_arrow_and_function_expression_own_their_loop_scopes(self) -> None:
        for declaration in (
            "const collect = async (urls: string[]): Promise<void> => {",
            "const collect = async function (urls) {",
        ):
            with self.subTest(declaration=declaration):
                result = review_perf_facts.perf_hotspots(
                    {
                        "assigned.ts": (
                            declaration + "\n"
                            "  for (const url of urls) { await fetch(url); }\n"
                            "};\n"
                            "async function other() { await Promise.all([]); }"
                        )
                    }
                )
                self.assertEqual(
                    result["serial_external_loops"],
                    [
                        {
                            "path": "assigned.ts",
                            "line": 2,
                            "function": "collect",
                            "calls": ["await", "fetch("],
                        }
                    ],
                )

    def test_nested_closure_uses_outer_block_for_concurrency(self) -> None:
        source = (
            "async function outer(urls) {\n"
            "  const run = async () => {\n"
            "    for (const url of urls) {\n"
            "      for (const other of urls) { await fetch(url); }\n"
            "    }\n"
            "  };\n"
            "  await Promise.all([run(), run()]);\n"
            "}"
        )
        result = review_perf_facts.perf_hotspots({"closure.js": source})
        self.assertEqual(
            result["nested_loops"],
            [{"path": "closure.js", "line": 3, "function": "run", "depth": 2}],
        )
        self.assertEqual(result["serial_external_loops"], [])
        self.assertEqual(
            review_perf_facts.perf_hotspots(
                {"closure.js": source.replace("await Promise.all([run(), run()]);", "")}
            )["serial_external_loops"],
            [
                {
                    "path": "closure.js",
                    "line": line,
                    "function": "run",
                    "calls": ["await", "fetch("],
                }
                for line in (3, 4)
            ],
        )

    def test_nested_depth_resumes_the_outer_function_after_a_closure(self) -> None:
        source = (
            "function outer(items) {\n"
            "  for (const item of items) {\n"
            "    const inner = () => {\n"
            "      for (const value of items) {\n"
            "        for (const other of items) { keep(other); }\n"
            "      }\n"
            "    };\n"
            "    for (const other of items) { keep(other); }\n"
            "  }\n"
            "}"
        )
        self.assertEqual(
            review_perf_facts.perf_hotspots({"closure.js": source})["nested_loops"],
            [
                {"path": "closure.js", "line": 2, "function": "outer", "depth": 2},
                {"path": "closure.js", "line": 4, "function": "inner", "depth": 2},
            ],
        )

    def test_single_language_transforming_forwarder_is_not_a_wrapper(self) -> None:
        result = review_perf_facts.perf_hotspots(
            {
                "transform.js": (
                    "function transform(value) { return inner(value + 1); }\n"
                )
            }
        )
        self.assertEqual(result["wrappers"], [])
        self.assertEqual(result["wrappers_total"], 0)

    def test_dart_and_swift_io_prefix_markers_match_longer_calls(self) -> None:
        result = review_perf_facts.perf_hotspots(
            {
                "prefix.dart": (
                    "void read(List<String> paths) { "
                    "for(final path in paths) { File(path).readAsStringSync(); } }\n"
                ),
                "prefix.swift": (
                    "func read(paths: [String]) { "
                    "for path in paths { _ = try String(contentsOfFile: path) } }\n"
                ),
            }
        )
        self.assertEqual(
            result["loop_io"],
            [
                {
                    "path": "prefix.dart",
                    "line": 1,
                    "loop_line": 1,
                    "call": "readAsString",
                },
                {
                    "path": "prefix.swift",
                    "line": 1,
                    "loop_line": 1,
                    "call": "String(contentsOf",
                },
            ],
        )

    def test_wrapper_call_sites_ignore_definitions_and_bare_references(self) -> None:
        result = review_perf_facts.perf_hotspots(
            {
                "one.py": "def forward(value):\n    return inner(value)\n",
                "two.py": (
                    "def forward(value):\n    return inner(value)\n"
                    "reference = forward\n"
                ),
                "three.py": "result = forward(1)\n",
            }
        )
        self.assertEqual(
            result["wrappers"],
            [
                {
                    "path": "one.py",
                    "line": 1,
                    "name": "forward",
                    "target": "inner",
                    "call_sites": 1,
                },
                {
                    "path": "two.py",
                    "line": 1,
                    "name": "forward",
                    "target": "inner",
                    "call_sites": 1,
                },
            ],
        )

    def test_javascript_arrow_forwarders_are_wrappers(self) -> None:
        result = review_perf_facts.perf_hotspots(
            {
                "arrow.js": "const forwardJs = (value) => innerJs(value);\n",
                "arrow.ts": "const forwardTs = (value: number) => innerTs(value);\n",
                "block.js": "const forwardBlock = (value) => { return innerBlock(value); };\n",
            }
        )
        self.assertEqual(
            result["wrappers"],
            [
                {
                    "path": "arrow.js",
                    "line": 1,
                    "name": "forwardJs",
                    "target": "innerJs",
                    "call_sites": 0,
                },
                {
                    "path": "arrow.ts",
                    "line": 1,
                    "name": "forwardTs",
                    "target": "innerTs",
                    "call_sites": 0,
                },
                {
                    "path": "block.js",
                    "line": 1,
                    "name": "forwardBlock",
                    "target": "innerBlock",
                    "call_sites": 0,
                },
            ],
        )

    def test_disqualifying_python_wrapper_shapes(self) -> None:
        result = review_perf_facts.perf_hotspots(
            {
                "wrappers.py": (
                    "@decorator\ndef decorated(value):\n    return inner(value)\n"
                    "def __dunder__(value):\n    return inner(value)\n"
                    "def main(value):\n    return inner(value)\n"
                    "def transform(value):\n    return inner(value + 1)\n"
                    "def reordered(left, right):\n    return inner(right, left)\n"
                    "def multiple(value):\n    return first(value) + second(value)\n"
                )
            }
        )
        self.assertEqual(result["wrappers"], [])

    def test_nested_and_wrapper_caps_keep_worst_first_totals(self) -> None:
        files = {}
        for depth in range(2, 53):
            body = ["def collect(values):"]
            body.extend(
                "    " * (level + 1) + f"for value_{level} in values:"
                for level in range(depth)
            )
            body.append("    " * (depth + 1) + "keep()")
            files[f"nests/{depth:02}.py"] = "\n".join(body) + "\n"
            files[f"wrappers/{depth:02}.py"] = (
                f"def forward_{depth:02}(value):\n    return inner(value)\n"
            )
        result = review_perf_facts.perf_hotspots(files)
        self.assertEqual(len(result["nested_loops"]), 50)
        self.assertEqual(result["nested_loops_total"], 51)
        self.assertEqual(result["nested_loops"][0]["depth"], 52)
        self.assertEqual(result["nested_loops"][-1]["depth"], 3)
        self.assertEqual(len(result["wrappers"]), 50)
        self.assertEqual(result["wrappers_total"], 51)
        self.assertEqual(result["wrappers"][0]["path"], "wrappers/02.py")
        self.assertEqual(result["wrappers"][-1]["path"], "wrappers/51.py")

    def test_packet_bytes_stay_repeatable_for_one_tree(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            root = repository(
                Path(name),
                {
                    "src/app.py": "def collect(items):\n    for item in items:\n        open(item)\n"
                },
            )
            first = subprocess.run(
                [sys.executable, str(TOOL), "--root", str(root)],
                capture_output=True,
                check=True,
            ).stdout
            second = subprocess.run(
                [sys.executable, str(TOOL), "--root", str(root)],
                capture_output=True,
                check=True,
            ).stdout
        self.assertEqual(first, second)
        self.assertIn(b"perf_hotspots", first)


class ReviewFactsReadabilityTests(unittest.TestCase):
    def test_fact_modules_have_no_single_letter_identifiers(self) -> None:
        paths = (ROOT / "tools/review_facts.py", ROOT / "tools/review_perf_facts.py")
        for path in paths:
            tree = ast.parse(path.read_text(encoding="utf-8"))
            identifiers = {
                node.id
                for node in ast.walk(tree)
                if isinstance(node, ast.Name) and len(node.id) == 1 and node.id != "_"
            }
            identifiers.update(
                node.arg
                for node in ast.walk(tree)
                if isinstance(node, ast.arg) and len(node.arg) == 1 and node.arg != "_"
            )
            identifiers.update(
                node.asname
                for node in ast.walk(tree)
                if isinstance(node, ast.alias)
                and node.asname
                and len(node.asname) == 1
                and node.asname != "_"
            )
            with self.subTest(path=path.name):
                self.assertEqual(identifiers, set())


class ReviewLimitTests(unittest.TestCase):
    def test_production_band_edge_is_inclusive_at_one_thousand_lines(self) -> None:
        sizes = packet({"src/Edge.swift": lines(1000), "src/Over.swift": lines(1001)})[
            "file_sizes"
        ]
        self.assertEqual(
            sizes["production"],
            [
                {
                    "path": "src/Edge.swift",
                    "lines": 1000,
                    "band": "500-1000",
                    "types": 0,
                    "members": 0,
                },
                {
                    "path": "src/Over.swift",
                    "lines": 1001,
                    "band": ">1000",
                    "types": 0,
                    "members": 0,
                },
            ],
        )

    def test_patched_band_limit_moves_the_upper_band_and_its_label(self) -> None:
        with mock.patch.object(review_facts, "BAND_LINES", 700):
            sizes = packet({"src/Low.swift": lines(600), "src/High.swift": lines(800)})[
                "file_sizes"
            ]
        self.assertEqual(
            [(row["path"], row["band"]) for row in sizes["production"]],
            [("src/High.swift", ">700"), ("src/Low.swift", "500-700")],
        )


class SuffixCaseTests(unittest.TestCase):
    def test_uppercase_source_is_admitted_beside_its_lowercase_twin(self) -> None:
        section = packet(
            {
                "src/lower.swift": "struct Lower {}\n",
                "src/Upper.SWIFT": "struct Upper {}\n",
            }
        )["module_test_map"]
        self.assertEqual(
            sorted(section["mentions"]), ["src/Upper.SWIFT", "src/lower.swift"]
        )

    def test_uppercase_python_file_takes_the_python_parser(self) -> None:
        rows = packet(
            {
                "src/long.py": "def f():\n" + "    x = 1\n" * 50,
                "src/Tall.PY": "def f():\n" + "    x = 1\n" * 50,
            }
        )["readability_outliers"]
        self.assertEqual(
            [(r["path"], r["lines"], r["max_nesting"]) for r in rows],
            [("src/Tall.PY", 51, 0), ("src/long.py", 51, 0)],
        )

    def test_uppercase_jsx_component_is_a_declarative_builder(self) -> None:
        jsx = (
            "function Card() {\n  return (\n    <div>\n"
            + "      <p/>\n" * 60
            + "    </div>\n  );\n}\n"
        )
        rows = packet({"src/card.jsx": jsx, "src/Panel.JSX": jsx})[
            "readability_outliers"
        ]
        self.assertEqual(
            [(r["path"], r["declarative_builder"]) for r in rows],
            [("src/Panel.JSX", True), ("src/card.jsx", True)],
        )

    def test_documentation_in_upper_case_does_not_reference_a_script(self) -> None:
        section = packet(
            {
                "scripts/run.sh": "echo hi\n",
                "NOTES.md": "run.sh\n",
                "GUIDE.MD": "run.sh\n",
            }
        )["conditional_and_scripts"]
        self.assertEqual(section["scripts"], [{"path": "scripts/run.sh", "inbound": 0}])

    def test_no_source_suffix_membership_reads_the_raw_suffix(self) -> None:
        self.assertEqual(class_history_sites(ROOT), [])

    def test_the_census_reports_a_planted_comparison_and_not_a_hidden_one(
        self,
    ) -> None:
        planted = "keep = PurePosixPath(path).suffix in SOURCE_SUFFIXES\n"
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            (root / "tools").mkdir()
            (root / "tools/planted.py").write_text(planted, encoding="utf-8")
            (root / ".hidden").mkdir()
            (root / ".hidden/planted.py").write_text(planted, encoding="utf-8")
            self.assertEqual(class_history_sites(root), ["tools/planted.py:1"])


if __name__ == "__main__":
    unittest.main()
