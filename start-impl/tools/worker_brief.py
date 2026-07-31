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
    canonical_json,
    compile_worker_brief,
    load_json,
    prepare_external_output,
    write_prepared_json,
)


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Parse a compile request and an optional explicit output."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="repository root")
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    return parser.parse_args(argv)


def render_markdown(brief: dict[str, Any]) -> str:
    """Render every field of the minimal payload for human inspection.

    Canonical JSON is the standard dispatched representation because its byte
    sequence is the one measured by the payload gate. Markdown is an optional,
    faithful inspection view; it must never silently discard safeguards.
    """

    schema = brief["schema"]
    guide = brief["guide"]
    attempt = brief["attempt"]
    cards = brief["cards"]
    exact_base = brief["exact_base"]
    ownership = brief["ownership"]
    quality = brief["quality_ladder"]
    ledger = brief["ledger_prohibition"]
    evidence = brief["relevant_evidence"]
    output = brief["output_contract"]
    handoff = brief["handoff_contract"]
    safeguards = brief["safeguards"]
    branch = brief["execution_branch"]
    assert isinstance(schema, str)
    assert isinstance(guide, dict)
    assert attempt is None or isinstance(attempt, dict)
    assert isinstance(cards, list)
    assert isinstance(exact_base, dict)
    assert isinstance(ownership, list)
    assert isinstance(quality, dict)
    assert isinstance(ledger, dict)
    assert isinstance(evidence, list)
    assert isinstance(output, dict)
    assert isinstance(handoff, dict)
    assert isinstance(safeguards, list)
    assert isinstance(branch, dict)
    lines = [
        "# Worker brief",
        "",
        f"- Schema: {schema}",
        "",
        "## Guide identity",
        f"- Artifact: {guide['artifact_id']}",
        f"- Digest: {guide['digest']}",
        "",
        "## Attempt",
    ]
    if attempt is None:
        lines.append("- Graphless: no attempt or lineage event exists.")
    else:
        strategy_label = "Root cause" if "root_cause" in attempt else "Approach"
        strategy_digest_field = (
            "root_cause_digest" if "root_cause" in attempt else "approach_digest"
        )
        strategy_field = "root_cause" if "root_cause" in attempt else "approach"
        lines.extend(
            [
                f"- Attempt: {attempt['attempt_id']}",
                f"- Cases: {', '.join(str(item) for item in attempt['case_ids'])}",
                f"- Hypothesis: {attempt['hypothesis_id']} ({attempt['hypothesis_digest']}) — {attempt['hypothesis']}",
                f"- {strategy_label}: {attempt[strategy_digest_field]} — {attempt[strategy_field]}",
            ]
        )
    lines.extend(
        [
            "",
            "## Exact base",
            f"- Git commit: {exact_base['git_commit']}",
            f"- Ref-set digest: {exact_base['ref_set_digest']}",
            "```json",
            canonical_json(exact_base),
            "```",
            "",
            "## Ownership",
        ]
    )
    lines.extend(f"- {item}" for item in ownership)
    lines.extend(["", "## Cards"])
    for card in cards:
        assert isinstance(card, dict)
        lines.append(f"### {card['id']} — {card['title']}")
        lines.extend(f"- {item}" for item in card["instructions"])
    lines.extend(["", "## Quality ladder"])
    for label in (
        "card",
        "after_merged_workstream",
        "finalization_or_cross_cutting_boundary",
    ):
        commands = quality[label]
        assert isinstance(commands, list)
        lines.append(f"### {label}")
        lines.extend(f"- {item}" for item in commands)
    worker_runnable = quality["worker_runnable_rungs"]
    orchestrator_only = quality["orchestrator_only_rungs"]
    assert isinstance(worker_runnable, list)
    assert isinstance(orchestrator_only, list)
    lines.append(f"- worker_runnable_rungs: {', '.join(worker_runnable)}")
    lines.append(f"- orchestrator_only_rungs: {', '.join(orchestrator_only)}")
    lines.extend(
        [
            "",
            "## Ledger prohibition",
            f"- may_write: {ledger['may_write']}",
            f"- {ledger['rule']}",
            "",
            "## Relevant evidence",
        ]
    )
    for item in evidence:
        assert isinstance(item, dict)
        lines.append(f"- {item['kind']}: {item['value']}")
    lines.extend(["", "## Safeguards"])
    lines.extend(f"- {item}" for item in safeguards)
    lines.extend(["", "## Execution branch"])
    lines.extend(f"- {key}: {branch[key]}" for key in sorted(branch) if key != "notes")
    notes = branch["notes"]
    assert isinstance(notes, list)
    lines.extend(f"- note: {item}" for item in notes)
    commit_protocol = output["commit"]
    assert isinstance(commit_protocol, dict)
    tag_command = commit_protocol["tag_command"]
    assert isinstance(tag_command, str)
    lines.extend(
        [
            "",
            "## Required output",
            f"- Tag command: {tag_command}",
            "```json",
            canonical_json(output),
            "```",
            "",
            "## Merge handoff requirements",
            "```json",
            canonical_json(handoff),
            "```",
        ]
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """Emit a deterministic worker brief or fail before any worker launch."""

    args = parse_args(argv or sys.argv[1:])
    try:
        brief = compile_worker_brief(load_json(args.request))
        if args.output is not None:
            output = prepare_external_output(Path(args.root), args.output)
            write_prepared_json(output, brief, canonical=True)
        if args.format == "markdown":
            print(render_markdown(brief))
        else:
            print(canonical_json(brief))
        return 0
    except ContractError as error:
        print(json.dumps({"status": "refused", "reason": str(error)}))
        return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
