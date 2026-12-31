"""Real launch reservations bound extra passes and survive fresh processes."""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import subprocess
import tempfile
import unittest
from datetime import UTC, datetime
from pathlib import Path
from tests.claude_model_fixture import evidence as model_evidence, write_cache
from unittest.mock import patch

from tests.artifact_layout import identity
from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tools import inner_redispatch as budget
from tools import round_evidence, wave_driver, codex_wave
from tools.refusal_route import next_step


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
        # A relaunch reads Workflow transcripts from here, never the host's store.
        claude = tempfile.TemporaryDirectory()
        self.addCleanup(claude.cleanup)
        self.claude_home = Path(claude.name)
        environment = patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": claude.name})
        environment.start()
        self.addCleanup(environment.stop)

    def git(self, *args: str) -> str:
        return subprocess.check_output(
            ["git", "-C", str(self.root), *args], text=True
        ).strip()

    def assert_committed(self) -> None:
        """A reservation is its own commit: the record carries no pending bytes."""
        self.assertEqual("", self.git("status", "--porcelain", "--", "ledger.md"))
        self.assertEqual("", self.git("diff", "--cached", "--name-only"))

    def commit(self) -> None:
        # A reservation commits itself, so a fixture commit may follow it empty.
        self.git("add", "-A")
        self.git("commit", "-qm", "fixture", "--allow-empty")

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

    def prepared_run(
        self, request: dict[str, object], agents: tuple[str, ...] = ("Agent 1",)
    ) -> tuple[Path, list[dict[str, object]]]:
        """A prepared, never-launched run of *request* outside the default root."""
        runs = tempfile.TemporaryDirectory()
        self.addCleanup(runs.cleanup)
        run = (
            Path(runs.name).resolve() / "records.noindex" / f"run-{request['dispatch']}"
        )
        (run / "records").mkdir(parents=True)
        calls: list[dict[str, object]] = [
            {
                "agent": agent,
                "execution_budget": request,
                "record": str(run / "records" / f"agent{index}.jsonl"),
                "arguments": {
                    "prompt": f"Read {run}/briefs/agent{index}.brief.txt in full."
                },
            }
            for index, agent in enumerate(agents, start=1)
        ]
        (run / "calls.json").write_text(json.dumps(calls))
        (run / "tier-resolution.json").write_text(
            json.dumps(
                {
                    "agents": [{"agent": agent} for agent in agents],
                    "declared_at": datetime.now(UTC).isoformat(),
                }
            )
        )
        return run, calls

    def launched_transcript(self, prompt: str) -> Path:
        """A Workflow agent's transcript whose computed task is *prompt*."""
        from tools import wave_driver

        folder = self.claude_home / "projects/-repo/session/subagents/workflows/wf_1"
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"agent-{len(list(folder.iterdir())) + 1}.jsonl"
        computed_task = "\n".join("  " + line for line in prompt.splitlines())
        rows = (
            "[Workflow harness — user request] The harness relays it.\n  continue",
            wave_driver.WORKFLOW_TASK_TAG + " The task text below.\n" + computed_task,
        )
        path.write_text(
            "".join(
                json.dumps(
                    {
                        "type": "user",
                        "isSidechain": True,
                        "agentId": "a1",
                        "message": row,
                    }
                )
                + "\n"
                for row in ({"role": "user", "content": text} for text in rows)
            )
            + json.dumps({"type": "assistant", "message": {"role": "assistant"}})
            + "\n"
        )
        return path

    def abandons(self, request: dict[str, object], run: Path) -> dict[str, object]:
        return {
            "dispatch": request["dispatch"],
            "run": str(run),
            "reason": "Workflow refused the launch script before any agent started",
        }

    def planned_row(self, dispatch: str) -> str:
        """A well-formed cost row typed by hand, as an old ledger may hold one."""
        values = ("guide.md", "initial", "1", "0", "planned", "1", "Agent 1", dispatch)
        digest = hashlib.sha256(json.dumps(values, separators=(",", ":")).encode())
        return "| " + " | ".join((*values, "launch:" + digest.hexdigest())) + " |\n"


#: The reservation route a cycle refusal names, before its request placeholder.
PREPARE = (
    "python3 <resolved-toolkit>/tools/wave_driver.py prepare "
    "<guide> <wave> <base> --execution-budget"
)
REPAIR_CYCLE_ONE = f"{PREPARE} <request with kind repair and cycle 1>"


