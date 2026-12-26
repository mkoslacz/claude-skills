"""Tests for the deterministic planner pre-flight packet."""

from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from markdown_it import MarkdownIt

from tests.gate_scope import (
    PROSE_CONTRACT_SUBJECT,
    WHOLE_TREE_SCOPE,
    assertion_subject,
    gate_scope,
)
from tools import plan_facts

ROOT = Path(__file__).resolve().parents[1]
COMMAND = (
    "python3 <resolved-toolkit>/tools/plan_facts.py --root . --source <source report>"
)


def write_file(root: Path, relative: str, content: str) -> Path:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def inline_code(source: str) -> set[str]:
    return {
        child.content
        for token in MarkdownIt().parse(source)
        if token.type == "inline" and token.children
        for child in token.children
        if child.type == "code_inline"
    }


class PlanFactsTests(unittest.TestCase):
    def test_cited_paths_keep_eligible_forms_and_refuse_other_words(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            for relative in (
                "tools/workflow_codex.py",
                "tools/wave_driver.py",
                "tools/x.py",
                "tools/lines.py",
                "docs/one.md",
                "docs/audits/",
                "src/app.py",
                "CLAUDE.md",
                "version.txt",
            ):
                path = root / relative
                path.mkdir(parents=True, exist_ok=True) if relative.endswith(
                    "/"
                ) else write_file(root, relative, "data\n")
            source = " ".join(
                (
                    "`tools/workflow_codex.py::stages`",
                    "`tools/wave_driver.py:10440`",
                    "`<resolved-toolkit>/tools/x.py`",
                    "`docs/one.md#OP-03`",
                    "`tools/lines.py:10-12,`",
                    "`src/app.py,` `src/new_mod.py` `docs/audits/`",
                    "`CLAUDE.md` `version.txt`",
                    "`docs/audits/<source>.md` `src/*.py` `../escape.py`",
                    "`nested/../src/app.py` `/abs/x.py` `https://x/y`",
                    "`json.loads` `16.12.84` `re.compile` `not-a-path`",
                    "\n```python\n`ignored/fenced.py`\n```",
                )
            )
            self.assertEqual(
                plan_facts._cited_paths(root, source),
                sorted(
                    (
                        "CLAUDE.md",
                        "docs/audits/",
                        "docs/one.md",
                        "src/app.py",
                        "src/new_mod.py",
                        "tools/lines.py",
                        "tools/wave_driver.py",
                        "tools/workflow_codex.py",
                        "tools/x.py",
                        "version.txt",
                    )
                ),
            )

    def test_files_report_files_directories_and_missing_paths(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            write_file(root, "docs/one.md", "one\ntwo\n")
            (root / "docs/audits").mkdir(parents=True)
            facts = plan_facts._file_facts(
                root, ["docs/one.md", "docs/audits", "src/new.py"]
            )
            self.assertEqual(
                facts,
                {
                    "docs/one.md": {"exists": True, "bytes": 8, "lines": 2},
                    "docs/audits": {"exists": True, "bytes": None, "lines": None},
                    "src/new.py": {"exists": False, "bytes": None, "lines": None},
                },
            )

    def test_gate_depth_reach_and_python_test_classes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            write_file(root, "tools/gate_depth.py", "# fixture marker\n")
            write_file(root, "src/app.py", "def run():\n    return 1\n")
            write_file(
                root,
                "tests/test_app.py",
                "from src import app\nclass FirstTests:\n    pass\n"
                "class SecondTests:\n    class NestedTests:\n        pass\n",
            )
            write_file(
                root,
                "tests/test_other.py",
                "import src.app\nclass OtherTests:\n    pass\n",
            )
            write_file(root, "docs/source.md", "`src/app.py`\n")
            facts = plan_facts.build_facts(root, "docs/source.md")
            self.assertEqual(
                facts["test_reach"],
                {
                    "method": "gate_depth",
                    "default": ["tests.test_app", "tests.test_other"],
                    "new": ["tests.test_app", "tests.test_other"],
                },
            )
            self.assertEqual(
                facts["test_classes"],
                {
                    "tests/test_app.py": ["FirstTests", "SecondTests"],
                    "tests/test_other.py": ["OtherTests"],
                },
            )

    def test_name_match_fallback_uses_whole_stems_and_lists_classes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            write_file(root, "src/app.py", "def run():\n    return 1\n")
            write_file(
                root,
                "tests/test_app.py",
                "import unittest\nfrom src import app\n"
                "class AppTests(unittest.TestCase):\n    pass\n",
            )
            write_file(root, "tests/test_other.py", "class OtherTests: pass\n")
            write_file(
                root,
                "tests/test_helper.py",
                "myapp_helper = True\nclass HelperTests: pass\n",
            )
            write_file(
                root,
                "tests/WidgetTests.swift",
                "class FirstWidget {}\n  class IndentedWidget {}\n"
                "func run() { class InlineWidget {} }\n",
            )
            write_file(
                root,
                "docs/source.md",
                "`src/app.py` `tests/WidgetTests.swift` `src/new_mod.py`\n",
            )
            facts = plan_facts.build_facts(root, "docs/source.md")
            self.assertEqual(
                facts["test_reach"],
                {"method": "name-match", "default": ["tests/test_app.py"], "new": []},
            )
            self.assertEqual(facts["test_classes"]["tests/test_app.py"], ["AppTests"])
            self.assertEqual(
                plan_facts._class_names(root, "tests/WidgetTests.swift"),
                ["FirstWidget", "IndentedWidget"],
            )
            self.assertFalse(facts["files"]["src/new_mod.py"]["exists"])

    def test_budgets_are_empty_without_a_skill_tree(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            write_file(
                root,
                "tools/skill_payload_budget.py",
                "ORCHESTRATION_CODE_CAP_BYTES = 10\nTARGET_BYTES = 20\n",
            )
            write_file(root, "docs/source.md", "source\n")
            self.assertEqual(
                plan_facts.build_facts(root, "docs/source.md")["budgets"], {}
            )

    def test_budgets_measure_headroom_and_empty_missing_fixture(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            budget_source = "ORCHESTRATION_CODE_CAP_BYTES = 100\nTARGET_BYTES = 50\n"
            write_file(root, "tools/skill_payload_budget.py", budget_source)
            write_file(root, "tools/other.py", "# counted\n")
            skill_content = "# Demo\n\nRead `references/shared.md`.\n"
            reference = "ś\n"
            write_file(root, "references/shared.md", reference)
            invocation_size = len((skill_content + reference).encode())
            write_file(root, "demo/SKILL.md", skill_content)
            fixture = {
                "families": {
                    "review": {
                        "ceiling_bytes": 120,
                        "skills": ["demo"],
                    }
                }
            }
            write_file(
                root,
                "tests/fixtures/skill-behaviour/families.json",
                json.dumps(fixture),
            )
            write_file(root, "docs/source.md", "source\n")
            budgets = plan_facts.build_facts(root, "docs/source.md")["budgets"]
            orchestration_bytes = len(budget_source.encode()) + len(b"# counted\n")
            self.assertEqual(budgets["orchestration_code_bytes"], orchestration_bytes)
            self.assertEqual(budgets["orchestration_code_cap_bytes"], 100)
            self.assertEqual(
                budgets["orchestration_headroom_bytes"], 100 - orchestration_bytes
            )
            self.assertEqual(budgets["skill_target_bytes"], 50)
            self.assertEqual(
                budgets["largest_skill"],
                {"skill": "demo", "bytes": len(skill_content.encode())},
            )
            self.assertEqual(
                budgets["skill_headroom_bytes"], 50 - len(skill_content.encode())
            )
            self.assertEqual(
                budgets["families"]["review"],
                {
                    "ceiling_bytes": 120,
                    "measured_max_bytes": invocation_size,
                    "measured_max_skill": "demo",
                    "headroom_bytes": 120 - invocation_size,
                },
            )
            write_file(root, "references/shared.md", reference + "ą")
            grown = plan_facts.build_facts(root, "docs/source.md")["budgets"]
            self.assertEqual(
                invocation_size + len("ą".encode()),
                grown["families"]["review"]["measured_max_bytes"],
            )
            (root / "tests/fixtures/skill-behaviour/families.json").unlink()
            self.assertEqual(
                plan_facts.build_facts(root, "docs/source.md")["budgets"]["families"],
                {},
            )

    def test_nonliteral_budget_cap_has_no_numeric_headroom(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            write_file(
                root,
                "tools/skill_payload_budget.py",
                "ORCHESTRATION_CODE_CAP_BYTES = 40 + 2\nTARGET_BYTES = 50\n",
            )
            write_file(root, "demo/SKILL.md", "# Demo\n")
            write_file(root, "docs/source.md", "source\n")
            budgets = plan_facts.build_facts(root, "docs/source.md")["budgets"]
            self.assertIsNone(budgets["orchestration_code_cap_bytes"])
            self.assertIsNone(budgets["orchestration_headroom_bytes"])

    def test_unparseable_budget_source_keeps_packet_with_null_caps(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            write_file(root, "tools/skill_payload_budget.py", "x = (\n")
            write_file(root, "demo/SKILL.md", "# Demo\n")
            write_file(root, "docs/source.md", "source\n")

            stdout = io.StringIO()
            stderr = io.StringIO()
            with (
                contextlib.redirect_stdout(stdout),
                contextlib.redirect_stderr(stderr),
            ):
                self.assertEqual(
                    plan_facts.main(
                        ["--root", str(root), "--source", "docs/source.md"]
                    ),
                    0,
                )
            budgets = json.loads(stdout.getvalue())["budgets"]

            self.assertEqual(stderr.getvalue(), "")
            self.assertIsNone(budgets["orchestration_code_cap_bytes"])
            self.assertIsNone(budgets["orchestration_headroom_bytes"])
            self.assertIsNone(budgets["skill_target_bytes"])
            self.assertIsNone(budgets["skill_headroom_bytes"])

    def test_repeat_runs_are_byte_identical(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            write_file(root, "src/app.py", "data\n")
            write_file(root, "docs/source.md", "`src/app.py`\n")
            outputs = []
            for _run in range(2):
                stdout = io.StringIO()
                with contextlib.redirect_stdout(stdout):
                    self.assertEqual(
                        plan_facts.main(
                            ["--root", str(root), "--source", "docs/source.md"]
                        ),
                        0,
                    )
                outputs.append(stdout.getvalue().encode())
            self.assertEqual(outputs[0], outputs[1])
            self.assertEqual(outputs[0].count(b"\n"), 1)

    def test_invalid_root_and_missing_source_refuse_with_one_line(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            for arguments in (
                ["--root", str(root / "missing"), "--source", "source.md"],
                ["--root", str(root), "--source", "missing.md"],
            ):
                stdout = io.StringIO()
                stderr = io.StringIO()
                with (
                    contextlib.redirect_stdout(stdout),
                    contextlib.redirect_stderr(stderr),
                ):
                    self.assertEqual(plan_facts.main(arguments), 2)
                self.assertEqual(stdout.getvalue(), "")
                self.assertEqual(len(stderr.getvalue().splitlines()), 1)

    def test_subprocess_bootstraps_imports_without_repository_pythonpath(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            write_file(root, "src/app.py", "data\n")
            write_file(root, "docs/source.md", "`src/app.py`\n")
            environment = os.environ.copy()
            environment["PYTHONPATH"] = os.pathsep.join(
                value
                for value in environment.get("PYTHONPATH", "").split(os.pathsep)
                if value and Path(value).resolve() != ROOT
            )
            result = subprocess.run(
                [
                    sys.executable,
                    str(Path(plan_facts.__file__).resolve()),
                    "--root",
                    str(root),
                    "--source",
                    "docs/source.md",
                ],
                capture_output=True,
                env=environment,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr.decode())
            packet = json.loads(result.stdout)
            self.assertEqual(
                sorted(packet), ["budgets", "files", "test_classes", "test_reach"]
            )


class PlanFactsWiringContractTests(unittest.TestCase):
    @gate_scope(WHOLE_TREE_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_command_is_inlined_in_both_planning_documents(self) -> None:
        guide = (ROOT / "impl-guide" / "SKILL.md").read_text(encoding="utf-8")
        controls = (ROOT / "references" / "execution-cost-controls.md").read_text(
            encoding="utf-8"
        )
        self.assertIn(COMMAND, inline_code(guide))
        self.assertIn(COMMAND, inline_code(controls))
