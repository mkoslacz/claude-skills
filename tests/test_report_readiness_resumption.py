"""A report-readiness retry keeps the terminal and all card outcomes unknown."""

from __future__ import annotations

import hashlib
import json
from dataclasses import replace
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from tests import test_review_cycle_phase_contract as phase
from tests import test_round_close as fixtures
from tools import readiness_resumption, report_preflight, round_close, round_evidence

CONTRACT = phase.CONTRACT
ACT = "docs/audits/operator-decisions-20260101-1200-readiness.md#RESUME-02"


def readiness_evidence(**changes):
    return CONTRACT.ReportReadinessGlobalGateResumption(
        **{
            "decision": ACT,
            "guide": phase.GUIDE,
            "report": phase.VERIFY_1,
            "implementation_report": phase.IMPL_1,
            "implementation_order": 1,
            "round_bound": 5,
            "failed_global_checks": ("holistic audit",),
            "refusal": readiness_resumption.REFUSAL,
            **changes,
        }
    )


def blocked_machine(*, outcomes=None, ivs=None, checks=None, cards=phase.CARDS):
    base = phase.machine(round_bound=5)
    pointers = replace(
        base.pointers,
        invocation_interface_cards=cards,
    )
    machine = CONTRACT.DeliveryPhaseMachine(
        pointers=pointers,
        target_cards=cards,
        target_findings=base.target_findings,
        terminal_context=phase.terminal_package_context(CONTRACT),
    )
    accepted = phase.implementation(phase.IMPL_1, 1, cards)
    phase.admit_and_accept_implementation(machine, accepted)
    unknown = dict.fromkeys(cards, "not checked")
    if outcomes is not None:
        unknown.update(outcomes)
    evidence = phase.verification(
        report=phase.VERIFY_1,
        implementation_report=phase.IMPL_1,
        implementation_order=1,
        previous=None,
        outcomes=unknown,
        target_ivs=ivs or {},
        checks=checks or CONTRACT.GlobalChecks(True, True, False),
    )
    handover = machine.accept_verification(evidence)
    if handover is None:
        raise AssertionError("fixture must stop at the incomplete holistic audit")
    return machine


class ReadinessPhaseTests(TestCase):
    def test_new_driver_preserves_terminal_and_reselects_every_unknown_card(self):
        cards = frozenset(f"{phase.GUIDE}#IMPL-{number:02d}" for number in range(1, 65))
        old = blocked_machine(cards=cards)
        terminal = old.blocked_handover
        inventory = old.terminal_report_inventory

        resumed = old.resume_report_readiness_global_gate(readiness_evidence())

        self.assertIs(old.blocked_handover, terminal)
        self.assertEqual(old.phase, CONTRACT.Phase.BLOCKED)
        self.assertEqual(old.terminal_reason, CONTRACT.StopReason.GLOBAL_GATE)
        self.assertEqual(resumed.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertEqual(resumed.pointers.delivery_round, 1)
        self.assertEqual(resumed.pointers.round_bound, 5)
        self.assertEqual(resumed.cumulative_outcomes, {})
        self.assertEqual(resumed.latest_measured_outcomes, {})
        self.assertEqual(resumed.open_target_ivs, {})
        self.assertEqual(resumed.required_implementation_cards(), cards)
        self.assertEqual(resumed.pointers.verification_chain_head, phase.VERIFY_1)
        self.assertIsNone(resumed._accepted_verification_report)
        self.assertIsNone(resumed._last_global_checks)

        with self.assertRaises(CONTRACT.ScopeViolation):
            resumed.begin_implementation_attempt(
                guide=phase.GUIDE, attempted_cards=frozenset({phase.CARD_A})
            )
        self.assertIsNone(
            resumed.begin_implementation_attempt(
                guide=phase.GUIDE, attempted_cards=cards
            )
        )
        self.assertEqual(resumed.pointers.delivery_round, 2)
        self.assertEqual(old.pointers.delivery_round, 1)
        self.assertEqual(old.terminal_report_inventory, inventory)
        with self.assertRaises(CONTRACT.TransitionViolation):
            old.declare_success()

    def test_core_driver_rejects_semantic_proposals_even_before_acceptance(self):
        cases = (
            {phase.CARD_A: "partial"},
            {phase.CARD_A: "verified"},
        )
        for outcomes in cases:
            with self.subTest(outcomes=outcomes):
                old = blocked_machine(outcomes=outcomes)
                with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "semantic"):
                    old.resume_report_readiness_global_gate(readiness_evidence())

        old = blocked_machine(
            ivs={f"{phase.VERIFY_1}#IV-01": frozenset({phase.CARD_A})}
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "semantic"):
            old.resume_report_readiness_global_gate(readiness_evidence())

        old = blocked_machine(checks=CONTRACT.GlobalChecks(False, True, False))
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "semantic"):
            old.resume_report_readiness_global_gate(readiness_evidence())

    def test_readiness_act_is_single_use_and_cannot_resume_a_stale_terminal(self):
        old = blocked_machine()
        resumed = old.resume_report_readiness_global_gate(readiness_evidence())
        with self.assertRaises(CONTRACT.TransitionViolation):
            resumed.resume_report_readiness_global_gate(readiness_evidence())
        with self.assertRaises(CONTRACT.EvidenceViolation):
            old.resume_report_readiness_global_gate(
                readiness_evidence(report=phase.VERIFY_2)
            )
        with self.assertRaises(CONTRACT.EvidenceViolation):
            old.resume_report_readiness_global_gate(
                readiness_evidence(implementation_report=phase.IMPL_2)
            )
        with self.assertRaises(CONTRACT.EvidenceViolation):
            old.resume_report_readiness_global_gate(readiness_evidence(round_bound=6))


