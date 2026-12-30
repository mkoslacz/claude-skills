"""Mechanical draft checks and assembly, before semantic review or publication.

The supplied findings, readings, measurements and verdicts remain the author's.
This module never runs a Read how, launches a reviewer, commits, or closes work.
"""

from __future__ import annotations

import ast
import base64
import binascii
import html
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import warnings
from collections.abc import Container, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any, NoReturn, cast

from markdown_it import MarkdownIt

from tools import attempt_identity
from tools.durable_projection import (
    JSON_FENCE_RE,
    ProjectionRefused,
    SEVERITY_ABBREVIATIONS,
    SEVERITY_CELL_RE,
    _commit_is_ancestor,
    artifact_content_digest,
    extract_runtime_cost_receipt,
)
from tools.lifecycle_paths import _guard as _guard, canonical_ref
from tools.pre_admission_report import (
    pre_admission_blocked_report_errors,
    selects_pre_admission_blocked_form,
)
from tools.protected_runtime_record import (
    ENVELOPE_FIELDS,
    ProtectedAdmissionError,
    RuntimeCostReceiptError,
    _duplicate_free,
    _reject_constant,
    canonical_json,
    parse_canonical_json,
    produce_runtime_cost_receipt,
    validate_record,
    validate_record_bytes,
    validate_runtime_cost_receipt,
)
from tools.refusal_route import next_step, untail

SCHEMA = "mechanical-report-v1"
#: The lawful routes a refusal's `Next:` names (`tools/refusal_route.py`).
DRAFT_COMMAND = (
    "python3 <resolved-toolkit>/tools/round_close.py draft "
    "--facts <facts> --artifact-path <artifact-path>"
)
PREFLIGHT_COMMAND = (
    "python3 <resolved-toolkit>/tools/round_close.py preflight --draft <draft> "
    "--artifact-path <artifact-path> --role <role>"
)
BEFORE_VERIFIER_COMMAND = (
    "python3 <resolved-toolkit>/tools/round_close.py preflight "
    "--draft <implementation report> "
    "--artifact-path <implementation report> --role implementation "
    "--before-verifier <before-verifier>"
)
COST_RECEIPT_COMMAND = (
    "python3 <resolved-toolkit>/tools/round_close.py cost-receipt --draft <draft> "
    "--artifact-path <artifact-path> --cost <cost>"
)
ADMISSION_ENVELOPE_COMMAND = (
    "python3 <resolved-toolkit>/tools/round_close.py admission-envelope "
    "--draft <draft> "
    "--admission <admission>"
)
ROLES = ("implementation", "verification", "outcome", "source", "decision")
ADMISSION_HEADING = "## Protected independent admission"
OWNER_IDENTITY_FIELDS = ("no_history_run_id", "execution_owner", "verdict_owner")
PROTECTED_ENVELOPE_FIELD = re.compile(
    r"^\s*-\s+\*\*Protected admission:?\*\*\s*(?P<value>.*)$", re.IGNORECASE
)
COST_HEADING = "Runtime cost receipt"
LIMITATION = (
    "Mechanical validity does not prove expected-effect admissibility. The author "
    "must execute the exact Read how and demonstrate discrimination; independent "
    "review, ordinary EFF findings and closure rules remain unchanged."
)
SUMMARY_FIELD = re.compile(r"^- \*\*([^*]+):\*\*", re.MULTILINE)
WAVE_GATE_ENTRY = re.compile(r"wave\s+(\d+)\s*:\s*([^;]*)")
GATE_EXIT_CODE = re.compile(r"\d+")
GATE_EXIT_WITH_EVIDENCE = re.compile(r"\d+\s*\([^)]*(?:marker|log|wait status)[^)]*\)")
GATE_EXIT_WITH_MARKER_LOG = re.compile(r"\d+\s+\(marker present, log \d+B\)")
GATE_BLOCKED = re.compile(r"blocked\s*(?:—|--)?\s*(.*)", re.DOTALL)
WAVE_BLOCKED_STATUS = re.compile(r"blocked —\s*(.*)", re.DOTALL)


class WaveGateFieldError(Exception):
    """`start-impl/SKILL.md` does not publish exactly one wave-gate report field."""


def published_wave_gate_field(skill_text: str) -> str:
    """The `## Summary` label the skill publishes for per-wave gate status."""
    labels = [
        match.group(1)
        for match in SUMMARY_FIELD.finditer(skill_text)
        if "wave gate" in match.group(1).lower()
    ]
    if len(labels) != 1:
        raise WaveGateFieldError(
            f"start-impl/SKILL.md publishes {len(labels)} wave-gate report fields; "
            "the reader's subject is the one field the template names"
            f"; {next_step()}"
        )
    return labels[0]


def wave_gate_record_defects(report: str, waves: int, field: str) -> list[str]:
    """One refusal per guide execution wave not covered by an admissible record."""
    prefix = f"- **{field}:**"
    line = ""
    for candidate in report.splitlines():
        stripped = candidate.strip()
        if stripped.startswith(prefix):
            line = stripped[len(prefix) :]
            break
    recorded = {
        int(number): status.strip() for number, status in WAVE_GATE_ENTRY.findall(line)
    }
    defects: list[str] = []
    for wave in range(1, waves + 1):
        status = recorded.get(wave)
        if status is None:
            defects.append(
                f"wave {wave}: the round record carries no wave gate exit status"
            )
        elif GATE_EXIT_WITH_EVIDENCE.fullmatch(status):
            continue
        elif GATE_EXIT_CODE.fullmatch(status):
            defects.append(
                f"wave {wave}: {status!r} is a bare exit code with no completion "
                "evidence — indistinguishable from a backgrounded launch's own return "
                "or a harness completion notification nobody observed"
            )
        elif (blocked := GATE_BLOCKED.fullmatch(status)) is not None:
            if not blocked.group(1).strip():
                defects.append(f"wave {wave}: `blocked` carries no exact reason")
        else:
            defects.append(
                f"wave {wave}: {status!r} is neither the gate's own exit code with "
                "completion evidence nor a `blocked` absence carrying an exact reason"
            )
    return defects


class DraftError(ValueError):
    """A draft is mechanically invalid and must remain editable."""


def admission_payload(
    text: str, *, allow_legacy_prose: bool = False
) -> tuple[str | None, list[str]]:
    """The one real lower-case JSON fence in the exact direct-admission section.

    `reader_visible_markdown()` deliberately blanks fences, which is right for report
    identity but cannot inspect this payload. The common Markdown parser therefore owns
    the heading and fence maps here; raw source lines are used only to reject prose
    outside parser-recognized fences, never as a second fence grammar.
    Committed historical adjudications may retain legacy surrounding prose; callers
    prove immutable bytes before opting in. The JSON and record checks stay strict.
    """
    source, _visible, _quoted = _guard()._reader_visible(text)
    tokens = MarkdownIt("commonmark").parse(text)
    headings = [
        (index, token)
        for index, token in enumerate(tokens)
        if token.type == "heading_open"
        and token.tag == "h2"
        and token.level == 0
        and token.map is not None
        and token.map[0] < len(source)
        and source[token.map[0]] == ADMISSION_HEADING
        and index + 1 < len(tokens)
        and tokens[index + 1].type == "inline"
        and tokens[index + 1].content == ADMISSION_HEADING[3:]
    ]
    if len(headings) != 1:
        return (
            None,
            [
                "expected exactly one reader-visible "
                f"{ADMISSION_HEADING!r} section, "
                f"found {len(headings)}"
            ],
        )

    heading_index, heading = headings[0]
    assert heading.map is not None
    _heading_start, heading_end = heading.map
    section_end = len(source)
    for token in tokens[heading_index + 1 :]:
        if (
            token.type == "heading_open"
            and token.tag == "h2"
            and token.level == 0
            and token.map is not None
            and token.map[0] >= heading_end
        ):
            section_end = token.map[0]
            break

    fences = [
        token
        for token in tokens
        if token.type == "fence"
        and token.level == 0
        and token.map is not None
        and heading_end <= token.map[0]
        and token.map[1] <= section_end
    ]
    errors: list[str] = []
    if len(fences) != 1:
        errors.append(
            "expected exactly one JSON fence in "
            f"{ADMISSION_HEADING!r}, found {len(fences)}"
        )

    fenced_lines: set[int] = set()
    for fence in fences:
        assert fence.map is not None
        fenced_lines.update(range(fence.map[0], fence.map[1]))
    if not allow_legacy_prose and any(
        source[index].strip()
        for index in range(heading_end, section_end)
        if index not in fenced_lines
    ):
        errors.append(
            "direct protected-admission section contains prose or content outside "
            "its JSON fence"
        )
    if len(fences) != 1:
        return None, errors

    fence = fences[0]
    if fence.info != "json":
        errors.append("direct protected-admission fence must be lower-case `json`")
    return fence.content, errors


def launch_identities(payload: str) -> dict[str, str]:
    """The non-blank owner identities a direct-admission payload names, by field.

    A field the receipt omits, leaves blank or fills with a non-string is absent,
    so a caller needing all three reads that absence as a missing identity, never
    a fresh one. An unparsable payload names none.
    """
    try:
        receipt = json.loads(payload)["direct_launch_receipt"]
    except (ValueError, KeyError, TypeError):
        return {}
    if not isinstance(receipt, Mapping):
        return {}
    return {
        field: value
        for field in OWNER_IDENTITY_FIELDS
        if isinstance(value := receipt.get(field), str) and value.strip()
    }


def unfresh_launch_identities(
    identities: Mapping[str, str], used: Container[str]
) -> list[str]:
    """The owner-identity fields that are absent or already in ``used``.

    The one freshness rule of an independent launch, shared by the closing-outcome
    replay and its draft preflight: each of `no_history_run_id`, `execution_owner`
    and `verdict_owner` must be named and unused. The three may equal one another
    (a Codex route names one value for all three, a Workflow
    launch distinct labels), so only a collision with ``used`` refuses.
    """
    return [
        field
        for field in OWNER_IDENTITY_FIELDS
        if field not in identities or identities[field] in used
    ]


def _visible(text: str) -> list[str]:
    _raw, lines, quoted = _guard()._reader_visible(text)
    return list(_guard()._drop_quoted(lines, quoted))


def _section(lines: list[str], heading: str) -> list[str]:
    return list(_guard()._section(lines, heading))


def _field(lines: Sequence[str], label: str, *, bold: bool = True) -> str | None:
    prefix = f"- **{label}:** " if bold else f"- {label}: "
    values = [line[len(prefix) :].strip() for line in lines if line.startswith(prefix)]
    return values[0] if len(values) == 1 else None


def _protected_envelope_fields(
    text: str, *, role: str | None = None
) -> list[tuple[int, str]]:
    """Locate the current report field without admitting quoted/hidden examples."""
    _source, visible, quoted = _guard()._reader_visible(text)
    lines = ["" if index in quoted else line for index, line in enumerate(visible)]
    if role is None:
        role = "outcome" if "## Review moment" in lines else "verification"
    heading = "Review moment" if role == "outcome" else "Verification moment"
    starts = [i for i, line in enumerate(lines) if line == f"## {heading}"]
    if len(starts) != 1:
        return []
    start = starts[0] + 1
    end = next(
        (i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines)
    )
    return [
        (index, match["value"].strip())
        for index in range(start, end)
        if (match := PROTECTED_ENVELOPE_FIELD.fullmatch(lines[index]))
    ]


def current_protected_envelope(
    text: str, *, role: str | None = None
) -> Mapping[str, str] | None:
    """Read the existing complete JSON or six backticked key=value grammar.

    This is shared with the staged report reader. A marker, loose value-only
    code spans, duplicate keys or incomplete identities never constitute a binding.
    """
    fields = _protected_envelope_fields(text, role=role)
    if len(fields) != 1:
        return None
    value = fields[0][1]
    candidate = value[1:-1] if value.startswith("`") and value.endswith("`") else value
    try:
        decoded = json.loads(
            candidate,
            object_pairs_hook=_duplicate_free,
            parse_constant=_reject_constant,
        )
    except ValueError:
        decoded = None
    if isinstance(decoded, Mapping):
        bindings = {field: decoded.get(field) for field in ENVELOPE_FIELDS}
        if all(isinstance(item, str) and item.strip() for item in bindings.values()):
            return {field: str(item) for field, item in bindings.items()}
    clauses: dict[str, str] = {}
    for fragment in re.findall(r"`([^`\r\n]+)`", value):
        field, separator, item = fragment.strip().partition("=")
        if separator and field in ENVELOPE_FIELDS:
            if field in clauses or not item.strip():
                return None
            clauses[field] = item.strip()
    return clauses if set(clauses) == set(ENVELOPE_FIELDS) else None


def protected_envelope_value(
    record: Mapping[str, Any], *, root: Path | None = None
) -> str:
    """Render only machine identities from the authentic admission object's facts."""
    errors = validate_record(record, root=root)
    if errors:
        raise DraftError(
            "; ".join(errors) + f"; {next_step(ADMISSION_ENVELOPE_COMMAND)}"
        )
    receipt = record["direct_launch_receipt"]
    envelope = {
        "resolved_model": record["verifier_resolved_model"],
        "resolved_effort": record["verifier_resolved_effort"],
        **{field: receipt[field] for field in ENVELOPE_FIELDS[2:]},
    }
    if any(any(c in str(value) for c in "`\r\n") for value in envelope.values()):
        raise DraftError(
            "protected admission identity cannot be rendered as a code span"
            f"; {next_step()}"
        )
    return "; ".join(f"`{field}={envelope[field]}`" for field in ENVELOPE_FIELDS)


def bind_admission_envelope(
    text: str,
    *,
    record: Mapping[str, Any],
    root: Path | None = None,
    role: str | None = None,
) -> str:
    """Replace one machine metadata field, preserving every other authored byte.

    The supplied native object must already occur verbatim in the report; this
    neither creates nor changes an admission receipt, measurement or verdict.
    Keep the original draft as provenance and run ordinary preflight afterward.
    """
    if "\r" in text:
        raise DraftError(
            "admission metadata binding requires LF report bytes"
            f"; {next_step(ADMISSION_ENVELOPE_COMMAND)}"
        )
    payload, errors = admission_payload(text)
    if payload is None or errors:
        raise DraftError(
            "; ".join(errors) + f"; {next_step(ADMISSION_ENVELOPE_COMMAND)}"
        )
    if parse_canonical_json(payload) != record:
        raise DraftError(
            "supplied native admission differs from the report record"
            f"; {next_step(ADMISSION_ENVELOPE_COMMAND)}"
        )
    errors = validate_record(record, root=root)
    if errors:
        raise DraftError(
            "; ".join(errors) + f"; {next_step(ADMISSION_ENVELOPE_COMMAND)}"
        )
    if _receipt_fenced(text):
        raise DraftError(
            "bind admission metadata before generating the cost receipt"
            f"; {next_step(ADMISSION_ENVELOPE_COMMAND)}"
        )
    fields = _protected_envelope_fields(text, role=role)
    if len(fields) != 1:
        raise DraftError(
            "expected exactly one current Protected admission field"
            f"; {next_step(ADMISSION_ENVELOPE_COMMAND)}"
        )
    lines = text.splitlines(keepends=True)
    index = fields[0][0]
    original = lines[index]
    ending = "\n" if original.endswith("\n") else ""
    lines[index] = (
        "- **Protected admission:** "
        + protected_envelope_value(record, root=root)
        + ending
    )
    return "".join(lines)


def _tuple(value: str) -> list[str]:
    values = re.findall(r"`([^`\r\n]+)`", value)
    if not values or ", ".join(f"`{item}`" for item in values) != value:
        raise DraftError(
            "Source must be an exact comma-separated tuple of code spans"
            f"; the reader accepts one line, `**Source:** `<path>`, `<path>``; {next_step(PREFLIGHT_COMMAND)}"
        )
    return values


def _bindings(role: str) -> tuple[str, tuple[str, ...]]:
    return {
        "implementation": (
            "Summary",
            ("Source guide", "Previous verification-chain head"),
        ),
        "verification": (
            "Verification moment",
            ("Impl guide", "Implementation report", "Previous verification-chain head"),
        ),
        "outcome": ("Review moment", ("Source report", "Verification report")),
    }.get(role, ("", ()))


def standalone_sources(text: str) -> list[str]:
    """Every reader-visible standalone `**Source:**` value, in order.

    The Source tuple the report contract binds: a comment, a fence, a quoted or
    struck example and a `- **Source:**` list item are none of them.
    """
    return [
        line.removeprefix("**Source:** ")
        for line in _visible(text)
        if line.startswith("**Source:** ")
    ]


@dataclass(frozen=True)
class FindingClass:
    """A reader-visible class declaration and its emitted population target."""

    invariant: str | None
    sweep: str | None
    instances: int | None
    singular: bool
    reason: str | None
    listed_instances: tuple[str, ...] = ()
    target: int | None = None
    exceptions: tuple[str, ...] = ()


CLASS_ROW_PREFIXES = ("CR-", "LCR-", "IV-")
FIRST_FOUND_BY_WORDS = frozenset({"consumer", "matrix", "review", "differential"})
CLASS_DECLARATION = re.compile(
    r"Class:\s*(?P<invariant>[^;]+?)\s*;\s*sweep:\s*"
    r"`(?P<sweep>[^`\r\n]+)`\s*;\s*instances:\s*(?P<count>\d+)"
)
SINGULAR_DECLARATION = re.compile(r"Class:\s*singular\s*—(?P<reason>[^\n]*)")
PRIOR_FIX_RELATION = re.compile(r"\s*`[^`\s]+\.md#(?:CR|LCR|IV)-\d+`\s+—\s+[abc]:\s*\S")
CLASS_PLACEHOLDERS = frozenset(
    {"", "-", "—", "none", "n/a", "unknown", "todo", "tbd", "pending"}
)
EFFECT_VALUE = re.compile(
    r"^\s*(?P<count>\d+)\s+instances?\s*:\s*(?P<instances>.*?)"
    r"\s*;\s*target\s*:\s*(?P<target>\d+)"
    r"(?:\s+exceptions\s*:\s*(?P<exceptions>.*))?\s*$",
    re.IGNORECASE,
)
COUNTED_VALUE = re.compile(
    r"^\s*(?P<count>\d+)\s+instances?\b(?P<tail>.*)$", re.IGNORECASE
)
FINDING_REF = re.compile(r"(?P<path>[^\s`|]+\.md)#(?P<finding>(?:CR|LCR|IV)-\d+)")
CARD_HEADING = re.compile(r"^###\s+(?P<card>IMPL-\d+)\b.*$")
CARD_REFERENCE = re.compile(r"(?:^|#)(?P<card>IMPL-0*\d+)\s*$")


def _finding_rows(text: str) -> list[tuple[str, dict[str, str]]]:
    guard = _guard()
    columns: list[str] = []
    rows: list[tuple[str, dict[str, str]]] = []
    for line in guard._finding_sections(_visible(text)):
        cells = guard._cells(line)
        if not cells:
            continue
        headings = [cell.strip("`* ").casefold() for cell in cells]
        if headings[0] == "id":
            columns = headings
            continue
        identifier = cells[0].strip("` ")
        if not guard.FINDING_ID.fullmatch(identifier):
            continue
        rows.append((identifier, dict(zip(columns, cells, strict=False))))
    return rows


