from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = ROOT / "references" / "review-cycle-phase-contract.py"
SPEC = importlib.util.spec_from_file_location(
    "review_cycle_phase_contract", CONTRACT_PATH
)
if SPEC is None or SPEC.loader is None:  # pragma: no cover - import machinery failure
    raise RuntimeError(f"cannot load {CONTRACT_PATH}")
CONTRACT = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = CONTRACT
SPEC.loader.exec_module(CONTRACT)


SOURCE = "docs/audits/source.md"
SOURCE_OP_01 = f"{SOURCE}#OP-01"
SECOND_SOURCE = "docs/audits/second.md"
SECOND_SOURCE_OP_01 = f"{SECOND_SOURCE}#OP-01"
ENTRY_PROJECTION = "docs/audits/merged.md"
GUIDE = "docs/impl-guides/guide.md"
CARD_A = f"{GUIDE}#IMPL-01"
CARD_B = f"{GUIDE}#IMPL-02"
CARDS = frozenset({CARD_A, CARD_B})
IMPL_1 = "docs/impl-guides/guide-impl-report-20260808-1200.md"
VERIFY_1 = "docs/impl-guides/guide-verify-report-20260808-1201.md"
IMPL_2 = "docs/impl-guides/guide-impl-report-20260808-1202.md"
VERIFY_2 = "docs/impl-guides/guide-verify-report-20260808-1203.md"
CHECKS = CONTRACT.GlobalChecks(True, True, True)
REFERENCE = ROOT / "references" / "prototype-delivery-phase-machine.md"
MANDATORY_PHASE_FIELDS = (
    "entry_projection",
    "root_sources",
    "work_source",
    "effect_source",
    "outcome_pending",
    "effect_queue",
    "current_effect_source",
    "closure_guide",
    "current_guide",
    "latest_impl_report",
    "verification_chain_head",
    "repair_cards",
    "invocation_interface_cards",
    "target_open_refs",
    "O(n)",
    "left(n)",
    "entered(n)",
    "target_subset",
    "entering_ref_accounting",
    "delivery_round",
)


def machine() -> object:
    return CONTRACT.DeliveryPhaseMachine(
        pointers=CONTRACT.PhasePointers(
            entry_projection=None,
            root_sources=(SOURCE,),
            work_source=SOURCE,
            effect_source=None,
            closure_guide=GUIDE,
            current_guide=GUIDE,
            outcome_pending=(SOURCE,),
            invocation_interface_cards=CARDS,
            target_open_refs=frozenset({SOURCE_OP_01}),
            global_open_set=frozenset({SOURCE_OP_01}),
            target_subset=frozenset({SOURCE_OP_01}),
        ),
        target_cards=CARDS,
        target_findings=frozenset({SOURCE_OP_01}),
    )


def implementation(
    report: str, order: int, cards: frozenset[str], feedback: str | None = None
) -> object:
    return CONTRACT.ImplementationEvidence(
        report=report,
        guide=GUIDE,
        order=order,
        attempted_cards=cards,
        feedback_verification=feedback,
    )


def verification(
    *,
    report: str,
    implementation_report: str,
    implementation_order: int,
    previous: str | None,
    outcomes: dict[str, str],
    target_ivs: dict[str, frozenset[str]] | None = None,
    checks: object = CHECKS,
) -> object:
    return CONTRACT.VerificationEvidence(
        report=report,
        guide=GUIDE,
        implementation_report=implementation_report,
        implementation_order=implementation_order,
        previous_verification_report=previous,
        outcomes=outcomes,
        target_open_ivs=target_ivs or {},
        global_checks=checks,
    )


def first_dirty_pass(subject: object) -> None:
    subject.accept_implementation(implementation(IMPL_1, 1, CARDS))
    subject.accept_verification(
        verification(
            report=VERIFY_1,
            implementation_report=IMPL_1,
            implementation_order=1,
            previous=None,
            outcomes={CARD_A: "verified", CARD_B: "partial"},
        )
    )


def record_target_closed(
    subject: object,
    *,
    iteration: int = 1,
    remaining_global: frozenset[str] = frozenset(),
    remaining_target: frozenset[str] = frozenset(),
) -> None:
    previous = subject.pointers.global_open_set
    subject.record_iteration(
        CONTRACT.IterationSnapshot.derive(
            iteration=iteration,
            previous_open=previous,
            current_open=remaining_global,
            target_subset=remaining_target,
        )
    )


def entering_accounting(*refs: str) -> tuple[object, ...]:
    return tuple(
        CONTRACT.EnteringRefAccounting(
            ref=ref,
            subject=f"effect subject {index}",
            prior_cycle_count=0,
            current_cycle_cost=1,
        )
        for index, ref in enumerate(refs, start=1)
    )


