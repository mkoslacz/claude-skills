"""Real launch reservations bound extra passes and survive fresh processes."""

from __future__ import annotations

import contextlib
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from tests.claude_model_fixture import evidence as model_evidence, write_cache
from unittest.mock import patch

from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tools import inner_redispatch as budget
from tools import round_evidence, wave_driver, codex_wave


class RedispatchFixture(unittest.TestCase):
    """One repository with a guide, its cycle plan and an execution ledger."""

    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        models = tempfile.TemporaryDirectory()
        self.addCleanup(models.cleanup)
        self.model_catalogue = write_cache(Path(models.name) / "models.json")
        self.git("init", "-q")
        self.git("config", "user.name", "fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.guide = self.root / "guide.md"
        self.guide.write_text(
            "**Parent cycle:** `cycle.md`\n**Start profile:** default\n\n"
            "## Execution plan\n\n"
            "### Guide execution wave 1 (parallel)\n"
            "- **Agent 1 — Workstream X: first** — IMPL-1 — files: `a.py` — complexity: M — reasoning: high\n"
            "### Guide execution wave 2 (parallel)\n"
            "- **Agent 2 — Workstream Y: second** — IMPL-2 — files: `b.py` — complexity: M — reasoning: high\n"
            "### Guide execution wave 3 (sequential) — Integration\n"
        )
        self.ledger = self.root / "ledger.md"
        self.ledger.write_text("# Ledger\n\n**Cycle plan:** `cycle.md`\n")
        (self.root / "cycle.md").write_text("# cycle\n")
        self.commit()
        self.serial = 0

    def git(self, *args: str) -> str:
        return subprocess.check_output(
            ["git", "-C", str(self.root), *args], text=True
        ).strip()

    def commit(self) -> None:
        self.git("add", "-A")
        self.git("commit", "-qm", "fixture")

    def request(
        self, kind: str = "planned", cycle: int = 0, **overrides: object
    ) -> dict[str, object]:
        self.serial += 1
        return {
            "record": "ledger.md",
            "feedback": "initial",
            "kind": kind,
            "cycle": cycle,
            "dispatch": f"batch-{self.serial}",
            **overrides,
        }

    def hunt_brief(self, request: dict[str, object]) -> dict[str, object]:
        """A structurally complete `hunt-brief-v1` bound to *request*."""

        return {
            "schema": "hunt-brief-v1",
            "agents": [
                {
                    "agent": "hunter A",
                    "responsibility": "parser defects",
                    "surfaces": ["src/parser.py"],
                },
                {
                    "agent": "hunter B",
                    "responsibility": "evidence identity",
                    "surfaces": ["src/evidence/"],
                },
            ],
            "prior_evidence": [
                {
                    "ref": f"guide.md@{self.git('rev-parse', 'HEAD')}",
                    "established": "the planned cards and their files",
                }
            ],
            "stop_rule": "stop a class at one minimal repro and its bounding neighbour",
            "remeasure_rule": "re-measure an unchanged case only with a named reason",
            "cost": {"record": request["record"], "dispatch": request["dispatch"]},
        }

    def hunt(
        self, instruction: str = "/redo-code-review guide.md", cycle: int = 1
    ) -> dict[str, object]:
        """Protected hunt metadata whose envelope carries a matching brief."""

        request = self.request("hunt", cycle)
        return {
            "protected_dispatch": {
                "root": str(self.root),
                "instruction": instruction,
                "source_paths": ["guide.md"],
                "envelope": {"hunt_brief": self.hunt_brief(request)},
            },
            "execution_budget": request,
        }

    def admit(
        self,
        request: object,
        *,
        wave: int = 1,
        agents: tuple[str, ...] = ("Agent 1",),
        reserve: bool = True,
    ) -> dict[str, object]:
        return budget.admit(
            root=self.root,
            guide=self.guide,
            wave=wave,
            agents=agents,
            request=request,
            reserve=reserve,
        )

    def prepared_wave_run(
        self, request: dict[str, object], *, native_record: bool
    ) -> tuple[Path, str]:
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        home_path = Path(home.name)
        run_id = f"run-{request['dispatch']}"
        run_dir = home_path / ".local/share/plumbrule/waves" / run_id
        records = run_dir / "records"
        records.mkdir(parents=True)
        calls_path = run_dir / "calls.json"
        record_path = records / "agent-1.jsonl"
        calls_path.write_text(
            json.dumps(
                [
                    {
                        "agent": "Agent 1",
                        "execution_budget": request,
                        "record": str(record_path),
                    }
                ]
            )
        )
        (run_dir / "launch-input.json").write_text(
            json.dumps(
                {
                    "schema": "wave-launch-input-v1",
                    "guide": self.guide.relative_to(self.root).as_posix(),
                    "wave": 1,
                    "run_id": run_id,
                    "root": str(self.root.resolve()),
                    "calls": str(calls_path.resolve()),
                }
            )
        )
        if native_record:
            record_path.write_text("native launch record\n")
        return home_path, run_id


class InnerRedispatchTests(RedispatchFixture):
    def recovery_request(self) -> dict[str, object]:
        directory = self.root / "docs/impl-guides"
        directory.mkdir(parents=True)
        self.guide = self.guide.rename(directory / "guide.md")
        self.commit()
        self.admit(self.request())
        self.admit(self.request("repair", 1))
        text = self.ledger.read_text()
        self.ledger.write_text(
            text.replace(
                budget.HEADING,
                "| Iter | Delivery round | Phase | Current guide |\n"
                "|---|---|---|---|\n| 1 | 1 | implementation | `docs/impl-guides/guide.md` |\n\n"
                + budget.HEADING,
            )
        )
        report = self.root / "pending-impl-report-20261001-0800.md"
        report.write_text(
            "# Implementation\n\n**Source:** `docs/impl-guides/guide.md`, `none`\n\n"
            "## Card results\n\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            "| `docs/impl-guides/guide.md#IMPL-1` | failed | focused failure |\n"
        )
        self.commit()
        native_dir = tempfile.TemporaryDirectory()
        self.addCleanup(native_dir.cleanup)
        native = Path(native_dir.name) / "parent.jsonl"
        native.write_text(
            "\n".join(
                json.dumps(row)
                for row in [
                    {"type": "session_meta", "payload": {"id": "parent"}},
                    {
                        "type": "response_item",
                        "timestamp": "2026-10-01T06:51:05Z",
                        "payload": {
                            "id": "user-1",
                            "role": "user",
                            "type": "message",
                            "content": [
                                {
                                    "type": "input_text",
                                    "text": "Add two repair rounds and continue.",
                                }
                            ],
                        },
                    },
                ]
            )
            + "\n"
        )
        return {
            "record": "ledger.md",
            "feedback": "initial",
            "additional": 2,
            "report": report.name + "@" + self.git("rev-parse", "HEAD"),
            "native": str(native),
            "message": "user-1",
        }

    def test_a_trailing_observation_correction_keeps_its_bytes_beside_a_new_row(
        self,
    ) -> None:
        # `observation_correction` appends its block after the cost table; a later
        # reservation lands inside the table and leaves that block byte-identical.
        self.admit(self.request())
        self.commit()
        correction = (
            "\n" + budget.CORRECTION_HEADING + '\n\n```json\n{"iteration": 1}\n```\n'
        )
        self.ledger.write_text(self.ledger.read_text() + correction)
        self.commit()
        table = self.ledger.read_text()[: -len(correction)]
        admitted = self.admit(self.request("repair", 1))
        rows = budget._rows(self.ledger.read_text())
        self.assertEqual(len(rows), 2)
        self.assertEqual(
            self.ledger.read_text(),
            table.rstrip() + "\n| " + " | ".join(rows[1]) + " |\n" + correction,
        )
        self.assertEqual(admitted["event"]["id"], rows[1][-1])
        self.assertEqual(budget.pending_records(self.root), ("ledger.md",))
        self.commit()
        self.ledger.write_text(self.ledger.read_text() + "\n## Other notes\n\nprose\n")
        self.commit()
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "cost section must end the execution record"
        ):
            self.admit(self.request(), wave=2, agents=("Agent 2",))

    def test_operator_grant_adds_two_cycles_without_rewriting_spent_cost_or_guide(
        self,
    ) -> None:
        request = self.recovery_request()
        old_rows = budget._rows(self.ledger.read_text())
        old_guide = self.guide.read_bytes()
        with self.assertRaisesRegex(budget.InnerRedispatchError, "already spent"):
            self.admit(self.request("repair", 2))
        request_file = Path(str(request["native"])).parent / "grant.json"
        request_file.write_text(json.dumps(request))
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            status = budget.main(
                [
                    "--root",
                    str(self.root),
                    "--guide",
                    str(self.guide),
                    "--amend-request",
                    str(request_file),
                ]
            )
        self.assertEqual(status, 0)
        grant = json.loads(stdout.getvalue())
        self.assertEqual(grant["effective_limit"], 3)
        self.assertFalse(grant["reserved"])
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "commit the operator amendment"
        ):
            self.admit(self.request("repair", 2))
        self.commit()
        for cycle in (2, 3):
            admitted = self.admit(self.request("repair", cycle))
            self.assertEqual(admitted["limit"], 3)
            self.assertEqual(budget.pending_records(self.root), ("ledger.md",))
            self.commit()
        with self.assertRaisesRegex(budget.InnerRedispatchError, "exceeds 3/3"):
            self.admit(self.request("repair", 4))
        self.assertEqual(budget._rows(self.ledger.read_text())[:2], old_rows)
        self.assertEqual(
            {row[2] for row in budget._rows(self.ledger.read_text())}, {"1"}
        )
        self.assertEqual(self.guide.read_bytes(), old_guide)
        with self.assertRaisesRegex(budget.InnerRedispatchError, "already used"):
            budget.amend(root=self.root, guide=self.guide, request=request)

    def test_extension_cannot_restart_planned_work_or_cross_verification(self) -> None:
        request = self.recovery_request()
        budget.amend(root=self.root, guide=self.guide, request=request)
        self.commit()
        with self.assertRaisesRegex(budget.InnerRedispatchError, "cannot restart"):
            self.admit(self.request(), wave=2, agents=("Agent 2",))
        verification = (
            self.root / "docs/impl-guides/pending-verify-report-20261001-0900.md"
        )
        verification.write_text(
            "# Verification\n\n**Source:** `docs/impl-guides/guide.md`, `pending-impl-report-20261001-0800.md`, `none`\n"
        )
        self.commit()
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "already has a verification"
        ):
            self.admit(self.request("repair", 2))

    def test_amendment_requires_original_user_and_exact_failed_report(self) -> None:
        request = self.recovery_request()
        original = self.ledger.read_bytes()
        for change, message in (
            ({"message": "unknown"}, "original native user"),
            ({"additional": True}, "pending initial"),
            ({"additional": 9}, "within 0 through 9"),
            (
                {
                    "report": "docs/impl-guides/guide.md@"
                    + self.git("rev-parse", "HEAD")
                },
                "failed implementation report",
            ),
            ({"feedback": "foreign.md"}, "pending initial"),
        ):
            with (
                self.subTest(change=change),
                self.assertRaisesRegex(budget.InnerRedispatchError, message),
            ):
                budget.amend(
                    root=self.root, guide=self.guide, request={**request, **change}
                )
        native = Path(str(request["native"]))
        native.write_text(
            native.read_text().replace('"role": "user"', '"role": "assistant"')
        )
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "original native user"
        ):
            budget.amend(root=self.root, guide=self.guide, request=request)
        self.assertEqual(self.ledger.read_bytes(), original)

    def test_operator_amendment_accepts_a_claude_code_native_user_message(self) -> None:
        request = self.recovery_request()
        session_id = "claude-parent-session"
        native = Path(str(request["native"])).with_name("claude.jsonl")
        native.write_text(
            "\n".join(
                json.dumps(row)
                for row in (
                    {
                        "type": "assistant",
                        "sessionId": session_id,
                        "uuid": "assistant-1",
                        "message": {
                            "role": "assistant",
                            "content": [{"type": "text", "text": "ack"}],
                        },
                    },
                    {
                        "type": "user",
                        "sessionId": session_id,
                        "uuid": "claude-user-1",
                        "message": {
                            "role": "user",
                            "content": [
                                {
                                    "type": "text",
                                    "text": "Add two repair rounds and continue.",
                                }
                            ],
                        },
                    },
                )
            )
            + "\n"
        )
        request["native"] = str(native)
        request["message"] = "claude-user-1"
        with patch.dict("os.environ", {"CLAUDE_CODE_SESSION_ID": session_id}):
            result = budget.amend(root=self.root, guide=self.guide, request=request)
        self.assertEqual(result["effective_limit"], 3)
        self.assertEqual(result["reserved"], False)
        self.assertEqual(
            budget._amendments(self.ledger.read_text())[0][9], "claude-user-1"
        )

    def test_claude_code_operator_message_from_another_session_is_refused(self) -> None:
        request = self.recovery_request()
        original = self.ledger.read_bytes()
        native = Path(str(request["native"])).with_name("claude-other.jsonl")
        native.write_text(
            json.dumps(
                {
                    "type": "user",
                    "sessionId": "another-session",
                    "uuid": "claude-user-1",
                    "message": {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "Add two repair rounds and continue.",
                            }
                        ],
                    },
                }
            )
            + "\n"
        )
        request["native"] = str(native)
        request["message"] = "claude-user-1"
        with (
            patch.dict("os.environ", {"CLAUDE_CODE_SESSION_ID": "current-session"}),
            self.assertRaisesRegex(budget.InnerRedispatchError, "another session"),
        ):
            budget.amend(root=self.root, guide=self.guide, request=request)
        self.assertEqual(self.ledger.read_bytes(), original)

    def test_extension_detects_removed_cost_and_cannot_refund_a_reserved_cycle(
        self,
    ) -> None:
        request = self.recovery_request()
        budget.amend(root=self.root, guide=self.guide, request=request)
        self.commit()
        reserved = self.request("repair", 2)
        self.admit(reserved)
        with self.assertRaisesRegex(budget.InnerRedispatchError, "already reserved"):
            self.admit(reserved)
        self.ledger.write_text(self.git("show", "HEAD:ledger.md") + "\n")
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "indexed cost reservation"
        ):
            self.admit(self.request("repair", 2))
        self.git("restore", "--source=HEAD", "--staged", "--worktree", "ledger.md")
        text = self.ledger.read_text()
        cost = budget._rows(text)[1]
        self.ledger.write_text(text.replace("| " + " | ".join(cost) + " |\n", ""))
        self.commit()
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "retained cost history"
        ):
            self.admit(self.request("repair", 2))

    def test_planned_waves_and_integration_do_not_consume_extra_cycles(self) -> None:
        self.assertEqual(self.admit(self.request())["used"], 0)
        self.assertEqual(
            self.admit(self.request(), wave=2, agents=("Agent 2",))["used"], 0
        )
        self.assertEqual(
            self.admit(self.request("integration"), wave=3, agents=("integration",))[
                "used"
            ],
            0,
        )
        self.assertEqual(len(budget._rows(self.ledger.read_text())), 3)

    def test_one_extra_hunt_repair_then_boundary_refuses_a_fresh_process(self) -> None:
        self.admit(self.request())
        self.admit(self.request("hunt", 1), agents=("whole-scope-hunt",))
        accepted = self.admit(self.request("repair", 1))
        self.assertEqual((accepted["used"], accepted["limit"]), (1, 1))
        self.commit()
        request = self.root / "request.json"
        cap = self.request("hunt", 2)
        request.write_text(json.dumps(cap))
        brief = self.root / "brief.json"
        brief.write_text(json.dumps(self.hunt_brief(cap)))
        result = subprocess.run(
            [
                "python3",
                str(Path(budget.__file__)),
                "--root",
                str(self.root),
                "--guide",
                str(self.guide),
                "--wave",
                "1",
                "--agent",
                "whole-scope-hunt",
                "--request",
                str(request),
                "--reserve",
                "--hunt-brief",
                str(brief),
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertEqual(
            result.stderr.strip(),
            "INNER_REDISPATCH BLOCKED: extra cycle 2 exceeds 1/1 spent; "
            "extra launch denied. Formal-verifier readiness is not established by "
            "this launch input. Next: existing draft report preflight and "
            "before-verifier readiness; only a passing result admits formal impl-verify",
        )
        self.assertEqual(len(budget._rows(self.ledger.read_text())), 3)

    def test_repair_without_hunt_still_consumes_cycle_and_second_batch_refuses(
        self,
    ) -> None:
        self.admit(self.request("repair", 1))
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "repeated hunt/repair"
        ):
            self.admit(self.request("repair", 1))
        with self.assertRaisesRegex(budget.InnerRedispatchError, "hunt after repair"):
            self.admit(self.request("hunt", 1))

    def test_relabeling_repeated_work_as_planned_and_integration_refuses(self) -> None:
        self.admit(self.request())
        for request, message in (
            (self.request(), "repeated planned"),
            (self.request("planned", 1), "repeated planned"),
            (self.request("integration"), "planned checkpoint"),
        ):
            with (
                self.subTest(request=request),
                self.assertRaisesRegex(budget.InnerRedispatchError, message),
            ):
                self.admit(request)

    def test_fresh_batch_id_or_ledger_truncation_does_not_restore_budget(self) -> None:
        self.admit(self.request("repair", 1))
        self.commit()
        self.ledger.write_text("# Ledger\n\n**Cycle plan:** `cycle.md`\n")
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "reservation was removed"
        ):
            self.admit(self.request())

    def test_limit_is_explicit_finite_and_frozen_for_attempt(self) -> None:
        for raw in ("-1", "10", "forever", "1.0"):
            with self.subTest(raw=raw), self.assertRaises(budget.InnerRedispatchError):
                budget.limit_from_plan(
                    "## Execution plan\n**Internal redispatch limit:** " + raw
                )
        self.guide.write_text(
            self.guide.read_text().replace(
                "## Execution plan",
                "## Execution plan\n**Internal redispatch limit:** 2",
            )
        )
        with self.assertRaisesRegex(budget.InnerRedispatchError, "committed plan"):
            self.admit(self.request())
        self.commit()
        self.admit(self.request("repair", 1))
        self.admit(self.request("repair", 2))
        with self.assertRaisesRegex(budget.InnerRedispatchError, "exceeds 2/2"):
            self.admit(self.request("repair", 3))
        self.guide.write_text(
            self.guide.read_text().replace("limit:** 2", "limit:** 3")
        )
        self.commit()
        with self.assertRaisesRegex(budget.InnerRedispatchError, "limit changed"):
            self.admit(self.request("repair", 3))

    def test_zero_limit_and_dry_preflight(self) -> None:
        self.guide.write_text(
            self.guide.read_text().replace(
                "## Execution plan",
                "## Execution plan\n**Internal redispatch limit:** 0",
            )
        )
        self.commit()
        before = self.ledger.read_bytes()
        self.assertFalse(self.admit(self.request(), reserve=False)["reserved"])
        self.assertEqual(before, self.ledger.read_bytes())
        with self.assertRaisesRegex(budget.InnerRedispatchError, "exceeds 0/0"):
            self.admit(self.request("hunt", 1))

    def test_repeat_dispatch_and_cost_event_tamper_refuse(self) -> None:
        request = self.request()
        result = self.admit(request)
        self.assertEqual(result["event"]["kind"], "launch")
        with self.assertRaisesRegex(budget.InnerRedispatchError, "already reserved"):
            self.admit(request)
        self.ledger.write_text(
            self.ledger.read_text().replace("| planned |", "| repair |")
        )
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "changed execution cost"
        ):
            self.admit(self.request())

    def test_an_unlaunched_planned_reservation_relaunches_without_spending_a_repair_cycle(
        self,
    ) -> None:
        original = self.request()
        self.admit(original)
        self.commit()
        home, run_id = self.prepared_wave_run(original, native_record=False)
        relaunched = self.request()
        with patch.object(Path, "home", return_value=home):
            result = self.admit(relaunched)
        self.assertEqual(result["used"], 0)
        self.assertEqual(len(budget._rows(self.ledger.read_text())), 2)
        self.assertEqual(
            result["abandoned"],
            [
                {
                    "dispatch": original["dispatch"],
                    "run_id": run_id,
                    "reason": budget.ABANDONMENT_REASON,
                }
            ],
        )
        abandonment = budget._abandonments(self.ledger.read_text())[0]
        self.assertEqual(
            abandonment[0:4],
            (
                original["dispatch"],
                relaunched["dispatch"],
                run_id,
                budget.ABANDONMENT_REASON,
            ),
        )
        self.assertEqual(budget.pending_records(self.root), ("ledger.md",))

    def test_a_launched_planned_reservation_cannot_be_relaunched_for_free(self) -> None:
        original = self.request()
        self.admit(original)
        self.commit()
        home, _ = self.prepared_wave_run(original, native_record=True)
        before = self.ledger.read_bytes()
        with (
            patch.object(Path, "home", return_value=home),
            self.assertRaisesRegex(
                budget.InnerRedispatchError, "repeated planned work"
            ),
        ):
            self.admit(self.request())
        self.assertEqual(self.ledger.read_bytes(), before)
        self.assertEqual(len(budget._rows(self.ledger.read_text())), 1)

    def test_nonconsecutive_cycle_and_wrong_wave_owner_refuse(self) -> None:
        for req, agents, pattern in (
            (self.request("hunt", 3), ("hunt",), "consecutive"),
            (self.request(), ("unknown",), "planned wave"),
            (self.request("integration", 1), ("integration",), "current cycle"),
        ):
            with (
                self.subTest(req=req),
                self.assertRaisesRegex(budget.InnerRedispatchError, pattern),
            ):
                self.admit(
                    req, wave=3 if req["kind"] == "integration" else 1, agents=agents
                )

    def test_bad_request_paths_and_scope_fail_closed(self) -> None:
        cases = [
            None,
            {},
            self.request(record="../ledger.md"),
            self.request(record="/tmp/ledger.md"),
            self.request(record="ledger.txt"),
            self.request(record="no.md"),
            self.request(feedback="not-committed.md"),
            self.request(kind="local"),
            self.request(cycle=True),
            self.request(dispatch="bad\nname"),
        ]
        for req in cases:
            with self.subTest(req=req), self.assertRaises(budget.InnerRedispatchError):
                self.admit(req)
        self.ledger.write_text("# foreign ledger\n**Cycle plan:** `other.md`\n")
        self.commit()
        with self.assertRaisesRegex(budget.InnerRedispatchError, "another cycle"):
            self.admit(self.request())

    def test_cycle_ledger_scan_ignores_unrelated_duplicate_cycle_plans_in_each_tree(
        self,
    ) -> None:
        unrelated = (
            "# Historical ledger\n"
            "**Cycle plan:** `old-a.md`\n"
            "**Cycle plan:** `old-b.md`\n"
        )
        head_history = self.root / "historical-head-ledger.md"
        head_history.write_text(unrelated)
        self.commit()

        index_history = self.root / "historical-index-ledger.md"
        index_history.write_text(unrelated)
        self.git("add", "--", index_history.name)
        worktree_history = self.root / "historical-worktree-ledger.md"
        worktree_history.write_text(unrelated)

        for tree in budget.LEDGER_TREES:
            with self.subTest(tree=tree):
                self.assertEqual(
                    budget.cycle_ledgers(self.root, "cycle.md", tree=tree),
                    ("ledger.md",),
                )

    def test_cycle_ledger_scan_rejects_duplicate_cycle_plans_claiming_parent_in_each_tree(
        self,
    ) -> None:
        unrelated = (
            "# Historical ledger\n"
            "**Cycle plan:** `old-a.md`\n"
            "**Cycle plan:** `old-b.md`\n"
        )
        claiming = (
            "# Historical ledger\n"
            "**Cycle plan:** `old-a.md`\n"
            "**Cycle plan:** `cycle.md`\n"
        )

        head_history = self.root / "historical-head-ledger.md"
        head_history.write_text(claiming)
        self.commit()
        with self.assertRaisesRegex(budget.InnerRedispatchError, "repeated Cycle plan"):
            budget.cycle_ledgers(self.root, "cycle.md", tree="HEAD")

        head_history.write_text(unrelated)
        self.commit()
        index_history = self.root / "historical-index-ledger.md"
        index_history.write_text(claiming)
        self.git("add", "--", index_history.name)
        with self.assertRaisesRegex(budget.InnerRedispatchError, "repeated Cycle plan"):
            budget.cycle_ledgers(self.root, "cycle.md", tree="index")

        index_history.write_text(unrelated)
        self.git("add", "--", index_history.name)
        worktree_history = self.root / "historical-worktree-ledger.md"
        worktree_history.write_text(claiming)
        with self.assertRaisesRegex(budget.InnerRedispatchError, "repeated Cycle plan"):
            budget.cycle_ledgers(self.root, "cycle.md", tree="worktree")

    def test_declare_reserves_and_refuses_before_output_for_extra_launch(self) -> None:
        call = {
            "agent": "Agent 1",
            "runtime": "claude",
            "model_evidence": model_evidence(),
            "record": "worker.jsonl",
            "arguments": {"model": "claude-opus-5-5", "effort": "max"},
            "execution_budget": self.request("repair", 1),
        }
        round_evidence.declare(self.guide, 1, [call], self.root / "declaration.json")
        call["execution_budget"] = self.request("repair", 2)
        with self.assertRaisesRegex(round_evidence.RoundEvidenceError, "exceeds 1/1"):
            round_evidence.declare(self.guide, 1, [call], self.root / "refused.json")
        self.assertFalse((self.root / "refused.json").exists())

    def test_declare_requires_context_and_does_not_accept_writer_as_hunt(self) -> None:
        call = {
            "agent": "Agent 1",
            "runtime": "claude",
            "model_evidence": model_evidence(),
            "record": "worker.jsonl",
            "arguments": {"model": "claude-opus-5-5", "effort": "max"},
        }
        for req, pattern in (
            (None, "needs exact execution_budget"),
            (self.request("hunt", 1), "card writers require"),
            (self.request(feedback="other.md"), "feedback differs"),
        ):
            call["execution_budget"] = req
            with (
                self.subTest(req=req),
                self.assertRaisesRegex(round_evidence.RoundEvidenceError, pattern),
            ):
                round_evidence.declare(
                    self.guide, 1, [call], self.root / "refused.json"
                )

    def test_native_prepare_refuses_before_creating_run_directory(self) -> None:
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "needs exact execution_budget"
        ):
            wave_driver.prepare(
                claude_catalogue=self.model_catalogue,
                root=self.root,
                guide=self.guide,
                wave=1,
                base=self.git("rev-parse", "HEAD"),
                records_root=self.root / "runs",
                run_id="new-session",
            )
        self.assertFalse((self.root / "runs").exists())

    def test_standalone_native_prepare_declares_without_an_execution_record(
        self,
    ) -> None:
        from tests.test_wave_driver import LAUNCHABLE_GUIDE

        runs = tempfile.TemporaryDirectory()
        self.addCleanup(runs.cleanup)
        self.ledger.unlink()
        (self.root / "cycle.md").unlink()
        for index, parent in enumerate((None, "none", "none — standalone goal")):
            with self.subTest(parent=parent):
                self.guide.write_text(
                    (f"**Parent cycle:** {parent}\n\n" if parent else "")
                    + LAUNCHABLE_GUIDE.replace(
                        "## Execution plan",
                        "## Execution plan\n\n**Internal redispatch limit:** 1",
                    )
                )
                self.commit()
                prepared = wave_driver.prepare(
                    claude_catalogue=self.model_catalogue,
                    root=self.root,
                    guide=self.guide,
                    wave=1,
                    base=self.git("rev-parse", "HEAD"),
                    records_root=Path(runs.name),
                    run_id=f"initial-{index}",
                )
                self.assertEqual(prepared["tier_resolution_exit"], 0)
                self.assertEqual(
                    len(
                        json.loads(Path(prepared["tier_resolution"]).read_text())[
                            "agents"
                        ]
                    ),
                    2,
                )
                self.assertFalse(self.ledger.exists())
                self.assertEqual(self.git("status", "--porcelain"), "")

    def test_standalone_codex_prepare_needs_no_post_implementation_record(self) -> None:
        from tests.test_codex_wave import WaveFixture, git
        from tests.test_launch_preconditions import model_catalogue_fixture

        fixture = WaveFixture(self)
        (fixture.root / "docs/cycle-state/execution.md").unlink()
        fixture.guide.write_text(
            "**Parent cycle:** none — standalone goal\n\n" + fixture.guide.read_text()
        )
        git(fixture.root, "add", "-A")
        git(fixture.root, "commit", "-qm", "standalone initial guide")
        fixture.base = git(fixture.root, "rev-parse", "HEAD")
        fixture.refresh_prompts()
        prepared = codex_wave.prepare_wave(
            root=fixture.root,
            guide=fixture.guide,
            wave=1,
            base=fixture.base,
            catalogue=model_catalogue_fixture(),
            records=fixture.records,
            worktrees=fixture.worktrees,
            prompt_files=fixture.prompts[:2],
        )
        self.assertEqual(len(prepared.agents), 2)
        self.assertTrue(prepared.declaration.exists())
        self.assertEqual(git(fixture.root, "status", "--porcelain"), "")

    def test_standalone_can_opt_into_an_existing_mutable_execution_record(
        self,
    ) -> None:
        self.guide.write_text(
            self.guide.read_text().replace("`cycle.md`", "none — standalone goal")
        )
        self.ledger.write_text("# Execution\n\nSource guide: `guide.md`\n")
        self.commit()
        self.assertFalse(budget.requires_budget(self.guide.read_text()))
        self.assertTrue(self.admit(self.request())["reserved"])
        self.assertEqual(budget.pending_records(self.root), ("ledger.md",))
        budget.protected_hunt(self.hunt(), reserve=True)
        self.admit(self.request("repair", 1))
        with self.assertRaisesRegex(budget.InnerRedispatchError, "exceeds 1/1"):
            budget.protected_hunt(self.hunt(cycle=2), reserve=False)

    def test_codex_prepare_refuses_before_provisioning_or_models(self) -> None:
        with (
            patch.object(codex_wave, "_validate_source"),
            patch.object(codex_wave, "_read_prompts") as prompts,
            patch.object(codex_wave, "_cut_worktree") as cut,
            self.assertRaisesRegex(
                budget.InnerRedispatchError, "needs exact execution_budget"
            ),
        ):
            codex_wave.prepare_wave(
                root=self.root,
                guide=self.guide,
                wave=1,
                base=self.git("rev-parse", "HEAD"),
                catalogue={},
                records=self.root / "records",
                worktrees=self.root / "worktrees",
            )
        prompts.assert_not_called()
        cut.assert_not_called()

    def test_standalone_refuses_immutable_report_or_terminal_snapshot_as_cost_record(
        self,
    ) -> None:
        self.guide.write_text(
            self.guide.read_text().replace("`cycle.md`", "none — standalone goal")
        )
        for text in (
            "**Source:** `guide.md`\n\n## Card results\n\n| Card | Status |\n|---|---|\n| guide.md#IMPL-1 | implemented |\n",
            "# Terminal ledger\n\n**Live register:** `execution.md`\nGuide: `guide.md`\n",
        ):
            with self.subTest(text=text):
                self.ledger.write_text(text)
                self.commit()
                with self.assertRaisesRegex(
                    budget.InnerRedispatchError, "immutable lifecycle artifact"
                ):
                    self.admit(self.request())
                self.assertEqual(self.ledger.read_text(), text)
                self.assertEqual(self.git("status", "--porcelain"), "")

    def test_initial_cannot_restart_after_a_spent_legacy_attempt(self) -> None:
        self.ledger.write_text(
            self.ledger.read_text()
            + "\n| Iter | Delivery round | Current guide |\n|---|---|---|\n| 1 | 1 | `guide.md` |\n"
        )
        self.commit()
        with self.assertRaisesRegex(budget.InnerRedispatchError, "already spent"):
            self.admit(self.request())

    def test_arbitrary_committed_feedback_is_not_an_attempt_identity(self) -> None:
        fake = self.root / "fake.md"
        fake.write_text("# Not a verification\n")
        self.commit()
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "exact verification head"
        ):
            self.admit(self.request(feedback="fake.md"))
        fake.write_text("**Source:** `guide.md`, `impl.md`, `none`\n")
        self.commit()
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "valid card verification"
        ):
            self.admit(self.request(feedback="fake.md"))

    def test_repeated_integration_is_not_free(self) -> None:
        self.admit(self.request("integration"), wave=3, agents=("integration",))
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "repeated integration"
        ):
            self.admit(self.request("integration"), wave=3, agents=("integration",))

    def test_protected_hunt_checks_same_budget_and_formal_verifier_is_exempt(
        self,
    ) -> None:
        metadata = self.hunt()
        budget.protected_hunt(metadata, reserve=False)
        budget.protected_hunt(metadata, reserve=True)
        metadata = self.hunt(cycle=2)
        with self.assertRaisesRegex(budget.InnerRedispatchError, "exceeds 1/1"):
            budget.protected_hunt(metadata, reserve=False)
        (self.root / "impl.md").write_text(
            "**Source:** `docs/impl-guides/guide.md`\n\n## Card results\n\n| Card | Status |\n|---|---|\n| docs/impl-guides/guide.md#IMPL-1 | implemented |\n"
        )
        (self.root / "verify.md").write_text(
            "**Source:** `docs/impl-guides/guide.md`, `impl.md`, `none`\n\n## Card verification\n\n| Card | Status |\n|---|---|\n| docs/impl-guides/guide.md#IMPL-1 | partial |\n"
        )
        self.commit()
        metadata["protected_dispatch"]["source_paths"] = [
            "guide.md",
            "impl.md",
            "verify.md",
        ]
        # Formal verification and outcome carry no hunt brief (it would narrow them).
        metadata["protected_dispatch"].pop("envelope")
        for invocation in (
            "/impl-verify guide.md impl.md",
            "/outcome-review source.md verify.md",
        ):
            metadata["protected_dispatch"]["instruction"] = invocation
            budget.protected_hunt(metadata, reserve=True)
        self.assertEqual(len(budget._rows(self.ledger.read_text())), 1)

    def test_uncommitted_reservation_is_indexed_and_cannot_be_restored_away(
        self,
    ) -> None:
        original = self.ledger.read_text()
        self.admit(self.request("repair", 1))
        self.assertEqual(
            self.git("show", ":ledger.md"), self.ledger.read_text().strip()
        )
        self.assertEqual(budget.pending_records(self.root), ("ledger.md",))
        self.ledger.write_text(original)
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "indexed cost reservation"
        ):
            self.admit(self.request("repair", 1))

    def test_changed_owners_alternate_ledger_and_formal_prefix_do_not_bypass(
        self,
    ) -> None:
        self.admit(self.request("repair", 1))
        self.commit()
        original = self.guide.read_text()
        self.guide.write_text(original.replace("Agent 1", "Agent 9"))
        with self.assertRaisesRegex(budget.InnerRedispatchError, "committed plan"):
            self.admit(self.request(), agents=("Agent 9",))
        self.guide.write_text(original)
        (self.root / "other-ledger.md").write_text(
            "# Ledger\n\n**Cycle plan:** `cycle.md`\n"
        )
        self.commit()
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "another execution ledger"
        ):
            self.admit(self.request("repair", 1, record="other-ledger.md"))
        metadata = {
            "protected_dispatch": {
                "root": str(self.root),
                "source_paths": ["guide.md"],
                "instruction": "/impl-verify guide.md do another hunt",
            }
        }
        with self.assertRaisesRegex(budget.InnerRedispatchError, "execution_budget"):
            budget.protected_hunt(metadata, reserve=False)

    def test_new_guide_does_not_reset_cycle_and_stages_are_not_a_second_ledger(
        self,
    ) -> None:
        (self.root / "cycle.md").write_text("# Cycle\n\n**First guide:** `guide.md`\n")
        (self.root / "stages.md").write_text(
            "# Stage table\n\n**Cycle plan:** `cycle.md`\n"
        )
        copied = self.root / "copy.md"
        copied.write_text(self.guide.read_text())
        self.commit()
        self.admit(self.request())
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "another guide cannot restart"
        ):
            budget.admit(
                root=self.root,
                guide=copied,
                wave=1,
                agents=["Agent 1"],
                request=self.request(),
            )

    def test_terminal_snapshot_points_to_live_ledger_without_duplicating_budget(
        self,
    ) -> None:
        snapshot = self.root / "terminal-ledger.md"
        snapshot.write_text(
            "# Terminal ledger\n\n**Cycle plan:** `cycle.md`\n**Live register:** `ledger.md`. This artifact copies rows once.\n"
        )
        self.commit()
        self.admit(self.request("repair", 1))
        self.assertEqual(budget.pending_records(self.root), ("ledger.md",))
        with self.assertRaisesRegex(budget.InnerRedispatchError, "another cycle"):
            self.admit(self.request("repair", 1, record="terminal-ledger.md"))
        self.commit()
        with self.assertRaisesRegex(budget.InnerRedispatchError, "exceeds 1/1"):
            self.admit(self.request("repair", 2))

    def test_valid_exact_feedback_enters_a_new_attempt(self) -> None:
        folder = self.root / "docs" / "impl-guides"
        folder.mkdir(parents=True)
        guide = folder / "guide.md"
        guide.write_text(self.guide.read_text())
        report = folder / "fixture-verify-report-20260926-1200.md"
        report.write_text(
            "**Source:** `docs/impl-guides/guide.md`, `docs/impl-guides/impl.md`, `none`\n\n## Card verification\n\n| Card | Status |\n|---|---|\n| docs/impl-guides/guide.md#IMPL-1 | partial |\n"
        )
        self.commit()
        result = budget.admit(
            root=self.root,
            guide=guide,
            wave=1,
            agents=["Agent 1"],
            request=self.request(feedback=report.relative_to(self.root).as_posix()),
        )
        self.assertEqual(result["used"], 0)
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "cannot return to initial"
        ):
            budget.admit(
                root=self.root,
                guide=guide,
                wave=1,
                agents=["Agent 1"],
                request=self.request(),
            )

    def test_replan_feedback_alias_also_preserves_pending_cost_admission(self) -> None:
        folder = self.root / "docs" / "plumbrule" / "impl-guides"
        folder.mkdir(parents=True)
        report = folder / "prior-verify-report-20260926-1200.md"
        report.write_text(
            "**Source:** `docs/impl-guides/old-guide.md`, `docs/impl-guides/impl.md`, `none`\n\n## Card verification\n\n| Card | Status |\n|---|---|\n| docs/impl-guides/old-guide.md#IMPL-1 | verified |\n"
        )
        guide = folder / "replan-guide.md"
        guide.write_text(
            "**Source:** `docs/impl-guides/prior-verify-report-20260926-1200.md`\n"
            + self.guide.read_text()
        )
        (self.root / "cycle.md").write_text(
            "# Cycle\n\n**First guide:** `docs/impl-guides/old-guide.md`\n"
        )
        self.commit()
        result = budget.admit(
            root=self.root,
            guide=guide,
            wave=1,
            agents=["Agent 1"],
            request=self.request(feedback=report.relative_to(self.root).as_posix()),
        )
        self.assertEqual(result["used"], 0)
        self.assertEqual(budget.pending_records(self.root), ("ledger.md",))

    def test_a_replan_guides_later_pass_is_fed_by_its_own_head(self) -> None:
        # F-01: the replan source feeds the first pass only; the guide's own
        # verification head feeds every later one, and `initial` never does.
        folder = self.root / "docs" / "plumbrule" / "impl-guides"
        folder.mkdir(parents=True)
        table = "\n\n## Card verification\n\n| Card | Status |\n|---|---|\n"
        source = folder / "prior-verify-report-20260926-1200.md"
        source.write_text(
            "**Source:** `docs/impl-guides/old-guide.md`, `docs/impl-guides/impl.md`, "
            "`none`" + table + "| docs/impl-guides/old-guide.md#IMPL-1 | verified |\n"
        )
        guide = folder / "replan-guide.md"
        guide.write_text(
            "**Source:** `docs/impl-guides/prior-verify-report-20260926-1200.md`\n"
            + self.guide.read_text()
        )
        (self.root / "cycle.md").write_text(
            "# Cycle\n\n**First guide:** `docs/impl-guides/old-guide.md`\n"
        )
        self.commit()
        replan = source.relative_to(self.root).as_posix()
        budget.admit(
            root=self.root,
            guide=guide,
            wave=1,
            agents=["Agent 1"],
            request=self.request(feedback=replan),
        )
        own = folder / "replan-guide-verify-report-20260926-1400.md"
        own.write_text(
            "**Source:** `docs/plumbrule/impl-guides/replan-guide.md`, "
            "`docs/plumbrule/impl-guides/replan-guide-impl-report-20260926-1300.md`, "
            "`none`" + table + "| docs/plumbrule/impl-guides/replan-guide.md#IMPL-1 "
            "| partial |\n"
        )
        self.commit()
        head = own.relative_to(self.root).as_posix()
        admitted = budget.admit(
            root=self.root,
            guide=guide,
            wave=1,
            agents=["Agent 1"],
            request=self.request(feedback=head),
            reserve=False,
        )
        self.assertEqual(admitted["used"], 0)
        with self.assertRaises(budget.InnerRedispatchError) as refused:
            budget.admit(
                root=self.root,
                guide=guide,
                wave=1,
                agents=["Agent 1"],
                request=self.request(),
                reserve=False,
            )
        self.assertEqual(
            str(refused.exception),
            "INNER_REDISPATCH: another guide cannot restart this cycle; require the "
            "admitted verification replan",
        )

    def eff_replan(
        self,
        *,
        mode: str = "closing",
        findings: tuple[str, ...] = ("EFF-01",),
        card_source: str = "EFF-01",
    ) -> tuple[Path, str, str]:
        """An EFF replan guide, its sole-Source outcome report, and a decoy.

        Returns the committed guide, the report that is its Source and a second
        closing report that is not.
        """
        audits = self.root / "docs" / "plumbrule" / "audits"
        folder = self.root / "docs" / "plumbrule" / "impl-guides"
        audits.mkdir(parents=True, exist_ok=True)
        folder.mkdir(parents=True, exist_ok=True)
        rows = "".join(
            f"| {finding} | not read | med. | `docs/impl-guides/old.md#IV-02` | "
            "`docs/impl-guides/old-guide.md#IMPL-1` | problem | repair |\n"
            for finding in findings
        )

        def report(name: str, report_mode: str) -> str:
            (audits / name).write_text(
                "# Outcome Review\n\n## Review moment\n\n"
                f"- **Source report:** `docs/impl-guides/old.md`\n- **Mode:** {report_mode}\n"
                "- **Closing report:** `docs/impl-guides/old.md`\n\n## Findings\n\n"
                "| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |\n"
                "|----|-------|----------|----------------|------|---------|----------------|\n"
                + rows
                + (
                    "\n## Recovery evidence\n\nmeasured\n"
                    if report_mode == "not-read-recovery"
                    else ""
                )
            )
            return f"docs/plumbrule/audits/{name}"

        source = report("outcome-review-a-20261002-1403.md", mode)
        decoy = report("outcome-review-b-20261003-1403.md", "closing")
        card = (
            "## Cards\n\n### IMPL-1: repair\n\n"
            f"**Source:** `{source}#{card_source}`\n\n#### Scope\n- Files: `a.py`\n\n"
        )
        guide = folder / "eff-guide.md"
        guide.write_text(
            f"**Source:** `{source}`\n"
            + self.guide.read_text().replace(
                "## Execution plan", card + "## Execution plan"
            )
        )
        (self.root / "cycle.md").write_text(
            "# Cycle\n\n**First guide:** `docs/impl-guides/old-guide.md`\n"
        )
        self.commit()
        return guide, source, decoy

    def eff_admit(
        self, guide: Path, feedback: str, *, reserve: bool = True
    ) -> dict[str, object]:
        return budget.admit(
            root=self.root,
            guide=guide,
            wave=1,
            agents=["Agent 1"],
            request=self.request(feedback=feedback),
            reserve=reserve,
        )

    def test_an_eff_replan_guides_first_pass_is_fed_by_its_closing_outcome_source(
        self,
    ) -> None:
        guide, source, _ = self.eff_replan()
        admitted = self.eff_admit(guide, source, reserve=False)
        self.assertEqual((admitted["used"], admitted["reserved"]), (0, False))
        self.assertEqual(self.git("status", "--porcelain"), "")
        reserved = self.eff_admit(guide, source)
        self.assertEqual((reserved["used"], reserved["reserved"]), (0, True))
        # The reserved row is the pending cost append that later reads accept.
        self.assertEqual(budget.pending_records(self.root), ("ledger.md",))
        # A second planned dispatch of the same guide and feedback is the
        # ordinary repeated-wave refusal, not a new allowance.
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "repeated planned work"
        ):
            self.eff_admit(guide, source)
        # After its first verification the guide's own head feeds later passes.
        own = guide.with_name("eff-guide-verify-report-20261006-1400.md")
        own.write_text(
            "**Source:** `docs/plumbrule/impl-guides/eff-guide.md`, "
            "`docs/plumbrule/impl-guides/eff-guide-impl-report-20261006-1300.md`, `none`"
            "\n\n## Card verification\n\n| Card | Status |\n|---|---|\n"
            "| docs/plumbrule/impl-guides/eff-guide.md#IMPL-1 | partial |\n"
        )
        self.commit()
        head = own.relative_to(self.root).as_posix()
        self.assertEqual(self.eff_admit(guide, head, reserve=False)["used"], 0)

    def test_an_eff_replan_guide_refuses_every_other_feedback(self) -> None:
        exact = "INNER_REDISPATCH: feedback is not this guide's exact verification head"
        restart = "another guide cannot restart this cycle"
        cases = {
            "scoped": ({"mode": "scoped"}, exact),
            "recovery": ({"mode": "not-read-recovery"}, exact),
            "no EFF finding": ({"findings": ("OP-01",), "card_source": "OP-01"}, exact),
            "non-EFF card source": ({"card_source": "OP-01"}, exact),
            "report with duplicate finding rows": (
                {"findings": ("EFF-01", "EFF-01")},
                exact,
            ),
            "guide Source is another report": ({"decoy": True}, exact),
            "initial": ({"initial": True}, restart),
        }
        for name, (options, refusal) in cases.items():
            with self.subTest(name):
                options = dict(options)
                decoy, initial = (
                    options.pop("decoy", False),
                    options.pop("initial", False),
                )
                guide, source, other = self.eff_replan(**options)
                if decoy:
                    guide.write_text(
                        guide.read_text().replace(
                            f"**Source:** `{source}`\n", f"**Source:** `{other}`\n", 1
                        )
                    )
                    self.commit()
                with self.assertRaisesRegex(budget.InnerRedispatchError, refusal):
                    self.eff_admit(guide, "initial" if initial else source)
                self.assertEqual(self.git("status", "--porcelain"), "")
                self.assertEqual(budget.pending_records(self.root), ())

    def test_declare_takes_an_eff_replan_guides_source_as_first_pass_feedback(
        self,
    ) -> None:
        guide, source, decoy = self.eff_replan()
        call = {
            "agent": "Agent 1",
            "runtime": "claude",
            "model_evidence": model_evidence(),
            "record": "worker.jsonl",
            "arguments": {"model": "claude-opus-5-5", "effort": "max"},
            "execution_budget": self.request(feedback=decoy),
        }
        outputs = tempfile.TemporaryDirectory()
        self.addCleanup(outputs.cleanup)
        refused = Path(outputs.name) / "refused.json"
        with self.assertRaisesRegex(
            round_evidence.RoundEvidenceError, "feedback differs"
        ):
            round_evidence.declare(guide, 1, [call], refused)
        self.assertFalse(refused.exists())
        self.assertEqual(self.git("status", "--porcelain"), "")
        call["execution_budget"] = self.request(feedback=source)
        output = Path(outputs.name) / "declaration.json"
        declared = round_evidence.declare(guide, 1, [call], output)
        self.assertEqual(declared["agents"][0]["agent"], "Agent 1")
        self.assertTrue(output.exists())
        self.assertEqual(
            [row[:2] for row in budget._rows(self.ledger.read_text())],
            [("docs/plumbrule/impl-guides/eff-guide.md", source)],
        )
        self.assertEqual(budget.pending_records(self.root), ("ledger.md",))

    def test_pending_exception_rejects_unrelated_bytes_and_forged_ownership(
        self,
    ) -> None:
        self.admit(self.request())
        self.assertEqual(budget.pending_records(self.root), ("ledger.md",))
        (self.root / "unrelated.txt").write_text("user change")
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "unrelated or altered"
        ):
            budget.pending_records(self.root)
        (self.root / "unrelated.txt").unlink()
        self.guide.write_text(self.guide.read_text().replace("Agent 1", "Agent 9"))
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "unrelated or altered"
        ):
            budget.pending_records(self.root)

    def test_native_protected_launch_callback_cannot_cross_cap(self) -> None:
        from tools.protected_runtime_record import (
            preflight_and_launch,
            REQUIRED_COORDINATES,
        )

        inventory = {
            "launch_calls": [
                {
                    "id": "native-hunt",
                    "selected": True,
                    "command": ["agent"],
                    "runtime": "claude-code",
                    "model_evidence": model_evidence(),
                    "selectors": {"model": "claude-opus-5-5", "effort": "max"},
                    "proves": list(REQUIRED_COORDINATES),
                }
            ],
            "execution_context": {
                **self.hunt(),
            },
        }
        inventory["execution_context"]["protected_dispatch"]["expected_base"] = (
            self.git("rev-parse", "HEAD")
        )
        launched = []
        self.assertEqual(
            preflight_and_launch(inventory, lambda route: launched.append(route))[
                "status"
            ],
            "ready",
        )
        self.assertEqual(len(launched), 1)
        capped = self.hunt(cycle=2)
        inventory["execution_context"]["execution_budget"] = capped["execution_budget"]
        inventory["execution_context"]["protected_dispatch"]["envelope"] = capped[
            "protected_dispatch"
        ]["envelope"]
        with self.assertRaisesRegex(budget.InnerRedispatchError, "exceeds 1/1"):
            preflight_and_launch(inventory, lambda route: launched.append(route))
        self.assertEqual(len(launched), 1)

        from tools.protected_runtime_record import _cli

        path = self.root / "native-launch.json"
        path.write_text(json.dumps(inventory))
        error = io.StringIO()
        with contextlib.redirect_stderr(error):
            self.assertEqual(_cli(["--preflight", str(path)]), 1)
        self.assertTrue(error.getvalue().startswith("BLOCKED: INNER_REDISPATCH"))
        self.assertNotIn("Traceback", error.getvalue())

    def test_declare_refuses_parent_drift_before_standalone_exception(self) -> None:
        call = {
            "agent": "Agent 1",
            "runtime": "claude",
            "model_evidence": model_evidence(),
            "record": "worker.jsonl",
            "arguments": {"model": "claude-opus-5-5", "effort": "max"},
            "execution_budget": self.request("repair", 1),
        }
        round_evidence.declare(self.guide, 1, [call], self.root / "first.json")
        original = self.guide.read_text()
        retained = self.ledger.read_bytes(), self.git("show", ":ledger.md")
        call.pop("execution_budget")
        output = self.root / "extra.json"
        for parent in (
            "**Parent cycle:** none\n",
            "**Parent cycle:** none — standalone goal\n",
            "",
        ):
            with self.subTest(parent=parent):
                self.guide.write_text(
                    original.replace("**Parent cycle:** `cycle.md`\n", parent)
                )
                with self.assertRaisesRegex(
                    round_evidence.RoundEvidenceError,
                    "guide differs from the committed plan",
                ):
                    round_evidence.declare(self.guide, 1, [call], output)
                self.assertFalse(output.exists())
                self.assertEqual(
                    (self.ledger.read_bytes(), self.git("show", ":ledger.md")), retained
                )
        self.assertEqual(len(budget._rows(self.ledger.read_text())), 1)

    def test_native_launch_refuses_parent_drift_before_transport(self) -> None:
        from tools.protected_runtime_record import (
            preflight_and_launch,
            REQUIRED_COORDINATES,
        )

        self.admit(self.request("repair", 1))
        original = self.guide.read_text()
        retained = self.ledger.read_bytes(), self.git("show", ":ledger.md")
        inventory = {
            "launch_calls": [
                {
                    "id": "native-hunt",
                    "selected": True,
                    "command": ["agent"],
                    "runtime": "claude-code",
                    "model_evidence": model_evidence(),
                    "selectors": {"model": "claude-opus-5-5", "effort": "max"},
                    "proves": list(REQUIRED_COORDINATES),
                }
            ],
            "execution_context": {
                "protected_dispatch": {
                    "root": str(self.root),
                    "expected_base": self.git("rev-parse", "HEAD"),
                    "source_paths": ["guide.md"],
                    "instruction": "/redo-code-review guide.md",
                }
            },
        }
        launched = []
        for parent in (
            "**Parent cycle:** none\n",
            "**Parent cycle:** none — standalone goal\n",
            "",
        ):
            with self.subTest(parent=parent):
                self.guide.write_text(
                    original.replace("**Parent cycle:** `cycle.md`\n", parent)
                )
                with self.assertRaisesRegex(
                    budget.InnerRedispatchError, "guide differs from the committed plan"
                ):
                    preflight_and_launch(
                        inventory, lambda route: launched.append(route)
                    )
                self.assertEqual(launched, [])
                self.assertEqual(
                    (self.ledger.read_bytes(), self.git("show", ":ledger.md")), retained
                )
        self.assertEqual(len(budget._rows(self.ledger.read_text())), 1)

    def test_forged_specialized_roles_cannot_skip_native_hunt_admission(self) -> None:
        from tools.protected_runtime_record import (
            preflight_and_launch,
            REQUIRED_COORDINATES,
        )

        for role, spec in (
            ("terminal_owner", {"schema": "invented"}),
            ("historical_reader_adjudication", {}),
        ):
            metadata = {
                "protected_dispatch": {
                    "root": str(self.root),
                    "expected_base": self.git("rev-parse", "HEAD"),
                    "source_paths": ["guide.md"],
                    "instruction": "/redo-code-review guide.md",
                },
                role: spec,
            }
            inventory = {
                "launch_calls": [
                    {
                        "id": "native",
                        "selected": True,
                        "command": ["agent"],
                        "runtime": "claude-code",
                        "model_evidence": model_evidence(),
                        "selectors": {"model": "claude-opus-5-5", "effort": "max"},
                        "proves": list(REQUIRED_COORDINATES),
                    }
                ],
                "execution_context": metadata,
            }
            launched = []
            with self.subTest(role=role), self.assertRaises(ValueError):
                preflight_and_launch(
                    inventory, lambda route, launched=launched: launched.append(route)
                )
            self.assertEqual(launched, [])
        self.assertNotIn(budget.HEADING, self.ledger.read_text())

    def test_cli_dry_run_and_errors(self) -> None:
        request = self.root / "request.json"
        request.write_text(json.dumps(self.request()))
        argv = [
            "--root",
            str(self.root),
            "--guide",
            str(self.guide),
            "--wave",
            "1",
            "--agent",
            "Agent 1",
            "--request",
            str(request),
        ]
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(budget.main(argv), 0)
        self.assertFalse(json.loads(output.getvalue())["reserved"])
        request.write_text("{}")
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(budget.main(argv), 2)

    def test_mismatched_batch_budget_refuses(self) -> None:
        with self.assertRaisesRegex(budget.InnerRedispatchError, "one batch"):
            budget.calls_budget(
                [
                    {"execution_budget": self.request()},
                    {"execution_budget": self.request()},
                ]
            )
        self.assertIsNone(budget.calls_budget([]))