def _table_records(lines: list[str]) -> list[dict[str, str]]:
    guard = _guard()
    columns: list[str] = []
    records: list[dict[str, str]] = []
    for line in lines:
        cells = guard._cells(line)
        if not cells:
            continue
        headings = [cell.strip("`* ").casefold() for cell in cells]
        if headings and headings[0] in {"finding", "card", "id"}:
            columns = headings
            continue
        if columns and all(re.fullmatch(r":?-{3,}:?", cell.strip()) for cell in cells):
            continue
        if columns:
            records.append(dict(zip(columns, cells, strict=False)))
    return records


def _effect_instance_paths(value: str) -> tuple[str, ...] | None:
    paths = tuple(re.findall(r"`([^`]+)`", value))
    if not paths or ", ".join(f"`{path}`" for path in paths) != value.strip():
        return None
    if any(not re.fullmatch(r"[^\s`]+(?::\d+)?", path) for path in paths):
        return None
    return paths


def _effect_exceptions(value: str) -> tuple[tuple[str, ...], tuple[str, ...]] | None:
    matches = tuple(re.findall(r"`([^`]+)`\s+\(([^()]*)\)", value))
    if (
        not matches
        or ", ".join(f"`{path}` ({reason})" for path, reason in matches)
        != value.strip()
    ):
        return None
    return tuple(path for path, _ in matches), tuple(
        reason.strip() for _, reason in matches
    )


def _expected_effect_records(text: str) -> dict[str, dict[str, str]]:
    records: dict[str, dict[str, str]] = {}
    for row in _table_records(_section(_visible(text), "## Expected effects")):
        ref = FINDING_REF.search(row.get("finding", ""))
        if ref is not None:
            records[ref["finding"]] = row
    return records


def _finding_class_declarations(text: str) -> tuple[dict[str, FindingClass], list[str]]:
    """Read visible origin and class clauses before checking expected-effect rows."""
    declarations: dict[str, FindingClass] = {}
    errors: list[str] = []
    for identifier, row in _finding_rows(text):
        if not identifier.startswith(CLASS_ROW_PREFIXES):
            continue
        values = list(row.values())
        columns = list(row)
        problem_index = columns.index("problem") if "problem" in columns else None
        origins = [
            (index, match.start(), match.end())
            for index, value in enumerate(values)
            for match in re.finditer(r"First found by:", value)
        ]
        first_origin_word = None
        if origins:
            origin_index, _origin_start, origin_end = origins[0]
            origin_word = re.match(
                r"\s*([^\s.;,|`*]+)", values[origin_index][origin_end:]
            )
            if origin_word is not None:
                first_origin_word = origin_word.group(1)
        if not origins:
            errors.append(f"{identifier}: declares no First found by clause")
        elif len(origins) != 1:
            errors.append(
                f"{identifier}: declares {len(origins)} First found by clauses; expected exactly one"
            )
        else:
            origin_index, origin_start, origin_end = origins[0]
            if first_origin_word not in FIRST_FOUND_BY_WORDS:
                errors.append(
                    f"{identifier}: First found by clause names an unknown word"
                )
            elif identifier.startswith("IV-"):
                reach = row.get("problem", "").find("Reach:")
                if problem_index != origin_index or (
                    reach >= 0 and origin_start > reach
                ):
                    errors.append(
                        f"{identifier}: First found by clause must precede Reach: in the Problem cell"
                    )

        prior_fix_clauses = [
            (index, match.start(), match.end())
            for index, value in enumerate(values)
            for match in re.finditer(r"Prior fix:", value)
        ]
        if first_origin_word == "consumer" and not prior_fix_clauses:
            errors.append(f"{identifier}: consumer finding requires a Prior fix clause")
        clause_texts: list[str] = []
        if prior_fix_clauses:
            if identifier.startswith("IV-"):
                reach = row.get("problem", "").find("Reach:")
                if any(
                    index != problem_index or (reach >= 0 and start > reach)
                    for index, start, _end in prior_fix_clauses
                ):
                    errors.append(
                        f"{identifier}: Prior fix clause must precede Reach: in the Problem cell"
                    )

            for index, start, end in prior_fix_clauses:
                next_start = next(
                    (
                        other_start
                        for other_index, other_start, _other_end in prior_fix_clauses
                        if other_index == index and other_start > start
                    ),
                    len(values[index]),
                )
                clause_texts.append(values[index][end:next_start])
            none_found = [
                clause
                for clause in clause_texts
                if re.match(r"\s*none found\b", clause)
            ]
            if none_found:
                if len(prior_fix_clauses) != 1:
                    errors.append(
                        f"{identifier}: Prior fix: none found must be the only clause"
                    )
                elif not re.match(r"\s*none found\s+—\s*`[^`\r\n]+`", none_found[0]):
                    errors.append(
                        f"{identifier}: Prior fix: none found needs a backticked census command"
                    )
            elif not all(map(PRIOR_FIX_RELATION.match, clause_texts)):
                errors.append(
                    f"{identifier}: Prior fix clause needs a ref, relation letter and quote"
                )

        clauses = [
            (index, match.start(), match.group())
            for index, value in enumerate(values)
            for match in re.finditer(r"Class:", value)
        ]
        if not clauses:
            errors.append(f"{identifier}: declares no Class clause")
            continue
        if len(clauses) != 1:
            errors.append(
                f"{identifier}: declares {len(clauses)} Class clauses; expected exactly one"
            )
            continue

        clause_cell_index, clause_start, _clause = clauses[0]
        cell = values[clause_cell_index]
        if identifier.startswith("IV-"):
            reach = row.get("problem", "").find("Reach:")
            if problem_index != clause_cell_index or (
                reach >= 0 and clause_start > reach
            ):
                errors.append(
                    f"{identifier}: Class clause must precede Reach: in the Problem cell"
                )
                continue
        clause_text = cell[clause_start:]
        if identifier.startswith("IV-") and "Reach:" in clause_text:
            clause_text = clause_text.split("Reach:", 1)[0]
        singular = SINGULAR_DECLARATION.search(clause_text)
        if singular is not None:
            reason = singular["reason"].strip(" `*.;")
            if reason.casefold() in CLASS_PLACEHOLDERS:
                errors.append(f"{identifier}: singular Class clause names no reason")
                continue
            declarations[identifier] = FindingClass(None, None, None, True, reason)
            if any(map(PRIOR_FIX_RELATION.match, clause_texts)):
                errors.append(
                    f"{identifier}: singular Class beside a Prior fix relation; declare "
                    "Class: {invariant}; sweep: `{command}`; instances: {N} (may be 1)"
                )
            continue

        match = CLASS_DECLARATION.search(clause_text)
        if match is None:
            errors.append(
                f"{identifier}: Class clause needs an invariant, sweep and instance count"
            )
            continue
        invariant = match["invariant"].strip(" `*.")
        sweep = match["sweep"].strip()
        count = int(match["count"])
        if invariant.casefold() in CLASS_PLACEHOLDERS or not sweep or count < 1:
            errors.append(
                f"{identifier}: Class clause needs a non-placeholder invariant, sweep and positive count"
            )
            continue
        declarations[identifier] = FindingClass(invariant, sweep, count, False, None)
    return declarations, errors


def finding_classes(text: str) -> tuple[dict[str, FindingClass], list[str]]:
    """Read visible class declarations, population lists and their target values."""
    declarations, errors = _finding_class_declarations(text)
    effects = _expected_effect_records(text)
    for identifier, declaration in declarations.items():
        if declaration.singular:
            continue
        effect = effects.get(identifier)
        if effect is None:
            errors.append(f"{identifier}: has no matching Expected effects row")
            continue
        read_how = effect.get("read how", "")
        if f"`{declaration.sweep}`" not in read_how:
            errors.append(
                f"{identifier}: expected-effect Read how does not contain its sweep"
            )
        value = effect.get("value at emission", "")
        parsed = EFFECT_VALUE.fullmatch(value)
        if parsed is None:
            errors.append(
                f"{identifier}: Value at emission is not a counted population with a target"
            )
            continue
        listed = _effect_instance_paths(parsed["instances"])
        if listed is None:
            errors.append(
                f"{identifier}: Value at emission does not list backticked paths"
            )
            continue
        count = int(parsed["count"])
        target = int(parsed["target"])
        if count != declaration.instances or len(listed) != count:
            errors.append(
                f"{identifier}: Value at emission lists {len(listed)} paths for {count} instances; "
                f"Class declares {declaration.instances}"
            )
        exceptions: tuple[str, ...] = ()
        exception_text = parsed["exceptions"]
        if target == 0:
            if exception_text is not None:
                errors.append(f"{identifier}: target 0 cannot carry named exceptions")
        else:
            exception_records = (
                _effect_exceptions(exception_text)
                if exception_text is not None
                else None
            )
            if exception_records is None:
                errors.append(
                    f"{identifier}: nonzero target needs named listed exceptions"
                )
            else:
                exceptions, reasons = exception_records
                if (
                    len(exceptions) != target
                    or any(path not in listed for path in exceptions)
                    or any(
                        reason.casefold() in CLASS_PLACEHOLDERS for reason in reasons
                    )
                ):
                    errors.append(
                        f"{identifier}: target must equal its named, justified listed exceptions"
                    )
        declarations[identifier] = FindingClass(
            declaration.invariant,
            declaration.sweep,
            declaration.instances,
            False,
            None,
            listed,
            target,
            exceptions,
        )
    return declarations, errors


def finding_class_errors(text: str) -> list[str]:
    """Refuse class findings whose clause or emitted population is incomplete."""
    return finding_classes(text)[1]


_ZERO_SAMPLE = re.compile(r"(?:a\s*=\s*)?0(?![\d.])", re.IGNORECASE)
_ZERO_REASON = re.compile(
    r"(?<![\w-])(?:docs-only|record-only|config-only|prose-only|pre-admission blocked)"
    r"(?![\w-])",
    re.IGNORECASE,
)
_NOT_TESTABLE_REASON = re.compile(r"not testable:\s*(?P<reason>.*)", re.IGNORECASE)
_HTML_SPAN = re.compile(r"<[^>]*>")
_ASCII_WORD = re.compile(r"[a-z]+")
# Words that restate an absent value, a placeholder, a bare verdict or the zero itself.
_STAND_IN_WORDS = frozenset(
    [
        "none",
        "null",
        "nothing",
        "nope",
        "nada",
        "unknown",
        "unclear",
        "undefined",
        "unspecified",
        "unset",
        "empty",
        "blank",
        "missing",
        "absent",
        "void",
        "applicable",
        "inapplicable",
        "available",
        "unavailable",
        "relevant",
        "irrelevant",
        "brak",
        "dotyczy",
        "reason",
        "reasons",
        "placeholder",
        "insert",
        "fill",
        "filled",
        "explain",
        "explanation",
        "detail",
        "details",
        "describe",
        "description",
        "todo",
        "fixme",
        "pending",
        "later",
        "determined",
        "confirmed",
        "decided",
        "provided",
        "given",
        "specified",
        "stated",
        "omitted",
        "skipped",
        "left",
        "withheld",
        "redacted",
        "elsewhere",
        "here",
        "there",
        "deliberately",
        "intentionally",
        "above",
        "below",
        "same",
        "ditto",
        "idem",
        "misc",
        "various",
        "whatever",
        "something",
        "anything",
        "stuff",
        "thing",
        "things",
        "because",
        "trivial",
        "trivially",
        "obvious",
        "obviously",
        "simple",
        "self",
        "explanatory",
        "correct",
        "fine",
        "okay",
        "works",
        "just",
        "really",
        "also",
        "blah",
        "asdf",
        "qwerty",
        "uiop",
        "lorem",
        "ipsum",
        "dolor",
        "amet",
        "dummy",
        "example",
        "foobar",
        "xyzzy",
        "test",
        "tests",
        "tested",
        "testing",
        "testable",
        "untestable",
        "untested",
        "assert",
        "assertion",
        "assertions",
        "mutate",
        "mutation",
        "mutations",
        "mutant",
        "sample",
        "samples",
        "sampled",
        "zero",
        "card",
        "cards",
        "change",
        "changes",
        "changed",
        "added",
        "code",
        "this",
        "that",
        "these",
        "those",
        "with",
        "without",
        "from",
        "into",
        "have",
        "been",
        "were",
        "will",
        "would",
        "could",
        "should",
        "does",
        "done",
        "they",
        "them",
        "then",
        "than",
        "when",
        "what",
        "which",
        "where",
        "while",
        "about",
        "after",
        "before",
        "some",
        "such",
        "each",
        "very",
        "more",
        "most",
        "much",
        "still",
        "even",
        "being",
    ]
)


def _reason_has_content(reason: str) -> bool:
    """A reason holds at least two distinct content words, ASCII letters only."""
    text = _HTML_SPAN.sub(" ", html.unescape(reason)).casefold()
    content = {
        word
        for word in _ASCII_WORD.findall(text)
        if len(word) >= 4 and len(set(word)) > 1 and word not in _STAND_IN_WORDS
    }
    return len(content) >= 2


def falsifiability_zero_errors(text: str) -> list[str]:
    """Name each `## Falsifiability samples` row that records a zero with no admissible reason.

    The table is read by header names, so the six-column template and a five-column
    table without `A` read alike. Prospective: a staged reader calls it, never a sweep.
    """
    errors: list[str] = []
    for row in _table_records(_section(_visible(text), "## Falsifiability samples")):
        sampled = row.get("sampled", "").strip("`* ")
        if _ZERO_SAMPLE.match(sampled) is None or _ZERO_REASON.search(sampled):
            continue
        not_testable = _NOT_TESTABLE_REASON.search(sampled)
        if not_testable is not None and _reason_has_content(not_testable["reason"]):
            continue
        card = row.get("card", "").strip("` ") or "unnamed card"
        errors.append(
            f"{card}: Falsifiability samples row records a zero without an admissible"
            " reason (docs-only, record-only, config-only, prose-only, pre-admission"
            " blocked or not testable: {reason} holding at least two distinct"
            " content words)"
        )
    return errors


@dataclass(frozen=True)
class _GuideCard:
    identifier: str
    sources: tuple[str, ...]
    scope: str
    definition_of_done: str


def _card_subsection(lines: list[str], heading: str) -> str:
    start = next((index for index, line in enumerate(lines) if line == heading), None)
    if start is None:
        return ""
    end = next(
        (
            index
            for index in range(start + 1, len(lines))
            if lines[index].startswith("#### ") or lines[index].startswith("### ")
        ),
        len(lines),
    )
    return "\n".join(lines[start + 1 : end])


def _guide_cards(text: str) -> list[_GuideCard]:
    lines = _section(_visible(text), "## Cards")
    starts = [
        (index, match["card"])
        for index, line in enumerate(lines)
        if (match := CARD_HEADING.fullmatch(line)) is not None
    ]
    cards: list[_GuideCard] = []
    for position, (start, identifier) in enumerate(starts):
        end = starts[position + 1][0] if position + 1 < len(starts) else len(lines)
        block = lines[start:end]
        # finding_guard's own card reader: bare, wrapped, grouped and abbreviated
        # Source refs read exactly as the lifecycle graph reads them.
        refs = tuple(
            ref
            for ref in _guard()._card_source_refs(block, [])
            if ref.rpartition("#")[2].startswith(CLASS_ROW_PREFIXES)
        )
        cards.append(
            _GuideCard(
                identifier,
                refs,
                _card_subsection(block, "#### Scope"),
                _card_subsection(block, "#### Definition of Done"),
            )
        )
    return cards


def _source_class_rows(
    guide_text: str, sources: Mapping[str, str]
) -> list[tuple[_GuideCard, str, FindingClass]]:
    canonical = canonical_ref
    result: list[tuple[_GuideCard, str, FindingClass]] = []
    for card in _guide_cards(guide_text):
        for ref in card.sources:
            match = FINDING_REF.fullmatch(ref)
            if match is None:
                continue
            path = canonical(match["path"])
            source_text = next(
                (value for name, value in sources.items() if canonical(name) == path),
                None,
            )
            if source_text is None:
                continue
            declarations, _errors = finding_classes(source_text)
            declaration = declarations.get(match["finding"])
            if declaration is not None and not declaration.singular:
                result.append((card, ref, declaration))
    return result


def class_card_errors(guide_text: str, sources: Mapping[str, str]) -> list[str]:
    """Require class-sourced cards to scope every instance and read their target."""
    canonical = canonical_ref
    errors: list[str] = []
    for card in _guide_cards(guide_text):
        for ref in card.sources:
            match = FINDING_REF.fullmatch(ref)
            if match is None:
                continue
            path = canonical(match["path"])
            source_text = next(
                (value for name, value in sources.items() if canonical(name) == path),
                None,
            )
            if source_text is None:
                errors.append(f"{card.identifier}: cited source {path} is not readable")
                continue
            declarations, _source_errors = finding_classes(source_text)
            declaration = declarations.get(match["finding"])
            if declaration is None or declaration.singular:
                continue
            scope_paths = set(re.findall(r"`([^`]+)`", card.scope))
            for instance in declaration.listed_instances:
                instance_path = instance.split(":", 1)[0]
                if instance_path not in scope_paths:
                    errors.append(
                        f"{card.identifier}: Scope omits {instance_path} from {ref}"
                    )
            if (
                declaration.sweep is not None
                and f"`{declaration.sweep}`" not in card.definition_of_done
            ):
                errors.append(
                    f"{card.identifier}: Definition of Done omits sweep for {ref}"
                )
            if declaration.target is not None and not re.search(
                rf"(?<!\w){declaration.target}(?!\w)", card.definition_of_done
            ):
                errors.append(
                    f"{card.identifier}: Definition of Done omits target {declaration.target} for {ref}"
                )
    return errors


def _dod_checkbox_bullets(lines: Sequence[str]) -> list[tuple[int, str]]:
    """Return checklist bullet starts and text joined with their continuations."""
    bullets: list[tuple[int, str]] = []
    start: int | None = None
    indentation = 0
    content: list[str] = []
    for index, line in enumerate(lines):
        checkbox = re.match(r"^(?P<indent>\s*)-\s+\[\s\](?:\s+(?P<body>.*))?$", line)
        if checkbox is not None:
            if start is not None:
                bullets.append((start, "\n".join(content).strip()))
            start = index
            indentation = len(checkbox["indent"])
            content = [checkbox["body"] or ""]
            continue
        if start is None:
            continue
        sibling = re.match(r"^(?P<indent>\s*)(?:[-+*]|\d+[.)])\s+", line)
        if sibling is not None and len(sibling["indent"]) <= indentation:
            bullets.append((start, "\n".join(content).strip()))
            start = None
            content = []
            continue
        content.append(line.strip())
    if start is not None:
        bullets.append((start, "\n".join(content).strip()))
    return bullets


