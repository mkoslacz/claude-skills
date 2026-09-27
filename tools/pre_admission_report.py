"""The complete non-semantic refusal form, shared by preflight and publication.

The marker selects a grammar; it grants no admission, probe evidence or closure.
The lifecycle reader still owns source resolution, scope and cumulative outcomes.
"""

from __future__ import annotations

import json
import re
from collections.abc import Mapping

from markdown_it import MarkdownIt
from markdown_it.rules_block.table import escapedSplit

from tools.protected_runtime_record import (
    PRE_ADMISSION_SCHEMA,
    RECEIPT_FIELDS,
    RECORD_FIELDS,
)

TITLE = "# Implementation Verification Report"
MARKER = f"`{PRE_ADMISSION_SCHEMA}`"
MARKER_LINE = f"- **Protected admission:** {MARKER}"
MOMENT = "## Verification moment"
HANDOFF = "## Handoff"
TABLES = {
    "## Card verification": ("Card", "Outcome", "Evidence"),
    "## Probe results": (
        "Probe",
        "Card",
        "Target",
        "Payload (old → new)",
        "Command",
        "Verdict",
        "Reddened (set difference)",
    ),
    "## Falsifiability samples": (
        "Card",
        "`A`",
        "Sampled",
        "Mutation (old → new)",
        "Reddened (set difference)",
        "Restored",
    ),
}
SAMPLE_CELLS = (
    "not measured — pre-admission blocked",
    "0 — card walk forbidden before semantic verification",
    "—",
    "—",
    "—",
)


def _canonical_source_tuple(value: str) -> bool:
    """Keep three ordered literal paths, using the lifecycle reader's roots."""
    from tools.report_preflight import _guard

    guard = _guard()
    member = rf"`(?:{guard.ARTIFACT_PATH_PART}[^`]+\.md|none)`"
    if re.fullmatch(rf"{member}(?:, {member}){{2}}", value) is None:
        return False
    return all(
        path == "none" or guard._safe_staged_path(path) is None
        for path in re.findall(r"`([^`]+)`", value)
    )


def _field_pattern(label: str) -> re.Pattern[str]:
    return re.compile(rf"^\s*-\s+\*\*{re.escape(label)}:?\*\*\s*(?P<value>.*)$", re.I)


def _field_values(lines: list[str], label: str) -> list[str]:
    pattern = _field_pattern(label)
    return [match["value"] for line in lines if (match := pattern.match(line))]


def selects_pre_admission_blocked_form(text: str) -> bool:
    """Only the reader-visible Verification moment field selects this grammar."""
    from tools.report_preflight import _section, _visible

    return MARKER in _field_values(
        _section(_visible(text), MOMENT), "Protected admission"
    )


def has_direct_admission_json(text: str) -> bool:
    """Recognize inline, escaped or fenced direct records, irrespective of visibility."""
    decoder = json.JSONDecoder()
    offset = 0
    while (start := text.find("{", offset)) != -1:
        try:
            value, _end = decoder.raw_decode(text[start:])
        except json.JSONDecodeError:
            value = None
        if isinstance(value, Mapping) and value.get("schema") in {
            "direct-protected-admission-v1",
            "direct-protected-admission-v2",
        }:
            return True
        offset = start + 1
    return False


def _table_rows(
    lines: list[str], heading: str, errors: list[str]
) -> list[tuple[str, ...]]:
    """One parser-recognized table with exact raw cell counts and no surrounding prose."""
    from tools.report_preflight import _section

    section = _section(lines, heading)
    tables = [
        token
        for token in MarkdownIt("commonmark").enable("table").parse("\n".join(section))
        if token.type == "table_open" and token.level == 0 and token.map is not None
    ]
    prefix = f"pre-admission blocked {heading[3:]}"
    if lines.count(heading) != 1 or len(tables) != 1:
        errors.append(f"{prefix} table is malformed")
        return []
    assert tables[0].map is not None
    start, end = tables[0].map
    if any(
        line.strip() for index, line in enumerate(section) if not start <= index < end
    ):
        errors.append(f"{prefix} contains prose outside its table")

    def cells(line: str) -> tuple[str, ...]:
        values = escapedSplit(line.strip())
        if values and not values[0]:
            values.pop(0)
        if values and not values[-1]:
            values.pop()
        return tuple(value.strip() for value in values)

    columns = cells(section[start])
    rows = [cells(line) for line in section[start + 2 : end]]
    if columns != TABLES[heading] or any(
        len(row) != len(columns) or not all(row) for row in rows
    ):
        errors.append(f"{prefix} table is malformed")
        return []
    return rows


