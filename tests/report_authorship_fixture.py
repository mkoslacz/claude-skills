"""Native report-author fixtures shared by publication and refusal controls."""

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from tests.claude_model_fixture import write_cache
from tools import implementation_authorship as authorship
from tools import report_facts, report_kit, round_close


def implementation_facts(
    *,
    sources: list[str],
    cards: dict[str, tuple[str, str]],
    summary: dict[str, str],
    title: str = "fixture",
    delivery_round: str = "1 of 50",
    state: str = "implemented",
) -> dict[str, Any]:
    template = round_close.report_template(
        round_close.TOOLKIT_ROOT / "start-impl" / "SKILL.md"
    )
    labels, headings = round_close.template_shape(template)
    lines = template.splitlines()
    walk, probes = (
        round_close._table_header_rows(round_close._section_body_lines(lines, heading))[
            0
        ]
        for heading in ("## Card walk", "## Probe results")
    )
    facts = report_kit._facts_template(
        guide=sources[0],
        card_ids=list(cards),
        summary_labels=labels,
        sections=headings,
        card_walk_table=walk,
        probe_table=probes,
    )
    del facts["cost"]
    facts.update(
        sources=sources,
        title=f"Implementation Report — {title}",
        delivery_round=delivery_round,
    )
    facts["handoff"].update(Evidence="fixture report", Next="verification")
    fields = facts["sections"]["Summary"]["fields"]
    fields.update(dict.fromkeys(report_facts.open_values(fields), "recorded"))
    fields.update(summary)
    return report_facts.judged(
        facts,
        {
            **{
                heading: "none"
                for heading in headings
                if facts["sections"].get(heading) == "<section body>"
            },
            "State": state,
            **{
                ref.rpartition("#")[2]: {"outcome": outcome, "evidence": evidence}
                for ref, (outcome, evidence) in cards.items()
            },
        },
    )


def author(directory: Path, role: str) -> dict[str, Any]:
    cache = write_cache(directory / "author-catalogue.json")
    resolution = authorship.resolve_route(role, "claude-code", catalogue=cache)
    native = directory / f"{role}-launch.jsonl"
    native.write_text(
        json.dumps(
            {
                "type": "system",
                "subtype": "init",
                "agentId": f"report-{role}",
                "timestamp": datetime.now(UTC).isoformat(),
                **resolution["arguments"],
            }
        )
        + "\n"
    )
    recorded = authorship.record_author(role, resolution, native)
    receipt = recorded["launch_receipt"]
    assert (receipt["accepted_model"], receipt["accepted_effort"]) == (
        resolution["arguments"]["model"],
        resolution["arguments"]["effort"],
    )
    return recorded


def signed_authorship(
    text: str, directory: Path, head: str = "a" * 40
) -> dict[str, Any]:
    draft = authorship.embed(
        text, {"schema": authorship.SCHEMA, "drafter": author(directory, "drafter")}
    )
    signer = author(directory, "signer")
    digest = authorship.content_digest(draft)
    signed = authorship.sign(
        draft,
        author=signer,
        decisions={
            "signer_run_id": signer["launch_receipt"]["no_history_run_id"],
            "card_outcomes": authorship.card_outcomes(draft),
        },
        admission={
            "head": head,
            "preflight": 0,
            "finding_guard": 0,
            "report_sha256": digest,
        },
    )
    record = authorship.payload(signed)
    assert record is not None
    return record
