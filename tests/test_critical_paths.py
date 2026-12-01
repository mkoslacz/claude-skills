"""The critical-path record's readers, its skeleton and the `check`/`skeleton` CLIs.

Plain temporary directories only: no Git repository is built here.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools import critical_paths
from tools.critical_paths import CriticalPath, EntryPoint

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "critical_paths.py"
RECORD = "docs/plumbrule/critical-paths.md"

APPLICATION = "**Running application:** docker compose up app db\n"
LANE = "**Running-app lane:** absent\n"
CI = "**CI:** none — no CI configuration found\n"
TABLE = (
    "## Critical business paths\n"
    "| Path | Entry points | Callers | Flow |\n"
    "|---|---|---|---|\n"
    "| invoice | /invoice?id={id} | app/invoice.py:12 (template) | money |\n"
)
RUNNING = APPLICATION + LANE + CI + "\n" + TABLE
NONE = (
    "**Running application:** none — a library with no runnable application\n"
    "**Running-app lane:** not applicable\n" + CI
)
SEARCHED = (
    ".github/workflows/*.yml, .github/workflows/*.yaml, .gitlab-ci.yml, "
    "bitbucket-pipelines.yml, Jenkinsfile, .circleci/config.yml, azure-pipelines.yml"
)
FOUND_MARKER = "{{FILL: {system} running the files after the colon }}: "
KNOWN_ISSUE = (
    "# Project\n\n## Known Issues & Tech Debt\n"
    "- `docs/plumbrule/critical-paths.md`: no CI job runs the application (impact: high)\n"
)
LANE_REFUSAL = (
    "the running-app lane is 'absent', not ci:, and CLAUDE.md has no line under "
    "## Known Issues & Tech Debt naming docs/plumbrule/critical-paths.md with impact high"
)


def row(path: str, entries: str, callers: str, flow: str) -> str:
    return f"| {path} | {entries} | {callers} | {flow} |\n"


def with_row(line: str) -> str:
    return RUNNING.replace(
        row("invoice", "/invoice?id={id}", "app/invoice.py:12 (template)", "money"),
        line,
    )


def write(root: Path, relative: str, text: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def script_environment() -> dict[str, str]:
    """The caller's environment with the repository root filtered out of PYTHONPATH."""
    environment = dict(os.environ)
    environment.pop("PYTHONPATH", None)
    kept = [
        entry
        for entry in os.environ.get("PYTHONPATH", "").split(os.pathsep)
        if entry and Path(entry).resolve() != ROOT
    ]
    if kept:
        environment["PYTHONPATH"] = os.pathsep.join(kept)
    return environment


def run_script(cwd: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *arguments],
        capture_output=True,
        text=True,
        env=script_environment(),
        cwd=cwd,
        check=False,
        timeout=120,
    )


