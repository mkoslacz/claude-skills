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
VALID_CARD_FIELD = (
    "**Critical business path:** invoice; class: A — preserves the submitted export; "
    "risk: low; callers: app/export.py:88 (form); narrowing: no"
)
NARROWING_CARD_FIELD = (
    "**Critical business path:** invoice; class: C — adds a required parameter; "
    "risk: high; callers: app/export.py:88 (form), unknown: partner scripts; "
    "narrowing: yes — rejects exports without the parameter"
)
UNIT_ONLY = "unit level only — critical path not exercised"
DISTINCT_VERDICT = "Verified at unit level only — critical path not exercised"


def guide_card(
    identifier: str = "IMPL-1",
    field: str | None = VALID_CARD_FIELD,
    *,
    source: str = "docs/audits/x.md#OP-01",
    wave: int = 1,
    decision: str | None = None,
    lane: str | None = None,
    scope_files: tuple[str, ...] = ("src/export.py",),
    scope_new_files: tuple[str, ...] = (),
    dod: tuple[str, ...] = ("- [ ] exercised in the running app: case S15",),
    not_e2e: str | None = None,
) -> str:
    lines = [
        f"### {identifier}: fixture",
        "",
        f"**Source:** `{source}`",
        "",
        f"**Wave:** {wave}",
    ]
    if field is not None:
        lines.extend(("", field))
    if decision is not None:
        lines.extend(("", f"**Decision needed:** {decision}"))
    if lane is not None:
        lines.extend(("", f"**Running-app lane:** {lane}"))
    if not_e2e is not None:
        lines.extend(("", f"**Not E2E-verified:** {not_e2e}"))
    lines.extend(("", "#### Scope"))
    if scope_files:
        lines.append("- Files: " + ", ".join(f"`{path}`" for path in scope_files))
    if scope_new_files:
        lines.append(
            "- New files: " + ", ".join(f"`{path}`" for path in scope_new_files)
        )
    lines.extend(("", "#### Definition of Done", *dod))
    return "\n".join(lines)


def guide(*cards: str) -> str:
    return "# Guide\n\n## Cards\n\n" + "\n\n".join(cards) + "\n"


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


class CardFieldTests(unittest.TestCase):
    def test_card_field_reads_path_class_risk_callers_and_running_app_proof(
        self,
    ) -> None:
        self.assertEqual(
            critical_paths.card_fields(guide(guide_card(field=NARROWING_CARD_FIELD))),
            [
                critical_paths.CardField(
                    identifier="IMPL-1",
                    raw=NARROWING_CARD_FIELD,
                    paths=("invoice",),
                    classification="C",
                    class_reason="adds a required parameter",
                    risk="high",
                    callers=("app/export.py:88 (form)",),
                    unknown_callers="partner scripts",
                    narrowing="yes — rejects exports without the parameter",
                    running_app_proof="case S15",
                )
            ],
        )

    def test_card_field_reads_none_reason_and_not_e2e_reason(self) -> None:
        self.assertEqual(
            critical_paths.card_fields(
                guide(
                    guide_card(
                        field="**Critical business path:** none — test fixtures only",
                        not_e2e="the target application is unavailable",
                    )
                )
            ),
            [
                critical_paths.CardField(
                    identifier="IMPL-1",
                    raw="**Critical business path:** none — test fixtures only",
                    none_reason="test fixtures only",
                    running_app_proof="case S15",
                    not_e2e_verified="the target application is unavailable",
                )
            ],
        )

    def test_card_field_keeps_proof_when_the_field_is_missing(self) -> None:
        self.assertEqual(
            critical_paths.card_fields(guide(guide_card(field=None))),
            [
                critical_paths.CardField(
                    identifier="IMPL-1",
                    raw=None,
                    running_app_proof="case S15",
                )
            ],
        )