class CumulativeClosureTests(unittest.TestCase):
    def test_prior_verified_survives_later_not_checked_and_chain_reaches_outcome(
        self,
    ) -> None:
        subject = machine()
        first_dirty_pass(subject)

        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertEqual(subject.required_implementation_cards(), frozenset({CARD_B}))

        subject.accept_implementation(
            implementation(IMPL_2, 2, frozenset({CARD_B}), VERIFY_1)
        )
        subject.accept_verification(
            verification(
                report=VERIFY_2,
                implementation_report=IMPL_2,
                implementation_order=2,
                previous=VERIFY_1,
                outcomes={CARD_A: "not checked", CARD_B: "verified"},
            )
        )

        self.assertEqual(
            subject.cumulative_outcomes,
            {
                CARD_A: CONTRACT.CardOutcome.VERIFIED,
                CARD_B: CONTRACT.CardOutcome.VERIFIED,
            },
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_CLEAN)
        record_target_closed(subject)
        subject.enter_outcome()
        self.assertEqual(subject.phase, CONTRACT.Phase.OUTCOME)
        self.assertEqual(subject.pointers.latest_implementation_report, IMPL_2)
        self.assertEqual(subject.pointers.verification_chain_head, VERIFY_2)

    def test_repair_selection_is_dirty_outcomes_plus_changed_declared_scope(
        self,
    ) -> None:
        selected = CONTRACT.select_repair_cards(
            target_cards=CARDS,
            latest_measured_outcomes={CARD_A: "verified", CARD_B: "blocked"},
            changed_declared_scope=frozenset({CARD_A}),
        )
        self.assertEqual(selected, CARDS)

    def test_repair_selection_rejects_non_target_scope(self) -> None:
        outsider = "docs/impl-guides/other.md#IMPL-09"
        with self.assertRaisesRegex(CONTRACT.ScopeViolation, "non-target"):
            CONTRACT.select_repair_cards(
                target_cards=CARDS,
                latest_measured_outcomes={CARD_B: "failed"},
                changed_declared_scope=frozenset({outsider}),
            )

    def test_attempt_cannot_broaden_the_exact_repair_selection(self) -> None:
        subject = machine()
        first_dirty_pass(subject)
        with self.assertRaisesRegex(CONTRACT.ScopeViolation, "must equal"):
            subject.accept_implementation(implementation(IMPL_2, 2, CARDS, VERIFY_1))