def _dod_reading_command(bullet: str) -> str | None:
    reading = re.search(r"\breading:\s+", bullet)
    if reading is None:
        return None
    value = bullet[reading.end() :]
    stripped = value.lstrip()
    opening = re.match(r"(\x60+)", stripped)
    if opening is None:
        return None
    marker = opening[1]
    command_and_tail = stripped[opening.end() :]
    closing = re.search(rf"(?<!\x60){re.escape(marker)}(?!\x60)", command_and_tail)
    if closing is None:
        return None
    command = command_and_tail[: closing.start()].strip()
    return command or None


def _dod_has_judgment(bullet: str) -> bool:
    return re.search(r"\bjudgment:", bullet) is not None


def dod_readings(guide_text: str) -> list[tuple[str, str]]:
    """List each card's backticked Definition-of-Done commands in card order."""
    readings: list[tuple[str, str]] = []
    for card in _guide_cards(guide_text):
        for _start, bullet in _dod_checkbox_bullets(
            card.definition_of_done.splitlines()
        ):
            command = _dod_reading_command(bullet)
            if command is not None:
                readings.append((card.identifier, command))
    return readings


#: The one block, lead and absent-row sentence a card's `#### Reading at guide time`
#: is read by, for the final close (`wave_driver.guide_readings`) and for the
#: commit-time guard (`finding_guard._guide_reading_errors`).
GUIDE_READING_BLOCK = re.compile(
    r"^#### Reading at guide time\s*\n(.*?)(?=^#{3,4} |\Z)", re.MULTILINE | re.DOTALL
)
#: A `` `ref` — Read how: `` or `` `ref` — From the … root …: `` lead, or the
#: `Read how` label (bold, a ` (qualifier)`, a list marker) a copied cell opens with.
GUIDE_READING_LEAD = re.compile(
    r"^\s*(?:`[^`]+`\s+—\s+(?:From the [^`:]*root(?:[^`:]*:| run(?= `))|Read how:)"
    r"|(?:[-*+]\s*)?(?:\*\*)?Read how(?:\*\*)?(?: \(.*?\))?(?:\*\*)?:(?:\*\*)?)\s*(.*)$"
)
GUIDE_READING_ABSENT = "source carries no expected-effect row"
GUIDE_READING_SHAPES = (
    "accepted leads are `ref` — Read how:, `ref` — From the … root …:, Read how:, "
    "- Read how:, **Read how:**, **Read how (qualifier):** and **Read how** "
    "(qualifier):, each followed by an inline backtick command, manual text, or "
    "nothing and a closed backtick or tilde fence on the next line; the exact absent "
    f"sentence is {GUIDE_READING_ABSENT}; or give the card a Definition of Done "
    "`reading:` command"
)


def _fenced_command(lines: Sequence[str]) -> tuple[str, int] | None:
    """The command of the closed fence opening *lines*' first non-blank line.

    CommonMark reads the fence: an indented code block, prose or an unclosed
    fence (which Markdown closes at the end of its input) is no command.
    Returns it with the count of *lines* it spans, or `None`.
    """
    skipped = next((i for i, line in enumerate(lines) if line.strip()), None)
    if skipped is None:
        return None
    rest = list(lines[skipped:])
    tokens = MarkdownIt("commonmark").parse("\n".join(rest))
    fence = tokens[0] if tokens else None
    if fence is None or fence.type != "fence" or fence.map is None:
        return None
    end = fence.map[1]
    marker = fence.markup
    closer = rf" {{0,3}}{re.escape(marker[0])}{{{len(marker)},}}[ \t]*"
    if end < 2 or re.fullmatch(closer, rest[end - 1]) is None:
        return None
    command = fence.content.removesuffix("\n")
    return (command, skipped + end) if command.strip() else None


def guide_readings(guide: str) -> list[tuple[str, str]]:
    """Each card's guide-time commands or manual readings, as (card, reading)."""

    from tools.round_evidence import card_sections

    readings: list[tuple[str, str]] = []

    def keep(card: str, reading: str) -> None:
        if (card, reading) not in readings:
            readings.append((card, reading))

    definition_readings: dict[str, list[str]] = {}
    for card, command in dod_readings(guide):
        definition_readings.setdefault(card, []).append(command)
    for card, body in card_sections(guide).items():
        block = GUIDE_READING_BLOCK.search(body)
        block_lines = () if block is None else block[1].splitlines()
        index = 0
        while index < len(block_lines):
            line = block_lines[index]
            index += 1
            if line.strip() == GUIDE_READING_ABSENT:
                keep(card, f"manual — {GUIDE_READING_ABSENT}")
                continue
            lead = GUIDE_READING_LEAD.match(line)
            if lead is None:
                continue
            text = lead[1].strip()
            if not text:
                fenced = _fenced_command(block_lines[index:])
                if fenced is not None:
                    keep(card, fenced[0])
                    index += fenced[1]
                continue
            delimiter = re.match(r"(`+)", text)
            if delimiter is None:
                keep(card, f"manual — {text}")
                continue
            marker = delimiter[1]
            command_start = delimiter.end()
            close = re.search(rf"(?<!`){re.escape(marker)}(?!`)", text[command_start:])
            if close is None:
                continue
            command = text[command_start : command_start + close.start()]
            if command:
                keep(card, command)
        for command in definition_readings.get(card, []):
            keep(card, command)
    return readings


def unrecognised_reading_cards(guide_text: str) -> list[str]:
    """Each card, in card order, whose guide-time block yields no reading at all."""

    from tools.round_evidence import card_sections
    from tools.tier_honouring import normalise_card

    readable = {normalise_card(card) for card, _reading in guide_readings(guide_text)}
    return [
        card
        for card, body in card_sections(guide_text).items()
        if GUIDE_READING_BLOCK.search(body) is not None
        and normalise_card(card) not in readable
    ]


def dod_reading_errors(guide_text: str) -> list[str]:
    """Refuse each Definition-of-Done checkbox without a command or judgment."""
    errors: list[str] = []
    for card in _guide_cards(guide_text):
        bullets = _dod_checkbox_bullets(card.definition_of_done.splitlines())
        for number, (_start, bullet) in enumerate(bullets, 1):
            if _dod_reading_command(bullet) is not None or _dod_has_judgment(bullet):
                continue
            summary = " ".join(bullet.split())
            errors.append(
                f"{card.identifier}: Definition of Done bullet {number} "
                f"({summary}) has neither a backticked reading command nor "
                "a `judgment:` mark"
            )
    return errors


def _table_by_card(text: str, heading: str) -> dict[str, dict[str, str]]:
    records: dict[str, dict[str, str]] = {}
    for row in _table_records(_section(_visible(text), heading)):
        ref = row.get("card", "").strip("` ")
        match = CARD_REFERENCE.search(ref)
        if match is not None:
            records[f"IMPL-{int(match['card'].split('-', 1)[1])}"] = row
    return records


def _card_identifier(value: str) -> str:
    match = CARD_REFERENCE.search(value.strip("` "))
    if match is None:
        return ""
    return f"IMPL-{int(match['card'].split('-', 1)[1])}"


def _implementation_evidence_errors(lines: list[str], guide: str) -> list[str]:
    """Keep the draft's card claims bound in consumer repositories too."""
    from tools.round_close import CARD_BLOCK

    files_by_card = {}
    for block in CARD_BLOCK.finditer(guide):
        scope = _card_subsection(block[0].splitlines(), "#### Scope")
        if files := re.search(r"(?m)^- Files:[ \t]*(.+)$", scope):
            files_by_card[_card_identifier(block[1])] = files[1].strip()

    sha_span = r"`([0-9a-f]{7,40})`"
    result = re.search(
        sha_span, _field(_section(lines, "## Summary"), "Result commit") or ""
    )
    errors = []
    for line in _section(lines, "## Card results"):
        row = line.strip()
        if not row.startswith("|"):
            continue
        cells = row.removeprefix("|").removesuffix("|").split("|", 2)
        if len(cells) != 3 or not (card := _card_identifier(cells[0].strip())):
            continue
        evidence = cells[2].strip()
        actual = files_by_card.get(card)
        claim = re.search(r"Scope `Files:\s*([^`]*)`", evidence)
        if actual is not None and claim is not None:
            claimed = claim[1].strip()
            if claimed.lower().startswith("none") != actual.lower().startswith("none"):
                errors.append(
                    f"{card} evidence asserts Scope `Files: {claimed}` but the guide names `Files: {actual}`"
                )
        opening = evidence.find("{")
        if opening == -1:
            continue
        if evidence.rfind("}") <= opening:
            errors.append(f"{card} evidence quotes an unterminated mapping literal")
            continue
        if re.search(r"\s{2,}\|\s*$", line):
            errors.append(
                f"{card} evidence ends in trailing whitespace after a mapping literal"
            )
        literal = re.sub(r"\{[A-Za-z_][\w .,\-]*\}", "", evidence)
        if "{" not in literal or literal.rfind("}") <= literal.find("{"):
            continue
        commits = re.findall(sha_span, evidence)
        # The first commit a cell names is the one its reading belongs to.
        if result is None or not any(
            result[1].startswith(commit) or commit.startswith(result[1])
            for commit in commits[:1]
        ):
            errors.append(
                f"{card} evidence quotes a mapping literal but names "
                f"{', '.join(commits) or 'no commit'}; Result commit is "
                f"{result[1] if result else 'unnamed'}"
            )
    return errors


def _class_report_rows(text: str, heading: str) -> list[dict[str, str]]:
    return _table_records(_section(_visible(text), heading))


def _finding_ref_key(value: str) -> str:
    match = FINDING_REF.search(value.strip("` "))
    return f"{canonical_ref(match['path'])}#{match['finding']}" if match else ""


def _counted_result(value: str) -> tuple[int, tuple[str, ...]] | None:
    match = COUNTED_VALUE.fullmatch(value)
    if match is None:
        return None
    paths = tuple(re.findall(r"`([^`]+)`", match["tail"]))
    return int(match["count"]), paths


def class_sweep_errors(
    text: str,
    *,
    role: str = "implementation",
    guide_text: str,
    sources: Mapping[str, str],
) -> list[str]:
    """Check writer re-sweeps or verified-card sibling controls against source targets."""
    if role not in {"implementation", "verification"}:
        return [f"unsupported class-sweep report role: {role}"]
    result_heading = (
        "## Card results" if role == "implementation" else "## Card verification"
    )
    results = _table_by_card(text, result_heading)
    class_rows = _source_class_rows(guide_text, sources)
    errors: list[str] = []
    if role == "implementation":
        report_rows = _class_report_rows(text, "## Class sweeps")
        for card, ref, declaration in class_rows:
            card_key = f"IMPL-{int(card.identifier.split('-', 1)[1])}"
            result = results.get(card_key)
            if result is None or result.get("outcome", "").strip("` ").lower() in {
                "blocked",
                "skipped",
            }:
                continue
            ref_key = _finding_ref_key(ref)
            matches = [
                row
                for row in report_rows
                if _card_identifier(row.get("card", "")) == card_key
                and _finding_ref_key(row.get("finding", "")) == ref_key
            ]
            if not matches:
                errors.append(f"{card.identifier}: missing Class sweeps row for {ref}")
                continue
            if len(matches) != 1:
                errors.append(
                    f"{card.identifier}: duplicate Class sweeps rows for {ref}"
                )
                continue
            row = matches[0]
            recorded_sweep = row.get("sweep", "").strip().strip("`")
            if recorded_sweep != declaration.sweep:
                errors.append(
                    f"{card.identifier}: Class sweeps row does not record sweep for {ref}"
                )
            value = _counted_result(row.get("value at result", ""))
            if value is None:
                errors.append(
                    f"{card.identifier}: Value at result is not led by an instance count for {ref}"
                )
            outcome = row.get("new instances", "").strip().strip("` ").lower()
            if outcome != "none" and not outcome.startswith(("fixed:", "reported:")):
                errors.append(
                    f"{card.identifier}: unknown New instances outcome for {ref}"
                )
            if (
                value is not None
                and declaration.target is not None
                and value[0] > declaration.target
                and not outcome.startswith("reported:")
            ):
                errors.append(
                    f"{card.identifier}: off-target Class sweep is not reported for {ref}"
                )
        return errors

    report_rows = _class_report_rows(text, "## Class negative controls")
    for card, ref, declaration in class_rows:
        card_key = f"IMPL-{int(card.identifier.split('-', 1)[1])}"
        if (
            results.get(card_key, {}).get("outcome", "").strip("` ").lower()
            != "verified"
        ):
            continue
        ref_key = _finding_ref_key(ref)
        matches = [
            row
            for row in report_rows
            if _card_identifier(row.get("card", "")) == card_key
            and _finding_ref_key(row.get("finding", "")) == ref_key
        ]
        if not matches:
            errors.append(
                f"{card.identifier}: missing Class negative controls row for {ref}"
            )
            continue
        if len(matches) != 1:
            errors.append(
                f"{card.identifier}: duplicate Class negative controls rows for {ref}"
            )
            continue
        row = matches[0]
        siblings = tuple(re.findall(r"`([^`]+)`", row.get("planted sibling", "")))
        if len(siblings) != 1 or not re.fullmatch(r"[^\s`]+(?::\d+)?", siblings[0]):
            errors.append(
                f"{card.identifier}: planted sibling is not a backticked path for {ref}"
            )
        now = _counted_result(row.get("value now", ""))
        with_sibling = _counted_result(row.get("value with sibling", ""))
        if now is None or with_sibling is None:
            errors.append(
                f"{card.identifier}: class-control values must lead with instance counts for {ref}"
            )
            continue
        if declaration.target is not None and now[0] > declaration.target:
            errors.append(
                f"{card.identifier}: Value now does not meet the source target for {ref}"
            )
        if declaration.exceptions and (
            len(now[1]) != now[0]
            or len(set(now[1])) != now[0]
            or set(now[1]) - set(declaration.exceptions)
        ):
            errors.append(
                f"{card.identifier}: Value now does not name the source exceptions for {ref}"
            )
        if with_sibling[0] <= now[0]:
            errors.append(
                f"{card.identifier}: planted sibling does not raise the sweep count for {ref}"
            )
    return errors


def source_errors(
    text: str, role: str, source_reports: Sequence[str] | None = None
) -> list[str]:
    """Bind repeated report fields to one exact tuple, without reading ancestry."""
    lines = _visible(text)
    standalone = standalone_sources(text)
    heading, labels = _bindings(role)
    moment = _section(lines, f"## {heading}")
    # The native outcome template has no standalone Source line.
    if role == "outcome" and not standalone:
        values = [_field(moment, label) for label in labels]
        standalone = [
            ", ".join(f"`{value.strip('`')}`" for value in values if value is not None)
        ]
    if len(standalone) != 1:
        return ["expected exactly one standalone Source tuple"]
    try:
        sources = _tuple(standalone[0])
    except DraftError as error:
        return [str(error)]
    if labels and len(sources) != len(labels):
        return [f"{role} Source tuple needs exactly {len(labels)} members"]
    for index, source_path in enumerate(sources):
        if (
            source_path == "none"
            and role in {"implementation", "verification"}
            and index == len(sources) - 1
        ):
            continue
        path = PurePosixPath(source_path)
        if labels and (
            path.is_absolute()
            or ".." in path.parts
            or "\\" in source_path
            or path.suffix != ".md"
        ):
            return [
                f"{role} Source tuple member is not an exact repository-relative Markdown path: {source_path}"
            ]
    canonical = canonical_ref

    def same_tuple(value: str | None, expected: Sequence[str]) -> bool:
        try:
            return [canonical(item) for item in _tuple(value or "")] == [
                canonical(item) for item in expected
            ]
        except DraftError:
            return False

    errors = []
    for label, expected in zip(labels, sources, strict=False):
        value = _field(moment, label)
        if value is None or canonical(value.strip("`")) != canonical(expected):
            errors.append(f"{heading} {label} differs from Source tuple")
    wanted = sources[:1] if role == "implementation" else sources
    source = _field(_section(lines, "## Handoff"), "Source", bold=False)
    if not same_tuple(source, wanted):
        errors.append("Handoff Source differs from Source tuple")
    if source_reports is not None and not same_tuple(
        _field(moment, "Source reports"), source_reports
    ):
        errors.append(
            "Source reports differs from the supplied authoritative source-report tuple"
        )
    return errors


GLOBAL_CHECK_NAMES = ("full regression", "quality gates", "holistic audit")


# ``reused from `<R>` ``, with beside it the gate environment file the reuse was
# admitted under: ``reused from `<R>` under environment `<file>` SHA-256 `<sha256>` ``.
REUSED_FROM = re.compile(
    r"\breused from `?([0-9a-f]{7,40})`?"
    r"( under environment `([^`\r\n]+)` SHA-256 `([0-9a-f]{64})`)?"
)


def _reused_command(evidence: str) -> str | None:
    """The evidence cell's first backticked span that is not a commit token."""
    spans: list[str] = re.findall(r"`([^`\r\n]+)`", evidence)
    return next(
        (span for span in spans if not re.fullmatch(r"[0-9a-f]{7,40}", span.strip())),
        None,
    )


def full_gate_currency_error(
    root: Path,
    commit: str | None,
    evidence: str,
    *,
    name: str | None = None,
    implementation_report: str | None = None,
) -> str | None:
    """A full-gate PASS names its own run at ``commit`` or a checked reusable one.

    With ``implementation_report`` (draft preflight of a new verification), a
    `reused from` claim must also name the report whose committed full-gate-run-v1
    record gate-reuse admits for the backticked command, even at ``commit``
    itself; ``None`` keeps the committed-tree comparison alone. The claim's
    commit and environment file are read from their own spans, and neither the
    environment clause nor the recorded command ever names a commit.
    """
    from tools.round_evidence import RoundEvidenceError, full_gate_reuse, git

    def resolve(ref: str) -> str | None:
        try:
            spec = f"{ref}^{{commit}}"
            return (
                git(root, "rev-parse", "--verify", "--end-of-options", spec)
                .decode()
                .strip()
            )
        except RoundEvidenceError:
            return None

    verified = resolve(commit) if commit else None
    if verified is None:
        return "full-gate PASS needs the report's own Verification moment Commit"
    claim = REUSED_FROM.search(evidence)
    environment: tuple[str, str] | None = None
    rest = evidence
    if claim is not None and claim[2]:
        environment = claim[3], claim[4]
        rest = evidence[: claim.start(2)] + " " + evidence[claim.end(2) :]
    command = _reused_command(rest)
    if command is not None:
        rest = rest.replace(f"`{command}`", " ", 1)
    named = [claim[1]] if claim is not None else []
    tokens = list(dict.fromkeys([*named, *re.findall(r"\b[0-9a-f]{7,40}\b", rest)]))
    if not tokens:
        return "full-gate PASS names no measured commit"
    resolved: dict[str, str] = {}
    for token in tokens:
        sha = resolve(token)
        if sha is None:
            return f"full-gate PASS names {token}, which resolves to no commit"
        resolved[token] = sha
    others = set(resolved.values()) - {verified}
    if claim is None:
        if not others:
            return None
        reasons = [
            "an older run needs `reused from <R>` and gate-reuse; after a fresh run "
            "name only its own commit in this row"
        ]
    else:
        measured = resolved[claim[1]]
        if others - {measured}:
            return "reused full-gate PASS must name exactly one measured commit"
        if implementation_report is not None:
            return _reused_identity_error(
                root,
                measured,
                verified,
                command,
                environment,
                name,
                implementation_report,
            )
        if measured == verified:
            return None
        reuse = full_gate_reuse(root, measured, verified)
        if reuse["reusable"]:
            return None
        reasons = reuse["reasons"]
    return (
        f"full-gate PASS at {', '.join(sorted(others))} is not current for "
        f"{verified}: " + "; ".join(reasons)
    )


