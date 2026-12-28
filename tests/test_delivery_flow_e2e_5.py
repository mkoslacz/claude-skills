"""A consumer's re-plan whose last waves hold only record-only cards closes finally.

`docs/audits/pragmatic-review-report-v151.md#CR-01`: wave 1 re-cards IMPL-64 and
writes IMPL-67 and IMPL-68; waves 2 and 3 re-card IMPL-65 and IMPL-66, whose
readings already return their target; wave 4 is the template's cardless
integration wave. The final close of wave 3 closes the attempt: wave 1's bytes lift
the no-writer-commit stop, and the readings cover all five cards. The shard reaches
the fixture through the base module by attribute.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from tests import test_delivery_flow_e2e as base

RECORD_ONLY = (
    "#### Context\n\n"
    "**Record-only.** If the reading is at target, record it and change nothing.\n\n"
)
#: Card, wave, file, record-only: the consumer's re-plan, wave by wave.
CONSUMER_CARDS = (
    ("IMPL-64", 1, "src/r64.py", True),
    ("IMPL-67", 1, "src/c67.py", False),
    ("IMPL-68", 1, "src/c68.py", False),
    ("IMPL-65", 2, "src/r65.py", True),
    ("IMPL-66", 3, "src/r66.py", True),
)


class RecordOnlyFinalWaveTests(base.DeliveryFlowFixture):
    package_cards = (base.FixtureCard("IMPL-1", "OP-01", 1, "src/a.py"),)

    def iv_finding(self, head: str) -> dict[str, Any]:
        """A target `IV-01` on IMPL-1, its row carrying its `Class:` clause."""
        return {
            "Findings": {
                "columns": [
                    "ID",
                    "Type",
                    "Severity",
                    "Source",
                    "Location",
                    "Problem",
                    "Recommendation",
                ],
                "rows": [
                    [
                        "IV-01",
                        "Fixture drift",
                        "⚠️ med.",
                        "IMPL-1",
                        "`src/a.py`",
                        "The fixture product file is stale. First found by: review — verifier. "
                        "Class: singular — one "
                        "named fixture file; Reach: pipeline; trigger: fixture "
                        "reading; evidence: fixture",
                        "Refresh the fixture product file.",
                    ]
                ],
            },
            "Expected effects": {
                "columns": ["Finding", "Observable", "Read how", "Value at emission"],
                "rows": [
                    [
                        f"`{head}#IV-01`",
                        "fixture output",
                        "`python3 -c \"print('fixture')\"`",
                        "stale",
                    ]
                ],
            },
        }

    def replan(self, head: str) -> str:
        """Commit the consumer-shaped re-plan, its Source the verification head."""
        guide = head.removesuffix(".md") + "-impl-guide-20261024-0400.md"
        sections = "".join(
            f"""### {card}: {"Record-only re-card of" if record else "Repair"} `{file}`

**Source:** `{head}#IV-01`
**Severity/Priority:** medium
**Wave:** {wave}
**Reasoning tier:** standard

{RECORD_ONLY if record else ""}#### Scope
- Files: `{file}`
- New files: none
- Dependencies: none

#### Reading at guide time

`{head}#IV-01` — From the repository root: `python3 -c "print('{card}')"`

Value at emission: stale

"""
            for card, wave, file, record in CONSUMER_CARDS
        )
        plan = "".join(
            f"### Guide execution wave {wave}"
            + (" (parallel)\n" if wave == 1 else f" (after wave {wave - 1})\n")
            + "".join(
                f"- **Agent {index + 1} — Workstream {chr(65 + index)}: {card}** — "
                f"{card} — files: `{file}` — complexity: S — reasoning: standard\n"
                for index, (card, in_wave, file, _record) in enumerate(CONSUMER_CARDS)
                if in_wave == wave
            )
            + "\n"
            for wave in (1, 2, 3)
        )
        base._write(
            self.root / guide,
            f"""# Implementation guide — consumer-shaped re-plan

**Source:** {base.alias(self.artifact_root, head)}
**Start profile:** default
**Severity filter:** medium
**Goal doc:** `{self.goal}`
**First guide:** `{self.guide}`
**Parent cycle:** `{self.plan}`

{sections}## Execution plan