class ContractShapeTests(unittest.TestCase):
    def test_reference_dispatches_to_the_executable_oracle_and_global_checks(
        self,
    ) -> None:
        text = REFERENCE.read_text(encoding="utf-8")
        self.assertIn("`references/review-cycle-phase-contract.py`", text)
        for required in (
            "full regression suite",
            "quality-gate block",
            "holistic consistency audit",
            "Markdown artifacts and Git remain authoritative",
        ):
            with self.subTest(required=required):
                self.assertIn(required, text)

    def test_module_has_no_persistence_surface(self) -> None:
        source = CONTRACT_PATH.read_text(encoding="utf-8")
        for forbidden in (
            "write_text(",
            "write_bytes(",
            "json.dump(",
            "pickle.dump(",
            "sqlite3",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, source)

    def test_every_phase_printout_carries_all_pointers_sets_and_costs(self) -> None:
        text = REFERENCE.read_text(encoding="utf-8")
        start = text.index("## Mandatory phase printout")
        end = text.index("## Conformance phases", start)
        printout = text[start:end]
        collapsed = " ".join(printout.split())

        for field in MANDATORY_PHASE_FIELDS:
            with self.subTest(field=field):
                self.assertIn(f"{field}:", printout)
        self.assertIn("After the guide", collapsed)
        self.assertIn("every implementation and verification pass", collapsed)
        self.assertIn("each outcome measurement", collapsed)
        self.assertIn("every terminal transition", collapsed)
        self.assertIn("Legacy refs remain visible", collapsed)
        self.assertIn("never become target cards", collapsed)

    def test_interface_gate_keeps_target_signatures_inactive_until_verified(
        self,
    ) -> None:
        text = REFERENCE.read_text(encoding="utf-8")
        start = text.index("## Invocation-interface gate")
        end = text.index("## Blocked ledger", start)
        gate = " ".join(text[start:end].split())

        for active_bootstrap in (
            "Verification feedback: {exact verify report}",
            "/start-impl {guide} {repair IDs}",
            "Implementation report under test: {exact impl report}",
            "/impl-verify {guide}",
        ):
            with self.subTest(active_bootstrap=active_bootstrap):
                self.assertIn(active_bootstrap, gate)
        for gated_target in (
            "/start-impl {guide} {repair IDs} {exact verify report}",
            "/impl-verify {guide} {exact impl report}",
        ):
            with self.subTest(gated_target=gated_target):
                self.assertIn(gated_target, gate)
        self.assertIn("become active only when that gate is proven", gate)
        self.assertIn(
            "passing tests without independent card verification do not open it", gate
        )

    def test_all_verification_routes_require_exact_newer_implementation_evidence(
        self,
    ) -> None:
        self.assertFalse(
            CONTRACT.invocation_interface_gate_open(
                interface_cards=CARDS,
                independently_verified_cards=frozenset({CARD_A}),
                phase_contract_tests_green=True,
            )
        )
        self.assertFalse(
            CONTRACT.invocation_interface_gate_open(
                interface_cards=CARDS,
                independently_verified_cards=CARDS,
                phase_contract_tests_green=False,
            )
        )
        gate_open = CONTRACT.invocation_interface_gate_open(
            interface_cards=CARDS,
            independently_verified_cards=CARDS,
            phase_contract_tests_green=True,
        )
        self.assertTrue(gate_open)
        for route in CONTRACT.VerificationRoute:
            with self.subTest(route=route, interface="bootstrap"):
                invocation = CONTRACT.plan_verification_invocation(
                    route=route,
                    guide=GUIDE,
                    implementation_report=IMPL_1,
                    implementation_order=1,
                    chain_head_implementation_order=0,
                    interface_gate_open=False,
                )
                self.assertEqual(
                    invocation.prelude,
                    f"Implementation report under test: {IMPL_1}",
                )
                self.assertEqual(invocation.command, f"/impl-verify {GUIDE}")
                self.assertNotIn(IMPL_1, invocation.command)
            with self.subTest(route=route, interface="gated"):
                invocation = CONTRACT.plan_verification_invocation(
                    route=route,
                    guide=GUIDE,
                    implementation_report=IMPL_1,
                    implementation_order=1,
                    chain_head_implementation_order=0,
                    interface_gate_open=gate_open,
                )
                self.assertEqual(invocation.command, f"/impl-verify {GUIDE} {IMPL_1}")
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "implementation report"
        ):
            CONTRACT.plan_verification_invocation(
                route=CONTRACT.VerificationRoute.PARTIAL_REPAIR,
                guide=GUIDE,
                implementation_report="",
                implementation_order=1,
                chain_head_implementation_order=0,
                interface_gate_open=False,
            )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "newer"):
            CONTRACT.plan_verification_invocation(
                route=CONTRACT.VerificationRoute.PARTIAL_REPAIR,
                guide=GUIDE,
                implementation_report=IMPL_1,
                implementation_order=2,
                chain_head_implementation_order=2,
                interface_gate_open=True,
            )

    def test_implementation_phase_matrix_covers_initial_and_both_repair_forms(
        self,
    ) -> None:
        initial = CONTRACT.plan_implementation_invocation(
            route=CONTRACT.ImplementationRoute.INITIAL,
            guide=GUIDE,
            interface_gate_open=False,
        )
        self.assertIsNone(initial.prelude)
        self.assertEqual(initial.command, f"/start-impl {GUIDE}")

        bootstrap = CONTRACT.plan_implementation_invocation(
            route=CONTRACT.ImplementationRoute.REPAIR,
            guide=GUIDE,
            repair_cards=frozenset({CARD_B}),
            verification_feedback=VERIFY_1,
            interface_gate_open=False,
        )
        self.assertEqual(bootstrap.prelude, f"Verification feedback: {VERIFY_1}")
        self.assertEqual(bootstrap.command, f"/start-impl {GUIDE} IMPL-02")
        self.assertNotIn(VERIFY_1, bootstrap.command)

        gated = CONTRACT.plan_implementation_invocation(
            route=CONTRACT.ImplementationRoute.REPAIR,
            guide=GUIDE,
            repair_cards=frozenset({CARD_B}),
            verification_feedback=VERIFY_1,
            interface_gate_open=True,
        )
        self.assertEqual(gated.command, f"/start-impl {GUIDE} IMPL-02 {VERIFY_1}")
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "repair cards"):
            CONTRACT.plan_implementation_invocation(
                route=CONTRACT.ImplementationRoute.INITIAL,
                guide=GUIDE,
                repair_cards=frozenset({CARD_B}),
                interface_gate_open=False,
            )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "requires exact"):
            CONTRACT.plan_implementation_invocation(
                route=CONTRACT.ImplementationRoute.REPAIR,
                guide=GUIDE,
                repair_cards=frozenset({CARD_B}),
                interface_gate_open=False,
            )

    def test_phase_pointer_snapshot_is_exact_and_effect_source_starts_empty(
        self,
    ) -> None:
        subject = machine()
        self.assertIsNone(subject.pointers.effect_source)
        rendered = subject.pointers.render()
        for field in MANDATORY_PHASE_FIELDS:
            with self.subTest(field=field):
                self.assertIn(f"{field}:", rendered)
        self.assertIn("effect_source: none", rendered)
        self.assertIn(f"root_sources: [{SOURCE}]", rendered)
        self.assertIn(f"outcome_pending: [{SOURCE}]", rendered)
        self.assertIn(f"target_open_refs: [{SOURCE_OP_01}]", rendered)

        bad = CONTRACT.PhasePointers(
            entry_projection=None,
            root_sources=(SOURCE,),
            work_source=SOURCE,
            effect_source=SOURCE,
            closure_guide=GUIDE,
            current_guide=GUIDE,
            outcome_pending=(SOURCE,),
            target_open_refs=frozenset({SOURCE_OP_01}),
            global_open_set=frozenset({SOURCE_OP_01}),
            target_subset=frozenset({SOURCE_OP_01}),
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "before an EFF"):
            CONTRACT.DeliveryPhaseMachine(
                pointers=bad,
                target_cards=CARDS,
                target_findings=frozenset({SOURCE_OP_01}),
            )

    def test_path_and_identity_mutations_fail_closed(self) -> None:
        cases = (
            ("/tmp/guide.md", "repository-relative"),
            ("docs/impl-guides/*.md", "discovery syntax"),
            ("docs/impl-guides/not-an-impl.md", "-impl-report-"),
        )
        for report, message in cases:
            with (
                self.subTest(report=report),
                self.assertRaisesRegex(CONTRACT.EvidenceViolation, message),
            ):
                implementation(report, 1, CARDS)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "exact Markdown identity"
        ):
            CONTRACT.select_repair_cards(
                target_cards=frozenset({"docs/impl-guides/guide.md#IMPL-any"}),
                latest_measured_outcomes={},
            )

    def test_invalid_outcome_and_empty_evidence_fail_closed(self) -> None:
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "invalid verification"):
            CONTRACT.select_repair_cards(
                target_cards=CARDS,
                latest_measured_outcomes={CARD_A: "implemented"},
            )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "positive"):
            implementation(IMPL_1, 0, CARDS)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "attempted cards"):
            implementation(IMPL_1, 1, frozenset())
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "root_sources"):
            CONTRACT.PhasePointers(
                entry_projection=None,
                root_sources=(),
                work_source=SOURCE,
                effect_source=None,
                closure_guide=GUIDE,
                current_guide=GUIDE,
            )

    def test_effect_refs_must_belong_to_the_outcome_report(self) -> None:
        queue = CONTRACT.OutcomeQueue.from_roots((SOURCE,))
        queue.begin_next()
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "exact outcome report"):
            queue.finish_current(
                outcome_report="docs/audits/outcome-a.md",
                emitted_effect_refs=("docs/audits/outcome-b.md#EFF-01",),
            )


