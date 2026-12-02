#!/usr/bin/env python3
"""Read, refuse and render a repository's critical-path record.

`docs/plumbrule/critical-paths.md` describes which business paths a repository has, how
its application starts, and whether a running-app lane exists. It is a repository
description, not lifecycle state. Every reader here is pure text over reader-visible lines
(`report_preflight._visible`), so a fenced, quoted, commented or struck example is never
read, and none calls Git. `references/critical-paths.md` owns the rule text; the
`skeleton` CLI prints its `## Repository record` section beside the skeleton it renders.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

RECORD_PATH = "docs/plumbrule/critical-paths.md"
REFERENCE = Path(__file__).resolve().parents[1] / "references" / "critical-paths.md"
RECORD_SECTION = "## Repository record"
ROLE_SECTIONS: dict[str, tuple[str, ...]] = {
    "planner": ("## Card field", "## Running-app lane in CI"),
    "writer": ("## Writer duties",),
    "verifier": ("## Verification",),
    "outcome": ("## Outcome",),
}
PATHS_HEADING = "## Critical business paths"
KNOWN_ISSUES_HEADING = "## Known Issues & Tech Debt"

APPLICATION = "**Running application:**"
LANE = "**Running-app lane:**"
CI = "**CI:**"
FIELDS = (APPLICATION, LANE, CI)
FILL = "{{FILL:"
DASH = "—"
NONE_PREFIX = "none " + DASH + " "
NOT_APPLICABLE = "not applicable"
LANE_IN_CI = "ci:"

COLUMNS = ("Path", "Entry points", "Callers", "Flow")
FLOWS = ("money", "document", "booking", "access", "other")
NON_CLICKABLE_MARKS = ("cron", "cli", "callback", "partner")
CI_PATTERNS = (
    ".github/workflows/*.yml",
    ".github/workflows/*.yaml",
    ".gitlab-ci.yml",
    "bitbucket-pipelines.yml",
    "Jenkinsfile",
    ".circleci/config.yml",
    "azure-pipelines.yml",
)

LANE_GRAMMARS = (
    re.compile(r"ci: `[^`]+` job `[^`]+` " + DASH + r" entry `[^`]+`"),
    re.compile(r"local only: `[^`]+` " + DASH + r" \S.*"),
    re.compile(r"absent"),
    re.compile(NOT_APPLICABLE),
)
CI_GRAMMAR = re.compile(r"[^`:\s][^`:]*: `[^`]+`(?:, `[^`]+`)*")
NONE_VALUE = re.compile(r"none\b", re.IGNORECASE)
CALLER_EVIDENCE = re.compile(r"\S+:\d+(?:\s|$)")
HEADING = re.compile(r"(#{1,6})\s")
ENTRY_MARK = re.compile(r"\s\(([^()]+)\)$")
CARD_HEADING = re.compile(r"### (IMPL-\d+):")
CELL_SEPARATOR = re.compile(r"(?<!\\)\|")
TABLE_RULE_CELL = re.compile(r":?-+:?")
HIGH_IMPACT = re.compile(r"\bhigh\b", re.IGNORECASE)
LIST_SEPARATOR = ", "
CARD_PATH_FIELD = "**Critical business path:**"
CARD_LINE = re.compile(
    r"(?P<paths>[^;]+); class: (?P<class>[^;]*); risk: (?P<risk>[^;]*); "
    r"callers: (?P<callers>.*?); narrowing: (?P<narrowing>.*)"
)
NONE_CARD_LINE = re.compile(r"none " + DASH + r" (?P<reason>\S.*)")
CARD_LANE_LINE = re.compile(r"`(?P<file>[^`]+)` job `(?P<job>[^`]+)`")
CARD_WAVE = re.compile(r"\*\*Wave:\*\*\s*(\d+)")
CARD_ID = re.compile(r"IMPL-\d+")
RUNNING_APP_PROOF = re.compile(r"(?i)exercised in the running app:\s*(?P<value>\S.*)")
NOT_E2E_FIELD = "**Not E2E-verified:**"
DECISION_FIELD = "**Decision needed:**"
VERIFICATION_COLUMNS = (
    "Card",
    "Critical business path",
    "Risk",
    "Exercised by",
    "State",
)
OUTCOME_COLUMNS = ("Critical business path", "Cards", "Measured in", "Evidence")


@dataclass(frozen=True)
class EntryPoint:
    text: str
    mark: str | None

    @property
    def clickable(self) -> bool:
        return self.mark is None


@dataclass(frozen=True)
class CriticalPath:
    name: str
    entry_points: tuple[EntryPoint, ...]
    callers: tuple[str, ...]
    flow: str


@dataclass(frozen=True)
class CardField:
    identifier: str
    raw: str | None
    paths: tuple[str, ...] = ()
    none_reason: str | None = None
    classification: str | None = None
    class_reason: str | None = None
    risk: str | None = None
    callers: tuple[str, ...] = ()
    unknown_callers: str | None = None
    narrowing: str | None = None
    running_app_proof: str | None = None
    not_e2e_verified: str | None = None


# --- shared text readers ---------------------------------------------------------------


def visible_lines(text: str) -> list[str]:
    from tools.report_preflight import _visible

    return _visible(text)


def _heading_level(line: str) -> int | None:
    match = HEADING.match(line)
    return len(match.group(1)) if match else None


def _body_after(lines: Sequence[str], index: int) -> list[str]:
    level = _heading_level(lines[index]) or 0
    body: list[str] = []
    for line in lines[index + 1 :]:
        found = _heading_level(line)
        if found is not None and found <= level:
            break
        body.append(line)
    return body


def _section_lines(lines: Sequence[str], heading: str) -> list[str]:
    for index, line in enumerate(lines):
        if line.rstrip() == heading:
            return _body_after(lines, index)
    return []


def _field_values(lines: Sequence[str], label: str) -> list[str]:
    return [line[len(label) :].strip() for line in lines if line.startswith(label)]


def _cells(row: str) -> list[str]:
    inner = row[1:-1] if row.endswith("|") and not row.endswith("\\|") else row[1:]
    return [cell.strip() for cell in CELL_SEPARATOR.split(inner)]


def _table_rows(lines: Sequence[str]) -> list[dict[str, str]]:
    header: list[str] | None = None
    rows: list[dict[str, str]] = []
    for line in lines:
        stripped = line.strip()
        if not stripped.startswith("|"):
            if header is not None:
                break
            continue
        cells = _cells(stripped)
        if header is None:
            header = cells
        elif not all(TABLE_RULE_CELL.fullmatch(cell) for cell in cells):
            padded = cells + [""] * (len(header) - len(cells))
            rows.append(dict(zip(header, padded, strict=False)))
    return rows


def field_values(text: str, label: str) -> list[str]:
    """Every value of a labelled field (`**CI:** value`), one per visible line."""
    return _field_values(visible_lines(text), label)


def section(text: str, heading: str) -> list[str]:
    """The visible lines under `heading`, ending at the next heading of its level or higher."""
    return _section_lines(visible_lines(text), heading)


def table_rows(text: str, heading: str) -> list[dict[str, str]]:
    """The rows of the first pipe table under `heading`, keyed by its header cells."""
    return _table_rows(section(text, heading))


def card_blocks(text: str) -> list[tuple[str, list[str]]]:
    """A guide's `### IMPL-n:` card blocks in order; each block's lines begin with its heading."""
    lines = visible_lines(text)
    return [
        (match.group(1), [line, *_body_after(lines, index)])
        for index, line in enumerate(lines)
        if (match := CARD_HEADING.match(line))
    ]


def _card_field(identifier: str, block: list[str]) -> CardField:
    values = _field_values(block, CARD_PATH_FIELD)
    value = values[0] if values else None
    proof = next(
        (
            found["value"].strip()
            for line in _section_lines(block, "#### Definition of Done")
            if (found := RUNNING_APP_PROOF.search(line)) is not None
        ),
        None,
    )
    not_e2e = next(
        (
            reason.strip()
            for reason in _field_values(block, NOT_E2E_FIELD)
            if reason.strip()
        ),
        None,
    )
    if value is None:
        return CardField(
            identifier,
            None,
            running_app_proof=proof,
            not_e2e_verified=not_e2e,
        )
    raw = f"{CARD_PATH_FIELD} {value}"
    if (none_line := NONE_CARD_LINE.fullmatch(value)) is not None:
        return CardField(
            identifier,
            raw,
            none_reason=none_line["reason"].strip(),
            running_app_proof=proof,
            not_e2e_verified=not_e2e,
        )
    match = CARD_LINE.fullmatch(value)
    if match is None:
        return CardField(
            identifier,
            raw,
            running_app_proof=proof,
            not_e2e_verified=not_e2e,
        )
    class_parts = match["class"].strip().partition(f" {DASH} ")
    caller_text = match["callers"].strip()
    unknown_callers = None
    unknown = re.search(r"(?:,\s*)?unknown:\s*(.*)$", caller_text)
    if unknown is not None:
        unknown_callers = unknown[1].strip() or None
        caller_text = caller_text[: unknown.start()].strip(" ,")
    return CardField(
        identifier=identifier,
        raw=raw,
        paths=tuple(
            path.strip() for path in match["paths"].split(", ") if path.strip()
        ),
        classification=class_parts[0].strip(),
        class_reason=class_parts[2].strip() if class_parts[1] else "",
        risk=match["risk"].strip(),
        callers=tuple(
            caller.strip() for caller in caller_text.split(",") if caller.strip()
        ),
        unknown_callers=unknown_callers,
        narrowing=match["narrowing"].strip(),
        running_app_proof=proof,
        not_e2e_verified=not_e2e,
    )


def card_fields(guide: str) -> list[CardField]:
    """The parsed critical-business-path field and running-app proof for each card."""
    return [_card_field(identifier, block) for identifier, block in card_blocks(guide)]


def context_block(role: str, guide: str, record: str | None = None) -> str:
    """Return the role's reference sections when its critical-path trigger holds."""
    if role not in ROLE_SECTIONS:
        raise ValueError(f"unknown role: {role}")
    if role == "planner":
        if _record_has_no_application(record):
            return ""
    elif not any(
        field.raw is not None and field.none_reason is None
        for field in card_fields(guide)
    ):
        return ""

    lines = REFERENCE.read_text(encoding="utf-8").splitlines(keepends=True)
    blocks: list[str] = []
    for heading in ROLE_SECTIONS[role]:
        start = next(
            (
                index
                for index, line in enumerate(lines)
                if line.rstrip("\r\n") == heading
            ),
            None,
        )
        if start is None:
            continue
        end = len(lines)
        for index in range(start + 1, len(lines)):
            level = _heading_level(lines[index].rstrip("\r\n"))
            if level is not None and level <= 2:
                end = index
                break
        blocks.append("".join(lines[start:end]))
    return "".join(blocks)