class InnerRedispatchTests(RedispatchFixture):
    def test_denial_preserves_cost_and_exactly_one_logic_repair(self) -> None:
        first = self.request()
        self.admit(first)
        base = self.git("rev-parse", "HEAD")
        run, _ = self.prepared_run(first)
        recovery = self.request(
            recovery={"dispatch": first["dispatch"], "run": str(run)}
        )
        with patch.object(
            wave_driver,
            "validate_worker_recovery",
            return_value={"IMPL-1"},
        ) as evidence:
            self.assertEqual(self.admit(recovery, reserve=False)["used"], 0)
            self.assertEqual(self.git("rev-parse", "HEAD"), base)
            self.assertEqual(self.admit(recovery)["used"], 0)
            evidence.assert_called_with(
                root=self.root.resolve(),
                run=run,
                dispatch=first["dispatch"],
                record="ledger.md",
                guide="guide.md",
                feedback="initial",
                wave=1,
                agents=("Agent 1",),
            )
            current = self.git("rev-parse", "HEAD")

            def check(data: dict[str, object]) -> tuple[str, str]:
                return budget.reserved_at(
                    self.root,
                    current,
                    data,
                    guide="guide.md",
                    wave=1,
                    agents=("Agent 1",),
                )

            self.assertEqual(check(recovery)[0], "ledger.md")
            with self.assertRaisesRegex(
                budget.InnerRedispatchError, "missing recovery proof"
            ):
                check(
                    {key: value for key, value in recovery.items() if key != "recovery"}
                )
            with self.assertRaisesRegex(
                budget.InnerRedispatchError, "one prior planned"
            ):
                self.admit(self.request(recovery=recovery["recovery"]))
            evidence.return_value = set()
            with self.assertRaisesRegex(
                budget.InnerRedispatchError, "no eligible cards"
            ):
                check(recovery)
        self.assertEqual(self.admit(self.request("repair", 1))["used"], 1)
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "repeated hunt/repair"
        ):
            self.admit(self.request("repair", 1))
        text = self.ledger.read_text()
        rows = budget._rows(text)
        self.assertEqual(
            [("planned", "0"), ("planned", "0"), ("repair", "1")],
            [(row[4], row[3]) for row in rows],
        )
        self.assertEqual(len({row[8] for row in rows}), 3)
        self.assertEqual(budget._abandonments(text), [])
        self.assertIsNone(
            budget.replay_cycle_identities(text, "guide.md", "initial", 1)
        )
        self.assertEqual(
            budget._reservation_row(
                self.root, base, "ledger.md", first, "guide.md", 1, ("Agent 1",)
            ),
            rows[0],
        )
        self.assert_committed()

    def test_unproven_or_mismatched_recovery_cannot_reserve(self) -> None:
        first = self.request()
        self.admit(first)
        run, _ = self.prepared_run(first)
        proof = {"dispatch": first["dispatch"], "run": str(run)}
        before = self.ledger.read_bytes()
        for request in (
            self.request(recovery=None),
            self.request(recovery={**proof, "dispatch": "foreign"}),
            self.request(recovery={**proof, "run": "relative"}),
            self.request(recovery=proof, abandons=self.abandons(first, run)),
            self.request("repair", 1, recovery=proof),
            self.request(recovery=proof),
        ):
            with (
                self.subTest(request=request),
                self.assertRaises(budget.InnerRedispatchError),
            ):
                self.admit(request)
            self.assertEqual(before, self.ledger.read_bytes())
        self.assert_committed()

    def test_a_missing_execution_budget_names_its_contract(self) -> None:
        for where, check in (
            ("admit", lambda: self.admit(None)),
            (
                "reserved_at",
                lambda: budget.reserved_at(
                    self.root,
                    self.git("rev-parse", "HEAD"),
                    None,
                    guide=str(self.guide),
                    wave=1,
                    agents=("Agent 1",),
                ),
            ),
        ):
            with (
                self.subTest(where=where),
                self.assertRaisesRegex(
                    budget.InnerRedispatchError,
                    r"references/execution-cost-controls\.md ### Internal redispatch bound",
                ),
            ):
                check()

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

    def test_amend_refusal_names_the_observe_route_and_accepts_implement(self) -> None:
        request = self.recovery_request()
        self.ledger.write_text(
            self.ledger.read_text().replace(
                "| 1 | 1 | implementation |", "| 1 | 1 | package |"
            )
        )
        self.commit()
        request_file = self.root / "package-only-amendment.json"
        request_file.write_text(json.dumps(request))
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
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
        self.assertEqual(status, 2)
        self.assertEqual(
            stderr.getvalue().strip(),
            "INNER_REDISPATCH: latest ledger row Iter 1, phase 'package', "
            "guide 'docs/impl-guides/guide.md' is not this guide's pending "
            "implementation. Persist the in-flight attempt with "
            "round_close.py observe as the exact O(n) predecessor in the same "
            "delivery round (costs unchanged), commit, then amend; never re-run replay"
            f"; {next_step(budget.OBSERVE_COMMAND)}",
        )

        self.ledger.write_text(
            self.ledger.read_text().replace(
                "| 1 | 1 | package |", "| 1 | 1 | implement |"
            )
        )
        self.commit()
        grant = budget.amend(root=self.root, guide=self.guide, request=request)
        self.assertEqual(grant["effective_limit"], 3)
        self.assertFalse(grant["reserved"])

    def test_amend_refusal_names_a_non_ledger_record(self) -> None:
        request = self.recovery_request()
        (self.root / "notes.md").write_text("# Notes\n")
        self.commit()
        request["record"] = "notes.md"

        with self.assertRaises(budget.InnerRedispatchError) as caught:
            budget.amend(root=self.root, guide=self.guide, request=request)

        self.assertEqual(
            str(caught.exception),
            "INNER_REDISPATCH: amendment record is not an execution ledger"
            f"; {next_step(budget.AMEND_COMMAND)}",
        )

    def test_amend_refusal_names_a_wrong_cycle_parent(self) -> None:
        request = self.recovery_request()
        self.ledger.write_text(
            self.ledger.read_text().replace(
                "**Cycle plan:** `cycle.md`",
                "**Cycle plan:** `other-cycle.md`",
            )
        )
        self.commit()

        with self.assertRaises(budget.InnerRedispatchError) as caught:
            budget.amend(root=self.root, guide=self.guide, request=request)

        self.assertEqual(
            str(caught.exception),
            "INNER_REDISPATCH: amendment ledger parent does not match this guide's cycle"
            f"; {next_step(budget.AMEND_COMMAND)}",
        )

    def test_amend_refusal_names_another_cycle_ledger(self) -> None:
        request = self.recovery_request()
        (self.root / "other-ledger.md").write_text(
            "# Other Ledger\n\n**Cycle plan:** `cycle.md`\n"
        )
        self.commit()

        with self.assertRaises(budget.InnerRedispatchError) as caught:
            budget.amend(root=self.root, guide=self.guide, request=request)

        self.assertEqual(
            str(caught.exception),
            "INNER_REDISPATCH: amendment cycle has another execution ledger; "
            "retain its single ledger"
            f"; {next_step(budget.AMEND_COMMAND)}",
        )

    def claude_row(
        self,
        uuid: str,
        content: object,
        session: str = "claude-parent-session",
        **flags: object,
    ) -> dict[str, object]:
        """One Claude Code transcript user row, by default the operator's typed one."""
        return {
            "type": "user",
            "userType": "external",
            "isSidechain": False,
            "sessionId": session,
            "uuid": uuid,
            "origin": {"kind": "human"},
            "promptSource": "typed",
            "message": {"role": "user", "content": content},
            **flags,
        }

    def test_a_trailing_abandonment_appendix_keeps_its_bytes_beside_a_new_row(
        self,
    ) -> None:
        # The abandonment appendix follows the cost table; a later reservation
        # lands inside the table and leaves that appendix byte-identical.
        original = self.request()
        self.admit(original)
        self.commit()
        run, _ = self.prepared_run(original)
        self.admit(self.request(abandons=self.abandons(original, run)))
        self.commit()
        appendix = budget._cost_tail(self.ledger.read_text())
        self.assertTrue(appendix.lstrip().startswith(budget.ABANDONMENT_HEADING))
        table = self.ledger.read_text()[: -len(appendix)]
        admitted = self.admit(self.request("repair", 1))
        rows = budget._rows(self.ledger.read_text())
        self.assertEqual(len(rows), 3)
        self.assertEqual(
            self.ledger.read_text(),
            table.rstrip() + "\n| " + " | ".join(rows[2]) + " |\n" + appendix,
        )
        self.assertEqual(admitted["event"]["id"], rows[2][-1])
        self.assert_committed()
        self.commit()
        committed = self.ledger.read_text()
        for heading in ("Other notes", "Observation metadata correction"):
            with self.subTest(heading=heading):
                self.ledger.write_text(committed + f"\n## {heading}\n\nprose\n")
                self.commit()
                with self.assertRaisesRegex(
                    budget.InnerRedispatchError,
                    "cost section must end the execution record",
                ):
                    self.admit(self.request(), wave=2, agents=("Agent 2",))

    def test_operator_grant_adds_two_cycles_without_rewriting_spent_cost_or_guide(
        self,
    ) -> None:
        request = self.recovery_request()
        request.pop("report")
        old_rows = budget._rows(self.ledger.read_text())
        old_guide = self.guide.read_bytes()
        with self.assertRaisesRegex(budget.InnerRedispatchError, "exceeds 1/1 spent"):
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
        with self.assertRaisesRegex(budget.InnerRedispatchError, "uncommitted bytes"):
            self.admit(self.request("repair", 2))
        self.commit()
        for cycle in (2, 3):
            admitted = self.admit(self.request("repair", cycle))
            self.assertEqual(admitted["limit"], 3)
            self.assert_committed()
            self.commit()
        with self.assertRaisesRegex(budget.InnerRedispatchError, "exceeds 3/3"):
            self.admit(self.request("repair", 4))
        self.assertEqual(budget._rows(self.ledger.read_text())[:2], old_rows)
        self.assertEqual(
            {row[2] for row in budget._rows(self.ledger.read_text())}, {"1"}
        )
        self.assertEqual(self.guide.read_bytes(), old_guide)
        self.assertEqual(budget._amendments(self.ledger.read_text())[0][7], "none")
        with self.assertRaisesRegex(budget.InnerRedispatchError, "already used"):
            budget.amend(root=self.root, guide=self.guide, request=request)

    def test_extension_cannot_restart_planned_work(self) -> None:
        request = self.recovery_request()
        budget.amend(root=self.root, guide=self.guide, request=request)
        self.commit()
        # IMPL-19: a planned wave after an extension is continuation, but the
        # planned agents that already ran are never restarted at cycle 0.
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "explicit repair cycle"
        ):
            self.admit(self.request())
        self.assertEqual(
            self.admit(self.request(), wave=2, agents=("Agent 2",))["used"], 1
        )

    def test_amendment_refuses_an_initial_attempt_with_verification(self) -> None:
        request = self.recovery_request()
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
            budget.amend(root=self.root, guide=self.guide, request=request)

    def test_amendment_requires_original_user_and_pending_initial_attempt(self) -> None:
        request = self.recovery_request()
        original = self.ledger.read_bytes()
        for change, message in (
            ({"message": "unknown"}, "original native user"),
            ({"additional": True}, "within 0 through 9"),
            ({"additional": 9}, "within 0 through 9"),
            ({"feedback": "foreign.md"}, "feedback is not committed"),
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
        session = "claude-parent-session"
        native = Path(str(request["native"])).with_name(f"{session}.jsonl")
        # Claude Code stores a typed message as a string beside harness rows.
        native.write_text(
            "".join(
                json.dumps(row) + "\n"
                for row in (
                    self.claude_row(
                        "notification-1",
                        "<task-notification>finished</task-notification>",
                        origin={"kind": "task-notification"},
                    ),
                    self.claude_row("typed-1", "Add two repair rounds and continue."),
                    {
                        "type": "assistant",
                        "sessionId": session,
                        "uuid": "assistant-1",
                        "message": {
                            "role": "assistant",
                            "content": [{"type": "text", "text": "ack"}],
                        },
                    },
                )
            )
        )
        request["native"] = str(native)
        request["message"] = "typed-1"
        with patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": session}):
            result = budget.amend(root=self.root, guide=self.guide, request=request)
        self.assertEqual(result["effective_limit"], 3)
        self.assertEqual(result["reserved"], False)
        amendment = budget._amendments(self.ledger.read_text())[0]
        self.assertEqual(
            (amendment[9], amendment[11]),
            ("typed-1", "Add two repair rounds and continue."),
        )

    def test_claude_code_operator_message_from_another_session_is_refused(self) -> None:
        request = self.recovery_request()
        original = self.ledger.read_bytes()
        native = Path(str(request["native"])).with_name("another-session.jsonl")
        native.write_text(
            json.dumps(
                self.claude_row(
                    "typed-1",
                    "Add two repair rounds and continue.",
                    session="another-session",
                )
            )
            + "\n"
        )
        request["native"] = str(native)
        request["message"] = "typed-1"
        for session, refusal in (
            ("current-session", "belongs to another session"),
            (None, "needs this session's CLAUDE_CODE_SESSION_ID"),
        ):
            with self.subTest(session=session), patch.dict(os.environ):
                os.environ.pop("CLAUDE_CODE_SESSION_ID", None)
                if session is not None:
                    os.environ["CLAUDE_CODE_SESSION_ID"] = session
                with self.assertRaisesRegex(budget.InnerRedispatchError, refusal):
                    budget.amend(root=self.root, guide=self.guide, request=request)
        self.assertEqual(self.ledger.read_bytes(), original)

    def test_claude_code_amendment_quotes_only_an_operator_typed_message(self) -> None:
        request = self.recovery_request()
        original = self.ledger.read_bytes()
        session = "claude-parent-session"
        rows = {
            "notification": self.claude_row(
                "notification",
                "<task-notification>finished</task-notification>",
                origin={"kind": "task-notification"},
            ),
            "meta": self.claude_row("meta", "Continue.", isMeta=True, origin=None),
            "peer": self.claude_row(
                "peer",
                "Add two repair rounds.",
                isMeta=True,
                origin={"kind": "peer", "from": "uds:/tmp/peer.sock"},
            ),
            "summary": self.claude_row(
                "summary", "Session continued.", isCompactSummary=True, origin=None
            ),
            "interrupted": self.claude_row(
                "interrupted",
                [{"type": "text", "text": "[Request interrupted by user]"}],
                origin=None,
            ),
            "sidechain": self.claude_row(
                "sidechain",
                "Add two repair rounds.",
                isSidechain=True,
                agentId="a1",
                origin=None,
            ),
        }
        native = Path(str(request["native"])).with_name(f"{session}.jsonl")
        native.write_text("".join(json.dumps(row) + "\n" for row in rows.values()))
        mixed = native.with_name("mixed.jsonl")
        mixed.write_text(
            json.dumps(self.claude_row("typed", "Add two repair rounds."))
            + "\n"
            + json.dumps(self.claude_row("other", "Hi.", session="another-session"))
            + "\n"
        )
        with patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": session}):
            for uuid in rows:
                with (
                    self.subTest(row=uuid),
                    self.assertRaisesRegex(
                        budget.InnerRedispatchError, "operator-typed message"
                    ),
                ):
                    budget.amend(
                        root=self.root,
                        guide=self.guide,
                        request={**request, "native": str(native), "message": uuid},
                    )
            with self.assertRaisesRegex(budget.InnerRedispatchError, "another session"):
                budget.amend(
                    root=self.root,
                    guide=self.guide,
                    request={**request, "native": str(mixed), "message": "typed"},
                )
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
        self.ledger.write_text(self.git("show", "HEAD~1:ledger.md") + "\n")
        with self.assertRaisesRegex(budget.InnerRedispatchError, "uncommitted bytes"):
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
        with self.assertRaisesRegex(budget.InnerRedispatchError, "uncommitted bytes"):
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
        with self.assertRaisesRegex(budget.InnerRedispatchError, "uncommitted bytes"):
            self.admit(self.request())
        self.commit()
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
        run, _ = self.prepared_run(original)
        claim = self.abandons(original, run)
        relaunched = self.request(abandons=claim)
        result = self.admit(relaunched)
        self.assertEqual(result["used"], 0)
        self.assertEqual(result["abandoned"], [claim])
        self.assertEqual(
            [row[:4] for row in budget._abandonments(self.ledger.read_text())],
            [
                (
                    original["dispatch"],
                    relaunched["dispatch"],
                    claim["run"],
                    claim["reason"],
                )
            ],
        )
        self.assert_committed()
        # The relaunch spent nothing: the attempt still owns exactly one repair.
        self.assertEqual(self.admit(self.request("repair", 1))["used"], 1)
        with self.assertRaisesRegex(budget.InnerRedispatchError, "exceeds 1/1"):
            self.admit(self.request("repair", 2))

    def test_a_refused_prepares_absent_run_relaunches_without_spending_a_repair_cycle(
        self,
    ) -> None:
        original = self.request()
        self.admit(original)
        self.commit()
        records_root = self.root.resolve() / "records.noindex"
        records_root.mkdir()
        claim = self.abandons(original, records_root / "run-refused")
        self.launched_transcript("an unrelated Workflow task")

        relaunched = self.request(abandons=claim)
        result = self.admit(relaunched)
        self.assertEqual(result["used"], 0)
        self.assertEqual(result["abandoned"], [claim])
        self.assert_committed()
        self.assertEqual(self.admit(self.request("repair", 1))["used"], 1)
        with self.assertRaisesRegex(budget.InnerRedispatchError, "exceeds 1/1"):
            self.admit(self.request("repair", 2))

    def test_an_absent_run_stays_spent_while_any_launch_could_be_its_own(self) -> None:
        original = self.request()
        self.admit(original)
        self.commit()
        before = self.ledger.read_bytes()
        self.assertEqual([], list(budget._workflow_launches((), 0)))

        def refuse(run: Path, reason: str) -> None:
            with self.assertRaises(budget.InnerRedispatchError) as caught:
                self.admit(self.request(abandons=self.abandons(original, run)))
            self.assertIn(reason, str(caught.exception))
            self.assertEqual(self.ledger.read_bytes(), before)

        missing_root = self.root / "missing-records"
        refuse(
            missing_root / "run-refused",
            f"{missing_root / 'run-refused'} is not a prepared run directory, and "
            f"{missing_root} holds no runs",
        )

        records_root = self.root / "records-calls"
        other_run = records_root / "run-carries-dispatch"
        other_run.mkdir(parents=True)
        (other_run / "calls.json").write_text(
            json.dumps([{"execution_budget": {"dispatch": original["dispatch"]}}])
        )
        refuse(
            records_root / "run-refused",
            f"{other_run} prepared {original['dispatch']}; abandon that run",
        )

        unrelated_root = self.root / "records-other-dispatch"
        unrelated_run = unrelated_root / "run-unrelated"
        unrelated_run.mkdir(parents=True)
        (unrelated_run / "calls.json").write_text(
            json.dumps([{"execution_budget": {"dispatch": "other-dispatch"}}])
        )
        unrelated_claim = self.abandons(original, unrelated_root / "run-refused")
        result = self.admit(self.request(abandons=unrelated_claim), reserve=False)
        self.assertEqual(result["used"], 0)
        self.assertFalse(result["reserved"])
        self.assertEqual(self.ledger.read_bytes(), before)

        unreadable_root = self.root / "records-unreadable-calls"
        unreadable_run = unreadable_root / "run-unreadable"
        unreadable_run.mkdir(parents=True)
        (unreadable_run / "calls.json").write_text("{")
        refuse(
            unreadable_root / "run-refused",
            f"{unreadable_run} prepared {original['dispatch']}; abandon that run",
        )

        gone_root = self.root / "records-transcript-gone"
        gone_root.mkdir()
        gone_run = gone_root / "run-gone"
        prompt = wave_driver.brief_instruction(
            str(gone_run / "briefs" / "agent1.brief.txt"), "a" * 64
        )
        transcript = self.launched_transcript(prompt)
        refuse(
            gone_root / "run-refused",
            f"Workflow transcript {transcript} launched a run that is gone or carries "
            f"{original['dispatch']}",
        )
        transcript.unlink()

        other_root = self.root / "other-records"
        other_run = other_root / "run-carries-dispatch"
        other_run.mkdir(parents=True)
        (other_run / "calls.json").write_text(
            json.dumps([{"execution_budget": {"dispatch": original["dispatch"]}}])
        )
        brief = other_run / "codex-Agent-1.integrator.md"
        prompt = (
            f"Read {brief} in full with the Read tool. Verify SHA-256 {'b' * 64}; "
            "stop on mismatch. That generated file is your complete stage brief. "
            "Perform only its assigned role; repository access is permitted only "
            "where that brief assigns it."
        )
        transcript = self.launched_transcript(prompt)
        external_root = self.root / "records-external"
        external_root.mkdir()
        refuse(
            external_root / "run-refused",
            f"Workflow transcript {transcript} launched a run that is gone or carries "
            f"{original['dispatch']}",
        )

    def test_a_dangling_run_link_stays_on_the_present_run_reading(self) -> None:
        original = self.request()
        self.admit(original)
        self.commit()
        records_root = self.root / "records.noindex"
        records_root.mkdir()
        run = records_root / "run-refused"
        run.symlink_to(records_root / "missing-run")
        before = self.ledger.read_bytes()

        with self.assertRaisesRegex(
            budget.InnerRedispatchError,
            "stays spent: .* is not a prepared run directory",
        ):
            self.admit(self.request(abandons=self.abandons(original, run)))
        self.assertEqual(self.ledger.read_bytes(), before)

    def test_a_repeated_planned_request_names_its_free_relaunch_route(self) -> None:
        original = self.request()
        self.admit(original)
        before = self.ledger.read_bytes()

        with self.assertRaises(budget.InnerRedispatchError) as caught:
            self.admit(self.request())

        self.assertEqual(
            str(caught.exception),
            "INNER_REDISPATCH: repeated planned work must be an explicit repair cycle, "
            f"or a relaunch whose abandons names {original['dispatch']} if it never launched"
            f"; {next_step(budget.prepare_command())}",
        )
        self.assertEqual(self.ledger.read_bytes(), before)

    def test_a_launched_planned_reservation_cannot_be_relaunched_for_free(self) -> None:
        original = self.request()
        self.admit(original)
        self.commit()
        before = self.ledger.read_bytes()

        def executor(run: Path) -> dict[str, object]:
            return {
                "workflow_executor": str(run / "codex-A.launch.json"),
                "workflow_stages": [
                    {
                        "role": "integrator",
                        "prompt": f"Read {run}/codex-A.integrator.md.",
                    }
                ],
            }

        cases = (
            (
                "retained native record",
                lambda run: {},
                lambda run, call: Path(call["record"]).write_text("{}\n"),
                "holds native records",
            ),
            (
                "delegated executor started",
                executor,
                lambda run, call: (run / "codex-A.started").write_text("4242\n"),
                "launch evidence codex-A.started",
            ),
            (
                "app-server event log opened",
                lambda run: {"argv": ["client", "--log", str(run / "a-events.jsonl")]},
                lambda run, call: (run / "a-events.jsonl").write_text(""),
                "launch evidence a-events.jsonl",
            ),
            (
                "Workflow agent started",
                lambda run: {},
                lambda run, call: self.launched_transcript(call["arguments"]["prompt"]),
                "Workflow transcript",
            ),
            (
                "Workflow stage started",
                executor,
                lambda run, call: self.launched_transcript(
                    call["workflow_stages"][0]["prompt"]
                ),
                "Workflow transcript",
            ),
            (
                "native Codex transport",
                lambda run: {"transport": "native"},
                lambda run, call: None,
                "native Codex launch",
            ),
        )
        for name, change, launch, refusal in cases:
            with self.subTest(case=name):
                run, calls = self.prepared_run(original)
                calls[0].update(change(run))
                (run / "calls.json").write_text(json.dumps(calls))
                launch(run, calls[0])
                with self.assertRaisesRegex(
                    budget.InnerRedispatchError, "stays spent: .*" + refusal
                ):
                    self.admit(self.request(abandons=self.abandons(original, run)))
                self.assertEqual(self.ledger.read_bytes(), before)

    def test_a_relaunch_names_its_live_unlaunched_reservation_exactly(self) -> None:
        self.guide.write_text(
            self.guide.read_text().replace(
                "### Guide execution wave 2",
                "- **Agent 3 — Workstream Z: third** — IMPL-3 — files: `c.py` — "
                "complexity: M — reasoning: high\n### Guide execution wave 2",
            )
        )
        self.commit()
        both = ("Agent 1", "Agent 3")
        original = self.request()
        self.admit(original, agents=both)
        self.commit()
        before = self.ledger.read_bytes()
        run, calls = self.prepared_run(original, both)
        claim = self.abandons(original, run)
        for name, request, agents, refusal in (
            ("no claim", self.request(), both, "must be an explicit repair cycle"),
            (
                "no claim, part of the batch",
                self.request(),
                ("Agent 1",),
                "must be an explicit repair cycle",
            ),
            (
                "part of the batch",
                self.request(abandons=claim),
                ("Agent 1",),
                "exact writer batch",
            ),
            (
                "its own dispatch identity",
                self.request(dispatch=original["dispatch"], abandons=claim),
                both,
                "a relaunch takes a new dispatch identity",
            ),
            (
                "another reservation",
                self.request(abandons={**claim, "dispatch": "attempt9-wave1"}),
                both,
                "one live planned reservation",
            ),
            ("repair scope", self.request("repair", 1, abandons=claim), both, "needs"),
            ("null claim", self.request(abandons=None), both, "needs exactly"),
            (
                "missing reason",
                self.request(abandons={"dispatch": claim["dispatch"], "run": str(run)}),
                both,
                "needs exactly",
            ),
            (
                "run cell with a pipe",
                self.request(abandons={**claim, "run": f"{run}|x"}),
                both,
                "needs exactly",
            ),
            (
                "relative run",
                self.request(abandons={**claim, "run": "records.noindex/run"}),
                both,
                "needs exactly",
            ),
            (
                "multi-line reason",
                self.request(abandons={**claim, "reason": "refused\nagain"}),
                both,
                "needs exactly",
            ),
        ):
            with (
                self.subTest(case=name),
                self.assertRaisesRegex(budget.InnerRedispatchError, refusal),
            ):
                self.admit(request, agents=agents)
            self.assertEqual(self.ledger.read_bytes(), before)
        # A prepare retried under the run's own id rewrites its calls: the
        # reservation can no longer be read as that run's, so it stays spent.
        rewritten = [{**call, "execution_budget": self.request()} for call in calls]
        (run / "calls.json").write_text(json.dumps(rewritten))
        with self.assertRaisesRegex(budget.InnerRedispatchError, "do not reserve"):
            self.admit(self.request(abandons=claim), agents=both)
        self.assertEqual(self.ledger.read_bytes(), before)
        (run / "calls.json").write_text(json.dumps(calls))
        # Without its declaration, a run's calls reserved nothing.
        declared = run / "tier-resolution.json"
        declaration = declared.read_bytes()
        declared.unlink()
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "calls and declaration"
        ):
            self.admit(self.request(abandons=claim), agents=both)
        self.assertEqual(self.ledger.read_bytes(), before)
        declared.write_bytes(declaration)
        self.assertEqual(
            self.admit(self.request(abandons=claim), agents=both)["used"], 0
        )

    def test_hand_typed_abandonment_rows_lower_no_budget(self) -> None:
        first = self.request()
        self.admit(first)
        # A ledger may hold a second planned row typed before abandonments existed.
        self.ledger.write_text(self.ledger.read_text() + self.planned_row("legacy-1"))
        self.commit()
        committed = self.ledger.read_text()
        with self.assertRaisesRegex(budget.InnerRedispatchError, "explicit repair"):
            self.admit(self.request())
        row = (first["dispatch"], "legacy-1", "/tmp/run", "typed by hand")
        forged = budget._append_abandonment(committed, row)
        # An abandonment typed by hand and never committed lowers nothing.
        for staged in (False, True):
            with self.subTest(staged=staged):
                self.ledger.write_text(forged)
                if staged:
                    self.git("add", "ledger.md")
                with self.assertRaisesRegex(
                    budget.InnerRedispatchError, "uncommitted bytes"
                ):
                    self.admit(self.request())
                self.git(
                    "restore", "--source=HEAD", "--staged", "--worktree", "ledger.md"
                )
        # Committed, a row still binds one earlier planned reservation to one relaunch.
        backwards = budget._append_abandonment(committed, (row[1], row[0], *row[2:]))
        doubled = committed + self.planned_row("forged-2")
        for abandoned in (first["dispatch"], "legacy-1"):
            doubled = budget._append_abandonment(
                doubled, (abandoned, "forged-2", "/tmp/run", "typed by hand")
            )
        for text, refusal in (
            (backwards, "earlier planned reservation to its relaunch"),
            (doubled, "one relaunch abandons one reservation"),
        ):
            with self.subTest(refusal=refusal):
                self.ledger.write_text(text)
                self.commit()
                with self.assertRaisesRegex(budget.InnerRedispatchError, refusal):
                    self.admit(
                        self.request("integration"), wave=3, agents=("integration",)
                    )
                self.git("reset", "-q", "--hard", "HEAD~1")

    def test_reservations_after_a_relaunch_keep_its_abandonment(self) -> None:
        original = self.request()
        self.admit(original)
        run, _ = self.prepared_run(original)
        self.admit(self.request(abandons=self.abandons(original, run)))
        abandonment = budget._abandonments(self.ledger.read_text())
        # Later waves reserve after the relaunch, each its own commit.
        self.admit(self.request(), wave=2, agents=("Agent 2",))
        self.assert_committed()
        self.admit(self.request("integration"), wave=3, agents=("integration",))
        self.assert_committed()
        text = self.ledger.read_text()
        self.assertEqual(budget._abandonments(text), abandonment)
        self.assertEqual(len(budget._rows(text)), 4)
        # An uncommitted rewrite of the abandonment history reserves nothing.
        self.ledger.write_text(
            text.split("\n" + budget.ABANDONMENT_HEADING, 1)[0].rstrip() + "\n"
        )
        self.git("add", "ledger.md")
        with self.assertRaisesRegex(budget.InnerRedispatchError, "uncommitted bytes"):
            self.admit(self.request("repair", 1))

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
        self.assertEqual(
            ("ledger.md",), budget.cycle_ledgers(self.root, "cycle.md", tree="HEAD")
        )

        head_history.write_text(unrelated)
        self.commit()
        index_history = self.root / "historical-index-ledger.md"
        index_history.write_text(claiming)
        self.git("add", "--", index_history.name)
        self.assertEqual(
            ("ledger.md",), budget.cycle_ledgers(self.root, "cycle.md", tree="index")
        )

        index_history.write_text(unrelated)
        self.git("add", "--", index_history.name)
        worktree_history = self.root / "historical-worktree-ledger.md"
        worktree_history.write_text(claiming)
        self.assertEqual(
            ("ledger.md",),
            budget.cycle_ledgers(self.root, "cycle.md", tree="worktree"),
        )

    def test_ledger_parent_uses_only_one_reader_visible_header_plan(self) -> None:
        cases = (
            (
                "live",
                "# Execution ledger\n\n**Cycle plan:** `cycle.md`\n",
                "cycle.md",
            ),
            (
                "fenced",
                "# Ledger\n\n```text\n**Cycle plan:** `cycle.md`\n```\n",
                None,
            ),
            (
                "closing",
                "# Closing ledger\n\n**Cycle plan:** `cycle.md`\n"
                "**Live register:** `ledger.md`\n",
                None,
            ),
            (
                "terminal",
                "# Terminal ledger\n\n**Live register:** `ledger.md`\n"
                "Guide: `guide.md`\n",
                None,
            ),
            (
                "terminal-copy-with-cycle-plan",
                "# Terminal ledger — old — BLOCKED\n\n**Cycle plan:** `cycle.md`\n",
                None,
            ),
            (
                "terminal-title-after-header",
                "# Ledger\n\n**Cycle plan:** `cycle.md`\n\n"
                "## Rows\n\n# Terminal ledger — old\n",
                "cycle.md",
            ),
            (
                "duplicate",
                "# Ledger\n**Cycle plan:** `cycle.md`\n**Cycle plan:** `cycle.md`\n",
                None,
            ),
            (
                "below-header",
                "# Ledger\n\n## Rows\n\n**Cycle plan:** `cycle.md`\n",
                None,
            ),
        )
        for name, text, expected in cases:
            with self.subTest(name=name):
                self.assertEqual(expected, budget.ledger_parent(text))

    def test_cycle_ledger_scan_ignores_examples_and_closing_copies(self) -> None:
        (self.root / "fenced-ledger.md").write_text(
            "# Ledger example\n\n```text\n**Cycle plan:** `cycle.md`\n```\n"
        )
        (self.root / "closing-ledger.md").write_text(
            "# Closing ledger\n\n**Cycle plan:** `cycle.md`\n"
            "**Live register:** `ledger.md`\n"
        )
        terminal = self.root / "terminal-ledger.md"
        terminal.write_text(
            "# Terminal ledger — APFS stream allocation — BLOCKED\n\n"
            "**Cycle plan:** `cycle.md`\n"
        )
        self.commit()
        self.assertEqual(("ledger.md",), budget.cycle_ledgers(self.root, "cycle.md"))

        (self.root / "second-ledger.md").write_text(
            "# Iteration ledger — second\n\n**Cycle plan:** `cycle.md`\n"
        )
        self.commit()
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "another execution ledger"
        ):
            self.admit(self.request())

    def test_cycle_ledger_scan_reads_one_exact_committed_tree(self) -> None:
        cutoff = self.git("rev-parse", "HEAD")
        (self.root / "later-ledger.md").write_text(
            "# Later ledger\n\n**Cycle plan:** `cycle.md`\n"
        )
        self.commit()
        self.assertEqual(
            ("ledger.md",),
            budget.cycle_ledgers(self.root, "cycle.md", tree=cutoff),
        )
        self.assertEqual(
            ("later-ledger.md", "ledger.md"),
            budget.cycle_ledgers(self.root, "cycle.md"),
        )

    def test_cycle_ledger_scan_compares_the_plan_identity_in_both_layouts(
        self,
    ) -> None:
        # v153 CR-01: the staged replan reading passes the folded `Parent cycle`;
        # a layout-new ledger writes the physical plan path, so it found none.
        for number, root in enumerate(("docs/", "docs/plumbrule/")):
            with self.subTest(root=root):
                plan = f"{root}impl-guides/review-cycle-x-{number}.md"
                ledger = f"docs/cycle-state/review-cycle-x-{number}-ledger.md"
                (self.root / ledger).parent.mkdir(parents=True, exist_ok=True)
                (self.root / ledger).write_text(
                    f"# Iteration ledger\n\n**Cycle plan:** `{plan}`\n"
                )
                self.commit()
                trees = (*budget.LEDGER_TREES, self.git("rev-parse", "HEAD"))
                for spelling in (plan, f"docs/impl-guides/review-cycle-x-{number}.md"):
                    for tree in trees:
                        self.assertEqual(
                            (ledger,),
                            budget.cycle_ledgers(self.root, spelling, tree=tree),
                        )

    def test_cycle_identity_error_and_replay_measure_each_row(self) -> None:
        cases = (
            ("planned", 0, 0, 1, None),
            (
                "planned",
                1,
                0,
                1,
                "INNER_REDISPATCH: repeated planned work must be an explicit repair "
                "cycle: cycle 1 requested, no cycle used yet; the lawful cycle is "
                f"cycle 0; Next: {PREPARE} <request with cycle 0>",
            ),
            ("integration", 1, 1, 1, None),
            (
                "integration",
                0,
                1,
                1,
                "INNER_REDISPATCH: integration must retain the current cycle: cycle 0 "
                "requested, cycle 1 used; the lawful cycle is cycle 1, the current "
                f"one; Next: {PREPARE} <request with cycle 1>",
            ),
            ("repair", 1, 0, 1, None),
            (
                "repair",
                0,
                0,
                1,
                "INNER_REDISPATCH: extra passes must retain consecutive cycle "
                "identities: cycle 0 requested, no cycle used yet; the lawful cycle "
                f"is cycle 1, this pair's first; Next: {PREPARE} <request with cycle 1>",
            ),
            (
                "hunt",
                2,
                1,
                1,
                "INNER_REDISPATCH BLOCKED: extra cycle 2 exceeds 1/1 spent; extra launch denied. Formal-verifier readiness is not established by this launch input. Next: existing draft report preflight and before-verifier readiness; only a passing result admits formal impl-verify",
            ),
        )
        for kind, cycle, used, effective, expected in cases:
            with self.subTest(kind=kind, cycle=cycle):
                self.assertEqual(
                    expected,
                    budget.cycle_identity_error(kind, cycle, used, effective),
                )

        def row(kind: str, cycle: int, dispatch: str) -> tuple[str, ...]:
            values = (
                "guide.md",
                "initial",
                "1",
                str(cycle),
                kind,
                "1",
                "Agent 1",
                dispatch,
            )
            event = (
                "launch:"
                + hashlib.sha256(
                    json.dumps(values, separators=(",", ":")).encode()
                ).hexdigest()
            )
            return (*values, event)

        def make_ledger(cycles: list[int], grant_counts: tuple[int, ...]) -> str:
            rows = [
                row("planned" if cycle == 0 else "repair", cycle, f"d{index}")
                for index, cycle in enumerate(cycles)
            ]
            cost_rows = ["| " + " | ".join(values) + " |" for values in rows]
            lines = [
                budget.HEADING,
                budget.HEADER,
                "| " + " | ".join("---" for _ in budget.COLUMNS) + " |",
                *cost_rows,
                "",
                budget.AMENDMENT_HEADING,
                "| " + " | ".join(budget.AMENDMENT_COLUMNS) + " |",
                "| " + " | ".join("---" for _ in budget.AMENDMENT_COLUMNS) + " |",
            ]
            for index, count in enumerate(grant_counts):
                previous = index + 1
                values = (
                    "guide.md",
                    "initial",
                    str(previous),
                    "1",
                    str(previous + 1),
                    str(count),
                    budget._digest(rows[:count]),
                    "failed.md@" + "a" * 40,
                    "records/agent.jsonl",
                    f"message-{index}",
                    f"{index:064x}",
                    "operator quote",
                )
                event = "operator:" + budget._digest(values)
                lines.append("| " + " | ".join((*values, event)) + " |")
            return "\n".join(lines) + "\n"

        spa_cycles = [0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 2, 2, 2, 3, 3, 3, 3]
        self.assertIsNone(
            budget.replay_cycle_identities(
                make_ledger(spa_cycles, (4, 15)), "guide.md", "initial", 1
            )
        )
        self.assertEqual(
            "INNER_REDISPATCH: extra passes must retain consecutive cycle identities",
            budget.replay_cycle_identities(
                make_ledger([0, 1, 2, 1], (2,)), "guide.md", "initial", 1
            ),
        )

    def test_declare_reads_the_committed_reservation_and_never_reserves(self) -> None:
        # OP-25, CR-04: a planned run is reserved by a commit before it is
        # declared; a run that never launched is relaunched at no cost.
        runs = tempfile.TemporaryDirectory()
        self.addCleanup(runs.cleanup)
        first, second = (Path(runs.name).resolve() / name for name in ("a", "b"))
        planned = self.request()
        call = {
            "agent": "Agent 1",
            "runtime": "claude",
            "model_evidence": model_evidence(),
            "record": str(first / "records" / "agent1.jsonl"),
            "arguments": {"model": "claude-opus-5-6", "effort": "high"},
            "execution_budget": planned,
        }
        first.mkdir()
        (first / "calls.json").write_text(json.dumps([call]))
        with self.assertRaisesRegex(round_evidence.RoundEvidenceError, "reserve first"):
            round_evidence.declare(
                self.guide, 1, [call], first / "tier-resolution.json"
            )
        self.assertFalse((first / "tier-resolution.json").exists())
        self.admit(planned)
        round_evidence.declare(self.guide, 1, [call], first / "tier-resolution.json")
        second.mkdir()
        call["record"] = str(second / "records" / "agent1.jsonl")
        call["execution_budget"] = self.request(abandons=self.abandons(planned, first))
        self.admit(call["execution_budget"])
        round_evidence.declare(self.guide, 1, [call], second / "tier-resolution.json")
        call["execution_budget"] = self.request("repair", 1)
        self.admit(call["execution_budget"])
        round_evidence.declare(self.guide, 1, [call], self.root / "declaration.json")
        with self.assertRaisesRegex(budget.InnerRedispatchError, "exceeds 1/1"):
            self.admit(self.request("repair", 2))
        # A declaration names only the reservation its own base committed.
        call["execution_budget"] = planned
        with self.assertRaisesRegex(
            round_evidence.RoundEvidenceError, "reserved another dispatch"
        ):
            round_evidence.declare(self.guide, 1, [call], self.root / "refused.json")
        self.assertFalse((self.root / "refused.json").exists())
        self.assertEqual(
            [row[4] for row in budget._rows(self.ledger.read_text())],
            ["planned", "planned", "repair"],
        )
        self.assert_committed()

    def test_the_wave_driver_relaunches_a_run_under_any_records_root(self) -> None:
        from tests.test_wave_driver import LAUNCHABLE_GUIDE

        runs = tempfile.TemporaryDirectory()
        self.addCleanup(runs.cleanup)
        records_root = Path(runs.name).resolve() / "evidence" / "records.noindex"
        self.guide.write_text("**Parent cycle:** `cycle.md`\n\n" + LAUNCHABLE_GUIDE)
        self.commit()

        def prepare(run_id: str, request: dict[str, object]) -> None:
            wave_driver.prepare(
                claude_catalogue=self.model_catalogue,
                root=self.root,
                guide=self.guide,
                wave=1,
                base=self.git("rev-parse", "HEAD"),
                records_root=records_root,
                run_id=run_id,
                execution_budget=request,
            )

        first = self.request()
        prepare("wave1", first)
        claim = self.abandons(first, records_root / "wave1")
        relaunched = self.request(abandons=claim)
        prepare("wave1-relaunch", relaunched)
        text = self.ledger.read_text()
        self.assertEqual(
            [row[7] for row in budget._rows(text)],
            [first["dispatch"], relaunched["dispatch"]],
        )
        self.assertEqual(
            [row[:4] for row in budget._abandonments(text)],
            [
                (
                    first["dispatch"],
                    relaunched["dispatch"],
                    claim["run"],
                    claim["reason"],
                )
            ],
        )
        self.assert_committed()
        # Once a writer of the relaunched run has started, that run stays spent.
        calls = json.loads((records_root / "wave1-relaunch" / "calls.json").read_text())
        self.launched_transcript(calls[1]["arguments"]["prompt"])
        with self.assertRaisesRegex(budget.InnerRedispatchError, "Workflow transcript"):
            prepare(
                "wave1-third",
                self.request(
                    abandons=self.abandons(relaunched, records_root / "wave1-relaunch")
                ),
            )
        self.assertEqual(budget._rows(self.ledger.read_text()), budget._rows(text))

    def test_declare_requires_context_and_does_not_accept_writer_as_hunt(self) -> None:
        call = {
            "agent": "Agent 1",
            "runtime": "claude",
            "model_evidence": model_evidence(),
            "record": "worker.jsonl",
            "arguments": {"model": "claude-opus-5-6", "effort": "high"},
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
        self.assert_committed()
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

    def test_a_scoped_outcome_command_is_refused_as_not_the_closing_form(self) -> None:
        source = "docs/audits/source-report-20261019-1200.md"
        verification = "docs/impl-guides/fixture-verify-report-20261019-1200.md"
        (self.root / "docs/audits").mkdir(parents=True, exist_ok=True)
        (self.root / "docs/impl-guides").mkdir(parents=True, exist_ok=True)
        (self.root / source).write_text(
            "# Source findings\n\n## Findings\n\n"
            "| ID | Sev. | Finding |\n|---|---|---|\n| OP-01 | critical | A finding. |\n",
            encoding="utf-8",
        )
        (self.root / verification).write_text(
            "# Verification report\n\n## Card verification\n\n"
            "| Card | Outcome | Evidence |\n|---|---|---|\n"
            "| `docs/impl-guides/guide.md#IMPL-1` | verified | measured |\n",
            encoding="utf-8",
        )
        self.commit()
        metadata: dict[str, object] = {
            "protected_dispatch": {
                "root": str(self.root),
                "instruction": f"/outcome-review {source} {verification} "
                f"--scoped {source}#OP-01",
                "source_paths": ["guide.md", source, verification],
                "envelope": {},
            }
        }
        with self.assertRaisesRegex(
            budget.InnerRedispatchError,
            "protected outcome invocation is not the closing form",
        ):
            budget.protected_hunt(metadata, reserve=False)

    def test_closing_outcome_reads_its_sources_under_a_plumbrule_root(self) -> None:
        source = identity("docs/audits/source-report-20261019-1200.md")
        verification = identity(
            "docs/impl-guides/fixture-verify-report-20261019-1200.md"
        )
        for path, text in (
            (
                source,
                "# Source findings\n\n## Findings\n\n"
                "| ID | Sev. | Finding |\n|---|---|---|\n| OP-01 | critical | A finding. |\n",
            ),
            (
                verification,
                "# Verification report\n\n## Card verification\n\n"
                "| Card | Outcome | Evidence |\n|---|---|---|\n"
                "| `docs/impl-guides/guide.md#IMPL-1` | verified | measured |\n",
            ),
        ):
            physical = self.root / path.replace("docs/", "docs/plumbrule/", 1)
            physical.parent.mkdir(parents=True, exist_ok=True)
            physical.write_text(text, encoding="utf-8")
        self.commit()
        metadata = {
            "protected_dispatch": {
                "root": str(self.root),
                "instruction": f"/outcome-review {source} {verification}",
                "source_paths": [source, verification],
                "envelope": {},
            }
        }
        budget.protected_hunt(metadata, reserve=False)

    def test_a_reservation_is_one_commit_of_the_record_alone(self) -> None:
        original = self.ledger.read_text()
        head = self.git("rev-parse", "HEAD")
        reserved = self.admit(self.request("repair", 1))
        self.assertEqual(self.git("rev-parse", "HEAD"), reserved["commit"])
        self.assertEqual(self.git("rev-parse", "HEAD~1"), head)
        self.assertEqual(
            ["ledger.md"], self.git("diff", "--name-only", head, "HEAD").splitlines()
        )
        self.assert_committed()
        # A ledger no stage table is paired with commits alone; see `StageStartRowTests`
        # for the paired one, whose commit names the ledger and the table.
        self.assertEqual(None, reserved.get("stage_row"))
        # Restoring the record leaves the reservation committed and refuses.
        self.ledger.write_text(original)
        with self.assertRaisesRegex(budget.InnerRedispatchError, "uncommitted bytes"):
            self.admit(self.request("repair", 1))
        self.git("restore", "--source=HEAD", "--worktree", "ledger.md")
        # A staged path elsewhere refuses before anything is appended.
        (self.root / "unrelated.md").write_text("staged elsewhere\n")
        self.git("add", "unrelated.md")
        before = self.ledger.read_bytes()
        with self.assertRaisesRegex(budget.InnerRedispatchError, "staged paths"):
            self.admit(self.request(), wave=2, agents=("Agent 2",))
        self.assertEqual(
            (before, reserved["commit"]),
            (self.ledger.read_bytes(), self.git("rev-parse", "HEAD")),
        )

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
        self.assert_committed()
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
        self.assert_committed()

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
            "admitted verification replan"
            f"; {next_step(budget.REPLAN_COMMAND)}",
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
        self.assert_committed()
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

    def test_declare_takes_an_eff_replan_guides_source_as_first_pass_feedback(
        self,
    ) -> None:
        guide, source, decoy = self.eff_replan()
        call = {
            "agent": "Agent 1",
            "runtime": "claude",
            "model_evidence": model_evidence(),
            "record": "worker.jsonl",
            "arguments": {"model": "claude-opus-5-6", "effort": "high"},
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
        budget.admit(
            root=self.root,
            guide=guide,
            wave=1,
            agents=["Agent 1"],
            request=call["execution_budget"],
        )
        output = Path(outputs.name) / "declaration.json"
        declared = round_evidence.declare(guide, 1, [call], output)
        self.assertEqual(declared["agents"][0]["agent"], "Agent 1")
        self.assertTrue(output.exists())
        self.assertEqual(
            [row[:2] for row in budget._rows(self.ledger.read_text())],
            [("docs/plumbrule/impl-guides/eff-guide.md", source)],
        )
        self.assert_committed()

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
                    "selectors": {"model": "claude-opus-5-6", "effort": "xhigh"},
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
            "arguments": {"model": "claude-opus-5-6", "effort": "high"},
            "execution_budget": self.request("repair", 1),
        }
        self.admit(call["execution_budget"])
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
                    "selectors": {"model": "claude-opus-5-6", "effort": "xhigh"},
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
                        "selectors": {"model": "claude-opus-5-6", "effort": "xhigh"},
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


class StageStartRowTests(RedispatchFixture):
    """`prepare`'s reservation commit may carry the wave's launched stage row."""

    LEDGER = "cycle-ledger-1.md"
    STAGES = "cycle-stages-1.md"

    def setUp(self) -> None:
        super().setUp()
        self.git("mv", "ledger.md", self.LEDGER)
        self.ledger = self.root / self.LEDGER
        self.stages = self.root / self.STAGES
        self.stages.write_text(
            "# Stages\n\n**Cycle plan:** `cycle.md`\n\n"
            "| Lifecycle (guide) | impl | impl-verify | outcome-review | Terminator |\n"
            "|---|---|---|---|---|\n"
        )
        self.commit()

    def cell(self, wave: int = 1, state: str = "launched") -> str:
        return (
            f"**in flight** — wave {wave} of 2 {state} · dispatch `batch-1` "
            "· run `records/run-1`"
        )

    def reserve(
        self, stage_start: str | None, request: dict[str, object] | None = None
    ) -> dict[str, object]:
        return budget.admit(
            root=self.root,
            guide=self.guide,
            wave=1,
            agents=("Agent 1",),
            request=request or self.request(record=self.LEDGER),
            stage_start=stage_start,
        )

    def committed_paths(self) -> list[str]:
        return sorted(self.git("show", "--format=", "--name-only", "HEAD").splitlines())

    def rows(self) -> list[list[str]]:
        from tools import round_close

        lines = self.stages.read_text().splitlines()
        return [
            row
            for _, row in round_close._register_rows(
                lines, round_close.STAGE_HEADER, step="test"
            )[2]
        ]

    def test_a_paired_table_joins_the_reservation_commit(self) -> None:
        head = self.git("rev-parse", "HEAD")
        result = self.reserve(self.cell())
        self.assertEqual(self.git("rev-parse", "HEAD~1"), head)
        self.assertEqual(sorted([self.LEDGER, self.STAGES]), self.committed_paths())
        self.assertEqual(
            {"state": "written", "table": self.STAGES, "cell": self.cell()},
            result["stage_row"],
        )
        self.assertEqual(
            [["`guide.md`", self.cell(), "**owed**", "**owed**", "none"]], self.rows()
        )
        self.assertEqual(
            self.stages.read_text(), self.git("show", f"HEAD:{self.STAGES}") + "\n"
        )
        self.assertEqual("", self.git("status", "--porcelain"))

    def test_without_the_cell_the_commit_holds_the_ledger_alone(self) -> None:
        result = self.reserve(None)
        self.assertEqual([self.LEDGER], self.committed_paths())
        self.assertEqual(None, result.get("stage_row"))
        self.assertEqual([], self.rows())

    def assert_skipped(self, reason: str) -> None:
        result = self.reserve(self.cell())
        self.assertEqual("skipped", result["stage_row"]["state"])
        self.assertIn(reason, result["stage_row"]["reason"])
        self.assertEqual([self.LEDGER], self.committed_paths())

    def test_a_table_naming_another_cycle_plan_is_skipped(self) -> None:
        self.stages.write_bytes(
            self.stages.read_bytes().replace(b"`cycle.md`", b"`other.md`")
        )
        self.commit()
        foreign = self.stages.read_bytes()
        self.assert_skipped("names Cycle plan")
        self.assertEqual(foreign, self.stages.read_bytes())

    def test_a_table_with_uncommitted_bytes_is_skipped_and_kept(self) -> None:
        dirty = self.stages.read_bytes() + b"\n"
        self.stages.write_bytes(dirty)
        self.assert_skipped("not a clean committed table")
        self.assertEqual(dirty, self.stages.read_bytes())

    def test_a_guide_whose_latest_impl_is_done_is_skipped(self) -> None:
        done = "done — `docs/impl-guides/guide-report.md`"
        self.stages.write_bytes(
            self.stages.read_bytes()
            + f"| `guide.md` | {done} | **owed** | **owed** | none |\n".encode()
        )
        self.commit()
        committed = self.stages.read_bytes()
        self.assert_skipped("never to **in flight**")
        self.assertEqual(committed, self.stages.read_bytes())

    def test_a_cell_the_table_refuses_skips_the_row(self) -> None:
        original = self.stages.read_bytes()
        result = self.reserve(self.cell().replace("records/run-1", "records/run`1"))
        self.assertEqual("skipped", result["stage_row"]["state"])
        self.assertIn("not bounded", result["stage_row"]["reason"])
        self.assertEqual([self.LEDGER], self.committed_paths())
        self.assertEqual(original, self.stages.read_bytes())

    def test_no_paired_table_skips_the_row_with_its_reason(self) -> None:
        self.git("mv", self.STAGES, "other-stages.md")
        self.commit()
        result = self.reserve(self.cell())
        self.assertEqual(
            {
                "state": "skipped",
                "reason": "no stage table is paired with this ledger",
            },
            result["stage_row"],
        )
        self.assertEqual([self.LEDGER], self.committed_paths())

    def test_a_refused_reservation_commit_restores_both_files(self) -> None:
        from tools import lifecycle_gate_dispatch

        ledger, stages = self.ledger.read_bytes(), self.stages.read_bytes()
        head = self.git("rev-parse", "HEAD")
        with (
            patch.object(
                lifecycle_gate_dispatch,
                "admitted_commit",
                side_effect=lifecycle_gate_dispatch.DispatchRefused("refused"),
            ),
            self.assertRaisesRegex(budget.InnerRedispatchError, "was refused"),
        ):
            self.reserve(self.cell())
        self.assertEqual(
            (ledger, stages, head, "", ""),
            (
                self.ledger.read_bytes(),
                self.stages.read_bytes(),
                self.git("rev-parse", "HEAD"),
                self.git("status", "--porcelain"),
                self.git("diff", "--cached", "--name-only"),
            ),
        )

    def test_the_cli_and_a_hunt_commit_the_ledger_alone_over_a_paired_ledger(
        self,
    ) -> None:
        request = self.request(record=self.LEDGER)
        file = self.root / "request.json"
        file.write_text(json.dumps(request))
        completed = subprocess.run(
            [
                "python3",
                str(Path(budget.__file__)),
                *("--root", str(self.root), "--guide", str(self.guide)),
                *("--wave", "1", "--agent", "Agent 1", "--request", str(file)),
                "--reserve",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(0, completed.returncode, completed.stderr)
        self.assertEqual(None, json.loads(completed.stdout).get("stage_row"))
        self.assertEqual([self.LEDGER], self.committed_paths())
        self.assertEqual([], self.rows())
        self.commit()
        hunted = self.hunt(cycle=1)
        hunted["execution_budget"]["record"] = self.LEDGER
        hunted["protected_dispatch"]["envelope"]["hunt_brief"]["cost"]["record"] = (
            self.LEDGER
        )
        budget.protected_hunt(hunted, reserve=True)
        self.assertEqual([self.LEDGER], self.committed_paths())
        self.assertEqual([], self.rows())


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
                    "selectors": {"model": "claude-opus-5-6", "effort": "xhigh"},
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


class PreCloseSequenceContractTests(unittest.TestCase):
    """`wave_driver.py prepare` owns the wave's reservation, so none precedes it."""

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_no_reservation_fence_precedes_prepare_and_steps_run_contiguously(
        self,
    ) -> None:
        from markdown_it import MarkdownIt

        text = (
            Path(budget.__file__).resolve().parents[1]
            / "references"
            / "execution-cost-controls.md"
        ).read_text(encoding="utf-8")
        section = text.split("\n## Pre-close sequence\n", 1)[1].split("\n## ", 1)[0]
        tokens = MarkdownIt().parse(section)
        fences = [tok.content for tok in tokens if tok.type == "fence"]
        prepare = next(i for i, f in enumerate(fences) if "wave_driver.py prepare" in f)
        self.assertEqual(
            [],
            [
                f
                for f in fences[:prepare]
                if "inner_redispatch.py" in f and "--reserve" in f
            ],
        )
        steps = [
            int(tok.info)
            for tok in tokens
            if tok.type == "list_item_open" and tok.markup == "."
        ]
        self.assertEqual(list(range(1, 5)), steps)


class InRoundImplementObservationTests(RedispatchFixture):
    """`pragmatic-review-report-v107.md#CR-01`/`#CR-02`: the consumer shape.

    Wave 1 is reserved and closed under limit 1, one writer is blocked, and an
    `implement` O(1) in delivery round 1 persists the in-flight attempt with its
    costs unchanged. That row changes no admission; a closed-round row does.
    """

    guide_ref = "docs/impl-guides/guide.md"

    def setUp(self) -> None:
        super().setUp()
        directory = self.root / "docs/impl-guides"
        directory.mkdir(parents=True)
        self.guide = self.guide.rename(directory / "guide.md")
        self.ledger.write_text(
            self.ledger.read_text()
            + "\n| Iter | Delivery round | Phase | Current guide |\n|---|---|---|---|\n"
            + f"| 0 | 0 | package | `{self.guide_ref}` |\n"
        )
        self.commit()
        self.admit(self.request())

    def observe(self, phase: str) -> None:
        row = f"| 0 | 0 | package | `{self.guide_ref}` |\n"
        self.ledger.write_text(
            self.ledger.read_text().replace(
                row, row + f"| 1 | 1 | {phase} | `{self.guide_ref}` |\n"
            )
        )
        self.commit()

    def dry_runs(self) -> tuple[object, object]:
        repair = self.admit(self.request("repair", 1), reserve=False)
        planned = self.admit(self.request(), wave=2, agents=("Agent 2",), reserve=False)
        return (repair["used"], repair["limit"]), (planned["used"], planned["limit"])

    def grant(self) -> dict[str, object]:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        native = Path(folder.name) / "parent.jsonl"
        message = {
            "id": "user-1",
            "role": "user",
            "type": "message",
            "content": [{"type": "input_text", "text": "Add two repair cycles."}],
        }
        native.write_text(
            json.dumps({"type": "session_meta", "payload": {"id": "parent"}})
            + "\n"
            + json.dumps(
                {
                    "type": "response_item",
                    "timestamp": "2026-11-26T10:00:00Z",
                    "payload": message,
                }
            )
            + "\n"
        )
        return {
            "record": "ledger.md",
            "feedback": "initial",
            "additional": 2,
            "native": str(native),
            "message": "user-1",
        }

    def test_an_in_round_implement_observation_keeps_the_unspent_cap(self) -> None:
        before = self.dry_runs()
        self.assertEqual(((1, 1), (0, 1)), before)
        self.observe("implement")
        self.assertEqual(before, self.dry_runs())
        self.admit(self.request("repair", 1))
        granted = budget.amend(root=self.root, guide=self.guide, request=self.grant())
        self.assertEqual(3, granted["effective_limit"])

    def test_an_unspent_cap_amendment_names_the_next_repair_cycle(self) -> None:
        for phase in (None, "implement"):
            if phase is not None:
                self.observe(phase)
            with self.subTest(phase=phase):
                with self.assertRaises(budget.InnerRedispatchError) as caught:
                    budget.amend(root=self.root, guide=self.guide, request=self.grant())
                self.assertEqual(
                    "INNER_REDISPATCH: operator recovery requires the recorded cap "
                    "to be spent; 0 of 1 cycles are reserved, so reserve repair "
                    "cycle 1 first; no observation or amendment is owed"
                    f"; {next_step(REPAIR_CYCLE_ONE)}",
                    str(caught.exception),
                )

    def test_the_next_repair_cycle_is_the_one_admission_takes(self) -> None:
        """`batch_repair_cycle` answers what `admit` admits, before anything is reserved."""

        def lawful(wave: int, agent: str) -> int | None:
            return budget.batch_repair_cycle(
                self.root,
                self.guide_ref,
                self.guide.read_text(),
                self.request(),
                wave,
                [agent],
            )

        self.assertEqual(1, lawful(1, "Agent 1"))
        self.admit(self.request("repair", 1, dispatch="repair-1"))
        # The batch had its repair; another wave still takes the same cycle.
        self.assertIsNone(lawful(1, "Agent 1"))
        self.assertEqual(1, lawful(2, "Agent 2"))
        with self.assertRaisesRegex(budget.InnerRedispatchError, "BLOCKED"):
            self.admit(self.request("repair", 2, dispatch="repair-2"), reserve=False)
        self.admit(
            self.request("repair", 1, dispatch="repair-3"),
            wave=2,
            agents=("Agent 2",),
            reserve=False,
        )

    def test_a_narrower_repair_cannot_take_a_card_again_under_another_writer(
        self,
    ) -> None:
        """16.15.0: a joined repair was `Agent 1`; its card alone went out again as `Agent 2`."""
        self.guide.write_text(
            self.guide.read_text()
            .replace("`b.py`", "`a.py`")
            .replace("— IMPL-2 —", "— IMPL-2, IMPL-3 —")
        )
        report = self.root / "docs/impl-guides/guide-verify-report-20261126-1300.md"
        report.write_text(
            f"**Source:** `{self.guide_ref}`, `docs/impl-guides/impl.md`, `none`\n\n"
            "## Card verification\n\n| Card | Status |\n|---|---|\n"
            f"| {self.guide_ref}#IMPL-1 | partial |\n| {self.guide_ref}#IMPL-2 | partial |\n"
        )
        self.commit()
        feedback = report.relative_to(self.root).as_posix()

        def repair(
            cycle: int,
            wave: int,
            agent: str,
            cards: list[str] | None,
            reserve: bool = False,
            kind: str = "repair",
        ) -> dict[str, object]:
            request = self.request(kind, cycle, feedback=feedback)
            self.sent = request
            return budget.admit(
                root=self.root,
                guide=self.guide,
                wave=wave,
                agents=[agent],
                request=request,
                reserve=reserve,
                cards=cards,
                verification=feedback,
            )

        # A row names the selected cards, so Agent 2's other card stays free.
        repair(1, 2, "Agent 2", ["IMPL-3"], reserve=True)
        self.assertEqual("Agent 2 [IMPL-3]", self.last_row()[6])
        repair(1, 1, "Agent 1", ["IMPL-1", "IMPL-2"], reserve=True)
        self.assertEqual("Agent 1 [IMPL-1 IMPL-2]", self.last_row()[6])

        def reserved(cards: list[str]) -> tuple[str, str]:
            return budget.reserved_at(
                self.root,
                self.git("rev-parse", "HEAD"),
                self.sent,
                guide=self.guide_ref,
                wave=1,
                agents=["Agent 1"],
                cards=cards,
            )

        # A retry of the reservation launches its own cards and no other.
        self.assertEqual("ledger.md", reserved(["IMPL-1"])[0])
        with self.assertRaisesRegex(budget.InnerRedispatchError, "other cards"):
            reserved(["IMPL-1", "IMPL-3"])
        # The hint and the admission answer alike, also for work called planned.
        self.assertIsNone(
            budget.batch_repair_cycle(
                self.root,
                self.guide_ref,
                self.guide.read_text(),
                self.sent,
                3,
                ["Agent 9"],
                ["IMPL-2"],
            )
        )
        with self.assertRaisesRegex(budget.InnerRedispatchError, "repeated planned"):
            repair(0, 2, "Agent 2", ["IMPL-2"], kind="planned")
        # Without a selection the row stands for every card of its writers.
        with self.assertRaisesRegex(budget.InnerRedispatchError, "next cycle"):
            repair(1, 2, "Agent 2", None)
        for wave in (1, 2):
            with (
                self.subTest(wave=wave),
                self.assertRaises(budget.InnerRedispatchError) as caught,
            ):
                repair(1, wave, "Agent 2", ["IMPL-2"])
            # The limit is spent, so the refusal names the operator's grant.
            self.assertEqual(
                "INNER_REDISPATCH: repeated hunt/repair needs the next cycle; no extra "
                f"launch in a spent pass; {next_step(budget.AMEND_COMMAND)}",
                str(caught.exception),
            )

    def last_row(self) -> tuple[str, ...]:
        return budget._rows(self.git("show", "HEAD:ledger.md"))[-1]

    def test_a_row_without_cards_is_read_by_its_writers_alone(self) -> None:
        """Every ledger written before the cards were recorded keeps its answers."""

        def row(wave: int, cell: str) -> tuple[str, ...]:
            return ("g", "v", "1", "1", "repair", str(wave), cell, "d", "e")

        old, new = row(1, "Agent 1,Agent 3"), row(1, "Agent 1 [IMPL-1 IMPL-5]")
        for rows, wave, agent, cards, repeats in (
            ([old], 1, "Agent 3", ["IMPL-5"], True),
            ([old], 1, "Agent 2", ["IMPL-1"], False),
            ([old], 2, "Agent 1", ["IMPL-1"], False),
            ([new], 1, "Agent 1", ["IMPL-9"], True),
            ([new], 2, "Agent 5", ["IMPL-5"], True),
            ([new], 2, "Agent 5", ["IMPL-6"], False),
        ):
            with self.subTest(cell=rows[0][6], wave=wave, agent=agent, cards=cards):
                self.assertEqual(
                    rows if repeats else [],
                    budget._repeated_batch(rows, wave, [agent], cards),
                )

    def test_a_closed_round_observation_still_spends_the_initial_attempt(
        self,
    ) -> None:
        self.observe("verify dirty")
        with self.assertRaisesRegex(budget.InnerRedispatchError, "already spent"):
            self.admit(self.request("repair", 1), reserve=False)

    def test_verification_feedback_admits_the_next_round_over_the_implement_row(
        self,
    ) -> None:
        self.observe("implement")
        report = self.root / "docs/impl-guides/guide-verify-report-20261126-1300.md"
        report.write_text(
            f"**Source:** `{self.guide_ref}`, `docs/impl-guides/impl.md`, `none`\n\n"
            "## Card verification\n\n| Card | Status |\n|---|---|\n"
            f"| {self.guide_ref}#IMPL-1 | partial |\n"
        )
        self.commit()
        feedback = report.relative_to(self.root).as_posix()
        repair = self.admit(self.request("repair", 1, feedback=feedback), reserve=False)
        planned = self.admit(
            self.request(feedback=feedback), wave=2, agents=("Agent 2",), reserve=False
        )
        self.assertEqual(
            ((1, 1), (0, 1)),
            ((repair["used"], repair["limit"]), (planned["used"], planned["limit"])),
        )


class RepairAttemptGrantTests(RedispatchFixture):
    """`pragmatic-review-report-v162.md#CR-01` instance 8: abdiag's spent repair attempt.

    Round 1 is verified dirty and observed. The repair attempt that verification
    feeds reserved its one cycle, and a toolkit refusal voided the writer's work.
    The operator's grant continues that attempt, keyed by its exact (guide,
    feedback) pair, under every safeguard of the initial route.
    """

    guide_ref = "docs/impl-guides/guide.md"
    feedback = "docs/impl-guides/guide-verify-report-20261202-0014.md"
    session = "claude-repair-session"
    quote = "Tak, od zapisanego patcha (Recommended)"

    def setUp(self) -> None:
        super().setUp()
        directory = self.root / "docs/impl-guides"
        directory.mkdir(parents=True)
        self.guide = self.guide.rename(directory / "guide.md")
        row = f"| 0 | 0 | package | `{self.guide_ref}` |\n"
        self.ledger.write_text(
            self.ledger.read_text()
            + "\n| Iter | Delivery round | Phase | Current guide |\n|---|---|---|---|\n"
            + row
        )
        self.commit()
        self.admit(self.request())
        self.ledger.write_text(
            self.ledger.read_text().replace(
                row, row + f"| 1 | 1 | verify dirty | `{self.guide_ref}` |\n"
            )
        )
        self.verification(self.feedback, "none")
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.native = Path(folder.name) / f"{self.session}.jsonl"
        typed = {
            "type": "user",
            "userType": "external",
            "isSidechain": False,
            "sessionId": self.session,
            "origin": {"kind": "human"},
            "promptSource": "typed",
        }
        self.native.write_text(
            "".join(
                json.dumps(row) + "\n"
                for row in (
                    {
                        **typed,
                        "uuid": "notification-1",
                        "origin": {"kind": "task-notification"},
                        "message": {
                            "role": "user",
                            "content": "<task-notification>done</task-notification>",
                        },
                    },
                    {
                        **typed,
                        "uuid": "typed-1",
                        "message": {"role": "user", "content": self.quote},
                    },
                    {
                        **typed,
                        "uuid": "typed-2",
                        "message": {"role": "user", "content": "Tak."},
                    },
                )
            )
        )

    def verification(self, path: str, previous: str) -> None:
        (self.root / path).write_text(
            f"**Source:** `{self.guide_ref}`, `docs/impl-guides/impl.md`, `{previous}`\n"
            f"**Previous verification-chain head:** `{previous}`\n\n"
            "## Card verification\n\n| Card | Status |\n|---|---|\n"
            f"| {self.guide_ref}#IMPL-1 | partial |\n"
        )
        self.commit()

    def repair(self, cycle: int, **overrides: object) -> dict[str, object]:
        return self.request("repair", cycle, feedback=self.feedback, **overrides)

    def grant(self, message: str = "typed-1", **overrides: object) -> dict[str, object]:
        request = {
            "record": "ledger.md",
            "feedback": self.feedback,
            "additional": 1,
            "report": "none",
            "native": str(self.native),
            "message": message,
            **overrides,
        }
        with patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": self.session}):
            return budget.amend(root=self.root, guide=self.guide, request=request)

    def test_a_spent_repair_attempt_takes_the_operators_claude_code_grant(self) -> None:
        self.admit(self.repair(1))
        with self.assertRaisesRegex(budget.InnerRedispatchError, "exceeds 1/1 spent"):
            self.admit(self.repair(2), reserve=False)
        spent = budget._rows(self.ledger.read_text())
        granted = self.grant()
        amendment = budget._amendments(self.ledger.read_text())[0]
        self.assertEqual(
            (2, False, (self.guide_ref, self.feedback, "1", "1", "2", "2", "none")),
            (
                granted["effective_limit"],
                granted["reserved"],
                amendment[:6] + amendment[7:8],
            ),
        )
        self.assertEqual(("typed-1", self.quote), (amendment[9], amendment[11]))
        self.commit()
        admitted = self.admit(self.repair(2))
        self.assertEqual((2, 2), (admitted["used"], admitted["limit"]))
        self.assert_committed()
        with self.assertRaisesRegex(budget.InnerRedispatchError, "exceeds 2/2 spent"):
            self.admit(self.repair(3), reserve=False)
        rows = budget._rows(self.ledger.read_text())
        self.assertEqual((spent, {"1"}), (rows[:2], {row[2] for row in rows}))
        # Keyed by its pair: the grant never extends the initial attempt.
        self.assertEqual(
            1,
            budget._effective_limit(
                self.ledger.read_text(), self.guide_ref, "initial", 1
            ),
        )
        self.assertIsNone(
            budget.replay_cycle_identities(
                self.ledger.read_text(), self.guide_ref, self.feedback, 1
            )
        )
        with self.assertRaisesRegex(budget.InnerRedispatchError, "already used"):
            self.grant()

    def test_a_repair_grant_keeps_the_initial_routes_refusals(self) -> None:
        with self.assertRaises(budget.InnerRedispatchError) as caught:
            self.grant()
        self.assertEqual(
            "INNER_REDISPATCH: operator recovery requires the recorded cap to be spent; "
            "0 of 1 cycles are reserved, so reserve repair cycle 1 first; no "
            "observation or amendment is owed"
            f"; {next_step(REPAIR_CYCLE_ONE)}",
            str(caught.exception),
        )
        self.admit(self.repair(1))
        other = "docs/impl-guides/other-verify-report-20261202-0014.md"
        (self.root / other).write_text(
            "**Source:** `docs/impl-guides/other.md`, `docs/impl-guides/impl.md`, `none`\n\n"
            "## Card verification\n\n| Card | Status |\n|---|---|\n"
            "| docs/impl-guides/other.md#IMPL-1 | partial |\n"
        )
        self.commit()
        original = self.ledger.read_bytes()
        for change, refusal in (
            (
                {"feedback": other},
                "feedback is not this guide's exact verification head",
            ),
            (
                {"report": f"{self.feedback}@{'0' * 40}"},
                "its report provenance is none",
            ),
        ):
            with (
                self.subTest(change=change),
                self.assertRaisesRegex(budget.InnerRedispatchError, refusal),
            ):
                self.grant(**change)
        self.assertEqual(original, self.ledger.read_bytes())
        self.grant()
        self.commit()
        # v162 instance 6: no free planned dispatch of the repaired batch.
        with self.assertRaisesRegex(
            budget.InnerRedispatchError,
            r"already dispatched wave 1 as repair \| 1; the next is repair \| 2",
        ):
            self.admit(self.request(feedback=self.feedback), reserve=False)
        # A verification of the attempt after the grant point ends it.
        self.verification(
            "docs/impl-guides/guide-verify-report-20261202-0200.md", self.feedback
        )
        for attempt in (
            lambda: self.admit(self.repair(2), reserve=False),
            lambda: self.grant("typed-2"),
        ):
            with self.assertRaisesRegex(
                budget.InnerRedispatchError, "has a committed successor"
            ):
                attempt()

    def test_an_implementation_report_ends_a_repair_attempts_grant(self) -> None:
        self.admit(self.repair(1))
        report = "docs/impl-guides/guide-impl-report-20261202-0100.md"
        (self.root / report).write_text(
            f"# Implementation\n\n**Source:** `{self.guide_ref}`, `{self.feedback}`\n\n"
            "## Card results\n\n| Card | Result |\n|---|---|\n"
            f"| `{self.guide_ref}#IMPL-1` | implemented |\n"
        )
        self.commit()
        with self.assertRaises(budget.InnerRedispatchError) as caught:
            self.grant()
        self.assertEqual(
            f"INNER_REDISPATCH: {report} already reports the attempt fed by "
            f"{self.feedback}; an operator grant ends at its implementation report. "
            f"Verify it (/impl-verify {self.guide_ref} {report}); its verification "
            "feeds the next attempt under a fresh limit"
            f"; {next_step(f'/impl-verify {self.guide_ref} {report}')}",
            str(caught.exception),
        )
        self.git("rm", "-q", "--", report)
        self.commit()
        self.grant()
        self.commit()
        (self.root / report).write_text(
            f"# Implementation\n\n**Source:** `{self.guide_ref}`, `{self.feedback}`\n\n"
            "## Card results\n\n| Card | Result |\n|---|---|\n"
            f"| `{self.guide_ref}#IMPL-1` | implemented |\n"
        )
        self.commit()
        with self.assertRaisesRegex(
            budget.InnerRedispatchError, "continues the pending attempt"
        ):
            self.admit(self.repair(2), reserve=False)


class AttemptOwnerRoutingTests(RedispatchFixture):
    """Reservation rows are read as attempts through `tools/attempt_identity.py`."""

    THREE_WAVES = (
        "**Parent cycle:** `cycle.md`\n**Start profile:** default\n\n"
        "## Execution plan\n**Internal redispatch limit:** 3\n\n"
        "### Guide execution wave 1 (parallel)\n"
        "- **Agent 1 — Workstream X: first** — IMPL-1 — files: `a.py` — complexity: M — reasoning: high\n"
        "### Guide execution wave 2 (parallel)\n"
        "- **Agent 2 — Workstream Y: second** — IMPL-2 — files: `b.py` — complexity: M — reasoning: high\n"
        "### Guide execution wave 3 (parallel)\n"
        "- **Agent 3 — Workstream Z: third** — IMPL-3 — files: `c.py` — complexity: M — reasoning: high\n"
    )

    def refused(self, request: object, expected: str) -> None:
        """*request* is refused with *expected*, compared up to any appended route."""
        with self.assertRaises(budget.InnerRedispatchError) as caught:
            self.admit(request)
        self.assertEqual(str(caught.exception)[: len(expected)], expected)

    def cost_row(self, guide: str, cycle: int, dispatch: str) -> str:
        values = (guide, "initial", "2", str(cycle), "repair", "1", "Agent 1", dispatch)
        digest = hashlib.sha256(json.dumps(values, separators=(",", ":")).encode())
        return "| " + " | ".join((*values, "launch:" + digest.hexdigest())) + " |\n"

    def test_every_wave_of_one_repair_attempt_reserves_its_cycle(self) -> None:
        self.guide.write_text(self.THREE_WAVES)
        self.commit()
        self.admit(self.request("repair", 1))
        used = [
            self.admit(self.request("repair", 2), wave=wave, agents=(agent,))["used"]
            for wave, agent in ((1, "Agent 1"), (2, "Agent 2"), (3, "Agent 3"))
        ]
        rows = budget._rows(self.ledger.read_text())
        self.assertEqual(used, [2, 2, 2])
        self.assertEqual(
            [(row[3], row[4], row[5]) for row in rows],
            [
                ("1", "repair", "1"),
                ("2", "repair", "1"),
                ("2", "repair", "2"),
                ("2", "repair", "3"),
            ],
        )
        self.assertEqual(
            budget.replay_cycle_identities(
                self.ledger.read_text(), "guide.md", "initial", 3
            ),
            None,
        )
        # The next pass of the same pair takes the next integer, never a skip.
        self.refused(
            self.request("repair", 4),
            "INNER_REDISPATCH: extra passes must retain consecutive cycle identities",
        )
        self.assertEqual(self.admit(self.request("repair", 3))["used"], 3)

    def test_a_row_spelled_at_the_guides_other_path_is_the_same_attempt(self) -> None:
        guide = self.root / "docs/plumbrule/impl-guides/g.md"
        guide.parent.mkdir(parents=True)
        guide.write_text(
            self.guide.read_text().replace(
                "## Execution plan",
                "## Execution plan\n**Internal redispatch limit:** 2",
            )
        )
        self.guide = guide
        self.ledger.write_text(
            self.ledger.read_text()
            + "\n"
            + budget.HEADING
            + "\n\n"
            + budget.HEADER
            + "\n| "
            + " | ".join("---" for _ in budget.COLUMNS)
            + " |\n"
            + self.cost_row("docs/impl-guides/g.md", 1, "spelled-1")
        )
        self.commit()
        self.refused(
            self.request("repair", 1),
            "INNER_REDISPATCH: repeated hunt/repair needs the next cycle",
        )
        self.assertEqual(self.admit(self.request("repair", 2))["used"], 2)
        self.assertEqual(
            budget.replay_cycle_identities(
                self.ledger.read_text(),
                "docs/plumbrule/impl-guides/g.md",
                "initial",
                2,
            ),
            None,
        )
        self.assertEqual(
            budget._effective_limit(
                self.ledger.read_text(), "docs/plumbrule/impl-guides/g.md", "initial", 2
            ),
            2,
        )


class BudgetAmendmentsRequestTests(RedispatchFixture):
    """The request's optional `budget_amendments` is one list of non-empty paths."""

    MESSAGE = "INNER_REDISPATCH: budget_amendments must be a list of non-empty strings"
    MALFORMED = ("docs/audits/operator-decisions-a.md", [""], [1], {"a": "b"}, None)

    def test_the_reader_is_empty_without_a_field_and_returns_a_valid_list(self) -> None:
        approvals = [
            "docs/audits/operator-decisions-b.md",
            "docs/cycle-state/x-decisions.md",
        ]
        for request in (None, [], "text", self.request()):
            with self.subTest(request=request):
                self.assertEqual([], budget.budget_amendments(request))
        self.assertEqual(
            approvals,
            budget.budget_amendments(self.request(budget_amendments=approvals)),
        )

    def test_the_reader_refuses_each_malformed_value_by_name(self) -> None:
        for value in self.MALFORMED:
            with self.subTest(value=value):
                with self.assertRaises(budget.InnerRedispatchError) as refusal:
                    budget.budget_amendments(self.request(budget_amendments=value))
                self.assertTrue(str(refusal.exception).startswith(self.MESSAGE))

    def test_a_malformed_field_is_refused_before_any_replay_or_reservation(
        self,
    ) -> None:
        from tools import round_close

        before = self.ledger.read_text()
        for value in self.MALFORMED:
            with (
                self.subTest(value=value),
                patch.object(round_close, "cycle_state") as state,
            ):
                with self.assertRaises(budget.InnerRedispatchError) as refusal:
                    self.admit(self.request(budget_amendments=value))
                self.assertTrue(str(refusal.exception).startswith(self.MESSAGE))
                with self.assertRaises(budget.InnerRedispatchError) as reserved:
                    budget.reserved_at(
                        self.root,
                        "a" * 40,
                        self.request(budget_amendments=value),
                        guide="guide.md",
                        wave=1,
                        agents=("Agent 1",),
                    )
                self.assertTrue(str(reserved.exception).startswith(self.MESSAGE))
                state.assert_not_called()
        self.assertEqual(before, self.ledger.read_text())

    def test_another_unknown_field_is_still_an_inexact_request(self) -> None:
        for request in (
            self.request(budgets=["x"]),
            self.request(budget_amendments=[], budgets=["x"]),
        ):
            with self.subTest(request=request):
                with self.assertRaises(budget.InnerRedispatchError) as refusal:
                    self.admit(request)
                self.assertTrue(
                    str(refusal.exception).startswith(
                        "INNER_REDISPATCH: launch needs exact execution_budget"
                    )
                )

    def test_a_valid_field_is_admitted_and_reserves(self) -> None:
        admitted = self.admit(
            self.request(budget_amendments=["docs/audits/operator-decisions-a.md"])
        )
        self.assertEqual(
            (True, "ledger.md"), (admitted["reserved"], admitted["record"])
        )


class PreVerifyResumedDispatchTests(RedispatchFixture):
    """A round a committed pre-verify act resumes is a fresh attempt keyed by that act."""

    ACT = "docs/audits/operator-decisions-20260101-1340-resume.md#RESUME-01"

    def act(self, **changes: object):
        """`global_gate_resumption.read` returning this guide's pre-verify act."""
        from tools import global_gate_resumption

        record = {"report": None, "guide": "guide.md", "feedback": "none", **changes}
        return patch.object(global_gate_resumption, "read", return_value=record)

    def test_a_first_attempts_resumed_round_reserves_under_the_default_limit(
        self,
    ) -> None:
        self.admit(self.request())
        self.admit(self.request("repair", 1))
        # The stopped first attempt has spent its one repair cycle.
        with self.assertRaisesRegex(budget.InnerRedispatchError, "cycle 2 exceeds 1/1"):
            self.admit(self.request("repair", 2))
        with self.act() as read:
            self.assertEqual(0, self.admit(self.request(feedback=self.ACT))["used"])
            resumed = self.request("repair", 1, feedback=self.ACT)
            self.assertEqual(1, self.admit(resumed)["used"])
            with self.assertRaisesRegex(
                budget.InnerRedispatchError, "cycle 2 exceeds 1/1"
            ):
                self.admit(self.request("repair", 2, feedback=self.ACT))
            # The writer declaration reads the act fed by the stopped head `none`.
            round_evidence.writer_budget_scope(
                self.root, self.guide, self.guide.read_text(), resumed, None
            )
            with self.assertRaisesRegex(
                round_evidence.RoundEvidenceError, "differs from the admitted"
            ):
                round_evidence.writer_budget_scope(
                    self.root, self.guide, self.guide.read_text(), resumed, "v.md"
                )
        # The last read is the declaration's; macOS reaches /tmp through /private.
        self.assertEqual(
            (self.root.resolve(), self.ACT),
            (read.call_args.args[0].resolve(), read.call_args.args[1]),
        )
        self.assertEqual(
            [("initial", "0"), ("initial", "1"), (self.ACT, "0"), (self.ACT, "1")],
            [(row[1], row[3]) for row in budget._rows(self.ledger.read_text())],
        )
        self.assert_committed()

    def test_only_a_committed_pre_verify_act_of_this_guide_keys_an_attempt(
        self,
    ) -> None:
        before = self.ledger.read_bytes()
        for name, changes in (
            ("blocked report", {"report": "docs/impl-guides/v.md"}),
            ("another guide", {"guide": "other.md"}),
        ):
            with (
                self.subTest(name),
                self.act(**changes),
                self.assertRaisesRegex(budget.InnerRedispatchError, "no pre-verify"),
            ):
                self.admit(self.request(feedback=self.ACT))
        # Unpatched, the act is read from committed bytes and none exist.
        with self.assertRaises(budget.InnerRedispatchError) as refusal:
            self.admit(self.request(feedback=self.ACT))
        self.assertIn("resume.md' resolves to 0 files", str(refusal.exception))
        self.assertEqual(1, str(refusal.exception).count("Next: "))
        self.assertEqual(before, self.ledger.read_bytes())


class RefusalRouteTests(unittest.TestCase):
    """OP-03 (IMPL-17): each refusal of this file ends with its lawful next step."""

    def test_every_toolkit_route_names_the_resolved_toolkit(self) -> None:
        # v164 CR-01: a consumer cannot run a target-relative `python3 tools/…`.
        routes = {
            name: value
            for name, value in vars(budget).items()
            if name.endswith("_COMMAND")
            and isinstance(value, str)
            and value.startswith("python3 ")
        }
        self.assertEqual(
            sorted(routes),
            [
                "AMEND_COMMAND",
                "HUNT_COMMAND",
                "LEDGER_INIT_COMMAND",
                "OBSERVE_COMMAND",
                "REPLAN_COMMAND",
                "RESERVED_CLOSE_COMMAND",
                "RESERVE_COMMAND",
            ],
        )
        self.assertEqual(
            [
                name
                for name, value in sorted(routes.items())
                if not value.startswith("python3 <resolved-toolkit>/tools/")
            ],
            [],
        )

    def test_a_cycle_refusal_names_the_used_and_the_lawful_cycles(self) -> None:
        refusal = (
            "INNER_REDISPATCH: extra passes must retain consecutive cycle "
            "identities: cycle {requested} requested, cycle {used} used; the "
            "lawful cycle is cycle {used} for another wave of this attempt, or "
            "cycle {next} for the next attempt of this (guide, feedback) pair; "
            "Next: {prepare} <request with cycle {used} or {next}>"
        )
        self.assertEqual(
            [
                budget.cycle_identity_error("repair", 3, 1, 9),
                budget.cycle_identity_error("repair", 8, 5, 9),
                budget.cycle_identity_error("repair", 2, 1, 9),
            ],
            [
                refusal.format(requested=3, used=1, next=2, prepare=PREPARE),
                refusal.format(requested=8, used=5, next=6, prepare=PREPARE),
                None,
            ],
        )

    def test_the_blocked_refusal_keeps_its_one_next(self) -> None:
        refusal = budget.cycle_identity_error("repair", 2, 1, 1)
        self.assertEqual(
            (str(refusal).count("Next: "), refusal),
            (1, budget.attempt_identity.cycle_identity_error("repair", 2, 1, 1)),
        )

    def test_a_malformed_committed_cost_row_names_the_none_route(self) -> None:
        text = (
            f"{budget.HEADING}\n\n{budget.HEADER}\n"
            "| " + " | ".join("---" for _ in budget.COLUMNS) + " |\n| a | b |\n"
        )
        with self.assertRaises(budget.InnerRedispatchError) as caught:
            budget._rows(text)
        self.assertEqual(
            str(caught.exception),
            f"INNER_REDISPATCH: malformed execution cost row; {next_step()}",
        )

    def test_the_three_files_are_swept_and_their_tables_complete(self) -> None:
        from tests import test_refusal_route_census as census

        files = (
            "tools/inner_redispatch.py",
            "tools/report_kit.py",
            "tools/report_preflight.py",
        )
        root = Path(__file__).resolve().parents[1]
        tables = census.load_route_tables()
        self.assertEqual(
            (
                [
                    site
                    for site in census.refusal_route_census(root)
                    if site.split(":")[0] in files
                ],
                [tables[path][1] for path in files],
            ),
            ([], [True, True, True]),
        )
