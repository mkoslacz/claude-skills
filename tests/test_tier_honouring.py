"""Contract for `tools/tier_honouring.py`, the assigned-versus-launched reading.

Every assertion below drives one comparison: the tier a plan assigned an agent,
against the model and the effort that agent's own launch record carries.

The failure this reading exists for is a *non-measurement*: twenty-three agents
launched at one literal against a plan naming three distinct tiers, with every
half of the comparison already written down and nothing reading them together.
So the assertions that matter most here are the ones proving the tool cannot
report agreement it has not established -- a records directory with no declared
resolution, a record carrying a model and no effort, a record whose cards no
agent owns, and a declaration written *after* the launch it claims to have
resolved are each a refusal rather than a green row.

Every model and effort literal in this module is synthetic (``model-a``,
``effort-1``).  That is not decoration: the tool must never know which pair
belongs to which tier, and a fixture written in real coordinates would let an
implementation that quietly grew a table keep passing.  The one exception is
``FamilyMinimumTests``, whose subject is the canonical Claude identifier grammar
itself; it maps no tier to any of its identifiers.
"""

from __future__ import annotations

import ast
import hashlib
import io
import json
import os
import re
import shlex
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import tier_honouring as TIER  # noqa: E402
from tools import launch_preconditions as launch  # noqa: E402
from tools.protected_runtime_record import native_runtimes  # noqa: E402
from tests.claude_model_fixture import evidence as model_evidence  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "tools" / "tier_honouring.py"

#: Model families a tier could be mapped to.  None may appear in the module:
#: the mapping is enumerated at run time and lives in
#: `references/runtime-execution.md`.
VENDOR_MODEL_TOKENS = (
    "opus",
    "sonnet",
    "haiku",
    "gpt",
    "gemini",
    "llama",
    "mistral",
    "grok",
)

#: Effort points outside the plan's tier vocabulary.  `high` is deliberately
#: absent from this list: it is a word a *plan* writes and the module has to
#: read plans.  What it must not carry is a value it could only have got from
#: an effort scale.
EFFORT_VALUES_OUTSIDE_THE_TIER_VOCABULARY = (
    "xhigh",
    "xlow",
    "verylow",
    "medium",
    "minimal",
    "low",
)


def guide_text(agents: str, *, start_profile: str = "default") -> str:
    """One guide carrying only what the plan reader consumes."""

    return (
        "# Implementation guide — fixture\n\n"
        f"**Start profile:** {start_profile}\n\n"
        "## Execution plan\n\n"
        f"{agents}\n"
        "## Notes\n\nnothing else is read.\n"
    )


def wave(number: int, *lines: str) -> str:
    return f"### Guide execution wave {number} (parallel)\n" + "".join(
        f"{line}\n" for line in lines
    )


def agent_line(
    name: str,
    cards: str,
    tier: str,
    *,
    files: str = "`src/*`",
    complexity: str = "M",
    extra: str = "",
) -> str:
    cards_cell = f" — {cards}" if cards else ""
    return (
        f"- **{name} — Workstream X: fixture**{cards_cell} — files: {files} — "
        f"complexity: {complexity} — reasoning: {tier}{extra}"
    )


def native_records(
    *, model: str | None, effort: str | None, issued_at: str = "2026-09-04T10:00:00Z"
) -> list[dict[str, Any]]:
    """A reduction of the transcript shape the launch adapter already reads."""

    message: dict[str, Any] = {
        "id": "msg_fixture",
        "role": "assistant",
        "type": "message",
        "content": [{"type": "text", "text": "answer"}],
    }
    if model is not None:
        message["model"] = model
    assistant: dict[str, Any] = {
        "parentUuid": None,
        "isSidechain": True,
        "agentId": "fixture",
        "sessionId": "11111111-2222-4333-8444-555555555555",
        "type": "assistant",
        "timestamp": issued_at,
        "message": message,
    }
    if effort is not None:
        assistant["effort"] = effort
    return [
        {
            "parentUuid": None,
            "isSidechain": True,
            "agentId": "fixture",
            "type": "user",
            "timestamp": "2026-09-04T09:59:00Z",
            "message": {"role": "user", "content": "brief"},
        },
        assistant,
    ]


#: The orchestrating session an executor act names; the launcher stage records it.
DELEGATED_SESSION = "11111111-2222-4333-8444-555555555555"


def delegated_round(
    root: Path, records: Path, *, stages: list[dict[str, Any]] | None = None
) -> Path:
    """One agent launched as a top-level Codex thread under an approved executor act.

    Writes the decision register, the declaration and its launch calls, and the
    executor's own record, which names no session; returns the guide. No
    launcher record is written.
    """

    from tools.delegated_routing import executor_choice_proof

    guide = root / "guide.md"
    guide.write_text(
        guide_text(wave(1, agent_line("Agent 1", "IMPL-1", "standard"))),
        encoding="utf-8",
    )
    register = root / "docs" / "cycle-state" / "decisions.md"
    register.parent.mkdir(parents=True)
    register.write_text(
        "| Decision | Cycle invocation | Execution runtime | Delegation scope "
        "| Reason | Operator | Status |\n|---|---|---|---|---|---|---|\n"
        f"| E-01 | claude-code:{DELEGATED_SESSION} | codex | economy+standard "
        "| Operator selects executor | Mateusz | approved |\n",
        encoding="utf-8",
    )
    spec_path = root / "codex-A.launch.json"
    launcher_brief = root / "codex-A.launcher.md"
    launch_command = shlex.join(
        [
            sys.executable,
            str(Path(__file__).resolve().parents[1] / "tools/workflow_codex.py"),
            "launch",
            "--spec",
            str(spec_path.resolve()),
        ]
    )
    launcher_brief.write_text(launch_command + "\n", encoding="utf-8")
    call = {
        "agent": "Agent 1",
        "record": str(records / "executor.jsonl"),
        "runtime": "codex",
        "orchestrator_runtime": "claude",
        "executor_choice": "docs/cycle-state/decisions.md#E-01",
        "cycle_invocation": f"claude-code:{DELEGATED_SESSION}",
        "workflow_executor": str(spec_path),
        "workflow_stages": [
            {
                "role": "launcher",
                "prompt": "launch stage",
                "brief": str(launcher_brief),
            }
        ],
    }
    (records / TIER.LAUNCH_CALLS_FILENAME).write_text(json.dumps([call]))
    entry: dict[str, Any] = {
        "agent": "Agent 1",
        "record": "executor.jsonl",
        "runtime": "codex",
        "assigned_tier": "standard",
        "start_profile": "default",
        "declared_model": "model-a",
        "declared_effort": "effort-1",
        "executor_choice": executor_choice_proof(
            guide=guide, tier="standard", call=call
        ),
    }
    if stages is not None:
        entry["workflow_stages"] = stages
        # The pipeline run whose saved stage returns show which stages ran.
        run = root / "codex-A.launch.json"
        run.write_text(json.dumps({"prefix": str(root / "codex-A")}))
        entry["workflow_executor"] = str(run)
    (records / TIER.RESOLUTION_FILENAME).write_text(
        json.dumps(
            {
                "schema": TIER.RESOLUTION_SCHEMA,
                "guide": "guide.md",
                "declared_at": "2026-09-04T09:00:00Z",
                "agents": [entry],
            }
        )
    )
    (records / "executor.jsonl").write_text(
        "".join(
            json.dumps(row) + "\n"
            for row in (
                {
                    "type": "session_meta",
                    "timestamp": "2026-09-04T10:00:00Z",
                    "payload": {"id": "thread-executor"},
                },
                {
                    "type": "turn_context",
                    "timestamp": "2026-09-04T10:00:00Z",
                    "payload": {"model": "model-a", "effort": "effort-1"},
                },
            )
        )
    )
    return guide


def write_launcher(
    records: Path,
    session: str,
    *,
    model: str | None = "model-a",
    effort: str | None = "effort-1",
    returned: str = "answer",
    started: bool = True,
    launch_command: str | None = None,
) -> Path:
    """The launcher stage's own Workflow record, kept beside the executor's."""

    path = records / "executor.launcher.jsonl"
    rows = native_records(model=model, effort=effort)
    for row in rows:
        row["sessionId"] = session
    final = rows[-1]
    if started:
        call = json.loads((records / TIER.LAUNCH_CALLS_FILENAME).read_text())[0]
        command = (
            launch_command
            or Path(call["workflow_stages"][0]["brief"]).read_text().strip()
        )
        tool_id = "launch-wrapper"
        rows[-1] = {
            **final,
            "message": {
                **final["message"],
                "content": [
                    {
                        "type": "tool_use",
                        "name": "Bash",
                        "id": tool_id,
                        "input": {"command": command},
                    }
                ],
                "stop_reason": "tool_use",
            },
        }
        rows.append(
            {
                "type": "user",
                "sessionId": session,
                "message": {
                    "role": "user",
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": tool_id,
                            "content": "wrapper started\n",
                            "is_error": False,
                        }
                    ],
                },
            }
        )
    rows.append(
        {
            **final,
            "message": {
                **final["message"],
                "content": [{"type": "text", "text": returned}],
                "stop_reason": "end_turn",
            },
        }
    )
    path.write_text("".join(json.dumps(row) + "\n" for row in rows))
    return path


def wrapper_receipt(
    delivery: list[str], *, exit_code: str = "0", wrapper: str = "0"
) -> str:
    """The receipt a delegated executor's wrapper publishes as `<prefix>.out`."""

    return (
        f"CODEX-EXIT={exit_code}\nWRAPPER-EXIT={wrapper}\n"
        f"CODEX-DELIVERY={json.dumps(delivery)}\n"
        "CODEX-FINAL-BEGIN\ndone\nCODEX-FINAL-END\n"
    )


def launcher_return(
    delivery: list[str], *, exit_code: str = "0", wrapper: str = "0"
) -> str:
    """The wrapper return a delegated launcher relays; no delivery ends its pipeline."""

    return f"CODEX-OUT-SHA256={'0' * 64}\n" + wrapper_receipt(
        delivery, exit_code=exit_code, wrapper=wrapper
    )