if __name__ == "__main__":
    unittest.main()


class HuntBriefLaunchTests(RedispatchFixture):
    """A hunt's brief is checked before its paid launch and reaches its agents.

    The code checks structure — named agents, surfaces no two share, evidence
    bound to commits, stated stop and re-measurement rules, this reservation's
    cost — and renders the contract's rules with it. Whether a repro suffices
    stays the agents' semantic obligation.
    """

    def inventory(self, metadata: dict[str, object]) -> dict[str, object]:
        from tools.protected_runtime_record import REQUIRED_COORDINATES

        dispatch = metadata["protected_dispatch"]
        assert isinstance(dispatch, dict)
        dispatch.update(
            {
                "schema": "protected-dispatch-request-v1",
                "toolkit_root": str(Path(budget.__file__).resolve().parents[1]),
                "expected_base": self.git("rev-parse", "HEAD"),
            }
        )
        dispatch["envelope"]["role"] = "hunt"
        return {
            "launch_calls": [
                {
                    "id": "native-hunt",
                    "selected": True,
                    "command": ["agent"],
                    "runtime": "claude-code",
                    "model_evidence": model_evidence(),
                    "selectors": {"model": "claude-opus-5-5", "effort": "max"},
                    "proves": list(REQUIRED_COORDINATES),
                }
            ],
            "execution_context": metadata,
        }

    def test_a_complete_brief_reaches_the_launch_after_its_reservation(self) -> None:
        from tools import context_packet
        from tools.protected_runtime_record import preflight_and_launch

        metadata = self.hunt()
        inventory = self.inventory(metadata)
        payload, binding = context_packet.protected_payload(
            metadata["protected_dispatch"]
        )
        # As the launchers do: the bound bytes are validated before admission.
        context_packet.validate_protected_payload(
            metadata["protected_dispatch"], payload, binding
        )
        brief = metadata["protected_dispatch"]["envelope"]["hunt_brief"]
        rendered = budget.render_hunt_brief(brief)
        launched: list[str] = []

        def launch(route: object) -> str:
            # At launch the reservation is already a row, and the bytes this
            # transport sends carry the whole rendered brief.
            self.assertEqual(1, len(budget._rows(self.ledger.read_text())))
            launched.append(payload.decode("utf-8"))
            return "sent"

        result = preflight_and_launch(inventory, launch)
        self.assertEqual(("ready", "sent"), (result["status"], result["launch_result"]))
        self.assertEqual(1, len(launched))
        # The transported bytes end with the whole rendered brief.
        self.assertEqual(rendered, launched[0].split("\n--- hunt brief ---\n", 1)[1])
        self.assertEqual(
            [f"- {label}: {text}" for label, text in budget.HUNT_RULES],
            rendered.splitlines()[1 : 1 + len(budget.HUNT_RULES)],
        )
        self.assertEqual(
            [
                "Agent hunter A — responsibility: parser defects",
                "Agent hunter B — responsibility: evidence identity",
            ],
            [line for line in rendered.splitlines() if line.startswith("Agent ")],
        )

    def test_a_missing_or_contradictory_brief_is_refused_before_launch(self) -> None:
        from tools.protected_runtime_record import preflight_and_launch

        def broken(change: object) -> dict[str, object]:
            metadata = self.hunt()
            brief = metadata["protected_dispatch"]["envelope"]["hunt_brief"]
            change(metadata, brief)  # type: ignore[operator]
            return metadata

        cases = (
            (
                "missing",
                lambda m, b: m["protected_dispatch"]["envelope"].pop("hunt_brief"),
                "hunt brief must be exactly",
            ),
            (
                "overlap",
                lambda m, b: b["agents"][1].update(surfaces=["src/parser.py/"]),
                "gives hunter A and hunter B the same surface",
            ),
            (
                "contained",
                lambda m, b: b["agents"][0].update(surfaces=["src"]),
                "gives hunter A and hunter B the same surface: src / src/evidence",
            ),
            (
                "twice",
                lambda m, b: b["agents"][1].update(
                    agent="hunter A", surfaces=["docs/"]
                ),
                "names one agent twice",
            ),
            (
                "cost",
                lambda m, b: b["cost"].update(dispatch="another-dispatch"),
                "cost must name this reservation's execution_budget",
            ),
            (
                "evidence",
                lambda m, b: b["prior_evidence"][0].update(ref="guide.md"),
                "is not a repository path@full-commit",
            ),
            (
                "stop",
                lambda m, b: b.update(stop_rule=" "),
                "needs a non-empty stop_rule",
            ),
            (
                "whole repository",
                lambda m, b: b["agents"][0].update(surfaces=["."]),
                "gives hunter A and hunter B the same surface: . / src/evidence",
            ),
            (
                "unnormalised",
                lambda m, b: b["agents"][1].update(surfaces=["./src//parser.py"]),
                "the same surface: src/parser.py / src/parser.py",
            ),
            (
                "absolute",
                lambda m, b: b["agents"][0].update(surfaces=["/"]),
                "surface '/': use a repository-relative path",
            ),
            (
                "glob",
                lambda m, b: b["agents"][0].update(surfaces=["src/*"]),
                "surface 'src/\\*': use a repository-relative path",
            ),
            (
                "parent",
                lambda m, b: b["prior_evidence"][0].update(ref="src/..@" + "0" * 40),
                "is not a repository path@full-commit",
            ),
            (
                "unknown commit",
                lambda m, b: b["prior_evidence"][0].update(ref="guide.md@" + "0" * 40),
                "names no file at that commit",
            ),
        )
        for name, change, message in cases:
            with self.subTest(case=name):
                self.git("checkout", "HEAD", "--", "ledger.md")
                launched: list[object] = []
                with self.assertRaisesRegex(budget.InnerRedispatchError, message):
                    preflight_and_launch(
                        self.inventory(broken(change)), launched.append
                    )
                self.assertEqual([], launched)
                self.assertEqual([], budget._rows(self.ledger.read_text()))

    def test_a_brief_off_the_hunt_path_is_refused_and_never_rendered(self) -> None:
        from tools import context_packet

        (self.root / "impl.md").write_text(
            "**Source:** `docs/impl-guides/guide.md`\n\n## Card results\n\n"
            "| Card | Status |\n|---|---|\n"
            "| docs/impl-guides/guide.md#IMPL-1 | implemented |\n"
        )
        self.commit()
        for instruction, sources in (
            ("/impl-verify guide.md impl.md", ["guide.md", "impl.md"]),
            ("/redo-code-review cycle.md", ["cycle.md"]),
        ):
            with self.subTest(instruction=instruction):
                metadata = self.hunt(instruction)
                metadata["protected_dispatch"]["source_paths"] = sources
                with self.assertRaisesRegex(
                    budget.InnerRedispatchError,
                    "hunt brief belongs to a budgeted guide hunt only",
                ):
                    budget.protected_hunt(metadata, reserve=True)
                self.assertEqual([], budget._rows(self.ledger.read_text()))
        # The payload never renders a brief its structure check refuses.
        metadata = self.hunt()
        brief = metadata["protected_dispatch"]["envelope"]["hunt_brief"]
        brief["agents"][1]["surfaces"] = "src"
        self.inventory(metadata)
        with self.assertRaisesRegex(
            context_packet.PacketRefused, "PROTECTED_HUNT_BRIEF_INVALID"
        ):
            context_packet.protected_payload(metadata["protected_dispatch"])

    def run_cli(self, request: dict[str, object], *brief: str) -> tuple[int, str, str]:
        path = self.root / f"request-{request['dispatch']}.json"
        path.write_text(json.dumps(request))
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = budget.main(
                [
                    "--root",
                    str(self.root),
                    "--guide",
                    str(self.guide),
                    "--wave",
                    "1",
                    "--agent",
                    "whole-scope-hunt",
                    "--request",
                    str(path),
                    "--reserve",
                    *brief,
                ]
            )
        return code, out.getvalue(), err.getvalue()

    def test_the_manual_route_needs_the_brief_and_hands_back_each_agents_copy(
        self,
    ) -> None:
        request = self.request("hunt", 1)
        self.assertEqual(
            (
                2,
                "",
                "INNER_REDISPATCH: hunt brief is required for kind hunt: pass "
                "--hunt-brief\n",
            ),
            self.run_cli(request),
        )
        self.assertEqual([], budget._rows(self.ledger.read_text()))
        brief = self.hunt_brief(request)
        path = self.root / "brief.json"
        path.write_text(json.dumps(brief))
        code, out, err = self.run_cli(request, "--hunt-brief", str(path))
        self.assertEqual((0, ""), (code, err))
        result = json.loads(out)
        self.assertEqual(1, len(budget._rows(self.ledger.read_text())))
        self.assertEqual(
            {
                agent: budget.render_hunt_brief(brief, agent)
                for agent in ("hunter A", "hunter B")
            },
            result["hunt_briefs"],
        )
        self.assertEqual(
            "Other agents' surfaces (do not hunt): src/evidence/",
            next(
                line
                for line in result["hunt_briefs"]["hunter A"].splitlines()
                if line.startswith("Other agents")
            ),
        )
        planned = self.request()
        self.assertEqual(
            (2, "", "INNER_REDISPATCH: hunt brief belongs to kind hunt only\n"),
            self.run_cli(planned, "--hunt-brief", str(path)),
        )
        # A lost output is rendered again from the same brief, reserving nothing.
        path_again = self.root / "request-render.json"
        path_again.write_text(json.dumps(request))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = budget.main(
                [
                    "--root",
                    str(self.root),
                    "--guide",
                    str(self.guide),
                    "--wave",
                    "1",
                    "--agent",
                    "whole-scope-hunt",
                    "--request",
                    str(path_again),
                    "--hunt-brief",
                    str(path),
                    "--render-hunt-brief",
                ]
            )
        rendered = json.loads(out.getvalue())
        self.assertEqual(
            (0, False, result["hunt_briefs"], result["hunt_brief_sha256"]),
            (
                code,
                rendered["reserved"],
                rendered["hunt_briefs"],
                rendered["hunt_brief_sha256"],
            ),
        )
        self.assertEqual(1, len(budget._rows(self.ledger.read_text())))

    def test_one_agents_nested_surfaces_are_redundant_not_shared(self) -> None:
        request = self.request("hunt", 1)
        path = self.root / "brief.json"

        def brief_with(*agents: tuple[str, list[str]]) -> dict[str, object]:
            brief = self.hunt_brief(request)
            brief["agents"] = [
                {"agent": name, "responsibility": "defects", "surfaces": surfaces}
                for name, surfaces in agents
            ]
            return brief

        refusals = (
            (
                brief_with(("hunter A", ["src"]), ("hunter A", ["src/parser.py"])),
                "names one agent twice",
            ),
            (
                brief_with(
                    ("hunter A", ["src", "src/parser.py"]),
                    ("hunter B", ["src/lexer.py"]),
                ),
                "gives hunter A and hunter B the same surface: src / src/lexer.py",
            ),
        )
        for brief, message in refusals:
            with self.subTest(message=message):
                path.write_text(json.dumps(brief))
                self.assertEqual(
                    (2, "", f"INNER_REDISPATCH: hunt brief {message}\n"),
                    self.run_cli(request, "--hunt-brief", str(path)),
                )
                self.assertEqual([], budget._rows(self.ledger.read_text()))
        brief = brief_with(
            ("hunter A", ["src", "src/parser.py"]), ("hunter B", ["docs"])
        )
        path.write_text(json.dumps(brief))
        code, out, err = self.run_cli(request, "--hunt-brief", str(path))
        self.assertEqual((0, ""), (code, err))
        self.assertEqual(1, len(budget._rows(self.ledger.read_text())))
        self.assertEqual(
            "Other agents' surfaces (do not hunt): src, src/parser.py",
            next(
                line
                for line in json.loads(out)["hunt_briefs"]["hunter B"].splitlines()
                if line.startswith("Other agents")
            ),
        )


