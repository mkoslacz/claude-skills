"""A session pin cannot turn three routed card tiers into inherited Opus launches."""

from __future__ import annotations

import copy
import hashlib
import json
import shlex
import sys
import tempfile
import unittest
from functools import partial
from pathlib import Path
from unittest.mock import patch

from tests.claude_model_fixture import evidence as model_evidence
from tools import round_evidence as evidence
from tools import tier_honouring as tier
from tools.delegated_routing import (
    RoutingRefusal,
    codex_retry,
    effort_at_or_above,
    executor_choice_proof,
    stage_due,
    validate_request,
)
from tools.launch_preconditions import read_runtime_contract
from tools.wave_driver import WaveDriverError, retain_workflow_records
from tools.workflow_codex import LAUNCHER_REATTACH_ATTEMPTS, STAGE_ROLES

#: The Claude Code session an executor act names, as `<runtime>:<session id>`.
SESSION = "0a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c4d"
INVOCATION = f"claude-code:{SESSION}"


class DelegatedRoutingTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.register = self.root / "docs" / "cycle-state" / "decisions.md"
        self.register.parent.mkdir(parents=True)
        self.guide = self.root / "guide.md"
        self.guide.write_text(
            "**Start profile:** default\n\n"
            "Operator brief: Model sesji: dokładnie claude-opus-5-6.\n"
            "Handoff: delegated implementation and verification must use the same explicitly requested model.\n\n"
            "## Execution plan\n\n### Guide execution wave 1\n"
            + "".join(
                f"- **Agent {i} — Workstream X: fixture** — IMPL-{i} — files: `{i}.py` — complexity: S — reasoning: {name}\n"
                for i, name in enumerate(tier.TIER_WORDS, 1)
            )
        )
        self.calls = [
            {
                "agent": f"Agent {i}",
                "runtime": "claude",
                "model_evidence": model_evidence(),
                "record": f"agent-{i}.jsonl",
                "arguments": {"model": model, "effort": effort},
            }
            for i, (model, effort) in enumerate(
                [
                    ("claude-haiku-5-5", "medium"),
                    ("claude-sonnet-5-6", "high"),
                    ("claude-opus-5-6", "high"),
                ],
                1,
            )
        ]

    def approve(
        self,
        *,
        cards: str = "IMPL-1, IMPL-2, IMPL-3",
        role: str = "implementation",
        model: str = "claude-opus-5-6",
        effort: str = "max",
        status: str = "approved",
    ) -> str:
        self.register.write_text(
            "# Decision register\n\n"
            "| Decision | Guide | Cards | Roles | Model | Effort | Reason | Operator | Status |\n"
            "|---|---|---|---|---|---|---|---|---|\n"
            f"| D-01 | guide.md | {cards} | {role} | {model} | {effort} | Controlled comparison | Mateusz | {status} |\n"
        )
        return "docs/cycle-state/decisions.md#D-01"

    def declare(self, calls: list[dict]) -> dict:
        return evidence.declare(
            self.guide, 1, calls, self.root / "tier-resolution.json"
        )

    def request(
        self, call: dict, *, assigned: str = "economy", card: str = "IMPL-1"
    ) -> dict:
        return validate_request(
            guide=self.guide,
            cards=[card],
            tier=assigned,
            profile="default",
            model=call["arguments"]["model"],
            effort=call["arguments"].get("effort"),
            call=call,
            contract=read_runtime_contract(),
        )

    def test_session_pin_all_opus_inherited_effort_is_refused(self) -> None:
        incident = copy.deepcopy(self.calls)
        for call in incident:
            call["arguments"] = {"model": "claude-opus-5-6"}
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "ROUTING_EXPLICIT_PAIR_REQUIRED"
        ):
            self.declare(incident)
        self.assertFalse((self.root / "tier-resolution.json").exists())
        # Adding explicit effort repairs only inheritance, not the tier collapse.
        for call in incident:
            call["arguments"]["effort"] = "max"
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "ROUTING_RUNG_MISMATCH"
        ):
            self.declare(incident)

    def test_recorded_override_admits_all_opus_but_never_verification_below_floor(
        self,
    ) -> None:
        reference = self.approve(
            role="implementation, independent verification, outcome measurement"
        )
        calls = copy.deepcopy(self.calls)
        for call in calls:
            call["arguments"] = {"model": "claude-opus-5-6", "effort": "max"}
            call["routing_override"] = reference
        declared = self.declare(calls)
        self.assertEqual(
            [("claude-opus-5-6", "max")] * 3,
            [(a["requested_model"], a["requested_effort"]) for a in declared["agents"]],
        )
        self.assertTrue(
            all(
                a["routing_override"]["reference"] == reference
                for a in declared["agents"]
            )
        )
        for role in (
            "independent verification",
            "outcome measurement",
            "semantic review",
        ):
            with self.subTest(role=role):
                self.approve(role=role, model="claude-haiku-5-5", effort="low")
                call = {
                    **self.calls[0],
                    "routing_override": reference,
                    "task_class": role,
                }
                with self.assertRaisesRegex(
                    RoutingRefusal, "ROUTING_VERIFICATION_FLOOR"
                ):
                    self.request(call)
        # The strongest judged implementation rung is also a floor, even above promoted standard.
        self.approve(
            role="independent verification", model="claude-opus-5-6", effort="high"
        )
        call = {
            **calls[2],
            "task_class": "independent verification",
            "arguments": {"model": "claude-opus-5-6", "effort": "high"},
        }
        with self.assertRaisesRegex(RoutingRefusal, "ROUTING_VERIFICATION_FLOOR"):
            validate_request(
                guide=self.guide,
                cards=["IMPL-3"],
                tier="high",
                profile="promoted",
                model="claude-opus-5-6",
                effort="high",
                call=call,
                contract=read_runtime_contract(),
            )

    def test_a_writer_role_label_cannot_reroute_its_card(self) -> None:
        def declare(call: dict, name: str) -> dict:
            return evidence.declare(
                self.guide, 1, [call], self.root / f"{name}.json", ["IMPL-1"]
            )

        opus = {
            **self.calls[0],
            "arguments": {"model": "claude-opus-5-6", "effort": "xhigh"},
        }
        for role in (
            "semantic review",
            "independent verification",
            "outcome measurement",
        ):
            name = role.replace(" ", "-")
            with self.subTest(role=role):
                with self.assertRaisesRegex(
                    evidence.RoundEvidenceError,
                    "ROUTING_ROLE_INVALID: a writer call is an implementation launch",
                ):
                    declare({**opus, "task_class": role}, name)
                self.assertFalse((self.root / f"{name}.json").exists())
        declared = [
            declare(call, name)["agents"][0]
            for name, call in (
                ("unlabelled", self.calls[0]),
                ("labelled", {**self.calls[0], "task_class": "implementation"}),
            )
        ]
        self.assertEqual(
            [(a["requested_model"], a["requested_effort"]) for a in declared],
            [("claude-haiku-5-5", "medium")] * 2,
        )
        self.assertEqual(declared[0], declared[1])

    def test_normal_routes_keep_explicit_coordinates_and_newest_haiku(self) -> None:
        result = self.declare(self.calls)
        self.assertEqual(
            ["medium", "high", "high"],
            [a["requested_effort"] for a in result["agents"]],
        )
        self.assertEqual("claude-haiku-5-5", result["agents"][0]["requested_model"])

    def executor_act(self, invocation: str = INVOCATION) -> dict:
        """One approved executor act for *invocation*, and the call naming it."""
        self.register.write_text(
            "| Decision | Cycle invocation | Execution runtime | Delegation scope | Reason | Operator | Status |\n"
            "|---|---|---|---|---|---|---|\n"
            f"| E-01 | {invocation} | codex | economy+standard | Operator selects executor | Mateusz | approved |\n"
        )
        spec = Path("run/codex-A.launch.json")
        brief = self.root / "codex-A.launcher.md"
        command = shlex.join(
            [
                sys.executable,
                str(Path(__file__).resolve().parents[1] / "tools/workflow_codex.py"),
                "launch",
                "--spec",
                str(spec),
            ]
        )
        brief.write_text(command + "\n", encoding="utf-8")
        return {
            "runtime": "codex",
            "orchestrator_runtime": "claude",
            "executor_choice": "docs/cycle-state/decisions.md#E-01",
            "cycle_invocation": invocation,
            "workflow_executor": str(spec),
            "workflow_stages": [
                {
                    "role": "launcher",
                    "prompt": "launch stage",
                    "brief": str(brief),
                }
            ],
        }

    def launch_record(self, name: str, session: str, *, started: bool = False) -> Path:
        """A Claude Workflow launch record, optionally carrying its wrapper start."""
        from tests.test_tier_honouring import native_records

        record = self.root / f"{name}.jsonl"
        rows = native_records(model="claude-haiku-5-5", effort="low")
        for row in rows:
            row["sessionId"] = session
        if started:
            final = rows[-1]
            self.executor_act()
            launch_command = (self.root / "codex-A.launcher.md").read_text().strip()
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
                            "input": {"command": launch_command},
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
                                "content": "wrapper started\nLAUNCH_DONE_RC=0\n",
                                "is_error": False,
                            }
                        ],
                    },
                }
            )
            rows.append(final)
        payload = "\n".join(json.dumps(row) for row in rows)
        record.write_text(payload)
        if not name.endswith(".launcher"):
            record.with_name(f"{record.stem}.launcher.jsonl").write_text(payload)
        return record

    def test_a_continued_session_keeps_its_invocation_act(self) -> None:
        from tools.delegated_routing import _claude_session_descends

        config = self.root / "claude-config"
        project = config / "projects" / "fixture-project"
        project.mkdir(parents=True)

        act_session = "act-session"
        continuation = "continued-session"
        second_continuation = "second-continuation"
        unrelated = "unrelated-session"
        no_summary = "no-summary-session"
        missing = "missing-session"
        missing_act = "missing-act-session"
        child_of_missing_act = "child-of-missing-act"
        first_boundary = "act-boundary"
        second_boundary = "continuation-boundary"

        def row(uuid: str, **fields: object) -> dict[str, object]:
            return {"uuid": uuid, **fields}

        def boundary(uuid: str) -> dict[str, object]:
            return row(uuid, type="system", subtype="compact_boundary")

        def summary(uuid: str, parent: str) -> dict[str, object]:
            return row(uuid, isCompactSummary=True, parentUuid=parent)

        def write_transcript(session: str, rows: list[dict[str, object]]) -> None:
            payload = "\n".join(
                json.dumps({**row, "sessionId": session}) for row in rows
            )
            (project / f"{session}.jsonl").write_text(payload)

        def write_raw(session: str, payload: str) -> None:
            (project / f"{session}.jsonl").write_text(payload)

        write_transcript(
            act_session,
            [
                row("act-first", type="user"),
                boundary(first_boundary),
                summary("act-summary", first_boundary),
                row("act-following", type="assistant"),
            ],
        )
        write_transcript(
            continuation,
            [
                boundary(first_boundary),
                summary("continuation-summary", first_boundary),
                row("continuation-new", type="assistant"),
                boundary(second_boundary),
                row("continuation-following", type="assistant"),
            ],
        )
        write_transcript(
            second_continuation,
            [
                boundary(second_boundary),
                summary("second-summary", second_boundary),
                row("second-following", type="assistant"),
            ],
        )
        write_transcript(
            unrelated,
            [
                boundary("unrelated-boundary"),
                summary("unrelated-summary", "unrelated-boundary"),
                row("unrelated-following", type="assistant"),
            ],
        )
        write_transcript(
            no_summary,
            [
                boundary("no-summary-boundary"),
                {"type": "assistant", "text": f"continued-in {act_session}"},
            ],
        )
        write_transcript(
            child_of_missing_act,
            [
                boundary("missing-act-boundary"),
                summary("missing-act-summary", "missing-act-boundary"),
            ],
        )
        (project / "raw-separators.jsonl").write_bytes(
            b'{"uuid":"raw-separators","type":"assistant",'
            b'"text":"before\xe2\x80\xa8middle\xe2\x80\xa9after"}\n'
        )

        with patch.dict("os.environ", {"CLAUDE_CONFIG_DIR": str(config)}):
            invocation = f"claude-code:{act_session}"
            self.assertTrue(_claude_session_descends(continuation, act_session))
            self.assertTrue(_claude_session_descends(second_continuation, act_session))
            self.assertFalse(_claude_session_descends(act_session, continuation))
            self.assertFalse(_claude_session_descends(unrelated, act_session))

            call = self.executor_act(invocation)
            record = self.launch_record("continued", continuation)
            proof = executor_choice_proof(
                guide=self.guide, tier="standard", call=call, record=record
            )
            self.assertEqual(proof["cycle_invocation"], invocation)

            two_hop_record = self.launch_record("two-hop", second_continuation)
            proof = executor_choice_proof(
                guide=self.guide,
                tier="standard",
                call=call,
                record=two_hop_record,
            )
            self.assertEqual(proof["cycle_invocation"], invocation)

            def assert_mismatch(session: str, invocation: str, name: str) -> None:
                record = self.launch_record(name, session)
                with self.assertRaises(RoutingRefusal) as raised:
                    executor_choice_proof(
                        guide=self.guide,
                        tier="standard",
                        call=self.executor_act(invocation),
                        record=record,
                    )
                self.assertEqual(
                    str(raised.exception),
                    "EXECUTOR_INVOCATION_MISMATCH: the launch record belongs to "
                    f"session claude:{session}, not the act's {invocation}; a new "
                    "cycle invocation needs a new operator act",
                )

            assert_mismatch(act_session, f"claude-code:{continuation}", "reversed")
            assert_mismatch(unrelated, invocation, "unrelated")
            assert_mismatch(missing, invocation, "missing-transcript")
            assert_mismatch(no_summary, invocation, "no-summary")
            assert_mismatch(
                child_of_missing_act,
                f"claude-code:{missing_act}",
                "missing-act-transcript",
            )

            write_transcript(
                "ambiguous-parent",
                [
                    row("ambiguous-first", type="user"),
                    row(first_boundary, type="assistant"),
                ],
            )
            self.assertFalse(_claude_session_descends(continuation, act_session))
            assert_mismatch(continuation, invocation, "ambiguous-parent")

            write_transcript(
                "duplicate-boundary-parent",
                [
                    row("duplicate-parent-first", type="user"),
                    row(first_boundary, type="assistant"),
                    row(first_boundary, type="assistant"),
                ],
            )
            assert_mismatch(continuation, invocation, "duplicate-boundary")
            (project / "duplicate-boundary-parent.jsonl").unlink()

            write_transcript("no-uuid", [{"type": "assistant"}])
            assert_mismatch("no-uuid", invocation, "no-uuid")
            write_transcript(
                "wrong-summary",
                [
                    boundary("wrong-summary-boundary"),
                    summary("wrong-summary-row", "other"),
                ],
            )
            assert_mismatch("wrong-summary", invocation, "wrong-summary")
            write_transcript(
                "early-summary",
                [
                    {"isCompactSummary": True, "parentUuid": "early-boundary"},
                    boundary("early-boundary"),
                ],
            )
            assert_mismatch("early-summary", invocation, "early-summary")

            other_project = config / "projects" / "other-project"
            other_project.mkdir()
            other_child = "other-project-child"
            (other_project / f"{other_child}.jsonl").write_text(
                json.dumps(boundary("other-project-boundary"))
                + "\n"
                + json.dumps(summary("other-project-summary", "other-project-boundary"))
            )
            assert_mismatch(other_child, invocation, "different-project")

            with patch.object(Path, "glob", side_effect=OSError("unreadable")):
                assert_mismatch(continuation, invocation, "unreadable-project-list")

            cycle_a = "cycle-a"
            cycle_b = "cycle-b"
            cycle_a_boundary = "cycle-a-boundary"
            cycle_b_boundary = "cycle-b-boundary"
            write_transcript(
                cycle_a,
                [
                    boundary(cycle_a_boundary),
                    summary("cycle-a-summary", cycle_a_boundary),
                    row(cycle_b_boundary, type="assistant"),
                ],
            )
            write_transcript(
                cycle_b,
                [
                    boundary(cycle_b_boundary),
                    summary("cycle-b-summary", cycle_b_boundary),
                    row(cycle_a_boundary, type="assistant"),
                ],
            )
            self.assertFalse(_claude_session_descends(cycle_a, act_session))
            assert_mismatch(cycle_a, invocation, "cycle")

            (project / "unreadable.jsonl").mkdir()
            assert_mismatch(continuation, invocation, "unreadable-transcript")

            with patch.dict(
                "os.environ", {"CLAUDE_CONFIG_DIR": str(self.root / "missing-config")}
            ):
                self.assertFalse(_claude_session_descends(continuation, act_session))

            broken_act = "broken-act"
            broken_child = "broken-child"
            write_raw(broken_act, "invalid JSON")
            write_transcript(
                broken_child,
                [
                    boundary("broken-act-boundary"),
                    summary("broken-child-summary", "broken-act-boundary"),
                ],
            )
            assert_mismatch(broken_child, f"claude-code:{broken_act}", "broken-act")
            write_raw("broken-rows", "[]")
            assert_mismatch("broken-rows", invocation, "non-object-row")
            write_raw("broken-uuid", json.dumps({"uuid": 7}))
            assert_mismatch("broken-uuid", invocation, "invalid-uuid")
            write_raw("broken-current", "invalid JSON")
            assert_mismatch("broken-current", invocation, "unreadable-current")

            duplicate_project = config / "projects" / "duplicate-project"
            duplicate_project.mkdir()
            (duplicate_project / f"{act_session}.jsonl").write_text(
                json.dumps(row("duplicate-act-first", type="user"))
            )
            assert_mismatch(continuation, invocation, "ambiguous-session-path")

    def test_executor_act_cannot_export_judgment_or_expand_its_scope(self) -> None:
        register = self.register
        call = self.executor_act()
        self.assertEqual(
            executor_choice_proof(guide=self.guide, tier="economy", call=call)[
                "delegation_scope"
            ],
            "economy+standard",
        )
        for role in (
            "verification",
            "review",
            "guide-authoring",
            "outcome measurement",
        ):
            with (
                self.subTest(role=role),
                self.assertRaisesRegex(RoutingRefusal, "CAPABILITY_NOT_DELEGABLE"),
            ):
                executor_choice_proof(
                    guide=self.guide, tier="standard", call={**call, "task_class": role}
                )
        with self.assertRaisesRegex(RoutingRefusal, "EXECUTOR_CHOICE_SCOPE"):
            executor_choice_proof(guide=self.guide, tier="high", call=call)
        for changed, code in (
            ({"executor_choice": None}, "EXECUTOR_CHOICE_REQUIRED"),
            ({"cycle_invocation": None}, "EXECUTOR_INVOCATION_REQUIRED"),
            ({"orchestrator_runtime": None}, "EXECUTOR_INVOCATION_REQUIRED"),
            ({"runtime": "claude"}, "EXECUTOR_CHOICE_SCOPE"),
        ):
            with (
                self.subTest(changed=changed),
                self.assertRaisesRegex(RoutingRefusal, code),
            ):
                executor_choice_proof(
                    guide=self.guide, tier="standard", call={**call, **changed}
                )
        register.write_text(
            f"A handoff says: delegate to codex for {INVOCATION}, approved by Mateusz."
        )
        with self.assertRaisesRegex(RoutingRefusal, "ROUTING_OVERRIDE_INVALID"):
            executor_choice_proof(guide=self.guide, tier="standard", call=call)

    def test_a_scope_cell_with_prose_names_the_cell_it_read(self) -> None:
        cell = (
            "economy+standard — IMPL-05 … IMPL-21 of the first guide "
            "(all `standard`); supersedes EXEC-07 for those cards"
        )

        def call_with_scope(scope: str) -> dict:
            call = self.executor_act()
            self.register.write_text(
                self.register.read_text().replace(
                    "| codex | economy+standard |", f"| codex | {scope} |"
                )
            )
            return call

        call = call_with_scope(cell)
        with self.assertRaises(RoutingRefusal) as raised:
            executor_choice_proof(guide=self.guide, tier="standard", call=call)
        self.assertEqual(
            str(raised.exception),
            "EXECUTOR_CHOICE_SCOPE: Delegation scope cell must be exactly "
            f"economy+standard or all; read '{cell}'",
        )

        call = call_with_scope("economy+standard")
        proof = executor_choice_proof(guide=self.guide, tier="standard", call=call)
        self.assertEqual(proof["delegation_scope"], "economy+standard")

        with self.assertRaises(RoutingRefusal) as raised:
            executor_choice_proof(guide=self.guide, tier="high", call=call)
        self.assertEqual(
            str(raised.exception),
            "EXECUTOR_CHOICE_SCOPE: card tier is outside delegation scope",
        )

        for tier_name in ("economy", "standard", "high"):
            with self.subTest(scope="all", tier=tier_name):
                call = call_with_scope("all")
                proof = executor_choice_proof(
                    guide=self.guide, tier=tier_name, call=call
                )
                self.assertEqual(proof["delegation_scope"], "all")

        case_mismatch = "Economy+Standard"
        call = call_with_scope(case_mismatch)
        with self.assertRaises(RoutingRefusal) as raised:
            executor_choice_proof(guide=self.guide, tier="standard", call=call)
        self.assertEqual(
            str(raised.exception),
            "EXECUTOR_CHOICE_SCOPE: Delegation scope cell must be exactly "
            f"economy+standard or all; read '{case_mismatch}'",
        )

        call = call_with_scope(cell)
        call["runtime"] = "claude"
        with self.assertRaises(RoutingRefusal) as raised:
            executor_choice_proof(guide=self.guide, tier="standard", call=call)
        self.assertEqual(
            str(raised.exception), "EXECUTOR_CHOICE_SCOPE: execution runtime differs"
        )

    def test_a_reused_invocation_id_needs_a_new_act(self) -> None:
        call = self.executor_act()
        own = self.launch_record("own-session", SESSION)
        for dispatch in ("first", "second"):
            # The same session's later `/start-impl` dispatches stay admitted.
            with self.subTest(dispatch=dispatch):
                proof = executor_choice_proof(
                    guide=self.guide, tier="standard", call=call, record=own
                )
                self.assertEqual(proof["cycle_invocation"], INVOCATION)
        other = "99999999-8888-4777-8666-555555555555"
        refusal = (
            "EXECUTOR_INVOCATION_MISMATCH: the launch record belongs to session "
            f"claude:{other}, not the act's {INVOCATION}; a new cycle invocation "
            "needs a new operator act"
        )
        # A later session passing the old ID verbatim is refused by its own record,
        # as is an exact-looking variant of the act's own session.
        for session in (other, SESSION.upper(), SESSION[:-1], SESSION + "0"):
            record = self.launch_record(
                f"session-{len(session)}-{session[:2]}", session
            )
            with (
                self.subTest(session=session),
                self.assertRaises(RoutingRefusal) as raised,
            ):
                executor_choice_proof(
                    guide=self.guide, tier="standard", call=call, record=record
                )
            self.assertEqual(
                str(raised.exception),
                refusal.replace(other, session),
            )
        # An act naming no host session, or another runtime's, is no act.
        for invocation in ("cycle-A", f"codex:{SESSION}", "claude-code:"):
            with (
                self.subTest(invocation=invocation),
                self.assertRaisesRegex(RoutingRefusal, "EXECUTOR_INVOCATION_INVALID"),
            ):
                executor_choice_proof(
                    guide=self.guide,
                    tier="standard",
                    call=self.executor_act(invocation),
                    record=own,
                )

    def top_level_codex_record(self, name: str) -> Path:
        """A Workflow executor's own Codex rollout: no `sessionId`, no parent thread."""
        record = self.root / f"{name}.jsonl"
        rows = (
            {
                "type": "session_meta",
                "timestamp": "2026-10-09T10:00:00Z",
                "payload": {"id": f"thread-{name}"},
            },
            {
                "type": "turn_context",
                "timestamp": "2026-10-09T10:00:01Z",
                "payload": {"model": "gpt-6-luna", "effort": "max"},
            },
            {"type": "event_msg", "payload": {"type": "task_complete"}},
        )
        payload = "\n".join(json.dumps(row) for row in rows)
        record.write_text(payload)
        return record

    def test_a_top_level_codex_record_binds_through_its_launcher_workflow_record(
        self,
    ) -> None:
        call = self.executor_act()
        record = self.top_level_codex_record("executor")
        self.launch_record("executor.launcher", SESSION, started=True)
        proof = executor_choice_proof(
            guide=self.guide, tier="standard", call=call, record=record
        )
        self.assertEqual(proof["cycle_invocation"], INVOCATION)
        other = "99999999-8888-4777-8666-555555555555"
        # Another session's act carrying that same invocation string is refused:
        # the launcher record, not the string, names the dispatching session.
        with self.assertRaises(RoutingRefusal) as raised:
            executor_choice_proof(
                guide=self.guide,
                tier="standard",
                call=self.executor_act(f"claude-code:{other}"),
                record=record,
            )
        self.assertEqual(
            str(raised.exception),
            "EXECUTOR_INVOCATION_MISMATCH: the launch record belongs to session "
            f"claude:{SESSION}, not the act's claude-code:{other}; a new cycle "
            "invocation needs a new operator act",
        )
        call = self.executor_act()
        self.launch_record("executor.launcher", other, started=False)
        with self.assertRaisesRegex(RoutingRefusal, "EXECUTOR_INVOCATION_MISMATCH"):
            executor_choice_proof(
                guide=self.guide, tier="standard", call=call, record=record
            )
        self.launch_record("executor.launcher", SESSION, started=False)
        self.assertEqual(
            executor_choice_proof(
                guide=self.guide, tier="standard", call=call, record=record
            )["cycle_invocation"],
            INVOCATION,
        )
        # The starting launcher is the session authority even if a later executor
        # record happens to name another session.
        own = self.launch_record("own", SESSION)
        self.launch_record("own.launcher", other)
        with self.assertRaisesRegex(RoutingRefusal, "EXECUTOR_INVOCATION_MISMATCH"):
            executor_choice_proof(
                guide=self.guide, tier="standard", call=call, record=own
            )
        foreign = self.launch_record("foreign", other)
        self.launch_record("foreign.launcher", SESSION)
        self.assertEqual(
            executor_choice_proof(
                guide=self.guide, tier="standard", call=call, record=foreign
            )["cycle_invocation"],
            INVOCATION,
        )

    def test_a_top_level_codex_record_without_a_launcher_record_is_refused(
        self,
    ) -> None:
        # The dispatch's own invocation string matches the act every time; it
        # never stands in for a session the records cannot name.
        call = self.executor_act()
        record = self.top_level_codex_record("executor")
        with self.assertRaises(RoutingRefusal) as raised:
            executor_choice_proof(
                guide=self.guide, tier="standard", call=call, record=record
            )
        self.assertEqual(
            str(raised.exception),
            "EXECUTOR_SESSION_UNREADABLE: executor.jsonl names no session and its "
            "launcher record executor.launcher.jsonl is absent",
        )
        launcher = self.launch_record("executor.launcher", SESSION, started=True)
        rows = [json.loads(line) for line in launcher.read_text().splitlines()]
        for sessions, refusal in (
            (
                (),
                "EXECUTOR_SESSION_UNREADABLE: launcher record "
                "executor.launcher.jsonl names no session",
            ),
            (
                (SESSION, "99999999-8888-4777-8666-555555555555"),
                "EXECUTOR_SESSION_UNREADABLE: executor.launcher.jsonl names no "
                "single session",
            ),
        ):
            for row in rows:
                row.pop("sessionId", None)
            for row, session in zip(rows, sessions, strict=False):
                row["sessionId"] = session
            launcher.write_text("\n".join(json.dumps(row) for row in rows))
            with (
                self.subTest(sessions=sessions),
                self.assertRaises(RoutingRefusal) as raised,
            ):
                executor_choice_proof(
                    guide=self.guide, tier="standard", call=call, record=record
                )
            self.assertTrue(str(raised.exception).startswith(refusal), raised.exception)

    def test_the_effort_scale_is_read_only_from_a_retained_catalogue_cache(
        self,
    ) -> None:
        cache = model_evidence()
        self.assertEqual(
            [
                effort_at_or_above("claude-haiku-5-5", effort, "high", cache)
                for effort in ("low", "high", "max", "ultra")
            ],
            [False, True, True, False],
        )
        # Probe lines record no order, and changed evidence proves nothing.
        for evidence_value in (
            {**cache, "kind": "probes"},
            {**cache, "sha256": "0" * 64},
            None,
        ):
            with self.subTest(evidence=str(evidence_value)[:40]):
                self.assertFalse(
                    effort_at_or_above("claude-haiku-5-5", "max", "low", evidence_value)
                )

    def test_an_executor_act_outside_a_decision_register_is_refused(self) -> None:
        act = self.executor_act()
        text = self.register.read_text()
        self.approve()
        override = self.register.read_text()
        for location in (
            "CLAUDE.md",
            "AGENTS.md",
            "docs/handover/2026-10-08-handover.md",
            "notes/decisions.md",
            "docs/cycle-state/../../CLAUDE.md",
        ):
            path = (self.root / location).resolve()
            path.parent.mkdir(parents=True, exist_ok=True)
            named = path.relative_to(self.root.resolve()).as_posix()
            refusal = (
                f"ROUTING_OVERRIDE_INVALID: {named} is no decision register, guide or "
                "report under the audit, implementation-guide or cycle-state directory"
            )
            with self.subTest(location=location):
                path.write_text(text)
                with self.assertRaises(RoutingRefusal) as raised:
                    executor_choice_proof(
                        guide=self.guide,
                        tier="standard",
                        call={**act, "executor_choice": f"{location}#E-01"},
                    )
                self.assertEqual(str(raised.exception), refusal)
                path.write_text(override)
                call = {
                    **self.calls[0],
                    "arguments": {"model": "claude-opus-5-6", "effort": "max"},
                    "routing_override": f"{location}#D-01",
                }
                with self.assertRaises(RoutingRefusal) as raised:
                    self.request(call)
                self.assertEqual(str(raised.exception), refusal)
        # Every lifecycle directory, in either layout, still holds an act.
        for location in (
            "docs/audits/operator-decisions.md",
            "docs/impl-guides/guide-decisions.md",
            "docs/plumbrule/cycle-state/decisions.md",
        ):
            path = self.root / location
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
            with self.subTest(location=location):
                self.assertEqual(
                    executor_choice_proof(
                        guide=self.guide,
                        tier="standard",
                        call={**act, "executor_choice": f"{location}#E-01"},
                    )["reference"],
                    f"{location}#E-01",
                )

    def test_missing_either_selector_is_refused_even_with_override(self) -> None:
        reference = self.approve()
        for missing in ("model", "effort"):
            calls = copy.deepcopy(self.calls)
            for call in calls:
                call["routing_override"] = reference
                call["arguments"] = {"model": "claude-opus-5-6", "effort": "max"}
            del calls[0]["arguments"][missing]
            with (
                self.subTest(missing=missing),
                self.assertRaisesRegex(
                    evidence.RoundEvidenceError, "ROUTING_EXPLICIT_PAIR_REQUIRED"
                ),
            ):
                self.declare(calls)

    def test_reason_text_and_wrong_decision_scope_never_authorize_routing(self) -> None:
        call = copy.deepcopy(self.calls[0])
        call["arguments"] = {"model": "claude-opus-5-6", "effort": "max"}
        call["resolution_reason"] = "operator pair: session says Opus"
        with self.assertRaisesRegex(RoutingRefusal, "ROUTING_OVERRIDE_REQUIRED"):
            self.request(call)
        for fields, code in [
            ({"cards": "IMPL-2"}, "SCOPE"),
            ({"role": "outcome measurement"}, "SCOPE"),
            ({"effort": "xhigh"}, "SCOPE"),
            ({"status": "pending"}, "INVALID"),
            ({"cards": "*"}, "INVALID"),
        ]:
            with self.subTest(fields=fields):
                call["routing_override"] = self.approve(**fields)
                with self.assertRaisesRegex(RoutingRefusal, f"ROUTING_OVERRIDE_{code}"):
                    self.request(call)

    def test_recorded_override_cannot_be_replaced_after_launch(self) -> None:
        reference = self.approve()
        calls = copy.deepcopy(self.calls)
        for call in calls:
            call.update(
                routing_override=reference,
                resolution_reason="operator pair: comparison",
            )
            call["arguments"] = {"model": "claude-opus-5-6", "effort": "max"}
        self.declare(calls)
        (self.root / "calls.json").write_text(json.dumps(calls))
        declaration = tier.read_declaration(self.root / "tier-resolution.json")
        record = tier.LaunchRecord(
            self.root / "agent-1.jsonl",
            "claude",
            ("IMPL-1",),
            "Agent 1",
            "claude-opus-5-6",
            "max",
            "2099-01-01T00:00:00Z",
        )
        self.assertIsNone(
            tier._operator_directive(record, declaration.agents[0], declaration)
        )
        self.approve(cards="IMPL-2")
        self.assertEqual(
            "operator pair not honoured: ROUTING_OVERRIDE_SCOPE: cards, role or requested pair differs",
            tier._operator_directive(record, declaration.agents[0], declaration),
        )

    def test_failure_ladder_advances_once_and_cannot_skip_a_rung(self) -> None:
        from tests.test_tier_honouring import native_records

        for index, next_pair in enumerate(
            [
                ("claude-sonnet-5-6", "high"),
                ("claude-opus-5-6", "high"),
                ("claude-opus-5-6", "xhigh"),
            ]
        ):
            with self.subTest(tier=tier.TIER_WORDS[index]):
                failed_pair = self.calls[index]["arguments"]
                previous = self.root / f"failed-{index}.jsonl"
                previous.write_text(
                    "\n".join(json.dumps(row) for row in native_records(**failed_pair))
                )
                previous.with_suffix(".meta.json").write_text(
                    json.dumps({"description": f"IMPL-{index + 1}"})
                )
                call = copy.deepcopy(self.calls[index])
                call["arguments"] = dict(
                    zip(("model", "effort"), next_pair, strict=False)
                )
                call["routing_retry"] = {
                    "record": str(previous),
                    "reason": "targeted test failed",
                }
                proof = self.request(
                    call, assigned=tier.TIER_WORDS[index], card=f"IMPL-{index + 1}"
                )
                self.assertEqual(proof["routing_retry"], call["routing_retry"])
                call["arguments"] = {"model": "claude-opus-5-6", "effort": "max"}
                with self.assertRaisesRegex(RoutingRefusal, "ROUTING_RUNG_MISMATCH"):
                    self.request(
                        call, assigned=tier.TIER_WORDS[index], card=f"IMPL-{index + 1}"
                    )
        # Relabelling another card's failure cannot grant a retry.
        with self.assertRaisesRegex(RoutingRefusal, "ROUTING_RETRY_INVALID"):
            self.request(call, assigned="high", card="IMPL-1")
        call["routing_retry"] = {"reason": "no evidence"}
        with self.assertRaisesRegex(RoutingRefusal, "ROUTING_RETRY_INVALID"):
            self.request(call, assigned="high", card="IMPL-3")

    def test_a_promoted_standard_retry_skips_the_equal_high_default_pair(self) -> None:
        # ORCH-02: standard/promoted and high/default both list Opus 5.6 `high`, so
        # a failed promoted standard launch retries at high/promoted Opus 5.6 `xhigh`.
        from tests.test_tier_honouring import native_records

        previous = self.root / "failed-promoted-standard.jsonl"
        previous.write_text(
            "\n".join(
                json.dumps(row)
                for row in native_records(model="claude-opus-5-6", effort="high")
            )
        )
        previous.with_suffix(".meta.json").write_text(
            json.dumps({"description": "IMPL-2"})
        )
        retry = {"record": str(previous), "reason": "targeted test failed"}
        for effort, admitted in (("xhigh", True), ("high", False)):
            call = {
                "runtime": "claude",
                "model_evidence": model_evidence(),
                "arguments": {"model": "claude-opus-5-6", "effort": effort},
                "routing_retry": retry,
            }
            with self.subTest(effort=effort):
                request = partial(
                    validate_request,
                    guide=self.guide,
                    cards=["IMPL-2"],
                    tier="standard",
                    profile="promoted",
                    model="claude-opus-5-6",
                    effort=effort,
                    call=call,
                    contract=read_runtime_contract(),
                )
                if admitted:
                    self.assertEqual(request()["routing_retry"], retry)
                else:
                    with self.assertRaisesRegex(
                        RoutingRefusal, "ROUTING_RUNG_MISMATCH"
                    ):
                        request()

    def test_promoted_retry_skips_the_failed_opus_pair_on_the_high_row(self) -> None:
        # Retained policy had an alternate high-tier family.
        from tests.claude_model_fixture import retained_calibration

        retained_calibration(self)
        from tests.test_tier_honouring import native_records

        previous = self.root / "failed-promoted-opus.jsonl"
        previous.write_text(
            "\n".join(
                json.dumps(row)
                for row in native_records(model="claude-opus-5-6", effort="high")
            )
        )
        previous.with_suffix(".meta.json").write_text(
            json.dumps({"description": "IMPL-2"})
        )
        retry = {"record": str(previous), "reason": "targeted test failed"}
        contract = read_runtime_contract().replace(
            "Opus 5.6 at `xhigh` (`promoted`)",
            "Opus 5.6 at `high` (`promoted`)",
            1,
        )
        for effort in ("xhigh", "high"):
            call = {
                "runtime": "claude",
                "model_evidence": model_evidence(),
                "arguments": {"model": "claude-fable-5-2", "effort": effort},
                "routing_retry": retry,
            }
            with self.subTest(model="fable", effort=effort):
                proof = validate_request(
                    guide=self.guide,
                    cards=["IMPL-2"],
                    tier="standard",
                    profile="promoted",
                    model=call["arguments"]["model"],
                    effort=effort,
                    call=call,
                    contract=contract,
                )
                self.assertEqual(proof["requested_model"], "claude-fable-5-2")
                self.assertEqual(proof["requested_effort"], effort)

        opus_call = {
            "runtime": "claude",
            "model_evidence": model_evidence(),
            "arguments": {"model": "claude-opus-5-6", "effort": "high"},
            "routing_retry": retry,
        }
        with self.assertRaisesRegex(RoutingRefusal, "ROUTING_RUNG_MISMATCH"):
            validate_request(
                guide=self.guide,
                cards=["IMPL-2"],
                tier="standard",
                profile="promoted",
                model="claude-opus-5-6",
                effort="high",
                call=opus_call,
                contract=contract,
            )

        with self.assertRaisesRegex(RoutingRefusal, "ROUTING_RUNG_MISMATCH"):
            validate_request(
                guide=self.guide,
                cards=["IMPL-2"],
                tier="high",
                profile="default",
                model="claude-opus-5-6",
                effort="high",
                call=opus_call,
                contract=contract,
            )

    def test_override_requires_a_readable_unique_approved_row(self) -> None:
        call = copy.deepcopy(self.calls[0])
        for reference in (
            "../outside.md#D-01",
            "docs/cycle-state/decisions.md",
            "docs/cycle-state/missing.md#D-01",
            {},
        ):
            with self.subTest(reference=reference):
                call["routing_override"] = reference
                with self.assertRaisesRegex(RoutingRefusal, "ROUTING_OVERRIDE_INVALID"):
                    self.request(call)
        reference = self.approve(model=call["arguments"]["model"], effort="none")
        call["routing_override"] = reference
        original = self.register.read_text()
        for changed in (
            original + original,
            original.replace("guide.md", "foreign.md"),
            original.replace("Mateusz", ""),
            "Operator says approved",
        ):
            with self.subTest(changed=changed):
                self.register.write_text(changed)
                with self.assertRaisesRegex(RoutingRefusal, "ROUTING_OVERRIDE_INVALID"):
                    self.request(call)
        call["task_class"] = "unknown"
        with self.assertRaisesRegex(RoutingRefusal, "ROUTING_ROLE_INVALID"):
            self.request(call)

    def test_scope_and_digest_are_rechecked_by_tier_honouring(self) -> None:
        self.test_recorded_override_cannot_be_replaced_after_launch()
        self.approve()
        declaration = tier.read_declaration(self.root / "tier-resolution.json")
        record = tier.LaunchRecord(
            self.root / "agent-1.jsonl",
            "claude",
            ("IMPL-1",),
            "Agent 1",
            "claude-opus-5-6",
            "max",
            "2099-01-01T00:00:00Z",
        )
        path = self.register
        path.write_text(path.read_text() + "\nUnrelated register prose\n")
        self.assertIsNone(
            tier._operator_directive(record, declaration.agents[0], declaration)
        )
        path.write_text(
            path.read_text().replace("Controlled comparison", "Changed reason")
        )
        self.assertEqual(
            tier._operator_directive(record, declaration.agents[0], declaration),
            "operator pair not honoured: ROUTING_OVERRIDE_INVALID: decision binding changed or missing",
        )

    def test_native_codex_retry_uses_native_capabilities(self) -> None:
        record = self.root / "failed-native.jsonl"
        previous = tier.LaunchRecord(
            path=record,
            runtime="codex",
            cards=("IMPL-1",),
            description="IMPL-1",
            model="gpt-6.2-sol",
            effort="low",
            issued_at=None,
        )
        catalogue = {
            "schema": "codex-native-capabilities-v1",
            "models": {
                "gpt-6.1-terra": ["low"],
                "gpt-6.2-sol": ["low", "medium"],
                "gpt-6.3-astra": ["high", "xhigh", "max"],
            },
        }
        with patch.object(tier, "read_record", return_value=previous) as read_record:
            self.assertEqual(
                (
                    "standard",
                    "promoted",
                    "gpt-6.2-sol",
                    "medium",
                ),
                codex_retry(
                    tier="standard",
                    profile="default",
                    cards=["IMPL-1"],
                    retry={"record": str(record), "reason": "targeted failure"},
                    catalogue=catalogue,
                ),
            )
        read_record.assert_called_once_with(record, "codex")

    def test_codex_retry_admits_a_predecessor_without_a_sidecar_card_list(self) -> None:
        record = self.root / "died-wrapper.jsonl"
        previous = tier.LaunchRecord(
            path=record,
            runtime="codex",
            cards=(),
            description=None,
            model="gpt-6.2-sol",
            effort="low",
            issued_at=None,
        )
        catalogue = {
            "schema": "codex-native-capabilities-v1",
            "models": {
                "gpt-6.1-terra": ["low"],
                "gpt-6.2-sol": ["low", "medium"],
                "gpt-6.3-astra": ["high", "xhigh", "max"],
            },
        }
        with patch.object(tier, "read_record", return_value=previous):
            self.assertEqual(
                ("standard", "promoted", "gpt-6.2-sol", "medium"),
                codex_retry(
                    tier="standard",
                    profile="default",
                    cards=["IMPL-1"],
                    retry={"record": str(record), "reason": "wrapper died"},
                    catalogue=catalogue,
                ),
            )

    def test_native_high_promoted_retry_requires_failed_astra_xhigh(self) -> None:
        from dataclasses import replace

        record = self.root / "failed-astra.jsonl"
        previous = tier.LaunchRecord(
            path=record,
            runtime="codex",
            cards=("IMPL-1",),
            description="IMPL-1",
            model="gpt-6.3-astra",
            effort="xhigh",
            issued_at=None,
            card_statuses={"IMPL-1": "FAILED"},
        )

        def resolve(prior, offered=("high", "xhigh", "max", "persistent")):
            with patch.object(tier, "read_record", return_value=prior):
                return codex_retry(
                    tier="high",
                    profile="promoted",
                    cards=["IMPL-1"],
                    retry={"record": str(record), "reason": "failed high rung"},
                    catalogue={
                        "schema": "codex-native-capabilities-v1",
                        "models": {"gpt-6.3-astra": list(offered)},
                    },
                )

        self.assertEqual(
            ("high", "promoted", "gpt-6.3-astra", "max"), resolve(previous)
        )
        with self.assertRaisesRegex(RoutingRefusal, "not offered"):
            resolve(previous, ("xhigh", "persistent"))
        for prior, refusal in (
            (replace(previous, effort="max"), "not this card's starting rung"),
            (
                replace(previous, card_statuses={"IMPL-1": "OK"}),
                "failed predecessor cards required",
            ),
            (
                replace(previous, card_statuses=None),
                "failed predecessor cards required",
            ),
            (replace(previous, cards=("IMPL-2",)), "outside the predecessor"),
        ):
            with (
                self.subTest(prior=prior),
                self.assertRaisesRegex(RoutingRefusal, refusal),
            ):
                resolve(prior)

    def test_native_codex_retry_refuses_an_unavailable_next_rung(self) -> None:
        record = self.root / "failed-native.jsonl"
        previous = tier.LaunchRecord(
            path=record,
            runtime="codex",
            cards=("IMPL-1",),
            description="IMPL-1",
            model="gpt-6.2-sol",
            effort="low",
            issued_at=None,
            card_statuses={"IMPL-1": "FAILED"},
        )
        catalogue = {
            "schema": "codex-native-capabilities-v1",
            "models": {
                "gpt-6.1-terra": ["low"],
                "gpt-6.2-sol": ["low"],
                "gpt-6.3-astra": ["high", "xhigh"],
            },
        }
        with (
            patch.object(tier, "read_record", return_value=previous),
            self.assertRaisesRegex(
                RoutingRefusal,
                "next Codex rung standard/promoted is unavailable on native transport",
            ),
        ):
            codex_retry(
                tier="standard",
                profile="default",
                cards=["IMPL-1"],
                retry={"record": str(record), "reason": "targeted failure"},
                catalogue=catalogue,
            )

    def test_cli_codex_retry_refuses_an_unavailable_next_rung(self) -> None:
        record = self.root / "failed-native.jsonl"
        previous = tier.LaunchRecord(
            path=record,
            runtime="codex",
            cards=("IMPL-1",),
            description="IMPL-1",
            model="gpt-6.2-sol",
            effort="low",
            issued_at=None,
            card_statuses={"IMPL-1": "FAILED"},
        )
        catalogue = {
            "schema": "codex-native-capabilities-v1",
            "models": {
                "gpt-6.1-terra": ["low"],
                "gpt-6.2-sol": ["low"],
                "gpt-6.3-astra": ["high", "xhigh"],
            },
        }
        cli_catalogue = {
            "result": {
                "data": [
                    {
                        "model": model,
                        "supportedReasoningEfforts": [
                            {"reasoningEffort": effort} for effort in efforts
                        ],
                    }
                    for model, efforts in catalogue["models"].items()
                ],
                "nextCursor": None,
            }
        }
        with (
            patch.object(tier, "read_record", return_value=previous),
            self.assertRaisesRegex(
                RoutingRefusal,
                "next Codex rung standard/promoted is unavailable on cli transport",
            ),
        ):
            codex_retry(
                tier="standard",
                profile="default",
                cards=["IMPL-1"],
                retry={"record": str(record), "reason": "targeted failure"},
                catalogue=cli_catalogue,
            )

    def test_codex_retry_accepts_only_failed_or_unreported_subset_cards(self) -> None:
        record = self.root / "failed-batch.jsonl"
        retry = {"record": str(record), "reason": "targeted failure"}
        catalogue = {
            "data": [
                {
                    "model": "gpt-6.2-sol",
                    "supportedReasoningEfforts": [
                        {"reasoningEffort": "low"},
                        {"reasoningEffort": "medium"},
                    ],
                },
                {
                    "model": "gpt-6.3-astra",
                    "supportedReasoningEfforts": [
                        {"reasoningEffort": "high"},
                        {"reasoningEffort": "xhigh"},
                        {"reasoningEffort": "max"},
                    ],
                },
            ],
            "nextCursor": None,
        }

        def launch(statuses: dict[str, str] | None) -> tier.LaunchRecord:
            return tier.LaunchRecord(
                path=record,
                runtime="codex",
                cards=("IMPL-56", "IMPL-57", "IMPL-58"),
                description="IMPL-56, IMPL-57, IMPL-58",
                model="gpt-6.2-sol",
                effort="low",
                issued_at=None,
                card_statuses=statuses,
            )

        for statuses in (
            {"IMPL-56": "OK", "IMPL-57": "OK", "IMPL-58": "FAILED"},
            {"IMPL-56": "OK", "IMPL-57": "OK"},
        ):
            with patch.object(tier, "read_record", return_value=launch(statuses)):
                self.assertEqual(
                    ("standard", "promoted", "gpt-6.2-sol", "medium"),
                    codex_retry(
                        tier="standard",
                        profile="default",
                        cards=["IMPL-58"],
                        retry=retry,
                        catalogue=catalogue,
                    ),
                )
        cases = (
            (
                launch(None),
                [],
                "retry must name a nonempty predecessor subset",
            ),
            (
                launch({"IMPL-56": "OK", "IMPL-57": "OK", "IMPL-58": "OK"}),
                ["IMPL-58"],
                "reported OK cards cannot be retried: IMPL-58",
            ),
            (
                launch({"IMPL-56": "OK"}),
                ["IMPL-99"],
                "cards outside the predecessor: IMPL-99",
            ),
            (
                launch(None),
                ["IMPL-58"],
                "predecessor terminal report is unreadable for IMPL-58",
            ),
        )
        for previous, cards, refusal in cases:
            with (
                self.subTest(cards=cards, refusal=refusal),
                patch.object(tier, "read_record", return_value=previous),
                self.assertRaisesRegex(RoutingRefusal, refusal),
            ):
                codex_retry(
                    tier="standard",
                    profile="default",
                    cards=cards,
                    retry=retry,
                    catalogue=catalogue,
                )

    def test_alternative_failure_advances_but_top_alternative_cannot_retry_itself(
        self,
    ) -> None:
        # Retained policy had an alternate high-tier family.
        from tests.claude_model_fixture import retained_calibration

        retained_calibration(self)
        from tests.test_tier_honouring import native_records

        for assigned, card, previous_pair, next_pair, admitted in (
            (
                "economy",
                "IMPL-1",
                ("claude-sonnet-5-6", "low"),
                ("claude-sonnet-5-6", "high"),
                True,
            ),
            (
                "high",
                "IMPL-3",
                ("claude-fable-5-2", "xhigh"),
                ("claude-fable-5-2", "xhigh"),
                False,
            ),
        ):
            record = self.root / f"{assigned}-alternative.jsonl"
            record.write_text(
                "\n".join(
                    json.dumps(row)
                    for row in native_records(
                        model=previous_pair[0], effort=previous_pair[1]
                    )
                )
            )
            record.with_suffix(".meta.json").write_text(
                json.dumps({"description": card})
            )
            call = {
                "runtime": "claude",
                "model_evidence": model_evidence(),
                "arguments": {"model": next_pair[0], "effort": next_pair[1]},
                "routing_retry": {
                    "record": str(record),
                    "reason": "bounded test failed",
                },
            }
            with self.subTest(tier=assigned):
                if admitted:
                    self.assertEqual(
                        self.request(call, assigned=assigned, card=card)[
                            "requested_effort"
                        ],
                        next_pair[1],
                    )
                else:
                    with self.assertRaisesRegex(
                        RoutingRefusal, "ROUTING_RUNG_MISMATCH"
                    ):
                        self.request(call, assigned=assigned, card=card)


