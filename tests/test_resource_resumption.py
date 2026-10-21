"""A resource retry preserves its terminal, unknown cards and complete history."""

from __future__ import annotations

import hashlib
import json
import tempfile
from dataclasses import replace
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from tests import test_review_cycle_phase_contract as phase
from tests import test_round_close as fixtures
from tools import resource_resumption, round_close, round_evidence

CONTRACT = phase.CONTRACT
ACT = "docs/audits/operator-decisions-20260101-1200-resource.md#RESUME-01"


def evidence(**overrides):
    return CONTRACT.ResourceGlobalGateResumption(
        **{
            "decision": ACT,
            "guide": phase.GUIDE,
            "report": phase.VERIFY_1,
            "implementation_report": phase.IMPL_1,
            "implementation_order": 1,
            "round_bound": 5,
            "failed_global_checks": ("holistic audit",),
            "refusal": "min-free-bytes-reserve",
            **overrides,
        }
    )


def stopped():
    machine = phase.machine()
    phase.admit_and_accept_implementation(
        machine, phase.implementation(phase.IMPL_1, 1, phase.CARDS)
    )
    machine.accept_verification(
        phase.verification(
            report=phase.VERIFY_1,
            implementation_report=phase.IMPL_1,
            implementation_order=1,
            previous=None,
            outcomes={phase.CARD_A: "verified", phase.CARD_B: "partial"},
            checks=CONTRACT.GlobalChecks(True, True, False),
        )
    )
    return machine