# --- the repository record -------------------------------------------------------------


def _items(cell: str) -> list[str]:
    return [item.strip() for item in cell.split(LIST_SEPARATOR) if item.strip()]


def _entry_point(item: str) -> EntryPoint:
    text = item.replace("`", "").strip()
    match = ENTRY_MARK.search(text)
    if match is None:
        return EntryPoint(text, None)
    return EntryPoint(text[: match.start()].strip(), match.group(1).strip())


def _critical_path(row: dict[str, str]) -> CriticalPath:
    return CriticalPath(
        name=row.get("Path", ""),
        entry_points=tuple(
            _entry_point(item) for item in _items(row.get("Entry points", ""))
        ),
        callers=tuple(item.replace("`", "") for item in _items(row.get("Callers", ""))),
        flow=row.get("Flow", ""),
    )


def record_paths(text: str) -> list[CriticalPath]:
    """The parsed `## Critical business paths` rows of a record."""
    rows = _table_rows(_section_lines(visible_lines(text), PATHS_HEADING))
    return [_critical_path(row) for row in rows]


def _record_has_no_application(record: str | None) -> bool:
    if record is None:
        return False
    values = field_values(record, APPLICATION)
    return len(values) == 1 and _is_none_with_reason(values[0])


def _decision_needed(block: list[str]) -> bool:
    return any(value.strip() for value in _field_values(block, DECISION_FIELD))


