"""An interrupted native writer wave, through `resume` to terminal.

`docs/audits/operator-findings-20261222-2111-native-writer-resume.md#OP-03`: two
native writers of one wave, both work uncommitted, one cut at a tool call.
`close-round` refuses the cut launch, `wave_driver.py resume` relaunches the cut
writer under the reserved dispatch, and the chain closes on both Workflow
directories with the wave's one cost row, in both layouts.
"""

from __future__ import annotations

import json
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tools import inner_redispatch, wave_driver

PACKAGE = (
    base.FixtureCard("IMPL-1", "OP-01", 1, "src/a.py"),
    base.FixtureCard("IMPL-2", "OP-02", 1, "src/b.py"),
)
CARDS = tuple(card.card for card in PACKAGE)


class InterruptedWriterChainCell(base.DeliveryFlowFixture):
    package_cards = PACKAGE

    def cost_rows(self) -> list[tuple[str, ...]]:
        return inner_redispatch._rows((self.root / self.ledger).read_text())

    def returned(self, agent: dict[str, Any], directory: Path, **change: Any) -> None:
        """The writer's completed transcript, its work left uncommitted."""

        target = Path(agent["worktree"]) / agent["files"][0]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(f"VALUE = {agent['name']!r}\n", encoding="utf-8")
        identity = change.get("identity", "writer-1")
        self._workflow_transcript(
            change.get("prompt", agent["prompt"]),
            directory,
            identity,
            assistant_text=f"{agent['cards'][0]}: OK\nTerminal state: complete",
            model=agent["model"],
            effort=agent["effort"],
        )
        # The collection reads the writer's terminal evidence off its last row.
        transcript = directory / f"agent-{identity}.jsonl"
        rows = [json.loads(line) for line in transcript.read_text().splitlines()]
        rows[-1]["agentId"] = f"{agent['name'].lower().replace(' ', '-')}/writer"
        rows[-1]["timestamp"] = datetime.now(UTC).isoformat()
        transcript.write_text("".join(json.dumps(row) + "\n" for row in rows))

    def cut(self, agent: dict[str, Any], directory: Path) -> None:
        """A half-finished edit and a transcript that stops at a tool call."""

        (Path(agent["worktree"]) / agent["files"][0]).write_text(
            "VALUE = \n", encoding="utf-8"
        )
        task = "[Workflow harness — computed task] Fixture preamble.\n" + "\n".join(
            "  " + line for line in agent["prompt"].splitlines()
        )
        rows = (
            {"type": "user", "message": {"content": task}},
            {
                "type": "assistant",
                "timestamp": datetime.now(UTC).isoformat(),
                "model": agent["model"],
                "effort": agent["effort"],
                "message": {
                    "model": agent["model"],
                    "stop_reason": "tool_use",
                    "content": [
                        {"type": "tool_use", "id": "x", "name": "Bash", "input": {}}
                    ],
                },
            },
        )
        transcript = directory / "agent-writer-2.jsonl"
        transcript.write_text("".join(json.dumps(row) + "\n" for row in rows))
        transcript.with_suffix(".meta.json").write_text("{}")

    def exercise_interrupted_writer(self, path: str) -> None:
        run_id = f"{path}-run-1"
        home = self.directory / "claude-home"
        first = home / "projects/p/s/subagents/workflows/wf_1"
        second = first.with_name("wf_2")
        first.parent.mkdir(parents=True)
        self.prepare(path, run_id)
        launch = json.loads((self.records / run_id / "launch-input.json").read_text())
        one, two = launch["agents"]
        reserved = self.cost_rows()
        self.assertEqual(1, len(reserved))
        self.returned(one, first)
        self.cut(two, first)

        refused = self.close_round(
            path,
            run_id,
            1,
            final=True,
            retain=True,
            extra=("--workflow-dir", str(first)),
            expected_status="failed",
        )
        self.assertEqual("retain", refused["failed_step"])
        detail = refused["steps"][0]["detail"]
        self.assertEqual(
            "Next: " + wave_driver._driver("resume", run_id),
            detail[detail.index("Next: ") :],
        )
        self.assertEqual(reserved, self.cost_rows())

        environment = {**os.environ, "CLAUDE_CONFIG_DIR": str(home)}
        environment.pop("CLAUDE_CODE_EFFORT_LEVEL", None)
        resumed = self.step(
            path,
            "resume-writers",
            "wave_driver.py",
            "resume",
            run_id,
            "--root",
            str(self.root),
            "--records-root",
            str(self.records),
            "--claude-catalogue",
            str(self.claude_catalogue),
            environment=environment,
        )
        self.assertEqual(["Agent 2"], resumed["relaunched"])
        self.assertEqual(reserved, self.cost_rows())
        script = Path(resumed["launch_script"]).read_text(encoding="utf-8")
        start = script.index("const AGENTS = ") + len("const AGENTS = ")
        (entry,), _end = json.JSONDecoder().raw_decode(script, start)
        # The restarted agent's task is the script's own prompt, restart line included.
        self.assertEqual(f"{two['prompt']}\n{wave_driver.RESUME_LINE}", entry["prompt"])
        self.returned(two, second, prompt=entry["prompt"], identity="writer-2-restart")

        collection = self.records / run_id / "collect.json"
        closed = self.close_round(
            path,
            run_id,
            1,
            final=True,
            retain=True,
            extra=("--workflow-dir", str(first), "--workflow-dir", str(second)),
        )
        self.assertEqual("ok", closed["status"])
        self.assertEqual(reserved, self.cost_rows())
        self.retain_final_writer_captures(run_id)

        implementation = self.stub_implementation_report(
            path,
            (run_id,),
            cards=CARDS,
            wave_status="wave 1: 0 (marker present, log 13B)",
        )
        verified = self.launch_verify(
            path, implementation, collections=(collection,), cards=CARDS, wave=1
        )
        self.assertEqual("ok", verified["status"])
        verification = self._verification_report(
            implementation,
            card_outcomes=dict.fromkeys(CARDS, "verified"),
            log_path=path,
        )
        observed = self.observe_verify(path)
        self.commit_observation(observed)
        self.assertEqual("verify clean", self.resume(path, verification)["phase"])
        collections = (
            collection,
            self.records / f"verify-{path}" / "collect-final.json",
        )
        launched = self.launch_outcome(
            path, verification, collections=collections, include_ledger=False
        )
        self.assertEqual("ok", launched["status"])
        # `finish_closing_outcome` asserts `cycle_complete` and reaches terminal.
        self.finish_closing_outcome(path, verification, collections, observed)
        records = base._step_records(self.class_step_log) + base._step_records(
            self.test_step_log
        )
        self.assertEqual(
            list(chain.THROUGH_TERMINAL), chain.logged_chain_steps(records)
        )


class LegacyInterruptedWriterChainTests(InterruptedWriterChainCell):
    artifact_root = base.LEGACY_ROOT

    def test_interrupted_writer(self) -> None:
        self.exercise_interrupted_writer("legacy_interrupted_writer")


class NewInterruptedWriterChainTests(InterruptedWriterChainCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_interrupted_writer(self) -> None:
        self.exercise_interrupted_writer("new_interrupted_writer")


if __name__ == "__main__":
    import unittest

    unittest.main()
