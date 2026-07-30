#!/usr/bin/env python3
"""Compile the minimum structured brief that a workstream worker may receive."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from execution_contract import (
    ContractError,
    compile_worker_brief,
    load_json,
    worker_brief_bytes,
    write_json,
)


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Parse a compile request and an optional explicit output."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    return parser.parse_args(argv)


def render_markdown(brief: dict[str, Any]) -> str:
    """Render the same structured payload without importing a full guide."""

    attempt = brief["attempt"]
    cards = brief["cards"]
    exact_base = brief["exact_base"]
    output = brief["output_contract"]
    assert isinstance(attempt, dict)
    assert isinstance(cards, list)
    assert isinstance(exact_base, dict)
    assert isinstance(output, dict)
    lines = [
        "# Worker brief",
        "",
        f"- Attempt: {attempt['attempt_id']}",
        f"- Cases: {', '.join(str(item) for item in attempt['case_ids'])}",
        f"- Exact base: {exact_base['git_commit']}",
        "",
        "## Cards",
    ]
    for card in cards:
        assert isinstance(card, dict)
        lines.append(f"- {card['id']} — {card['title']}")
    lines.extend(["", "## Required output"])
    lines.extend(f"- {item}" for item in output["required"])
    lines.extend(["", f"Compiled dispatch bytes: {worker_brief_bytes(brief)}"])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """Emit a deterministic worker brief or fail before any worker launch."""

    args = parse_args(argv or sys.argv[1:])
    try:
        brief = compile_worker_brief(load_json(args.request))
        if args.output is not None:
            write_json(args.output, brief)
        if args.format == "markdown":
            print(render_markdown(brief))
        else:
            print(json.dumps(brief, ensure_ascii=False, sort_keys=True))
        return 0
    except ContractError as error:
        print(json.dumps({"status": "refused", "reason": str(error)}))
        return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