class RecordErrorsTests(unittest.TestCase):
    def test_complete_running_and_none_records_pass(self) -> None:
        self.assertEqual(critical_paths.record_errors(RUNNING), [])
        self.assertEqual(critical_paths.record_errors(NONE), [])

    def test_each_valid_lane_and_ci_value_passes(self) -> None:
        for lane in (
            "ci: `.gitlab-ci.yml` job `e2e` — entry `docker compose up -d`",
            "local only: `make serve` — the runner has no database",
            "absent",
        ):
            with self.subTest(lane=lane):
                text = RUNNING.replace(LANE, f"**Running-app lane:** {lane}\n")
                self.assertEqual(critical_paths.record_errors(text), [])
        for ci in (
            "GitHub Actions: `.github/workflows/a.yml`, `.github/workflows/b.yaml`",
        ):
            with self.subTest(ci=ci):
                self.assertEqual(
                    critical_paths.record_errors(
                        RUNNING.replace(CI, f"**CI:** {ci}\n")
                    ),
                    [],
                )

    def test_an_unfilled_marker_in_a_field_is_refused(self) -> None:
        text = RUNNING.replace(CI, "**CI:** {{FILL: CI system}}\n")
        self.assertEqual(
            critical_paths.record_errors(text),
            ["an unfilled {{FILL: marker is left: **CI:** {{FILL: CI system}}"],
        )

    def test_an_unfilled_marker_in_a_table_cell_is_refused(self) -> None:
        line = row(
            "{{FILL: path}}",
            "/invoice?id={id}",
            "app/invoice.py:12 (template)",
            "money",
        )
        self.assertEqual(
            critical_paths.record_errors(with_row(line)),
            [f"an unfilled {{{{FILL: marker is left: {line.strip()}"],
        )

    def test_each_missing_field_is_refused(self) -> None:
        for field, label in (
            (APPLICATION, "Running application"),
            (LANE, "Running-app lane"),
            (CI, "CI"),
        ):
            with self.subTest(field=label):
                self.assertEqual(
                    critical_paths.record_errors(RUNNING.replace(field, "")),
                    [f"**{label}:** is missing"],
                )

    def test_each_doubled_field_is_refused(self) -> None:
        for field, label in (
            (APPLICATION, "Running application"),
            (LANE, "Running-app lane"),
            (CI, "CI"),
        ):
            with self.subTest(field=label):
                self.assertEqual(
                    critical_paths.record_errors(RUNNING.replace(field, field + field)),
                    [f"**{label}:** appears 2 times; the record carries it once"],
                )

    def test_an_empty_field_value_is_refused(self) -> None:
        self.assertEqual(
            critical_paths.record_errors(RUNNING.replace(CI, "**CI:**\n")),
            ["**CI:** has no value"],
        )

    def test_a_ci_line_inside_a_fenced_example_is_missing(self) -> None:
        text = RUNNING.replace(CI, "```text\n" + CI + "```\n")
        self.assertEqual(critical_paths.record_errors(text), ["**CI:** is missing"])

    def test_none_without_a_reason_is_refused(self) -> None:
        for application in ("none", "none — ", "none - a library"):
            with self.subTest(application=application):
                text = NONE.replace(
                    "none — a library with no runnable application",
                    application.rstrip(),
                )
                self.assertEqual(
                    critical_paths.record_errors(text),
                    [
                        "**Running application:** none names no reason: write none — {reason}"
                    ],
                )

    def test_a_running_application_without_a_path_row_is_refused(self) -> None:
        for text in (
            RUNNING.replace(TABLE, ""),
            RUNNING.replace(TABLE.splitlines(keepends=True)[-1], ""),
        ):
            with self.subTest(text=text):
                self.assertEqual(
                    critical_paths.record_errors(text),
                    [
                        "a running application lists no row under ## Critical business paths"
                    ],
                )

    def test_each_empty_cell_is_refused(self) -> None:
        cases = {
            "Path": (row("", "/a", "a.py:1 (template)", "money"), "row 1"),
            "Entry points": (
                row("invoice", "", "a.py:1 (template)", "money"),
                "invoice",
            ),
            "Callers": (row("invoice", "/a", "", "money"), "invoice"),
            "Flow": (row("invoice", "/a", "a.py:1 (template)", ""), "invoice"),
        }
        for column, (line, name) in cases.items():
            with self.subTest(column=column):
                self.assertEqual(
                    critical_paths.record_errors(with_row(line)),
                    [f"path {name}: the {column} cell is empty"],
                )

    def test_a_caller_without_path_line_is_refused(self) -> None:
        passing = row(
            "invoice",
            "/a",
            "app/invoice.py:12 (template), cron/x.php:3 (cron)",
            "money",
        )
        self.assertEqual(critical_paths.record_errors(with_row(passing)), [])
        failing = row("invoice", "/a", "app/invoice.py (template)", "money")
        self.assertEqual(
            critical_paths.record_errors(with_row(failing)),
            [
                "path invoice: caller 'app/invoice.py (template)' carries no path:line evidence"
            ],
        )

    def test_a_lane_outside_its_grammar_is_refused(self) -> None:
        for lane in ("maybe", "ci: tests.yml", "local only: make serve"):
            with self.subTest(lane=lane):
                text = RUNNING.replace(LANE, f"**Running-app lane:** {lane}\n")
                self.assertEqual(
                    critical_paths.record_errors(text),
                    [f"**Running-app lane:** {lane!r} is outside its grammar"],
                )

    def test_a_ci_value_outside_its_grammar_is_refused(self) -> None:
        for ci in ("GitHub Actions", "none", "`tests.yml`"):
            with self.subTest(ci=ci):
                text = RUNNING.replace(CI, f"**CI:** {ci}\n")
                self.assertEqual(
                    critical_paths.record_errors(text),
                    [f"**CI:** {ci!r} is outside its grammar"],
                )

    def test_a_flow_outside_its_grammar_is_refused(self) -> None:
        line = row("invoice", "/a", "a.py:1 (template)", "payments")
        self.assertEqual(
            critical_paths.record_errors(with_row(line)),
            [
                "path invoice: flow 'payments' is not one of money, document, booking, access, other"
            ],
        )

    def test_not_applicable_beside_a_running_application_is_refused(self) -> None:
        text = RUNNING.replace(LANE, "**Running-app lane:** not applicable\n")
        self.assertEqual(
            critical_paths.record_errors(text),
            [
                "**Running-app lane:** not applicable stands beside a running application"
            ],
        )

    def test_any_other_lane_beside_a_none_application_is_refused(self) -> None:
        text = NONE.replace("not applicable", "absent")
        self.assertEqual(
            critical_paths.record_errors(text),
            [
                "**Running-app lane:** is not applicable for a none application, not 'absent'"
            ],
        )

    def test_an_unknown_entry_point_mark_is_refused(self) -> None:
        line = row(
            "export",
            "php cron/export.php (cron), /x (batch)",
            "cron/x.php:3 (cron)",
            "money",
        )
        self.assertEqual(
            critical_paths.record_errors(with_row(line)),
            ["path export: entry point '/x' carries the unknown mark (batch)"],
        )


