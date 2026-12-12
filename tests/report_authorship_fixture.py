"""Native report-author fixtures shared by publication and refusal controls."""

import json
from contextlib import nullcontext
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from unittest.mock import patch

from tests.claude_model_fixture import write_cache
from tools import implementation_authorship as authorship


def author(
    directory: Path,
    role: str,
    *,
    contract: str | None = None,
    current_calibration: bool = True,
) -> dict[str, Any]:
    cache = write_cache(
        directory / "author-catalogue.json",
        current_calibration=current_calibration,
    )
    resolution = authorship.resolve_route(
        role, "claude-code", catalogue=cache, contract=contract
    )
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
    scope = (
        patch.object(authorship.routes, "read_runtime_contract", return_value=contract)
        if contract is not None
        else nullcontext()
    )
    with scope:
        return authorship.record_author(role, resolution, native)


def signed_authorship(
    text: str,
    directory: Path,
    head: str = "a" * 40,
    *,
    contract: str | None = None,
    current_calibration: bool = True,
) -> dict[str, Any]:
    draft = authorship.embed(
        text,
        {
            "schema": authorship.SCHEMA,
            "drafter": author(
                directory,
                "drafter",
                contract=contract,
                current_calibration=current_calibration,
            ),
        },
    )
    signer = author(
        directory,
        "signer",
        contract=contract,
        current_calibration=current_calibration,
    )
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