class StageDueTests(unittest.TestCase):
    """`stage_due` owes the stages `wave_driver.py retain` owes on the same run."""

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.run_dir = Path(directory.name) / "run"
        self.workflow = Path(directory.name) / "workflow"
        (self.run_dir / "records").mkdir(parents=True)
        self.workflow.mkdir()
        self.record = self.run_dir / "records" / "executor.jsonl"
        self.spec = self.run_dir / "codex-A.launch.json"
        self.spec.write_text("{}")
        self.prompts = {
            role: f"Read {role}.md. Verify SHA-256 "
            f"{hashlib.sha256(role.encode()).hexdigest()}; stop on mismatch."
            for role in STAGE_ROLES
        }
        (self.run_dir / "launch-input.json").write_text("{}")
        (self.run_dir / "calls.json").write_text(
            json.dumps(
                [
                    {
                        "agent": "Agent 1",
                        "record": str(self.record),
                        "workflow_executor": str(self.spec),
                        "workflow_stages": [
                            {"role": role, "prompt": prompt}
                            for role, prompt in self.prompts.items()
                        ],
                    }
                ]
            )
        )

    def transcript(self, identity: str, task: str, returned: str) -> None:
        path = self.workflow / f"agent-{identity}.jsonl"
        path.write_text(
            json.dumps({"type": "user", "message": {"content": task}})
            + "\n"
            + json.dumps(
                {
                    "type": "assistant",
                    "message": {
                        "content": [{"type": "text", "text": returned}],
                        "stop_reason": "end_turn",
                    },
                }
            )
            + "\n"
        )
        path.with_suffix(".meta.json").write_text("{}")

    def reattached(self, receipt: str) -> None:
        """A launcher whose first turn ended early and whose reattach relayed *receipt*."""

        launcher = self.prompts["launcher"]
        early = "I will keep waiting"
        self.transcript("launcher", launcher, early)
        digest = hashlib.sha256(receipt.encode()).hexdigest()
        self.transcript(
            "reattach",
            f"Reattach 2 of {LAUNCHER_REATTACH_ATTEMPTS}: the previous launcher turn "
            f"ended without CODEX-EXIT.\n{launcher}\nPreceding stage return:\n{early}",
            f"CODEX-OUT-SHA256={digest}\n{receipt}",
        )
        (self.workflow / "journal.jsonl").write_text(
            "".join(
                json.dumps({"type": "result", "agentId": identity}) + "\n"
                for identity in ("launcher", "reattach")
            )
        )

    def publish(self, receipt: str) -> None:
        """The wrapper's published return: `.out` and the `.done` digest binding it."""

        data = receipt.encode()
        (self.run_dir / "codex-A.out").write_bytes(data)
        (self.run_dir / "codex-A.done").write_text(
            hashlib.sha256(data).hexdigest() + "\n"
        )

    def due(self) -> dict[str, str | None]:
        return {
            role: stage_due(self.record, str(self.spec), role)
            for role in STAGE_ROLES[1:]
        }

    def test_a_reattached_launcher_owes_what_retain_owes(self) -> None:
        receipt = (
            "CODEX-EXIT=0\nWRAPPER-EXIT=0\nCODEX-DELIVERY={}\n"
            "CODEX-FINAL-BEGIN\ndone\nCODEX-FINAL-END\n"
        )
        self.reattached(receipt.format("[]"))
        retained = retain_workflow_records(self.run_dir, self.workflow)
        self.assertEqual(
            retained["not_run"],
            [
                {"owner": f"Agent 1/{role}", "reason": "DELEGATED_NO_DELIVERY"}
                for role in STAGE_ROLES[1:]
            ],
        )
        never_ran = dict.fromkeys(STAGE_ROLES[1:])
        self.assertEqual(self.due(), never_ran)
        # The wrapper's published receipt is the return the reattach relayed.
        self.publish(receipt.format("[]"))
        self.assertEqual(self.due(), never_ran)
        # A reattach that delivered owes the integrator to both readers, and the
        # fix stage only once the integrator's re-measurement failed.
        self.reattached(receipt.format('["a.txt"]'))
        self.publish(receipt.format('["a.txt"]'))
        with self.assertRaisesRegex(WaveDriverError, "Agent 1/integrator .* found 0"):
            retain_workflow_records(self.run_dir, self.workflow)
        owed = (
            "the launcher return in codex-A.out did not end the pipeline with "
            "DELEGATED_NO_DELIVERY, so the stage was due through fix"
        )
        self.assertEqual(self.due(), {"integrator": owed, "fix": None})
        returned = self.run_dir / "codex-A.integrator-return.txt"
        for text in ("REMEASUREMENT=PASS\n", "REMEASUREMENT=FAIL extra\n"):
            returned.write_text(text)
            with self.subTest(returned=text):
                self.assertEqual(self.due(), {"integrator": owed, "fix": None})
        returned.write_text("row 1 missed\r\nREMEASUREMENT=FAIL\r\n")
        self.assertEqual(self.due(), {"integrator": owed, "fix": owed})
        returned.write_bytes(b"\xff\n")
        with self.assertRaisesRegex(ValueError, "integrator return .* is unreadable"):
            self.due()