def pre_admission_blocked_report_errors(
    text: str,
    *,
    require_missing_coordinate: bool = True,
    require_receipt_call: bool = True,
    expected_card_outcome: str = "not checked",
) -> list[str]:
    """Validate the whole canonical refusal, never only the selector marker.

    The two optional coordinates support immutable legacy publication readers;
    editable public preflight always requires both.
    """
    from tools.report_preflight import _section, _visible

    lines = _visible(text)
    errors: list[str] = []
    first_section = next(
        (i for i, line in enumerate(lines) if line.startswith("## ")), len(lines)
    )
    if [line for line in lines[:first_section] if line.strip()] != [TITLE]:
        errors.append("pre-admission blocked report preamble is not canonical")
    moment = _section(lines, MOMENT)
    marker_lines = [
        line.strip()
        for line in lines
        if re.match(r"^\s*-\s+\*\*Protected admission", line, re.I)
    ]
    if (
        _field_values(lines, "Protected admission") != [MARKER]
        or _field_values(moment, "Protected admission") != [MARKER]
        or marker_lines != [MARKER_LINE]
    ):
        errors.append(
            "pre-admission block must have one exact Protected admission marker in Verification moment"
        )
    headings = [line for line in lines if line.startswith("## ")]
    allowed = {MOMENT, HANDOFF, *TABLES}
    if (
        set(headings) != allowed
        or len(headings) != len(allowed)
        or any(re.match(r"^#{3,6}(?:\s|$)", line) for line in lines)
    ):
        errors.append("pre-admission blocked report contains a disallowed heading")
    if "## Protected independent admission" in lines:
        errors.append("pre-admission blocked report contains direct-admission section")
    if has_direct_admission_json(text):
        errors.append("pre-admission blocked report contains direct-admission JSON")
    commits = _field_values(moment, "Commit")
    if len(commits) != 1 or not re.fullmatch(
        r"`[0-9a-f]{40}`(?:\s+—\s+\S(?:.*\S)?)?", commits[0]
    ):
        errors.append("pre-admission blocked report has no exact full Commit")
    patterns = [
        _field_pattern(label)
        for label in (
            "Commit",
            "Protected admission",
            "Missing admission coordinate",
            "Receipt-producing launch call",
        )
    ]
    if any(
        line.strip() and not any(pattern.match(line) for pattern in patterns)
        for line in moment
    ):
        errors.append(
            "pre-admission blocked Verification moment contains a noncanonical field"
        )
    for label, required in (
        ("Missing admission coordinate", require_missing_coordinate),
        ("Receipt-producing launch call", require_receipt_call),
    ):
        values = _field_values(moment, label)
        if required and (len(values) != 1 or not re.fullmatch(r"`[^`]+`", values[0])):
            errors.append(
                f"pre-admission blocked Verification moment requires exactly one {label} field"
            )
        elif (
            values
            and label == "Missing admission coordinate"
            and values[0].strip("`") not in RECORD_FIELDS | RECEIPT_FIELDS
        ):
            errors.append(
                "pre-admission blocked Verification moment names an unknown direct-admission key"
            )
        elif required and values and not values[0].strip("` "):
            errors.append(
                "pre-admission blocked Verification moment launch call is blank"
            )

    cards = _table_rows(lines, "## Card verification", errors)
    blocked_cards = tuple(row[0] for row in cards)
    if not cards:
        errors.append("pre-admission blocked Card verification table is empty")
    if any(row[1] != expected_card_outcome for row in cards):
        errors.append(
            f"pre-admission blocked Card verification outcomes are not all `{expected_card_outcome}`"
        )
    if len(set(blocked_cards)) != len(blocked_cards):
        errors.append("pre-admission blocked Card verification has duplicate cards")
    if any(row[2] != "Admission facts unavailable." for row in cards):
        errors.append(
            "pre-admission blocked Card verification Evidence is not canonical"
        )
    if _table_rows(lines, "## Probe results", errors):
        errors.append("pre-admission blocked report has Probe results rows")
    samples = _table_rows(lines, "## Falsifiability samples", errors)
    if not samples:
        errors.append("pre-admission blocked Falsifiability samples table is empty")
    if tuple(row[0] for row in samples) != blocked_cards:
        errors.append(
            "pre-admission blocked Falsifiability samples do not match blocked cards"
        )
    if any(row[1:] != SAMPLE_CELLS for row in samples):
        errors.append("pre-admission blocked Falsifiability samples are not canonical")
    fields = []
    for line in _section(lines, HANDOFF):
        if not line.strip():
            continue
        match = re.fullmatch(
            r"\s*-\s+(Source|Scope|State|Evidence|Next):\s*(.+?)\s*", line
        )
        if match is None:
            errors.append("pre-admission blocked Handoff contains noncanonical content")
        else:
            fields.append((match[1], match[2]))
    if tuple(name for name, _value in fields) != (
        "Source",
        "Scope",
        "State",
        "Evidence",
        "Next",
    ):
        errors.append("pre-admission blocked Handoff fields are not canonical")
    handoff_values = dict(fields)
    for label, expected in (
        ("Scope", ", ".join(blocked_cards)),
        ("State", "`blocked`"),
        ("Evidence", MARKER),
        ("Next", "direct protected admission required"),
    ):
        if handoff_values.get(label) != expected:
            suffix = "not exactly blocked" if label == "State" else "not canonical"
            errors.append(f"pre-admission blocked Handoff {label} is {suffix}")
    if not _canonical_source_tuple(handoff_values.get("Source", "")):
        errors.append("pre-admission blocked Handoff Source is not canonical")
    if re.search(r"\bIV-[0-9A-Za-z][0-9A-Za-z._-]*\b", "\n".join(lines)):
        errors.append("pre-admission blocked report emits IV")
    return errors
