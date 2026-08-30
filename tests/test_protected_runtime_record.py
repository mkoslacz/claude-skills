"""Falsifying tests for the protected runtime producer and admission gate."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from typing import Any

from tools.protected_runtime_record import (
    CodexNativeRecordAdapter,
    ClaudeNativeRecordAdapter,
    ProtectedAdmissionError,
    canonical_json,
    preflight_and_launch,
    preflight_launch,
    produce_record,
    validate_record,
)


class ProtectedRuntimeRecordTests(unittest.TestCase):
    HEAD = "a" * 40
    START = "2026-08-30T10:00:00Z"
    WRITER_JOIN = "2026-08-30T09:59:58Z"

    def inventory(self, *, missing: str | None = None) -> dict[str, object]:
        proves = {
            "accepted_model",
            "accepted_effort",
            "no_history_run_id",
            "admitted_writer_owners",
            "writer_terminal_evidence",
        }
        if missing is not None:
            proves.remove(missing)
        return {
            "launch_calls": [
                {
                    "id": "fresh-verifier",
                    "selected": True,
                    "command": ["verifier", "--model", "explicit", "--effort", "high"],
                    "selectors": {"model": "accepted-model", "effort": "high"},
                    "proves": sorted(proves),
                }
            ]
        }

    def state(self, run_id: str) -> dict[str, Any]:
        return {
            "admission_started_at": self.START,
            "expected_base": self.HEAD,
            "execution_owner": "execution:worker",
            "verdict_owner": "verdict:verifier",
            "verifier_resolved_model": "accepted-model",
            "verifier_resolved_effort": "high",
            "no_history_run_id": run_id,
            "writers": [
                {
                    "owner": "writer-a",
                    "final_head": self.HEAD,
                    "workspace_closeout": "clean",
                }
            ],
        }

    def native_file(
        self, runtime: str, directory: Path, *, model: str = "accepted-model"
    ) -> Path:
        path = directory / f"{runtime}.jsonl"
        if runtime == "claude":
            records = [
                {
                    "runId": "run-1",
                    "timestamp": self.START,
                    "message": {"model": model, "effort": "high"},
                },
                {
                    "agentId": "writer-a",
                    "timestamp": self.WRITER_JOIN,
                    "type": "result",
                },
            ]
        else:
            records = [
                {
                    "session_meta": {"id": "run-1"},
                    "timestamp": self.START,
                },
                {
                    "turn_context": {"model": model, "effort": "high"},
                    "timestamp": self.START,
                },
                {
                    "owner": "writer-a",
                    "joined_at": self.WRITER_JOIN,
                    "type": "task_complete",
                },
            ]
        path.write_text(
            "".join(json.dumps(record) + "\n" for record in records), encoding="utf-8"
        )
        return path

    def envelope(self, run_id: str) -> dict[str, str]:
        return {
            "resolved_model": "accepted-model",
            "resolved_effort": "high",
            "expected_base": self.HEAD,
            "no_history_run_id": run_id,
            "execution_owner": "execution:worker",
            "verdict_owner": "verdict:verifier",
        }

    def test_capable_fake_launch_is_admitted_once_before_launch(self) -> None:
        launches: list[object] = []
        result = preflight_and_launch(
            self.inventory(), lambda route: launches.append(route) or "launched"
        )
        self.assertEqual(result["status"], "ready")
        self.assertEqual(len(launches), 1)

    def test_missing_coordinate_blocks_without_launch(self) -> None:
        launches: list[object] = []
        result = preflight_and_launch(
            self.inventory(missing="accepted_effort"),
            lambda route: launches.append(route),
        )
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(launches, [])
        handoff = result["handoff"]
        self.assertEqual(handoff["schema"], "pre-admission-blocked-v1")
        self.assertEqual(handoff["missing_admission_coordinate"], "accepted_effort")
        self.assertEqual(
            handoff["receipt_producing_launch_call"],
            "verifier --model explicit --effort high",
        )

    def test_defaults_and_unselected_calls_do_not_prove_capability(self) -> None:
        inventory = self.inventory()
        call = inventory["launch_calls"][0]  # type: ignore[index]
        assert isinstance(call, dict)
        call["selected"] = False
        call["default_model"] = "accepted-model"
        result = preflight_launch(inventory)
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["handoff"]["launch_performed"], False)

    def test_native_adapters_round_trip_canonical_record(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for runtime, adapter in (
                ("claude", ClaudeNativeRecordAdapter()),
                ("codex", CodexNativeRecordAdapter()),
            ):
                with self.subTest(runtime=runtime):
                    native_path = self.native_file(runtime, root)
                    native = adapter.read(native_path)
                    record = json.loads(
                        produce_record(runtime, native_path, self.state("run-1"))
                    )
                    self.assertEqual(
                        validate_record(
                            record,
                            admitted_head=self.HEAD,
                            full_envelope=self.envelope("run-1"),
                        ),
                        [],
                    )
                    self.assertEqual(native["accepted_model"], "accepted-model")
                    self.assertEqual(
                        canonical_json(record) + "\n",
                        produce_record(runtime, native_path, self.state("run-1")),
                    )

    def test_native_changes_and_caller_receipts_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = self.native_file("claude", root)
            state = self.state("run-1")
            with self.assertRaises(ProtectedAdmissionError):
                produce_record("claude", path, {**state, "direct_launch_receipt": {}})
            for mutation in ("accepted-model", "prior-model"):
                changed = self.native_file("claude", root, model=mutation)
                if mutation == "accepted-model":
                    continue
                with self.assertRaises(ProtectedAdmissionError):
                    produce_record("claude", changed, state)

            path = self.native_file("claude", root)
            record = json.loads(produce_record("claude", path, state))
            for key, value in (
                ("verifier_resolved_model", "prior-model"),
                ("verifier_resolved_effort", "low"),
                ("admission_started_at", "2026-08-30T10:01:00Z"),
            ):
                mutated = dict(record)
                mutated[key] = value
                self.assertTrue(
                    validate_record(
                        mutated,
                        admitted_head=self.HEAD,
                        full_envelope=self.envelope("run-1"),
                    ),
                    key,
                )

            nested = record["direct_launch_receipt"]
            assert isinstance(nested, dict)
            nested["no_history_run_id"] = "old-run"
            self.assertTrue(
                validate_record(
                    record,
                    admitted_head=self.HEAD,
                    full_envelope=self.envelope("run-1"),
                )
            )
            rows = record["admitted_writer_rows"]
            assert isinstance(rows, list) and isinstance(rows[0], dict)
            for key, value in (
                ("owner", "writer-other"),
                ("terminal_state", "live"),
                ("final_head", "b" * 40),
                ("joined_at", self.START),
            ):
                mutated = json.loads(produce_record("claude", path, state))
                assert isinstance(mutated["admitted_writer_rows"], list)
                mutated["admitted_writer_rows"][0][key] = value
                self.assertTrue(
                    validate_record(
                        mutated,
                        admitted_head=self.HEAD,
                        full_envelope=self.envelope("run-1"),
                    ),
                    key,
                )
            extra = json.loads(produce_record("claude", path, state))
            extra["unexpected"] = True
            self.assertTrue(
                validate_record(
                    extra,
                    admitted_head=self.HEAD,
                    full_envelope=self.envelope("run-1"),
                )
            )


if __name__ == "__main__":
    unittest.main()