def _scope_files(block: list[str]) -> set[str]:
    files: set[str] = set()
    for line in _section_lines(block, "#### Scope"):
        match = re.match(r"\s*[-*]\s+(?:Files|New files):\s*(.*)$", line)
        if match is not None:
            files.update(re.findall(r"`([^`]+)`", match[1]))
    return files


def card_errors(guide: str, record: str | None = None) -> list[str]:
    """Refuse malformed or incomplete card fields and running-app lane cards."""
    blocks = card_blocks(guide)
    fields = [_card_field(identifier, block) for identifier, block in blocks]
    no_application = _record_has_no_application(record)
    application_record = record is not None and not no_application
    needs_field = not no_application
    listed_paths = (
        {path.name for path in record_paths(record)}
        if application_record and record is not None
        else set()
    )
    errors: list[str] = []
    lane_cards: list[tuple[str, bool]] = []
    high_risk_cards: list[str] = []

    for (identifier, block), field in zip(blocks, fields, strict=True):
        values = _field_values(block, CARD_PATH_FIELD)
        if not values and needs_field:
            errors.append(f"{identifier}: missing {CARD_PATH_FIELD}")
        elif len(values) > 1:
            errors.append(
                f"{identifier}: {CARD_PATH_FIELD} appears {len(values)} times"
            )

        if values:
            raw = values[0]
            if raw.startswith("none"):
                if field.none_reason is None:
                    errors.append(
                        f"{identifier}: {CARD_PATH_FIELD} is outside its grammar"
                    )
            else:
                match = CARD_LINE.fullmatch(raw)
                if match is None:
                    errors.append(
                        f"{identifier}: {CARD_PATH_FIELD} is outside its grammar"
                    )
                else:
                    if not field.paths or any(
                        path.casefold() == "none" for path in field.paths
                    ):
                        errors.append(
                            f"{identifier}: {CARD_PATH_FIELD} is outside its grammar"
                        )
                    if field.classification not in {"A", "B", "C"}:
                        errors.append(
                            f"{identifier}: class {field.classification!r} is not A, B or C"
                        )
                    if not field.class_reason:
                        errors.append(f"{identifier}: class has no reason")
                    if field.risk not in {"high", "medium", "low"}:
                        errors.append(
                            f"{identifier}: risk {field.risk!r} is not high, medium or low"
                        )
                    if field.classification == "C" and field.risk in {"medium", "low"}:
                        errors.append(f"{identifier}: class C requires high risk")
                    if field.risk == "low" and field.classification in {"B", "C"}:
                        errors.append(
                            f"{identifier}: low risk is only allowed for class A"
                        )
                    if (
                        field.narrowing != "no"
                        and re.fullmatch(
                            r"yes " + DASH + r" \S.*", field.narrowing or ""
                        )
                        is None
                    ):
                        errors.append(
                            f"{identifier}: {CARD_PATH_FIELD} is outside its grammar"
                        )
                    elif field.narrowing is not None and field.narrowing.startswith(
                        "yes"
                    ):
                        if field.classification != "C" or field.risk != "high":
                            errors.append(
                                f"{identifier}: narrowing requires class C at high risk"
                            )
                        if not _decision_needed(block):
                            errors.append(
                                f"{identifier}: narrowing requires {DECISION_FIELD}"
                            )
                    caller_text = match["callers"].strip()
                    if (
                        not CALLER_EVIDENCE.search(caller_text)
                        and not field.unknown_callers
                    ):
                        errors.append(
                            f"{identifier}: callers has neither a path:line caller nor an unknown: part"
                        )
                    if field.paths and not (
                        field.running_app_proof or field.not_e2e_verified
                    ):
                        errors.append(
                            f"{identifier}: path card has no running-app proof or {NOT_E2E_FIELD} reason"
                        )
                    if application_record:
                        errors.extend(
                            f"{identifier}: critical business path {path!r} is not listed in the target record"
                            for path in field.paths
                            if path not in listed_paths
                        )

        lane_values = _field_values(block, LANE)
        if lane_values:
            wave_one = any(
                (wave := CARD_WAVE.fullmatch(line)) is not None and wave[1] == "1"
                for line in block
            )
            lane_cards.append((identifier, wave_one))
            if len(lane_values) > 1:
                errors.append(f"{identifier}: {LANE} appears {len(lane_values)} times")
            lane_match = CARD_LANE_LINE.fullmatch(lane_values[0])
            if lane_match is None:
                errors.append(f"{identifier}: {LANE} is outside its grammar")
            else:
                ci_file = lane_match["file"]
                if ci_file not in _scope_files(block):
                    errors.append(
                        f"{identifier}: running-app lane CI file {ci_file!r} is absent from Scope"
                    )
                definition = " ".join(
                    _section_lines(block, "#### Definition of Done")
                ).split()
                if (
                    "the lane runs in CI on the base branch and on every PR branch"
                    not in " ".join(definition)
                ):
                    errors.append(
                        f"{identifier}: Definition of Done omits the running-app CI branch check"
                    )
                ci_values = field_values(record, CI) if record is not None else []
                no_ci = (
                    record is None
                    or not ci_values
                    or _is_none_with_reason(ci_values[0])
                )
                if no_ci and not _decision_needed(block):
                    errors.append(
                        f"{identifier}: no-CI running-app lane needs {DECISION_FIELD}"
                    )

        if field.risk == "high":
            high_risk_cards.append(identifier)

    if application_record:
        lane_values = field_values(record or "", LANE)
        lane_is_in_ci = bool(lane_values and lane_values[0].startswith(LANE_IN_CI))
        if (
            high_risk_cards
            and not lane_is_in_ci
            and not any(wave_one for _, wave_one in lane_cards)
        ):
            errors.append(
                "high-risk cards "
                + ", ".join(high_risk_cards)
                + " need a first-wave running-app lane card because the target record's lane is not ci:"
            )
    return errors