class RecordPathsTests(unittest.TestCase):
    def test_rows_carry_each_entry_points_kind(self) -> None:
        line = row(
            "invoice",
            "/invoice?id={id}, `php cron/export.php` (cron), Admin > Invoices",
            "app/invoice.py:12 (template), cron/x.php:3 (cron)",
            "money",
        )
        self.assertEqual(
            critical_paths.record_paths(with_row(line)),
            [
                CriticalPath(
                    name="invoice",
                    entry_points=(
                        EntryPoint("/invoice?id={id}", None),
                        EntryPoint("php cron/export.php", "cron"),
                        EntryPoint("Admin > Invoices", None),
                    ),
                    callers=("app/invoice.py:12 (template)", "cron/x.php:3 (cron)"),
                    flow="money",
                )
            ],
        )
        self.assertEqual(
            [
                entry.clickable
                for entry in critical_paths.record_paths(with_row(line))[0].entry_points
            ],
            [True, False, True],
        )


class TextReaderTests(unittest.TestCase):
    GUIDE = (
        "# Guide\n\n## Cards\n\n### IMPL-1: first\n\n#### Scope\n- a\n\n"
        "### IMPL-2: second\nbody\n\n## Execution plan\nplan\n"
    )

    def test_section_ends_at_its_level_or_higher(self) -> None:
        self.assertEqual(
            critical_paths.section(self.GUIDE, "## Cards"),
            [
                "",
                "### IMPL-1: first",
                "",
                "#### Scope",
                "- a",
                "",
                "### IMPL-2: second",
                "body",
                "",
            ],
        )
        self.assertEqual(critical_paths.section(self.GUIDE, "#### Scope"), ["- a", ""])
        self.assertEqual(critical_paths.section(self.GUIDE, "## Absent"), [])

    def test_card_blocks_split_on_impl_headings(self) -> None:
        self.assertEqual(
            critical_paths.card_blocks(self.GUIDE),
            [
                ("IMPL-1", ["### IMPL-1: first", "", "#### Scope", "- a", ""]),
                ("IMPL-2", ["### IMPL-2: second", "body", ""]),
            ],
        )

    def test_field_values_and_table_rows_read_visible_lines_only(self) -> None:
        text = "**CI:** a: `b`\n<!-- **CI:** hidden -->\n> **CI:** quoted\n\n" + TABLE
        self.assertEqual(critical_paths.field_values(text, "**CI:**"), ["a: `b`"])
        self.assertEqual(
            critical_paths.table_rows(text, "## Critical business paths"),
            [
                {
                    "Path": "invoice",
                    "Entry points": "/invoice?id={id}",
                    "Callers": "app/invoice.py:12 (template)",
                    "Flow": "money",
                }
            ],
        )


class SkeletonTests(unittest.TestCase):
    def skeleton(self, *files: str) -> str:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in files:
                write(root, name, "x")
            return critical_paths.record_skeleton(root)

    def test_each_ci_pattern_is_named(self) -> None:
        for name in (
            ".github/workflows/tests.yml",
            ".github/workflows/tests.yaml",
            ".gitlab-ci.yml",
            "bitbucket-pipelines.yml",
            "Jenkinsfile",
            ".circleci/config.yml",
            "azure-pipelines.yml",
        ):
            with self.subTest(name=name):
                self.assertEqual(
                    critical_paths.field_values(self.skeleton(name), "**CI:**"),
                    [FOUND_MARKER + f"`{name}`"],
                )

    def test_two_ci_files_are_named_together(self) -> None:
        text = self.skeleton(".github/workflows/a.yml", ".github/workflows/b.yaml")
        self.assertEqual(
            critical_paths.field_values(text, "**CI:**"),
            [FOUND_MARKER + "`.github/workflows/a.yml`, `.github/workflows/b.yaml`"],
        )

    def test_no_ci_file_names_the_searched_patterns(self) -> None:
        self.assertEqual(
            critical_paths.field_values(self.skeleton(), "**CI:**"),
            ["{{FILL: none — searched " + SEARCHED + "; or {system}: `{file}` }}"],
        )

    def test_every_rendered_skeleton_is_refused(self) -> None:
        for files in (
            (),
            (".gitlab-ci.yml",),
            (".github/workflows/a.yml", "Jenkinsfile"),
        ):
            with self.subTest(files=files):
                errors = critical_paths.record_errors(self.skeleton(*files))
                self.assertEqual(
                    [
                        error.startswith("an unfilled {{FILL: marker is left: ")
                        for error in errors
                    ],
                    [True] * 3,
                )

    def test_the_skeleton_renders_fields_and_an_empty_path_table(self) -> None:
        text = self.skeleton()
        for label in ("**Running application:**", "**Running-app lane:**", "**CI:**"):
            with self.subTest(label=label):
                self.assertEqual(len(critical_paths.field_values(text, label)), 1)
        self.assertEqual(
            critical_paths.table_rows(text, "## Critical business paths"), []
        )


