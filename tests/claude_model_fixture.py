"""Cache-shaped Claude enumeration fixtures; no host catalogue dependency."""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any


def cache(
    *, now: float | None = None, extra: dict[str, list[str] | None] | None = None
) -> dict[str, Any]:
    when = time.time() * 1000 if now is None else now
    efforts = ["low", "medium", "high", "xhigh", "max"]
    pairs: dict[str, list[str] | None] = {
        "claude-haiku-4-5-20251001": None,
        "claude-haiku-5-5": efforts,
        "claude-sonnet-5": efforts,
        "claude-sonnet-5-5": efforts,
        "claude-sonnet-5-6": efforts,
        "claude-opus-5-5": efforts,
        "claude-opus-5-6": efforts,
        "claude-fable-5-1": efforts,
        "claude-fable-5-2": efforts,
        **(extra or {}),
    }
    return {
        "version": 2,
        "fetchedAt": when - 1000,
        "staleAt": when + 3_600_000,
        "catalog": {
            "config": {
                "models": [
                    {
                        "id": model,
                        "thinking": {"type": "none"}
                        if accepted is None
                        else {
                            "type": "effort",
                            "effort_options": [{"id": e} for e in accepted],
                        },
                    }
                    for model, accepted in pairs.items()
                ]
            }
        },
    }


def evidence(
    *, now: float | None = None, extra: dict[str, list[str] | None] | None = None
) -> dict[str, Any]:
    when = time.time() * 1000 if now is None else now
    payload = cache(now=when, extra=extra)
    return {
        "schema": "claude-model-evidence-v1",
        "kind": "cache",
        "source": "fixture.json",
        "resolved_at": when,
        "payload": payload,
        "sha256": hashlib.sha256(
            json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest(),
    }


def write_cache(path: Path, **kwargs: Any) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(cache(**kwargs)))
    return path


def retained_calibration(case):
    """Use the pre-Pareto contract with its contemporary, smaller catalogue."""
    import subprocess
    import tempfile
    from unittest.mock import patch
    from tools import launch_preconditions

    directory = case.enterContext(tempfile.TemporaryDirectory())
    reference = Path(directory) / "runtime-execution.md"
    reference.write_bytes(
        subprocess.check_output(
            [
                "git",
                "show",
                "5d7fdacc15e930e12f115debb7fcc71e8957b64e:references/runtime-execution.md",
            ],
            cwd=Path(__file__).resolve().parents[1],
        )
    )
    case.enterContext(
        patch.object(launch_preconditions, "RUNTIME_EXECUTION_CONTRACT", reference)
    )
    return reference.read_text()