def _table_present(text: str, heading: str) -> bool:
    lines = visible_lines(text)
    return any(line.strip().startswith("|") for line in _section_lines(lines, heading))


def _table_columns(text: str, heading: str) -> tuple[str, ...]:
    lines = _section_lines(visible_lines(text), heading)
    first = next((line.strip() for line in lines if line.strip().startswith("|")), "")
    return tuple(_cells(first)) if first else ()


def _row_card_id(value: str) -> str:
    match = CARD_ID.search(value)
    return match[0] if match else ""


def verification_errors(report: str, guide: str) -> list[str]:
    """Check the exercise table and distinct verdict for path-bearing guide cards."""
    due = [field for field in card_fields(guide) if field.paths]
    if not due:
        return []
    heading = "## Critical path exercise"
    if heading not in visible_lines(report) or not _table_present(report, heading):
        return [f"{field.identifier}: {heading} table is missing" for field in due]
    if _table_columns(report, heading) != VERIFICATION_COLUMNS:
        return [
            f"{field.identifier}: {heading} table columns are invalid" for field in due
        ]
    rows = table_rows(report, heading)
    by_card: dict[str, list[dict[str, str]]] = {}
    for row in rows:
        identifier = _row_card_id(row.get("Card", ""))
        if identifier:
            by_card.setdefault(identifier, []).append(row)
    recommendation = "\n".join(section(report, "## Recommendation"))
    unit_only = "unit level only " + DASH + " critical path not exercised"
    unit_verdict = re.compile(
        r"(?:⚠️\s+)?\*\*Verified at unit level only "
        + DASH
        + r" critical path not exercised\*\*:\s*([^\n]+)"
    )
    errors: list[str] = []
    for field in due:
        card_rows = by_card.get(field.identifier, [])
        if not card_rows:
            errors.append(f"{field.identifier}: critical path exercise row is missing")
            continue
        if len(card_rows) > 1:
            errors.append(
                f"{field.identifier}: critical path exercise has {len(card_rows)} rows"
            )
            continue
        row = card_rows[0]
        expected_path = ", ".join(field.paths)
        if row.get("Critical business path", "").strip() != expected_path:
            errors.append(
                f"{field.identifier}: Critical business path differs from its guide card"
            )
        if row.get("Risk", "").strip() != (field.risk or ""):
            errors.append(f"{field.identifier}: Risk differs from its guide card")
        state = row.get("State", "").strip()
        if state not in {"running app", unit_only}:
            errors.append(
                f"{field.identifier}: State {state!r} is not an allowed critical-path exercise"
            )
        if not row.get("Exercised by", "").strip():
            errors.append(f"{field.identifier}: Exercised by is empty")
        if state == unit_only:
            verdict_cards = [
                CARD_ID.findall(match[1])
                for match in unit_verdict.finditer(recommendation)
            ]
            if not any(field.identifier in cards for cards in verdict_cards):
                errors.append(
                    f"{field.identifier}: unit-level-only row lacks the distinct recommendation verdict"
                )
            if "Implementation complete" in recommendation:
                errors.append(
                    f"{field.identifier}: unit-level-only row cannot claim Implementation complete"
                )
    return errors