class ContextBlockTests(unittest.TestCase):
    def test_role_blocks_follow_their_triggers(self) -> None:
        path_guide = guide(guide_card(field=VALID_CARD_FIELD))
        none_guide = guide(
            guide_card(field="**Critical business path:** none — log text only")
        )
        for role, headings in critical_paths.ROLE_SECTIONS.items():
            with self.subTest(role=role):
                block = critical_paths.context_block(
                    role,
                    path_guide,
                    RUNNING if role == "planner" else None,
                )
                self.assertEqual(
                    [line for line in block.splitlines() if line.startswith("## ")],
                    list(headings),
                )
                self.assertEqual(
                    critical_paths.context_block(role, none_guide, NONE), ""
                )
        self.assertEqual(
            critical_paths.context_block("planner", "", None).startswith(
                "## Card field"
            ),
            True,
        )
        self.assertEqual(
            critical_paths.context_block("planner", "", RUNNING).startswith(
                "## Card field"
            ),
            True,
        )

    def test_every_reference_section_is_role_owned_or_the_record_section(self) -> None:
        reference = critical_paths.REFERENCE.read_text(encoding="utf-8")
        sections = {
            line.rstrip() for line in reference.splitlines() if line.startswith("## ")
        }
        role_sections = {
            heading
            for headings in critical_paths.ROLE_SECTIONS.values()
            for heading in headings
        }
        self.assertEqual(sections - role_sections, {critical_paths.RECORD_SECTION})

    def test_unknown_role_names_the_role(self) -> None:
        with self.assertRaisesRegex(ValueError, "auditor"):
            critical_paths.context_block("auditor", guide(), None)


