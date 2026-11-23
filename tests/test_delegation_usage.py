"""Usage reader tests over small synthetic Workflow records."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

from tools.delegation_usage import codex_usage, read_agent, read_workflows


class DelegationUsageTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.workflows = self.root / "workflows"

    def _line(
        self,
        kind: str,
        timestamp: str,
        *,
        message_id: str | None = None,
        usage: dict[str, int] | None = None,
        stop_reason: str | None = None,
    ) -> dict[str, Any]:
        message: dict[str, Any] = {"role": kind}
        if message_id is not None:
            message["id"] = message_id
        if usage is not None:
            message["usage"] = usage
        if stop_reason is not None:
            message["stop_reason"] = stop_reason
        return {"type": kind, "timestamp": timestamp, "message": message}

    def _write_transcript(self, path: Path, rows: list[dict[str, Any]]) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8"
        )
        return path

    def _write_agent(
        self,
        workflow: str,
        name: str,
        description: str,
        *,
        model: str = "claude-sonnet-5-5",
        output_tokens: int = 0,
        timestamp: str = "2026-11-22T17:00:00Z",
    ) -> Path:
        transcript = self.workflows / workflow / f"agent-{name}.jsonl"
        self._write_transcript(
            transcript,
            [
                self._line(
                    "assistant",
                    timestamp,
                    message_id=f"message-{name}",
                    usage={"output_tokens": output_tokens},
                )
            ],
        )
        transcript.with_suffix(".meta.json").write_text(
            json.dumps({"description": description, "model": model}),
            encoding="utf-8",
        )
        return transcript

    def test_distinct_assistant_ids_sum_usage_and_started_is_first_timestamp(
        self,
    ) -> None:
        transcript = self._write_transcript(
            self.root / "agent.jsonl",
            [
                self._line(
                    "user",
                    "2026-11-22T17:00:00Z",
                    usage={"output_tokens": 500},
                ),
                self._line(
                    "assistant",
                    "2026-11-22T17:00:01Z",
                    message_id="first",
                    usage={
                        "input_tokens": 2,
                        "cache_creation_input_tokens": 3,
                        "cache_read_input_tokens": 5,
                        "output_tokens": 7,
                    },
                ),
                self._line(
                    "assistant",
                    "2026-11-22T17:00:02Z",
                    message_id="second",
                    usage={
                        "input_tokens": 11,
                        "cache_creation_input_tokens": 13,
                        "cache_read_input_tokens": 17,
                        "output_tokens": 19,
                    },
                    stop_reason="usage_limit_reached",
                ),
            ],
        )

        self.assertEqual(
            read_agent(transcript),
            {
                "messages": 2,
                "started": "2026-11-22T17:00:00Z",
                "usage": {
                    "input_tokens": 13,
                    "cache_creation_input_tokens": 16,
                    "cache_read_input_tokens": 22,
                    "output_tokens": 26,
                },
            },
        )

    def test_repeated_message_id_uses_only_its_first_line(self) -> None:
        transcript = self._write_transcript(
            self.root / "repeated.jsonl",
            [
                self._line(
                    "assistant",
                    "2026-11-22T17:00:00Z",
                    message_id="same",
                    usage={"input_tokens": 1, "output_tokens": 2},
                ),
                self._line(
                    "assistant",
                    "2026-11-22T17:00:01Z",
                    message_id="same",
                    usage={"input_tokens": 10, "output_tokens": 20},
                ),
                self._line(
                    "assistant",
                    "2026-11-22T17:00:02Z",
                    message_id="same",
                    usage={"input_tokens": 100, "output_tokens": 200},
                ),
            ],
        )

        self.assertEqual(
            read_agent(transcript),
            {
                "messages": 1,
                "started": "2026-11-22T17:00:00Z",
                "usage": {
                    "input_tokens": 1,
                    "cache_creation_input_tokens": 0,
                    "cache_read_input_tokens": 0,
                    "output_tokens": 2,
                },
            },
        )

    def test_usage_limit_transcript_keeps_messages_seen_so_far(self) -> None:
        transcript = self._write_transcript(
            self.root / "limited.jsonl",
            [
                self._line(
                    "assistant",
                    "2026-11-22T17:00:00Z",
                    message_id="before-limit",
                    usage={"output_tokens": 9},
                    stop_reason="usage_limit_reached",
                )
            ],
        )

        self.assertEqual(read_agent(transcript)["messages"], 1)
        self.assertEqual(read_agent(transcript)["usage"]["output_tokens"], 9)

    def test_two_transcripts_in_one_workflow_remain_two_agents(self) -> None:
        self._write_agent("wf_shared", "one", "impl:A:standard:codex-gpt-6-luna-max")
        self._write_agent("wf_shared", "two", "integrator:A:standard")

        rows = read_workflows(self.workflows)

        self.assertEqual(
            [(row["workflow"], row["agent"], row["messages"]) for row in rows],
            [
                ("wf_shared", "agent-one", 1),
                ("wf_shared", "agent-two", 1),
            ],
        )

    def test_user_usage_and_assistant_without_id_add_nothing(self) -> None:
        transcript = self._write_transcript(
            self.root / "excluded.jsonl",
            [
                self._line(
                    "user",
                    "2026-11-22T17:00:00Z",
                    message_id="user-id",
                    usage={"input_tokens": 100, "output_tokens": 200},
                ),
                self._line(
                    "assistant",
                    "2026-11-22T17:00:01Z",
                    usage={"input_tokens": 10, "output_tokens": 20},
                ),
            ],
        )

        self.assertEqual(
            read_agent(transcript),
            {
                "messages": 0,
                "started": "2026-11-22T17:00:00Z",
                "usage": {
                    "input_tokens": 0,
                    "cache_creation_input_tokens": 0,
                    "cache_read_input_tokens": 0,
                    "output_tokens": 0,
                },
            },
        )

    def test_role_prefixes_and_unknown_description(self) -> None:
        descriptions = {
            "launcher": "impl:A:standard:codex-gpt-6-luna-max",
            "integrator": "integrator:A:standard",
            "fix": "fix:A:standard",
            "writer": "Agent 3 — Workstream C: delegation usage reader",
            "other": "unrecognized description",
        }
        for name, description in descriptions.items():
            self._write_agent("wf_roles", name, description, model="sonnet")

        rows = read_workflows(self.workflows)

        self.assertEqual(
            {
                row["agent"].removeprefix("agent-"): (row["role"], row["model"])
                for row in rows
            },
            {
                "launcher": ("launcher", "sonnet"),
                "integrator": ("integrator", "sonnet"),
                "fix": ("fix", "sonnet"),
                "writer": ("writer", "sonnet"),
                "other": ("other", "sonnet"),
            },
        )

    def test_codex_usage_reads_receipt_and_omits_unavailable(self) -> None:
        run_dir = self.root / "run"
        run_dir.mkdir()
        usage = {
            "input_tokens": 12,
            "cached_input_tokens": 10,
            "cache_write_input_tokens": 1,
            "output_tokens": 4,
            "reasoning_output_tokens": 3,
        }
        (run_dir / "codex-A.out").write_text(
            "WRAPPER-EXIT=0\n"
            + "CODEX-USAGE="
            + json.dumps({"type": "turn.completed", "usage": usage})
            + "\n",
            encoding="utf-8",
        )
        (run_dir / "codex-B.out").write_text(
            "CODEX-USAGE=unavailable\n", encoding="utf-8"
        )

        self.assertEqual(codex_usage(run_dir), {"codex-A": usage})

    def test_cli_subprocess_prints_role_medians_and_codex_usage(self) -> None:
        launcher = "impl:A:standard:codex-gpt-6-luna-max"
        self._write_agent(
            "wf_cli",
            "launcher-one",
            launcher,
            output_tokens=10,
        )
        self._write_agent(
            "wf_cli",
            "launcher-two",
            launcher,
            output_tokens=20,
        )
        self._write_agent(
            "wf_cli", "integrator", "integrator:A:standard", output_tokens=30
        )
        run_dir = self.root / "codex-run"
        run_dir.mkdir()
        codex_record = {
            "input_tokens": 100,
            "cached_input_tokens": 90,
            "output_tokens": 10,
            "reasoning_output_tokens": 8,
        }
        (run_dir / "codex-A.out").write_text(
            "CODEX-USAGE="
            + json.dumps({"type": "turn.completed", "usage": codex_record})
            + "\n",
            encoding="utf-8",
        )
        json_output = self.root / "usage.json"
        repository = Path(__file__).resolve().parents[1]
        completed = subprocess.run(
            [
                sys.executable,
                str(repository / "tools" / "delegation_usage.py"),
                str(self.workflows),
                "--run-dir",
                str(run_dir),
                "--json",
                str(json_output),
            ],
            cwd=repository,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(completed.returncode, 0)
        report = json.loads(completed.stdout)
        self.assertEqual(
            report["roles"]["launcher"],
            {
                "agents": 2,
                "totals": {
                    "input_tokens": 0,
                    "cache_creation_input_tokens": 0,
                    "cache_read_input_tokens": 0,
                    "output_tokens": 30,
                },
                "medians": {
                    "input_tokens": 0,
                    "cache_creation_input_tokens": 0,
                    "cache_read_input_tokens": 0,
                    "output_tokens": 15,
                },
            },
        )
        self.assertEqual(report["roles"]["integrator"]["medians"]["output_tokens"], 30)
        self.assertEqual(len(report["agents"]), 3)
        self.assertEqual(
            report["codex_runs"], {str(run_dir): {"codex-A": codex_record}}
        )
        self.assertEqual(json.loads(json_output.read_text(encoding="utf-8")), report)

    def test_cli_filters_by_role_model_and_start_time(self) -> None:
        self._write_agent(
            "wf_filter",
            "alias",
            "integrator:A:standard",
            model="sonnet",
            output_tokens=999,
        )
        self._write_agent(
            "wf_filter",
            "canonical",
            "integrator:B:standard",
            model="claude-sonnet-5-5",
            output_tokens=25,
        )
        self._write_agent(
            "wf_filter",
            "later",
            "integrator:C:standard",
            model="claude-sonnet-5-5",
            output_tokens=50,
            timestamp="2026-11-23T00:00:00Z",
        )
        repository = Path(__file__).resolve().parents[1]
        completed = subprocess.run(
            [
                sys.executable,
                str(repository / "tools" / "delegation_usage.py"),
                str(self.workflows),
                "--role",
                "integrator",
                "--model",
                "claude-sonnet-5-5",
                "--started-before",
                "2026-11-23T00:00:00Z",
            ],
            cwd=repository,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(completed.returncode, 0)
        report = json.loads(completed.stdout)
        self.assertEqual(len(report["agents"]), 1)
        self.assertEqual(report["agents"][0]["model"], "claude-sonnet-5-5")
        self.assertEqual(report["roles"]["integrator"]["medians"]["output_tokens"], 25)


if __name__ == "__main__":
    unittest.main()