def outcome_errors(report: str, guide: str) -> list[str]:
    """Require running-app coverage before an achieved finding claims its effect."""
    from tools import report_preflight
    from tools.lifecycle_paths import canonical_ref

    paths_by_finding: dict[str, set[str]] = {}
    for (_identifier, block), field in zip(
        card_blocks(guide), card_fields(guide), strict=True
    ):
        if not field.paths:
            continue
        refs = report_preflight._guard()._card_source_refs(block, [])
        for ref in refs:
            paths_by_finding.setdefault(canonical_ref(ref), set()).update(field.paths)

    measured_paths: dict[str, list[tuple[str, str]]] = {}
    for row in table_rows(report, "## Measurements"):
        refs = re.findall(r"docs/[^`\s|]+\.md#[A-Z]+-\d+", row.get("Finding", ""))
        for ref in refs:
            for path in paths_by_finding.get(canonical_ref(ref), set()):
                measured_paths.setdefault(path, []).append(
                    (ref, row.get("Class", "").strip())
                )
    if not measured_paths:
        return []

    heading = "## Running-app coverage"
    if heading not in visible_lines(report) or not _table_present(report, heading):
        return [
            f"{ref}: {heading} table is missing for critical business path {path!r}"
            for path, findings in measured_paths.items()
            for ref, _state in findings
        ]
    if _table_columns(report, heading) != OUTCOME_COLUMNS:
        return [
            f"critical business path {path!r}: {heading} table columns are invalid"
            for path in measured_paths
        ]
    coverage_rows = table_rows(report, heading)
    by_path: dict[str, list[dict[str, str]]] = {}
    errors: list[str] = []
    for number, row in enumerate(coverage_rows, start=1):
        path = row.get("Critical business path", "").strip()
        measured_in = row.get("Measured in", "").strip()
        if measured_in not in {"running app", "stubs only"}:
            errors.append(
                f"coverage row {number}: Measured in {measured_in!r} is not allowed"
            )
        if not row.get("Evidence", "").strip():
            errors.append(f"coverage row {number}: Evidence is empty")
        by_path.setdefault(path, []).append(row)
    for path, findings in measured_paths.items():
        rows = by_path.get(path, [])
        if not rows:
            errors.append(
                f"critical business path {path!r} has no running-app coverage row"
            )
            continue
        running_app = any(
            row.get("Measured in", "").strip() == "running app" for row in rows
        )
        if not running_app:
            errors.extend(
                f"{ref}: achieved critical business path {path!r} has no running app coverage"
                for ref, state in findings
                if state == "achieved"
            )
    return errors


