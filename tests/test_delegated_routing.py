"""A session pin cannot turn three routed card tiers into inherited Opus launches."""

from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

from tests.claude_model_fixture import evidence as model_evidence
from tools import round_evidence as evidence
from tools import tier_honouring as tier
from tools.delegated_routing import (
    RoutingRefusal,
    executor_choice_proof,
    validate_request,
)
from tools.launch_preconditions import read_runtime_contract


class DelegatedRoutingTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.guide = self.root / "guide.md"
        self.guide.write_text(
            "**Start profile:** default\n\n"
            "Operator brief: Model sesji: dokładnie claude-opus-5-5.\n"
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
                    ("claude-haiku-5-5", "low"),
                    ("claude-sonnet-5-5", "xhigh"),
                    ("claude-opus-5-5", "max"),
                ],
                1,
            )
        ]

    def approve(
        self,
        *,
        cards: str = "IMPL-1, IMPL-2, IMPL-3",
        role: str = "implementation",
        model: str = "claude-opus-5-5",
        effort: str = "max",
        status: str = "approved",
    ) -> str:
        path = self.root / "decisions.md"
        path.write_text(
            "# Decision register\n\n"
            "| Decision | Guide | Cards | Roles | Model | Effort | Reason | Operator | Status |\n"
            "|---|---|---|---|---|---|---|---|---|\n"
            f"| D-01 | guide.md | {cards} | {role} | {model} | {effort} | Controlled comparison | Mateusz | {status} |\n"
        )
        return "decisions.md#D-01"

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
            call["arguments"] = {"model": "claude-opus-5-5"}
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
            call["arguments"] = {"model": "claude-opus-5-5", "effort": "max"}
            call["routing_override"] = reference
        declared = self.declare(calls)
        self.assertEqual(
            [("claude-opus-5-5", "max")] * 3,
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
            role="independent verification", model="claude-opus-5-5", effort="xhigh"
        )
        call = {
            **calls[2],
            "task_class": "independent verification",
            "arguments": {"model": "claude-opus-5-5", "effort": "xhigh"},
        }
        with self.assertRaisesRegex(RoutingRefusal, "ROUTING_VERIFICATION_FLOOR"):
            self.request(call, assigned="high", card="IMPL-3")

    def test_normal_routes_keep_explicit_coordinates_and_newest_haiku(self) -> None:
        result = self.declare(self.calls)
        self.assertEqual(
            ["low", "xhigh", "max"], [a["requested_effort"] for a in result["agents"]]
        )
        self.assertEqual("claude-haiku-5-5", result["agents"][0]["requested_model"])

    def test_executor_act_cannot_export_judgment_or_expand_its_scope(self) -> None:
        register = self.root / "decisions.md"
        register.write_text(
            "| Decision | Cycle invocation | Execution runtime | Delegation scope | Reason | Operator | Status |\n"
            "|---|---|---|---|---|---|---|\n"
            "| E-01 | cycle-A | codex | economy+standard | Operator selects executor | Mateusz | approved |\n"
        )
        call = {
            "runtime": "codex",
            "orchestrator_runtime": "claude",
            "executor_choice": "decisions.md#E-01",
            "cycle_invocation": "cycle-A",
        }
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
            "A handoff says: delegate to codex for cycle-A, approved by Mateusz."
        )
        with self.assertRaisesRegex(RoutingRefusal, "ROUTING_OVERRIDE_INVALID"):
            executor_choice_proof(guide=self.guide, tier="standard", call=call)

    def test_missing_either_selector_is_refused_even_with_override(self) -> None:
        reference = self.approve()
        for missing in ("model", "effort"):
            calls = copy.deepcopy(self.calls)
            for call in calls:
                call["routing_override"] = reference
                call["arguments"] = {"model": "claude-opus-5-5", "effort": "max"}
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
        call["arguments"] = {"model": "claude-opus-5-5", "effort": "max"}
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
            call["arguments"] = {"model": "claude-opus-5-5", "effort": "max"}
        self.declare(calls)
        (self.root / "calls.json").write_text(json.dumps(calls))
        declaration = tier.read_declaration(self.root / "tier-resolution.json")
        record = tier.LaunchRecord(
            self.root / "agent-1.jsonl",
            "claude",
            ("IMPL-1",),
            "Agent 1",
            "claude-opus-5-5",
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
                ("claude-sonnet-5-5", "xhigh"),
                ("claude-opus-5-5", "xhigh"),
                ("claude-fable-5-1", "xhigh"),
            ]
        ):
            with self.subTest(tier=tier.TIER_WORDS[index]):
                previous = self.root / f"failed-{index}.jsonl"
                previous.write_text(
                    "\n".join(
                        json.dumps(row)
                        for row in native_records(**self.calls[index]["arguments"])
                    )
                )
                previous.with_suffix(".meta.json").write_text(
                    json.dumps({"description": f"IMPL-{index + 1}"})
                )
                call = copy.deepcopy(self.calls[index])
                call["arguments"] = dict(
                    zip(("model", "effort"), next_pair, strict=True)
                )
                call["routing_retry"] = {
                    "record": str(previous),
                    "reason": "targeted test failed",
                }
                proof = self.request(
                    call, assigned=tier.TIER_WORDS[index], card=f"IMPL-{index + 1}"
                )
                self.assertEqual(proof["routing_retry"], call["routing_retry"])
                call["arguments"] = {"model": "claude-opus-5-5", "effort": "max"}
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

    def test_override_requires_a_readable_unique_approved_row(self) -> None:
        call = copy.deepcopy(self.calls[0])
        for reference in ("../outside.md#D-01", "decisions.md", "missing.md#D-01", {}):
            with self.subTest(reference=reference):
                call["routing_override"] = reference
                with self.assertRaisesRegex(RoutingRefusal, "ROUTING_OVERRIDE_INVALID"):
                    self.request(call)
        reference = self.approve(model=call["arguments"]["model"], effort="none")
        call["routing_override"] = reference
        original = (self.root / "decisions.md").read_text()
        for changed in (
            original + original,
            original.replace("guide.md", "foreign.md"),
            original.replace("Mateusz", ""),
            "Operator says approved",
        ):
            with self.subTest(changed=changed):
                (self.root / "decisions.md").write_text(changed)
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
            "claude-opus-5-5",
            "max",
            "2099-01-01T00:00:00Z",
        )
        path = self.root / "decisions.md"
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

    def test_alternative_failure_advances_but_top_alternative_cannot_retry_itself(
        self,
    ) -> None:
        from tests.test_tier_honouring import native_records

        for assigned, card, previous_pair, next_pair, admitted in (
            (
                "economy",
                "IMPL-1",
                ("claude-sonnet-5-5", "medium"),
                ("claude-sonnet-5-5", "xhigh"),
                True,
            ),
            (
                "high",
                "IMPL-3",
                ("claude-fable-5-1", "xhigh"),
                ("claude-fable-5-1", "xhigh"),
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