class CardErrorsTests(unittest.TestCase):
    def errors(self, *cards: str, record: str | None = None) -> list[str]:
        return critical_paths.card_errors(guide(*cards), record)

    def test_field_is_required_without_a_record_or_for_a_running_application(
        self,
    ) -> None:
        missing = guide_card(field=None)
        self.assertEqual(
            self.errors(missing), ["IMPL-1: missing **Critical business path:**"]
        )
        self.assertEqual(
            self.errors(
                guide_card("IMPL-1", field=None),
                guide_card("IMPL-2"),
                record=RUNNING,
            ),
            ["IMPL-1: missing **Critical business path:**"],
        )
        self.assertEqual(
            self.errors(missing, record=NONE),
            [],
        )

    def test_doubled_and_malformed_fields_are_refused(self) -> None:
        doubled = guide_card(field=VALID_CARD_FIELD + "\n" + VALID_CARD_FIELD)
        malformed = guide_card(field="**Critical business path:** invoice; risk high")
        self.assertEqual(
            self.errors(doubled),
            ["IMPL-1: **Critical business path:** appears 2 times"],
        )
        self.assertEqual(
            self.errors(malformed),
            ["IMPL-1: **Critical business path:** is outside its grammar"],
        )

    def test_class_and_risk_grammar_and_risk_floor_are_enforced(self) -> None:
        cases = (
            (
                VALID_CARD_FIELD.replace("class: A", "class: D"),
                "IMPL-1: class 'D' is not A, B or C",
            ),
            (
                VALID_CARD_FIELD.replace(
                    "class: A — preserves the submitted export", "class: A"
                ),
                "IMPL-1: class has no reason",
            ),
            (
                VALID_CARD_FIELD.replace("risk: low", "risk: urgent"),
                "IMPL-1: risk 'urgent' is not high, medium or low",
            ),
            (
                VALID_CARD_FIELD.replace("class: A", "class: C").replace(
                    "risk: low", "risk: medium"
                ),
                "IMPL-1: class C requires high risk",
            ),
        )
        for field, expected in cases:
            with self.subTest(field=field):
                self.assertEqual(self.errors(guide_card(field=field)), [expected])

    def test_low_risk_is_only_allowed_for_class_a(self) -> None:
        for classification in ("B", "C"):
            field = VALID_CARD_FIELD.replace("class: A", f"class: {classification}")
            expected = ["IMPL-1: low risk is only allowed for class A"]
            if classification == "C":
                expected.insert(0, "IMPL-1: class C requires high risk")
            self.assertEqual(
                self.errors(guide_card(field=field)),
                expected,
            )

    def test_narrowing_requires_class_c_high_risk_and_a_decision(self) -> None:
        class_b = NARROWING_CARD_FIELD.replace("class: C", "class: B")
        class_c_medium = NARROWING_CARD_FIELD.replace("risk: high", "risk: medium")
        no_decision = guide_card(field=NARROWING_CARD_FIELD)
        self.assertEqual(
            self.errors(guide_card(field=class_b, decision="Keep the behaviour")),
            ["IMPL-1: narrowing requires class C at high risk"],
        )
        self.assertEqual(
            self.errors(
                guide_card(field=class_c_medium, decision="Is this change intended?")
            ),
            [
                "IMPL-1: class C requires high risk",
                "IMPL-1: narrowing requires class C at high risk",
            ],
        )
        self.assertEqual(
            self.errors(no_decision),
            ["IMPL-1: narrowing requires **Decision needed:**"],
        )
        self.assertEqual(
            self.errors(
                guide_card(
                    field=NARROWING_CARD_FIELD, decision="Is this change intended?"
                )
            ),
            [],
        )

    def test_path_names_and_running_app_proof_are_checked(self) -> None:
        other_path = VALID_CARD_FIELD.replace("invoice", "voucher")
        no_proof = guide_card(field=VALID_CARD_FIELD, dod=("- [ ] unit tests pass",))
        self.assertEqual(
            self.errors(guide_card(field=other_path), record=RUNNING),
            [
                "IMPL-1: critical business path 'voucher' is not listed in the target record"
            ],
        )
        self.assertEqual(
            self.errors(no_proof),
            [
                "IMPL-1: path card has no running-app proof or **Not E2E-verified:** reason"
            ],
        )
        self.assertEqual(
            self.errors(
                guide_card(
                    field=VALID_CARD_FIELD,
                    dod=("- [ ] unit tests pass",),
                    not_e2e="there is no runnable target application",
                )
            ),
            [],
        )

    def test_callers_need_path_line_evidence_or_an_unknown_part(self) -> None:
        empty_callers = VALID_CARD_FIELD.replace("app/export.py:88 (form)", "")
        unknown_only = VALID_CARD_FIELD.replace(
            "app/export.py:88 (form)", "unknown: partner scripts"
        )
        self.assertEqual(
            self.errors(guide_card(field=empty_callers)),
            ["IMPL-1: callers has neither a path:line caller nor an unknown: part"],
        )
        self.assertEqual(self.errors(guide_card(field=unknown_only)), [])

    def test_fenced_field_example_does_not_satisfy_the_card(self) -> None:
        card = guide_card(field=None).replace(
            "#### Scope", "```text\n" + VALID_CARD_FIELD + "\n```\n\n#### Scope"
        )
        self.assertEqual(
            self.errors(card), ["IMPL-1: missing **Critical business path:**"]
        )

    def test_a_none_record_waives_the_line_but_still_checks_one_it_carries(
        self,
    ) -> None:
        malformed = guide_card(field="**Critical business path:** none")
        self.assertEqual(self.errors(guide_card(field=None), record=NONE), [])
        self.assertEqual(
            self.errors(malformed, record=NONE),
            ["IMPL-1: **Critical business path:** is outside its grammar"],
        )

    def test_class_a_high_risk_is_valid_for_a_shared_money_path(self) -> None:
        field = VALID_CARD_FIELD.replace("class: A", "class: A").replace(
            "risk: low", "risk: high"
        )
        self.assertEqual(self.errors(guide_card(field=field), record=NONE), [])