def _reused_identity_error(
    root: Path,
    measured: str,
    verified: str,
    command: str | None,
    environment: tuple[str, str] | None,
    name: str | None,
    implementation_report: str,
) -> str | None:
    """The identity half of a reuse claim, after the unchanged tree half.

    A claim naming its environment file re-probes under that file's values once
    its bytes hash to the claimed SHA-256; a claim naming none re-probes in this
    process's own environment.
    """
    from tools.round_evidence import RoundEvidenceError, _file_sha256, full_gate_reuse

    if measured != verified:
        tree = full_gate_reuse(root, measured, verified)
        if not tree["reusable"]:
            return (
                f"full-gate PASS at {measured} is not current for {verified}: "
                + "; ".join(tree["reasons"])
            )
    if not implementation_report:
        return (
            "reused full-gate PASS names no Implementation report whose recorded "
            "run it reuses"
        )
    if command is None:
        return "reused full-gate PASS names no backticked command"
    if name is None:
        return "reused full-gate PASS names no gate"
    values = None
    if environment is not None:
        path, digest = environment
        try:
            actual = _file_sha256(Path(path))
        except OSError as error:
            return (
                f"reused full-gate PASS names environment file {path}, which "
                f"cannot be read: {error.strerror or error}"
            )
        if actual != digest:
            return (
                f"reused full-gate PASS names environment file {path} with SHA-256 "
                f"{digest}, but its bytes hash to {actual}"
            )
        values = Path(path)
    try:
        reuse = full_gate_reuse(
            root,
            measured,
            verified,
            implementation_report=implementation_report,
            gate=name,
            command=command,
            environment=values,
        )
    except RoundEvidenceError as error:
        return f"reused full-gate PASS from {measured} is not admitted: {error}"
    if reuse["reusable"]:
        return None
    return (
        f"reused full-gate PASS from {measured} is not admitted for {verified}: "
        + "; ".join(reuse["reasons"])
    )


def verification_global_checks(
    text: str,
    *,
    require_table: bool = False,
    root: Path | None = None,
    commit: str | None = None,
    implementation_report: str | None = None,
) -> tuple[bool, bool, bool]:
    """Read recorded checks, separating bad evidence from a measured failed gate.

    New reports own an explicit outcome/evidence table. Historical summaries are
    only claims: the Dashboard, Handoff and audit must substantiate them. Neither
    path runs commands, treats acceptance at-target totals as test-suite totals,
    nor treats an audit's product findings as an incomplete audit. With a
    ``root`` (draft preflight), a full-gate PASS must also be current for the
    report's own ``commit``; replay of committed reports passes no root. With
    an ``implementation_report`` too, a reused PASS must match that report's
    recorded run identity (``""`` names none and refuses a reuse claim).
    """
    lines = _visible(text)

    def refuse(reason: str) -> NoReturn:
        raise DraftError(
            "global-check evidence: " + reason + f"; {next_step(PREFLIGHT_COMMAND)}"
        )

    def unique_status(values: set[bool], name: str) -> bool | None:
        if len(values) > 1:
            refuse(f"contradictory results for {name}")
        return next(iter(values)) if values else None

    def plain(value: str) -> str:
        return value.replace("`", "").replace("*", "")

    for heading in ("## Dashboard", "## Handoff", "## Holistic audit"):
        if lines.count(heading) > 1:
            refuse(f"duplicate evidence section: {heading}")
    dashboard = "\n".join(_section(lines, "## Dashboard"))
    tests = re.findall(r"\|\s*Tests passing\s*\|\s*(\d+)\s*/\s*(\d+)\s*\|", dashboard)
    test_status = unique_status(
        {int(passed) > 0 and passed == total for passed, total in tests},
        "full regression",
    )
    handoff = plain("\n".join(_section(lines, "## Handoff")))
    gates = re.findall(r"exit(?: status)?\s+(-?\d+),?\s+(\d+) of (\d+) stages", handoff)
    gate_results = {
        int(exit_code) == 0 and int(passed) > 0 and passed == total
        for exit_code, passed, total in gates
    }
    gate_commands = re.findall(
        r"`([^`]+)` (?:recorded )?exit(?: status)?",
        "\n".join(_section(lines, "## Handoff")),
    )
    for line in _section(lines, "## Holistic audit"):
        if any(
            f"`{command}`" in line or f"`{command.split()[-1]}`" in line
            for command in gate_commands
        ):
            gate_results.update(
                int(code) == 0
                for code in re.findall(r"exit(?: status)?\s+(-?\d+)\b", plain(line))
            )
    gate_status = unique_status(gate_results, "quality gates")
    audit_lines = [
        line.strip()
        for line in _section(lines, "## Holistic audit")
        if line.strip() and not line.startswith("#") and line.strip() != "---"
    ]
    audit_status = None
    if audit_lines and not re.fullmatch(
        r"(?:none|n/a|unknown|todo|tbd|pending)(?:[.:— ].*)?",
        plain(audit_lines[0]).lower(),
    ):
        audit_status = not bool(
            re.fullmatch(
                r"(?:not run|not checked|skipped|incomplete|not performed|unavailable|blocked|failed)(?:[.:— ].*)?",
                plain(audit_lines[0]).lower(),
            )
        )
    recorded = (test_status, gate_status, audit_status)
    headings = [line for line in lines if line == "## Global checks"]
    summaries = [
        line.removeprefix("**Global checks:** ")
        for line in lines
        if line.startswith("**Global checks:** ")
    ]
    if len(headings) > 1 or len(summaries) > 1:
        refuse("duplicate Global checks declaration")
    if headings:
        if summaries:
            refuse("table and legacy Global checks summary cannot coexist")
        table = _section(lines, "## Global checks")
        rows = [_guard()._cells(line) for line in table if line.startswith("|")]
        if not rows or rows[0] != ["Check", "Outcome", "Evidence"]:
            refuse("Global checks needs Check / Outcome / Evidence columns")
        outcomes: dict[str, bool] = {}
        for cells in rows[1:]:
            if cells and all(re.fullmatch(r":?-+:?", cell) for cell in cells):
                continue
            if len(cells) != 3:
                refuse("Global checks row needs exactly three cells")
            name, outcome, evidence = cells
            if name not in GLOBAL_CHECK_NAMES or name in outcomes:
                refuse(f"unknown or repeated check: {name}")
            if outcome not in {"PASS", "FAIL", "NOT RUN"}:
                refuse(f"invalid outcome for {name}: {outcome}")
            if not evidence.strip(" `—-.") or evidence.strip().lower() in {
                "none",
                "n/a",
                "unknown",
            }:
                refuse(f"missing evidence for {name}")
            passed = outcome == "PASS"
            observed = recorded[GLOBAL_CHECK_NAMES.index(name)]
            if observed is not None and observed != passed:
                refuse(f"contradictory results for {name}")
            clean = plain(evidence)
            valid: bool | None = None
            if name in {"full regression", "quality gates"}:
                label = "tests" if name == "full regression" else "stages"
                counts = re.findall(rf"{label}\s+(\d+)\s*/\s*(\d+)", clean)
                # `gate-reuse exit 0` reports the reuse check, not the gate's run.
                exits = re.findall(
                    r"exit(?: status)?\s+(-?\d+)\b",
                    re.sub(r"gate-reuse\S*\s+exits?\s+0\b", "gate-reuse", clean),
                )
                if counts or exits:
                    valid = (
                        exits == ["0"]
                        and len(counts) == 1
                        and int(counts[0][0]) > 0
                        and counts[0][0] == counts[0][1]
                    )
            else:
                valid = "## Holistic audit" in evidence and audit_status is True
            if passed and valid is not True:
                refuse(f"missing or non-passing result evidence for {name}")
            if passed and root is not None and name != "holistic audit":
                stale = full_gate_currency_error(
                    root,
                    commit,
                    evidence,
                    name=name,
                    implementation_report=implementation_report,
                )
                if stale is not None:
                    refuse(f"{name}: {stale}")
            if not passed and valid is True:
                refuse(f"contradictory result evidence for {name}")
            outcomes[name] = passed
        if set(outcomes) != set(GLOBAL_CHECK_NAMES):
            refuse("Global checks must record all three checks exactly once")
        return (
            outcomes[GLOBAL_CHECK_NAMES[0]],
            outcomes[GLOBAL_CHECK_NAMES[1]],
            outcomes[GLOBAL_CHECK_NAMES[2]],
        )
    if require_table:
        refuse("new verification requires the Global checks outcome/evidence table")
    declared: set[str] = set()
    if summaries:
        # An annotation is opaque display text. Split only top-level commas;
        # unknown names or unbalanced annotations are format defects, not FAIL.
        chunks: list[str] = []
        depth = 0
        start = 0
        for index, char in enumerate(summaries[0]):
            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
            elif char == "," and depth == 0:
                chunks.append(summaries[0][start:index].strip())
                start = index + 1
            if depth < 0:
                refuse("unbalanced Global checks annotation")
        if depth:
            refuse("unbalanced Global checks annotation")
        chunks.append(summaries[0][start:].strip())
        for chunk in chunks:
            matched = re.fullmatch(
                r"(full regression|quality gates|holistic audit)(?: \(.+\))?", chunk
            )
            if matched is None or matched[1] in declared:
                refuse(f"unknown or repeated legacy check: {chunk}")
            if re.search(
                r"\b(?:fail(?:ed|ure)?|not run|not checked|blocked|incomplete|skipped)\b",
                chunk,
                re.IGNORECASE,
            ) or any(
                int(code) != 0
                for code in re.findall(r"exit(?: status)?\s+(-?\d+)\b", plain(chunk))
            ):
                refuse(f"negative outcome annotation in PASS summary: {matched[1]}")
            declared.add(matched[1])
    for name, result in zip(GLOBAL_CHECK_NAMES, recorded, strict=True):
        if result is None:
            refuse(f"missing recorded result for {name}")
        if name in declared and result is False:
            refuse(f"PASS summary contradicts recorded failure for {name}")
    return (recorded[0] is True, recorded[1] is True, recorded[2] is True)


CARD_REF = re.compile(r"(docs/[^\s`,;()]+\.md)#(?:(IMPL-\d+)|\{([^}]*)\})")


def _card_refs(value: str) -> set[str]:
    """Exact card refs, including the `path#{IMPL-1,IMPL-2}` shorthand."""
    canonical = canonical_ref
    refs: set[str] = set()
    for path, single, group in CARD_REF.findall(value):
        for card in [single] if single else re.findall(r"IMPL-\d+", group):
            refs.add(f"{canonical(path)}#{card}")
    return refs


def verification_iv_severities(
    text: str, report: str, guard: Any
) -> list[tuple[str, str]]:
    """Read each emitted IV's Severity cell."""
    from tools.round_close import RoundCloseError

    artifact, _ = guard._artifact_from_text(report, text)
    rows = []
    for line in guard._finding_sections(_visible(text)):
        cells = guard._cells(line)
        if not cells or not re.fullmatch(r"IV-\d+", cells[0]):
            continue
        ref = f"{canonical_ref(report)}#{cells[0]}"
        cell = artifact.severities.get(cells[0], "")
        match = SEVERITY_CELL_RE.fullmatch(cell)
        word = match.group("word").lower() if match else ""
        word = SEVERITY_ABBREVIATIONS.get(word, word)
        if word not in {"critical", "medium", "low"}:
            raise RoundCloseError(
                f"resume: {ref} Severity cell {cell!r} is not critical, medium or low"
                f"; {next_step()}"
            )
        rows.append((ref, word))
    return rows


def remeasurement_declaration_errors(lines: list[str], artifact: Any) -> list[str]:
    """A card measured outside the attempted set is a declared re-measurement.

    Resume derives re-measured cards from the measured rows, so the report must
    name each of them by exact ref in `Re-measured set` before it is committed.
    """
    chain = _section(lines, "## Verification chain")
    cards = _card_refs(
        _field(_section(lines, "## Verification moment"), "Attempted cards")
        or " ".join(line for line in chain if line.startswith("- Attempted set:"))
    )
    if not cards:
        return []
    declared = _card_refs(
        " ".join(line for line in chain if line.startswith("- Re-measured set:"))
    )
    measured = {
        card
        for card, outcome in artifact.verifications.items()
        if outcome != "not checked"
    }
    missing = sorted(measured - cards - declared)
    return (
        [
            "a card measured outside the attempted set must be listed by exact ref "
            "in `Re-measured set`: " + ", ".join(missing)
        ]
        if missing
        else []
    )


def repair_invocation_errors(
    artifact: Any, artifact_path: str, root: Path | None
) -> list[str]:
    """The guard's prospective `/start-impl` repair rule, applied to a draft.

    Committed verification is the guard's own `_committed_verified_card_refs`:
    the reports active at HEAD, at their committed bytes, so the draft — which
    is not history — never counts, and neither does any other untracked or
    staged report. A root placing `artifact_path` active at HEAD reads the
    bytes as history, which the rule never refuses; without a root the
    committed side cannot be read at all, so a strictly shaped span is refused
    rather than waved through.
    """
    if not artifact.repair_invocations:
        return []
    if root is None:
        return [
            "`/start-impl` repair invocation validation requires the repository root"
        ]
    history = _guard()._committed_history(root, artifact_path)
    if isinstance(history, str):
        return [f"{artifact_path}: {history}"]
    if history:
        return []
    current = {item.path: item for item in _guard().analyze(root).artifacts}
    committed, errors = _guard()._committed_verified_card_refs(root, current)
    if errors:
        return [f"{artifact_path}: {error}" for error in errors]
    return list(_guard().repair_invocation_refusals(artifact, committed))


def chain_head_errors(text: str, *, root: Path, artifact_path: str) -> list[str]:
    """A report's previous head against its guide's chain, as the chain reader reads it.

    `source_errors` binds the cells to each other; this binds the value to the
    committed verification chain of the guide it names. The execution feedback a
    writer ran with — a target-IV replan's source verification on that guide's
    first pass — is `Verification feedback`, never the previous head.
    """
    standalone = standalone_sources(text)
    try:
        sources = _tuple(standalone[0]) if len(standalone) == 1 else []
    except DraftError:
        sources = []
    if len(sources) != 2:
        return []  # source_errors names the malformed tuple
    from tools import round_close

    errors: list[str]
    try:
        expected = round_close.chain_feeding_head(
            root,
            sources[0],
            [artifact_path, *round_close.attempt_lineage(root, text, artifact_path)],
        )
    except round_close.RoundCloseError as error:
        errors = [str(error)]
    else:
        # The Source's members after its guide are the attempt's execution
        # feedback; `none` names no previous head, so none.
        stated, chained = (
            attempt_identity.report_identity(
                [
                    sources[0],
                    *([] if head is None else [round_close.canonical_ref(head)]),
                ],
                None,
                (),
            )
            for head in (None if sources[1] == "none" else sources[1], expected or None)
        )
        if not attempt_identity.compare(stated, chained):
            return []
        errors = [
            f"Source names `{sources[1]}` as the previous verification-chain head, "
            "but "
            + (
                "its guide's own chain had no verification before this attempt: "
                "record `none`"
                if expected is None
                else f"its guide's own chain head is `{expected}`"
            )
            + "; a replan source or other execution feedback is Verification feedback"
        ]
    try:
        successor = round_close.committed_successor(root, artifact_path)
    except round_close.RoundCloseError:
        successor = None
    if successor is not None:
        errors[-1] += (
            f"; committed `{successor}` supersedes this report: verify that one"
        )
    return errors


def source_reports_errors(text: str, *, root: Path, artifact_path: str) -> list[str]:
    """A delivery report's declared `Source reports` against the set resume accepts.

    `source_errors` binds the cells to each other and to a caller-supplied tuple;
    this binds the value to its guide through `round_close.source_report_tuples`,
    the set `resume` reads, so a value resume refuses once committed is refused
    while the report is editable (pragmatic v159 CR-01). ``artifact_path`` names
    the report in the refusal. A guide or Goal package the set cannot be read
    from is the refusal of the readers that own it, never this one's.
    """
    from tools import round_close

    standalone = standalone_sources(text)
    try:
        sources = _tuple(standalone[0]) if len(standalone) == 1 else []
    except DraftError:
        return []  # source_errors names the malformed tuple
    if not sources or round_close._logical_field(text, "Source reports") is None:
        return []
    try:
        accepted = round_close.accepted_source_reports(root, sources[0])
    except round_close.RoundCloseError:
        return []
    refusal = round_close.source_reports_refusal(text, accepted)
    if refusal is None:
        return []
    named = " or ".join(", ".join(f"`{path}`" for path in item) for item in accepted)
    return [f"{artifact_path}: {refusal}; a report of `{sources[0]}` declares {named}"]


