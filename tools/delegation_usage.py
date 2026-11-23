"""Read Claude transcript usage and Codex executor usage receipts."""

from __future__ import annotations

import argparse
import json
import re
import statistics
from pathlib import Path
from typing import Any

CLAUDE_FIELDS = (
    "input_tokens",
    "cache_creation_input_tokens",
    "cache_read_input_tokens",
    "output_tokens",
)


def _role(description: object) -> str:
    if not isinstance(description, str):
        return "other"
    if re.fullmatch(r"impl:[^:]+:[^:]+:codex-.+", description):
        return "launcher"
    if description.startswith("integrator:"):
        return "integrator"
    if description.startswith("fix:"):
        return "fix"
    if re.match(r"Agent \d+ — Workstream .+", description):
        return "writer"
    return "other"


def read_agent(transcript: Path) -> dict[str, Any]:
    """Count each assistant message once, using the first row with its ID."""
    totals = dict.fromkeys(CLAUDE_FIELDS, 0)
    seen: set[str] = set()
    messages = 0
    started: str | None = None

    with transcript.open(encoding="utf-8") as source:
        for line in source:
            row = json.loads(line)
            if not isinstance(row, dict):
                continue
            timestamp = row.get("timestamp")
            if started is None and isinstance(timestamp, str) and timestamp:
                started = timestamp
            if row.get("type") != "assistant":
                continue
            message = row.get("message")
            if not isinstance(message, dict):
                continue
            message_id = message.get("id")
            if not isinstance(message_id, str) or not message_id or message_id in seen:
                continue
            seen.add(message_id)
            messages += 1
            usage = message.get("usage")
            if not isinstance(usage, dict):
                continue
            for field in CLAUDE_FIELDS:
                value = usage.get(field, 0)
                if isinstance(value, int) and not isinstance(value, bool):
                    totals[field] += value

    return {"messages": messages, "started": started, "usage": totals}


def read_workflows(root: Path) -> list[dict[str, Any]]:
    """Read every Workflow agent transcript and its metadata sidecar."""
    rows: list[dict[str, Any]] = []
    for transcript in sorted(root.glob("wf_*/agent-*.jsonl")):
        metadata = json.loads(
            transcript.with_suffix(".meta.json").read_text(encoding="utf-8")
        )
        description = metadata.get("description")
        record = read_agent(transcript)
        rows.append(
            {
                **record,
                "workflow": transcript.parent.name,
                "agent": transcript.stem,
                "description": description,
                "model": metadata.get("model"),
                "role": _role(description),
            }
        )
    return rows


def codex_usage(run_dir: Path) -> dict[str, dict[str, int]]:
    """Read published CODEX-USAGE receipts, omitting unavailable usage."""
    result: dict[str, dict[str, int]] = {}
    for receipt in sorted(run_dir.glob("*.out")):
        usage_line = next(
            (
                line.partition("=")[2]
                for line in receipt.read_text(encoding="utf-8").splitlines()
                if line.startswith("CODEX-USAGE=")
            ),
            None,
        )
        if usage_line is None or usage_line == "unavailable":
            continue
        event = json.loads(usage_line)
        usage = event.get("usage")
        if not isinstance(usage, dict):
            continue
        result[receipt.stem] = {
            field: value
            for field, value in usage.items()
            if isinstance(value, int) and not isinstance(value, bool)
        }
    return result


def _selected_rows(
    rows: list[dict[str, Any]],
    *,
    role: str | None,
    model: str | None,
    started_before: str | None,
) -> list[dict[str, Any]]:
    return [
        row
        for row in rows
        if (role is None or row["role"] == role)
        and (model is None or row["model"] == model)
        and (
            started_before is None
            or (isinstance(row["started"], str) and row["started"] < started_before)
        )
    ]


def _role_summaries(rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    summaries: dict[str, dict[str, Any]] = {}
    for role in sorted({row["role"] for row in rows}):
        members = [row for row in rows if row["role"] == role]
        summaries[role] = {
            "agents": len(members),
            "totals": {
                field: sum(row["usage"][field] for row in members)
                for field in CLAUDE_FIELDS
            },
            "medians": {
                field: statistics.median(row["usage"][field] for row in members)
                for field in CLAUDE_FIELDS
            },
        }
    return summaries


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workflows", type=Path)
    parser.add_argument("--run-dir", type=Path, action="append", default=[])
    parser.add_argument("--role")
    parser.add_argument("--model")
    parser.add_argument("--started-before")
    parser.add_argument("--json", type=Path, dest="json_output")
    args = parser.parse_args()

    rows = _selected_rows(
        read_workflows(args.workflows),
        role=args.role,
        model=args.model,
        started_before=args.started_before,
    )
    report = {
        "agents": rows,
        "roles": _role_summaries(rows),
        "codex_runs": {str(run_dir): codex_usage(run_dir) for run_dir in args.run_dir},
    }
    output = json.dumps(report, indent=2, sort_keys=True) + "\n"
    print(output, end="")
    if args.json_output is not None:
        args.json_output.write_text(output, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