class EvidenceAndTransitionTests(unittest.TestCase):
    def test_verification_without_an_implementation_report_is_rejected(self) -> None:
        subject = machine()
        with self.assertRaisesRegex(CONTRACT.TransitionViolation, "requires a new"):
            subject.accept_verification(
                verification(
                    report=VERIFY_1,
                    implementation_report=IMPL_1,
                    implementation_order=1,
                    previous=None,
                    outcomes={CARD_A: "verified", CARD_B: "verified"},
                )
            )

    def test_verification_bound_to_stale_implementation_is_rejected(self) -> None:
        subject = machine()
        first_dirty_pass(subject)
        subject.accept_implementation(
            implementation(IMPL_2, 2, frozenset({CARD_B}), VERIFY_1)
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "exact latest"):
            subject.accept_verification(
                verification(
                    report=VERIFY_2,
                    implementation_report=IMPL_1,
                    implementation_order=1,
                    previous=VERIFY_1,
                    outcomes={CARD_A: "not checked", CARD_B: "verified"},
                )
            )

    def test_repeated_verification_without_new_implementation_is_rejected(self) -> None:
        subject = machine()
        first_dirty_pass(subject)
        with self.assertRaisesRegex(CONTRACT.TransitionViolation, "requires a new"):
            subject.accept_verification(
                verification(
                    report=VERIFY_2,
                    implementation_report=IMPL_1,
                    implementation_order=1,
                    previous=VERIFY_1,
                    outcomes={CARD_A: "not checked", CARD_B: "partial"},
                )
            )

    def test_verify_dirty_cannot_enter_outcome(self) -> None:
        subject = machine()
        first_dirty_pass(subject)
        with self.assertRaisesRegex(CONTRACT.TransitionViolation, "cumulative clean"):
            subject.enter_outcome()

    def test_open_target_iv_blocks_outcome_even_when_cards_are_verified(self) -> None:
        subject = machine()
        subject.accept_implementation(implementation(IMPL_1, 1, CARDS))
        subject.accept_verification(
            verification(
                report=VERIFY_1,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "verified"},
                target_ivs={
                    "docs/impl-guides/prior-verify-report-20260808-1159.md#IV-01": frozenset(
                        {CARD_A}
                    )
                },
            )
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        with self.assertRaises(CONTRACT.TransitionViolation):
            subject.enter_outcome()

    def test_every_global_check_is_mandatory_on_selective_verification(self) -> None:
        for field in ("full_regression", "quality_gates", "holistic_audit"):
            with self.subTest(field=field):
                subject = machine()
                first_dirty_pass(subject)
                subject.accept_implementation(
                    implementation(IMPL_2, 2, frozenset({CARD_B}), VERIFY_1)
                )
                values = {
                    "full_regression": True,
                    "quality_gates": True,
                    "holistic_audit": True,
                }
                values[field] = False
                checks = CONTRACT.GlobalChecks(**values)
                handover = subject.accept_verification(
                    verification(
                        report=VERIFY_2,
                        implementation_report=IMPL_2,
                        implementation_order=2,
                        previous=VERIFY_1,
                        outcomes={CARD_A: "not checked", CARD_B: "verified"},
                        checks=checks,
                    )
                )
                self.assertIsNotNone(handover)
                assert handover is not None
                self.assertEqual(subject.phase, CONTRACT.Phase.BLOCKED)
                self.assertEqual(handover.stop_reason, CONTRACT.StopReason.GLOBAL_GATE)
                self.assertEqual(
                    handover.failed_global_checks, (field.replace("_", " "),)
                )
                rendered = handover.render()
                self.assertIn("state: BLOCKED", rendered)
                self.assertIn(
                    f"failed_global_checks: {field.replace('_', ' ')}", rendered
                )
                for pointer in MANDATORY_PHASE_FIELDS:
                    self.assertIn(f"{pointer}:", rendered)

    def test_scope_changed_card_is_measured_while_unselected_cards_abstain(
        self,
    ) -> None:
        subject = machine()
        first_dirty_pass(subject)
        subject.accept_implementation(
            implementation(IMPL_2, 2, CARDS, VERIFY_1),
            changed_declared_scope=frozenset({CARD_A}),
        )
        subject.accept_verification(
            verification(
                report=VERIFY_2,
                implementation_report=IMPL_2,
                implementation_order=2,
                previous=VERIFY_1,
                outcomes={CARD_A: "verified", CARD_B: "verified"},
            )
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_CLEAN)