class ResourcePhaseTests(TestCase):
    def test_new_driver_keeps_terminal_and_unknown_states_and_spends_next_round(self):
        old = stopped()
        terminal = old.blocked_handover
        inventory = old.terminal_report_inventory
        resumed = old.resume_resource_global_gate(evidence())
        self.assertIs(old.blocked_handover, terminal)
        self.assertEqual(old.phase, CONTRACT.Phase.BLOCKED)
        self.assertEqual(old.terminal_reason, CONTRACT.StopReason.GLOBAL_GATE)
        self.assertEqual(resumed.pointers.delivery_round, 1)
        self.assertEqual(resumed.pointers.round_bound, 5)
        self.assertEqual(resumed.cumulative_outcomes, {})
        self.assertEqual(resumed.latest_measured_outcomes, {})
        self.assertEqual(resumed.open_target_ivs, {})
        self.assertEqual(resumed.required_implementation_cards(), phase.CARDS)
        self.assertEqual(resumed.pointers.verification_chain_head, phase.VERIFY_1)
        self.assertIsNone(resumed._accepted_verification_report)
        self.assertIsNone(resumed._last_global_checks)
        with self.assertRaises(CONTRACT.ScopeViolation):
            resumed.begin_implementation_attempt(
                guide=phase.GUIDE, attempted_cards=frozenset({phase.CARD_B})
            )
        self.assertIsNone(
            resumed.begin_implementation_attempt(
                guide=phase.GUIDE, attempted_cards=phase.CARDS
            )
        )
        self.assertEqual(resumed.pointers.delivery_round, 2)
        self.assertEqual(old.pointers.delivery_round, 1)
        resumed.cumulative_outcomes[phase.CARD_A] = CONTRACT.CardOutcome.PARTIAL
        resumed.outcomes.root_pending.clear()
        resumed._remember_report_path(phase.IMPL_2)
        self.assertEqual(old.cumulative_outcomes, {})
        self.assertEqual(old.outcomes.root_pending, [phase.SOURCE])
        self.assertEqual(old.terminal_report_inventory, inventory)
        with self.assertRaises(CONTRACT.TransitionViolation):
            old.declare_success()

    def test_stale_mismatched_and_reused_evidence_refuses(self):
        old = stopped()
        for changes in (
            {"guide": "docs/impl-guides/other.md"},
            {"report": phase.VERIFY_2},
            {"implementation_report": phase.IMPL_2},
            {"implementation_order": 2},
            {"round_bound": 6},
        ):
            with (
                self.subTest(changes=changes),
                self.assertRaises(CONTRACT.EvidenceViolation),
            ):
                old.resume_resource_global_gate(evidence(**changes))
        resumed = old.resume_resource_global_gate(evidence())
        with self.assertRaises(CONTRACT.TransitionViolation):
            resumed.resume_resource_global_gate(evidence())
        phase.admit_and_accept_implementation(
            resumed, phase.implementation(phase.IMPL_2, 2, phase.CARDS, phase.VERIFY_1)
        )
        resumed.accept_verification(
            phase.verification(
                report=phase.VERIFY_2,
                implementation_report=phase.IMPL_2,
                implementation_order=2,
                previous=phase.VERIFY_1,
                outcomes={phase.CARD_A: "blocked", phase.CARD_B: "blocked"},
                checks=CONTRACT.GlobalChecks(True, True, False),
            )
        )
        with self.assertRaises(CONTRACT.EvidenceViolation):
            resumed.resume_resource_global_gate(evidence())
        with self.assertRaises(CONTRACT.EvidenceViolation):
            resumed.resume_resource_global_gate(
                evidence(
                    report=phase.VERIFY_2,
                    implementation_report=phase.IMPL_2,
                    implementation_order=2,
                )
            )

    def test_nonresource_gate_and_bound_cannot_be_waived(self):
        for checks in (
            ("full regression",),
            ("quality gates",),
            ("holistic audit", "quality gates"),
        ):
            with (
                self.subTest(checks=checks),
                self.assertRaises(CONTRACT.EvidenceViolation),
            ):
                evidence(failed_global_checks=checks)
        old = stopped()
        old._round_bound = 1
        old._pointers = replace(old._pointers, round_bound=1)
        resumed = old.resume_resource_global_gate(evidence(round_bound=1))
        stop = resumed.begin_implementation_attempt(
            guide=phase.GUIDE, attempted_cards=phase.CARDS
        )
        self.assertEqual(stop.stop_reason, CONTRACT.StopReason.BOUND)
        with self.assertRaises(CONTRACT.EvidenceViolation):
            evidence(refusal="unknown")
        with self.assertRaises(CONTRACT.TransitionViolation):
            phase.machine().resume_resource_global_gate(evidence())

    def test_a_distinct_act_cannot_resume_a_second_resource_block_same_guide(self):
        original = stopped()
        first_terminal = original.blocked_handover
        resumed = original.resume_resource_global_gate(evidence())
        phase.admit_and_accept_implementation(
            resumed, phase.implementation(phase.IMPL_2, 2, phase.CARDS, phase.VERIFY_1)
        )
        resumed.accept_verification(
            phase.verification(
                report=phase.VERIFY_2,
                implementation_report=phase.IMPL_2,
                implementation_order=2,
                previous=phase.VERIFY_1,
                outcomes={phase.CARD_A: "blocked", phase.CARD_B: "blocked"},
                checks=CONTRACT.GlobalChecks(True, True, False),
            )
        )
        second_terminal = resumed.blocked_handover
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "one resource recovery per guide"
        ):
            resumed.resume_resource_global_gate(
                evidence(
                    decision=ACT.replace("RESUME-01", "RESUME-02"),
                    report=phase.VERIFY_2,
                    implementation_report=phase.IMPL_2,
                    implementation_order=2,
                )
            )
        self.assertIs(original.blocked_handover, first_terminal)
        self.assertIs(resumed.blocked_handover, second_terminal)
        self.assertEqual(original.pointers.delivery_round, 1)
        self.assertEqual(resumed.pointers.delivery_round, 2)
        self.assertEqual(resumed.phase, CONTRACT.Phase.BLOCKED)
        self.assertEqual(resumed.terminal_reason, CONTRACT.StopReason.GLOBAL_GATE)
        self.assertEqual(resumed.cumulative_outcomes, {})
        self.assertEqual(resumed.open_target_ivs, {})