class HuntDispatchContractTests(unittest.TestCase):
    """A hunt's brief bounds its size; the count limit only bounds how many start.

    Measured in Asystent: one reservation spent the 1/1 limit, yet four hunters
    overlapped and one exercised 633 cases for hours. The contract names the
    owner the code reserves under and the five things a hunt dispatch states.
    """

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_hunt_dispatch_states_its_five_bounds(self) -> None:
        text = (
            Path(budget.__file__).resolve().parents[1]
            / "references"
            / "execution-cost-controls.md"
        ).read_text(encoding="utf-8")
        section = text.split("#### Hunt dispatch", 1)[1].split("\n## ", 1)[0]
        labels = [
            line.split("**")[1]
            for line in section.splitlines()
            if line.startswith("- **")
        ]
        self.assertEqual(
            [
                "Disjoint responsibility.",
                "Prior evidence reused.",
                "Stopping condition per class.",
                "Re-measuring an unchanged case",
                "Interrupted and retried work stays accounted.",
            ],
            labels,
        )
        self.assertIn(
            f"owner `{budget.HUNT_OWNER}` on the protected-hunt path",
            " ".join(section.split()),
        )
        self.assertIn("no second register is kept", " ".join(section.split()))
        # The labels the contract states are the ones every rendered brief carries.
        self.assertEqual(
            [label.rstrip(".") for label in labels],
            [label for label, _ in budget.HUNT_RULES],
        )