class CleanRemeasurementStageDueTests(unittest.TestCase):
    """B-8 OP-01: a `FAILED` card a clean re-measurement clears owes no `fix`."""

    OWED = (
        "the launcher return in codex-A.out did not end the pipeline with "
        "DELEGATED_NO_DELIVERY, so the stage was due through fix"
    )

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.spec = self.root / "codex-A.launch.json"
        self.spec.write_text(json.dumps({"cards": ["IMPL-1"], "runner": "direct"}))
        self.record = self.root / "executor.jsonl"
        self.record.write_text("{}\n")

    def run_with(
        self,
        state: str = "complete",
        returned: str | None = "re-ran ps\nREMEASUREMENT=PASS\n",
        rows: tuple[str, ...] | None = (
            "| IMPL-1 | test | ps -p 1 | 0 | PASS | c | c |",
        ),
    ) -> str | None:
        """`stage_due(..., "fix")` for an executor that declared `IMPL-1: FAILED`."""
        data = (
            'CODEX-EXIT=0\nCODEX-DELIVERY=["a.py"]\nWRAPPER-EXIT=0\n'
            "CODEX-FINAL-BEGIN\nIMPL-1: FAILED — the sandbox refused `ps`\n"
            f"Terminal state: {state}\nCODEX-FINAL-END\n"
        ).encode()
        (self.root / "codex-A.out").write_bytes(data)
        (self.root / "codex-A.done").write_text(hashlib.sha256(data).hexdigest() + "\n")
        saved = self.root / "codex-A.integrator-return.txt"
        table = self.root / "codex-A.integration.md"
        for path, text in (
            (saved, returned),
            (
                table,
                None
                if rows is None
                else "| Card | Kind | Command / reason | Exit | Observed | Commit | "
                "Measured at |\n|---|---|---|---|---|---|---|\n" + "\n".join(rows),
            ),
        ):
            if text is None:
                path.unlink(missing_ok=True)
            else:
                path.write_text(text)
        return stage_due(self.record, str(self.spec), "fix")

    def test_a_cleared_run_owes_no_fix(self) -> None:
        self.assertIsNone(self.run_with())

    def test_every_other_run_owes_fix(self) -> None:
        for name, kwargs in (
            ("blocked", {"state": "blocked"}),
            ("FAIL", {"returned": "REMEASUREMENT=FAIL\n"}),
            ("neither line", {"returned": "re-ran ps\n"}),
            (
                "a non-zero exit",
                {"rows": ("| IMPL-1 | test | ps -p 1 | 1 | refused | c | c |",)},
            ),
            (
                "a non-integer exit",
                {"rows": ("| IMPL-1 | test | ps -p 1 | — | not run | c | c |",)},
            ),
            (
                "no test row",
                {"rows": ("| IMPL-1 | no-test-owed | docs only | — | none | c | c |",)},
            ),
            ("a missing return", {"returned": None}),
            ("a missing table", {"rows": None}),
        ):
            with self.subTest(name):
                self.assertEqual(self.run_with(**kwargs), self.OWED)


