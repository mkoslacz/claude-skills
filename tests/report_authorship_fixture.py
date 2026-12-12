"""Native report-author fixtures shared by publication and refusal controls."""

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from tests.claude_model_fixture import write_cache
from tools import implementation_authorship as authorship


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