{plan}### Guide execution wave 4 (sequential) — Integration
- Verify all changes together, integration + e2e tests, resolve conflicts

## Handoff
- Source: `{head}`
- Scope: `{head}#IV-01`
- State: `planned`
- Evidence: `fixture replan`
- Next: `/start-impl {guide}`
""",
        )
        base.git(self.root, "add", "--", guide)
        base.git(self.root, "commit", "--quiet", "--message", "consumer re-plan")
        return guide

    def prepare_wave(
        self, path: str, guide: str, wave: int, run_id: str, feedback: str
    ) -> None:
        """`prepare` as the consumer ran it: budget `planned`, fed by the verification."""
        budget = self.directory / f"{run_id}-execution-budget.json"
        budget.write_text(
            json.dumps(
                {
                    "record": self.ledger,
                    "feedback": feedback,
                    "kind": "planned",
                    "cycle": 0,
                    "dispatch": run_id,
                }
            ),
            encoding="utf-8",
        )
        self.step(
            path,
            "prepare",
            "wave_driver.py",
            "prepare",
            guide,
            str(wave),
            base.git(self.root, "rev-parse", "HEAD"),
            "--root",
            str(self.root),
            "--records-root",
            str(self.records),
            "--run-id",
            run_id,
            "--toolkit",
            str(base.ROOT),
            "--execution-budget",
            str(budget),
            "--claude-catalogue",
            str(self.claude_catalogue),
            "--install-command",
            "none",
            "--json",
            "--verification",
            feedback,
            "--cards",
            ",".join(card for card, in_wave, *_ in CONSUMER_CARDS if in_wave == wave),
        )

    def record_only(self, run_id: str) -> None:
        """Each record-only writer returns complete and changes no byte."""
        launch = json.loads((self.records / run_id / "launch-input.json").read_text())
        for agent in launch["agents"]:
            if not {card for card, *_rest, record in CONSUMER_CARDS if record} & set(
                agent["cards"]
            ):
                continue
            record = Path(agent["record"])
            record.parent.mkdir(parents=True, exist_ok=True)
            record.write_text(
                json.dumps(
                    {
                        "type": "assistant",
                        "agentId": f"{agent['name'].lower().replace(' ', '-')}/writer",
                        "timestamp": datetime.now(UTC).isoformat(),
                        "model": agent["model"],
                        "effort": agent["effort"],
                        "message": {
                            "content": [{"type": "text", "text": "reading at target"}],
                            "stop_reason": "end_turn",
                        },
                    }
                )
                + "\n",
                encoding="utf-8",
            )

    def test_record_only_final_waves_close_the_attempt(self) -> None:
        path = "record_only_final_waves"
        head = base.rooted(self.artifact_root, base.VERIFICATION_REPORT)
        _report, verification, _collections, _observed, _resumed = (
            self.first_chain_round(path, findings=self.iv_finding(head))
        )
        guide = self.replan(head)
        for wave in (1, 2, 3):
            run_id = f"consumer-w{wave}"
            self.prepare_wave(path, guide, wave, run_id, verification)
            if wave == 1:
                self.writer_commits(run_id, cards=("IMPL-67", "IMPL-68"))
            self.record_only(run_id)
            self.assertEqual(
                "ok", self.close_round(path, run_id, wave)["status"], f"wave {wave}"
            )
        final = self.close_round(path, "consumer-w3", 3, final=True)
        readings = json.loads(
            (
                self.records / "consumer-w3" / "close-round" / "required-readings.json"
            ).read_text(encoding="utf-8")
        )
        close = self.records / "consumer-w3" / "close-round"
        words = json.loads((close / "verify-inputs.json").read_text())["launch_verify"]
        self.assertEqual(
            (
                "ok",
                [f"{guide}#{card}" for card, *_rest in CONSUMER_CARDS],
                [
                    str(self.records / f"consumer-w{wave}" / "collect.json")
                    for wave in (1, 2, 3)
                ],
                False,
            ),
            (
                final["status"],
                [row["card"] for row in readings],
                [
                    words[index + 1]
                    for index, word in enumerate(words)
                    if word == "--collection"
                ],
                "--cards" in words,
            ),
        )


class RecordOnlyFinalWaveNewLayoutTests(RecordOnlyFinalWaveTests):
    artifact_root = base.LAYOUT_NEW_ROOT