class TierHonouringFixture(unittest.TestCase):
    """A temporary round: one guide, its records, and an optional declaration."""

    # The runtime these records are written in: `native_records` writes Claude
    # transcript lines, and the registry's first sorted name is no such promise.
    RUNTIME = "claude"

    def setUp(self) -> None:
        self._temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self._temporary.cleanup)
        self.root = Path(self._temporary.name)
        self.records = self.root / "records"
        self.records.mkdir()

    def write_guide(self, plan: str, *, start_profile: str = "default") -> Path:
        path = self.root / "guide.md"
        path.write_text(guide_text(plan, start_profile=start_profile), encoding="utf-8")
        return path

    def write_record(
        self,
        stem: str,
        *,
        model: str | None = "model-a",
        effort: str | None = "effort-1",
        description: str | None = None,
        issued_at: str = "2026-09-04T10:00:00Z",
    ) -> Path:
        path = self.records / f"{stem}.jsonl"
        path.write_text(
            "".join(
                f"{json.dumps(record)}\n"
                for record in native_records(
                    model=model, effort=effort, issued_at=issued_at
                )
            ),
            encoding="utf-8",
        )
        if description is not None:
            (self.records / f"{stem}.meta.json").write_text(
                json.dumps(
                    {"agentType": "general-purpose", "description": description}
                ),
                encoding="utf-8",
            )
        return path

    def write_declaration(
        self,
        entries: list[dict[str, Any]],
        *,
        declared_at: str = "2026-09-04T09:00:00Z",
        schema: str = TIER.RESOLUTION_SCHEMA,
        name: str = TIER.RESOLUTION_FILENAME,
        runtime: Any = None,
    ) -> Path:
        path = self.records / name
        payload: dict[str, Any] = {
            "schema": schema,
            "guide": "guide.md",
            "declared_at": declared_at,
            "agents": entries,
        }
        if runtime is not None:
            payload["runtime"] = runtime
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path

    def declared(
        self,
        agent: str,
        stem: str,
        tier: str,
        model: str,
        effort: str,
        *,
        profile: str = "default",
        reason: str | None = None,
    ) -> dict[str, Any]:
        entry: dict[str, Any] = {
            "agent": agent,
            "record": f"{stem}.jsonl",
            "runtime": self.RUNTIME,
            "assigned_tier": tier,
            "start_profile": profile,
            "declared_model": model,
            "declared_effort": effort,
        }
        if reason is not None:
            entry["resolution_reason"] = reason
        return entry

    def run_cli(self, *argv: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            status = TIER.main(list(argv))
        return status, out.getvalue(), err.getvalue()

    def three_tier_plan(self) -> Path:
        return self.write_guide(
            wave(
                1,
                agent_line("Agent 1", "IMPL-1", "economy"),
                agent_line("Agent 2", "IMPL-2", "standard"),
                agent_line("Agent 3", "IMPL-3", "high"),
            )
        )


class ReportModeTests(TierHonouringFixture):
    def test_a_card_subset_restricts_the_comparison_to_its_agents(self) -> None:
        # A dirty repair launches one agent of the wave; `--cards` names its cards
        # and only that agent's record is compared.
        guide = self.three_tier_plan()
        self.write_record("two", model="model-b", effort="effort-2")
        self.write_declaration(
            [self.declared("Agent 2", "two", "standard", "model-b", "effort-2")]
        )
        status, out, err = self.run_cli(
            "report",
            "--guide",
            str(guide),
            "--records",
            str(self.records),
            "--cards",
            "IMPL-2",
            "--json",
        )
        payload = json.loads(out)
        self.assertEqual([row["agent"] for row in payload["rows"]], ["Agent 2"])
        self.assertEqual(status, 0, msg=f"{out}\n{err}")
        status, out, _ = self.run_cli(
            "report",
            "--guide",
            str(guide),
            "--records",
            str(self.records),
            "--cards",
            "IMPL-1",
            "--json",
        )
        self.assertEqual(json.loads(out)["rows"], [])

    def test_report_prints_a_row_per_agent_and_exits_zero_when_all_agree(self) -> None:
        guide = self.three_tier_plan()
        self.write_record("one", model="model-a", effort="effort-1")
        self.write_record("two", model="model-b", effort="effort-2")
        self.write_record("three", model="model-c", effort="effort-3")
        self.write_declaration(
            [
                self.declared("Agent 1", "one", "economy", "model-a", "effort-1"),
                self.declared("Agent 2", "two", "standard", "model-b", "effort-2"),
                self.declared("Agent 3", "three", "high", "model-c", "effort-3"),
            ]
        )
        status, out, err = self.run_cli(
            "report", "--guide", str(guide), "--records", str(self.records)
        )
        self.assertEqual(status, 0, msg=f"{out}\n{err}")
        for name, tier, model, effort in (
            ("Agent 1", "economy", "model-a", "effort-1"),
            ("Agent 2", "standard", "model-b", "effort-2"),
            ("Agent 3", "high", "model-c", "effort-3"),
        ):
            row = next(line for line in out.splitlines() if line.startswith(name))
            self.assertIn(tier, row)
            self.assertIn(model, row)
            self.assertIn(effort, row)
        self.assertIn("agents=3 agree=3 mismatch=0", out)

    def test_the_summary_counts_sum_to_the_agent_count(self) -> None:
        guide = self.three_tier_plan()
        self.write_record("one", model="model-a", effort="effort-1")
        self.write_record("two", model="model-b", effort="effort-2")
        self.write_record("three", model="model-c", effort="effort-3")
        self.write_declaration(
            [
                self.declared("Agent 1", "one", "economy", "model-a", "effort-1"),
                self.declared("Agent 2", "two", "standard", "model-b", "effort-2"),
                self.declared("Agent 3", "three", "high", "model-c", "effort-3"),
            ]
        )
        status, out, _ = self.run_cli(
            "report", "--guide", str(guide), "--records", str(self.records), "--json"
        )
        payload = json.loads(out)
        counts = payload["counts"]
        self.assertEqual(status, 0)
        self.assertEqual(len(payload["rows"]), counts["agents"])
        self.assertEqual(counts["agree"] + counts["mismatch"], counts["agents"])

    def test_check_mode_is_silent_when_every_row_agrees(self) -> None:
        guide = self.write_guide(wave(1, agent_line("Agent 1", "IMPL-1", "high")))
        self.write_record("one")
        self.write_declaration(
            [self.declared("Agent 1", "one", "high", "model-a", "effort-1")]
        )
        status, out, err = self.run_cli(
            "check", "--guide", str(guide), "--records", str(self.records)
        )
        self.assertEqual(status, 0)
        self.assertEqual(out, "")
        self.assertEqual(err, "")

    def test_check_mode_prints_the_rows_when_the_round_fails(self) -> None:
        guide = self.write_guide(wave(1, agent_line("Agent 1", "IMPL-1", "high")))
        self.write_record("one")
        self.write_declaration(
            [self.declared("Agent 1", "one", "high", "model-b", "effort-9")]
        )
        status, out, err = self.run_cli(
            "check", "--guide", str(guide), "--records", str(self.records)
        )
        self.assertEqual(status, TIER.EXIT_MISMATCH)
        self.assertIn("Agent 1", out)
        self.assertIn("effort-9", out + err)


class CollapseRuleTests(TierHonouringFixture):
    """The comparison that needs no declaration and no table at all."""

    def one_pair_round(self) -> Path:
        guide = self.three_tier_plan()
        for stem, cards in (("one", "IMPL-1"), ("two", "IMPL-2"), ("three", "IMPL-3")):
            self.write_record(
                stem, model="model-a", effort="effort-1", description=f"{cards} work"
            )
        return guide

    def test_the_measured_shape_exits_non_zero_and_names_every_mismatch(self) -> None:
        guide = self.one_pair_round()
        status, out, err = self.run_cli(
            "report",
            "--guide",
            str(guide),
            "--records",
            str(self.records),
            "--runtime",
            self.RUNTIME,
        )
        self.assertNotEqual(status, 0)
        combined = out + err
        for name, tier in (
            ("Agent 1", "economy"),
            ("Agent 2", "standard"),
            ("Agent 3", "high"),
        ):
            row = next(line for line in out.splitlines() if line.startswith(name))
            self.assertIn(tier, row)
            self.assertIn("model-a", row)
            self.assertIn("effort-1", row)
            self.assertIn(TIER.MISMATCH, row)
            self.assertIn(name, combined)
        self.assertIn("3 distinct tiers", combined)
        self.assertIn("1 distinct model/effort pair", combined)

    def test_three_tiers_at_three_pairs_produce_no_mismatch_rows(self) -> None:
        guide = self.three_tier_plan()
        for stem, cards, model, effort in (
            ("one", "IMPL-1", "model-a", "effort-1"),
            ("two", "IMPL-2", "model-b", "effort-2"),
            ("three", "IMPL-3", "model-c", "effort-3"),
        ):
            self.write_record(
                stem, model=model, effort=effort, description=f"{cards} work"
            )
        status, out, err = self.run_cli(
            "report",
            "--guide",
            str(guide),
            "--records",
            str(self.records),
            "--runtime",
            self.RUNTIME,
            "--json",
        )
        payload = json.loads(out)
        self.assertEqual([row["verdict"] for row in payload["rows"]], [TIER.AGREE] * 3)
        self.assertEqual(payload["findings"], [])
        # Distinct pairs are not agreement on their own: without a declaration
        # nothing states what the pairs were supposed to be, and that stays a
        # refusal rather than a silent pass.
        self.assertEqual(status, TIER.EXIT_REFUSED, msg=err)
        self.assertIn("no declared resolution", err)

    def test_one_tier_at_one_pair_is_agreement(self) -> None:
        guide = self.write_guide(
            wave(
                1,
                agent_line("Agent 1", "IMPL-1", "high"),
                agent_line("Agent 2", "IMPL-2", "high"),
            )
        )
        self.write_record("one", description="IMPL-1 work")
        self.write_record("two", description="IMPL-2 work")
        self.write_declaration(
            [
                self.declared("Agent 1", "one", "high", "model-a", "effort-1"),
                self.declared("Agent 2", "two", "high", "model-a", "effort-1"),
            ]
        )
        status, out, err = self.run_cli(
            "report", "--guide", str(guide), "--records", str(self.records)
        )
        self.assertEqual(status, 0, msg=f"{out}\n{err}")
        self.assertIn("agree=2 mismatch=0", out)

    def test_an_uplifted_tier_stated_in_a_parenthetical_is_the_assigned_tier(
        self,
    ) -> None:
        guide = self.write_guide(
            wave(
                1,
                agent_line("Agent 1", "IMPL-1", "high"),
                agent_line("Agent 2", "IMPL-2", "high (resolved from standard)"),
            )
        )
        self.write_record("one", description="IMPL-1 work")
        self.write_record("two", description="IMPL-2 work")
        self.write_declaration(
            [
                self.declared("Agent 1", "one", "high", "model-a", "effort-1"),
                self.declared(
                    "Agent 2",
                    "two",
                    "high",
                    "model-a",
                    "effort-1",
                    reason="mixed bundle resolved upward",
                ),
            ]
        )
        status, out, err = self.run_cli(
            "report", "--guide", str(guide), "--records", str(self.records)
        )
        self.assertEqual(status, 0, msg=f"{out}\n{err}")
        self.assertIn("mixed bundle resolved upward", out)


class OperatorDirectiveTests(TierHonouringFixture):
    """An operator pair exempts a collapse only when the launch call carried it.

    The reason prefix alone once exempted any two rows: measured by replacing
    both reasons of a real declaration in memory, which turned a collapse into
    two agreeing rows. The directive now has to be the launch call's own.
    """

    REASON = "operator pair: every agent at one pair"

    def collapsed_round(self, runtime: str | None = None) -> Path:
        guide = self.write_guide(
            wave(
                1,
                agent_line("Agent 1", "IMPL-1", "standard"),
                agent_line("Agent 2", "IMPL-2", "economy"),
            )
        )
        for stem in ("one", "two"):
            self.write_record(stem)
        entries = [
            self.declared(agent, stem, tier, "model-a", "effort-1", reason=self.REASON)
            for agent, stem, tier in (
                ("Agent 1", "one", "standard"),
                ("Agent 2", "two", "economy"),
            )
        ]
        if runtime is not None:
            for entry in entries:
                entry["runtime"] = runtime
        self.write_declaration(entries)
        return guide

    def write_calls(self, **changes: Any) -> None:
        calls = [
            {
                "agent": agent,
                "record": str(self.records / f"{stem}.jsonl"),
                "resolution_reason": changes.get("reason", self.REASON),
                "arguments": {
                    "model": "model-a",
                    "effort": changes.get("effort", "effort-1"),
                },
            }
            for agent, stem in (("Agent 1", "one"), ("Agent 2", "two"))
        ]
        (self.records / TIER.LAUNCH_CALLS_FILENAME).write_text(
            json.dumps(calls), encoding="utf-8"
        )

    def reading(self, guide: Path) -> tuple[int, list[tuple[str, list[str]]]]:
        status, out, _ = self.run_cli(
            "report", "--guide", str(guide), "--records", str(self.records), "--json"
        )
        return status, [
            (
                row["verdict"],
                [note for note in row["notes"] if note.startswith("operator pair")],
            )
            for row in json.loads(out)["rows"]
        ]

    def test_a_plain_directive_in_the_launch_call_still_requires_a_decision(
        self,
    ) -> None:
        guide = self.collapsed_round()
        self.write_calls()
        self.assertEqual(
            self.reading(guide),
            (
                TIER.EXIT_REFUSED,
                [
                    (
                        TIER.REFUSED,
                        [
                            "operator pair not honoured: ROUTING_OVERRIDE_REQUIRED: an operator-pair reason is not a decision"
                        ],
                    )
                ]
                * 2,
            ),
        )

    def test_a_directive_only_the_declaration_states_grants_nothing(self) -> None:
        guide = self.collapsed_round()
        for name, changes, reason in (
            (
                "no launch calls",
                None,
                "no readable calls.json beside the declaration",
            ),
            (
                "another reason",
                {"reason": "operator pair: something else"},
                "the launch call does not carry the declared reason",
            ),
            (
                "another pair",
                {"effort": "effort-2"},
                "the launch call's pair is not the declared pair",
            ),
        ):
            with self.subTest(name):
                calls = self.records / TIER.LAUNCH_CALLS_FILENAME
                calls.unlink(missing_ok=True)
                if changes is not None:
                    self.write_calls(**changes)
                self.assertEqual(
                    self.reading(guide),
                    (
                        TIER.EXIT_REFUSED,
                        [(TIER.REFUSED, [f"operator pair not honoured: {reason}"])] * 2,
                    ),
                )

    def test_an_unreadable_launch_call_file_grants_nothing(self) -> None:
        guide = self.collapsed_round()
        calls = self.records / TIER.LAUNCH_CALLS_FILENAME
        for name, data in (
            ("not UTF-8", b"\xff"),
            ("nested too deeply", b"[" * 200000 + b"]" * 200000),
        ):
            with self.subTest(name):
                calls.write_bytes(data)
                self.assertEqual(
                    self.reading(guide),
                    (
                        TIER.EXIT_REFUSED,
                        [
                            (
                                TIER.REFUSED,
                                [
                                    "operator pair not honoured: no readable "
                                    "calls.json beside the declaration"
                                ],
                            )
                        ]
                        * 2,
                    ),
                )

    def test_a_runtime_with_no_operator_pair_route_is_never_directed(self) -> None:
        # No Codex launcher carries a whole-wave operator pair, so even a launch
        # call stating the identical reason and pair exempts nothing.
        runtime = "codex"
        guide = self.collapsed_round(runtime)
        for stem in ("one", "two"):
            (self.records / f"{stem}.jsonl").write_text(
                "".join(
                    json.dumps(row) + "\n"
                    for row in (
                        {
                            "type": "session_meta",
                            "timestamp": "2026-09-04T10:00:00Z",
                            "payload": {"id": f"thread-{stem}"},
                        },
                        {
                            "type": "turn_context",
                            "timestamp": "2026-09-04T10:00:01Z",
                            "payload": {"model": "model-a", "effort": "effort-1"},
                        },
                    )
                ),
                encoding="utf-8",
            )
        self.write_calls()
        status, out, _ = self.run_cli(
            "report", "--guide", str(guide), "--records", str(self.records), "--json"
        )
        rows = json.loads(out)["rows"]
        self.assertEqual(
            (status, [(row["verdict"], row["notes"][1:]) for row in rows]),
            (
                TIER.EXIT_REFUSED,
                [
                    (
                        TIER.REFUSED,
                        [
                            f"operator pair not honoured: runtime {runtime} has no "
                            "operator-pair launch route, so the declared reason "
                            "grants nothing",
                            "the plan's tiers collapse to fewer distinct model/effort pairs",
                        ],
                    )
                ]
                * 2,
            ),
        )


class DeclaredResolutionTests(TierHonouringFixture):
    def test_a_declared_pair_that_differs_from_the_launch_fails_and_names_both(
        self,
    ) -> None:
        guide = self.write_guide(wave(1, agent_line("Agent 1", "IMPL-1", "high")))
        self.write_record("one", model="model-a", effort="effort-2")
        self.write_declaration(
            [self.declared("Agent 1", "one", "high", "model-a", "effort-1")]
        )
        status, out, err = self.run_cli(
            "report", "--guide", str(guide), "--records", str(self.records)
        )
        self.assertEqual(status, TIER.EXIT_MISMATCH)
        combined = out + err
        self.assertIn("Agent 1", combined)
        self.assertIn("high", combined)
        self.assertIn("effort-1", combined)
        self.assertIn("effort-2", combined)

    def test_a_records_directory_with_no_declaration_refuses_by_name(self) -> None:
        guide = self.write_guide(wave(1, agent_line("Agent 1", "IMPL-1", "high")))
        self.write_record("one", description="IMPL-1 work")
        status, _, err = self.run_cli(
            "report",
            "--guide",
            str(guide),
            "--records",
            str(self.records),
            "--runtime",
            self.RUNTIME,
        )
        self.assertEqual(status, TIER.EXIT_REFUSED)
        self.assertIn("no declared resolution", err)

    def test_a_declaration_not_earlier_than_the_launch_is_refused(self) -> None:
        """A declaration derived from the record it is compared with is not one.

        It would compare a value with itself and always agree -- the reading
        invariant under the property it names.  The instant is what makes the
        derivation impossible to hide.
        """

        guide = self.write_guide(wave(1, agent_line("Agent 1", "IMPL-1", "high")))
        self.write_record("one", issued_at="2026-09-04T10:00:00Z")
        self.write_declaration(
            [self.declared("Agent 1", "one", "high", "model-a", "effort-1")],
            declared_at="2026-09-04T10:00:00Z",
        )
        status, out, err = self.run_cli(
            "report", "--guide", str(guide), "--records", str(self.records)
        )
        self.assertEqual(status, TIER.EXIT_REFUSED)
        self.assertIn("not earlier than the launch", out + err)

    def test_a_declared_tier_that_is_not_the_plans_is_a_mismatch(self) -> None:
        guide = self.write_guide(wave(1, agent_line("Agent 1", "IMPL-1", "high")))
        self.write_record("one")
        self.write_declaration(
            [self.declared("Agent 1", "one", "economy", "model-a", "effort-1")]
        )
        status, out, err = self.run_cli(
            "report", "--guide", str(guide), "--records", str(self.records)
        )
        self.assertEqual(status, TIER.EXIT_MISMATCH)
        self.assertIn("declared tier economy is not the plan's high", out + err)

    def test_a_declaration_naming_an_agent_the_plan_does_not_is_unmatched(self) -> None:
        guide = self.write_guide(wave(1, agent_line("Agent 1", "IMPL-1", "high")))
        self.write_record("one")
        self.write_declaration(
            [self.declared("Agent 9", "one", "high", "model-a", "effort-1")]
        )
        status, out, err = self.run_cli(
            "report", "--guide", str(guide), "--records", str(self.records)
        )
        self.assertEqual(status, TIER.EXIT_REFUSED)
        self.assertIn(TIER.UNMATCHED, out)
        self.assertIn("Agent 9", out + err)

    def test_the_declaration_refuses_a_foreign_schema(self) -> None:
        self.write_declaration([], schema="something-else-v1")
        with self.assertRaises(TIER.TierHonouringError) as raised:
            TIER.read_declaration(self.records / TIER.RESOLUTION_FILENAME)
        self.assertIn(TIER.RESOLUTION_SCHEMA, str(raised.exception))

    def test_the_declaration_refuses_a_missing_coordinate(self) -> None:
        entry = self.declared("Agent 1", "one", "high", "model-a", "effort-1")
        del entry["declared_effort"]
        self.write_declaration([entry])
        with self.assertRaises(TIER.TierHonouringError) as raised:
            TIER.read_declaration(self.records / TIER.RESOLUTION_FILENAME)
        self.assertIn("declared_effort", str(raised.exception))

    def test_the_declaration_refuses_an_unknown_tier(self) -> None:
        entry = self.declared("Agent 1", "one", "urgent", "model-a", "effort-1")
        self.write_declaration([entry])
        with self.assertRaises(TIER.TierHonouringError) as raised:
            TIER.read_declaration(self.records / TIER.RESOLUTION_FILENAME)
        self.assertIn("urgent", str(raised.exception))

    def test_the_declaration_refuses_an_unknown_profile(self) -> None:
        entry = self.declared(
            "Agent 1", "one", "high", "model-a", "effort-1", profile="turbo"
        )
        self.write_declaration([entry])
        with self.assertRaises(TIER.TierHonouringError) as raised:
            TIER.read_declaration(self.records / TIER.RESOLUTION_FILENAME)
        self.assertIn("turbo", str(raised.exception))

    def test_the_declaration_refuses_a_repeated_agent(self) -> None:
        entry = self.declared("Agent 1", "one", "high", "model-a", "effort-1")
        self.write_declaration([entry, dict(entry)])
        with self.assertRaises(TIER.TierHonouringError) as raised:
            TIER.read_declaration(self.records / TIER.RESOLUTION_FILENAME)
        self.assertIn("more than once", str(raised.exception))

    def test_the_declaration_refuses_a_clockless_instant(self) -> None:
        self.write_declaration(
            [self.declared("Agent 1", "one", "high", "model-a", "effort-1")],
            declared_at="2026-09-04 09:00",
        )
        with self.assertRaises(TIER.TierHonouringError) as raised:
            TIER.read_declaration(self.records / TIER.RESOLUTION_FILENAME)
        self.assertIn("declared_at", str(raised.exception))

    def test_the_declaration_refuses_invalid_json(self) -> None:
        path = self.records / TIER.RESOLUTION_FILENAME
        path.write_text("{not json", encoding="utf-8")
        with self.assertRaises(TIER.TierHonouringError) as raised:
            TIER.read_declaration(path)
        self.assertIn("not valid JSON", str(raised.exception))

    def test_the_declaration_refuses_json_nested_too_deeply(self) -> None:
        path = self.records / TIER.RESOLUTION_FILENAME
        path.write_bytes(b"[" * 200000 + b"]" * 200000)
        with self.assertRaises(TIER.TierHonouringError) as raised:
            TIER.read_declaration(path)
        self.assertEqual(
            str(raised.exception), f"declared resolution is not valid JSON: {path}"
        )

    def test_the_declaration_refuses_an_empty_roster(self) -> None:
        self.write_declaration([])
        with self.assertRaises(TIER.TierHonouringError) as raised:
            TIER.read_declaration(self.records / TIER.RESOLUTION_FILENAME)
        self.assertIn("no agents", str(raised.exception))

    def test_an_explicit_resolution_path_is_read(self) -> None:
        guide = self.write_guide(wave(1, agent_line("Agent 1", "IMPL-1", "high")))
        record = self.write_record("one")
        declaration = self.write_declaration(
            [self.declared("Agent 1", "one", "high", "model-a", "effort-1")],
            name="elsewhere.json",
        )
        status, out, err = self.run_cli(
            "report",
            "--guide",
            str(guide),
            "--record",
            str(record),
            "--resolution",
            str(declaration),
        )
        self.assertEqual(status, 0, msg=f"{out}\n{err}")

    def test_a_declaration_level_runtime_covers_the_cardless_records(self) -> None:
        """Without it the measured shape could not be read without a flag.

        A cardless agent has no assigned tier, so it can never be an entry in
        ``agents`` and can never carry a per-agent runtime -- yet eleven of the
        twenty-three measured agents were exactly that.  The launcher states one
        format for the round, and ``report --guide … --records …`` then reads a
        real round with nothing added on the command line.
        """

        guide = self.write_guide(
            wave(
                1,
                agent_line("Agent 1", "IMPL-1", "economy"),
                agent_line("Agent 2", "IMPL-2", "high"),
                agent_line("Agent 3", "", "standard"),
            )
        )
        self.write_record("one", model="model-a", description="IMPL-1 worker")
        self.write_record(
            "two", model="model-b", effort="effort-2", description="IMPL-2 worker"
        )
        self.write_record("three", model="model-c", description="report agent")
        self.write_declaration(
            [
                self.declared("Agent 1", "one", "economy", "model-a", "effort-1"),
                self.declared("Agent 2", "two", "high", "model-b", "effort-2"),
            ],
            runtime=self.RUNTIME,
        )
        status, out, err = self.run_cli(
            "report", "--guide", str(guide), "--records", str(self.records)
        )
        self.assertEqual(status, 0, msg=f"{out}\n{err}")
        self.assertIn("three.jsonl", out)
        self.assertIn("unassigned=1", out)

    def test_a_declaration_level_empty_runtime_refuses(self) -> None:
        self.write_declaration(
            [self.declared("Agent 1", "one", "high", "model-a", "effort-1")],
            runtime="   ",
        )
        with self.assertRaises(TIER.TierHonouringError) as raised:
            TIER.read_declaration(self.records / TIER.RESOLUTION_FILENAME)
        self.assertIn("empty runtime", str(raised.exception))

    def test_a_per_agent_runtime_wins_over_the_declaration_level_one(self) -> None:
        self.write_declaration(
            [self.declared("Agent 1", "one", "high", "model-a", "effort-1")],
            runtime="not-a-registered-runtime",
        )
        declaration = TIER.read_declaration(self.records / TIER.RESOLUTION_FILENAME)
        self.assertEqual(
            TIER._runtime_for(self.records / "one.jsonl", declaration, None),
            self.RUNTIME,
        )
        self.assertEqual(
            TIER._runtime_for(self.records / "other.jsonl", declaration, None),
            "not-a-registered-runtime",
        )


class RetryCardScopeTests(TierHonouringFixture):
    """A retry launched for a subset of its plan agent's cards is read by its own cards."""

    def test_a_subset_retry_is_rechecked_against_the_launched_cards(self) -> None:
        plan = [
            TIER.PlanAgent(
                "Agent A", 1, ("IMPL-1", "IMPL-2"), "standard", "default", "standard"
            )
        ]
        resolution = TIER.DeclaredResolution(
            "Agent A",
            "a.jsonl",
            self.RUNTIME,
            "standard",
            "default",
            "claude-sonnet-5-5",
            "high",
            None,
            {"routing_retry": {"record": "prior.jsonl", "reason": "partial"}},
        )
        declaration = TIER.Declaration(
            None, datetime(2026, 10, 4, 10, tzinfo=UTC), (resolution,), self.RUNTIME
        )
        record = TIER.LaunchRecord(
            Path("a.jsonl"),
            self.RUNTIME,
            ("IMPL-1",),
            None,
            "claude-sonnet-5-5",
            "high",
            "2026-10-04T10:05:00Z",
        )
        with patch.object(TIER, "_retry_directive", return_value=None) as recheck:
            TIER.compare(plan, [record], declaration)
        self.assertEqual(("IMPL-1",), recheck.call_args.args[3])


class FamilyMinimumTests(TierHonouringFixture):
    """OP-01: a declared Claude model is the minimum of its family.

    `claude-sonnet-5-6` and `claude-haiku-4-6` are not yet released (B-05): a
    launch on either agrees with no edit to any file, fixture or table.
    """

    def verdict(
        self, declared: tuple[str, str | None], launched: tuple[str, str | None]
    ) -> tuple[int, list[str]]:
        plan = [
            TIER.PlanAgent("Agent A", 1, ("IMPL-1",), "standard", "default", "standard")
        ]
        resolution = TIER.DeclaredResolution(
            "Agent A", "a.jsonl", self.RUNTIME, "standard", "default", *declared, None
        )
        declaration = TIER.Declaration(
            None, datetime(2026, 10, 4, 10, tzinfo=UTC), (resolution,), self.RUNTIME
        )
        record = TIER.LaunchRecord(
            Path("a.jsonl"),
            self.RUNTIME,
            ("IMPL-1",),
            None,
            *launched,
            "2026-10-04T10:05:00Z",
        )
        comparison = TIER.compare(plan, [record], declaration)
        return comparison.exit_code, [row.verdict for row in comparison.rows]

    def test_a_launch_agrees_only_at_or_above_the_declared_version(self) -> None:
        pairs = (
            ("claude-sonnet-5-5", "claude-sonnet-5-6"),
            ("claude-sonnet-5", "claude-sonnet-5-5"),
            ("claude-sonnet-5-5", "claude-sonnet-5-5"),
            ("claude-sonnet-5-5", "claude-sonnet-5"),
            ("claude-sonnet-4-6", "claude-sonnet-4-20250514"),
            ("claude-sonnet-5-5", "claude-opus-5-5"),
        )
        self.assertEqual(
            [self.verdict((d, "xhigh"), (m, "xhigh"))[0] for d, m in pairs],
            [0, 0, 0, 1, 1, 1],
        )
        for declared, launched in (
            (("claude-sonnet-5-5", "xhigh"), ("claude-sonnet-5-6", "max")),
            (("claude-sonnet-5-5", "xhigh"), ("claude-sonnet-5-5[1m]", "xhigh")),
            (("model-a", "effort-1"), ("model-b", "effort-1")),
        ):
            with self.subTest(declared=declared, launched=launched):
                self.assertEqual(
                    self.verdict(declared, launched), (TIER.EXIT_MISMATCH, ["mismatch"])
                )
        self.assertEqual(
            self.verdict(("model-a", "effort-1"), ("model-a", "effort-1")),
            (TIER.EXIT_OK, [TIER.AGREE]),
        )

    def test_a_newer_release_without_measured_effort_is_not_assumed_effortless(
        self,
    ) -> None:
        haiku = ("claude-haiku-4-5-20251001", None)
        for launched, expected in (
            (("claude-haiku-4-6", None), (TIER.EXIT_MISMATCH, [TIER.HALF_PAIR])),
            (("claude-haiku-4-6", "low"), (TIER.EXIT_MISMATCH, [TIER.MISMATCH])),
            (("claude-haiku-4", None), (TIER.EXIT_MISMATCH, [TIER.HALF_PAIR])),
        ):
            with self.subTest(launched=launched):
                self.assertEqual(self.verdict(haiku, launched), expected)

    def test_check_agrees_with_a_newer_launch_and_fails_an_older_one(self) -> None:
        guide = self.write_guide(
            wave(
                1,
                agent_line("Agent 1", "IMPL-1", "standard"),
                agent_line("Agent 2", "IMPL-2", "standard"),
            )
        )
        self.write_declaration(
            [
                self.declared(
                    "Agent 1", "one", "standard", "claude-sonnet-5-5", "xhigh"
                ),
                self.declared(
                    "Agent 2", "two", "standard", "claude-sonnet-5-5", "xhigh"
                ),
            ]
        )
        for launched, expected in (
            ("claude-sonnet-5-6", (TIER.EXIT_OK, 2, 0)),
            ("claude-sonnet-5", (TIER.EXIT_MISMATCH, 0, 2)),
        ):
            with self.subTest(launched=launched):
                for stem in ("one", "two"):
                    self.write_record(stem, model=launched, effort="xhigh")
                status, out, _ = self.run_cli(
                    "check",
                    "--guide",
                    str(guide),
                    "--records",
                    str(self.records),
                    "--json",
                )
                counts = json.loads(out)["counts"]
                self.assertEqual(
                    (status, counts["agree"], counts["mismatch"]), expected
                )


class UnassignedAndRefusalTests(TierHonouringFixture):
    def test_an_agent_with_no_card_is_neither_agreement_nor_mismatch(self) -> None:
        """Eleven of the twenty-three measured agents were exactly this shape."""

        guide = self.write_guide(wave(1, agent_line("Agent 1", "IMPL-1", "high")))
        self.write_record("carded", description="IMPL-1 work")
        self.write_record("cardless", description="verification round 6")
        self.write_record("unlabelled")
        status, out, err = self.run_cli(
            "report",
            "--guide",
            str(guide),
            "--records",
            str(self.records),
            "--runtime",
            self.RUNTIME,
            "--json",
        )
        payload = json.loads(out)
        verdicts = {row["record"]: row["verdict"] for row in payload["rows"]}
        self.assertEqual(verdicts["cardless.jsonl"], TIER.UNASSIGNED)
        self.assertEqual(verdicts["unlabelled.jsonl"], TIER.UNASSIGNED)
        self.assertEqual(verdicts["carded.jsonl"], TIER.AGREE)
        self.assertEqual(payload["counts"]["unassigned"], 2)
        self.assertEqual(payload["counts"]["agents"], 3)
        for row in payload["rows"]:
            if row["verdict"] == TIER.UNASSIGNED:
                self.assertIsNone(row["assigned_tier"])
        self.assertEqual(status, TIER.EXIT_REFUSED, msg=err)

    def test_a_record_with_a_model_and_no_effort_refuses_and_names_effort(self) -> None:
        guide = self.write_guide(wave(1, agent_line("Agent 1", "IMPL-1", "high")))
        self.write_record("one", model="model-a", effort=None, description="IMPL-1")
        self.write_declaration(
            [self.declared("Agent 1", "one", "high", "model-a", "effort-1")]
        )
        status, out, err = self.run_cli(
            "report", "--guide", str(guide), "--records", str(self.records)
        )
        self.assertEqual(status, TIER.EXIT_MISMATCH)
        self.assertIn(TIER.HALF_PAIR, out)
        self.assertIn("states no effort", out + err)
        self.assertNotIn("states no model", out + err)

    def test_a_record_with_no_model_names_model(self) -> None:
        guide = self.write_guide(wave(1, agent_line("Agent 1", "IMPL-1", "high")))
        self.write_record("one", model=None, effort="effort-1", description="IMPL-1")
        self.write_declaration(
            [self.declared("Agent 1", "one", "high", "model-a", "effort-1")]
        )
        status, out, err = self.run_cli(
            "report", "--guide", str(guide), "--records", str(self.records)
        )
        self.assertEqual(status, TIER.EXIT_REFUSED)
        self.assertIn("states no model", out + err)

    def test_half_pair_fails_check_without_borrowing_declared_effort(self) -> None:
        guide = self.write_guide(wave(1, agent_line("Agent 1", "IMPL-1", "high")))
        self.write_record(
            "one", model="claude-opus-5-5", effort=None, description="IMPL-1"
        )
        self.write_declaration(
            [self.declared("Agent 1", "one", "high", "claude-opus-5-5", "xhigh")]
        )
        status, out, err = self.run_cli(
            "check", "--guide", str(guide), "--records", str(self.records), "--json"
        )
        row = json.loads(out)["rows"][0]
        self.assertEqual(status, 1, err)
        self.assertEqual(row["verdict"], "half-pair")
        self.assertEqual(row["resolved_model"], "claude-opus-5-5")
        self.assertEqual(row["declared_effort"], "xhigh")
        self.assertIsNone(row["resolved_effort"])
        self.assertEqual(json.loads(out)["counts"]["half-pair"], 1)

    def test_neither_coordinate_is_a_refusal_distinct_from_half_pair(self) -> None:
        guide = self.write_guide(wave(1, agent_line("Agent 1", "IMPL-1", "high")))
        self.write_record("one", model=None, effort=None, description="IMPL-1")
        self.write_declaration(
            [self.declared("Agent 1", "one", "high", "model-a", "effort-1")]
        )
        status, out, err = self.run_cli(
            "check", "--guide", str(guide), "--records", str(self.records), "--json"
        )
        row = json.loads(out)["rows"][0]
        self.assertEqual(status, 2, err)
        self.assertEqual(row["verdict"], TIER.REFUSED)
        self.assertIsNone(row["resolved_model"])
        self.assertIsNone(row["resolved_effort"])

    def test_codex_complete_pair_still_agrees(self) -> None:
        guide = self.write_guide(wave(1, agent_line("Agent 1", "IMPL-1", "high")))
        record = self.records / "one.jsonl"
        record.write_text(
            json.dumps(
                {
                    "type": "turn_context",
                    "timestamp": "2026-09-04T10:00:00Z",
                    "payload": {"model": "model-a", "effort": "effort-1"},
                }
            )
            + "\n"
        )
        entry = self.declared("Agent 1", "one", "high", "model-a", "effort-1")
        entry["runtime"] = "codex"
        self.write_declaration([entry])
        status, out, err = self.run_cli(
            "check", "--guide", str(guide), "--records", str(self.records), "--json"
        )
        row = json.loads(out)["rows"][0]
        self.assertEqual(status, 0, err)
        self.assertEqual(
            (row["resolved_model"], row["resolved_effort"], row["verdict"]),
            ("model-a", "effort-1", TIER.AGREE),
        )

    def test_a_record_whose_cards_no_agent_owns_is_unmatched_not_compared(self) -> None:
        guide = self.write_guide(wave(1, agent_line("Agent 1", "IMPL-1", "high")))
        self.write_record("stray", description="IMPL-42 from another round")
        status, out, err = self.run_cli(
            "report",
            "--guide",
            str(guide),
            "--records",
            str(self.records),
            "--runtime",
            self.RUNTIME,
        )
        self.assertEqual(status, TIER.EXIT_REFUSED)
        self.assertIn(TIER.UNMATCHED, out)
        self.assertIn("IMPL-42", err)

    def test_a_record_whose_cards_two_agents_own_is_unmatched(self) -> None:
        guide = self.write_guide(
            wave(
                1,
                agent_line("Agent 1", "IMPL-1", "high"),
                agent_line("Agent 2", "IMPL-2", "standard"),
            )
        )
        self.write_record("both", description="IMPL-1 and IMPL-2 together")
        status, out, err = self.run_cli(
            "report",
            "--guide",
            str(guide),
            "--records",
            str(self.records),
            "--runtime",
            self.RUNTIME,
        )
        self.assertEqual(status, TIER.EXIT_REFUSED)
        self.assertIn(TIER.UNMATCHED, out)
        self.assertIn("2 agents", err)

    def test_a_record_with_no_runtime_refuses_naming_runtime(self) -> None:
        guide = self.write_guide(wave(1, agent_line("Agent 1", "IMPL-1", "high")))
        self.write_record("one", description="IMPL-1")
        status, _, err = self.run_cli(
            "report", "--guide", str(guide), "--records", str(self.records)
        )
        self.assertEqual(status, TIER.EXIT_REFUSED)
        self.assertIn("no runtime for one.jsonl", err)

    def test_a_malformed_record_label_refuses(self) -> None:
        guide = self.write_guide(wave(1, agent_line("Agent 1", "IMPL-1", "high")))
        self.write_record("one")
        (self.records / "one.meta.json").write_text("{oops", encoding="utf-8")
        status, _, err = self.run_cli(
            "report",
            "--guide",
            str(guide),
            "--records",
            str(self.records),
            "--runtime",
            self.RUNTIME,
        )
        self.assertEqual(status, TIER.EXIT_REFUSED)
        self.assertIn("cannot read record label", err)

    def test_a_record_label_that_is_not_an_object_refuses(self) -> None:
        self.write_record("one")
        (self.records / "one.meta.json").write_text("[]", encoding="utf-8")
        with self.assertRaises(TIER.TierHonouringError) as raised:
            TIER.read_record(self.records / "one.jsonl", self.RUNTIME)
        self.assertIn("not an object", str(raised.exception))

    def test_an_unreadable_launch_record_refuses(self) -> None:
        path = self.records / "broken.jsonl"
        path.write_text("not json\n", encoding="utf-8")
        with self.assertRaisesRegex(
            TIER.TierHonouringError,
            r"cannot read launch record broken\.jsonl:.*--record",
        ):
            TIER.read_record(path, self.RUNTIME)

    def test_an_absent_guide_refuses(self) -> None:
        status, _, err = self.run_cli(
            "report",
            "--guide",
            str(self.root / "missing.md"),
            "--records",
            str(self.records),
        )
        self.assertEqual(status, TIER.EXIT_REFUSED)
        self.assertIn("cannot read guide", err)

    def test_a_guide_with_no_execution_plan_refuses(self) -> None:
        path = self.root / "guide.md"
        path.write_text("# no plan here\n", encoding="utf-8")
        status, _, err = self.run_cli(
            "report", "--guide", str(path), "--records", str(self.records)
        )
        self.assertEqual(status, TIER.EXIT_REFUSED)
        self.assertIn("`## Execution plan`", err)

    def test_a_guide_with_no_start_profile_refuses(self) -> None:
        path = self.root / "guide.md"
        path.write_text(
            "# fixture\n\n## Execution plan\n\n"
            + wave(1, agent_line("Agent 1", "IMPL-1", "high")),
            encoding="utf-8",
        )
        status, _, err = self.run_cli(
            "report", "--guide", str(path), "--records", str(self.records)
        )
        self.assertEqual(status, TIER.EXIT_REFUSED)
        self.assertIn("Start profile", err)

    def test_a_plan_with_no_agents_refuses(self) -> None:
        guide = self.write_guide("### Guide execution wave 1 (parallel)\n- nothing\n")
        status, _, err = self.run_cli(
            "report", "--guide", str(guide), "--records", str(self.records)
        )
        self.assertEqual(status, TIER.EXIT_REFUSED)
        self.assertIn("lists no agents", err)

    def test_a_plan_naming_one_agent_twice_refuses(self) -> None:
        guide = self.write_guide(
            wave(
                1,
                agent_line("Agent 1", "IMPL-1", "high"),
                agent_line("Agent 1", "IMPL-2", "standard"),
            )
        )
        status, _, err = self.run_cli(
            "report", "--guide", str(guide), "--records", str(self.records)
        )
        self.assertEqual(status, TIER.EXIT_REFUSED)
        self.assertIn("more than once", err)

    def test_a_missing_records_directory_refuses(self) -> None:
        guide = self.write_guide(wave(1, agent_line("Agent 1", "IMPL-1", "high")))
        status, _, err = self.run_cli(
            "report", "--guide", str(guide), "--records", str(self.root / "absent")
        )
        self.assertEqual(status, TIER.EXIT_REFUSED)
        self.assertIn("does not exist", err)

    def test_an_empty_records_directory_refuses(self) -> None:
        guide = self.write_guide(wave(1, agent_line("Agent 1", "IMPL-1", "high")))
        status, _, err = self.run_cli(
            "report", "--guide", str(guide), "--records", str(self.records)
        )
        self.assertEqual(status, TIER.EXIT_REFUSED)
        self.assertIn("no launch records were named", err)

    def test_an_explicit_record_path_that_is_not_a_file_refuses(self) -> None:
        with self.assertRaises(TIER.TierHonouringError) as raised:
            TIER.collect_record_paths(
                directory=None, explicit=[self.records / "nowhere.jsonl"]
            )
        self.assertIn("not a file", str(raised.exception))

    def test_a_record_named_twice_is_read_once(self) -> None:
        record = self.write_record("one")
        paths = TIER.collect_record_paths(
            directory=self.records, explicit=[record, record]
        )
        self.assertEqual(paths, [record])

    def test_a_kept_stage_records_resume_history_is_kept_with_it(self) -> None:
        record = self.write_record("one")
        for name in ("one.launcher.jsonl", "one.launcher.attempt-2.jsonl"):
            (self.records / name).write_text("{}\n", encoding="utf-8")
        paths = TIER.collect_record_paths(
            directory=self.records, explicit=[], kept=frozenset({"one.launcher.jsonl"})
        )
        self.assertEqual(paths, [record])


class NativeBoundRecordTests(unittest.TestCase):
    def test_read_record_derives_native_cards_from_bind_metadata(self) -> None:
        from tests.test_codex_native_flow import NativeFlowTests

        fixture = NativeFlowTests(
            "test_public_native_wave_through_independent_admission"
        )
        try:
            fixture.setUp()
            fixture.setup_guide(["standard"])
            fixture.prepare()
            call = fixture.calls[0]
            child = fixture.fake_spawn(call)
            fixture.bind(call, child)

            record = TIER.read_record(Path(call["record"]), "codex")

            self.assertEqual(("IMPL-1",), record.cards)
        finally:
            fixture.doCleanups()

    def test_native_retry_is_rederived_from_its_predecessor_and_bound_child(
        self,
    ) -> None:
        from tests.test_codex_native_flow import NativeFlowTests

        fixture = NativeFlowTests(
            "test_native_retry_prepares_declares_and_binds_the_calibrated_pair"
        )
        try:
            fixture.setUp()
            fixture.setup_guide(["standard", "standard"], grouped=True)
            fixture.prepare()
            predecessor = fixture.calls[0]
            failed_child = fixture.fake_spawn(
                predecessor,
                final_message=(
                    "- **IMPL-1: FAILED** — retry this card\n"
                    "- **IMPL-2: OK** — keep the successful card\n"
                    "Terminal state: complete\n"
                ),
            )
            fixture.bind(predecessor, failed_child)
            retry = {
                "record": predecessor["record"],
                "reason": "targeted native failure",
            }
            retries = fixture.directory / "retry.json"
            retries.write_text(json.dumps({"Agent 1": retry}), encoding="utf-8")
            fixture.prepare(
                run="retry",
                extra=(
                    "--cards",
                    "IMPL-1",
                    "--verification",
                    "feedback.md",
                    "--routing-retries",
                    str(retries),
                ),
            )
            retried = fixture.calls[0]
            retry_child = fixture.fake_spawn(
                retried,
                final_message=(
                    "- **IMPL-1: OK** — targeted retry passed\n"
                    "Terminal state: complete\n"
                ),
            )
            fixture.bind(retried, retry_child)

            declaration = TIER.read_declaration(fixture.declaration)
            launched = TIER.read_record(Path(retried["record"]), "codex")
            self.assertEqual({"IMPL-1": "OK"}, launched.card_statuses)
            self.assertIsNone(
                TIER._retry_directive(
                    declaration.agents[0],
                    declaration,
                    fixture.guide,
                    ("IMPL-1",),
                )
            )
        finally:
            fixture.doCleanups()


class PlanReadingTests(TierHonouringFixture):
    def test_a_zero_padded_card_reference_binds_to_the_plans_spelling(self) -> None:
        """A record label writes ``IMPL-07`` where the plan writes ``IMPL-7``."""

        guide = self.write_guide(wave(1, agent_line("Agent 1", "IMPL-7", "high")))
        self.write_record("one", description="IMPL-07 the guards")
        status, out, _ = self.run_cli(
            "report",
            "--guide",
            str(guide),
            "--records",
            str(self.records),
            "--runtime",
            self.RUNTIME,
            "--json",
        )
        payload = json.loads(out)
        self.assertEqual(payload["rows"][0]["agent"], "Agent 1")
        self.assertEqual(payload["rows"][0]["cards"], ["IMPL-7"])
        self.assertEqual(status, TIER.EXIT_REFUSED)

    def test_a_wave_filter_scopes_the_comparison(self) -> None:
        guide = self.write_guide(
            wave(1, agent_line("Agent 1", "IMPL-1", "high"))
            + "\n"
            + wave(2, agent_line("Agent 2", "IMPL-2", "standard"))
        )
        self.write_record("one", description="IMPL-1 work")
        self.write_record("two", description="IMPL-2 work")
        status, out, _ = self.run_cli(
            "report",
            "--guide",
            str(guide),
            "--records",
            str(self.records),
            "--runtime",
            self.RUNTIME,
            "--wave",
            "2",
            "--json",
        )
        payload = json.loads(out)
        self.assertEqual([row["agent"] for row in payload["rows"]], ["Agent 2"])
        self.assertEqual(payload["rows"][0]["wave"], 2)
        self.assertEqual(status, TIER.EXIT_REFUSED)

    def test_a_wrapped_agent_bullet_is_read_as_one_entry(self) -> None:
        plan = (
            "### Guide execution wave 1 (parallel)\n"
            "- **Agent 1 — Workstream A: fixture** — IMPL-1 — files: `src/*` —\n"
            "  complexity: M — reasoning: economy\n"
        )
        agents = TIER.read_plan(guide_text(plan))
        self.assertEqual(len(agents), 1)
        self.assertEqual(agents[0].assigned_tier, "economy")
        self.assertEqual(agents[0].cards, ("IMPL-1",))

    def test_an_agent_line_naming_two_tiers_outside_a_parenthetical_has_none(
        self,
    ) -> None:
        agents = TIER.read_plan(
            guide_text(wave(1, agent_line("Agent 1", "IMPL-1", "economy → high")))
        )
        self.assertIsNone(agents[0].assigned_tier)

    def test_a_promoted_standard_agent_carries_the_guides_start_profile(self) -> None:
        agents = TIER.read_plan(
            guide_text(
                wave(1, agent_line("Agent 1", "IMPL-1", "standard")),
                start_profile="promoted",
            )
        )
        self.assertEqual(agents[0].start_profile, "promoted")

    def test_an_explicit_starting_profile_on_the_agent_line_wins(self) -> None:
        agents = TIER.read_plan(
            guide_text(
                wave(
                    1,
                    agent_line(
                        "Agent 1",
                        "IMPL-1",
                        "standard",
                        extra=" — starting profile: promoted",
                    ),
                )
            )
        )
        self.assertEqual(agents[0].start_profile, "promoted")

    def test_only_an_exactly_bound_unreadable_line_reads_its_bound_cards(self) -> None:
        """v83 CR-01: an immutable consumer line, bound by digest, never by grammar."""

        bound = (
            "- **Agent 3 — Workstream B: catalogue** — IMPL-4, IMPL-5, IMPL-3, IMPL"
            "-6 (in this order) — files: `app/models/Mobile/`, `tests/unit/Mobile/`"
            ", `app/models/Reservation/Spa.php`, `app/models/FreeCapacity/Get.php`,"
            " `app/models/FreeCapacity.php` — complexity: L — reasoning: high (reso"
            "lved from standard+high; IMPL-4 and IMPL-6 pay the uplift, which keeps"
            " the shared `CompanyRows`/`CheckAvailability` edits in one ordered seq"
            "uence)"
        )
        digest = hashlib.sha256(bound.encode()).hexdigest()
        self.assertEqual(
            TIER.BOUND_AGENT_LINES,
            {digest: ("IMPL-4", "IMPL-5", "IMPL-3", "IMPL-6")},
        )
        self.assertEqual(
            TIER.read_plan(guide_text(wave(2, bound)))[0].cards,
            ("IMPL-4", "IMPL-5", "IMPL-3", "IMPL-6"),
        )
        # Negative control: one byte away from the bound line reads no cards.
        unbound = bound.replace("(in this order)", "(in this order!)")
        self.assertEqual(TIER.read_plan(guide_text(wave(2, unbound)))[0].cards, ())
        # A readable line is never replaced, even when its digest is bound.
        readable = agent_line("Agent 1", "IMPL-1", "high")
        digest = hashlib.sha256(readable.encode()).hexdigest()
        with patch.dict(TIER.BOUND_AGENT_LINES, {digest: ("IMPL-9",)}):
            agents = TIER.read_plan(guide_text(wave(1, readable)))
        self.assertEqual(agents[0].cards, ("IMPL-1",))


class MatrixFreedomTests(unittest.TestCase):
    """The module must carry no tier-to-coordinate mapping, in any form."""

    def source(self) -> str:
        return MODULE.read_text(encoding="utf-8")

    def string_constants(self) -> list[str]:
        tree = ast.parse(self.source())
        return [
            node.value
            for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, str)
        ]

    def test_the_module_names_no_vendor_model_string(self) -> None:
        source = self.source()
        for token in VENDOR_MODEL_TOKENS:
            self.assertIsNone(
                re.search(rf"\b{token}\b", source, re.IGNORECASE),
                msg=f"{MODULE} names the model family {token!r}",
            )

    def test_the_module_names_no_effort_value(self) -> None:
        source = self.source()
        for token in EFFORT_VALUES_OUTSIDE_THE_TIER_VOCABULARY:
            self.assertIsNone(
                re.search(rf"\b{token}\b", source, re.IGNORECASE),
                msg=f"{MODULE} names the effort value {token!r}",
            )

    def test_the_module_names_no_runtime_the_registry_enumerates(self) -> None:
        """The ``--runtime`` choices are read from the adapter registry itself."""

        source = self.source().casefold()
        for runtime in native_runtimes():
            self.assertNotIn(runtime.casefold(), source)

    def test_no_tier_word_is_a_key_of_any_mapping_in_the_module(self) -> None:
        tree = ast.parse(self.source())
        for node in ast.walk(tree):
            if not isinstance(node, ast.Dict):
                continue
            for key in node.keys:
                if isinstance(key, ast.Constant) and isinstance(key.value, str):
                    self.assertNotIn(
                        key.value,
                        TIER.TIER_WORDS,
                        msg="a tier used as a mapping key is the forbidden matrix",
                    )

    def test_the_runtime_choices_come_from_the_registry(self) -> None:
        parser = TIER._parser()
        runtime_action = next(
            action for action in parser._actions if action.dest == "runtime"
        )
        self.assertEqual(tuple(runtime_action.choices or ()), native_runtimes())


