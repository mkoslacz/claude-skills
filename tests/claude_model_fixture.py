"""Cache-shaped Claude enumeration fixtures; no host catalogue dependency."""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any


def cache(
    *,
    now: float | None = None,
    extra: dict[str, list[str] | None] | None = None,
    current_calibration: bool = False,
) -> dict[str, Any]:
    when = time.time() * 1000 if now is None else now
    efforts = ["low", "medium", "high", "xhigh", "max"]
    pairs: dict[str, list[str] | None] = {
        "claude-haiku-4-5-20251001": None,
        "claude-haiku-5-5": efforts,
        "claude-sonnet-5": efforts,
        "claude-sonnet-5-5": efforts,
        "claude-opus-5-5": efforts,
        "claude-fable-5-1": efforts,
        **(extra or {}),
    }
    if current_calibration:
        pairs["claude-fable-5-2"] = efforts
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
    *,
    now: float | None = None,
    extra: dict[str, list[str] | None] | None = None,
    current_calibration: bool = False,
) -> dict[str, Any]:
    when = time.time() * 1000 if now is None else now
    payload = cache(
        now=when, extra=extra, current_calibration=current_calibration
    )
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
