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


def machine() -> object:
    return CONTRACT.DeliveryPhaseMachine(
        pointers=CONTRACT.PhasePointers(
            root_sources=(SOURCE,),
            work_source=SOURCE,
            effect_source=SOURCE,
            current_guide=GUIDE,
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
                root_sources=(),
                work_source=SOURCE,
                effect_source=SOURCE,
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
                with self.assertRaisesRegex(
                    CONTRACT.EvidenceViolation, field.replace("_", " ")
                ):
                    subject.accept_verification(
                        verification(
                            report=VERIFY_2,
                            implementation_report=IMPL_2,
                            implementation_order=2,
                            previous=VERIFY_1,
                            outcomes={CARD_A: "not checked", CARD_B: "verified"},
                            checks=checks,
                        )
                    )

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
    def test_outcome_queue_measures_roots_before_narrowed_effects(self) -> None:
        second = "docs/audits/second.md"
        queue = CONTRACT.OutcomeQueue.from_roots((SOURCE, second))
        self.assertEqual(queue.begin_next(), SOURCE)
        batch = queue.finish_current(
            outcome_report="docs/audits/outcome-source-20260808-1210.md",
            emitted_effect_refs=(
                "docs/audits/outcome-source-20260808-1210.md#EFF-01",
                "docs/audits/outcome-source-20260808-1210.md#EFF-02",
            ),
        )
        self.assertIsNotNone(batch)
        self.assertEqual(queue.begin_next(), second)
        queue.finish_current(
            outcome_report="docs/audits/outcome-second-20260808-1211.md",
            emitted_effect_refs=(),
        )
        self.assertEqual(
            queue.begin_next(), "docs/audits/outcome-source-20260808-1210.md"
        )
        queue.finish_current(
            outcome_report="docs/audits/outcome-effect-20260808-1212.md",
            emitted_effect_refs=(),
        )
        self.assertTrue(queue.empty, "an achieved effect must not re-enter the queue")

    def test_machine_enters_effect_plan_after_all_root_outcomes(self) -> None:
        subject = CONTRACT.DeliveryPhaseMachine(
            pointers=CONTRACT.PhasePointers(
                root_sources=(SOURCE, "docs/audits/second.md"),
                work_source=SOURCE,
                effect_source=SOURCE,
                current_guide=GUIDE,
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
        subject.enter_outcome()
        subject.begin_next_outcome()
        effect_report = "docs/audits/outcome-source-20260808-1210.md"
        subject.finish_outcome(
            outcome_report=effect_report,
            emitted_effect_refs=(f"{effect_report}#EFF-01",),
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.OUTCOME)
        subject.begin_next_outcome()
        subject.finish_outcome(
            outcome_report="docs/audits/outcome-second-20260808-1211.md",
            emitted_effect_refs=(),
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.EFFECT_PLAN)
        self.assertEqual(subject.pointers.work_source, effect_report)
        self.assertEqual(subject.pointers.effect_source, effect_report)

    def test_every_terminal_gate_is_blocked_and_cannot_become_success(self) -> None:
        for reason in CONTRACT.StopReason:
            with self.subTest(reason=reason):
                subject = machine()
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
                subject.enter_outcome()
                subject.stop(reason)
                self.assertEqual(subject.phase, CONTRACT.Phase.BLOCKED)
                with self.assertRaisesRegex(
                    CONTRACT.TransitionViolation, "never success"
                ):
                    subject.declare_success()

    def test_success_requires_clean_chain_and_drained_outcome_queue(self) -> None:
        subject = machine()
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
        subject.enter_outcome()
        with self.assertRaises(CONTRACT.TransitionViolation):
            subject.declare_success()
        subject.begin_next_outcome()
        subject.finish_outcome(
            outcome_report="docs/audits/outcome-source-20260808-1210.md",
            emitted_effect_refs=(),
        )
        subject.declare_success()
        self.assertEqual(subject.phase, CONTRACT.Phase.SUCCESS)


if __name__ == "__main__":
    unittest.main()