class DelegatedPreflightTests(unittest.TestCase):
    def catalogue(self) -> dict[str, Any]:
        return {
            "result": {
                "data": [
                    {
                        "model": "model-a",
                        "supportedReasoningEfforts": [
                            {"reasoningEffort": "effort-1"},
                            {"reasoningEffort": "effort-2"},
                        ],
                    }
                ],
                "nextCursor": None,
            }
        }

    def test_version_refusal_names_the_resolved_model_and_installed_version(
        self,
    ) -> None:
        with self.assertRaisesRegex(
            ValueError,
            "DELEGATED_MODEL_UNREACHABLE.*model-a.*codex-cli 0.151.0.*0.153.3",
        ):
            launch.codex_preflight(
                "codex-cli 0.151.0", self.catalogue(), "model-a", "effort-1"
            )

    def test_one_model_account_accepts_distinct_explicit_efforts(self) -> None:
        for effort in ("effort-1", "effort-2"):
            launch.codex_preflight(
                "codex-cli 0.153.3", self.catalogue(), "model-a", effort
            )
        for model, effort in (
            ("absent-model", "effort-1"),
            ("model-a", "absent-effort"),
        ):
            with (
                self.subTest(model=model, effort=effort),
                self.assertRaisesRegex(ValueError, "DELEGATED_MODEL_UNREACHABLE"),
            ):
                launch.codex_preflight(
                    "codex-cli 0.153.3", self.catalogue(), model, effort
                )

    def test_incomplete_or_malformed_inventory_never_proves_reachability(self) -> None:
        for catalogue in (
            {},
            {"data": [], "nextCursor": "another-page"},
            {"data": ["model-a"]},
        ):
            with self.subTest(catalogue=catalogue), self.assertRaises(ValueError):
                launch.codex_preflight(
                    "codex-cli 0.153.3", catalogue, "model-a", "effort-1"
                )

    def test_cli_checks_installed_version_without_launching_a_worker(self) -> None:
        from tests.test_codex_runtime import codex_runtime_fixture

        with tempfile.TemporaryDirectory() as directory:
            catalogue = Path(directory) / "models.json"
            catalogue.write_text(json.dumps(self.catalogue()))
            pages = Path(directory) / "live-pages.json"
            pages.write_text(json.dumps([self.catalogue()["result"]]))
            arguments = [
                "codex-preflight",
                "--catalogue",
                str(catalogue),
                "--model",
                "model-a",
                "--effort",
                "effort-1",
            ]
            for version, expected in (("0.151.0", 1), ("0.153.3", 0)):
                binary = codex_runtime_fixture(
                    Path(directory) / version, version=version
                )
                with (
                    patch.dict(
                        os.environ,
                        {
                            "PLUMBRULE_CODEX_BINARY": str(binary),
                            "CODEX_FIXTURE_PAGES": str(pages),
                        },
                    ),
                    redirect_stdout(io.StringIO()),
                    redirect_stderr(io.StringIO()),
                ):
                    self.assertEqual(launch.main(arguments), expected)
                methods = [
                    json.loads(line)["method"]
                    for line in (binary.parent / "fresh-messages.jsonl")
                    .read_text()
                    .splitlines()
                ]
                self.assertEqual(["initialize", "initialized", "model/list"], methods)

    def test_the_executor_recheck_reads_the_launcher_record_session(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            records = root / "records"
            records.mkdir()
            guide = delegated_round(root, records)

            def check() -> tuple[int, list[tuple[str, list[str]]]]:
                out = io.StringIO()
                with redirect_stdout(out), redirect_stderr(io.StringIO()):
                    status = TIER.main(
                        ["check", "--guide", str(guide), "--records", str(records)]
                        + ["--json"]
                    )
                rows = json.loads(out.getvalue())["rows"]
                return status, [(row["verdict"], row["notes"]) for row in rows]

            self.assertEqual(
                check(),
                (
                    TIER.EXIT_REFUSED,
                    [
                        (
                            TIER.REFUSED,
                            [
                                "EXECUTOR_CHOICE_INVALID: EXECUTOR_SESSION_UNREADABLE: "
                                "executor.jsonl names no session and its launcher "
                                "record executor.launcher.jsonl is absent"
                            ],
                        )
                    ],
                ),
            )
            # The starting session in the launcher record is sufficient, even
            # when its result includes the wrapper's launch marker.
            launch_call = json.loads(
                (records / TIER.LAUNCH_CALLS_FILENAME).read_text()
            )[0]
            launch_brief = (
                Path(launch_call["workflow_stages"][0]["brief"]).read_text().strip()
            )
            write_launcher(
                records,
                DELEGATED_SESSION,
                returned="wrapper started\nLAUNCH_DONE_RC=0",
            )
            self.assertEqual(check(), (TIER.EXIT_OK, [(TIER.AGREE, [])]))
            write_launcher(
                records,
                DELEGATED_SESSION,
                returned="wrapper started\nWAIT-RC=0",
                launch_command=f"{launch_brief} && python3 workflow_codex.py wait",
            )
            self.assertEqual(check(), (TIER.EXIT_OK, [(TIER.AGREE, [])]))
            write_launcher(records, DELEGATED_SESSION)
            self.assertEqual(check(), (TIER.EXIT_OK, [(TIER.AGREE, [])]))
            other = "99999999-8888-4777-8666-555555555555"
            write_launcher(records, other)
            self.assertEqual(
                check(),
                (
                    TIER.EXIT_REFUSED,
                    [
                        (
                            TIER.REFUSED,
                            [
                                "EXECUTOR_CHOICE_INVALID: EXECUTOR_INVOCATION_MISMATCH: "
                                f"the launch record belongs to session claude:{other}, "
                                f"not the act's claude-code:{DELEGATED_SESSION}; a new "
                                "cycle invocation needs a new operator act"
                            ],
                        )
                    ],
                ),
            )

    def test_comparison_does_not_claim_to_detect_unpinned_launches(self) -> None:
        import tools.tier_honouring as subject

        doc = " ".join(subject.__doc__.split())
        self.assertIn(
            "Historical native records alone cannot establish explicit pinning", doc
        )
        self.assertIn("actual launch arguments supply that evidence", doc)


class DelegatedStageEffortTests(TierHonouringFixture):
    """F-03: a session effort override replaced every requested effort unnoticed.

    The subject is the catalogue's own effort scale, so, like
    ``FamilyMinimumTests``, this class names a canonical identifier and the
    efforts the catalogue lists for it; it maps no tier to any of them.
    """

    MODEL = "claude-haiku-5-5"

    def reading(self, guide: Path) -> tuple[int, list[tuple[str, list[str]]]]:
        status, out, _ = self.run_cli(
            "check", "--guide", str(guide), "--records", str(self.records), "--json"
        )
        rows = json.loads(out)["rows"]
        return status, [(row["verdict"], row["notes"]) for row in rows]

    def override(self, value: str) -> None:
        (self.records / TIER.LAUNCH_INPUT_FILENAME).write_text(
            json.dumps(
                {"schema": "wave-launch-input-v1", "session_effort_override": value}
            )
        )

    def delegated(
        self,
        declared: str,
        recorded: str,
        roles: tuple[str, ...] = ("launcher", "integrator"),
        delivery: tuple[str, ...] = (),
    ) -> Path:
        """A delegated round whose launcher returned *delivery*; none ends it there."""

        guide = delegated_round(
            self.root,
            self.records,
            stages=[
                {
                    "role": role,
                    "model": self.MODEL,
                    "effort": declared,
                    "model_evidence": model_evidence(),
                }
                for role in roles
            ],
        )
        self.launcher(recorded, delivery)
        return guide

    def launcher(self, effort: str, delivery: tuple[str, ...] = ()) -> None:
        write_launcher(
            self.records,
            DELEGATED_SESSION,
            model=self.MODEL,
            effort=effort,
            returned=launcher_return(list(delivery)),
        )

    def ran(self, role: str) -> None:
        """The stage's own saved return: its pipeline's evidence that it ran."""

        (self.root / f"codex-A.{role}-return.txt").write_text(f"{role} return\n")

    def keep(self, role: str, effort: str) -> None:
        """The stage's own Workflow record, kept beside the executor's."""

        (self.records / f"executor.{role}.jsonl").write_text(
            "".join(
                json.dumps(row) + "\n"
                for row in native_records(model=self.MODEL, effort=effort)
            )
        )

    def native(self, declared: str, recorded: str) -> Path:
        guide = self.write_guide(wave(1, agent_line("Agent 1", "IMPL-1", "economy")))
        entry = self.declared("Agent 1", "one", "economy", self.MODEL, declared)
        # Fresh at the declaration's own instant, which `read_declaration` checks.
        entry["model_evidence"] = model_evidence(
            now=datetime(2026, 9, 4, 9, tzinfo=UTC).timestamp() * 1000
        )
        self.write_declaration([entry])
        self.write_record("one", model=self.MODEL, effort=recorded)
        return guide

    def test_a_stage_transcript_at_another_effort_is_a_mismatch(self) -> None:
        guide = self.delegated("low", "max")
        mismatch = (
            "STAGE_PAIR_MISMATCH: launcher stage record executor.launcher.jsonl "
            f"declared model={self.MODEL} effort=low, recorded model={self.MODEL} "
            "effort=max; the launch input's session_effort_override={} does not "
            "explain it"
        )
        self.assertEqual(
            self.reading(guide),
            (TIER.EXIT_MISMATCH, [(TIER.MISMATCH, [mismatch.format("none")])]),
        )
        self.override("max")
        self.assertEqual(
            self.reading(guide),
            (
                TIER.EXIT_OK,
                [
                    (
                        TIER.AGREE,
                        [
                            "launcher stage record executor.launcher.jsonl: effort "
                            "max above declared low, explained by the launch "
                            "input's session_effort_override"
                        ],
                    )
                ],
            ),
        )
        # An override that is not the recorded effort explains nothing.
        self.override("xhigh")
        self.assertEqual(
            self.reading(guide),
            (TIER.EXIT_MISMATCH, [(TIER.MISMATCH, [mismatch.format("xhigh")])]),
        )
        # A stage that ran at its declared pair needs no explanation at all.
        self.launcher("low")
        self.assertEqual(self.reading(guide), (TIER.EXIT_OK, [(TIER.AGREE, [])]))

    def test_a_native_writer_above_its_declared_effort_needs_a_recorded_override(
        self,
    ) -> None:
        guide = self.native("low", "max")
        declared = (
            f"declared model={self.MODEL} effort=low, launched model={self.MODEL} "
            "effort=max"
        )
        self.assertEqual(
            self.reading(guide), (TIER.EXIT_MISMATCH, [(TIER.MISMATCH, [declared])])
        )
        self.override("max")
        self.assertEqual(
            self.reading(guide),
            (
                TIER.EXIT_OK,
                [
                    (
                        TIER.AGREE,
                        [
                            "effort max above declared low, explained by the "
                            "launch input's session_effort_override"
                        ],
                    )
                ],
            ),
        )

    def test_an_effort_below_the_declaration_is_never_explained(self) -> None:
        guide = self.native("max", "low")
        self.override("low")
        self.assertEqual(
            self.reading(guide),
            (
                TIER.EXIT_MISMATCH,
                [
                    (
                        TIER.MISMATCH,
                        [
                            f"declared model={self.MODEL} effort=max, launched "
                            f"model={self.MODEL} effort=low",
                            "the launch input's session_effort_override=low does "
                            "not explain launched effort=low",
                        ],
                    )
                ],
            ),
        )
        self.records.joinpath("one.jsonl").unlink()
        self.records.joinpath(TIER.RESOLUTION_FILENAME).unlink()
        guide = self.delegated("max", "low")
        self.assertEqual(
            self.reading(guide)[1][0][0], TIER.MISMATCH, "a stage below its effort"
        )
        # A kept stage record that cannot be read is a refusal, never agreement.
        self.records.joinpath("executor.integrator.jsonl").write_text("not json\n")
        status, rows = self.reading(guide)
        self.assertEqual((status, rows[0][0]), (TIER.EXIT_REFUSED, TIER.REFUSED))
        self.assertTrue(
            rows[0][1][-1].startswith(
                "STAGE_RECORD_UNREADABLE: executor.integrator.jsonl: "
            ),
            rows[0][1],
        )

    def test_an_unkept_record_of_a_stage_that_ran_is_refused_by_name(self) -> None:
        guide = self.delegated("low", "low")
        self.ran("integrator")
        missing = (
            "STAGE_RECORD_MISSING: integrator stage record executor.integrator.jsonl "
            "was not kept; "
        )
        self.assertEqual(
            self.reading(guide),
            (
                TIER.EXIT_REFUSED,
                [
                    (
                        TIER.REFUSED,
                        [
                            missing + "its saved return codex-A.integrator-return.txt "
                            "shows the stage ran"
                        ],
                    )
                ],
            ),
        )
        # A run that cannot be read never shows that a stage did not run.
        resolution = self.records / TIER.RESOLUTION_FILENAME
        kept = resolution.read_text()
        absent = self.root / "absent.launch.json"
        for run, reason in (
            (None, "no pipeline run is kept at None"),
            (str(absent), f"no pipeline run is kept at {absent}"),
            (
                str(guide),
                "DELEGATED_EXECUTOR_INPUT: executor input must be named "
                "<prefix>.launch.json",
            ),
        ):
            declaration = json.loads(kept)
            declaration["agents"][0]["workflow_executor"] = run
            resolution.write_text(json.dumps(declaration))
            with self.subTest(run=run):
                self.assertEqual(
                    self.reading(guide),
                    (
                        TIER.EXIT_REFUSED,
                        [
                            (
                                TIER.REFUSED,
                                [
                                    missing
                                    + "nothing shows whether the stage ran: "
                                    + reason
                                ],
                            )
                        ],
                    ),
                )
        resolution.write_text(kept)
        self.keep("integrator", "low")
        self.assertEqual(self.reading(guide), (TIER.EXIT_OK, [(TIER.AGREE, [])]))
        # Every pipeline starts with its launcher, which started this executor.
        (self.records / "executor.launcher.jsonl").unlink()
        self.assertEqual(
            self.reading(guide),
            (
                TIER.EXIT_REFUSED,
                [
                    (
                        TIER.REFUSED,
                        [
                            "EXECUTOR_CHOICE_INVALID: EXECUTOR_SESSION_UNREADABLE: "
                            "executor.jsonl names no session and its launcher "
                            "record executor.launcher.jsonl is absent",
                            "STAGE_RECORD_MISSING: launcher stage record "
                            "executor.launcher.jsonl was not kept; the executor "
                            "record executor.jsonl shows the stage ran",
                        ],
                    )
                ],
            ),
        )

    STAGES = ("launcher", "integrator", "fix")

    def due(
        self, role: str, through: str = "fix", source: str = "executor.launcher.jsonl"
    ) -> str:
        return (
            f"STAGE_RECORD_MISSING: {role} stage record executor.{role}.jsonl was not "
            f"kept; the launcher return in {source} did not end the "
            f"pipeline with DELEGATED_NO_DELIVERY, so the stage was due through {through}"
        )

    def relay(self, returned: str) -> None:
        """The launcher stage's kept record, whose last turn returned *returned*."""

        write_launcher(
            self.records,
            DELEGATED_SESSION,
            model=self.MODEL,
            effort="low",
            returned=returned,
        )

    def publish(self, receipt: str) -> None:
        """The wrapper's published return: `.out` and the `.done` digest binding it."""

        data = receipt.encode()
        (self.root / "codex-A.out").write_bytes(data)
        (self.root / "codex-A.done").write_text(hashlib.sha256(data).hexdigest() + "\n")

    def resumed(self, first: str, through: str) -> None:
        """What `workflow_codex.py resume --from-role --through-role` renders."""

        (
            self.root / f"codex-A.resume-{first}-through-{through}.workflow.js"
        ).write_text("// resumed\n")

    def test_a_stage_the_pipeline_never_ran_stays_silent(self) -> None:
        guide = self.delegated("low", "low", roles=self.STAGES)
        # A launcher that returned DELEGATED_NO_DELIVERY ended its pipeline, so
        # only its own record is owed.
        self.assertEqual(self.reading(guide), (TIER.EXIT_OK, [(TIER.AGREE, [])]))
        # A delivering one resumed through `--through-role integrator` owed that
        # stage alone.
        self.launcher("low", ("delivered.txt",))
        self.resumed("integrator", "integrator")
        self.keep("integrator", "low")
        self.assertEqual(self.reading(guide), (TIER.EXIT_OK, [(TIER.AGREE, [])]))

    def test_a_delivering_launcher_owes_every_later_stage_record(self) -> None:
        # OP-35: with no later stage record and no saved return, a launcher whose
        # return delivered read `agree`, as if its pipeline had ended there. The
        # fix stage is owed only after a failed integrator re-measurement.
        guide = self.delegated("low", "low", roles=self.STAGES, delivery=("a.txt",))
        self.assertEqual(
            self.reading(guide),
            (TIER.EXIT_REFUSED, [(TIER.REFUSED, [self.due("integrator")])]),
        )
        # The run owes its stages through the furthest stage it was resumed to.
        self.resumed("launcher", "launcher")
        self.resumed("integrator", "integrator")
        self.assertEqual(
            self.reading(guide),
            (
                TIER.EXIT_REFUSED,
                [(TIER.REFUSED, [self.due("integrator", through="integrator")])],
            ),
        )
        self.keep("integrator", "low")
        self.assertEqual(self.reading(guide), (TIER.EXIT_OK, [(TIER.AGREE, [])]))

    def test_a_marker_after_a_javascript_line_terminator_owes_the_fix_stage(
        self,
    ) -> None:
        # IV-02: `Path.read_text` turns CR and CRLF into LF, so only U+2028 and
        # U+2029 tell the generated gate's line split from a plain LF split.
        from tools.delegated_routing import stage_due

        guide = self.delegated("low", "low", roles=self.STAGES, delivery=("a.txt",))
        self.keep("integrator", "low")
        returned = self.root / "codex-A.integrator-return.txt"
        run = str(self.root / "codex-A.launch.json")
        for name, separator in (
            ("U+2028", "\u2028"),
            ("U+2029", "\u2029"),
            ("CRLF", "\r\n"),
        ):
            with self.subTest(separator=name):
                returned.write_text(
                    f"row 2 missed{separator}REMEASUREMENT=FAIL{separator}",
                    encoding="utf-8",
                )
                self.assertEqual(
                    "the launcher return in executor.launcher.jsonl did not end the "
                    "pipeline with DELEGATED_NO_DELIVERY, so the stage was due through fix",
                    stage_due(self.records / "executor.jsonl", run, "fix"),
                )
                self.assertEqual(
                    self.reading(guide),
                    (TIER.EXIT_REFUSED, [(TIER.REFUSED, [self.due("fix")])]),
                )

    def test_the_fix_stage_is_owed_only_after_a_failed_remeasurement(self) -> None:
        guide = self.delegated("low", "low", roles=self.STAGES, delivery=("a.txt",))
        self.keep("integrator", "low")
        returned = self.root / "codex-A.integrator-return.txt"
        agree = (TIER.EXIT_OK, [(TIER.AGREE, [])])
        # No integrator return, a passing one and a marker inside a longer line
        # never start the fix stage, as in the generated pipeline.
        self.assertEqual(self.reading(guide), agree)
        for text in (
            "REMEASUREMENT=PASS\n",
            "all rows green\n",
            "was REMEASUREMENT=FAIL, now fine\n",
        ):
            returned.write_text(text)
            with self.subTest(returned=text):
                self.assertEqual(self.reading(guide), agree)
        # The pipeline reads lines as JavaScript does: a CRLF-ended marker counts.
        returned.write_text("row 2 missed\r\nREMEASUREMENT=FAIL\r\n")
        self.assertEqual(
            self.reading(guide),
            (TIER.EXIT_REFUSED, [(TIER.REFUSED, [self.due("fix")])]),
        )
        self.keep("fix", "low")
        self.assertEqual(self.reading(guide), agree)
        # A return that cannot be read never shows that the fix did not run.
        (self.records / "executor.fix.jsonl").unlink()
        returned.write_bytes(b"\xff\n")
        self.assertEqual(
            self.reading(guide),
            (
                TIER.EXIT_REFUSED,
                [
                    (
                        TIER.REFUSED,
                        [
                            "STAGE_RECORD_MISSING: fix stage record "
                            "executor.fix.jsonl was not kept; nothing shows whether "
                            "the stage ran: the saved integrator return "
                            "codex-A.integrator-return.txt is unreadable"
                        ],
                    )
                ],
            ),
        )

    def test_an_unreadable_launcher_return_never_shows_a_stage_did_not_run(
        self,
    ) -> None:
        guide = self.delegated("low", "low")
        launcher = self.records / "executor.launcher.jsonl"
        rows = [json.loads(line) for line in launcher.read_text().splitlines()]
        missing = (
            "STAGE_RECORD_MISSING: integrator stage record executor.integrator.jsonl was "
            "not kept; nothing shows whether the stage ran: the launcher record "
            "executor.launcher.jsonl "
        )
        # A launcher whose turn ended in a tool call holds no completed return.
        rows[-1]["message"]["stop_reason"] = "tool_use"
        launcher.write_text("".join(json.dumps(row) + "\n" for row in rows))
        self.assertEqual(
            self.reading(guide),
            (
                TIER.EXIT_REFUSED,
                [(TIER.REFUSED, [missing + "holds no completed return"])],
            ),
        )
        for damage, reason in (("not json\n", "is unreadable"), (None, "is absent")):
            if damage is None:
                launcher.unlink()
            else:
                launcher.write_text(damage)
            with self.subTest(reason=reason):
                status, read = self.reading(guide)
                self.assertEqual(
                    (status, read[0][0], read[0][1][-1]),
                    (TIER.EXIT_REFUSED, TIER.REFUSED, missing + reason),
                )

    def test_a_launcher_whose_executor_failed_ended_its_pipeline_there(self) -> None:
        # OP-35: each of these returns read as owing every later stage, though the
        # generated pipeline throws DELEGATED_EXECUTOR_FAILED at its launcher.
        guide = self.delegated("low", "low", roles=self.STAGES)
        # The pipeline reads a return's lines as JavaScript does: CRLF delivered.
        self.relay(launcher_return(["a.txt"]).replace("\n", "\r\n"))
        self.assertEqual(
            self.reading(guide),
            (
                TIER.EXIT_REFUSED,
                [(TIER.REFUSED, [self.due(role) for role in self.STAGES[1:2]])],
            ),
        )
        not_completed = (
            "CODEX-EXIT=NOT-COMPLETED\nWRAPPER-EXIT=NOT-COMPLETED\nCODEX-FINAL-BEGIN\n"
            "wrapper process 7 ended without publishing codex-A.done\nCODEX-FINAL-END\n"
        )
        for failed in (
            launcher_return(["a.txt"], exit_code="1", wrapper="1"),
            not_completed,
            launcher_return(["a.txt"], wrapper="1"),
        ):
            self.relay(failed)
            with self.subTest(returned=failed):
                self.assertEqual(
                    self.reading(guide), (TIER.EXIT_OK, [(TIER.AGREE, [])])
                )
        # After `rebind`, a resume of the run starts the stages it renders.
        self.resumed("integrator", "fix")
        resumed = (
            " stage record executor.{0}.jsonl was not kept; the launcher return in "
            "executor.launcher.jsonl ended the pipeline with DELEGATED_EXECUTOR_FAILED, "
            "but a resume of its run was rendered through fix, so the stage was due"
        )
        self.assertEqual(
            self.reading(guide),
            (
                TIER.EXIT_REFUSED,
                [
                    (
                        TIER.REFUSED,
                        [
                            "STAGE_RECORD_MISSING: " + role + resumed.format(role)
                            for role in ("integrator",)
                        ],
                    )
                ],
            ),
        )

    def test_a_reattached_launcher_is_judged_by_the_return_its_pipeline_ended_on(
        self,
    ) -> None:
        # OP-35: `retain` keeps a reattached launcher's first turn, which holds no
        # CODEX-EXIT, while its pipeline decided on a later attempt's return.
        guide = self.delegated("low", "low", roles=self.STAGES)
        self.relay("I will keep waiting")
        agree = (TIER.EXIT_OK, [(TIER.AGREE, [])])
        # Without a wrapper receipt no attempt could relay a CODEX-EXIT=0 return.
        self.assertEqual(self.reading(guide), agree)
        for receipt in (
            wrapper_receipt([]),
            wrapper_receipt(["a.txt"], exit_code="1", wrapper="1"),
        ):
            self.publish(receipt)
            with self.subTest(receipt=receipt):
                self.assertEqual(self.reading(guide), agree)
        self.publish(wrapper_receipt(["a.txt"]))
        self.assertEqual(
            self.reading(guide),
            (
                TIER.EXIT_REFUSED,
                [
                    (
                        TIER.REFUSED,
                        [
                            self.due(role, source="codex-A.out")
                            for role in self.STAGES[1:2]
                        ],
                    )
                ],
            ),
        )
        # The integrator saves the launcher return its pipeline went on with.
        for name in ("codex-A.out", "codex-A.done"):
            (self.root / name).unlink()
        (self.root / "codex-A.launcher-return.txt").write_text(
            launcher_return(["a.txt"])
        )
        self.assertEqual(
            self.reading(guide),
            (
                TIER.EXIT_REFUSED,
                [
                    (
                        TIER.REFUSED,
                        [
                            self.due(role, source="codex-A.launcher-return.txt")
                            for role in self.STAGES[1:2]
                        ],
                    )
                ],
            ),
        )

    def test_a_prose_codex_exit_line_is_not_a_header_line(self) -> None:
        # v69 CR-01: wave c23-16127-w1's launcher B led its relay with
        # `CODEX-EXIT=0 for workstream B …`. The pipeline's /^CODEX-EXIT=(\S+)$/gm
        # skipped that line and ran on; honouring counted it and refused the round.
        guide = self.delegated("low", "low", roles=self.STAGES, delivery=("a.txt",))
        prose = "CODEX-EXIT=0 for workstream A, its wait output is below, verbatim.\n\n"
        self.relay(prose + "```\n" + launcher_return(["a.txt"]))
        self.assertEqual(
            self.reading(guide),
            (TIER.EXIT_REFUSED, [(TIER.REFUSED, [self.due("integrator")])]),
        )
        self.keep("integrator", "low")
        self.assertEqual(self.reading(guide), (TIER.EXIT_OK, [(TIER.AGREE, [])]))
        # Prose alone holds no CODEX-EXIT, so the pipeline reattached its launcher
        # and the wrapper's published return decided.
        (self.records / "executor.integrator.jsonl").unlink()
        self.relay(prose)
        self.publish(wrapper_receipt(["a.txt"]))
        self.assertEqual(
            self.reading(guide),
            (
                TIER.EXIT_REFUSED,
                [(TIER.REFUSED, [self.due("integrator", source="codex-A.out")])],
            ),
        )

    def test_an_unreadable_deciding_return_never_shows_a_stage_did_not_run(
        self,
    ) -> None:
        guide = self.delegated("low", "low")
        unknown = (
            "STAGE_RECORD_MISSING: integrator stage record executor.integrator.jsonl was "
            "not kept; nothing shows whether the stage ran: "
        )
        kept = "the launcher return in executor.launcher.jsonl is incomplete: "
        # Returns the pipeline throws DELEGATED_RETURN_INCOMPLETE on.
        for returned, reason in (
            (
                launcher_return([]).replace("WRAPPER", "CODEX-EXIT=1\nWRAPPER"),
                kept + "it holds 2 CODEX-EXIT lines",
            ),
            (
                wrapper_receipt(["a.txt"]),
                kept + "it holds 0 CODEX-OUT-SHA256 and 1 CODEX-DELIVERY lines",
            ),
            (
                launcher_return([]).replace("=[]", "=[1]"),
                kept + "its CODEX-DELIVERY is no list of paths",
            ),
            (
                launcher_return([]).replace("=[]", "=["),
                kept + "its CODEX-DELIVERY is no list of paths",
            ),
        ):
            self.relay(returned)
            with self.subTest(returned=returned):
                self.assertEqual(
                    self.reading(guide),
                    (TIER.EXIT_REFUSED, [(TIER.REFUSED, [unknown + reason])]),
                )
        self.relay("I will keep waiting")
        receipt = "the wrapper receipt codex-A.out is unreadable: "
        self.publish(wrapper_receipt([]))
        (self.root / "codex-A.out").write_text(wrapper_receipt(["a.txt"]))
        self.assertEqual(
            self.reading(guide),
            (
                TIER.EXIT_REFUSED,
                [
                    (
                        TIER.REFUSED,
                        [
                            unknown
                            + receipt
                            + "DELEGATED_RETURN_INCOMPLETE: completion digest differs"
                        ],
                    )
                ],
            ),
        )
        (self.root / "codex-A.done").unlink()
        status, rows = self.reading(guide)
        self.assertEqual((status, rows[0][0]), (TIER.EXIT_REFUSED, TIER.REFUSED))
        self.assertTrue(rows[0][1][-1].startswith(unknown + receipt), rows[0][1])
        (self.root / "codex-A.out").unlink()
        saved = self.root / "codex-A.launcher-return.txt"
        for damage, reason in (
            (
                b"I will now wait.\n",
                "the launcher return in codex-A.launcher-return.txt is incomplete: "
                "it holds 0 CODEX-EXIT lines",
            ),
            (
                b"\xff\n",
                "the saved launcher return codex-A.launcher-return.txt is unreadable",
            ),
        ):
            saved.write_bytes(damage)
            with self.subTest(reason=reason):
                self.assertEqual(
                    self.reading(guide),
                    (TIER.EXIT_REFUSED, [(TIER.REFUSED, [unknown + reason])]),
                )


class DirectRunnerHonouringTests(TierHonouringFixture):
    """IMPL-3: a direct run's stages are honoured from its receipt, with no launcher."""

    MODEL = "claude-haiku-5-5"

    def direct(self, card: str = "OK") -> Path:
        """A direct round: integrator and fix stages, a delivering receipt for *card*."""

        guide = delegated_round(
            self.root,
            self.records,
            stages=[
                {
                    "role": role,
                    "model": self.MODEL,
                    "effort": "low",
                    "model_evidence": model_evidence(),
                }
                for role in ("integrator", "fix")
            ],
        )
        calls = self.records / TIER.LAUNCH_CALLS_FILENAME
        call = json.loads(calls.read_text())[0]
        call["workflow_stages"] = [
            {"role": role, "prompt": f"{role} stage"} for role in ("integrator", "fix")
        ]
        calls.write_text(json.dumps([call]))
        (self.root / "codex-A.launch.json").write_text(
            json.dumps({"cards": ["IMPL-1"], "runner": "direct"})
        )
        data = (
            'CODEX-EXIT=0\nCODEX-DELIVERY=["a.py"]\nWRAPPER-EXIT=0\n'
            f"CODEX-FINAL-BEGIN\nIMPL-1: {card}\nTerminal state: complete\n"
            "CODEX-FINAL-END\n"
        ).encode()
        (self.root / "codex-A.out").write_bytes(data)
        (self.root / "codex-A.done").write_text(hashlib.sha256(data).hexdigest() + "\n")
        return guide

    def keep(self, role: str, effort: str = "low") -> None:
        (self.records / f"executor.{role}.jsonl").write_text(
            "".join(
                json.dumps(row) + "\n"
                for row in native_records(model=self.MODEL, effort=effort)
            )
        )

    def reading(self, guide: Path) -> tuple[int, list[tuple[str, list[str]]]]:
        status, out, _ = self.run_cli(
            "check", "--guide", str(guide), "--records", str(self.records), "--json"
        )
        rows = json.loads(out)["rows"]
        return status, [(row["verdict"], row["notes"]) for row in rows]

    def test_only_a_historical_declaration_keeps_a_launcher_record_name(self) -> None:
        self.direct()
        direct = TIER.read_declaration(self.records / TIER.RESOLUTION_FILENAME)
        self.assertEqual(
            TIER.kept_records(direct),
            {"executor.integrator.jsonl", "executor.fix.jsonl"},
        )
        historical = TIER.Declaration(
            guide=direct.guide,
            declared_at=direct.declared_at,
            agents=tuple(
                TIER.DeclaredResolution(
                    **{**vars(agent), "entry": {**agent.entry, "workflow_stages": None}}
                )
                for agent in direct.agents
            ),
        )
        self.assertEqual(TIER.kept_records(historical), {"executor.launcher.jsonl"})

    def test_a_fix_not_due_passes(self) -> None:
        guide = self.direct()
        self.keep("integrator")
        self.assertEqual(self.reading(guide), (TIER.EXIT_OK, [(TIER.AGREE, [])]))

    def test_a_due_stage_record_that_was_not_kept_is_missing(self) -> None:
        due = (
            "STAGE_RECORD_MISSING: {0} stage record executor.{0}.jsonl was not "
            "kept; the launcher return in codex-A.out did not end the pipeline "
            "with DELEGATED_NO_DELIVERY, so the stage was due through fix"
        )
        guide = self.direct(card="FAILED")
        self.keep("integrator")
        self.assertEqual(
            self.reading(guide),
            (TIER.EXIT_REFUSED, [(TIER.REFUSED, [due.format("fix")])]),
        )
        # The absent integrator record also leaves the act's session unproven.
        self.records.joinpath("executor.integrator.jsonl").unlink()
        unproven = (
            "EXECUTOR_CHOICE_INVALID: EXECUTOR_SESSION_UNREADABLE: executor.jsonl "
            "names no session and its integrator record executor.integrator.jsonl "
            "is absent"
        )
        self.assertEqual(
            self.reading(guide),
            (
                TIER.EXIT_REFUSED,
                [
                    (
                        TIER.REFUSED,
                        [unproven, due.format("integrator"), due.format("fix")],
                    )
                ],
            ),
        )

    def test_a_kept_stage_at_another_pair_is_a_mismatch(self) -> None:
        guide = self.direct()
        self.keep("integrator", effort="max")
        self.assertEqual(
            self.reading(guide),
            (
                TIER.EXIT_MISMATCH,
                [
                    (
                        TIER.MISMATCH,
                        [
                            "STAGE_PAIR_MISMATCH: integrator stage record "
                            f"executor.integrator.jsonl declared model={self.MODEL} "
                            f"effort=low, recorded model={self.MODEL} effort=max; "
                            "the launch input's session_effort_override=none does "
                            "not explain it"
                        ],
                    )
                ],
            ),
        )


class ClearedFixStageHonouringTests(TierHonouringFixture):
    """B-8 OP-01: a `FAILED` card a clean re-measurement cleared owes no `fix` record."""

    MODEL = DirectRunnerHonouringTests.MODEL
    direct = DirectRunnerHonouringTests.direct
    keep = DirectRunnerHonouringTests.keep
    reading = DirectRunnerHonouringTests.reading

    def remeasured(self, returned: str) -> None:
        (self.root / "codex-A.integrator-return.txt").write_text(returned)
        (self.root / "codex-A.integration.md").write_text(
            "| Card | Kind | Command / reason | Exit | Observed | Commit | Measured at |\n"
            "|---|---|---|---|---|---|---|\n"
            "| IMPL-1 | test | ps -p 1 | 0 | PASS | c | c |\n"
        )

    def test_a_cleared_failure_needs_no_fix_record_until_the_remeasurement_fails(
        self,
    ) -> None:
        guide = self.direct(card="FAILED — the sandbox refused `ps`")
        self.keep("integrator")
        self.remeasured("re-ran ps\nREMEASUREMENT=PASS\n")
        self.assertEqual(self.reading(guide), (TIER.EXIT_OK, [(TIER.AGREE, [])]))
        self.remeasured("re-ran ps\nREMEASUREMENT=FAIL\n")
        self.assertEqual(
            self.reading(guide),
            (
                TIER.EXIT_REFUSED,
                [
                    (
                        TIER.REFUSED,
                        [
                            "STAGE_RECORD_MISSING: fix stage record executor.fix.jsonl "
                            "was not kept; the launcher return in codex-A.out did not "
                            "end the pipeline with DELEGATED_NO_DELIVERY, so the stage "
                            "was due through fix"
                        ],
                    )
                ],
            ),
        )


if __name__ == "__main__":  # pragma: no cover - direct invocation
    unittest.main()