class RunningAppLaneCardTests(unittest.TestCase):
    LANE_CARD = "`ci/pipelines.yml` job `smoke`"
    CI_RECORD = RUNNING.replace(
        LANE,
        "**Running-app lane:** ci: `.github/workflows/ci.yml` job `smoke` — entry `make up`\n",
    ).replace(CI, "**CI:** GitHub Actions: `.github/workflows/ci.yml`\n")

    def errors(self, card: str, record: str | None = RUNNING) -> list[str]:
        return critical_paths.card_errors(guide(card), record)

    def test_lane_line_grammar_scope_and_ci_dod_are_enforced(self) -> None:
        malformed = guide_card(
            lane="ci/pipelines.yml job smoke", decision="Owner decision"
        )
        missing_scope = guide_card(
            field="**Critical business path:** none — CI test infrastructure only",
            lane=self.LANE_CARD,
            scope_files=("tests/e2e/",),
            decision="Owner decision",
            dod=(
                "- [ ] the lane runs in CI on the base branch and on every PR branch",
            ),
        )
        missing_dod = guide_card(
            field="**Critical business path:** none — CI test infrastructure only",
            lane=self.LANE_CARD,
            scope_files=("ci/pipelines.yml",),
            decision="Owner decision",
            dod=("- [ ] unit tests pass",),
        )
        self.assertEqual(
            self.errors(malformed),
            ["IMPL-1: **Running-app lane:** is outside its grammar"],
        )
        self.assertEqual(
            self.errors(missing_scope),
            [
                "IMPL-1: running-app lane CI file 'ci/pipelines.yml' is absent from Scope"
            ],
        )
        self.assertEqual(
            self.errors(missing_dod),
            ["IMPL-1: Definition of Done omits the running-app CI branch check"],
        )

    def test_no_ci_lane_needs_owner_decision_and_lane_scope_can_be_new_file(
        self,
    ) -> None:
        missing_decision = guide_card(
            field="**Critical business path:** none — CI test infrastructure only",
            lane=self.LANE_CARD,
            scope_files=("ci/pipelines.yml",),
            dod=(
                "- [ ] the lane runs in CI on the base branch and on every PR branch",
            ),
        )
        new_file = guide_card(
            field="**Critical business path:** none — CI test infrastructure only",
            lane=self.LANE_CARD,
            scope_files=("tests/e2e/",),
            scope_new_files=("ci/pipelines.yml",),
            decision="Enable CI and provide a PR token.",
            dod=(
                "- [ ] the lane runs in CI on the base branch and on every PR branch",
            ),
        )
        self.assertEqual(
            self.errors(missing_decision),
            ["IMPL-1: no-CI running-app lane needs **Decision needed:**"],
        )
        self.assertEqual(self.errors(new_file), [])
        no_record_lane = guide_card(
            field="**Critical business path:** none — CI test infrastructure only",
            lane=self.LANE_CARD,
            scope_files=("ci/pipelines.yml",),
            dod=(
                "- [ ] the lane runs in CI on the base branch and on every PR branch",
            ),
        )
        self.assertEqual(
            self.errors(no_record_lane, record=None),
            ["IMPL-1: no-CI running-app lane needs **Decision needed:**"],
        )

    def test_ci_record_waives_decision_and_first_wave_rule_is_enforced(self) -> None:
        lane = guide_card(
            field="**Critical business path:** none — CI test infrastructure only",
            lane=self.LANE_CARD,
            scope_files=("ci/pipelines.yml",),
            dod=(
                "- [ ] the lane runs in CI on the base branch and on every PR branch",
            ),
        )
        high = guide_card(
            "IMPL-2",
            NARROWING_CARD_FIELD,
            decision="Is this change intended?",
            wave=2,
        )
        self.assertEqual(self.errors(lane, record=self.CI_RECORD), [])
        self.assertEqual(
            self.errors(high, record=RUNNING),
            [
                "high-risk cards IMPL-2 need a first-wave running-app lane card because the target record's lane is not ci:"
            ],
        )

    def test_first_wave_lane_card_satisfies_high_risk_guide(self) -> None:
        high = guide_card(
            "IMPL-2",
            NARROWING_CARD_FIELD,
            decision="Is this change intended?",
            wave=2,
        )
        lane = guide_card(
            "IMPL-1",
            field="**Critical business path:** none — CI test infrastructure only",
            lane=self.LANE_CARD,
            decision="Enable CI and provide a PR token.",
            scope_files=("ci/pipelines.yml", "tests/e2e/"),
            dod=(
                "- [ ] the lane runs in CI on the base branch and on every PR branch",
            ),
        )
        self.assertEqual(self.errors(lane + "\n\n" + high, record=RUNNING), [])
        self.assertEqual(self.errors(high, record=NONE), [])
        self.assertEqual(self.errors(high, record=self.CI_RECORD), [])


def verification_report(
    *,
    path: str = "invoice",
    risk: str = "low",
    exercised_by: str = "lane case S15",
    state: str = "running app",
    recommendation: str = "✅ **Implementation complete**: all card checks passed",
    rows: tuple[str, ...] | None = None,
) -> str:
    content = rows or (
        f"| `docs/plumbrule/impl-guides/g.md#IMPL-1` | {path} | {risk} | {exercised_by} | {state} |",
    )
    return (
        "## Critical path exercise\n"
        "| Card | Critical business path | Risk | Exercised by | State |\n"
        "|---|---|---|---|---|\n"
        + "\n".join(content)
        + "\n\n## Recommendation\n\n"
        + recommendation
        + "\n"
    )