class ReadinessReplayTests(TestCase):
    """A synthetic Git history exercises the committed act and round-close path."""

    def setUp(self):
        fixture = fixtures.RoundCloseResumeTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.fixture = fixture
        self.root = fixture.root
        self.guide = fixture.guide
        self.ledger = fixture.ledger
        self.impl1 = fixture.impl
        self.verify1 = fixture.verification
        self.impl2 = self.impl1.replace("1000", "1300")
        self.verify2 = self.verify1.replace("1100", "1400")
        self.readiness_ref = ACT
        self.resource_ref = (
            "docs/audits/operator-decisions-20260101-1159-resource.md#RESUME-01"
        )
        self._install_history()

    @staticmethod
    def sha(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def _install_history(self):
        cards = [f"IMPL-{number:02d}" for number in range(1, 65)]
        findings = [f"OP-{number:02d}" for number in range(1, 65)]
        source_path = self.fixture.fixture.SOURCE
        source_text = (
            "# Source\n\n## Findings\n\n| ID | Severity | Description |\n|---|---|---|\n"
            + "\n".join(
                f"| {finding} | medium | fixture scope {index} |"
                for index, finding in enumerate(findings, 1)
            )
            + "\n\n## Handoff\n- Source: `operator`\n- Scope: "
            + ", ".join(findings)
            + "\n- State: `open`\n- Evidence: `fixture`\n- Next: `none`\n"
        )
        (self.root / source_path).write_text(source_text)
        guide_header = "\n".join(
            line
            for line in (self.root / self.guide).read_text().splitlines()
            if line.startswith("**") and not line.startswith("**Source:")
        )
        guide = (
            f"# Implementation guide\n\n{guide_header}\n\n## Cards\n\n"
            + "\n\n".join(
                f"### {card}: Synthetic card {index}\n\n**Source:** `{source_path}#{findings[index - 1]}`\n\n"
                f"#### Scope\n- Files: `src/card-{index:02d}.py`"
                for index, card in enumerate(cards, 1)
            )
            + "\n\n## Execution plan\n\n### Guide execution wave 1\n\n"
            "- **Agent 1 — Workstream A: synthetic fixture** — IMPL-01 — files: `src/card-01.py` — complexity: M — reasoning: high\n"
            f"\n## Handoff\n- Source: `{source_path}`\n- Scope: "
            + ", ".join(f"`{source_path}#{finding}`" for finding in findings)
            + "\n- State: `planned`\n- Evidence: `fixture`\n- Next: `none`\n"
        )
        (self.root / self.guide).write_text(guide)
        package = "\n".join(
            line for line in guide_header.splitlines() if line.startswith("**")
        )
        result_rows = "\n".join(
            f"| `{self.guide}#{card}` | implemented | synthetic fixture |"
            for card in cards
        )
        impl1_text = (
            f"# Implementation report\n**Delivery round:** 1 of 50\n"
            f"**Source:** `{self.guide}`, `none`\n{package}\n\n## Card results\n"
            "| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"{result_rows}\n\n## Handoff\n- Source: `{self.guide}`\n- Scope: "
            + ", ".join(f"`{self.guide}#{card}`" for card in cards)
            + "\n- State: `implemented`\n- Evidence: `fixture`\n- Next: `none`\n"
        )
        blocked_rows = "\n".join(
            f"| `{self.guide}#{card}` | not checked | global gate blocked admission |"
            for card in cards
        )
        globals_blocked = (
            "## Global checks\n| Check | Outcome | Evidence |\n|---|---|---|\n"
            "| full regression | PASS | `python3 -m unittest` exit 0; tests 4/4 |\n"
            "| quality gates | PASS | `./check.sh` exit 0; stages 3/3 |\n"
            "| holistic audit | NOT RUN | min-free-bytes-reserve |\n"
        )
        card_verify = (
            "## Card verification\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"{blocked_rows}\n"
        )
        empty_findings = (
            "## Findings\n| ID | Card | Severity | Problem |\n|---|---|---|---|\n"
        )
        protected_admission = (
            "## Protected independent admission\n\n"
            '```json\n{"fixture": "independence validation is isolated in these chain tests"}\n```\n'
        )
        handoff = (
            f"\n## Handoff\n- Source: `{self.guide}`\n- Scope: "
            + ", ".join(f"`{self.guide}#{card}`" for card in cards)
            + "\n- State: `blocked`\n- Evidence: `synthetic global gate`\n- Next: `none`\n"
        )
        verify1_text = (
            f"# Verification\n**Delivery round:** 1 of 50\n"
            f"**Source:** `{self.guide}`, `{self.impl1}`, `none`\n{package}\n"
            "\n## Verification moment\n**Previous verification-chain head:** `none`\n"
            f"\n{protected_admission}\n{globals_blocked}\n## Holistic audit\nNOT RUN — min-free-bytes-reserve.\n\n"
            f"{card_verify}\n{empty_findings}{handoff}"
            "\n**Managed-probe capacity evidence:** min_free_bytes=40; required allocation plus reserve: 100.\n"
        )
        for name in (self.impl1.replace("1000", "0950"),):
            (self.root / name).unlink(missing_ok=True)
        (self.root / self.impl1).write_text(impl1_text)
        (self.root / self.verify1).write_text(verify1_text)
        self.fixture.commit()
        self.artifact1_commit = fixtures.git(self.root, "rev-parse", "HEAD")

        capacity = self.root / "capacity.json"
        terminal = self.root / "terminal.txt"
        terminal.write_text(
            "stop_reason: global gate\nfailed_global_checks: holistic audit\n"
        )
        capacity.write_text(
            json.dumps(
                {
                    "old_verification": self.verify1,
                    "old_verification_sha256": self.sha(self.root / self.verify1),
                    "old_required_bytes": 100,
                    "free_bytes": 200,
                    "original_refused_estimate_bytes": 60,
                    "minimum_reserve_bytes": 40,
                    "operator_native_item": "msg_0123-abcd",
                    "operator_at": "2026-01-01T11:59:00Z",
                    "operator_quote": "retry fixture",
                }
            )
        )
        resource_act_path = self.root / self.resource_ref.partition("#")[0]
        resource_act_path.parent.mkdir(parents=True, exist_ok=True)
        resource_act_path.write_text(
            "# Operator act\n\n## RESUME-01\n\n"
            "**Status:** approved\n**Kind:** resource-global-gate-resumption-v1\n"
            f"**Guide:** `{self.guide}`\n**Blocked verification:** `{self.verify1}`\n"
            f"**Blocked verification commit:** {self.artifact1_commit}\n"
            f"**Blocked verification SHA256:** {self.sha(self.root / self.verify1)}\n"
            f"**Latest implementation:** `{self.impl1}`\n"
            f"**Latest implementation commit:** {self.artifact1_commit}\n"
            f"**Latest implementation SHA256:** {self.sha(self.root / self.impl1)}\n"
            "**Failed global checks:** `holistic audit`\n"
            "**Resource refusal:** min-free-bytes-reserve\n"
            f"**Capacity proof:** `{capacity}`\n**Capacity proof SHA256:** {self.sha(capacity)}\n"
            f"**Terminal evidence:** `{terminal}`\n**Terminal evidence SHA256:** {self.sha(terminal)}\n"
            "**Required free bytes:** 100\n**Observed free bytes:** 200\n"
            "**Operator message:** msg_0123-abcd — 2026-01-01T11:59:00Z — retry fixture\n"
            f"**Scope:** {readiness_resumption.SCOPE}\n**Round bound:** 50\n"
        )
        self.fixture.commit()

        impl2_text = (
            f"# Implementation report\n**Delivery round:** 2 of 50\n"
            f"**Source:** `{self.guide}`, `{self.verify1}`\n{package}\n\n## Card results\n"
            "| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"{result_rows}\n\n**Global-gate resumption:** `{self.resource_ref}`\n"
            f"\n## Handoff\n- Source: `{self.guide}`\n- Scope: "
            + ", ".join(f"`{self.guide}#{card}`" for card in cards)
            + "\n- State: `implemented`\n- Evidence: `fixture`\n- Next: `none`\n"
        )
        readiness_block = "\n## Report readiness block\nBLOCKED — missing mandatory wave-gate status.\n"
        verify2_text = (
            f"# Verification\n**Delivery round:** 2 of 50\n"
            f"**Source:** `{self.guide}`, `{self.impl2}`, `{self.verify1}`\n{package}\n"
            f"\n## Verification moment\n**Previous verification-chain head:** `{self.verify1}`\n"
            f"\n{protected_admission}\n{globals_blocked.replace('min-free-bytes-reserve', 'missing-wave-gate-status')}"
            "\n## Holistic audit\nNOT RUN — missing-wave-gate-status.\n\n"
            f"{card_verify}\n{empty_findings}{handoff}{readiness_block}"
            "\n**Global-gate resumption:** `" + self.resource_ref + "`\n"
        )
        (self.root / self.impl2).write_text(impl2_text)
        (self.root / self.verify2).write_text(verify2_text)
        self.fixture.commit()
        self.blocked_commit = fixtures.git(self.root, "rev-parse", "HEAD")
        self.terminal2 = self.root / "readiness-terminal.txt"
        self.terminal2.write_text(
            "stop_reason: global gate\nfailed_global_checks: holistic audit\n"
        )
        act_path = self.root / self.readiness_ref.partition("#")[0]
        act_path.parent.mkdir(parents=True, exist_ok=True)
        act_path.write_text(
            "# Operator act\n\n## RESUME-02\n\n"
            "**Status:** approved\n**Kind:** report-readiness-global-gate-resumption-v1\n"
            f"**Guide:** `{self.guide}`\n**Blocked verification:** `{self.verify2}`\n"
            f"**Blocked verification commit:** {self.blocked_commit}\n"
            f"**Blocked verification SHA256:** {self.sha(self.root / self.verify2)}\n"
            f"**Latest implementation:** `{self.impl2}`\n"
            f"**Latest implementation commit:** {self.blocked_commit}\n"
            f"**Latest implementation SHA256:** {self.sha(self.root / self.impl2)}\n"
            "**Failed global checks:** `holistic audit`\n"
            "**Readiness refusal:** missing-wave-gate-status\n"
            f"**Spent delivery rounds:** 2\n**Round bound:** 50\n"
            f"**Terminal evidence:** `{self.terminal2}`\n**Terminal evidence SHA256:** {self.sha(self.terminal2)}\n"
            "**Operator message:** msg_0123-abcd — 2026-01-01T12:00:00Z — retry fixture\n"
            f"**Scope:** {readiness_resumption.SCOPE}\n"
        )
        self.fixture.commit()
        self.write_ledger()

    def write_ledger(self):
        opened = [
            f"{self.fixture.fixture.SOURCE}#OP-{number:02d}" for number in range(1, 65)
        ]
        refs = ", ".join(f"`{ref}`" for ref in opened)
        digest = round_close.open_set_digest(opened)
        baseline = f"| 0 | 0 | intake | `{digest}` · 64 | none | none | {refs} | `{self.guide}` | 0 | baseline | none | none |"
        observation = f"| 1 | 1 | verify-blocked | `{digest}` · 64 | none | none | {refs} | `{self.guide}` | 1 | blocked | none | none |"
        self.ledger.write_text(
            "**Cycle plan:** `none — standalone goal`\n\n"
            + fixtures.LEDGER.replace(
                "\n## A prose section",
                "\n" + baseline + "\n" + observation + "\n\n## A prose section",
            )
        )
        self.fixture.commit()

    def resume(self):
        with patch.object(round_close, "validate_record_bytes", return_value=[]):
            return round_close.resume_machine(
                root=self.root,
                guide=self.guide,
                verification=self.verify2,
                ledger=self.ledger,
                report_readiness_resumption=self.readiness_ref,
            )

    def _install_variant_act(
        self, number: int, report_text: str, *, bound: int = 50
    ) -> str:
        """Commit one internally consistent act/report pair for reader negatives."""
        fixtures.git(self.root, "reset", "--hard", self.blocked_commit)
        self.terminal2.write_text(
            "stop_reason: global gate\nfailed_global_checks: holistic audit\n"
        )
        (self.root / self.verify2).write_text(report_text)
        self.fixture.commit()
        report_commit = fixtures.git(self.root, "rev-parse", "HEAD")
        act_path = f"docs/audits/operator-decisions-20260101-1200-variant-{number}.md"
        act_ref = f"{act_path}#RESUME-{number:02d}"
        physical = self.root / act_path
        physical.parent.mkdir(parents=True, exist_ok=True)
        physical.write_text(
            f"# Operator act\n\n## RESUME-{number:02d}\n\n"
            "**Status:** approved\n"
            "**Kind:** report-readiness-global-gate-resumption-v1\n"
            f"**Guide:** `{self.guide}`\n"
            f"**Blocked verification:** `{self.verify2}`\n"
            f"**Blocked verification commit:** {report_commit}\n"
            f"**Blocked verification SHA256:** {self.sha(self.root / self.verify2)}\n"
            f"**Latest implementation:** `{self.impl2}`\n"
            f"**Latest implementation commit:** {self.blocked_commit}\n"
            f"**Latest implementation SHA256:** {self.sha(self.root / self.impl2)}\n"
            "**Failed global checks:** `holistic audit`\n"
            "**Readiness refusal:** missing-wave-gate-status\n"
            "**Spent delivery rounds:** 2\n"
            f"**Round bound:** {bound}\n"
            f"**Terminal evidence:** `{self.terminal2}`\n"
            f"**Terminal evidence SHA256:** {self.sha(self.terminal2)}\n"
            "**Operator message:** msg_0123-abcd — 2026-01-01T12:00:00Z — retry fixture\n"
            f"**Scope:** {readiness_resumption.SCOPE}\n"
        )
        self.fixture.commit()
        return act_ref

    def test_committed_readiness_act_recovers_tail_without_fabricating_o2(self):
        original_ledger = self.ledger.read_bytes()
        machine, state = self.resume()
        self.assertEqual(
            (2, 3, 1),
            (state["spent_rounds"], state["next_attempt"], state["ledger_iteration"]),
        )
        self.assertEqual(1, state["ledger_observed_spent_rounds"])
        self.assertEqual([], state["verified"])
        self.assertEqual(64, len(state["repair_selection"]))
        self.assertEqual({}, machine.cumulative_outcomes)
        self.assertEqual({}, machine.latest_measured_outcomes)
        self.assertEqual({}, machine.open_target_ivs)
        self.assertEqual(64, len(machine.required_implementation_cards()))
        self.assertEqual(original_ledger, self.ledger.read_bytes())
        self.assertEqual(1, len(state["report_readiness_resumptions"]))
        self.assertEqual(1, len(state["resource_resumptions"]))

    def test_act_does_not_repair_a_corrupt_ledger_observation(self):
        bad = self.ledger.read_text().replace(
            "| 1 | 1 | verify-blocked |", "| 1 | 0 | verify-blocked |"
        )
        self.ledger.write_text(bad)
        self.fixture.commit()
        with self.assertRaisesRegex(
            round_close.RoundCloseError,
            r"linked completed attempts do not cover ledger baseline \+ 1 through current cost",
        ):
            self.resume()

    def test_explicit_cli_route_and_repair_preflight_keep_the_readiness_act_typed(self):
        args = round_close._parser().parse_args(
            [
                "resume",
                "--root",
                str(self.root),
                "--guide",
                self.guide,
                "--verification",
                self.verify2,
                "--ledger",
                str(self.ledger),
                "--report-readiness-resumption",
                self.readiness_ref,
            ]
        )
        self.assertEqual(self.readiness_ref, args.report_readiness_resumption)
        with (
            patch.object(round_close, "validate_record_bytes", return_value=[]),
            patch.object(round_evidence, "repair_feasibility", return_value=[]),
        ):
            priced = round_evidence.repair_preflight(
                self.root.resolve(),
                self.guide,
                self.verify2,
                self.ledger,
                None,
                [f"IMPL-{number:02d}" for number in range(1, 65)],
                report_readiness_resumption=self.readiness_ref,
            )
        self.assertTrue(priced["launch_admitted"])
        self.assertEqual(
            self.readiness_ref, priced["inputs"]["report_readiness_resumption"]
        )
        self.assertEqual(64, len(priced["attempted_cards"]))

    def test_committed_act_and_blocked_artifact_bytes_are_immutable(self):
        act_path = self.root / self.readiness_ref.partition("#")[0]
        act_text = act_path.read_text()
        act_path.write_text(
            act_text.replace("**Status:** approved", "**Status:** proposed")
        )
        self.fixture.commit()
        with self.assertRaisesRegex(
            round_close.RoundCloseError, "changed after its first"
        ):
            readiness_resumption.read(self.root, self.readiness_ref)

        act_path.write_text(act_text)
        self.fixture.commit()
        report_path = self.root / self.verify2
        report_path.write_text(report_path.read_text() + "\nchanged bytes\n")
        self.fixture.commit()
        with self.assertRaisesRegex(
            round_close.RoundCloseError, "committed bytes differ"
        ):
            readiness_resumption.read(self.root, self.readiness_ref)

    def test_reader_refuses_semantic_feedback_global_quality_failure_and_wrong_bound(
        self,
    ):
        original = fixtures.git(
            self.root, "show", f"{self.blocked_commit}:{self.verify2}"
        )
        cases = (
            (
                original.replace(
                    f"| `{self.guide}#IMPL-01` | not checked |",
                    f"| `{self.guide}#IMPL-01` | partial |",
                ),
                50,
                "every guide card not checked",
            ),
            (
                original.replace(
                    "| quality gates | PASS | `./check.sh` exit 0; stages 3/3 |",
                    "| quality gates | FAIL | `./check.sh` exit 1; stages 2/3 |",
                ),
                50,
                "only the holistic audit",
            ),
            (original, 49, "exact spent delivery round and bound"),
        )
        for number, (report_text, bound, expected) in enumerate(cases, start=3):
            with self.subTest(expected=expected):
                act_ref = self._install_variant_act(number, report_text, bound=bound)
                with self.assertRaisesRegex(round_close.RoundCloseError, expected):
                    readiness_resumption.read(self.root, act_ref)

    def test_a_readiness_act_cannot_be_passed_through_the_resource_cli_slot(self):
        with (
            patch.object(round_close, "validate_record_bytes", return_value=[]),
            self.assertRaisesRegex(round_close.RoundCloseError, "kind does not match"),
        ):
            round_close.resume_machine(
                root=self.root,
                guide=self.guide,
                verification=self.verify2,
                ledger=self.ledger,
                resource_resumption=self.readiness_ref,
            )

    def test_successor_implementation_and_verification_bind_new_act(self):
        cards = [f"IMPL-{number:02d}" for number in range(1, 65)]
        package = "\n".join(
            line
            for line in (self.root / self.guide).read_text().splitlines()
            if line.startswith("**") and not line.startswith("**Source:")
        )
        impl3 = self.impl2.replace("1300", "1500")
        rows = "\n".join(
            f"| `{self.guide}#{card}` | implemented | fresh repair |" for card in cards
        )
        impl_text = (
            f"# Implementation report\n**Delivery round:** 3 of 50\n"
            f"**Source:** `{self.guide}`, `{self.verify2}`\n{package}\n"
            "## Summary\n- **Wave gate exit status:** wave 1: 0 (marker present, log 23B)\n"
            "## Card results\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"{rows}\n**Global-gate resumption:** `{self.readiness_ref}`\n"
            f"\n## Handoff\n- Source: `{self.guide}`\n- Scope: "
            + ", ".join(f"`{self.guide}#{card}`" for card in cards)
            + "\n- State: `implemented`\n- Evidence: `fixture`\n- Next: `none`\n"
        )
        missing_status = impl_text.replace(
            "## Summary\n- **Wave gate exit status:** wave 1: 0 (marker present, log 23B)\n",
            "## Summary\n",
        )
        guide_text = (self.root / self.guide).read_text()
        bare_status_errors = report_preflight.wave_gate_status_errors(
            impl_text.replace("wave 1: 0 (marker present, log 23B)", "wave 1: 0"),
            root=self.root,
            artifact_path=impl3,
            guide=guide_text,
        )
        self.assertTrue(
            any("bare exit code" in error for error in bare_status_errors),
            bare_status_errors,
        )
        draft_errors = report_preflight.draft_errors(
            missing_status,
            artifact_path=impl3,
            role="implementation",
            root=self.root,
        )
        self.assertTrue(
            any(
                "round record carries no wave gate exit status" in error
                for error in draft_errors
            ),
            draft_errors,
        )
        self.assertEqual([], readiness_resumption.report_errors(impl_text, self.root))
        (self.root / impl3).write_text(impl_text)
        self.fixture.commit()
        before_verifier = report_preflight.verifier_readiness_errors(
            missing_status,
            root=self.root,
            artifact_path=impl3,
            readiness={
                "admitted_head": fixtures.git(self.root, "rev-parse", "HEAD"),
                "collection": {},
                "required_readings": [],
            },
        )
        self.assertTrue(
            any(
                "round record carries no wave gate exit status" in error
                for error in before_verifier
            ),
            before_verifier,
        )
        verify_text = (
            f"# Verification\n**Delivery round:** 3 of 50\n"
            f"**Source:** `{self.guide}`, `{impl3}`, `{self.verify2}`\n{package}\n"
            f"\n## Verification moment\n**Previous verification-chain head:** `{self.verify2}`\n"
            f"**Global-gate resumption:** `{self.readiness_ref}`\n"
        )
        self.assertEqual([], readiness_resumption.report_errors(verify_text, self.root))
        self.assertTrue(
            readiness_resumption.report_errors(
                verify_text.replace(f"`{impl3}`", f"`{self.impl2}`"), self.root
            )
        )
        incomplete = impl_text.replace(
            f"| `{self.guide}#IMPL-64` | implemented | fresh repair |\n", ""
        )
        self.assertTrue(readiness_resumption.report_errors(incomplete, self.root))