class ResourceReplayTests(TestCase):
    def setUp(self):
        fixture = fixtures.RoundCloseResumeTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.fixture = fixture
        self.root = fixture.root
        self.guide, self.impl, self.verify = (
            fixture.guide,
            fixture.impl,
            fixture.verification,
        )
        self.ledger = fixture.ledger
        report = self.root / self.verify
        text = (
            report.read_text()
            .replace(
                "| holistic audit | PASS | See `## Holistic audit`; completed independent walk |",
                "| holistic audit | NOT RUN | min-free-bytes-reserve; allocation refused |",
            )
            .replace(
                "| verified | independent observed behavior |",
                "| not checked | incomplete audit |",
            )
        )
        text = text[: text.index("## Findings")] + text[text.index("## Handoff") :]
        text = text.replace(", IV-01", "")
        text += "\n**Managed-probe capacity evidence:** min_free_bytes=40; required allocation plus reserve: 100.\n"
        text = text.replace(
            "Independent walk found the remaining product gap recorded below.",
            "NOT RUN — min-free-bytes-reserve",
        )
        report.write_text(text)
        self.opened = {f"{fixture.fixture.SOURCE}#OP-0{i}" for i in (1, 2)}
        self.write_ledger(1, self.opened)
        fixture.commit()
        self.artifact_commit = fixtures.git(self.root, "rev-parse", "HEAD")
        self.proof = self.root / "capacity.json"
        self.terminal = self.root / "terminal.txt"
        self.terminal.write_text("old immutable GLOBAL_GATE terminal\n")
        proof = {
            "old_verification": self.verify,
            "old_verification_sha256": self.sha(report),
            "old_required_bytes": 100,
            "free_bytes": 200,
            "original_refused_estimate_bytes": 60,
            "minimum_reserve_bytes": 40,
            "operator_native_item": "msg_0123-abcd",
            "operator_at": "2026-01-01T12:00:00Z",
            "operator_quote": "resume",
        }
        self.proof.write_text(json.dumps(proof))
        self.act_path = self.root / ACT.partition("#")[0]
        self.act_path.write_text(
            "# Operator act\n\n## RESUME-01\n\n"
            "**Status:** approved\n**Kind:** resource-global-gate-resumption-v1\n"
            f"**Guide:** `{self.guide}`\n**Blocked verification:** `{self.verify}`\n"
            f"**Blocked verification commit:** {self.artifact_commit}\n"
            f"**Blocked verification SHA256:** {self.sha(report)}\n"
            f"**Latest implementation:** `{self.impl}`\n"
            f"**Latest implementation commit:** {self.artifact_commit}\n"
            f"**Latest implementation SHA256:** {self.sha(self.root / self.impl)}\n"
            "**Failed global checks:** `holistic audit`\n"
            "**Resource refusal:** min-free-bytes-reserve\n"
            f"**Capacity proof:** `{self.proof}`\n**Capacity proof SHA256:** {self.sha(self.proof)}\n"
            f"**Terminal evidence:** `{self.terminal}`\n**Terminal evidence SHA256:** {self.sha(self.terminal)}\n"
            "**Required free bytes:** 100\n**Observed free bytes:** 200\n"
            "**Operator message:** msg_0123-abcd — 2026-01-01T12:00:00Z — resume\n"
            f"**Scope:** {resource_resumption.SCOPE}\n**Round bound:** 50\n"
        )
        fixture.commit()
        self.historical = self.ledger.read_bytes()

    def sha(self, path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def write_ledger(self, iteration, opened):
        refs = ", ".join(f"`{ref}`" for ref in sorted(self.opened))
        rows = [
            f"| 0 | 3 | intake | `{round_close.open_set_digest(self.opened)}` · 2 | none | none | {refs} | `{self.guide}` | 3 | baseline | none | none |"
        ]
        rows.append(
            f"| 1 | 4 | verify-blocked | `{round_close.open_set_digest(self.opened)}` · 2 | none | none | {refs} | `{self.guide}` | 1 | blocked | none | none |"
        )
        if iteration == 2:
            rows.append(
                f"| 2 | 5 | verify-complete | `{round_close.open_set_digest(opened)}` · {len(opened)} | {refs} | none | none | `{self.guide}` | 1 | verified | none | none |"
            )
        self.ledger.write_text(
            "**Cycle plan:** `none — standalone goal`\n\n"
            + fixtures.LEDGER.replace(
                "\n## A prose section",
                "\n" + "\n".join(rows) + "\n\n## A prose section",
            )
        )

    def resume(self, *, explicit=True, verify=None):
        with patch.object(round_close, "validate_record_bytes", return_value=[]):
            return round_close.resume_machine(
                root=self.root,
                guide=self.guide,
                verification=verify or self.verify,
                ledger=self.ledger,
                resource_resumption=ACT if explicit else None,
            )

    def test_public_resume_and_pricing_retain_cost_observation_and_unknowns(self):
        machine, state = self.resume()
        self.assertEqual(
            (state["spent_rounds"], state["next_attempt"], state["ledger_iteration"]),
            (4, 5, 1),
        )
        self.assertEqual(state["verified"], [])
        self.assertEqual(len(state["repair_selection"]), 2)
        self.assertEqual(machine.cumulative_outcomes, {})
        self.assertEqual(self.ledger.read_bytes(), self.historical)
        with patch.object(round_close, "validate_record_bytes", return_value=[]):
            priced = round_evidence.repair_preflight(
                self.root.resolve(),
                self.guide,
                self.verify,
                self.ledger,
                None,
                ["IMPL-1", "IMPL-2"],
                resource_resumption=ACT,
            )
        self.assertTrue(priced["launch_admitted"])
        self.assertEqual(priced["inputs"]["resource_resumption"], ACT)
        self.assertEqual(priced["state"]["spent_rounds"], 4)
        with self.assertRaisesRegex(
            round_close.RoundCloseError, "global checks incomplete"
        ):
            self.resume(explicit=False)

    def test_two_blocked_rounds_resumed_by_acts_each_count_once(self):
        from tests.test_report_readiness_resumption import ReadinessReplayTests

        fixture = ReadinessReplayTests(
            "test_committed_readiness_act_recovers_tail_without_fabricating_o2"
        )
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        machine, state = fixture.resume()
        self.assertEqual(2, state["spent_rounds"])
        self.assertEqual(1, state["ledger_observed_spent_rounds"])
        self.assertEqual(1, len(state["resource_resumptions"]))
        self.assertEqual(1, len(state["report_readiness_resumptions"]))
        self.assertEqual({}, machine.cumulative_outcomes)

    def test_scoped_outcome_replays_its_declared_scope_evidence_table(self):
        from tests.test_round_close_outcome_resume import OutcomeResumeFixture

        class TableFixture(OutcomeResumeFixture):
            def __init__(self, root, defect=None):
                self.defect = defect
                super().__init__(root, scoped="not read", with_closing=False)

            def write(self, path, text):
                if path == self.verification and hasattr(self, "base"):
                    text = text.replace(
                        "## Global checks",
                        f"## Verification moment\n- **Commit:** `{self.base}` — measured tree\n\n"
                        "## Global checks",
                    )
                super().write(path, text)

            def scoped_outcome_text(self, *, achieved):
                text = super().scoped_outcome_text(achieved=achieved)
                text = text.replace(
                    f"- **Scoped card evidence:** `{self.sources[0]}#OP-01` → "
                    f"`{self.guide}#IMPL-1` verified; Files: `src/product.py`; "
                    "New files: none",
                    "- **Scoped card evidence:** all one exact covering card is explicitly "
                    "verified in the current report; the complete declared scopes are "
                    "recorded below.",
                )
                if self.defect == "missing":
                    return text
                finding = f"{self.sources[0]}#OP-01"
                card = f"{self.guide}#IMPL-1"
                outcome = "verified"
                files = "`src/product.py`"
                if self.defect == "ref":
                    finding = f"{self.sources[0]}#OP-02"
                elif self.defect == "card":
                    card = f"{self.guide}#IMPL-2"
                elif self.defect == "outcome":
                    outcome = "not checked"
                elif self.defect == "scope":
                    files = "`src/other.py`"
                row = (
                    f"| `{finding}` | `{card}` | `{self.verification}#IMPL-1`: "
                    f"explicit `{outcome}` at `{self.base}` | "
                    f"{files} | none |"
                )
                rows = row + (f"\n{row}" if self.defect == "duplicate" else "")
                table = (
                    "\n### Declared scope evidence\n\n"
                    "| Finding | Covering card | Current verification | Files | New files |\n"
                    "|---|---|---|---|---|\n"
                    f"{rows}\n"
                )
                return text.replace("\n## Measurements", f"{table}\n## Measurements", 1)

        def make_fixture(defect=None):
            temporary = tempfile.TemporaryDirectory()
            self.addCleanup(temporary.cleanup)
            return TableFixture(Path(temporary.name), defect=defect)

        valid = make_fixture()
        machine, result = round_close.resume_machine(
            root=valid.root,
            guide=valid.guide,
            verification=valid.verification,
            ledger=valid.ledger,
            outcomes=[valid.scoped_outcome],
            outcome_accounting=valid.accounting,
        )
        self.assertEqual(len(machine.scoped_outcomes), 1)
        self.assertEqual(result["replayed_outcomes"], [valid.scoped_outcome])

        for defect in ("missing", "ref", "card", "outcome", "scope", "duplicate"):
            with self.subTest(defect=defect):
                invalid = make_fixture(defect)
                with self.assertRaisesRegex(
                    round_close.RoundCloseError, "Declared scope evidence"
                ):
                    round_close.resume_machine(
                        root=invalid.root,
                        guide=invalid.guide,
                        verification=invalid.verification,
                        ledger=invalid.ledger,
                        outcomes=[invalid.scoped_outcome],
                        outcome_accounting=invalid.accounting,
                    )

    def test_a_missing_cost_for_a_round_without_an_act_is_not_waived(self):
        from tests.test_report_readiness_resumption import ReadinessReplayTests

        fixture = ReadinessReplayTests(
            "test_committed_readiness_act_recovers_tail_without_fabricating_o2"
        )
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        implementation = fixture.impl2.replace("1300", "1600")
        verification = fixture.verify2.replace("1400", "1700")
        source_text = (fixture.root / fixture.impl2).read_text()
        package = source_text.split(
            f"**Source:** `{fixture.guide}`, `{fixture.verify1}`\n", 1
        )[1].split("\n## Card results", 1)[0]
        cards = [f"IMPL-{number:02d}" for number in range(1, 65)]
        result_rows = "\n".join(
            f"| `{fixture.guide}#{card}` | implemented | synthetic fixture |"
            for card in cards
        )
        implementation_text = (
            f"# Implementation report\n**Delivery round:** 3 of 50\n"
            f"**Source:** `{fixture.guide}`, `{fixture.verify2}`\n{package}\n\n"
            "## Card results\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            f"{result_rows}\n\n**Global-gate resumption:** `{fixture.readiness_ref}`\n"
            "\n## Handoff\n- Source: `fixture`\n- Scope: "
            + ", ".join(f"`{fixture.guide}#{card}`" for card in cards)
            + "\n"
            "- State: `implemented`\n- Evidence: `fixture`\n- Next: `none`\n"
        )
        verification_text = (fixture.root / fixture.verify2).read_text()
        verification_text = (
            verification_text.replace(
                "**Delivery round:** 2 of 50", "**Delivery round:** 3 of 50"
            )
            .replace(
                f"**Source:** `{fixture.guide}`, `{fixture.impl2}`, `{fixture.verify1}`",
                f"**Source:** `{fixture.guide}`, `{implementation}`, `{fixture.verify2}`",
            )
            .replace(
                f"**Previous verification-chain head:** `{fixture.verify1}`",
                f"**Previous verification-chain head:** `{fixture.verify2}`",
            )
            .replace(
                "| holistic audit | NOT RUN | missing-wave-gate-status |",
                "| holistic audit | PASS | completed independent audit |",
            )
            .replace(
                "NOT RUN — missing-wave-gate-status.", "Completed independent audit."
            )
            .replace(
                "| not checked | global gate blocked admission |",
                "| partial | remaining target work |",
            )
            .replace(
                f"**Global-gate resumption:** `{fixture.resource_ref}`",
                f"**Global-gate resumption:** `{fixture.readiness_ref}`",
            )
        )
        implementation4 = implementation.replace("1600", "1800")
        verification4 = verification.replace("1700", "1900")
        implementation4_text = (
            implementation_text.replace(
                "**Delivery round:** 3 of 50", "**Delivery round:** 4 of 50"
            )
            .replace(
                f"**Source:** `{fixture.guide}`, `{fixture.verify2}`",
                f"**Source:** `{fixture.guide}`, `{verification}`",
            )
            .replace(f"**Global-gate resumption:** `{fixture.readiness_ref}`\n", "")
        )
        verification4_text = (
            verification_text.replace(
                "**Delivery round:** 3 of 50", "**Delivery round:** 4 of 50"
            )
            .replace(
                f"**Source:** `{fixture.guide}`, `{implementation}`, `{fixture.verify2}`",
                f"**Source:** `{fixture.guide}`, `{implementation4}`, `{verification}`",
            )
            .replace(
                f"**Previous verification-chain head:** `{fixture.verify2}`",
                f"**Previous verification-chain head:** `{verification}`",
            )
            .replace(f"**Global-gate resumption:** `{fixture.readiness_ref}`\n", "")
        )
        (fixture.root / implementation).write_text(implementation_text)
        (fixture.root / verification).write_text(verification_text)
        (fixture.root / implementation4).write_text(implementation4_text)
        (fixture.root / verification4).write_text(verification4_text)
        fixture.fixture.commit()
        with (
            patch.object(round_close, "validate_record_bytes", return_value=[]),
            self.assertRaisesRegex(
                round_close.RoundCloseError,
                r"linked completed attempts do not cover ledger baseline \+ 1 through current cost",
            ),
        ):
            round_close.resume_machine(
                root=fixture.root,
                guide=fixture.guide,
                verification=verification4,
                ledger=fixture.ledger,
            )

    def test_committed_new_reports_reconstruct_recovery_without_ephemeral_flag(self):
        implementation = self.impl.replace("1000", "1300")
        verification = self.verify.replace("1100", "1400")
        text = (self.root / self.impl).read_text().split("## Superseded report")[0]
        text = text.replace("4 of 50", "5 of 50").replace(
            f"`{self.guide}`, `none`", f"`{self.guide}`, `{self.verify}`"
        )
        text += f"\n**Global-gate resumption:** `{ACT}`\n"
        (self.root / implementation).write_text(text)
        self.assertEqual(resource_resumption.report_errors(text, self.root), [])
        self.fixture.commit()
        verify = (self.root / self.verify).read_text()
        verify = verify.replace("4 of 50", "5 of 50").replace(self.impl, implementation)
        verify = verify.replace("`none`", f"`{self.verify}`")
        verify = verify.replace(
            "| holistic audit | NOT RUN | min-free-bytes-reserve; allocation refused |",
            "| holistic audit | PASS | See `## Holistic audit`; completed independent walk |",
        )
        verify = verify.replace(
            "NOT RUN — min-free-bytes-reserve", "Completed independent full walk."
        )
        verify = verify.replace(
            "| not checked | incomplete audit |",
            "| verified | fresh complete reading |",
        ).replace(
            "| partial | independent remaining product gap |",
            "| verified | fresh complete reading |",
        )
        verify += f"\n**Global-gate resumption:** `{ACT}`\n"
        (self.root / verification).write_text(verify)
        self.assertEqual(resource_resumption.report_errors(verify, self.root), [])
        self.write_ledger(2, set())
        self.fixture.commit()
        _, state = self.resume(explicit=False, verify=verification)
        self.assertEqual(
            (state["spent_rounds"], len(state["verified"]), state["ledger_iteration"]),
            (5, 2, 2),
        )
        self.assertEqual(state["resource_resumptions"][0]["decision"], ACT)
        self.assertFalse(state["recovery_feedback_is_semantic_verification"])

    def test_act_shape_identity_capacity_and_uncommitted_changes_refuse(self):
        original = self.act_path.read_text()
        for before, after in (
            ("**Status:** approved", "**Status:** proposed"),
            ("**Scope:** " + resource_resumption.SCOPE, "**Scope:** new scope"),
            (
                "**Failed global checks:** `holistic audit`",
                "**Failed global checks:** `quality gates`",
            ),
            ("**Round bound:** 50", "**Round bound:** 51"),
            ("**Observed free bytes:** 200", "**Observed free bytes:** 99"),
            (self.sha(self.root / self.verify), "0" * 64),
            ("**Status:** approved", "**Status:** approved\n**Status:** approved"),
        ):
            self.act_path.write_text(original.replace(before, after))
            self.fixture.commit()
            with self.subTest(before=before), self.assertRaises(ValueError):
                self.resume()
        self.act_path.write_text(original)
        self.fixture.commit()
        with (
            patch.object(
                resource_resumption.shutil,
                "disk_usage",
                return_value=resource_resumption.shutil._ntuple_diskusage(1000, 999, 1),
            ),
            self.assertRaisesRegex(ValueError, "current free capacity"),
        ):
            self.resume()
        self.terminal.write_text("changed terminal")
        with self.assertRaisesRegex(ValueError, "Terminal evidence bytes differ"):
            self.resume()
        self.act_path.write_text(original + "\nlocal edit\n")
        with self.assertRaisesRegex(ValueError, "uncommitted changes"):
            self.resume()

    def test_report_must_carry_act_full_scope_and_exact_feedback(self):
        text = (self.root / self.impl).read_text().split("## Superseded report")[0]
        text = text.replace("4 of 50", "5 of 50").replace(
            f"`{self.guide}`, `none`", f"`{self.guide}`, `{self.verify}`"
        )
        self.assertTrue(resource_resumption.report_errors(text, self.root))
        text += f"\n**Global-gate resumption:** `{ACT}`\n"
        self.assertEqual(resource_resumption.report_errors(text, self.root), [])
        without_card = "\n".join(
            line
            for line in text.splitlines()
            if not line.startswith(f"| `{self.guide}#IMPL-2`")
        )
        self.assertTrue(resource_resumption.report_errors(without_card, self.root))
        self.assertTrue(
            resource_resumption.report_errors(
                text.replace(f"`{self.verify}`", "`none`"), self.root
            )
        )