class LauncherMeasureOnlyTests(unittest.TestCase):
    """Retain reads an empty delivery as the pipeline does: all measure-only runs on."""

    def test_an_all_measure_only_launcher_return_continues_past_empty_delivery(
        self,
    ) -> None:
        from tools.delegated_routing import _launcher_all_measure_only

        with tempfile.TemporaryDirectory() as directory:
            spec = Path(directory) / "codex-A.launch.json"
            spec.write_text(json.dumps({"cards": ["IMPL-1"]}))
            header = f"CODEX-OUT-SHA256={'0' * 64}\nCODEX-EXIT=0\nCODEX-DELIVERY=[]\nWRAPPER-EXIT=0\n"

            def returned(card_line: str) -> str:
                return (
                    header
                    + "CODEX-FINAL-BEGIN\nAgent 1 — Workstream A: Census — complete\n"
                    + f"{card_line}\nTerminal state: complete\nCODEX-FINAL-END\nEXIT=0"
                )

            self.assertTrue(
                _launcher_all_measure_only(
                    returned("IMPL-1: **OK — measure-only**"), str(spec)
                )
            )
            self.assertFalse(
                _launcher_all_measure_only(returned("IMPL-1: **OK**"), str(spec))
            )
            self.assertFalse(
                _launcher_all_measure_only(
                    returned("IMPL-1: **OK — measure-only**"),
                    str(Path(directory) / "absent.json"),
                )
            )


