"""Report routes refuse Claude evidence too close to expiry."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import UTC, datetime
from pathlib import Path

from tests.claude_model_fixture import cache, evidence
from tools import claude_models, implementation_authorship


RESOLVED_AT = datetime(2026, 1, 1, tzinfo=UTC).timestamp() * 1000
SINGLE_REPORT = """# Implementation Report — fixture

**Source:** `docs/impl-guides/guide.md`, `none`

## Summary
- **Source guide:** `docs/impl-guides/guide.md`
- **Previous verification-chain head:** `none`
- **Attempted card subset:** `docs/impl-guides/guide.md#IMPL-1`

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/guide.md#IMPL-1` | implemented | named test exit 0 |

## Deviations
none

## Warnings
none

## Handoff
- Source: `docs/impl-guides/guide.md`
- Scope: `docs/impl-guides/guide.md#IMPL-1`
- State: implemented
- Evidence: measured
- Next: verify
"""


def cache_evidence(seconds: int) -> dict[str, object]:
    proof = evidence(now=RESOLVED_AT)
    proof["payload"]["staleAt"] = RESOLVED_AT + seconds * 1000
    proof["sha256"] = hashlib.sha256(
        json.dumps(proof["payload"], sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    return proof


def probe_evidence() -> dict[str, object]:
    probes = [
        {
            "model": model,
            "recorded_model": model,
            "effort": "high",
            "recorded_effort": "high",
            "observed_at": RESOLVED_AT - offset,
            "accepted": True,
            "output": f"agent recorded {model} effort=high",
        }
        for model, offset in (
            ("claude-haiku-5-5", 5_000),
            ("claude-sonnet-5-5", 2_000),
        )
    ]
    payload = {"candidates": [probe["model"] for probe in probes], "probes": probes}
    return {
        "schema": claude_models.SCHEMA,
        "kind": "probes",
        "source": "fixture-probes.jsonl",
        "resolved_at": RESOLVED_AT,
        "payload": payload,
        "sha256": hashlib.sha256(
            json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest(),
    }


def write_codex_catalogue(path: Path) -> Path:
    efforts = ["low", "medium", "high", "xhigh", "max", "ultra"]
    models = (
        "gpt-6.3-astra",
        "gpt-6.1-terra",
        "gpt-6.2-sol",
        "gpt-6-astra",
        "gpt-6.1-sol",
        "gpt-6-sol",
        "gpt-6-luna",
        "gpt-5.6-sol",
        "gpt-5.6-terra",
        "gpt-5.6-luna",
        "gpt-5.5",
        "gpt-5.4-mini",
        "gpt-5.3-codex-spark",
    )
    catalogue = {
        "status": "ready",
        "version": "codex-cli 0.159.2",
        "catalogue": {
            "data": [
                {
                    "model": model,
                    "supportedReasoningEfforts": [
                        {"reasoningEffort": effort} for effort in efforts
                    ],
                }
                for model in models
            ],
            "nextCursor": None,
        },
    }
    path.write_text(json.dumps(catalogue), encoding="utf-8")
    return path


class ReportRouteLaunchMarginTests(unittest.TestCase):
    def test_validity_uses_cache_expiry_and_earliest_probe_expiry(self):
        self.assertEqual(
            claude_models.validity(cache_evidence(3_600)),
            ("2026-01-01T01:00:00Z", 3_600),
        )
        self.assertEqual(
            claude_models.validity(probe_evidence()),
            ("2026-01-01T00:59:55Z", 3_595),
        )

    def test_launch_margin_admits_600_seconds_and_refuses_599(self):
        self.assertIsNone(claude_models.require_launch_margin(cache_evidence(600)))
        with self.assertRaises(claude_models.ModelRefusal) as refused:
            claude_models.require_launch_margin(cache_evidence(599))
        self.assertEqual(
            str(refused.exception),
            "CLAUDE_CATALOGUE_EXPIRING: model evidence is stale at "
            "2026-01-01T00:09:59Z, 599 s after resolution, under the 600 s launch "
            "margin; run `python3 <resolved-toolkit>/tools/claude_models.py refresh`, "
            "then resolve again",
        )

    def test_report_route_subprocess_refuses_short_window_and_records_long_window(self):
        with tempfile.TemporaryDirectory() as directory:
            catalogue = Path(directory) / "catalogue.json"
            for seconds in (184, 3_000):
                with self.subTest(seconds=seconds):
                    now = time.time() * 1000
                    payload = cache(now=now)
                    payload["staleAt"] = now + seconds * 1000
                    catalogue.write_text(json.dumps(payload), encoding="utf-8")
                    result = subprocess.run(
                        [
                            sys.executable,
                            "tools/round_close.py",
                            "report-route",
                            "--role",
                            "signer",
                            "--runtime",
                            "claude-code",
                            "--catalogue",
                            str(catalogue),
                        ],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    if seconds == 184:
                        self.assertEqual(result.returncode, 1)
                        self.assertEqual(result.stdout, "")
                        self.assertIn("CLAUDE_CATALOGUE_EXPIRING", result.stderr)
                    else:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        record = json.loads(result.stdout)
                        self.assertIn("model_evidence_stale_at", record)
                        self.assertIn("model_evidence_seconds_left", record)

    def test_codex_route_has_no_claude_evidence_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            catalogue = write_codex_catalogue(Path(directory) / "codex.json")
            route = implementation_authorship.resolve_route(
                "signer", "codex", catalogue=catalogue
            )
        self.assertNotIn("model_evidence_stale_at", route)
        self.assertNotIn("model_evidence_seconds_left", route)

    def test_single_author_claude_route_records_validity_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            catalogue = Path(directory) / "catalogue.json"
            catalogue.write_text(json.dumps(cache()), encoding="utf-8")
            route = implementation_authorship.resolve_route(
                "signer",
                "claude-code",
                catalogue=catalogue,
                report=SINGLE_REPORT,
            )
        self.assertRegex(
            route["model_evidence_stale_at"],
            r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z",
        )
        self.assertGreaterEqual(route["model_evidence_seconds_left"], 600)