def _is_none_with_reason(value: str) -> bool:
    return value.startswith(NONE_PREFIX) and bool(value[len(NONE_PREFIX) :].strip())


def _row_errors(number: int, row: dict[str, str]) -> list[str]:
    errors: list[str] = []
    name = row.get("Path") or f"row {number}"
    errors.extend(
        f"path {name}: the {column} cell is empty"
        for column in COLUMNS
        if not row.get(column, "").strip()
    )
    parsed = _critical_path(row)
    errors.extend(
        f"path {name}: caller {caller!r} carries no path:line evidence"
        for caller in parsed.callers
        if not CALLER_EVIDENCE.match(caller)
    )
    if parsed.flow and parsed.flow not in FLOWS:
        errors.append(
            f"path {name}: flow {parsed.flow!r} is not one of {', '.join(FLOWS)}"
        )
    errors.extend(
        f"path {name}: entry point {entry.text!r} carries the unknown mark ({entry.mark})"
        for entry in parsed.entry_points
        if entry.mark is not None and entry.mark not in NON_CLICKABLE_MARKS
    )
    return errors


def record_errors(text: str) -> list[str]:
    """Every defect of a critical-path record, one error each; `[]` means complete."""
    lines = visible_lines(text)
    errors = [
        f"an unfilled {FILL} marker is left: {line.strip()}"
        for line in lines
        if FILL in line
    ]
    values: dict[str, str] = {}
    for label in FIELDS:
        found = _field_values(lines, label)
        if not found:
            errors.append(f"{label} is missing")
        elif len(found) > 1:
            errors.append(
                f"{label} appears {len(found)} times; the record carries it once"
            )
        elif not found[0]:
            errors.append(f"{label} has no value")
        elif FILL not in found[0]:
            values[label] = found[0]

    runs: bool | None = None
    application = values.get(APPLICATION)
    if application is not None:
        runs = not NONE_VALUE.match(application)
        if not runs and not _is_none_with_reason(application):
            errors.append(
                f"{APPLICATION} none names no reason: write none {DASH} {{reason}}"
            )

    lane = values.get(LANE)
    if lane is not None:
        if not any(grammar.fullmatch(lane) for grammar in LANE_GRAMMARS):
            errors.append(f"{LANE} {lane!r} is outside its grammar")
        elif runs is False and lane != NOT_APPLICABLE:
            errors.append(
                f"{LANE} is {NOT_APPLICABLE} for a none application, not {lane!r}"
            )
        elif runs is True and lane == NOT_APPLICABLE:
            errors.append(
                f"{LANE} {NOT_APPLICABLE} stands beside a running application"
            )

    ci = values.get(CI)
    if ci is not None and not (CI_GRAMMAR.fullmatch(ci) or _is_none_with_reason(ci)):
        errors.append(f"{CI} {ci!r} is outside its grammar")

    rows = _table_rows(_section_lines(lines, PATHS_HEADING))
    if runs is True and not rows:
        errors.append(f"a running application lists no row under {PATHS_HEADING}")
    for number, row in enumerate(rows, start=1):
        errors.extend(_row_errors(number, row))
    return errors