class DirectRunnerProvenanceTests(unittest.TestCase):
    """IMPL-3: a direct run binds its act through its integrator record, fail-closed."""

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        (root / ".git").mkdir()
        register = root / "docs/audits/decisions.md"
        register.parent.mkdir(parents=True)
        register.write_text(
            "| Decision | Cycle invocation | Execution runtime | Delegation scope "
            "| Reason | Operator | Status |\n|---|---|---|---|---|---|---|\n"
            f"| D-1 | {INVOCATION} | codex | all | test | op | approved |\n"
        )
        self.guide = root / "docs/impl-guides/guide.md"
        self.guide.parent.mkdir(parents=True)
        self.guide.write_text("# Guide\n")
        self.spec = root / "codex-A.launch.json"
        self.spec.write_text(json.dumps({"cards": ["IMPL-1"], "runner": "direct"}))
        self.record = root / "executor.jsonl"
        self.record.write_text("{}\n")
        self.integrator = root / "executor.integrator.jsonl"
        self.call = {
            "executor_choice": "docs/audits/decisions.md#D-1",
            "cycle_invocation": INVOCATION,
            "orchestrator_runtime": "claude-code",
            "runtime": "codex",
            "workflow_executor": str(self.spec),
            "workflow_stages": [{"role": "integrator"}, {"role": "fix"}],
        }
        self.receipt()

    def receipt(
        self, delivery: str = '["a.py"]', exit_code: str = "0", card: str = "OK"
    ) -> None:
        data = (
            f"CODEX-EXIT={exit_code}\nCODEX-DELIVERY={delivery}\n"
            f"WRAPPER-EXIT={exit_code}\nCODEX-FINAL-BEGIN\nIMPL-1: {card}\n"
            "Terminal state: complete\nCODEX-FINAL-END\n"
        ).encode()
        (self.spec.parent / "codex-A.out").write_bytes(data)
        (self.spec.parent / "codex-A.done").write_text(
            hashlib.sha256(data).hexdigest() + "\n"
        )

    def session(self, session: str) -> None:
        self.integrator.write_text(json.dumps({"sessionId": session}) + "\n")

    def proof(self, call: dict | None = None) -> str:
        """The proof's cycle invocation, or the refusal it raised."""
        try:
            return executor_choice_proof(
                guide=self.guide,
                tier="standard",
                call=call or self.call,
                record=self.record,
            )["cycle_invocation"]
        except RoutingRefusal as refusal:
            return str(refusal)

    def test_the_integrator_record_names_the_acts_session(self) -> None:
        self.session(SESSION)
        self.assertEqual(self.proof(), INVOCATION)
        self.session("99999999-8888-4777-8666-555555555555")
        self.assertEqual(self.proof().split(":")[0], "EXECUTOR_INVOCATION_MISMATCH")
        self.assertEqual(
            stage_due(self.record, str(self.spec), "integrator"),
            "the launcher return in codex-A.out did not end the pipeline with "
            "DELEGATED_NO_DELIVERY, so the stage was due through fix",
        )
        with self.assertRaisesRegex(ValueError, "launcher is no stage of a direct"):
            stage_due(self.record, str(self.spec), "launcher")

    def test_an_absent_integrator_record_is_refused_only_where_it_was_due(
        self,
    ) -> None:
        absent = (
            "EXECUTOR_SESSION_UNREADABLE: executor.jsonl names no session and its "
            "integrator record executor.integrator.jsonl is absent"
        )
        for receipt, expected in (
            ({}, absent),
            (
                {"delivery": "[]", "card": "OK — measure-only"},
                absent,
            ),
            ({"delivery": "[]"}, INVOCATION),
            ({"exit_code": "1"}, INVOCATION),
        ):
            with self.subTest(receipt=receipt):
                self.receipt(**receipt)
                self.assertEqual(self.proof(), expected)

    def test_an_unreadable_integrator_record_or_receipt_is_refused(self) -> None:
        for content in ("not json\n", "{}\n"):
            with self.subTest(content=content):
                self.integrator.write_text(content)
                self.assertEqual(
                    self.proof().split(":")[0], "EXECUTOR_SESSION_UNREADABLE"
                )
        self.integrator.unlink()
        (self.spec.parent / "codex-A.done").write_text("0" * 64 + "\n")
        with self.assertRaisesRegex(ValueError, "direct receipt codex-A.out"):
            stage_due(self.record, str(self.spec), "integrator")
        self.assertEqual(self.proof().split(":")[0], "EXECUTOR_SESSION_UNREADABLE")
        # A spec declaring no runner reads the launcher record this run lacks.
        self.receipt()
        self.spec.write_text(json.dumps({"cards": ["IMPL-1"]}))
        self.assertEqual(
            self.proof(),
            "EXECUTOR_SESSION_UNREADABLE: executor.jsonl's run cannot show whether "
            "its integrator ran: the launcher record executor.launcher.jsonl is absent",
        )

    def test_a_historical_call_without_its_launcher_record_keeps_its_refusal(
        self,
    ) -> None:
        self.session(SESSION)
        historical = {**self.call, "workflow_stages": [{"role": "launcher"}]}
        for call in (historical, {**self.call, "workflow_stages": None}):
            with self.subTest(stages=call["workflow_stages"]):
                self.assertEqual(
                    self.proof(call),
                    "EXECUTOR_SESSION_UNREADABLE: executor.jsonl names no session and "
                    "its launcher record executor.launcher.jsonl is absent",
                )