def wave_gate_status_errors(
    text: str, *, root: Path, artifact_path: str, guide: str
) -> list[str]:
    """Read one admissible gate status for every execution wave in the guide."""
    from tools import tier_honouring, wave_driver

    try:
        skill_path = root / "start-impl/SKILL.md"
        if not skill_path.is_file():
            skill_path = Path(__file__).resolve().parents[1] / "start-impl/SKILL.md"
        field = published_wave_gate_field(skill_path.read_text(encoding="utf-8"))
        if "\n" + wave_driver.PLAN_HEADING not in "\n" + guide:
            return []  # a guide with no plan declares no wave to record
        plan = wave_driver.plan_section(guide)
        all_cards = set(wave_driver.card_headings(guide))
    except (OSError, ValueError, WaveGateFieldError) as error:
        return [f"wave gate status: {error}"]
    waves = sorted(
        {
            int(match.group(1))
            for line in plan.splitlines()
            if (match := tier_honouring.WAVE_HEADING.match(line)) is not None
        }
    )
    if not waves:
        return []
    by_wave: dict[int, set[str]] = {wave: set() for wave in waves}
    for wave, entry in tier_honouring._agent_entries_by_wave(plan):
        by_wave.setdefault(wave, set()).update(tier_honouring.entry_cards(entry))
    guard = _guard()
    artifact, _ = guard._artifact_from_text(artifact_path, text)
    history = guard._committed_history(root, artifact_path)
    attempted = guard.effective_attempted_cards(artifact, committed=history is True)
    attempted_ids = {
        _card_key(canonical_ref(ref)).rsplit("#", 1)[-1] for ref in attempted
    }
    selective = bool(attempted_ids) and attempted_ids < all_cards

    prefix = f"- **{field}:**"
    lines = [
        line.strip()[len(prefix) :]
        for line in _visible(text)
        if line.strip().startswith(prefix)
    ]
    errors: list[str] = []
    if len(lines) > 1:
        errors.append("wave gate status field is repeated")
    entries = list(WAVE_GATE_ENTRY.finditer(lines[0] if lines else ""))
    run_wave = int(entries[0][1]) if len(entries) == 1 else None
    if run_wave and attempted_ids - by_wave.get(run_wave, set()):
        from tools import round_close, round_evidence

        feedback = round_close.source_field(text)
        if (
            len(feedback) == 2
            and round_evidence.repair_wave_plan(
                guide, run_wave, sorted(attempted_ids), feedback[1]
            )
            != guide
        ):
            waves = [run_wave]
            by_wave = {run_wave: attempted_ids}
    recorded: dict[int, list[str]] = {}
    for match in entries:
        number, status = int(match.group(1)), match.group(2).strip()
        recorded.setdefault(number, []).append(status)
        if number not in by_wave:
            errors.append(f"wave {number}: guide declares no execution wave {number}")
    for wave in waves:
        statuses = recorded.get(wave, [])
        if not statuses:
            errors.append(
                f"wave {wave}: the round record carries no wave gate exit status"
            )
            continue
        if len(statuses) != 1:
            errors.append(f"wave {wave}: wave gate exit status is repeated")
            continue
        status = statuses[0]
        if status == "not attempted":
            cards = by_wave[wave]
            if not selective:
                errors.append(
                    f"wave {wave}: `not attempted` is allowed only for a selective repair"
                )
            elif not cards:
                errors.append(
                    f"wave {wave}: a cardless integration wave cannot be `not attempted`"
                )
            elif cards & attempted_ids:
                errors.append(
                    f"wave {wave}: `not attempted` includes attempted cards "
                    + ", ".join(sorted(cards & attempted_ids))
                )
            continue
        if GATE_EXIT_WITH_MARKER_LOG.fullmatch(status):
            continue
        if GATE_EXIT_CODE.fullmatch(status):
            errors.append(
                f"wave {wave}: {status!r} is a bare exit code with no completion "
                "evidence — indistinguishable from a backgrounded launch's own return "
                "or a harness completion notification nobody observed"
            )
            continue
        blocked = WAVE_BLOCKED_STATUS.fullmatch(status)
        if blocked is not None:
            if not blocked.group(1).strip():
                errors.append(f"wave {wave}: `blocked` carries no exact reason")
            continue
        errors.append(
            f"wave {wave}: {status!r} is neither the gate's own exit code with "
            "completion evidence nor a `blocked` absence carrying an exact reason"
        )
    return errors


def implementation_readiness_errors(
    text: str, *, root: Path, artifact_path: str
) -> list[str]:
    """Run the consumer readers resume will apply to this implementation report."""
    root = root.resolve()
    standalone = standalone_sources(text)
    try:
        sources = _tuple(standalone[0]) if len(standalone) == 1 else []
    except DraftError:
        return []  # source_errors owns malformed source tuples
    if len(sources) != 2:
        return []
    from tools import round_close

    errors = []
    new_report = _guard()._committed_history(root, artifact_path) is not True
    if new_report:
        # A committed report's head and `Source reports` are not judged.
        errors += chain_head_errors(text, root=root, artifact_path=artifact_path)
        errors += source_reports_errors(text, root=root, artifact_path=artifact_path)
    errors.extend(
        unadmitted_writer_errors(text, root=root, artifact_path=artifact_path)
    )
    guide_text: str | None = None
    try:
        _guide_path, guide_text = round_close._committed_text(root, sources[0])
        guide_region = round_close._metadata_region(guide_text)
        # A guide declaring any package identity field is held to the whole tuple.
        if any(
            round_close._metadata_field(guide_region, field) is not None
            for field in round_close.PACKAGE_IDENTITY
        ):
            report_package = round_close._resume_package_tuple(text)
            guide_package = round_close._resume_package_tuple(guide_text)
            if report_package != guide_package:
                errors.append("resume: implementation belongs to another Goal package")
    except round_close.RoundCloseError as error:
        errors.append(str(error))
    if guide_text is not None:
        errors.extend(
            wave_gate_status_errors(
                text, root=root, artifact_path=artifact_path, guide=guide_text
            )
        )
        if new_report:
            errors.extend(_implementation_evidence_errors(_visible(text), guide_text))
    try:
        round_close.attempt_measurement_corrections(root, sources[0], sources[1], text)
    except (round_close.RoundCloseError, OSError, ValueError) as error:
        errors.append(str(error))
    if (
        _field(_visible(text), "Measurement repair supplement") is None
        and sources[1] != "none"
    ):
        try:
            previous_path, previous_text = round_close._committed_text(root, sources[1])
            from tools.reader_adjudications import read_reader_adjudications

            adjudications = read_reader_adjudications(
                previous_text, artifact_path=previous_path, root=root
            )
            guard = _guard()
            artifact, _ = guard._artifact_from_text(artifact_path, text)
            committed = guard._committed_history(root, artifact_path) is True
            attempted = {
                _card_key(canonical_ref(ref))
                for ref in guard.effective_attempted_cards(
                    artifact, committed=committed
                )
            }
            for finding, binding in adjudications.items():
                card = canonical_ref(binding["card"])
                if _card_key(card) in attempted:
                    errors.append(
                        f"{previous_path}#{finding} adjudicates a reader defect for "
                        f"attempted {card}; record - **Measurement repair supplement:** "
                        "<path> or none"
                    )
        except (round_close.RoundCloseError, OSError, ValueError) as error:
            errors.append(f"resume reader adjudications: {error}")
    return list(dict.fromkeys(errors))


def unadmitted_writer_errors(text: str, *, root: Path, artifact_path: str) -> list[str]:
    """Bind attempted-card deviations to committed unadmitted-writer acts."""
    from tools import round_evidence

    root = root.resolve()
    sources = standalone_sources(text)
    try:
        source_tuple = _tuple(sources[0]) if len(sources) == 1 else []
    except DraftError:
        return []
    if len(source_tuple) != 2:
        return []
    acts = round_evidence.unadmitted_writer_acts(root, guide=source_tuple[0])
    if not acts:
        section = _section(_visible(text), "## Deviations from plan")
        return [
            "unadmitted writer: remove unsupported deviation line: " + deviation["line"]
            for deviation in round_evidence.unadmitted_writer_deviations(
                "\n".join(section)
            )
        ]

    try:
        attempt_base = attempt_base_commit(text, root)
    except DraftError as error:
        return [f"unadmitted writer: cannot establish attempt base: {error}"]
    result_value = _field(_visible(text), "Result commit")
    result_commit = result_value.strip().strip("`") if result_value else ""
    if not re.fullmatch(r"[0-9a-f]{40}", result_commit):
        return [
            "unadmitted writer: a report with a matching committed act needs a full "
            "Result commit SHA to bind its deviations"
        ]

    in_attempt: list[dict[str, Any]] = []
    for act in acts:
        commits = act["commits"]
        if all(
            commit != attempt_base
            and _commit_is_ancestor(root, attempt_base, commit)
            and _commit_is_ancestor(root, commit, result_commit)
            for commit in commits
        ):
            in_attempt.append(act)
    guard = _guard()
    artifact, _ = guard._artifact_from_text(artifact_path, text)
    committed = guard._committed_history(root, artifact_path) is True
    attempted = {
        _card_key(canonical_ref(ref)).rsplit("#", 1)[-1]
        for ref in guard.effective_attempted_cards(artifact, committed=committed)
    }
    visible = _visible(text)
    section = _section(visible, "## Deviations from plan")
    deviations = round_evidence.unadmitted_writer_deviations("\n".join(section))
    expected: dict[tuple[str, str, tuple[str, ...]], str] = {}
    for act in in_attempt:
        for card in act["cards"]:
            if card in attempted:
                key: tuple[str, str, tuple[str, ...]] = (
                    card,
                    canonical_ref(act["decision"]),
                    tuple(act["commits"]),
                )
                line = (
                    f"unadmitted-writer: {card} — launch not admitted; decision "
                    f"`{act['decision']}`; commits "
                    + ", ".join(f"`{commit}`" for commit in act["commits"])
                    + "; native record none; tier unknown; model unknown; effort "
                    "unknown; cost unknown"
                )
                expected[key] = line

    errors: list[str] = []
    seen: dict[tuple[str, str, tuple[str, ...]], int] = {}
    seen_lines: dict[tuple[str, str, tuple[str, ...]], list[str]] = {}
    for deviation in deviations:
        line = deviation["line"]
        key = (
            deviation["card"],
            canonical_ref(deviation["decision"]),
            tuple(deviation["commits"]),
        )
        seen[key] = seen.get(key, 0) + 1
        seen_lines.setdefault(key, []).append(line)
        if key not in expected:
            errors.append(
                f"unadmitted writer: remove unsupported deviation line: {line}"
            )
        elif deviation["card"] not in attempted:
            errors.append(
                f"unadmitted writer: remove deviation for unattempted card: {line}"
            )
    for key, line in expected.items():
        if seen.get(key, 0) == 0:
            message = f"unadmitted writer: add exactly one deviation line: {line}"
            if committed:
                message += (
                    f"; `{artifact_path}` is committed history, so carry the line "
                    "in its same-attempt successor: the same facts through "
                    f"`round_close.py draft` plus `## Superseded report` reading "
                    f"This report supersedes `{artifact_path}` for the same delivery "
                    "round and attempted card subset."
                )
            errors.append(message)
        elif seen[key] > 1:
            errors.append(
                "unadmitted writer: remove duplicate deviation line: "
                + seen_lines[key][-1]
            )
    return errors


PAYLOAD_EVIDENCE_PREFIX = "probe-payload:v1:"


PAYLOAD_EVIDENCE_KEYS = ("after", "before", "new", "old", "target")


@dataclass(frozen=True)
class ProbePayloadEvidence:
    """The five strings encoded by one canonical inline probe payload."""

    target: str
    before: str
    old: str
    new: str
    after: str

    @property
    def payload_old(self) -> bytes:
        return (self.before + self.old + self.after).encode("utf-8")

    @property
    def payload_new(self) -> bytes:
        return (self.before + self.new + self.after).encode("utf-8")