class OpenSetAndLineageTests(unittest.TestCase):
    def test_target_iv_is_derived_while_unrelated_open_work_stays_legacy(self) -> None:
        target_iv = "docs/impl-guides/verify-report-20260808-1200.md#IV-01"
        legacy = "docs/audits/legacy.md#CR-09"
        classification = CONTRACT.classify_open_lineage(
            open_refs=frozenset({SOURCE_OP_01, target_iv, legacy}),
            target_sources=frozenset({SOURCE_OP_01}),
            card_sources={CARD_A: frozenset({SOURCE_OP_01})},
            iv_cards={target_iv: frozenset({CARD_A})},
        )
        self.assertEqual(
            classification.target_open, frozenset({SOURCE_OP_01, target_iv})
        )
        self.assertEqual(classification.target_cards, frozenset({CARD_A}))
        self.assertEqual(classification.legacy_open, frozenset({legacy}))

    def test_iteration_snapshot_reports_exact_sets(self) -> None:
        closed = "docs/audits/source.md#OP-00"
        entered = "docs/impl-guides/verify-report-20260808-1200.md#IV-01"
        snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=frozenset({closed, SOURCE_OP_01}),
            current_open=frozenset({SOURCE_OP_01, entered}),
            target_subset=frozenset({SOURCE_OP_01, entered}),
        )
        self.assertEqual(snapshot.left, frozenset({closed}))
        self.assertEqual(snapshot.entered, frozenset({entered}))
        self.assertEqual(
            snapshot.render(),
            "O(2)={docs/audits/source.md#OP-01, "
            "docs/impl-guides/verify-report-20260808-1200.md#IV-01}; "
            "left(2)={docs/audits/source.md#OP-00}; "
            "entered(2)={docs/impl-guides/verify-report-20260808-1200.md#IV-01}; "
            "target={docs/audits/source.md#OP-01, "
            "docs/impl-guides/verify-report-20260808-1200.md#IV-01}",
        )

    def test_newly_entered_legacy_ref_fires_scope_gate(self) -> None:
        legacy = "docs/audits/legacy.md#CR-09"
        snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=1,
            previous_open=frozenset({SOURCE_OP_01}),
            current_open=frozenset({SOURCE_OP_01, legacy}),
            target_subset=frozenset({SOURCE_OP_01}),
        )
        with self.assertRaisesRegex(CONTRACT.ScopeViolation, "outside target lineage"):
            snapshot.reject_entered_legacy(frozenset({legacy}))