def _ci_files(root: Path) -> list[str]:
    found: list[str] = []
    for pattern in CI_PATTERNS:
        for path in sorted(root.glob(pattern)):
            name = path.relative_to(root).as_posix()
            if path.is_file() and name not in found:
                found.append(name)
    return found


def record_skeleton(root: Path | str) -> str:
    """The record to fill: three fields as `{{FILL: …}}` markers and an empty path table."""
    found = _ci_files(Path(root))
    if found:
        ci = (
            "{{FILL: {system} running the files after the colon }}: "
            + LIST_SEPARATOR.join(f"`{name}`" for name in found)
        )
    else:
        ci = (
            f"{{{{FILL: none {DASH} searched {', '.join(CI_PATTERNS)}; "
            "or {system}: `{file}` }}"
        )
    return (
        "# Critical-path record\n\n"
        f"{APPLICATION} {{{{FILL: the one command that starts the application, "
        f"or none {DASH} {{reason}} }}}}\n"
        f"{LANE} {{{{FILL: ci: `{{file}}` job `{{job}}` {DASH} entry `{{command}}`; "
        f"local only: `{{command}}` {DASH} {{why not in CI}}; absent; "
        f"or {NOT_APPLICABLE} exactly when no application runs }}}}\n"
        f"{CI} {ci}\n\n"
        f"{PATHS_HEADING}\n\n"
        f"| {' | '.join(COLUMNS)} |\n"
        f"|{'---|' * len(COLUMNS)}\n"
    )


