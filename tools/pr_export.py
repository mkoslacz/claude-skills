#!/usr/bin/env python3
"""Plan and build a clean local branch from a private working copy."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import critical_paths, evidence_retention, round_evidence


def _load_finding_guard() -> Any:
    # Loaded by path, as tools/report_preflight.py does: mypy checks
    # references/ as top-level modules, so a package import names it twice.
    path = Path(__file__).resolve().parents[1] / "references" / "finding_guard.py"
    spec = importlib.util.spec_from_file_location("_pr_export_finding_guard", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


finding_guard = _load_finding_guard()


UNCODED_CUT_ROOTS = {
    "docs/learnings/": "session-learnings/SKILL.md",
    "docs/context/": "learn-project/SKILL.md",
    "docs/specs/": "operator-brief/SKILL.md",
    "docs/handover/": "tools/terminal_recovery.py",
}
FINDING_ID_PATTERN = re.compile(r"\b(?:CR|IV|OP|EFF)-\d+\b")
LEAK_PATTERNS = {
    "absolute-path": re.compile(r"/Users/"),
    "session-link": re.compile(r"claude\.ai/code/session_"),
    "evidence-path": re.compile(r"\.plumbrule/tmp\.noindex"),
    "finding-id": FINDING_ID_PATTERN,
}
BRANCH_MARKERS = ("codex", "claude", "chatgpt", "openclaw")
HUNK_HEADER = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")
SUMMARY_REFERENCE_PATH = "references/change-summary.md"
SUMMARY_REFERENCE = Path(__file__).resolve().parents[1] / SUMMARY_REFERENCE_PATH
CREATE_TABLE = re.compile(
    r"\bCREATE\s+TABLE(?:\s+IF\s+NOT\s+EXISTS)?\s+\S+?\s*\(",
    re.IGNORECASE,
)
SQL_COLUMN = re.compile(
    r'^\s*(?P<name>`[^`]+`|"[^"]+"|\[[^\]]+\]|[A-Za-z_][\w$]*)\s+'
    r"(?P<type>[A-Za-z_][\w$]*(?:\s*\([^)]*\))?(?:\s+(?:PRECISION|VARYING))?)",
    re.IGNORECASE,
)
SQL_CONSTRAINTS = frozenset(
    {"check", "constraint", "exclude", "foreign", "index", "key", "primary", "unique"}
)
SQL_WRITE_WORD = re.compile(
    r"\b(?:alter|call|create|delete|drop|execute|exec|grant|insert|merge|replace|"
    r"revoke|truncate|update|upsert)\b",
    re.IGNORECASE,
)
SUMMARY_FILL_PREFIX = "{{FILL:"
SUMMARY_ROLE_FILL = "{{FILL: role}}"
SUMMARY_ACTION_FILL = "{{FILL: action}}"
SUMMARY_EXPECTED_FILL = "{{FILL: expected result}}"
SUMMARY_STAGING_DEFAULT = "{{STAGING: a confirmed test value}}"
SUMMARY_VAULT_DEFAULT = "{{VAULT: the test account or secret location}}"
# Operator decision G-439 (answer A): a summary without the skeleton's
# `placeholders` record is checked against the two default slot texts and the
# one token the OP-05 acceptance reading plants.
SUMMARY_UNRECORDED_PLACEHOLDERS = (
    SUMMARY_STAGING_DEFAULT,
    SUMMARY_VAULT_DEFAULT,
    "<id>",
)
SUMMARY_ROW_CELLS = (
    "role",
    "where",
    "action",
    "expected",
    "staging",
    "vault",
    "select",
)


class ExportError(RuntimeError):
    """A requested repository operation could not be completed."""


@dataclass(frozen=True)
class Change:
    path: str
    status: str


def _git(
    root: Path,
    *args: str,
    env: dict[str, str] | None = None,
    check: bool = True,
) -> subprocess.CompletedProcess[bytes]:
    command = [
        "git",
        "--no-optional-locks",
        "--literal-pathspecs",
        "-C",
        str(root),
        *args,
    ]
    result = subprocess.run(command, capture_output=True, env=env, check=False)
    if check and result.returncode:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise ExportError(detail or f"git {args[0]} failed with {result.returncode}")
    return result


def _commit(root: Path, value: str) -> str:
    result = _git(
        root, "rev-parse", "--verify", "--end-of-options", f"{value}^{{commit}}"
    )
    return result.stdout.decode("ascii").strip()


def _is_ancestor(root: Path, older: str, newer: str) -> bool:
    return (
        _git(root, "merge-base", "--is-ancestor", older, newer, check=False).returncode
        == 0
    )


def _changes(root: Path, base: str, head: str) -> list[Change]:
    result = _git(root, "diff", "--name-status", "--no-renames", "-z", base, head)
    tokens = result.stdout.split(b"\0")
    if tokens and not tokens[-1]:
        tokens.pop()
    if len(tokens) % 2:
        raise ExportError("Git returned an incomplete changed-path inventory")
    return [
        Change(
            tokens[index + 1].decode("utf-8", errors="surrogateescape"),
            tokens[index].decode("ascii"),
        )
        for index in range(0, len(tokens), 2)
    ]


def _diff_path(value: str) -> str:
    if value.startswith(("a/", "b/")):
        return value[2:]
    return value


def _diff_files(diff: str) -> dict[str, list[str]]:
    files: dict[str, list[str]] = {}
    old_path = ""
    current_path = ""
    for line in diff.splitlines():
        if line.startswith("--- "):
            old_path = line[4:]
            if old_path != "/dev/null":
                old_path = _diff_path(old_path)
        elif line.startswith("+++ "):
            new_path = line[4:]
            current_path = old_path if new_path == "/dev/null" else _diff_path(new_path)
            if current_path:
                files.setdefault(current_path, [])
        elif current_path and line.startswith(("+", "-")):
            files[current_path].append(line)
    return files


def _sql_close(text: str, opening: int) -> int | None:
    depth = 1
    quote: str | None = None
    index = opening + 1
    while index < len(text):
        character = text[index]
        if quote is not None:
            if character == quote:
                if index + 1 < len(text) and text[index + 1] == quote:
                    index += 1
                else:
                    quote = None
        elif character in "'\"`":
            quote = character
        elif character == "[":
            quote = "]"
        elif character == "(":
            depth += 1
        elif character == ")":
            depth -= 1
            if depth == 0:
                return index
        index += 1
    return None


def _sql_column_declarations(
    text: str, schema_path: str
) -> list[tuple[str, str, str, int]]:
    declarations: list[tuple[str, str, str, int]] = []
    for table in CREATE_TABLE.finditer(text):
        body_start = table.end()
        closing = _sql_close(text, body_start - 1)
        if closing is None:
            continue
        body = text[body_start:closing]
        depth = 0
        quote: str | None = None
        segment_start = 0
        segments: list[tuple[str, int]] = []
        index = 0
        while index < len(body):
            character = body[index]
            if quote is not None:
                if character == quote:
                    if index + 1 < len(body) and body[index + 1] == quote:
                        index += 1
                    else:
                        quote = None
            elif character in "'\"`":
                quote = character
            elif character == "[":
                quote = "]"
            elif character == "(":
                depth += 1
            elif character == ")":
                depth -= 1
            elif character == "," and depth == 0:
                segments.append((body[segment_start:index], segment_start))
                segment_start = index + 1
            index += 1
        segments.append((body[segment_start:], segment_start))
        for segment, offset in segments:
            match = SQL_COLUMN.match(segment)
            if match is None:
                continue
            column = match["name"].strip('`"[]')
            if column.casefold() in SQL_CONSTRAINTS:
                continue
            line = (
                text.count("\n", 0, body_start)
                + body.count("\n", 0, offset + match.start("name"))
                + 1
            )
            declarations.append((column, match["type"], schema_path, line))
    return declarations


def _schema_files_at(root: Path, head: str) -> dict[str, str]:
    paths = _git(root, "ls-tree", "-r", "--name-only", head).stdout.decode(
        "utf-8", errors="surrogateescape"
    )
    return {
        path: _blob(root, head, path)
        for path in paths.splitlines()
        if path.endswith(".sql")
    }


def _changed_column_types(
    changed_lines: Sequence[str], schema_files: Mapping[str, str]
) -> list[str] | str:
    if not schema_files:
        return "column types: no schema file found"
    changed_text = "\n".join(line[1:] for line in changed_lines)
    columns: list[str] = []
    for schema_path, content in schema_files.items():
        for name, type_name, declared_path, line in _sql_column_declarations(
            content, schema_path
        ):
            if re.search(rf"(?<![\w$]){re.escape(name)}(?![\w$])", changed_text, re.I):
                columns.append(f"{name}: {type_name} ({declared_path}:{line})")
    return columns


def _blob(root: Path, commit: str, path: str) -> str:
    result = _git(root, "show", f"{commit}:{path}")
    return result.stdout.decode("utf-8", errors="replace")


def summary_skeleton(
    guides: Sequence[str],
    diff: str,
    record: str | None = None,
    *,
    schema_files: Mapping[str, str] | None = None,
    changed_paths: Sequence[str] = (),
) -> dict[str, Any]:
    """Build the operator-filled PR/Jira summary from committed card and diff text."""
    touches: list[dict[str, Any]] = []
    not_e2e: list[dict[str, str]] = []
    for guide in guides:
        for field in critical_paths.card_fields(guide):
            if field.raw is None or field.none_reason is not None:
                continue
            touches.append(
                {
                    "card": field.identifier,
                    "paths": list(field.paths),
                    "class": field.classification,
                    "why": field.class_reason,
                    "risk": field.risk,
                    "callers": list(field.callers),
                    "unknown_callers": field.unknown_callers,
                }
            )
            if field.not_e2e_verified is not None:
                not_e2e.append(
                    {"card": field.identifier, "reason": field.not_e2e_verified}
                )

    files = _diff_files(diff)
    for path in changed_paths:
        files.setdefault(path, [])
    schemas = schema_files or {}
    class_inputs = {
        path: {
            "changed_lines": lines,
            "column_types": _changed_column_types(lines, schemas),
        }
        for path, lines in files.items()
    }

    placeholders: list[str] = []

    def written(token: str) -> str:
        if token not in placeholders:
            placeholders.append(token)
        return token

    qa_depth = {
        "class": written("{{FILL: A, B or C}}"),
        "why": written("{{FILL: why this class fits the changed entry points}}"),
        "usage": written(
            "{{FILL: active, dormant or unknown; run a read-only production "
            "usage query covering the last 90 days}}"
        ),
        "usage_source": written("{{FILL: code callers or operator query source}}"),
        "depth": written("{{FILL: depth from the table}}"),
    }
    required: list[dict[str, Any]] = []
    record_by_name = {
        critical_path.name: critical_path
        for critical_path in critical_paths.record_paths(record or "")
    }
    path_names: list[str] = []
    for touch in touches:
        for name in touch["paths"]:
            if name not in path_names:
                path_names.append(name)
    for name in path_names:
        critical_path = record_by_name.get(name)
        if critical_path is None:
            continue
        for entry in critical_path.entry_points:
            display = entry.text + (f" ({entry.mark})" if entry.mark else "")
            row: dict[str, Any] = {
                "kind": "flow",
                "role": written(SUMMARY_ROLE_FILL),
                "where": written("{{FILL: entry point: " + display + "}}"),
                "action": written(SUMMARY_ACTION_FILL),
                "expected": written(SUMMARY_EXPECTED_FILL),
            }
            if not entry.clickable:
                row.update(
                    {
                        "staging": written(SUMMARY_STAGING_DEFAULT),
                        "vault": written(SUMMARY_VAULT_DEFAULT),
                        "select": "",
                    }
                )
            required.append(row)
    if not required:
        required.extend(
            {
                "kind": "flow",
                "role": written(SUMMARY_ROLE_FILL),
                "where": written("{{FILL: entry point for " + path + "}}"),
                "action": written(SUMMARY_ACTION_FILL),
                "expected": written(SUMMARY_EXPECTED_FILL),
            }
            for path in files
        )

    return {
        "touches": touches,
        "not_e2e": not_e2e,
        "class_inputs": class_inputs,
        "qa_depth": qa_depth,
        "required": required,
        "optional": [],
        "placeholders": placeholders,
    }


def _fill_marker_paths(value: Any, path: str = "summary") -> list[str]:
    if isinstance(value, str):
        return [path] if "{{FILL:" in value else []
    if isinstance(value, dict):
        return [
            marker
            for key, child in value.items()
            for marker in _fill_marker_paths(child, f"{path}.{key}")
        ]
    if isinstance(value, list):
        return [
            marker
            for index, child in enumerate(value)
            for marker in _fill_marker_paths(child, f"{path}[{index}]")
        ]
    return []


def _summary_rows(summary: Mapping[str, Any], section: str) -> list[Any]:
    value = summary.get(section)
    return value if isinstance(value, list) else []


def summary_refusals(summary: Any) -> list[str]:
    """Return every unfilled or unsafe summary shape before it can be rendered."""
    if not isinstance(summary, dict):
        return ["summary must be an object"]
    # The record holds the skeleton's own FILL markers; the FILL rule reads
    # the summary's content, never that record.
    refusals = [
        f"{path} still contains an unfilled FILL marker"
        for path in _fill_marker_paths(
            {key: value for key, value in summary.items() if key != "placeholders"}
        )
    ]
    tokens: Sequence[str] = SUMMARY_UNRECORDED_PLACEHOLDERS
    if "placeholders" in summary:
        recorded = summary["placeholders"]
        if isinstance(recorded, list) and all(
            isinstance(token, str) and token.strip() for token in recorded
        ):
            tokens = recorded
        else:
            refusals.append("placeholders must be a list of non-empty strings")
            tokens = ()
    qa_depth = summary.get("qa_depth")
    if not isinstance(qa_depth, dict):
        refusals.append("qa_depth must be an object")
        qa_depth = {}
    classification = qa_depth.get("class")
    if not isinstance(classification, str) or classification not in ("A", "B", "C"):
        refusals.append("class must be A, B or C")
    usage = qa_depth.get("usage")
    if classification in ("B", "C") and not (isinstance(usage, str) and usage.strip()):
        refusals.append(f"class {classification} needs a usage reading")
    elif classification in ("B", "C") and usage not in (
        "active",
        "dormant",
        "unknown",
    ):
        refusals.append("usage must be active, dormant or unknown")
    expected_depth: str | None = None
    if classification == "A":
        expected_depth = "smoke"
    elif classification == "B":
        expected_depth = "smoke + edges"
    elif classification == "C":
        expected_depth = "smoke + changed rule" if usage == "dormant" else "full"
    if expected_depth is not None and qa_depth.get("depth") != expected_depth:
        refusals.append(
            f"class {classification} with usage {usage!r} requires depth {expected_depth!r}"
        )

    required = _summary_rows(summary, "required")
    optional = _summary_rows(summary, "optional")
    if not required:
        refusals.append("at least one Required row is needed")
    for section, rows in (("Required", required), ("Optional", optional)):
        for index, row in enumerate(rows):
            label = f"{section}[{index}]"
            if not isinstance(row, dict):
                refusals.append(f"{label} must be an object")
                continue
            if row.get("kind") is not None and (
                not isinstance(row["kind"], str)
                or row["kind"] not in ("flow", "edge", "changed-rule", "smoke")
            ):
                refusals.append(
                    f"{label} kind must be flow, edge, changed-rule or smoke"
                )
            refusals.extend(
                f"{label}.{field} is required"
                for field in ("role", "where", "action", "expected")
                if not isinstance(row.get(field), str) or not row[field].strip()
            )
            for field in SUMMARY_ROW_CELLS:
                value = row.get(field)
                if not isinstance(value, str):
                    continue
                refusals.extend(
                    f"{label}.{field} still contains the placeholder {token!r}"
                    for token in dict.fromkeys(tokens)
                    if token.casefold() in value.casefold()
                    # A FILL marker in this cell is already the FILL rule's refusal.
                    and not (
                        token.startswith(SUMMARY_FILL_PREFIX)
                        and SUMMARY_FILL_PREFIX in value
                    )
                )
            has_slots = any(
                isinstance(value, str)
                and ("{{STAGING:" in value or "{{VAULT:" in value)
                for value in row.values()
            )
            if has_slots:
                query = row.get("select")
                if not isinstance(query, str) or not query.strip():
                    refusals.append(
                        f"{label}.select is required for staging or vault slots"
                    )
                    continue
                normalized_query = query.strip()
                if normalized_query.endswith(";"):
                    normalized_query = normalized_query[:-1].rstrip()
                if (
                    not re.match(r"SELECT\b", normalized_query, re.IGNORECASE)
                    or ";" in normalized_query
                    or SQL_WRITE_WORD.search(normalized_query) is not None
                ):
                    refusals.append(f"{label}.select must be one read-only SELECT")
    return refusals


class SummaryRefusalError(ExportError):
    def __init__(self, reasons: list[str]) -> None:
        super().__init__("; ".join(reasons))
        self.reasons = reasons


def _markdown_cell(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\n", "<br>")


def _render_summary_rows(rows: Sequence[Any]) -> list[str]:
    rendered = [
        "| Role | Where | Action | Expected result |",
        "|---|---|---|---|",
    ]
    for row in rows:
        where = str(row["where"])
        for key in ("staging", "vault"):
            if row.get(key):
                where += "<br>" + str(row[key])
        rendered.append(
            "| "
            + " | ".join(
                _markdown_cell(value)
                for value in (row["role"], where, row["action"], row["expected"])
            )
            + " |"
        )
        if row.get("select"):
            rendered.append(
                "| | Read-only check: `" + _markdown_cell(row["select"]) + "` | | |"
            )
    return rendered


def render_summary(summary: Any) -> str:
    """Refuse unfilled summaries, then render the PR body and Jira scope section."""
    refusals = summary_refusals(summary)
    if refusals:
        raise SummaryRefusalError(refusals)
    assert isinstance(summary, dict)
    touches = summary.get("touches", [])
    not_e2e = summary.get("not_e2e", [])
    qa_depth = summary["qa_depth"]
    required = summary["required"]
    optional = summary["optional"]
    lines = ["## What this touches", ""]
    if not touches:
        lines.append("- No business paths are named in the guide cards.")
    for touch in touches:
        if isinstance(touch, str):
            lines.append(f"- {touch}")
            continue
        callers = ", ".join(touch["callers"]) or "none found"
        unknown = touch.get("unknown_callers") or "none"
        lines.append(
            f"- {touch['card']}: {', '.join(touch['paths'])} "
            f"(risk {touch['risk']}); callers: {callers}; unknown: {unknown}"
        )
    lines.extend(
        f"- {item['card']}: Not E2E-verified — {item['reason']}" for item in not_e2e
    )
    lines.extend(
        [
            "",
            "## QA depth",
            "",
            f"Class: {qa_depth['class']} — {qa_depth['why']}",
            (
                "Usage: not needed for A"
                if qa_depth["class"] == "A" and not qa_depth.get("usage")
                else f"Usage: {qa_depth['usage']} (source: {qa_depth['usage_source']})"
            ),
            f"Depth: {qa_depth['depth']}",
        ]
    )
    slot_rows = sum(
        1
        for row in required + optional
        if isinstance(row, dict)
        and any(
            isinstance(value, str) and ("{{STAGING:" in value or "{{VAULT:" in value)
            for value in row.values()
        )
    )
    lines.extend(
        [
            "Developer prep: "
            f"{slot_rows} row(s) need staging values and a vault entry before QA "
            "(marked {{STAGING}} / {{VAULT}})",
            "",
            "### Required",
            "",
            *_render_summary_rows(required),
            "",
            "### Optional",
            "",
            *_render_summary_rows(optional),
            "",
            "## For the Jira task",
            "",
            "**Scope of tests**",
            "",
            *_render_summary_rows(required),
        ]
    )
    return "\n".join(lines) + "\n"


def _summary_from_repository(
    root: Path, base: str, head: str, guide_paths: Sequence[str]
) -> dict[str, Any]:
    from tools.lifecycle_paths import blob_at, committed_physical_path

    root = root.resolve(strict=True)
    base_commit = _commit(root, base)
    head_commit = _commit(root, head)
    guides = [
        blob_at(
            root, head_commit, committed_physical_path(root, head_commit, path)
        ).decode("utf-8", errors="replace")
        for path in guide_paths
    ]
    record_entry = _tree_entry(root, head_commit, critical_paths.RECORD_PATH)
    record = (
        _blob(root, head_commit, critical_paths.RECORD_PATH)
        if record_entry is not None
        else None
    )
    diff = _git(
        root,
        "-c",
        "core.quotePath=false",
        "diff",
        "--no-ext-diff",
        "--no-textconv",
        "--no-renames",
        "--unified=0",
        base_commit,
        head_commit,
    ).stdout.decode("utf-8", errors="replace")
    changes = _changes(root, base_commit, head_commit)
    return summary_skeleton(
        guides,
        diff,
        record,
        schema_files=_schema_files_at(root, head_commit),
        changed_paths=[change.path for change in changes],
    )


def _lifecycle_roots() -> tuple[str, ...]:
    return tuple(
        prefix
        for prefix in round_evidence.LIFECYCLE_ROOTS
        if prefix not in finding_guard.BARE_ARTIFACT_ROOTS
    )


def _legacy_lifecycle_reason(
    root: Path, change: Change, base: str, head: str, warnings: list[dict[str, Any]]
) -> str | None:
    if not change.path.endswith(".md") or not any(
        change.path.startswith(prefix) for prefix in finding_guard.BARE_ARTIFACT_ROOTS
    ):
        return None
    source_commit = base if change.status.startswith("D") else head
    content = _blob(root, source_commit, change.path)
    try:
        role, _shape, _reason = finding_guard._classify_lifecycle(
            change.path, content, committed=True
        )
    except ValueError as error:
        warnings.append(
            {
                "path": change.path,
                "kind": "lifecycle-unparseable",
                "reason": str(error),
            }
        )
        return "reader could not classify committed lifecycle Markdown"
    if role is not finding_guard.StagedRole.UNKNOWN:
        return f"committed lifecycle role: {role.value}"
    return None


def _cut_reason(
    root: Path,
    change: Change,
    base: str,
    head: str,
    warnings: list[dict[str, Any]],
) -> str | None:
    if change.path.startswith(finding_guard.TOOLKIT_ROOT):
        return "toolkit lifecycle root"
    if any(change.path.startswith(prefix) for prefix in _lifecycle_roots()):
        return "cycle-state root"
    work_root = evidence_retention.WORK_ROOT.parts[0] + "/"
    if change.path.startswith(work_root):
        return "evidence work root"
    for prefix, owner in UNCODED_CUT_ROOTS.items():
        if change.path.startswith(prefix):
            return f"root named by {owner}"
    return _legacy_lifecycle_reason(root, change, base, head, warnings)


def _line_kinds(line: str) -> list[str]:
    return [kind for kind, pattern in LEAK_PATTERNS.items() if pattern.search(line)]


def _added_line_warnings(
    root: Path, base: str, head: str, change: Change
) -> list[dict[str, Any]]:
    if change.status.startswith("D"):
        return []
    result = _git(
        root,
        "diff",
        "--no-ext-diff",
        "--no-textconv",
        "--no-renames",
        "--unified=0",
        base,
        head,
        "--",
        change.path,
    )
    warnings: list[dict[str, Any]] = []
    line_number = 0
    in_hunk = False
    for line in result.stdout.decode("utf-8", errors="replace").splitlines():
        header = HUNK_HEADER.match(line)
        if header:
            line_number = int(header.group(1))
            in_hunk = True
        elif not in_hunk and line.startswith(("+++ ", "--- ")):
            continue
        elif line.startswith("+"):
            warnings.extend(
                {"path": change.path, "line": line_number, "kind": kind}
                for kind in _line_kinds(line[1:])
            )
            line_number += 1
        elif line.startswith(" "):
            line_number += 1
    return warnings


def plan_export(root: Path, base: str, head: str) -> dict[str, list[dict[str, Any]]]:
    root = root.resolve(strict=True)
    base_commit = _commit(root, base)
    head_commit = _commit(root, head)
    cut: list[dict[str, Any]] = []
    kept: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    for change in _changes(root, base_commit, head_commit):
        reason = _cut_reason(root, change, base_commit, head_commit, warnings)
        if reason is not None:
            cut.append({"path": change.path, "reason": reason})
            continue
        kept.append({"path": change.path, "status": change.status})
        warnings.extend(_added_line_warnings(root, base_commit, head_commit, change))
    return {"cut": cut, "kept": kept, "warnings": warnings}


def _tree_entry(root: Path, head: str, path: str) -> tuple[str, str] | None:
    result = _git(root, "ls-tree", "-z", "--full-tree", head, "--", path)
    if not result.stdout:
        return None
    metadata, _path = result.stdout.split(b"\t", 1)
    mode, object_type, object_id = metadata.decode("ascii").split()
    if object_type != "blob":
        raise ExportError(f"changed path is not a file: {path}")
    return mode, object_id


def _index_git(
    root: Path, environment: dict[str, str], *args: str
) -> subprocess.CompletedProcess[bytes]:
    return _git(root, "-c", "core.splitIndex=false", *args, env=environment)


def _new_tree(root: Path, base: str, head: str, kept: list[dict[str, Any]]) -> str:
    with tempfile.TemporaryDirectory(prefix="pr-export-index-") as temporary:
        environment = {**os.environ, "GIT_INDEX_FILE": str(Path(temporary) / "index")}
        _index_git(root, environment, "read-tree", base)
        for item in kept:
            path = str(item["path"])
            status = str(item["status"])
            if status.startswith("D"):
                _index_git(
                    root, environment, "update-index", "--force-remove", "--", path
                )
                continue
            entry = _tree_entry(root, head, path)
            if entry is None:
                raise ExportError(f"changed path is missing from head: {path}")
            mode, object_id = entry
            _index_git(
                root,
                environment,
                "update-index",
                "--add",
                "--cacheinfo",
                mode,
                object_id,
                path,
            )
        return (
            _index_git(root, environment, "write-tree").stdout.decode("ascii").strip()
        )


def _branch_exists(root: Path, branch: str) -> bool:
    return (
        _git(
            root,
            "show-ref",
            "--verify",
            "--quiet",
            f"refs/heads/{branch}",
            check=False,
        ).returncode
        == 0
    )


def _branch_name_valid(root: Path, branch: str) -> bool:
    result = _git(root, "check-ref-format", "--branch", branch, check=False)
    return result.returncode == 0 and result.stdout.decode().strip() == branch


def _build_refusals(
    root: Path, base: str, head: str, branch: str, message: str, update: bool
) -> list[str]:
    refusals = [
        f"branch name contains forbidden marker: {marker}"
        for marker in BRANCH_MARKERS
        if marker in branch.casefold()
    ]
    valid_name = _branch_name_valid(root, branch)
    if not valid_name:
        refusals.append("branch name is not a valid local branch name")
    exists = _branch_exists(root, branch) if valid_name else False
    if exists and not update:
        refusals.append("branch already exists; use --update to extend it")
    if update and not exists:
        refusals.append("--update requires an existing branch")
    if update and exists:
        tip = _commit(root, f"refs/heads/{branch}")
        if not _is_ancestor(root, base, tip):
            refusals.append("base is not an ancestor of the existing branch")
    if not _is_ancestor(root, base, head):
        refusals.append("base is not an ancestor of head")
    if any(_line_kinds(line) for line in message.splitlines()):
        refusals.append("commit message contains a leak pattern")
    return refusals


def build_export(
    root: Path,
    base: str,
    head: str,
    branch: str,
    message_file: Path,
    update: bool,
) -> tuple[dict[str, list[dict[str, Any]]], str]:
    root = root.resolve(strict=True)
    plan = plan_export(root, base, head)
    base_commit = _commit(root, base)
    head_commit = _commit(root, head)
    message = message_file.read_bytes().decode("utf-8", errors="replace")
    refusals = _build_refusals(root, base_commit, head_commit, branch, message, update)
    if refusals:
        raise RefusalError(refusals)
    old_tip = _commit(root, f"refs/heads/{branch}") if update else base_commit
    tree = _new_tree(root, base_commit, head_commit, plan["kept"])
    commit_args = ["commit-tree", tree, "-p", old_tip, "-F", str(message_file)]
    new_commit = _git(root, *commit_args).stdout.decode("ascii").strip()
    if update:
        _git(
            root,
            "update-ref",
            f"refs/heads/{branch}",
            new_commit,
            old_tip,
        )
    else:
        _git(root, "branch", "--no-track", branch, new_commit)
    return plan, new_commit


class RefusalError(ExportError):
    def __init__(self, reasons: list[str]) -> None:
        super().__init__("; ".join(reasons))
        self.reasons = reasons


def _print_plan(plan: dict[str, list[dict[str, Any]]]) -> None:
    for heading in ("cut", "kept", "warnings"):
        print(f"{heading.title()}:")
        for item in plan[heading]:
            detail = item.get("reason", item.get("status", item.get("kind", "")))
            line = f" line {item['line']}" if "line" in item else ""
            print(f"- {item['path']}{line}: {detail}")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("plan", "build"):
        command = commands.add_parser(name)
        command.add_argument("--root", type=Path, default=Path("."))
        command.add_argument("--base", required=True)
        command.add_argument("--head", default="HEAD")
        command.add_argument("--json", action="store_true")
        if name == "build":
            command.add_argument("--branch", required=True)
            command.add_argument("--message-file", type=Path, required=True)
            command.add_argument("--update", action="store_true")
    summary = commands.add_parser("summary")
    summary.add_argument("--root", type=Path)
    summary.add_argument("--base")
    summary.add_argument("--head", default="HEAD")
    summary.add_argument("--guide", action="append", default=[])
    summary.add_argument("--filled", type=Path)
    summary.add_argument("--body-file", type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    arguments = _parser().parse_args(argv)
    try:
        if arguments.command == "summary":
            if arguments.filled is not None:
                if (
                    arguments.body_file is None
                    or arguments.root is not None
                    or arguments.base is not None
                    or arguments.guide
                ):
                    raise ExportError(
                        "summary --filled needs --body-file and cannot take repository inputs"
                    )
                try:
                    summary = json.loads(arguments.filled.read_text(encoding="utf-8"))
                    body = render_summary(summary)
                except SummaryRefusalError as error:
                    for reason in error.reasons:
                        print(f"refused: {reason}", file=sys.stderr)
                    return 2
                arguments.body_file.write_text(body, encoding="utf-8")
                return 0
            if (
                arguments.root is None
                or arguments.base is None
                or not arguments.guide
                or arguments.body_file is not None
            ):
                raise ExportError(
                    "summary needs --root, --base and at least one --guide"
                )
            skeleton = _summary_from_repository(
                arguments.root,
                arguments.base,
                arguments.head,
                arguments.guide,
            )
            print(json.dumps(skeleton, ensure_ascii=False, indent=2, sort_keys=True))
            print()
            sys.stdout.write(SUMMARY_REFERENCE.read_text(encoding="utf-8"))
            return 0
        if arguments.command == "plan":
            plan = plan_export(arguments.root, arguments.base, arguments.head)
            if arguments.json:
                print(json.dumps(plan, ensure_ascii=True, sort_keys=True))
            else:
                _print_plan(plan)
            return 0
        plan, commit = build_export(
            arguments.root,
            arguments.base,
            arguments.head,
            arguments.branch,
            arguments.message_file,
            arguments.update,
        )
        if arguments.json:
            print(
                json.dumps(
                    {**plan, "branch": arguments.branch, "commit": commit},
                    ensure_ascii=True,
                    sort_keys=True,
                )
            )
        else:
            _print_plan(plan)
            print(f"Built branch: {arguments.branch}")
            print(f"Commit: {commit}")
        return 0
    except RefusalError as error:
        for reason in error.reasons:
            print(f"refused: {reason}", file=sys.stderr)
        return 2
    except (ExportError, OSError, ValueError) as error:
        print(f"pr-export: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
