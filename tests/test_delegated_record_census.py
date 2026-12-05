from __future__ import annotations

import ast
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLASS_HISTORY_SEEDS = (
    {
        "commit": "045a2e92fb275c886820de7f3fe18387391d8360",
        "paths": ("tools/workflow_codex.py",),
        "sites": ("tools/workflow_codex.py:1273",),
    },
    {
        "commit": "7b6457621556d425e898d0c02e82b8887eda0c63",
        "paths": ("tools/workflow_codex.py",),
        "sites": ("tools/workflow_codex.py:1297",),
    },
)


def class_history_sites(root: Path) -> list[str]:
    sites = []
    for path in sorted((root / "tools").glob("*.py")):
        if path.relative_to(root).as_posix() == "tools/writer_checks.py":
            continue
        for function in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(function, ast.FunctionDef):
                continue
            names_integration_path = any(
                isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and node.value.endswith(".integration.md")
                for node in ast.walk(function)
            )
            reads_table = any(
                isinstance(node, ast.Call)
                and getattr(node.func, "id", "") == "_table_rows"
                for node in ast.walk(function)
            )
            if names_integration_path and reads_table:
                sites.append(f"{path.relative_to(root).as_posix()}:{function.lineno}")
    return sites


class DelegatedRecordCensusTests(unittest.TestCase):
    def test_corpus_admission_no_longer_parses_the_integrator_table(self) -> None:
        self.assertEqual(class_history_sites(ROOT), [])

    def test_class_census_reads_both_historical_sites(self) -> None:
        for seed in CLASS_HISTORY_SEEDS:
            with (
                self.subTest(commit=seed["commit"]),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                for path in seed["paths"]:
                    source = subprocess.check_output(
                        ["git", "show", f"{seed['commit']}:{path}"], cwd=ROOT
                    )
                    destination = root / path
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    destination.write_bytes(source)
                self.assertEqual(class_history_sites(root), list(seed["sites"]))
