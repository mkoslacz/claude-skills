#!/usr/bin/env python3
"""Compile the minimum structured brief that a workstream worker may receive."""

from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path
from typing import Any

TOOLS_ROOT = Path(__file__).resolve().parent
if str(TOOLS_ROOT) not in sys.path:
    sys.path.insert(0, str(TOOLS_ROOT))

from execution_contract import (  # noqa: E402
    ContractError,
    canonical_json,
    compile_worker_brief,
    load_json,
    prepare_external_output,
    validate_compiled_round_manifest,
    write_prepared_json,
)
from round_manifest import source_bound_guide_request  # noqa: E402


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Parse a compile request and an optional explicit output."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="repository root")
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument(
        "--round-manifest",
        type=Path,
        help=(
            "source-bound compiled round manifest used to derive guide marker "
            "requirements for this worker"
        ),
    )
    parser.add_argument("--output", type=Path)
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    return parser.parse_args(argv)


def request_with_derived_guide_record_required(
    root: Path,
    request: object,
    manifest: object,
) -> object:
    """Attach only marker rows re-derived from one source-bound round manifest.

    This is a transport adapter, not a second parser.  It resolves the guide's
    effective binding through the manifest resolver, revalidates the manifest
    against those immutable bytes, then copies only records for this manifest
    workstream into the brief request.  Callers never type
    ``guide_record_required`` into a worker request.
    """

    if not isinstance(request, dict):
        raise ContractError(
            "worker brief request must be an object before manifest binding"
        )
    if "guide_record_required" in request:
        raise ContractError(
            "guide_record_required is derived from --round-manifest and must not be supplied"
        )
    if not isinstance(manifest, dict):
        raise ContractError("round manifest must be an object")
    manifest_guide = manifest.get("guide")
    if not isinstance(manifest_guide, dict):
        raise ContractError("round manifest must carry a source-bound guide")
    artifact_id = manifest_guide.get("artifact_id")
    guide_digest = manifest_guide.get("digest")
    if not isinstance(artifact_id, str) or not isinstance(guide_digest, str):
        raise ContractError("round manifest guide identity is malformed")
    request_guide = request.get("guide")
    if request_guide != {"artifact_id": artifact_id, "digest": guide_digest}:
        raise ContractError(
            "worker brief guide must exactly match the source-bound round manifest guide"
        )
    resolver_request = {"guide": {"artifact_id": artifact_id, "digest": guide_digest}}
    resolved, guide_bytes = source_bound_guide_request(root, resolver_request)
    if guide_bytes is None or not isinstance(resolved, dict):
        raise ContractError(
            "round manifest guide binding did not resolve immutable bytes"
        )
    resolved_guide = resolved.get("guide")
    if not isinstance(resolved_guide, dict):
        raise ContractError("round manifest guide binding is malformed")
    if resolved_guide != manifest_guide:
        raise ContractError(
            "round manifest guide binding changed; recompile the manifest before dispatch"
        )
    validated = validate_compiled_round_manifest(manifest, guide_bytes=guide_bytes)
    workstream_id = request.get("workstream_id")
    cards = request.get("cards")
    if not isinstance(workstream_id, str) or not isinstance(cards, list):
        raise ContractError(
            "worker brief request must carry workstream_id and cards before manifest binding"
        )
    workstreams = validated["workstreams"]
    assert isinstance(workstreams, list)
    workstream = next(
        (
            item
            for item in workstreams
            if isinstance(item, dict) and item.get("id") == workstream_id
        ),
        None,
    )
    if not isinstance(workstream, dict):
        raise ContractError(
            f"worker brief workstream_id {workstream_id} is absent from the round manifest"
        )
    manifest_card_ids = workstream.get("cards")
    if not isinstance(manifest_card_ids, list):
        raise ContractError("round manifest workstream cards are malformed")
    selected_cards: list[str] = []
    for index, card in enumerate(cards):
        if not isinstance(card, dict) or not isinstance(card.get("id"), str):
            raise ContractError(
                f"worker brief cards[{index}].id is required before manifest binding"
            )
        selected_cards.append(card["id"])
    if len(set(selected_cards)) != len(selected_cards):
        raise ContractError(
            "worker brief cards must not repeat ids before manifest binding"
        )
    unknown_cards = sorted(set(selected_cards) - set(manifest_card_ids))
    if unknown_cards:
        raise ContractError(
            "worker brief cards are absent from its round-manifest workstream: "
            + ", ".join(unknown_cards)
        )
    records = validated["record_required"]
    assert isinstance(records, list)
    selected_records = [
        copy.deepcopy(item)
        for item in records
        if isinstance(item, dict) and item.get("card_id") in selected_cards
    ]
    derived = copy.deepcopy(request)
    derived_cards = derived["cards"]
    assert isinstance(derived_cards, list)
    records_by_card: dict[str, list[str]] = {card_id: [] for card_id in selected_cards}
    for item in selected_records:
        card_id = item["card_id"]
        key = item["key"]
        assert isinstance(card_id, str)
        assert isinstance(key, str)
        records_by_card[card_id].append(key)
    for card in derived_cards:
        assert isinstance(card, dict)
        card_id = card["id"]
        assert isinstance(card_id, str)
        expected_keys = sorted(records_by_card[card_id])
        supplied_keys = card.get("record_required")
        if supplied_keys is not None and supplied_keys != expected_keys:
            raise ContractError(
                f"worker brief cards.{card_id}.record_required must match the "
                "source-bound round manifest"
            )
        card["record_required"] = expected_keys
    derived["guide_record_required"] = selected_records
    return derived


def refuse_unbound_record_requirements(request: object) -> None:
    """Close the public CLI bypass around source-bound marker evidence.

    ``compile_worker_brief`` remains a pure adapter for already-derived data and
    unit-level contracts.  A human-facing CLI request, however, cannot claim a
    guide marker without the manifest resolver proving the guide bytes first.
    """

    if not isinstance(request, dict):
        return
    if "guide_record_required" in request:
        raise ContractError(
            "guide_record_required requires --round-manifest source binding"
        )
    cards = request.get("cards")
    if not isinstance(cards, list):
        return
    for index, card in enumerate(cards):
        if isinstance(card, dict) and "record_required" in card:
            raise ContractError(
                "cards["
                f"{index}].record_required requires --round-manifest source binding"
            )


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
        request = load_json(args.request)
        if args.round_manifest is not None:
            request = request_with_derived_guide_record_required(
                Path(args.root), request, load_json(args.round_manifest)
            )
        else:
            refuse_unbound_record_requirements(request)
        brief = compile_worker_brief(request)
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