def _canonical_payload_json(evidence: ProbePayloadEvidence) -> bytes:
    values = {
        "after": evidence.after,
        "before": evidence.before,
        "new": evidence.new,
        "old": evidence.old,
        "target": evidence.target,
    }
    return json.dumps(
        values, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def encode_probe_payload(evidence: ProbePayloadEvidence) -> str:
    """Canonical report cell: unpadded base64url over canonical UTF-8 JSON."""
    encoded = base64.urlsafe_b64encode(_canonical_payload_json(evidence)).decode(
        "ascii"
    )
    return PAYLOAD_EVIDENCE_PREFIX + encoded.rstrip("=")


def _repo_relative_target(value: str) -> bool:
    if (
        not value
        or value in (".", "..")
        or "\\" in value
        or any(ord(character) < 32 or character == "`" for character in value)
    ):
        return False
    path = PurePosixPath(value)
    return (
        not path.is_absolute()
        and path.as_posix() == value
        and all(part not in ("", ".", "..") for part in path.parts)
    )


def decode_probe_payload(cell: str) -> ProbePayloadEvidence:
    """Decode only the lifecycle's exact v1 representation; reject lookalikes."""
    rendered = cell.strip()
    if rendered.startswith("`") or rendered.endswith("`"):
        if not (rendered.startswith("`") and rendered.endswith("`")):
            raise ValueError(
                "payload has an unmatched Markdown code delimiter"
                f"; {next_step(PREFLIGHT_COMMAND)}"
            )
        rendered = rendered[1:-1]
    if not rendered.startswith(PAYLOAD_EVIDENCE_PREFIX):
        raise ValueError(
            "payload is absent or is not the canonical v1 representation"
            f"; {next_step(PREFLIGHT_COMMAND)}"
        )
    suffix = rendered.removeprefix(PAYLOAD_EVIDENCE_PREFIX)
    if not suffix or not re.fullmatch(r"[A-Za-z0-9_-]+", suffix):
        raise ValueError(
            f"payload suffix is not unpadded base64url; {next_step(PREFLIGHT_COMMAND)}"
        )
    if len(suffix) % 4 == 1:
        raise ValueError(
            "payload suffix has an impossible base64url length"
            f"; {next_step(PREFLIGHT_COMMAND)}"
        )
    padded = suffix + "=" * (-len(suffix) % 4)
    try:
        raw = base64.b64decode(padded, altchars=b"-_", validate=True)
        decoded_text = raw.decode("utf-8")
    except (binascii.Error, UnicodeDecodeError) as error:
        raise ValueError(
            "payload suffix is not canonical UTF-8 base64url"
            f"; {next_step(PREFLIGHT_COMMAND)}"
        ) from error

    def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
        result: dict[str, object] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(
                    f"payload repeats JSON key {key!r}; {next_step(PREFLIGHT_COMMAND)}"
                )
            result[key] = value
        return result

    try:
        values = json.loads(decoded_text, object_pairs_hook=unique_object)
    except (json.JSONDecodeError, ValueError) as error:
        raise ValueError(
            f"payload suffix is not canonical JSON; {next_step(PREFLIGHT_COMMAND)}"
        ) from error
    if not isinstance(values, dict) or tuple(values) != PAYLOAD_EVIDENCE_KEYS:
        raise ValueError(
            f"payload JSON must carry exactly the ordered keys {PAYLOAD_EVIDENCE_KEYS!r}"
            f"; {next_step(PREFLIGHT_COMMAND)}"
        )
    if any(not isinstance(values[key], str) for key in PAYLOAD_EVIDENCE_KEYS):
        raise ValueError(
            f"every payload JSON value must be a string; {next_step(PREFLIGHT_COMMAND)}"
        )
    evidence = ProbePayloadEvidence(
        target=values["target"],
        before=values["before"],
        old=values["old"],
        new=values["new"],
        after=values["after"],
    )
    try:
        canonical = _canonical_payload_json(evidence)
    except UnicodeEncodeError as error:
        raise ValueError(
            "payload contains a non-UTF-8 Unicode surrogate"
            f"; {next_step(PREFLIGHT_COMMAND)}"
        ) from error
    if raw != canonical or encode_probe_payload(evidence) != rendered:
        raise ValueError(
            "payload JSON/base64url is not in its one canonical form"
            f"; {next_step(PREFLIGHT_COMMAND)}"
        )
    if not _repo_relative_target(evidence.target):
        raise ValueError(
            "payload target is not a safe repository-relative path"
            f"; {next_step(PREFLIGHT_COMMAND)}"
        )
    if not evidence.payload_old:
        raise ValueError(
            f"derived payload_old is empty; {next_step(PREFLIGHT_COMMAND)}"
        )
    if evidence.payload_old == evidence.payload_new:
        raise ValueError(
            "the derived replacement does not change bytes"
            f"; {next_step(PREFLIGHT_COMMAND)}"
        )
    return evidence


#: The report-cell rules' prospective boundary; the staged gate skips the rules
#: where it does not resolve (a consumer repository), and so does preflight.
REPORT_CELL_RULE_COMMIT = "98ac37b935189a79d9ef22d62a82faf3cee7bb7c"
#: The staged gate's four card-cell readers live in `tests/`
#: (`_prospective_report_cell_violations`), so preflight runs them in a child:
#: importing `tests` puts a git shim on `PATH` and swaps the host-gate lock. Each of
#: v70, v76, v109 and v131 lost one protected verifier run to a draft this preflight
#: admitted and those readers refused.
_CARD_CELL_READERS = """import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[2])
from tests import test_report_content_contract
from tests import test_report_content_contract_2 as gate
text = sys.stdin.read()
root = Path(sys.argv[1])
print(json.dumps(gate._prospective_report_cell_violations(text, record=None, root=root)))
"""


def card_cell_reader_errors(text: str, *, root: Path) -> list[str]:
    """The staged report-cell readers' refusals of a draft, where they apply."""
    toolkit = str(Path(__file__).resolve().parents[1])
    rule = f"{REPORT_CELL_RULE_COMMIT}^{{commit}}"
    try:
        known = subprocess.run(
            ("git", "-C", str(root), "cat-file", "-e", rule),
            capture_output=True,
            check=False,
        )
    except OSError:
        return []
    if known.returncode != 0:
        return []
    try:
        done = subprocess.run(
            [sys.executable, "-c", _CARD_CELL_READERS, str(root), toolkit],
            input=text,
            capture_output=True,
            text=True,
            cwd=toolkit,
            timeout=300,
            check=False,
        )
        errors = json.loads(done.stdout) if done.returncode == 0 else None
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
        errors = None
    if isinstance(errors, list) and all(isinstance(item, str) for item in errors):
        return errors
    return ["the staged card-cell readers did not run, so this draft is unchecked"]


#: v146 CR-01: the selector, subject and target a staged-gate dry run must not inherit.
#: An exported value would narrow or redirect the gate the dry run reproduces.
STAGED_GATE_INHERITED = (
    "LIFECYCLE_GATE_SCOPE",
    "LIFECYCLE_GATE_STAGED_PATHS",
    "LIFECYCLE_GATE_TARGET_ROOT",
)
STAGED_GATE_TIMEOUT_SECONDS = 1800
_GATE_FAILURE = re.compile(r"^(FAIL|ERROR): (\S+ \([^()\s]+\))(.*)$")
_GATE_REASON = re.compile(r"^[A-Za-z_][\w.]*(?:Error|Exception)\b")


def _run_staged_gate(
    argv: Sequence[str], *, cwd: Path, env: Mapping[str, str]
) -> subprocess.CompletedProcess[str]:
    """Run the staged-role dispatcher once; the one seam the dry run's tests replace."""
    return subprocess.run(
        list(argv),
        cwd=cwd,
        env=dict(env),
        capture_output=True,
        text=True,
        timeout=STAGED_GATE_TIMEOUT_SECONDS,
        check=False,
    )


def _staged_gate_refusals(status: int, transcript: str) -> list[str]:
    """One line per failing gate test, with the first error line its traceback ends on."""
    lines = transcript.splitlines()
    refusals = []
    for index, line in enumerate(lines):
        match = _GATE_FAILURE.match(line)
        if match is None:
            continue
        reason = ""
        for candidate in lines[index + 1 :]:
            if _GATE_FAILURE.match(candidate) or candidate.startswith("Ran "):
                break
            if _GATE_REASON.match(candidate.strip()):
                reason = candidate.strip()[:300]
                break
        refusals.append(
            f"staged role gate {match[1]}: {match[2]}{match[3]}: {reason}".rstrip(": ")
        )
    if refusals:
        return refusals
    tail = next((line for line in reversed(lines) if line.strip()), "")
    return [f"staged role gate refused this draft (exit {status}): {tail[-300:]}"]


def staged_gate_errors(text: str, *, root: Path, artifact_path: str) -> list[str]:
    """The staged role gate's refusals of this draft, read before publication.

    v146 CR-01: preflight ran a named subset of the staged readers, so each reader
    outside it reached a producer only at commit — after a protected run whose report
    names its clean HEAD (v70, v76, v109, v131 and the 16.12.48 verifier each lost a
    run that way). This runs the dispatcher the commit runs, for the role the path
    selects, in a disposable shared clone of ``root`` at HEAD with the draft staged at
    ``artifact_path``. ``root`` is never written; Markdown is never executed.
    """
    pure = PurePosixPath(artifact_path)
    if not artifact_path or pure.is_absolute() or ".." in pure.parts:
        return [f"staged gate dry run refuses the artifact path {artifact_path!r}"]
    root = Path(root).resolve()
    toolkit = Path(__file__).resolve().parents[1]
    environment = {
        key: value
        for key, value in os.environ.items()
        if key not in STAGED_GATE_INHERITED
    }
    head = subprocess.run(
        ("git", "-C", str(root), "rev-parse", "--verify", "HEAD^{commit}"),
        capture_output=True,
        text=True,
        check=False,
    )
    if head.returncode != 0:
        return ["staged gate dry run: the target's HEAD does not resolve"]
    with tempfile.TemporaryDirectory(prefix="plumbrule-preflight-gate-") as directory:
        clone = Path(directory) / "target"
        for step in (
            (
                "git",
                "clone",
                "--shared",
                "--quiet",
                "--no-checkout",
                str(root),
                str(clone),
            ),
            (
                "git",
                "-C",
                str(clone),
                "checkout",
                "--quiet",
                "--detach",
                head.stdout.strip(),
            ),
        ):
            done = subprocess.run(
                step, capture_output=True, text=True, env=environment, check=False
            )
            if done.returncode != 0:
                return [
                    f"staged gate dry run could not clone the target: {done.stderr.strip()[-300:]}"
                ]
        draft = clone / pure
        draft.parent.mkdir(parents=True, exist_ok=True)
        draft.write_text(text, encoding="utf-8")
        added = subprocess.run(
            ("git", "-C", str(clone), "add", "--", artifact_path),
            capture_output=True,
            text=True,
            env=environment,
            check=False,
        )
        if added.returncode != 0:
            return [
                f"staged gate dry run could not stage the draft: {added.stderr.strip()[-300:]}"
            ]
        # The toolkit gating itself reads its own tree as the subject, so the clone's
        # dispatcher runs; any other target is gated by this toolkit, as at commit.
        home = clone if root == toolkit else toolkit
        try:
            gate = _run_staged_gate(
                (
                    sys.executable,
                    str(home / "tools" / "lifecycle_gate_dispatch.py"),
                    "--root",
                    str(clone),
                    "--path",
                    artifact_path,
                    "--execute",
                ),
                cwd=home,
                env=environment,
            )
        except (OSError, subprocess.SubprocessError) as error:
            return [
                f"the staged role gate did not run, so this draft is unchecked: {error}"
            ]
    if gate.returncode == 0:
        return []
    return _staged_gate_refusals(gate.returncode, f"{gate.stdout}\n{gate.stderr}")


PROBE_PAYLOAD_COLUMN = "Payload (old → new)"


def probe_payload_errors(text: str) -> list[str]:
    """Each `## Probe results` Payload cell the staged gate's own decoder refuses.

    It is the gate's function, not a copy: `tests/test_report_content_contract_2.py`
    imports `decode_probe_payload` from here, so a draft preflight admits is never a
    payload the staged gate refuses (v119 CR-03, the v114 class).
    """
    rows = [
        _guard()._cells(line)
        for line in _section(_visible(text), "## Probe results")
        if line.startswith("|")
    ]
    if not rows or PROBE_PAYLOAD_COLUMN not in rows[0]:
        return []
    column = rows[0].index(PROBE_PAYLOAD_COLUMN)
    data = [
        cells
        for cells in rows[1:]
        if not (cells and all(re.fullmatch(r":?-+:?", cell) for cell in cells))
    ]
    errors = []
    for number, cells in enumerate(data, start=1):
        try:
            decode_probe_payload(cells[column] if column < len(cells) else "")
        except ValueError as error:
            errors.append(f"Probe results row {number}: {error}")
    return errors


PROBE_BATCH_LINE = re.compile(r"(?:- )?Probe batch `(batch-\d+)`: `([^`]+)`")
PROBE_BATCH_CELL = re.compile(r"`?(batch-\d+) --spec ([^`\s]+)`?")


def probe_command_errors(text: str) -> list[str]:
    """Each `## Probe results` Command cell naming a batch run its section never declared.

    v128 CR-01: a batch's exact `run-probes` call is written once, as
    ``Probe batch `batch-N`: `<call>` ``, and each of its rows writes
    `batch-N --spec <its spec>`, so a batch of N specs no longer repeats N
    `--spec` arguments in every row, and is never re-run to shorten them. The
    row stays bound to the one declared run: an undeclared batch, a spec outside
    it, a twice-declared batch and a call that is not `run-probes … --json`
    refuse. A Command cell in any other form is not read here.
    """
    lines = _section(_visible(text), "## Probe results")
    errors: list[str] = []
    batches: dict[str, list[str]] = {}
    for line in lines:
        if (declared := PROBE_BATCH_LINE.fullmatch(line.strip())) is None:
            continue
        name, call = declared.groups()
        argv = call.split()
        runs = any(
            word.endswith("scratch_workspace.py")
            and argv[index + 1 : index + 2] == ["run-probes"]
            for index, word in enumerate(argv)
        )
        if name in batches or not runs or "--json" not in argv:
            errors.append(f"Probe batch {name}: one `run-probes … --json` call each")
        batches[name] = [
            argv[i + 1] for i, word in enumerate(argv[:-1]) if word == "--spec"
        ]
    rows = [_guard()._cells(line) for line in lines if line.startswith("|")]
    if not rows or "Command" not in rows[0]:
        return errors
    column = rows[0].index("Command")
    data = [
        cells
        for cells in rows[1:]
        if not all(re.fullmatch(r":?-+:?", c) for c in cells)
    ]
    for number, cells in enumerate(data, start=1):
        cited = PROBE_BATCH_CELL.fullmatch(cells[column] if column < len(cells) else "")
        if cited is not None and cited[2] not in batches.get(cited[1], ()):
            errors.append(
                f"Probe results row {number}: {cited[2]} is no --spec of a declared "
                f"Probe batch {cited[1]}"
            )
    return errors


FENCE_OPENER = re.compile(r"^(`{3,}|~{3,})")


def fenced_line_indices(lines: list[str]) -> set[int]:
    """Indices of every line inside a fenced code block, fence lines included.

    Both this repository's instruction files put headings inside fenced report
    templates, so an unmasked `^## ` search finds a heading no reader treats as a
    section of the document.
    """
    fenced: set[int] = set()
    marker: str | None = None
    for index, line in enumerate(lines):
        opener = FENCE_OPENER.match(line.strip())
        if marker is None:
            if opener:
                marker = opener.group(1)[0] * 3
                fenced.add(index)
            continue
        fenced.add(index)
        if opener and opener.group(1).startswith(marker):
            marker = None
    return fenced


READ_HOW_COMMAND_HEADS = frozenset(
    {
        "awk",
        "bash",
        "cat",
        "cd",
        "git",
        "grep",
        "head",
        "ls",
        "node",
        "npm",
        "php",
        "python",
        "python3",
        "rg",
        "sed",
        "sh",
        "shasum",
        "sort",
        "tail",
        "timeout",
        "wc",
    }
)

INLINE_CODE_SPAN = re.compile(r"^`{1,2}\s*(?P<span>[^`]+?)\s*`{1,2}")


_ASSIGNMENT = re.compile(r"[A-Za-z_]\w*\+?=")


def program_words(argv: list[str]) -> list[str]:
    """The words from the program on: leading assignments and their `&&` dropped."""
    index = 0
    while index < len(argv) and _ASSIGNMENT.match(argv[index]):
        # `shlex` splits an unquoted `$(command words)`, so read to its `)`.
        substitution, depth = "$(" in argv[index], 0
        while index < len(argv):
            if substitution:
                depth += argv[index].count("(") - argv[index].count(")")
            index += 1
            if depth <= 0:
                break
        if argv[index : index + 1] == ["&&"]:
            index += 1
    return argv[index:]


def read_how_command(cell: str) -> str | None:
    """The shell command a `Read how` cell prescribes, or None for a manual reading.

    A manual observation is admissible, so this fails toward *manual*: an unknown
    program, read after any leading assignments, is prose and never parsed.
    """
    cell = cell.strip()
    span = INLINE_CODE_SPAN.match(cell)
    text = (span.group("span") if span else cell.split(" — ")[0]).strip()
    if not text:
        return None
    words = text.split(maxsplit=1)
    if _ASSIGNMENT.match(words[0]):
        try:
            words = program_words(shlex.split(text))
        except ValueError:
            return None
    return text if words and words[0] in READ_HOW_COMMAND_HEADS else None


# `OP-02` — a reading that reaches its observable through a proxy declares it and
# carries a negative control. These readers are structural by construction: argv is
# split with `shlex`, a `python3 -c` payload is walked as an AST, and the
# declaration is parsed as labelled fields of the cell. Nothing here asks whether a
# substring appears in a report, which is the defect class the rule exists to catch.
PROXY_COMMAND_HEADS = frozenset({"awk", "grep", "head", "rg", "sed", "tail"})
PROXY_SUBSTRING_METHODS = frozenset(
    {"count", "endswith", "find", "index", "rfind", "rindex", "startswith"}
)
PROXY_ORDINAL_METHODS = frozenset({"partition", "rpartition", "rsplit", "split"})
PROXY_DECLARATION = re.compile(
    r"(?i)\bproxy:\s*(?P<matches>[^;]*?)\s*;\s*negative control:\s*(?P<control>.*)",
    re.DOTALL,
)


def _dash_c_payload(argv: list[str]) -> str | None:
    """The `-c` payload of a Python invocation, or None when there is not one."""
    argv = program_words(argv)
    if not argv or argv[0] not in {"python", "python3"}:
        return None
    for index, token in enumerate(argv):
        if token == "-c" and index + 1 < len(argv):
            return argv[index + 1]
    return None


def proxy_reading_reasons(command: str) -> list[str]:
    """Why *command* reaches its observable through a proxy, or [] when it is exact.

    A command that will not parse is reported as exact, the direction
    `read_how_command` already fails in: the obligation is on the author, and a
    reader that guessed would refuse rows written in good faith.
    """
    try:
        argv = program_words(shlex.split(command))
    except ValueError:
        return []
    if not argv:
        return []
    reasons: list[str] = []
    head = Path(argv[0]).name
    if head in PROXY_COMMAND_HEADS:
        reasons.append(f"`{head}` matches text rather than reading a structured value")
    if head == "git" and any(token.startswith(("-S", "-G")) for token in argv[1:]):
        reasons.append("`git log -S/-G` searches content for a string")
    if (
        head == "php"
        and "-r" in argv[1:-1]
        and re.search(r"(?i)\bpreg_\w+\s*\(", argv[argv.index("-r") + 1])
    ):
        reasons.append("`php -r` calls `preg_*`, a regular-expression match")
    payload = _dash_c_payload(argv)
    if payload is None:
        return sorted(dict.fromkeys(reasons))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        try:
            tree = ast.parse(payload)
        except SyntaxError:
            return sorted(dict.fromkeys(reasons))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            attribute = node.func.attr
            if isinstance(node.func.value, ast.Name) and node.func.value.id == "re":
                reasons.append(f"`re.{attribute}` is a regular-expression match")
            elif attribute in PROXY_SUBSTRING_METHODS:
                reasons.append(f"`.{attribute}(` is a substring reading")
        elif isinstance(node, ast.Compare) and any(
            isinstance(operator, (ast.In, ast.NotIn)) for operator in node.ops
        ):
            if isinstance(node.left, ast.Constant) and isinstance(node.left.value, str):
                reasons.append("`in` tests for a substring")
        elif isinstance(node, ast.Subscript) and isinstance(node.value, ast.Call):
            function = node.value.func
            if (
                isinstance(function, ast.Attribute)
                and function.attr in PROXY_ORDINAL_METHODS
                and isinstance(node.slice, ast.Constant)
                and isinstance(node.slice.value, int)
            ):
                reasons.append(
                    f"`.{function.attr}(...)[{node.slice.value}]` takes an ordinal "
                    "occurrence"
                )
    return sorted(dict.fromkeys(reasons))


def proxy_declaration_defect(cell: str) -> str | None:
    """Why *cell* does not carry the declaration the rule asks of a proxy reading."""
    match = PROXY_DECLARATION.search(cell)
    if match is None:
        return (
            "reaches its observable through a proxy without declaring it as "
            "`proxy: {what it matches}; negative control: {named input} → {result}`"
        )
    if not match.group("matches").strip():
        return "declares a proxy without saying what the reading matches"
    named, arrow, result = match.group("control").strip().partition("→")
    if not arrow:
        return "names a negative control but records no result from running it"
    if not named.strip():
        return "records a negative-control result but names no input it must not match"
    if not result.strip():
        return "names a negative control but leaves its result empty"
    return None


def expected_effect_rows(text: str) -> list[tuple[str, str, str]]:
    """(`Finding`, `Read how`, `Value at emission`) for each unfenced effects row."""
    lines = text.splitlines()
    fenced = fenced_line_indices(lines)
    rows: list[tuple[str, str, str]] = []
    finding: int | None = None
    reading: int | None = None
    value: int | None = None
    width = 0
    for index, line in enumerate(lines):
        stripped = line.strip()
        if index in fenced or not (
            stripped.startswith("|") and stripped.endswith("|") and len(stripped) > 1
        ):
            finding = reading = None
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if "Value now" in cells:  # an outcome re-reads its source's rows: no emission
            finding = reading = None
            continue
        if "Read how" in cells and "Finding" in cells:
            finding = cells.index("Finding")
            reading = cells.index("Read how")
            value = (
                cells.index("Value at emission")
                if "Value at emission" in cells
                else None
            )
            width = len(cells)
            continue
        if finding is None or reading is None or len(cells) != width:
            continue
        cell = cells[reading]
        if not cell or set(cell) <= set("-: "):
            continue
        rows.append((cells[finding], cell, cells[value] if value is not None else ""))
    return rows


def proxy_reading_defects(text: str) -> list[str]:
    """Every `## Expected effects` row whose proxy reading declares nothing.

    The subject is a row and never the file it sits in: the rule is about one
    author's reading, and a defect naming the report would send a reader looking
    for the wrong thing.
    """
    defects: list[str] = []
    for finding, cell, _ in expected_effect_rows(text):
        command = read_how_command(cell)
        if command is None:
            continue
        reasons = proxy_reading_reasons(command)
        if not reasons:
            continue
        defect = proxy_declaration_defect(cell)
        if defect is not None:
            defects.append(f"{finding}: {defect} — {'; '.join(reasons)}")
    return defects


# Moved from round 10 IMPL-7 for OP-03 prospective enforcement.
NEGATIVE_CONTROL_CLAUSE = re.compile(r"(?i)negative control:\s*(.*)", re.DOTALL)
UNREACHED_KEYS_CLAUSE = re.compile(r"(?i)unreached\s*(?:keys)?\s*:\s*([^;]*)")
_BALANCED_DICT_LITERAL = re.compile(r"\{[^{}]*\}")


def _literal_dicts(text: str) -> list[dict[str, object]]:
    """Every balanced, non-nested `{...}` substring of *text* that evaluates as a
    literal dict — a printed reading's own recorded values, never its code: a
    command's `print({...})` argument contains calls and names, which
    `ast.literal_eval` refuses, so only an actually-printed result ever
    survives this filter.
    """
    dicts: list[dict[str, object]] = []
    for match in _BALANCED_DICT_LITERAL.finditer(text):
        try:
            value = ast.literal_eval(match.group(0))
        except (ValueError, SyntaxError):
            continue
        if isinstance(value, dict):
            dicts.append(value)
    return dicts


def negative_control_key_coverage_defect(
    read_how: str, value_at_emission: str
) -> str | None:
    """Why *read_how*'s declared negative control does not reach every printed
    key, given the row's own *value_at_emission* cell — or None when the row
    is out of this check's subject (no declared control, not exactly one
    literal dict on each side, fewer than two printed keys, an empty control,
    a control key absent from the emission, or every unreached key is named.

    A printed key whose control-substitution value equals its value at
    emission never moved under that substitution: it read something the
    substitution did not touch. That is not itself forbidden — a control need
    only be *honest* about it — so a row naming the keys it does not reach as
    `unreached: {key1, key2}` in the same clause passes.
    """
    match = NEGATIVE_CONTROL_CLAUSE.search(read_how)
    if match is None:
        return None
    control_text = match.group(1)
    named_match = UNREACHED_KEYS_CLAUSE.search(control_text)
    if named_match is not None:
        control_text = control_text[: named_match.start()]
    control_dicts = _literal_dicts(control_text)
    emission_dicts = _literal_dicts(value_at_emission)
    if len(control_dicts) != 1 or len(emission_dicts) != 1:
        return None
    control_dict, emission_dict = control_dicts[0], emission_dicts[0]
    if (
        len(emission_dict) < 2
        or not control_dict
        or not set(control_dict) <= set(emission_dict)
    ):
        return None
    unreached = sorted(
        key
        for key in emission_dict
        if key not in control_dict or control_dict[key] == emission_dict[key]
    )
    if not unreached:
        return None
    named: set[str] = set()
    if named_match:
        named = {
            token.strip(" {}'`\"")
            for token in named_match.group(1).split(",")
            if token.strip(" {}'`\"")
        }
    remaining = [key for key in unreached if key not in named]
    if not remaining:
        return None
    return "declared negative control never moved " + ", ".join(
        f"`{key}`" for key in remaining
    )


def negative_control_key_coverage_defects(text: str) -> list[str]:
    """`{finding}: {defect}` for every `## Expected effects` row of *text* whose
    declared negative control reaches fewer printed keys than the reading
    prints, and does not name the rest.
    """
    defects: list[str] = []
    for finding, read_how, value_at_emission in expected_effect_rows(text):
        defect = negative_control_key_coverage_defect(read_how, value_at_emission)
        if defect is not None:
            defects.append(f"{finding}: {defect}")
    return defects


def _normalise_negative_control_value(value: str, *, emission: bool = False) -> str:
    value = value.replace("`", "")
    if emission:
        value = re.sub(r"\s*;\s*target:.*$", "", value, flags=re.DOTALL)
        value = re.sub(r"\s+at\s+[0-9a-fA-F]{7,40}\s*$", "", value)
    return re.sub(r"\s+", " ", value).strip()


def negative_control_identity_defect(
    read_how: str, value_at_emission: str
) -> str | None:
    match = NEGATIVE_CONTROL_CLAUSE.search(read_how)
    if match is None:
        return None
    _, arrow, result = match.group(1).partition("→")
    if not arrow:
        return None
    unreached = UNREACHED_KEYS_CLAUSE.search(result)
    if unreached is not None:
        result = result[: unreached.start()]
    result = result.rstrip().removesuffix(";")
    control_value = _normalise_negative_control_value(result)
    emission_value = _normalise_negative_control_value(value_at_emission, emission=True)
    if not control_value or not emission_value:
        return None
    identical = control_value == emission_value
    if not identical:
        try:
            control_literal = ast.literal_eval(control_value)
            emission_literal = ast.literal_eval(emission_value)
        except (ValueError, SyntaxError):
            pass
        else:
            identical = control_literal == emission_literal
    if not identical:
        return None
    return f"negative control {control_value!r} equals emission"


def negative_control_identity_defects(text: str) -> list[str]:
    return [
        f"{finding}: {defect}"
        for finding, read_how, value_at_emission in expected_effect_rows(text)
        if (defect := negative_control_identity_defect(read_how, value_at_emission))
    ]


#: `Confirmed by` cells that name nobody (operator findings C-11).
UNCONFIRMED = frozenset({"-", "\u2013", "\u2014", "tbd", "pending", "n/a"})


def draft_errors(
    text: str,
    *,
    artifact_path: str,
    role: str,
    root: Path | None = None,
    source_reports: Sequence[str] | None = None,
    require_cost_receipt: bool = False,
    require_admission: bool = False,
) -> list[str]:
    """Check editable bytes; this is never an admission or semantic verdict.

    ``require_cost_receipt`` is the compact-projection intent: a draft that will
    be answered by the projection must carry its receipt, so absence is refused
    by name instead of passing as a report that simply has no cost section.
    ``require_admission`` is the publication intent of a protected role: a
    ``verification`` or ``outcome`` draft must show one reader-visible admission
    section, so a hidden or deleted one is refused by ``admission_payload``
    instead of passing as a report that simply has none. The pre-admission
    blocked form keeps its own grammar and never carries the section.
    """
    if role not in ROLES:
        return [f"unknown report role: {role}"]
    lines = _visible(text)
    artifact, shape = _guard()._artifact_from_text(artifact_path, text)
    errors = list(artifact.errors)
    if "swallowed" in shape:
        errors.append("reader-invisible lifecycle content")
    headings = [line for line in lines if line.startswith("## ")]
    errors.extend(
        f"duplicate section: {heading}"
        for heading in set(headings)
        if headings.count(heading) > 1
    )
    if headings.count("## Handoff") != 1:
        errors.append("expected exactly one Handoff section")
    errors.extend(_guard()._validate_scope(artifact))
    # The attempted-card contract — field problems and the three-way equality —
    # binds a report that is not committed history; `analyze` and
    # `_validate_scope` carry neither. These bytes are not always a draft:
    # `round_close.py preflight --before-verifier` runs before every verifier
    # launch, and a re-measurement pass reuses the committed implementation
    # report. A root that places `artifact_path` active at HEAD therefore reads it
    # as history — immutable, so refusing it would leave no legal edit; an edit at
    # that path is refused by `check`'s immutability guard — while no root is
    # strict, and a git that never answered is an error, never history.
    # HEAD is asked only when the validator refuses.
    attempted = _guard()._attempted_card_set_errors(artifact)
    if attempted and root is not None:
        history = _guard()._committed_history(root, artifact_path)
        if isinstance(history, str):
            attempted = [f"{artifact_path}: {history}"]
        elif history:
            attempted = []
    errors.extend(attempted)
    payloads = (
        probe_payload_errors(text) + probe_command_errors(text)
        if role in {"implementation", "verification"}
        else []
    )
    # Committed history is immutable, so only a draft is refused (as above).
    if (
        payloads
        and root is not None
        and _guard()._committed_history(root, artifact_path) is True
    ):
        payloads = []
    errors.extend(payloads)
    if (
        role in {"implementation", "verification"}
        and root is not None
        and _guard()._committed_history(root, artifact_path) is not True
    ):
        errors.extend(card_cell_reader_errors(text, root=root))
    # Admission refusal has its own complete non-semantic grammar: it cannot
    # claim Global checks or repeat the normal Source/Verification moment fields.
    # Selection alone never exempts content validation or the lifecycle checks.
    pre_admission = role == "verification" and selects_pre_admission_blocked_form(text)
    if pre_admission:
        errors.extend(pre_admission_blocked_report_errors(text))
    if role == "verification" and root is not None:
        from tools import round_close

        errors.extend(
            round_close.verification_measurement_errors(
                root, text, artifact_path=artifact_path
            )
        )
        if _guard()._committed_history(root, artifact_path) is not True:
            errors.extend(
                source_reports_errors(text, root=root, artifact_path=artifact_path)
            )
    reads_current_cycle = (
        role in {"verification", "outcome"}
        and root is not None
        and not pre_admission
        and _guard()._committed_history(root, artifact_path) is False
    )
    if reads_current_cycle and root is not None:
        from tools import cycle_fold, round_close

        try:
            errors.extend(cycle_fold.draft_refusals(root, artifact_path, text))
        except round_close.RoundCloseError as error:
            errors.append(str(error))
    if role == "verification" and not pre_admission:
        from tools import round_close

        try:
            verification_iv_severities(text, artifact_path, _guard())
        except round_close.RoundCloseError as error:
            errors.append(str(error))
        if getattr(artifact, "finding_carries", None):
            errors.append(
                "new reports must use ## Carried target IVs with original refs; do not re-emit old findings"
            )
        if artifact.carried_ivs:
            if root is None:
                errors.append(
                    "Carried target IVs validation requires the repository root"
                )
            else:
                existing = _guard().analyze(root).artifacts
                reports = [
                    item for item in existing if item.ref_path != artifact.ref_path
                ]
                _aliases, carry_errors = _guard().finding_identity_aliases(
                    [*reports, artifact]
                )
                errors.extend(carry_errors)
        moment_lines = _section(lines, "## Verification moment")
        moment = _field(moment_lines, "Commit") or ""
        measured = re.search(r"\b[0-9a-f]{7,40}\b", moment)
        implementation_report = None
        if root is not None:
            named = re.search(
                r"[^\s`,;()]+\.md", _field(moment_lines, "Implementation report") or ""
            )
            implementation_report = named[0] if named else ""
        try:
            verification_global_checks(
                text,
                require_table=True,
                root=root,
                commit=measured[0] if measured else None,
                implementation_report=implementation_report,
            )
        except DraftError as error:
            errors.append(str(error))
        from tools.reader_adjudications import reader_adjudication_errors

        errors.extend(
            reader_adjudication_errors(text, artifact_path=artifact_path, root=root)
        )
        if not reads_current_cycle:
            errors.extend(remeasurement_declaration_errors(lines, artifact))
        errors.extend(repair_invocation_errors(artifact, artifact_path, root))
    if (
        role in {"verification", "outcome"}
        and root is not None
        and _guard()._committed_history(root, artifact_path) is not True
    ):
        from tools import critical_paths, round_close

        if role == "verification":
            source_values = standalone_sources(text)
            members = (
                round_close.source_entries(source_values[0]) if source_values else ()
            )
        else:
            try:
                guide_value = round_close._package_field(text, "Guide")
            except round_close.RoundCloseError as error:
                errors.append(str(error))
                guide_value = None
            members = round_close.source_entries(guide_value)
        if members:
            guide_ref = members[0]
            try:
                guide_text = round_close.artifact_file(root, guide_ref).read_text(
                    encoding="utf-8"
                )
            except (round_close.RoundCloseError, OSError, UnicodeDecodeError):
                # Resolving the Source guide is the source-tuple readers' job; an
                # unreadable guide carries no critical-path line to check here.
                pass
            else:
                if role == "verification":
                    errors.extend(critical_paths.verification_errors(text, guide_text))
                else:
                    errors.extend(critical_paths.outcome_errors(text, guide_text))
    if role == "implementation":
        errors.extend(full_gate_run_errors(text, root))
        from tools import implementation_authorship

        if implementation_authorship._sections(text, implementation_authorship.HEADING):
            # A signed report is judged by the contract it was signed under, and a
            # head-correction successor by its signed predecessor (`OP-38`).
            errors.extend(
                implementation_authorship.errors(
                    text, require_signer=False, root=root, artifact_path=artifact_path
                )
            )
    # Source/decision templates permit descriptive provenance. Only delivery
    # reports define the repeated exact-path tuple checked here.
    source_defects: list[str] = []
    if role in {"implementation", "verification", "outcome"} and not pre_admission:
        source_defects = source_errors(text, role, source_reports)
        errors.extend(source_defects)
    if role == "implementation" and root is not None:
        errors.extend(
            implementation_readiness_errors(
                text, root=root, artifact_path=artifact_path
            )
        )
    if role == "implementation":
        from tools import round_close

        try:
            # The canonical sentence is asked of a new report only.
            if (
                root is None
                or _guard()._committed_history(root, artifact_path) is not True
            ):
                round_close.superseded_report(text, strict=True)
        except round_close.RoundCloseError as error:
            message = str(error)
            if message.startswith(
                "Superseded report section needs exactly one This report supersedes "
                "<path> sentence; it must end with "
            ):
                message = message.split("; it must end with ", 1)[0]
            if message not in errors:
                errors.append(message)
    if artifact.findings and headings.count("## Expected effects") != 1:
        errors.append("new emitting draft needs exactly one Expected effects section")
    if artifact.effect_row_cells:
        errors.extend(
            f"{ref}: Expected effects row needs exactly four rendered cells"
            for ref in artifact.effect_row_cells
        )
    if role == "source" and artifact.findings:
        # History is exempt from both prospective readers; no root is strict and
        # a git error is never history.
        prospective = proxy_reading_defects(
            text
        ) + negative_control_key_coverage_defects(text)
        prospective += negative_control_identity_defects(text)
        if prospective and not (
            root is not None
            and _guard()._committed_history(root, artifact_path) is True
        ):
            errors.extend(prospective)
    # Decisions always own their exact scope, even if another table would win
    # the general lifecycle reader's role-precedence chain.
    if artifact.decisions:
        if root is None or _guard()._committed_history(root, artifact_path) is not True:
            errors.extend(
                f"## Finding decisions: {row.get('finding')} is confirmed by nobody; "
                "name the operator who decided it, or leave the finding open"
                for row in _table_records(_section(lines, "## Finding decisions"))
                if row.get("confirmed by", "").strip("`'\"* ").casefold() in UNCONFIRMED
            )
        refs = set(_guard()._extract_refs(artifact.handoff.get("Scope", "")))
        if refs != set(artifact.decisions):
            errors.append("decision Handoff Scope must equal its exact decided refs")
    if ADMISSION_HEADING in headings or (
        require_admission and role in {"verification", "outcome"} and not pre_admission
    ):
        payload, defects = admission_payload(text)
        errors.extend(defects)
        if payload is not None:
            commit = _field(_section(lines, "## Verification moment"), "Commit")
            match = re.match(r"`?([0-9a-f]{40})(?:`|\s|$)", commit or "")
            record_errors = validate_record_bytes(
                payload,
                admitted_head=match[1] if match else None,
                full_envelope=current_protected_envelope(text, role=role),
                require_envelope=role in {"verification", "outcome"},
                root=root,
            )
            errors.extend(record_errors)
            if role == "outcome" and root is not None and not record_errors:
                from tools import round_close

                errors.extend(
                    round_close.closing_outcome_owner_errors(
                        root, text, payload, artifact_path
                    )
                )
    carries_receipt = _receipt_fenced(text) or f"## {COST_HEADING}" in headings
    if require_cost_receipt and not carries_receipt:
        errors.append(
            "compact projection needs exactly one embedded runtime-cost-receipt-v1; "
            "this draft has none"
        )
    elif carries_receipt:
        try:
            receipt = extract_runtime_cost_receipt(text)
            errors.extend(
                validate_runtime_cost_receipt(
                    receipt, artifact_sha256=artifact_content_digest(text)
                )
            )
            if receipt.get("artifact_path") != artifact_path:
                errors.append("runtime cost receipt artifact path differs from draft")
            commit = receipt.get("artifact_commit")
            if (
                root is not None
                and isinstance(commit, str)
                and not _commit_is_ancestor(root, commit, "HEAD")
            ):
                errors.append(
                    "runtime cost receipt artifact commit is not HEAD or an ancestor of it"
                )
        except (ProjectionRefused, ProtectedAdmissionError) as error:
            errors.append(str(error))
    if (
        role in {"implementation", "verification"}
        and root is not None
        and (
            not source_defects
            or any(line.startswith("**Global-gate resumption:** ") for line in lines)
        )
    ):
        from tools.global_gate_resumption import report_errors as resumption_errors

        errors.extend(resumption_errors(text, root))
    return list(dict.fromkeys(errors))


def full_gate_run_errors(text: str, root: Path | None) -> list[str]:
    """Named defects of an implementation report's recorded full-gate runs.

    A report that never mentions the section or schema adds nothing; historical
    reports and a section saying why no run was recorded stay valid. With a
    root, each record's measured commit must resolve.
    """
    from tools.round_evidence import (
        FULL_GATE_RUN_SCHEMA,
        FULL_GATE_RUNS_HEADING,
        RoundEvidenceError,
        full_gate_records,
        git,
    )

    if FULL_GATE_RUN_SCHEMA not in text and FULL_GATE_RUNS_HEADING not in text:
        return []
    records, errors = full_gate_records(text)
    if root is not None:
        for record in records:
            try:
                git(
                    root,
                    "rev-parse",
                    "--verify",
                    "--end-of-options",
                    f"{record['measured']}^{{commit}}",
                )
            except RoundEvidenceError:
                errors.append(
                    f"{FULL_GATE_RUNS_HEADING} record measured {record['measured']} "
                    "does not resolve to a commit"
                )
    return errors


def _line(value: object) -> str:
    if (
        not isinstance(value, str)
        or not value.strip()
        or "\n" in value
        or "\r" in value
    ):
        raise DraftError(
            "mechanical fields require nonempty single-line strings"
            f"; {next_step(DRAFT_COMMAND)}"
        )
    return value


def _card_key(ref: str) -> str:
    """A card ref with its id in the plan's spelling: `…#IMPL-01` is `…#IMPL-1`."""

    path, hash_, card = ref.rpartition("#")
    match = re.fullmatch(r"IMPL-0*(\d+)", card)
    return f"{path}#IMPL-{int(match.group(1))}" if hash_ and match else ref


def receiptless_cards(
    results: Mapping[str, str], receipts: Sequence[Mapping[str, Any]]
) -> set[str]:
    """Card IDs exempt: skipped, or uncollected failed and blocked results."""
    from tools.round_evidence import RoundEvidenceError, required_card_ids

    collected: set[str] = set()
    for receipt in receipts:
        if not isinstance(receipt, Mapping):
            raise RoundEvidenceError(f"malformed collected receipt; {next_step()}")
        cards = receipt.get("cards") or []
        if cards:
            collected.update(required_card_ids(cards))
    return {
        next(iter(required_card_ids([card])))
        for card, outcome in results.items()
        if outcome == "skipped"
        or (
            outcome in {"failed", "blocked"}
            and next(iter(required_card_ids([card]))) not in collected
        )
    }


def verifier_readiness_errors(
    text: str, *, root: Path, artifact_path: str, readiness: Mapping[str, Any]
) -> list[str]:
    """Check collected writer provenance and required recordings before launch.

    The caller derives recording obligations from the selected cards' DoD. This
    checks their presence, not their truth; independent verification still owns
    conformance. Collections are the existing collector output, never receipts
    reconstructed from a report's prose.
    """
    from tools.round_evidence import RoundEvidenceError, collection_reaches, git
    from tools.global_gate_resumption import report_errors as resumption_errors
    from tools.worker_terminal_record import WorkerReceiptError
    from tools.lifecycle_paths import (
        GitReadFailed,
        LifecyclePathError,
        blob_at,
        committed_physical_path,
        physical_path,
        read_artifact_bytes,
    )

    if not isinstance(readiness, Mapping) or set(readiness) != {
        "admitted_head",
        "collection",
        "required_readings",
    }:
        return ["before-verifier needs admitted_head, collection and required_readings"]
    guard = _guard()
    canonical = canonical_ref
    artifact, _ = guard._artifact_from_text(artifact_path, text)
    errors: list[str] = []
    sources = standalone_sources(text)
    if sources:
        try:
            source_tuple = _tuple(sources[0])
            if len(sources) != 1 or len(source_tuple) != 2:
                raise DraftError(
                    f"implementation needs one two-member Source tuple; {next_step()}"
                )
            foreign = [
                card
                for card in artifact.results
                if card.rpartition("#")[0] != canonical(source_tuple[0])
            ]
            if foreign:
                errors.append(
                    "Card results name a different source guide: "
                    + ", ".join(sorted(foreign))
                )
        except DraftError as error:
            errors.append(str(error))
    errors.extend(
        implementation_readiness_errors(text, root=root, artifact_path=artifact_path)
    )
    head = readiness["admitted_head"]
    if not isinstance(head, str) or not re.fullmatch(r"[0-9a-f]{40}", head):
        errors.append("before-verifier admitted_head must be a full commit SHA")
    else:
        try:
            if git(root, "rev-parse", "HEAD").decode().strip() != head:
                raise RoundEvidenceError(
                    "admitted_head is not the current HEAD"
                    f"; {next_step(BEFORE_VERIFIER_COMMAND)}"
                )
            receiptless = receiptless_cards(
                artifact.results, readiness["collection"]["receipts"]
            )
            writers = collection_reaches(
                root,
                readiness["collection"],
                head,
                required_cards=[
                    card
                    for card in artifact.results
                    if _card_key(card).rsplit("#", 1)[-1] not in receiptless
                ],
            )
            if receiptless:
                errors.extend(
                    _skipped_card_errors(
                        text,
                        root=root,
                        receipts=readiness["collection"]["receipts"],
                        receiptless=sorted(receiptless),
                    )
                )
            report = PurePosixPath(artifact_path)
            local = root / report
            if (
                report.is_absolute()
                or ".." in report.parts
                or "\\" in artifact_path
                or report.suffix != ".md"
                or not local.resolve().is_relative_to(root.resolve())
            ):
                raise RoundEvidenceError(
                    "implementation report path is not contained"
                    f"; {next_step(BEFORE_VERIFIER_COMMAND)}"
                )
            expected = text.encode("utf-8")
            if (
                blob_at(root, head, committed_physical_path(root, head, artifact_path))
                != expected
                or read_artifact_bytes(root, physical_path(root, artifact_path))
                != expected
            ):
                raise RoundEvidenceError(
                    "implementation report bytes differ from admitted HEAD"
                    f"; {next_step(BEFORE_VERIFIER_COMMAND)}"
                )
            if not any(
                artifact_path in writer["terminal_receipt"]["actual_changed_paths"]
                for writer in writers
            ):
                raise RoundEvidenceError(
                    "implementation report has no collected writer receipt"
                    f"; {next_step()}"
                )
        except (
            OSError,
            RoundEvidenceError,
            GitReadFailed,
            LifecyclePathError,
            WorkerReceiptError,
            KeyError,
            TypeError,
        ) as error:
            errors.append(f"before-verifier writer provenance: {error}")
    has_resumption = any(
        line.startswith("**Global-gate resumption:** ") for line in _visible(text)
    )
    return [
        *errors,
        *(resumption_errors(text, root) if has_resumption or not errors else []),
        *required_readings_errors(
            text, artifact_path=artifact_path, required=readiness["required_readings"]
        ),
    ]


def _skipped_card_errors(
    text: str,
    *,
    root: Path,
    receipts: Sequence[Mapping[str, Any]],
    receiptless: Sequence[str],
) -> list[str]:
    """A receiptless skipped, failed or blocked row must not hide integrated bytes.

    No collected writer may attribute changed bytes to a receiptless card, and the
    writer union must reach the attempt base — the commit that first wrote the
    report's previous verification-chain head, or its guide on a first attempt —
    with only lifecycle records between, so no product byte of the attempt lies
    before the union's origin where no receipt is read.
    """
    from tools import round_close
    from tools.round_evidence import LIFECYCLE_ROOTS, required_card_ids

    errors: list[str] = []
    absent = required_card_ids(receiptless)
    for receipt in receipts:
        cards = receipt.get("cards") or []
        named = absent & required_card_ids(cards) if cards else set()
        if named and receipt.get("actual_changed_paths"):
            errors.append(
                f"receiptless card {', '.join(sorted(named))} has integrated bytes from "
                f"writer {receipt.get('owner')!r}; record the outcome its writer reached"
            )
    try:
        base = attempt_base_commit(text, root)
    except DraftError as error:
        return [*errors, str(error)]
    try:
        origin = round_close.git(
            root,
            "skipped/origin",
            "merge-base",
            "--octopus",
            *(str(receipt["expected_base"]) for receipt in receipts),
        )
        if round_close._is_ancestor(root, origin, base):
            return errors
        if not round_close._is_ancestor(root, base, origin):
            return [
                *errors,
                f"the collection's origin {origin} does not descend from the attempt base {base}",
            ]
        hidden = [
            path
            for path in round_close.git(
                root,
                "skipped/hidden",
                "diff",
                "--name-only",
                "--no-renames",
                base,
                origin,
            ).splitlines()
            if not path.startswith(LIFECYCLE_ROOTS)
        ]
    except round_close.RoundCloseError as error:
        return [*errors, f"a receiptless card's attempt base is unreadable: {error}"]
    if hidden:
        errors.append(
            f"the collection starts at {origin}, after the attempt base {base}: "
            f"{', '.join(hidden)} changed outside every collected writer, so a "
            "receiptless label could hide them"
        )
    return errors


def attempt_base_commit(text: str, root: Path) -> str:
    """Read the commit that first admitted the report's verification chain."""

    from tools import round_close

    sources = standalone_sources(text)
    try:
        pair = _tuple(sources[0]) if len(sources) == 1 else []
    except DraftError:
        pair = []
    if len(pair) != 2:
        raise DraftError(
            "a receiptless card needs the report's Source tuple to read its attempt base"
            f"; {next_step()}"
        )
    # The chain head admitted the attempt; a first pass (`none`) its guide.
    identity = attempt_identity.report_identity(
        pair[:1] if pair[1] == "none" else pair, None, ()
    )
    feedback = cast(tuple[str, ...], identity.feedback)
    try:
        admitting = round_close.artifact_file(
            root, feedback[0] if feedback else pair[0]
        )
        return round_close._adding_commit(
            root, "HEAD", admitting.relative_to(root.resolve()).as_posix()
        )
    except round_close.RoundCloseError as error:
        detail, route = untail(error)
        raise DraftError(
            f"a receiptless card's attempt base is unreadable: {detail}; {next_step(route)}"
        ) from error


def required_readings_errors(
    text: str, *, artifact_path: str, required: object
) -> list[str]:
    """Each required `{card, command, result}` is recorded for its own card.

    The readings half of `verifier_readiness_errors`, needing no admitted head or
    collection, so an editable draft is checked before it is signed or committed
    (`OP-26`): the literal command and result must occur in the card's Evidence
    cell or its detailed `### IMPL-nn` section.
    """
    if not isinstance(required, list):
        return ["required_readings must explicitly list the card recording obligations"]
    guard = _guard()
    canonical = canonical_ref
    artifact, _ = guard._artifact_from_text(artifact_path, text)
    errors: list[str] = []
    source_lines, detail_lines, _quoted = guard._reader_visible(text)
    visible = _visible(text)
    tokens = MarkdownIt("commonmark").parse(text)
    # The existing visible reader masks comments/strikethrough and all quoted
    # blocks. Restore actual code blocks only: report stdout may be fenced, but
    # hidden HTML must never satisfy a missing recorded reading.
    for token in tokens:
        if token.type in {"fence", "code_block"} and token.map is not None:
            start, end = token.map
            detail_lines[start:end] = source_lines[start:end]
    table_rows = [guard._cells(line) for line in _section(visible, "## Card results")]
    table_rows = [row for row in table_rows if row]
    evidence_column = (
        table_rows[0].index("Evidence")
        if table_rows and "Evidence" in table_rows[0]
        else None
    )
    # Zero padding is not identity (`tier_honouring.normalise_card`): a reading
    # named `…#IMPL-1` belongs to the Card results row `…#IMPL-01`.
    results = {_card_key(ref): ref for ref in artifact.results}
    seen: set[tuple[str, str]] = set()
    for row in required:
        if not isinstance(row, Mapping) or set(row) != {"card", "command", "result"}:
            errors.append("required reading needs card, command and literal result")
            continue
        card, command, result = (row[key] for key in ("card", "command", "result"))
        if not all(
            isinstance(value, str) and value.strip()
            for value in (card, command, result)
        ):
            errors.append("required reading fields must be nonempty strings")
            continue
        card = canonical(card)
        if _card_key(card) not in results:
            errors.append(f"required reading card is outside Card results: {card}")
            continue
        card = results[_card_key(card)]
        if (card, command) in seen:
            errors.append(f"duplicate required reading: {card}: {command}")
        seen.add((card, command))
        # Accept the existing Evidence cell or the card's own detailed section.
        # An unrelated card's recording cannot fill this one's missing result.
        regions = [
            row[evidence_column]
            for row in table_rows[1:]
            if evidence_column is not None
            and len(row) > evidence_column
            and _card_key(canonical(row[0].strip("`"))) == _card_key(card)
        ]
        card_id = card.rsplit("#", 1)[-1]
        padded = re.fullmatch(r"IMPL-0*(\d+)", card_id)
        heading = (
            rf"IMPL-0*{int(padded.group(1))}(?:\b|$)"
            if padded
            else rf"{re.escape(card_id)}(?:\b|$)"
        )
        for index, token in enumerate(tokens):
            if (
                token.type != "heading_open"
                or token.tag != "h3"
                or token.map is None
                or token.level != 0
            ):
                continue
            title = tokens[index + 1].content
            if not re.match(heading, title):
                continue
            end = len(source_lines)
            for following in tokens[index + 2 :]:
                if (
                    following.type == "heading_open"
                    and following.map is not None
                    and following.level == 0
                    and int(following.tag[1:]) <= int(token.tag[1:])
                ):
                    end = following.map[0]
                    break
            regions.append("\n".join(detail_lines[token.map[0] : end]))
        if not any(command in region and result in region for region in regions):
            errors.append(f"missing required recording for {card}: {command}")
    return errors


def _body(value: object) -> str:
    if isinstance(value, str):
        return value.rstrip("\n")
    if not isinstance(value, Mapping):
        raise DraftError(
            "section must be prose, fields, or a columns/rows table"
            f"; {next_step(DRAFT_COMMAND)}"
        )
    if set(value) == {"fields"} and isinstance(value["fields"], Mapping):
        return "\n".join(
            f"- **{_line(key)}:** {_line(cell)}"
            for key, cell in value["fields"].items()
        )
    if set(value) != {"columns", "rows"}:
        raise DraftError(
            "table section must contain exactly columns and rows"
            f"; {next_step(DRAFT_COMMAND)}"
        )
    columns, rows = value["columns"], value["rows"]
    if not isinstance(columns, list) or not columns or not isinstance(rows, list):
        raise DraftError(
            f"table columns and rows must be arrays; {next_step(DRAFT_COMMAND)}"
        )

    def row(cells: object) -> str:
        if not isinstance(cells, list) or len(cells) != len(columns):
            raise DraftError(
                f"table row width differs from columns; {next_step(DRAFT_COMMAND)}"
            )
        values = [_line(cell) for cell in cells]
        if any("|" in cell for cell in values):
            raise DraftError(
                "table cell contains a literal bar; author a bar-free Read how "
                "or encode a prose bar explicitly under the Expected effects contract"
                f"; {next_step(DRAFT_COMMAND)}"
            )
        return "| " + " | ".join(values) + " |"

    return "\n".join(
        [row(columns), row(["---"] * len(columns)), *(row(cells) for cells in rows)]
    )


def _receipt_fenced(text: str) -> bool:
    """A JSON fence naming the receipt schema, as the projection reads one."""
    return any(
        "runtime-cost-receipt-v1" in fence.group("body")
        for fence in JSON_FENCE_RE.finditer(text)
    )


def _bind_cost_digest(rendered: str, cost_payload: str) -> str:
    """Bind the receipt to the final text, its own digest value zeroed."""
    bound_payload = cost_payload.replace(
        '"artifact_sha256":"' + "0" * 64 + '"',
        '"artifact_sha256":"' + artifact_content_digest(rendered) + '"',
    )
    return rendered.replace(cost_payload, bound_payload, 1)


def bind_cost_receipt(text: str, *, artifact_path: str, cost: Mapping[str, Any]) -> str:
    """Embed the code-owned receipt in an authored draft, before its Handoff.

    ``cost`` carries the same runtime inputs as a facts draft's ``cost``; the
    producer derives coordination from event identities and refuses anything
    else, and the digest is bound only after the final text is assembled.
    """
    if (
        not isinstance(cost, Mapping)
        or set(cost) - {"artifact_commit", "events", "local", "native"}
        or not {"artifact_commit", "events", "local"} <= set(cost)
    ):
        raise DraftError(
            "cost requires runtime artifact_commit, events, local and optional native"
            f"; {next_step(COST_RECEIPT_COMMAND)}"
        )
    if _receipt_fenced(text) or f"## {COST_HEADING}" in _visible(text):
        raise DraftError(
            "draft already carries a runtime cost receipt"
            f"; {next_step(COST_RECEIPT_COMMAND)}"
        )
    if "\r" in text:
        raise DraftError(
            "draft has CR line endings; the projection reads only an LF receipt fence"
            f"; {next_step(COST_RECEIPT_COMMAND)}"
        )
    # Counted on raw lines, as the projection reads its Handoff: a quoted
    # `## Handoff` would be the one it projects, so such a draft gets no receipt.
    lines = text.split("\n")
    handoffs = [index for index, line in enumerate(lines) if line == "## Handoff"]
    if len(handoffs) != 1:
        raise DraftError(
            f"expected exactly one Handoff section; {next_step(COST_RECEIPT_COMMAND)}"
        )
    try:
        cost_payload = produce_runtime_cost_receipt(
            artifact_path=artifact_path, artifact_sha256="0" * 64, **cost
        ).rstrip("\n")
    except RuntimeCostReceiptError as error:
        detail, route = untail(error, COST_RECEIPT_COMMAND)
        raise DraftError(detail + f"; {next_step(route)}") from error
    section = [f"## {COST_HEADING}", "", "```json", cost_payload, "```", ""]
    rendered = "\n".join([*lines[: handoffs[0]], *section, *lines[handoffs[0] :]])
    return _bind_cost_digest(rendered, cost_payload)


def render_draft(
    facts: Mapping[str, Any], *, artifact_path: str, root: Path | None = None
) -> str:
    """Assemble mechanical sections around independently authored report content.

    ``sections`` preserves caller order, with prose strings or structured
    ``fields`` / ``columns`` and ``rows``. Source, scope, JSON and the final cost
    digest are generated once. No measurement, verdict or state is inferred.
    """
    if facts.get("schema") != SCHEMA or facts.get("role") not in ROLES:
        raise DraftError(
            "expected mechanical-report-v1 and an explicit report role"
            f"; {next_step(DRAFT_COMMAND)}"
        )
    role = str(facts["role"])
    sources = facts.get("sources")
    if not isinstance(sources, list) or not sources:
        raise DraftError(
            f"sources must be an ordered nonempty tuple; {next_step(DRAFT_COMMAND)}"
        )
    source = ", ".join(f"`{_line(item)}`" for item in sources)
    _tuple(source)
    source_reports = facts.get("source_reports")
    if role == "verification" and (
        not isinstance(source_reports, list)
        or not source_reports
        or len(set(map(str, source_reports))) != len(source_reports)
    ):
        raise DraftError(
            "verification requires the ordered authoritative source_reports tuple"
            f"; {next_step(DRAFT_COMMAND)}"
        )
    sections = facts.get("sections")
    if not isinstance(sections, Mapping):
        raise DraftError(
            f"sections must be an ordered object; {next_step(DRAFT_COMMAND)}"
        )
    bodies = dict(sections)
    reserved = {"Handoff", COST_HEADING, ADMISSION_HEADING[3:]}
    if reserved & set(bodies):
        raise DraftError(
            "Handoff, admission and cost sections are generated, never prose inputs"
            f"; {next_step(DRAFT_COMMAND)}"
        )
    heading, labels = _bindings(role)
    if labels:
        if len(sources) != len(labels):
            raise DraftError(
                f"{role} Source tuple needs exactly {len(labels)} members"
                f"; {next_step(DRAFT_COMMAND)}"
            )
        section = bodies.get(heading)
        if (
            not isinstance(section, Mapping)
            or set(section) != {"fields"}
            or not isinstance(section["fields"], Mapping)
        ):
            raise DraftError(
                f"{heading} must supply structured fields; {next_step(DRAFT_COMMAND)}"
            )
        fields = dict(section["fields"])
        for label, item in zip(labels, sources, strict=True):
            if label in fields and fields[label] not in {item, f"`{item}`"}:
                raise DraftError(
                    f"{heading} {label} differs from Source tuple"
                    f"; {next_step(DRAFT_COMMAND)}"
                )
            fields[label] = f"`{item}`"
        if role == "verification":
            assert isinstance(source_reports, list)
            expected_reports = ", ".join(f"`{_line(item)}`" for item in source_reports)
            if (
                "Source reports" in fields
                and fields["Source reports"] != expected_reports
            ):
                raise DraftError(
                    "Source reports differs from the supplied authoritative source-report tuple"
                    f"; {next_step(DRAFT_COMMAND)}"
                )
            fields["Source reports"] = expected_reports
        if role in {"verification", "outcome"} and "admission" in facts:
            if not isinstance(facts["admission"], Mapping):
                raise DraftError(
                    "admission must be the producer's JSON object"
                    f"; {next_step(DRAFT_COMMAND)}"
                )
            generated = protected_envelope_value(facts["admission"], root=root)
            if (
                "Protected admission" in fields
                and fields["Protected admission"] != generated
            ):
                raise DraftError(
                    "Protected admission field differs from its native record"
                    f"; {next_step(DRAFT_COMMAND)}"
                )
            fields["Protected admission"] = generated
        bodies[heading] = {"fields": fields}
    lines = [f"# {_line(facts.get('title'))}", "", f"**Source:** {source}"]
    if "delivery_round" in facts:
        lines.extend([f"**Delivery round:** {_line(facts['delivery_round'])}"])
    if "global_gate_resumption" in facts:
        lines.append(
            f"**Global-gate resumption:** `{_line(facts['global_gate_resumption'])}`"
        )
    for heading, value in bodies.items():
        lines.extend(["", f"## {_line(heading)}", "", _body(value)])
    if "admission" in facts:
        if not isinstance(facts["admission"], Mapping):
            raise DraftError(
                "admission must be the producer's JSON object"
                f"; {next_step(DRAFT_COMMAND)}"
            )
        lines.extend(
            [
                "",
                ADMISSION_HEADING,
                "",
                "```json",
                canonical_json(facts["admission"]),
                "```",
            ]
        )
    cost_payload = None
    if "cost" in facts:
        cost = facts["cost"]
        if (
            not isinstance(cost, Mapping)
            or set(cost) - {"artifact_commit", "events", "local", "native"}
            or not {"artifact_commit", "events", "local"} <= set(cost)
        ):
            raise DraftError(
                "cost requires runtime artifact_commit, events, local and optional native"
                f"; {next_step(DRAFT_COMMAND)}"
            )
        cost_payload = produce_runtime_cost_receipt(
            artifact_path=artifact_path, artifact_sha256="0" * 64, **cost
        ).rstrip("\n")
        lines.extend(["", f"## {COST_HEADING}", "", "```json", cost_payload, "```"])
    draft = "\n".join(lines) + "\n"
    artifact, _shape = _guard()._artifact_from_text(artifact_path, draft)
    refs = {
        "implementation": list(artifact.results),
        "verification": list(artifact.verifications),
        "decision": list(artifact.decisions),
    }.get(role, [])
    # A repair verification carries every target IV open on entry by its original
    # ref, and Handoff Scope retains each one (`impl-verify`, Carried target IVs).
    scope = [*refs, *artifact.findings, *artifact.carried_ivs]
    handoff = facts.get("handoff")
    if not isinstance(handoff, Mapping) or set(handoff) != {
        "State",
        "Evidence",
        "Next",
    }:
        raise DraftError(
            "handoff supplies State, Evidence and Next; Source and Scope are derived"
            f"; {next_step(DRAFT_COMMAND)}"
        )
    handoff_source = f"`{sources[0]}`" if role == "implementation" else source
    lines.extend(
        [
            "",
            "## Handoff",
            f"- Source: {handoff_source}",
            "- Scope: " + (", ".join(f"`{ref}`" for ref in scope) or "none"),
        ]
    )
    lines.extend(
        f"- {name}: {_line(handoff[name])}" for name in ("State", "Evidence", "Next")
    )
    rendered = "\n".join(lines) + "\n"
    if cost_payload is not None:
        rendered = _bind_cost_digest(rendered, cost_payload)
    if "authorship" in facts:
        from tools import implementation_authorship

        if role != "implementation":
            raise DraftError(
                "implementation authorship belongs only to implementation reports"
                f"; {next_step(DRAFT_COMMAND)}"
            )
        rendered = implementation_authorship.embed(rendered, facts["authorship"])
    errors = draft_errors(
        rendered,
        artifact_path=artifact_path,
        role=role,
        root=root,
        source_reports=source_reports,
    )
    if errors:
        detail, route = untail(errors, DRAFT_COMMAND)
        raise DraftError(f"{detail}; {next_step(route)}")
    return rendered