class CheckTests(unittest.TestCase):
    def check(self, record: str, claude: str | None = None) -> list[str]:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write(root, RECORD, record)
            if claude is not None:
                write(root, "CLAUDE.md", claude)
            return critical_paths.check(root, RECORD)

    def test_a_running_application_without_a_ci_lane_needs_the_known_issue_line(
        self,
    ) -> None:
        self.assertEqual(self.check(RUNNING), [LANE_REFUSAL])
        self.assertEqual(self.check(RUNNING, "# Project\n"), [LANE_REFUSAL])
        self.assertEqual(
            self.check(RUNNING, KNOWN_ISSUE.replace("high", "low")), [LANE_REFUSAL]
        )
        self.assertEqual(
            self.check(
                RUNNING, KNOWN_ISSUE.replace("## Known Issues & Tech Debt", "## Other")
            ),
            [LANE_REFUSAL],
        )
        self.assertEqual(self.check(RUNNING, KNOWN_ISSUE), [])

    def test_a_ci_lane_and_a_none_record_owe_no_known_issue_line(self) -> None:
        lane = (
            "**Running-app lane:** ci: `.gitlab-ci.yml` job `e2e` — entry `make up`\n"
        )
        self.assertEqual(self.check(RUNNING.replace(LANE, lane)), [])
        self.assertEqual(self.check(NONE), [])

    def test_an_incomplete_record_reports_its_record_errors(self) -> None:
        text = RUNNING.replace(CI, "")
        self.assertEqual(
            self.check(text, KNOWN_ISSUE), critical_paths.record_errors(text)
        )

    def test_a_missing_record_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(
                critical_paths.check(Path(directory), RECORD),
                [f"{RECORD}: cannot be read (No such file or directory)"],
            )

    def test_this_repositorys_own_record_is_complete(self) -> None:
        self.assertEqual(critical_paths.check(ROOT, RECORD), [])


class CliTests(unittest.TestCase):
    def test_check_exits_zero_on_a_none_record(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write(root, RECORD, NONE)
            run = run_script(root, "check", "--root", str(root), "--record", RECORD)
            self.assertEqual((run.returncode, run.stderr), (0, ""))

    def test_check_exits_one_on_a_rendered_skeleton_with_one_line_per_refusal(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skeleton = critical_paths.record_skeleton(root)
            write(root, RECORD, skeleton)
            run = run_script(root, "check", "--root", str(root), "--record", RECORD)
            self.assertEqual(
                (run.returncode, run.stderr.splitlines()),
                (1, critical_paths.record_errors(skeleton)),
            )

    def test_check_asks_a_running_record_for_the_known_issue_line(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write(root, RECORD, RUNNING)
            run = run_script(root, "check", "--root", str(root), "--record", RECORD)
            self.assertEqual(
                (run.returncode, run.stderr.splitlines()), (1, [LANE_REFUSAL])
            )
            write(root, "CLAUDE.md", KNOWN_ISSUE)
            run = run_script(root, "check", "--root", str(root), "--record", RECORD)
            self.assertEqual((run.returncode, run.stderr), (0, ""))

    def test_skeleton_prints_the_skeleton_then_the_repository_record_rules(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write(root, ".gitlab-ci.yml", "x")
            run = run_script(root, "skeleton", "--root", str(root))
            head, separator, rules = run.stdout.partition("\n## Repository record\n")
            self.assertEqual(
                (run.returncode, run.stderr, head, separator),
                (
                    0,
                    "",
                    critical_paths.record_skeleton(root),
                    "\n## Repository record\n",
                ),
            )
            self.assertNotEqual(rules.strip(), "")


if __name__ == "__main__":
    unittest.main()