def _names_record_with_high_impact(root: Path, record: str) -> bool:
    claude = root / "CLAUDE.md"
    if not claude.is_file():
        return False
    known_issues = _section_lines(
        visible_lines(claude.read_text(encoding="utf-8")), KNOWN_ISSUES_HEADING
    )
    return any(record in line and HIGH_IMPACT.search(line) for line in known_issues)


def check(root: Path, record: str) -> list[str]:
    """`record_errors` of the record, plus the `CLAUDE.md` line a non-CI lane owes."""
    try:
        text = (root / record).read_text(encoding="utf-8")
    except OSError as error:
        return [f"{record}: cannot be read ({error.strerror or error})"]
    errors = record_errors(text)
    if errors:
        return errors
    lines = visible_lines(text)
    application = _field_values(lines, APPLICATION)[0]
    lane = _field_values(lines, LANE)[0]
    runs = not NONE_VALUE.match(application)
    if (
        runs
        and not lane.startswith(LANE_IN_CI)
        and not _names_record_with_high_impact(root, record)
    ):
        return [
            f"the running-app lane is {lane!r}, not {LANE_IN_CI}, and CLAUDE.md has no line "
            f"under {KNOWN_ISSUES_HEADING} naming {record} with impact high"
        ]
    return []


def _main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="critical_paths.py", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    checker = commands.add_parser(
        "check", help="refuse an incomplete critical-path record"
    )
    checker.add_argument("--root", type=Path, required=True)
    checker.add_argument("--record", required=True)
    skeleton = commands.add_parser(
        "skeleton", help="render the record to fill, then its rules"
    )
    skeleton.add_argument("--root", type=Path, required=True)
    arguments = parser.parse_args(argv)
    if arguments.command == "skeleton":
        rules = _section_lines(
            REFERENCE.read_text(encoding="utf-8").splitlines(), RECORD_SECTION
        )
        if not rules:
            print(f"{REFERENCE} has no {RECORD_SECTION} section", file=sys.stderr)
            return 1
        sys.stdout.write(record_skeleton(arguments.root))
        sys.stdout.write("\n" + "\n".join([RECORD_SECTION, *rules]).rstrip() + "\n")
        return 0
    errors = check(arguments.root, arguments.record)
    for error in errors:
        print(error, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(_main())