class VerificationErrorsTests(unittest.TestCase):
    GUIDE = guide(guide_card())

    def errors(self, report: str, guide_text: str | None = None) -> list[str]:
        return critical_paths.verification_errors(report, guide_text or self.GUIDE)

    def test_running_app_row_passes_and_all_none_guides_need_no_table(self) -> None:
        self.assertEqual(self.errors(verification_report()), [])
        no_path = guide(
            guide_card(field="**Critical business path:** none — logging only")
        )
        self.assertEqual(
            self.errors("## Recommendation\n\nNo path was measured.\n", no_path), []
        )

    def test_missing_table_and_missing_card_row_are_refused(self) -> None:
        self.assertEqual(
            self.errors("## Recommendation\n\nNo exercise table.\n"),
            ["IMPL-1: ## Critical path exercise table is missing"],
        )
        no_rows = (
            "## Critical path exercise\n"
            "| Card | Critical business path | Risk | Exercised by | State |\n"
            "|---|---|---|---|---|\n"
        )
        self.assertEqual(
            self.errors(no_rows),
            ["IMPL-1: critical path exercise row is missing"],
        )
        bad_columns = verification_report().replace(
            "| Card | Critical business path | Risk | Exercised by | State |",
            "| Card | Path | Risk | Evidence | State |",
        )
        self.assertEqual(
            self.errors(bad_columns),
            ["IMPL-1: ## Critical path exercise table columns are invalid"],
        )

    def test_path_and_risk_must_match_the_guide(self) -> None:
        self.assertEqual(
            self.errors(verification_report(path="voucher")),
            ["IMPL-1: Critical business path differs from its guide card"],
        )
        self.assertEqual(
            self.errors(verification_report(risk="high")),
            ["IMPL-1: Risk differs from its guide card"],
        )

    def test_unknown_state_and_empty_exercised_by_are_refused(self) -> None:
        self.assertEqual(
            self.errors(verification_report(state="local test")),
            ["IMPL-1: State 'local test' is not an allowed critical-path exercise"],
        )
        self.assertEqual(
            self.errors(verification_report(exercised_by="  ")),
            ["IMPL-1: Exercised by is empty"],
        )

    def test_unit_only_requires_its_distinct_verdict(self) -> None:
        self.assertEqual(
            self.errors(
                verification_report(
                    state=UNIT_ONLY,
                    exercised_by="tests/test_export.py",
                    recommendation="Unit test only.",
                )
            ),
            ["IMPL-1: unit-level-only row lacks the distinct recommendation verdict"],
        )
        self.assertEqual(
            self.errors(
                verification_report(
                    state=UNIT_ONLY,
                    exercised_by="tests/test_export.py",
                    recommendation=f"**{DISTINCT_VERDICT}**: IMPL-1",
                )
            ),
            [],
        )
        self.assertEqual(
            self.errors(
                verification_report(
                    state=UNIT_ONLY,
                    exercised_by="tests/test_export.py",
                    recommendation=f"⚠️ **{DISTINCT_VERDICT}**: IMPL-2",
                )
            ),
            ["IMPL-1: unit-level-only row lacks the distinct recommendation verdict"],
        )

    def test_unit_only_cannot_claim_implementation_complete(self) -> None:
        self.assertEqual(
            self.errors(
                verification_report(
                    state=UNIT_ONLY,
                    exercised_by="tests/test_export.py",
                    recommendation=f"⚠️ **{DISTINCT_VERDICT}**: IMPL-1\n✅ **Implementation complete**",
                )
            ),
            ["IMPL-1: unit-level-only row cannot claim Implementation complete"],
        )