class OutcomeAndTerminalTests(unittest.TestCase):
    def combined_machine(self) -> object:
        target_refs = frozenset({SOURCE_OP_01, SECOND_SOURCE_OP_01})
        return CONTRACT.DeliveryPhaseMachine(
            pointers=CONTRACT.PhasePointers(
                entry_projection=ENTRY_PROJECTION,
                root_sources=(SOURCE, SECOND_SOURCE),
                work_source=ENTRY_PROJECTION,
                effect_source=None,
                closure_guide=GUIDE,
                current_guide=GUIDE,
                outcome_pending=(SOURCE, SECOND_SOURCE),
                invocation_interface_cards=CARDS,
                target_open_refs=target_refs,
                global_open_set=target_refs,
                target_subset=target_refs,
            ),
            target_cards=CARDS,
            target_findings=target_refs,
        )

    def make_clean(self, subject: object) -> None:
        subject.accept_implementation(implementation(IMPL_1, 1, CARDS))
        subject.accept_verification(
            verification(
                report=VERIFY_1,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "verified"},
            )
        )
        record_target_closed(subject)
        subject.enter_outcome()

    def test_two_original_sources_share_one_clean_head_before_effect_work(
        self,
    ) -> None:
        subject = self.combined_machine()
        self.assertEqual(subject.outcomes.root_pending, [SOURCE, SECOND_SOURCE])
        self.assertIsNone(subject.pointers.effect_source)
        self.make_clean(subject)

        self.assertEqual(subject.begin_next_outcome(VERIFY_1), SOURCE)
        first_outcome = "docs/audits/outcome-source-20260808-1210.md"
        first_effect = f"{first_outcome}#EFF-01"
        subject.finish_outcome(
            outcome_report=first_outcome,
            emitted_effect_refs=(first_effect,),
            entering_ref_accounting=entering_accounting(first_effect),
        )
        self.assertEqual(subject.pointers.verification_chain_head, VERIFY_1)
        self.assertEqual(subject.begin_next_outcome(VERIFY_1), SECOND_SOURCE)
        subject.finish_outcome(
            outcome_report="docs/audits/outcome-second-20260808-1211.md",
            emitted_effect_refs=(),
        )

        self.assertEqual(subject.pointers.verification_chain_head, VERIFY_1)
        self.assertEqual(subject.phase, CONTRACT.Phase.EFFECT_PLAN)
        self.assertEqual(subject.pointers.work_source, first_outcome)
        self.assertEqual(subject.pointers.effect_source, first_outcome)
        self.assertEqual(subject.pointers.current_effect_source, first_outcome)

    def test_outcome_rejects_missing_wrong_or_stale_closing_head(self) -> None:
        subject = machine()
        self.make_clean(subject)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "exact Markdown path"):
            subject.begin_next_outcome("")
        wrong = "docs/impl-guides/wrong-verify-report-20260808-1204.md"
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "exact current"):
            subject.begin_next_outcome(wrong)
        self.assertEqual(subject.begin_next_outcome(VERIFY_1), SOURCE)

    def test_effect_branch_head_replaces_in_place_a_then_a2_before_b(self) -> None:
        queue = CONTRACT.OutcomeQueue.from_roots((SOURCE, SECOND_SOURCE))
        outcome_a = "docs/audits/outcome-a.md"
        outcome_b = "docs/audits/outcome-b.md"
        outcome_a2 = "docs/audits/outcome-a2.md"
        self.assertEqual(queue.begin_next(), SOURCE)
        queue.finish_current(
            outcome_report=outcome_a,
            emitted_effect_refs=(f"{outcome_a}#EFF-01",),
        )
        self.assertEqual(queue.begin_next(), SECOND_SOURCE)
        queue.finish_current(
            outcome_report=outcome_b,
            emitted_effect_refs=(f"{outcome_b}#EFF-01",),
        )
        self.assertEqual(
            [
                (batch.branch_origin, batch.source_report)
                for batch in queue.effect_pending
            ],
            [(SOURCE, outcome_a), (SECOND_SOURCE, outcome_b)],
        )

        self.assertEqual(queue.begin_next(), outcome_a)
        queue.finish_current(
            outcome_report=outcome_a2,
            emitted_effect_refs=(f"{outcome_a2}#EFF-01",),
        )
        self.assertEqual(
            [
                (batch.branch_origin, batch.source_report)
                for batch in queue.effect_pending
            ],
            [(SOURCE, outcome_a2), (SECOND_SOURCE, outcome_b)],
        )
        self.assertEqual(queue.begin_next(), outcome_a2)
        queue.finish_current(
            outcome_report="docs/audits/achieved-a.md", emitted_effect_refs=()
        )
        self.assertEqual(queue.begin_next(), outcome_b)
        queue.finish_current(
            outcome_report="docs/audits/achieved-b.md", emitted_effect_refs=()
        )
        self.assertTrue(queue.empty, "achieved branches emit and re-enter nothing")

    def test_delivery_machine_drains_a_a2_then_b_before_success(self) -> None:
        subject = self.combined_machine()
        self.make_clean(subject)
        outcome_a = "docs/audits/outcome-a.md"
        outcome_b = "docs/audits/outcome-b.md"
        effect_a = f"{outcome_a}#EFF-01"
        effect_b = f"{outcome_b}#EFF-01"
        subject.begin_next_outcome(VERIFY_1)
        subject.finish_outcome(
            outcome_report=outcome_a,
            emitted_effect_refs=(effect_a,),
            entering_ref_accounting=entering_accounting(effect_a),
        )
        subject.begin_next_outcome(VERIFY_1)
        subject.finish_outcome(
            outcome_report=outcome_b,
            emitted_effect_refs=(effect_b,),
            entering_ref_accounting=entering_accounting(effect_b),
        )

        subject.accept_effect_guide(
            guide=GUIDE,
            target_cards=CARDS,
            invocation_interface_cards=CARDS,
        )
        subject.accept_implementation(implementation(IMPL_2, 2, CARDS))
        subject.accept_verification(
            verification(
                report=VERIFY_2,
                implementation_report=IMPL_2,
                implementation_order=2,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "verified"},
            )
        )
        record_target_closed(
            subject,
            iteration=2,
            remaining_global=frozenset({effect_b}),
            remaining_target=frozenset({effect_b}),
        )
        subject.enter_outcome()
        self.assertEqual(subject.begin_next_outcome(VERIFY_2), outcome_a)
        outcome_a2 = "docs/audits/outcome-a2.md"
        effect_a2 = f"{outcome_a2}#EFF-01"
        subject.finish_outcome(
            outcome_report=outcome_a2,
            emitted_effect_refs=(effect_a2,),
            entering_ref_accounting=entering_accounting(effect_a2),
        )

        impl_3 = "docs/impl-guides/guide-impl-report-20260808-1204.md"
        verify_3 = "docs/impl-guides/guide-verify-report-20260808-1205.md"
        subject.accept_effect_guide(
            guide=GUIDE,
            target_cards=CARDS,
            invocation_interface_cards=CARDS,
        )
        subject.accept_implementation(implementation(impl_3, 3, CARDS))
        subject.accept_verification(
            verification(
                report=verify_3,
                implementation_report=impl_3,
                implementation_order=3,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "verified"},
            )
        )
        record_target_closed(
            subject,
            iteration=3,
            remaining_global=frozenset({effect_b}),
            remaining_target=frozenset({effect_b}),
        )
        subject.enter_outcome()
        self.assertEqual(subject.begin_next_outcome(verify_3), outcome_a2)
        subject.finish_outcome(
            outcome_report="docs/audits/achieved-a2.md",
            emitted_effect_refs=(),
        )

        impl_4 = "docs/impl-guides/guide-impl-report-20260808-1206.md"
        verify_4 = "docs/impl-guides/guide-verify-report-20260808-1207.md"
        subject.accept_effect_guide(
            guide=GUIDE,
            target_cards=CARDS,
            invocation_interface_cards=CARDS,
        )
        subject.accept_implementation(implementation(impl_4, 4, CARDS))
        subject.accept_verification(
            verification(
                report=verify_4,
                implementation_report=impl_4,
                implementation_order=4,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "verified"},
            )
        )
        record_target_closed(subject, iteration=4)
        subject.enter_outcome()
        self.assertEqual(subject.begin_next_outcome(verify_4), outcome_b)
        subject.finish_outcome(
            outcome_report="docs/audits/achieved-b.md",
            emitted_effect_refs=(),
        )
        subject.declare_success()
        self.assertEqual(subject.phase, CONTRACT.Phase.SUCCESS)
        self.assertTrue(subject.outcomes.empty)
        self.assertEqual(subject.pointers.target_open_refs, frozenset())

    def test_effect_branch_lineage_cannot_adopt_a_sibling_effect(self) -> None:
        branch_a = "docs/audits/outcome-a.md#EFF-01"
        branch_b = "docs/audits/outcome-b.md#EFF-01"
        branch_a_card = "docs/impl-guides/effect-a.md#IMPL-01"
        branch_b_card = "docs/impl-guides/effect-b.md#IMPL-01"
        classification = CONTRACT.classify_open_lineage(
            open_refs=frozenset({branch_a, branch_b}),
            target_sources=frozenset({branch_a}),
            card_sources={
                branch_a_card: frozenset({branch_a}),
                branch_b_card: frozenset({branch_b}),
            },
            iv_cards={},
        )
        self.assertEqual(classification.target_open, frozenset({branch_a}))
        self.assertEqual(classification.target_cards, frozenset({branch_a_card}))
        self.assertEqual(classification.legacy_open, frozenset({branch_b}))

    def test_every_terminal_gate_is_blocked_and_cannot_become_success(self) -> None:
        for reason in CONTRACT.StopReason:
            with self.subTest(reason=reason):
                subject = machine()
                failed = (
                    ("quality gates",)
                    if reason is CONTRACT.StopReason.GLOBAL_GATE
                    else ()
                )
                handover = subject.stop(
                    reason,
                    triggering_evidence=f"test trigger: {reason}",
                    failed_global_checks=failed,
                    next_action="operator must start a new bounded run",
                )
                self.assertEqual(subject.phase, CONTRACT.Phase.BLOCKED)
                self.assertEqual(handover.snapshot, subject.pointers)
                with self.assertRaisesRegex(
                    CONTRACT.TransitionViolation, "never success"
                ):
                    subject.declare_success()

    def test_two_global_empty_left_rounds_block_automatically_with_handover(
        self,
    ) -> None:
        subject = machine()
        first = CONTRACT.IterationSnapshot.derive(
            iteration=1,
            previous_open=frozenset({SOURCE_OP_01}),
            current_open=frozenset({SOURCE_OP_01}),
            target_subset=frozenset({SOURCE_OP_01}),
        )
        second = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=first.open_set,
            current_open=frozenset({SOURCE_OP_01}),
            target_subset=frozenset({SOURCE_OP_01}),
        )
        self.assertIsNone(subject.record_iteration(first))
        handover = subject.record_iteration(second)
        self.assertIsNotNone(handover)
        assert handover is not None
        self.assertEqual(handover.stop_reason, CONTRACT.StopReason.STALL)
        rendered = handover.render()
        self.assertIn("state: BLOCKED", rendered)
        self.assertIn("global left(n) was empty for 2 consecutive", rendered)
        for pointer in MANDATORY_PHASE_FIELDS:
            self.assertIn(f"{pointer}:", rendered)

    def test_fifth_delivery_iteration_blocks_automatically(self) -> None:
        subject = machine()
        previous = frozenset({SOURCE_OP_01})
        handover = None
        for iteration in range(1, 6):
            entered = (
                f"docs/impl-guides/round-{iteration}-verify-report-20260808-12"
                f"{iteration:02d}.md#IV-01"
            )
            current = frozenset({entered})
            snapshot = CONTRACT.IterationSnapshot.derive(
                iteration=iteration,
                previous_open=previous,
                current_open=current,
                target_subset=current,
            )
            handover = subject.record_iteration(
                snapshot,
                entering_ref_accounting=(
                    CONTRACT.EnteringRefAccounting(
                        ref=entered,
                        subject="same delivery subject",
                        prior_cycle_count=iteration - 1,
                        current_cycle_cost=1,
                    ),
                ),
            )
            previous = current
            if iteration < 5:
                self.assertIsNone(handover)
        self.assertIsNotNone(handover)
        assert handover is not None
        self.assertEqual(handover.stop_reason, CONTRACT.StopReason.BOUND)
        self.assertEqual(handover.snapshot.delivery_round, 5)

    def test_success_ignores_global_legacy_but_requires_empty_target_and_queue(
        self,
    ) -> None:
        legacy = "docs/audits/legacy.md#CR-09"
        subject = CONTRACT.DeliveryPhaseMachine(
            pointers=CONTRACT.PhasePointers(
                entry_projection=None,
                root_sources=(SOURCE,),
                work_source=SOURCE,
                effect_source=None,
                closure_guide=GUIDE,
                current_guide=GUIDE,
                outcome_pending=(SOURCE,),
                invocation_interface_cards=CARDS,
                target_open_refs=frozenset({SOURCE_OP_01}),
                global_open_set=frozenset({SOURCE_OP_01, legacy}),
                target_subset=frozenset({SOURCE_OP_01}),
            ),
            target_cards=CARDS,
            target_findings=frozenset({SOURCE_OP_01}),
        )
        subject.accept_implementation(implementation(IMPL_1, 1, CARDS))
        subject.accept_verification(
            verification(
                report=VERIFY_1,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "verified"},
            )
        )
        with self.assertRaisesRegex(CONTRACT.TransitionViolation, "target-open"):
            subject.enter_outcome()
        record_target_closed(subject, remaining_global=frozenset({legacy}))
        subject.enter_outcome()
        with self.assertRaises(CONTRACT.TransitionViolation):
            subject.declare_success()
        subject.begin_next_outcome(VERIFY_1)
        subject.finish_outcome(
            outcome_report="docs/audits/outcome-source-20260808-1210.md",
            emitted_effect_refs=(),
        )
        subject.declare_success()
        self.assertEqual(subject.phase, CONTRACT.Phase.SUCCESS)
        self.assertEqual(subject.pointers.global_open_set, frozenset({legacy}))


if __name__ == "__main__":
    unittest.main()