def outcome_report(
    findings: tuple[tuple[str, str], ...] = (("docs/audits/x.md#OP-01", "achieved"),),
    coverage: tuple[tuple[str, str, str], ...] | None = (
        ("invoice", "stubs only", "tests/test_export.py"),
    ),
    *,
    include_table: bool = True,
) -> str:
    measurements = (
        "## Measurements\n"
        "| Finding | Class | Observable | Value at emission | Value now | Read how |\n"
        "|---|---|---|---|---|---|\n"
        + "\n".join(
            f"| `{finding}` | {state} | export status | 400 | 200 | lane case S15 |"
            for finding, state in findings
        )
    )
    if not include_table:
        return measurements + "\n"
    rows = "\n".join(
        f"| {path} | IMPL-1 | {measured_in} | {evidence} |"
        for path, measured_in, evidence in coverage or ()
    )
    return (
        measurements
        + "\n\n## Running-app coverage\n"
        + "| Critical business path | Cards | Measured in | Evidence |\n"
        + "|---|---|---|---|\n"
        + rows
        + "\n"
    )


class OutcomeErrorsTests(unittest.TestCase):
    GUIDE = guide(guide_card())

    def errors(self, report: str, guide_text: str | None = None) -> list[str]:
        return critical_paths.outcome_errors(report, guide_text or self.GUIDE)

    def test_achieved_on_stubs_only_is_refused(self) -> None:
        self.assertEqual(
            self.errors(outcome_report()),
            [
                "docs/audits/x.md#OP-01: achieved critical business path 'invoice' has no running app coverage"
            ],
        )

    def test_missing_coverage_table_and_missing_path_row_are_refused(self) -> None:
        self.assertEqual(
            self.errors(outcome_report(include_table=False)),
            [
                "docs/audits/x.md#OP-01: ## Running-app coverage table is missing for critical business path 'invoice'"
            ],
        )
        self.assertEqual(
            self.errors(outcome_report(coverage=())),
            ["critical business path 'invoice' has no running-app coverage row"],
        )
        bad_columns = outcome_report().replace(
            "| Critical business path | Cards | Measured in | Evidence |",
            "| Path | Cards | Measured in | Evidence |",
        )
        self.assertEqual(
            self.errors(bad_columns),
            [
                "critical business path 'invoice': ## Running-app coverage table columns are invalid"
            ],
        )

    def test_unknown_measured_in_and_empty_evidence_are_refused(self) -> None:
        self.assertEqual(
            self.errors(
                outcome_report(
                    findings=(("docs/audits/x.md#OP-01", "not read"),),
                    coverage=(("invoice", "local", "command"),),
                )
            ),
            ["coverage row 1: Measured in 'local' is not allowed"],
        )
        self.assertEqual(
            self.errors(
                outcome_report(
                    findings=(("docs/audits/x.md#OP-01", "not read"),),
                    coverage=(("invoice", "stubs only", "  "),),
                )
            ),
            ["coverage row 1: Evidence is empty"],
        )

    def test_not_read_on_stubs_and_achieved_with_running_app_pass(self) -> None:
        self.assertEqual(
            self.errors(
                outcome_report(
                    findings=(("docs/audits/x.md#OP-01", "not read"),),
                )
            ),
            [],
        )
        self.assertEqual(
            self.errors(
                outcome_report(
                    coverage=(
                        ("invoice", "stubs only", "tests/test_export.py"),
                        ("invoice", "running app", "lane case S15"),
                    ),
                )
            ),
            [],
        )

    def test_finding_refs_compare_across_artifact_roots(self) -> None:
        guide_text = guide(guide_card(source="docs/plumbrule/audits/x.md#OP-01"))
        self.assertEqual(
            self.errors(outcome_report(), guide_text),
            [
                "docs/audits/x.md#OP-01: achieved critical business path 'invoice' has no running app coverage"
            ],
        )

    def test_grouped_source_refs_each_receive_their_own_error(self) -> None:
        guide_text = guide(guide_card(source="docs/audits/x.md#{OP-01,OP-02}"))
        report = outcome_report(
            findings=(
                ("docs/audits/x.md#OP-01", "achieved"),
                ("docs/audits/x.md#OP-02", "achieved"),
            )
        )
        self.assertEqual(
            self.errors(report, guide_text),
            [
                "docs/audits/x.md#OP-01: achieved critical business path 'invoice' has no running app coverage",
                "docs/audits/x.md#OP-02: achieved critical business path 'invoice' has no running app coverage",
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
