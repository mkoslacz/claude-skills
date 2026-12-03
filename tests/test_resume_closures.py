"""Resume closes a card its discharged sole Source settles and admits an unchanged one.

Two defects of the 16.6.0 cycle, measured on its own history (root 1 of
`docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md`):

- `#OP-02`: G-66 discharged OP-17 on its sole partial card IMPL-8, yet `resume`
  still read `phase=verify dirty` with IMPL-8 dirty, so the closing outcome was
  never legal. A `DischargedCardClosure` now leaves such a card out of the dirty
  set and the clean-phase test, keeping its `partial` outcome and spent rounds.
- `#OP-04`: after the repair round, five findings whose cards one verification
  measured `verified` and the next recorded `not checked` (no declared scope file
  changed) could be measured by no scoped outcome. `UnchangedScopeEvidence`, the
  replay's reading of that unchanged scope, now admits them.

This module imports `tools.round_close` and no other tool at module scope, and
loads the phase contract through `round_close`'s own loader: the wave plan keeps
it free of the tools the parallel workstream changes.
"""

from __future__ import annotations

import copy
import hashlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Callable
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from typing import Any
from unittest import mock

from tools import round_close as subject
from tools.refusal_route import next_step

CONTRACT = subject._phase_contract()

SOURCE = "docs/audits/source.md"
GUIDE = "docs/impl-guides/guide.md"
GOAL = "docs/impl-guides/guide-goal.md"
DECISION = "docs/audits/operator-decisions-20260101-1500.md"
OP_1, OP_2, OP_3 = (f"{SOURCE}#OP-0{number}" for number in (1, 2, 3))
CARD_A, CARD_B, CARD_C = (f"{GUIDE}#IMPL-{number}" for number in (1, 2, 3))
IMPL_1 = "docs/impl-guides/guide-impl-report-20260101-1100.md"
VERIFY_1 = "docs/impl-guides/guide-verify-report-20260101-1130.md"
IMPL_2 = "docs/impl-guides/guide-impl-report-20260101-1200.md"
VERIFY_2 = "docs/impl-guides/guide-verify-report-20260101-1230.md"
SCOPED = "docs/audits/outcome-review-source-20260101-1600.md"
CHECKS = CONTRACT.GlobalChecks(True, True, True)
COMMIT_1, COMMIT_2 = "1" * 40, "2" * 40
EFF_1 = f"{SCOPED}#EFF-01"
EFF_2 = f"{SCOPED}#EFF-02"
EFFECT_GUIDE = "docs/impl-guides/effect-guide.md"


# --- the phase contract, driven directly ---------------------------------------


def machine(cards: frozenset[str], findings: frozenset[str]) -> Any:
    return CONTRACT.DeliveryPhaseMachine(
        pointers=CONTRACT.PhasePointers(
            entry_projection=None,
            root_sources=(SOURCE,),
            work_source=SOURCE,
            effect_source=None,
            closure_guide=GUIDE,
            current_guide=GUIDE,
            outcome_pending=(SOURCE,),
            target_open_refs=findings,
            global_open_set=findings,
            target_subset=findings,
            round_bound=5,
        ),
        target_cards=cards,
        target_findings=findings,
        terminal_context=CONTRACT.TerminalPackageContext(
            goal_doc=GOAL,
            goal_sha256="9" * 64,
            first_guide=GUIDE,
            parent_cycle="none — standalone goal",
            entry_guide=GUIDE,
            severity_floor=CONTRACT.SeverityFloor.MEDIUM,
            start_profile="default",
            business_criterion_ids=("BC-1",),
        ),
    )


def attempt(
    subject_: Any,
    report: str,
    order: int,
    cards: frozenset[str],
    feedback: str | None,
) -> None:
    subject_.begin_implementation_attempt(guide=GUIDE, attempted_cards=cards)
    subject_.accept_implementation(
        CONTRACT.ImplementationEvidence(
            report=report,
            guide=GUIDE,
            order=order,
            attempted_cards=cards,
            feedback_verification=feedback,
        )
    )


def verification(
    report: str,
    implementation: str,
    order: int,
    previous: str | None,
    outcomes: dict[str, str],
    checks: Any = CHECKS,
) -> Any:
    return CONTRACT.VerificationEvidence(
        report=report,
        guide=GUIDE,
        implementation_report=implementation,
        implementation_order=order,
        previous_verification_report=previous,
        outcomes=outcomes,
        target_open_ivs={},
        global_checks=checks,
    )


def observe(subject_: Any, opened: set[str], **closures: Any) -> Any:
    """The next O(n), listing ``opened`` as both the global and the target set."""

    return subject_.record_iteration(
        CONTRACT.IterationSnapshot.derive(
            iteration=subject_._last_ledger_iteration + 1,
            previous_open=subject_.pointers.global_open_set,
            current_open=frozenset(opened),
            target_subset=frozenset(opened),
        ),
        **closures,
    )


def closure(card: str, *findings: str, **changes: Any) -> Any:
    fields = {
        "card": card,
        "discharges": tuple((finding, DECISION) for finding in findings),
        "observation_commit": COMMIT_1,
        **changes,
    }
    return CONTRACT.DischargedCardClosure(**fields)


def round_one(outcomes: dict[str, str]) -> Any:
    """Round 1 over every card, then O(1) listing the findings of unverified cards."""

    sources = {CARD_A: OP_1, CARD_B: OP_2, CARD_C: OP_3}
    cards = frozenset(outcomes)
    subject_ = machine(cards, frozenset(sources[card] for card in cards))
    attempt(subject_, IMPL_1, 1, cards, None)
    subject_.accept_verification(verification(VERIFY_1, IMPL_1, 1, None, outcomes))
    observe(
        subject_,
        {sources[card] for card, outcome in outcomes.items() if outcome != "verified"},
    )
    return subject_


def effect_plan(*refs: str) -> Any:
    """A clean cycle whose just-finished root outcome queued one EFF batch."""

    subject_ = round_one({CARD_A: "verified"})
    subject_.enter_outcome()
    subject_.begin_next_outcome(VERIFY_1)
    subject_.finish_outcome(
        outcome_report=SCOPED,
        emitted_effect_refs=tuple(refs),
        entering_ref_accounting=tuple(
            CONTRACT.EnteringRefAccounting(
                ref=ref,
                subject=f"subject of {ref}",
                prior_cycle_count=0,
                current_cycle_cost=1,
            )
            for ref in refs
        ),
    )
    return subject_


def effect_decision(ref: str, **changes: Any) -> Any:
    return CONTRACT.TargetIVDecisionClosure(
        ref=ref,
        decision_report=DECISION,
        decision="landed",
        omitting_commit=COMMIT_1,
        **changes,
    )


class EffectDecisionClosureContractTests(unittest.TestCase):
    def test_a_decision_closes_an_omitted_queued_effect_and_drains_the_phase(self):
        subject_ = effect_plan(EFF_1)
        self.assertIs(subject_.phase, CONTRACT.Phase.EFFECT_PLAN)
        self.assertIsNone(
            observe(subject_, set(), decision_closures=(effect_decision(EFF_1),))
        )
        self.assertIs(subject_.phase, CONTRACT.Phase.OUTCOME)
        self.assertTrue(subject_.outcomes.empty)
        self.assertEqual(subject_.pointers.effect_queue, ())
        self.assertIsNone(subject_.pointers.current_effect_source)
        self.assertIn(EFF_1, subject_.terminal_target_lineage)

        without = effect_plan(EFF_1)
        self.assertIsNone(observe(without, set()))
        self.assertIs(without.phase, CONTRACT.Phase.EFFECT_PLAN)
        self.assertEqual(without.outcomes.effect_pending[0].refs, (EFF_1,))

    def test_closing_one_effect_keeps_the_remaining_batch_at_the_head(self):
        subject_ = effect_plan(EFF_1, EFF_2)
        self.assertIsNone(
            observe(subject_, set(), decision_closures=(effect_decision(EFF_1),))
        )
        self.assertIs(subject_.phase, CONTRACT.Phase.EFFECT_PLAN)
        self.assertEqual(len(subject_.outcomes.effect_pending), 1)
        self.assertEqual(subject_.outcomes.effect_pending[0].refs, (EFF_2,))
        self.assertEqual(subject_.pointers.effect_queue[0].refs, (EFF_2,))
        self.assertEqual(subject_.pointers.effect_source, SCOPED)
        self.assertEqual(subject_.pointers.current_effect_source, SCOPED)

    def test_effect_closures_require_an_omitted_queued_ref_and_observation_boundary(
        self,
    ):
        subject_ = effect_plan(EFF_1)
        listed = CONTRACT.IterationSnapshot.derive(
            iteration=subject_._last_ledger_iteration + 1,
            previous_open=subject_.pointers.global_open_set,
            current_open=frozenset({EFF_1}),
            target_subset=frozenset({EFF_1}),
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "omits its target ref"):
            subject_.record_iteration(
                listed, decision_closures=(effect_decision(EFF_1),)
            )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "not queued"):
            observe(
                subject_,
                set(),
                decision_closures=(effect_decision(f"{SCOPED}#EFF-09"),),
            )

        running = effect_plan(EFF_1)
        running.outcomes.begin_next()
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "currently running outcome"
        ):
            running._check_decision_closures(
                (effect_decision(EFF_1),), allow_effects=True
            )

        verification_evidence = verification(
            VERIFY_2,
            IMPL_2,
            2,
            VERIFY_1,
            {CARD_A: "verified"},
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "held target IVs only"):
            subject_.accept_verification(
                verification_evidence,
                decision_closures=(effect_decision(EFF_1),),
            )

        replan = CONTRACT.TargetIVReplanEvidence(
            guide="docs/impl-guides/guide-20260101-1300.md",
            source_reports=frozenset({SCOPED}),
            card_sources={f"{GUIDE}#IMPL-9": frozenset({EFF_1})},
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "held target IVs only"):
            subject_.accept_target_iv_guide(
                evidence=replan,
                target_cards=frozenset({f"{GUIDE}#IMPL-9"}),
                invocation_interface_cards=frozenset(),
                decision_closures=(effect_decision(EFF_1),),
            )

    def test_a_closed_effect_cannot_reenter_the_target_lineage(self):
        subject_ = effect_plan(EFF_1)
        self.assertIsNone(
            observe(subject_, set(), decision_closures=(effect_decision(EFF_1),))
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "cannot re-enter"):
            observe(subject_, {EFF_1})


class DischargedCardClosureContractTests(unittest.TestCase):
    """A discharged-card closure is exact typed evidence the oracle validates."""

    def assert_refused(
        self, subject_: Any, call: Callable[[], object], message: str
    ) -> None:
        before = copy.deepcopy(subject_.__dict__)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, message):
            call()
        self.assertEqual(subject_.__dict__, before)

    def test_a_closed_partial_card_leaves_dirty_and_the_chain_reaches_verify_clean(
        self,
    ) -> None:
        subject_ = round_one({CARD_A: "verified", CARD_B: "partial"})
        self.assertEqual(
            (subject_.phase, subject_._dirty_target_cards()),
            (CONTRACT.Phase.VERIFY_DIRTY, frozenset({CARD_B})),
        )
        # The replay hands over the repair selection it read before the closure.
        self.assertIsNone(
            observe(
                subject_,
                set(),
                repair_cards=frozenset({CARD_B}),
                card_closures=(closure(CARD_B, OP_2),),
            )
        )
        self.assertIs(subject_.phase, CONTRACT.Phase.VERIFY_CLEAN)
        # The card keeps its recorded outcome: nothing is verified or refunded.
        self.assertEqual(
            subject_.cumulative_outcomes,
            {
                CARD_A: CONTRACT.CardOutcome.VERIFIED,
                CARD_B: CONTRACT.CardOutcome.PARTIAL,
            },
        )
        self.assertEqual(subject_._dirty_target_cards(), frozenset())
        self.assertEqual(subject_.required_implementation_cards(), frozenset())
        self.assertEqual(subject_.pointers.repair_cards, frozenset())
        self.assertEqual(subject_._spent_delivery_round, 1)
        self.assertTrue(DECISION in subject_.terminal_report_inventory)
        subject_.enter_outcome()
        self.assertIs(subject_.phase, CONTRACT.Phase.OUTCOME)

    def test_without_the_closure_the_same_observation_leaves_the_chain_dirty(
        self,
    ) -> None:
        subject_ = round_one({CARD_A: "verified", CARD_B: "partial"})
        self.assertIsNone(observe(subject_, set()))
        self.assertEqual(
            (subject_.phase, subject_._dirty_target_cards()),
            (CONTRACT.Phase.VERIFY_DIRTY, frozenset({CARD_B})),
        )
        with self.assertRaisesRegex(
            CONTRACT.TransitionViolation, "outcome requires a cumulative clean"
        ):
            subject_.enter_outcome()

    def test_a_closure_naming_a_card_outside_the_target_cards_is_refused(self) -> None:
        subject_ = round_one({CARD_A: "verified", CARD_B: "partial"})
        stranger = f"{GUIDE}#IMPL-9"
        self.assert_refused(
            subject_,
            lambda: observe(subject_, set(), card_closures=(closure(stranger, OP_2),)),
            f"must name a target card; not target: {stranger}",
        )

    def test_a_closure_the_observation_or_the_card_does_not_bear_out_is_refused(
        self,
    ) -> None:
        subject_ = round_one({CARD_A: "verified", CARD_B: "partial", CARD_C: "partial"})
        cases = (
            # O(n) still lists the finding the decision closed.
            ({OP_3}, (closure(CARD_C, OP_3),), f"still open: {OP_3}"),
            # A verified card is closed by its verification, never by a decision.
            (set(), (closure(CARD_A, OP_1),), "recorded partial or failed, once"),
            (set(), (closure(CARD_B, f"{SOURCE}#OP-07"),), "only target findings"),
            (
                set(),
                (closure(CARD_B, OP_2, discharges=((OP_2, SOURCE),)),),
                "cannot also be",
            ),
            (set(), (closure(CARD_B, OP_2), closure(CARD_B, OP_2)), "at most once"),
            (set(), [closure(CARD_B, OP_2)], "exact DischargedCardClosure"),
        )
        for opened, closures, message in cases:
            with self.subTest(message=message):
                self.assert_refused(
                    subject_,
                    lambda opened=opened, closures=closures: observe(
                        subject_, opened, card_closures=closures
                    ),
                    message,
                )
        # One closure leaves the other partial card dirty; a second one for the
        # already closed card is refused.
        self.assertIsNone(
            observe(subject_, {OP_3}, card_closures=(closure(CARD_B, OP_2),))
        )
        self.assertEqual(
            (subject_.phase, subject_._dirty_target_cards()),
            (CONTRACT.Phase.VERIFY_DIRTY, frozenset({CARD_C})),
        )
        self.assertEqual(subject_.required_implementation_cards(), frozenset({CARD_C}))
        self.assert_refused(
            subject_,
            lambda: observe(subject_, {OP_3}, card_closures=(closure(CARD_B, OP_2),)),
            "recorded partial or failed, once",
        )

    def test_a_failed_and_a_partial_card_close_together_and_blocked_is_refused(
        self,
    ) -> None:
        """One decision forecloses two cards: each closes, neither is verified.

        `failed` joins `partial` because a card whose substance an operator
        decision forecloses fails its main DoD item while meeting the rest; a
        `blocked` card could not run and may still converge, so it stays dirty.
        """
        subject_ = round_one({CARD_A: "verified", CARD_B: "failed", CARD_C: "partial"})
        self.assertEqual(subject_._dirty_target_cards(), frozenset({CARD_B, CARD_C}))
        self.assertIsNone(
            observe(
                subject_,
                set(),
                repair_cards=frozenset({CARD_B, CARD_C}),
                card_closures=(closure(CARD_B, OP_2), closure(CARD_C, OP_3)),
            )
        )
        self.assertIs(subject_.phase, CONTRACT.Phase.VERIFY_CLEAN)
        self.assertEqual(
            subject_.cumulative_outcomes,
            {
                CARD_A: CONTRACT.CardOutcome.VERIFIED,
                CARD_B: CONTRACT.CardOutcome.FAILED,
                CARD_C: CONTRACT.CardOutcome.PARTIAL,
            },
        )
        self.assertEqual(subject_._spent_delivery_round, 1)
        subject_.enter_outcome()
        self.assertIs(subject_.phase, CONTRACT.Phase.OUTCOME)

        blocked = round_one({CARD_A: "verified", CARD_B: "blocked"})
        self.assert_refused(
            blocked,
            lambda: observe(blocked, set(), card_closures=(closure(CARD_B, OP_2),)),
            "recorded partial or failed, once",
        )

    def test_the_closure_rows_are_exact(self) -> None:
        cases = (
            ({"observation_commit": "abc"}, "full lowercase commit"),
            ({"discharges": ()}, "pairs each closed Source"),
            ({"discharges": ((OP_2,),)}, "pairs each closed Source"),
            (
                {"discharges": (("docs/plumbrule/audits/source.md#OP-02", DECISION),)},
                "canonical findings",
            ),
            ({"discharges": ((OP_2, "docs/impl-guides/decision.md"),)}, "docs/audits/"),
            ({"discharges": ((OP_2, DECISION), (OP_2, DECISION))}, "each Source once"),
            ({"card": OP_2}, "IMPL- identity"),
        )
        for changes, message in cases:
            fields = {
                "card": CARD_B,
                "discharges": ((OP_2, DECISION),),
                "observation_commit": COMMIT_1,
                **changes,
            }
            with (
                self.subTest(changes=changes),
                self.assertRaisesRegex(CONTRACT.EvidenceViolation, message),
            ):
                CONTRACT.DischargedCardClosure(**fields)
        self.assertEqual(
            closure(CARD_B, OP_3, OP_2).discharges,
            ((OP_2, DECISION), (OP_3, DECISION)),
        )


class DecisionCardClosureContractTests(unittest.TestCase):
    """`docs/audits/pragmatic-review-report-v152.md#CR-01`: any admitted word closes a card.

    A `landed` or `rejected` row closes planned work only once every planning
    card ran and stopped short, `blocked` included, so its closure releases any
    dirty card; `discharged` keeps its narrower residue rule.
    """

    def test_the_card_closure_vocabulary_is_the_decision_vocabulary(self) -> None:
        guard = subject.report_preflight._guard()
        self.assertEqual(
            (
                frozenset(CONTRACT.CARD_CLOSURE_OUTCOMES),
                frozenset(guard.DECISION_WORDS),
            ),
            (CONTRACT.TARGET_IV_DECISION_WORDS, CONTRACT.TARGET_IV_DECISION_WORDS),
        )

    def test_a_landed_or_rejected_closure_releases_a_blocked_card(self) -> None:
        for word in ("landed", "rejected"):
            with self.subTest(word=word):
                subject_ = round_one({CARD_A: "verified", CARD_B: "blocked"})
                closed = closure(CARD_B, OP_2, decision=word)
                self.assertIsNone(
                    observe(
                        subject_,
                        set(),
                        repair_cards=frozenset({CARD_B}),
                        card_closures=(closed,),
                    )
                )
                self.assertEqual(
                    (
                        subject_.phase,
                        subject_._dirty_target_cards(),
                        subject_.required_implementation_cards(),
                        subject_.cumulative_outcomes[CARD_B],
                        subject_._spent_delivery_round,
                    ),
                    (
                        CONTRACT.Phase.VERIFY_CLEAN,
                        frozenset(),
                        frozenset(),
                        CONTRACT.CardOutcome.BLOCKED,
                        1,
                    ),
                )
                subject_.enter_outcome()
                self.assertIs(subject_.phase, CONTRACT.Phase.OUTCOME)

    def test_every_existing_refusal_still_holds(self) -> None:
        subject_ = round_one({CARD_A: "verified", CARD_B: "blocked", CARD_C: "partial"})
        cases = (
            # O(n) still lists the Source the decision closed.
            ({OP_3}, closure(CARD_C, OP_3, decision="landed"), f"still open: {OP_3}"),
            # `discharged` still closes only a card that ran and stopped short.
            (set(), closure(CARD_B, OP_2), "recorded partial or failed, once"),
            # A verified card is closed by its verification, never by a decision.
            (
                set(),
                closure(CARD_A, OP_1, decision="rejected"),
                "recorded partial or failed, once",
            ),
        )
        for opened, closed, message in cases:
            with self.subTest(message=message):
                before = copy.deepcopy(subject_.__dict__)
                with self.assertRaisesRegex(CONTRACT.EvidenceViolation, message):
                    observe(subject_, opened, card_closures=(closed,))
                self.assertEqual(subject_.__dict__, before)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "must be one of"):
            closure(CARD_B, OP_2, decision="deferred")


class UnchangedScopeContractTests(unittest.TestCase):
    """A `not checked` card is admitted for a scoped outcome only by typed evidence."""

    OUTCOME = SCOPED

    def evidence(self, card: str = CARD_A, **changes: Any) -> Any:
        fields = {
            "card": card,
            "verification_report": VERIFY_2,
            "measured_commit": COMMIT_2,
            "verified_report": VERIFY_1,
            "verified_commit": COMMIT_1,
            **changes,
        }
        return CONTRACT.UnchangedScopeEvidence(**fields)

    def repaired(self, *, unchanged: tuple[Any, ...] = ()) -> Any:
        """VERIFY_2 repairs CARD_B and abstains on CARD_A, verified by VERIFY_1."""

        subject_ = round_one({CARD_A: "verified", CARD_B: "partial"})
        attempt(subject_, IMPL_2, 2, frozenset({CARD_B}), VERIFY_1)
        subject_.accept_verification(
            verification(
                VERIFY_2,
                IMPL_2,
                2,
                VERIFY_1,
                {CARD_A: "not checked", CARD_B: "verified"},
            ),
            unchanged_scope=unchanged,
        )
        return subject_

    def begin(self, subject_: Any, ref: str = OP_1) -> Any:
        return subject_.begin_scoped_outcome(
            source_report=SOURCE,
            verification_report=VERIFY_2,
            measurement_commit=COMMIT_2,
            outcome_report=self.OUTCOME,
            finding_refs=frozenset({ref}),
            card_sources={CARD_A: frozenset({OP_1}), CARD_B: frozenset({OP_2})},
        )

    def test_evidence_admits_the_not_checked_card_and_its_absence_refuses_it(
        self,
    ) -> None:
        refused = self.repaired()
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation,
            f"scoped finding blocked by {CARD_A}: not checked",
        ):
            self.begin(refused)
        admitted = self.repaired(unchanged=(self.evidence(),))
        self.assertEqual(admitted.unchanged_scope_cards, frozenset({CARD_A}))
        admission = self.begin(admitted)
        self.assertEqual(
            (admission.finding_refs, admission.unchanged_scope),
            (frozenset({OP_1}), (self.evidence(),)),
        )

    def test_the_evidence_binds_this_verifications_abstention_on_a_verified_card(
        self,
    ) -> None:
        cases = (
            # CARD_B is this verification's own `verified` repair.
            ((self.evidence(CARD_B),), "cumulatively verified cards"),
            (
                (self.evidence(verification_report=f"{VERIFY_2[:-7]}1999.md"),),
                "cumulatively verified cards",
            ),
            ((self.evidence(), self.evidence()), "each card once"),
            ([self.evidence()], "exact UnchangedScopeEvidence"),
        )
        for unchanged, message in cases:
            with (
                self.subTest(message=message),
                self.assertRaisesRegex(CONTRACT.EvidenceViolation, message),
            ):
                self.repaired(unchanged=unchanged)
        for changes, message in (
            ({"verification_report": VERIFY_1}, "earlier verified measurement"),
            ({"measured_commit": "b" * 7}, "two exact Git commits"),
            ({"verified_report": SOURCE}, "-verify-report-"),
        ):
            with (
                self.subTest(changes=changes),
                self.assertRaisesRegex(CONTRACT.EvidenceViolation, message),
            ):
                self.evidence(**changes)

    def test_a_not_checked_card_cumulatively_partial_is_never_admitted(self) -> None:
        # CARD_B was discharged while partial, so the repair of CARD_C skips it.
        subject_ = round_one({CARD_A: "verified", CARD_B: "partial", CARD_C: "partial"})
        observe(subject_, {OP_3}, card_closures=(closure(CARD_B, OP_2),))
        attempt(subject_, IMPL_2, 2, frozenset({CARD_C}), VERIFY_1)
        evidence = verification(
            VERIFY_2,
            IMPL_2,
            2,
            VERIFY_1,
            {CARD_A: "not checked", CARD_B: "not checked", CARD_C: "verified"},
        )
        before = copy.deepcopy(subject_.__dict__)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "cumulatively verified cards"
        ):
            subject_.accept_verification(
                evidence, unchanged_scope=(self.evidence(CARD_B),)
            )
        self.assertEqual(subject_.__dict__, before)
        subject_.accept_verification(evidence, unchanged_scope=(self.evidence(),))
        self.assertIs(subject_.phase, CONTRACT.Phase.VERIFY_CLEAN)
        self.assertEqual(subject_.unchanged_scope_cards, frozenset({CARD_A}))

    def test_the_admission_admits_only_a_not_checked_row_of_its_own_report(
        self,
    ) -> None:
        def admission(rows: dict[str, str], *unchanged: Any) -> Any:
            return CONTRACT.ScopedOutcomeAdmission(
                source_report=SOURCE,
                verification_report=VERIFY_2,
                measurement_commit=COMMIT_2,
                outcome_report=self.OUTCOME,
                finding_refs=frozenset({OP_1}),
                card_sources=((CARD_A, frozenset({OP_1})), (CARD_B, frozenset({OP_2}))),
                verification_rows=tuple(
                    (card, CONTRACT.CardOutcome(outcome))
                    for card, outcome in rows.items()
                ),
                unchanged_scope=unchanged,
            )

        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "name not checked cards"
        ):
            admission({CARD_A: "partial", CARD_B: "verified"}, self.evidence())
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, f"blocked by {CARD_A}: partial"
        ):
            admission({CARD_A: "partial", CARD_B: "verified"})
        self.assertEqual(
            admission(
                {CARD_A: "not checked", CARD_B: "verified"}, self.evidence()
            ).unchanged_scope,
            (self.evidence(),),
        )


# --- resume over a committed fixture cycle --------------------------------------


def git(root: Path, *argv: str) -> str:
    return subprocess.run(
        ["git", "-C", str(root), *argv],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()


def canonical_json(record: dict[str, Any]) -> str:
    return json.dumps(record, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def handoff(source: str, state: str, scope: str) -> str:
    return (
        f"\n## Handoff\n- Source: `{source}`\n- Scope: {scope}\n- State: `{state}`\n"
        "- Evidence: `fixture`\n- Next: `none`\n"
    )


class Cycle:
    """A committed Goal package on one guide, each round a real Git history."""

    LEDGER_HEADER = (
        "| Iter | Delivery round | Phase | O(n) digest + cardinality | exact left(n) | "
        "exact entered(n) | exact target subset | Current guide | Round cost | "
        "Progress | Gate | Terminator |\n|---|---|---|---|---|---|---|---|---|---|---|---|"
    )

    def __init__(self, root: Path, sources: dict[str, tuple[str, ...]]) -> None:
        self.root = root
        self.sources = sources
        self.ledger = root / "ledger.md"
        self.rows: list[str] = []
        self.opened: set[str] = set()
        self.head: str | None = None
        self.effect_outcome: str | None = None
        self.outcome_accounting: dict[str, Any] | None = None
        self.package = (
            f"**Goal doc:** `{GOAL}`\n**First guide:** `{GUIDE}`\n"
            "**Parent cycle:** `none — standalone goal`\n**Severity floor:** medium\n"
            "**Start profile:** default\n"
        )
        git(root, "init", "--quiet")
        git(root, "config", "user.email", "closures@example.invalid")
        git(root, "config", "user.name", "Closures fixture")
        findings = sorted({ref for refs in sources.values() for ref in refs})
        self.write(
            GOAL,
            f"# Goal\n\n{self.package}**Source reports:** `{SOURCE}`\n"
            "**Round bound:** 3\n\n## Business acceptance criteria\n\n"
            "| ID | Criterion | How to verify |\n|---|---|---|\n"
            "| BC-1 | delivered | independent reading |\n",
        )
        self.write(
            SOURCE,
            "# Source\n\n## Findings\n\n| ID | Severity | Description |\n|---|---|---|\n"
            + "".join(
                f"| {ref.rpartition('#')[2]} | medium | requirement {ref[-2:]} |\n"
                for ref in findings
            )
            + handoff(
                "operator",
                "open",
                ", ".join(ref.rpartition("#")[2] for ref in findings),
            ),
        )
        self.write(
            GUIDE,
            f"# Implementation guide\n\n{self.package}\n## Cards\n\n"
            + "".join(
                f"### {card.rpartition('#')[2]}: Card {card[-1]}\n\n"
                f"**Source:** {', '.join(f'`{ref}`' for ref in refs)}\n\n"
                f"#### Scope\n- Files: `src/{card[-1]}.py`\n\n"
                for card, refs in sources.items()
            )
            + handoff(SOURCE, "planned", ", ".join(f"`{ref}`" for ref in findings)),
        )
        for card in sources:
            self.write(f"src/{card[-1]}.py", "original\n")
        self.observe(0, 0, set(findings))
        self.commit("package")

    def write(self, path: str, text: str) -> None:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def commit(self, message: str) -> str:
        git(self.root, "add", "--all")
        git(self.root, "commit", "--quiet", "--message", message)
        return git(self.root, "rev-parse", "HEAD")

    def observe(
        self, number: int, delivery: int, opened: set[str], guide: str = GUIDE
    ) -> None:
        """Append O(number) and its open-refs snapshot; the caller commits them."""

        left = sorted(self.opened - opened) if number else []
        entered = sorted(opened - self.opened) if number else []
        digest = subject.open_set_digest(opened)
        self.rows.append(
            f"| {number} | {delivery} | {'intake' if not number else 'verify-complete'} | "
            f"`{digest}` · {len(opened)} | {subject._ref_cell(left)} | "
            f"{subject._ref_cell(entered)} | {subject._ref_cell(sorted(opened))} | "
            f"`{guide}` | {delivery} | measured | none | none |"
        )
        self.opened = set(opened)
        self.ledger.write_text(
            "**Cycle plan:** `none — standalone goal`\n\n# Iteration ledger\n\n"
            + self.LEDGER_HEADER
            + "\n"
            + "\n".join(self.rows)
            + "\n",
            encoding="utf-8",
        )
        self.write(
            (
                subject.EVIDENCE_ROOT
                / f"round-{delivery}"
                / f"ledger-open-refs-{number}.json"
            ).as_posix(),
            canonical_json(
                {
                    "schema": "round-close-open-refs-v1",
                    "iteration": number,
                    "delivery_round": delivery,
                    "digest": digest,
                    "cardinality": len(opened),
                    "refs": sorted(opened),
                }
            ),
        )

    @staticmethod
    def admission(owner: str, base: str) -> str:
        record = {
            "schema": "direct-protected-admission-v1",
            "admission_started_at": "2026-01-01T02:00:00Z",
            "verifier_resolved_model": "fixture",
            "verifier_resolved_effort": "high",
            "direct_launch_receipt": {
                "accepted_model": "fixture",
                "accepted_effort": "high",
                "admitted_writer_owners": ["fixture-writer"],
                "no_history_run_id": owner,
                "execution_owner": owner,
                "verdict_owner": owner,
                "expected_base": base,
                "issued_at": "2026-01-01T02:00:00Z",
            },
            "admitted_writer_rows": [
                {
                    "owner": "fixture-writer",
                    "final_head": base,
                    "joined_at": "2026-01-01T01:00:00Z",
                    "terminal_state": "complete",
                    "workspace_closeout": "clean",
                }
            ],
        }
        return (
            "\n## Protected independent admission\n\n```json\n"
            + canonical_json(record)
            + "\n```\n"
        )

    def delivery(
        self,
        number: int,
        outcomes: dict[str, str],
        *,
        touch: tuple[str, ...],
        guide: str = GUIDE,
    ) -> str:
        """One delivery round: the writers' change, the report and its verification.

        Returns the verification report; the round's O(n) is the caller's.
        """

        for path in touch:
            self.write(path, f"round {number}\n")
        measured = self.commit(f"round {number} product change")
        attempted = [
            card for card, outcome in outcomes.items() if outcome != "not checked"
        ]
        stem = guide.removesuffix(".md")
        impl = f"{stem}-impl-report-20260101-1{number}00.md"
        verify = f"{stem}-verify-report-20260101-1{number}30.md"
        previous = self.head if self.head and self.head.startswith(stem) else "none"
        self.write(
            impl,
            f"# Implementation report\n**Delivery round:** {number} of 3\n"
            f"**Source:** `{guide}`, `{previous}`\n{self.package}"
            "\n## Card results\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            + "".join(
                f"| `{card}` | implemented | product change |\n" for card in attempted
            )
            + handoff(
                guide, "implemented", ", ".join(f"`{card}`" for card in attempted)
            ),
        )
        self.write(
            verify,
            f"# Verification\n**Delivery round:** {number} of 3\n"
            f"**Source:** `{guide}`, `{impl}`, `{previous}`\n{self.package}"
            f"**Previous verification-chain head:** `{previous}`\n\n"
            f"## Verification moment\n- **Commit:** `{measured}` — measured tree\n\n"
            "## Global checks\n| Check | Outcome | Evidence |\n|---|---|---|\n"
            "| full regression | PASS | `python3 -m unittest` exit 0; tests 2/2 |\n"
            "| quality gates | PASS | `./check.sh` exit 0; stages 3/3 |\n"
            "| holistic audit | PASS | See `## Holistic audit`; completed independent walk |\n"
            "\n## Holistic audit\nIndependent fixture walk.\n\n"
            "## Card verification\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            + "".join(
                f"| `{card}` | {outcome} | independently read |\n"
                for card, outcome in outcomes.items()
            )
            + self.admission(f"verifier-{number}", measured)
            + handoff(guide, "verified", ", ".join(f"`{card}`" for card in outcomes)),
        )
        self.head = verify
        self.commit(f"round {number} reports")
        return verify

    def add_effect_outcome(
        self, rows: tuple[tuple[str, str], ...] = (("not read", "product marker"),)
    ) -> tuple[str, dict[str, Any] | None]:
        """Commit a closing outcome over OP-01's `(class, observable)` rows.

        Its first non-achieved row emits EFF-01 with exact provenance; with none,
        nothing is emitted and there is no accounting.
        """

        path = "docs/audits/outcome-review-source-20260101-1600.md"
        effect = f"{path}#EFF-01"
        base = git(self.root, "rev-parse", "HEAD")
        carried = next((row for row in rows if row[0] != "achieved"), None)
        emitted = (
            ""
            if carried is None
            else "\n## Findings\n\n"
            "| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |\n"
            "|---|---|---|---|---|---|---|\n"
            f"| EFF-01 | {carried[0]} | medium | `{OP_1}` | `{CARD_A}` | reading unavailable | obtain authorized reading |\n"
            "\n## Expected effects\n\n"
            "| Finding | Observable | Read how | Value at emission |\n"
            "|---|---|---|---|\n"
            f"| `{effect}` | {carried[1]} | fixture read | unavailable |\n"
        )
        self.write(
            path,
            "# Outcome review\n\n"
            f"**Source report:** `{SOURCE}`\n"
            f"**Closing report:** `{self.head}`\n**Mode:** closing\n\n"
            "## Measurements\n\n"
            "| Finding | Class | Observable | Value at emission | Value now | Read how |\n"
            "|---|---|---|---|---|---|\n"
            + "".join(
                f"| `{OP_1}` | {klass} | {observable} | absent | "
                f"{'present' if klass == 'achieved' else 'unavailable'} | fixture read |\n"
                for klass, observable in rows
            )
            + emitted
            + self.admission("closing-outcome", base)
            + handoff(SOURCE, "open", "none" if carried is None else "`EFF-01`"),
        )
        self.commit("publish closing outcome with EFF-01")
        self.effect_outcome = path
        if carried is None:
            return path, None
        provenance = [
            {
                "path": report,
                "sha256": hashlib.sha256(
                    subject.artifact_file(self.root, report).read_bytes()
                ).hexdigest(),
                "supports": supports,
                "reason": reason,
            }
            for report, supports, reason in (
                (
                    path,
                    ["subject"],
                    "The emitted EFF retains the original marker.",
                ),
                (
                    GUIDE,
                    ["prior_cycle_count"],
                    "The initial package has no previous attempt.",
                ),
                (
                    self.head or "",
                    ["current_cycle_cost"],
                    "Exactly one current implementation round was verified.",
                ),
            )
        ]
        self.outcome_accounting = {
            "schema": "outcome-entering-ref-accounting-v1",
            "rows": [
                {
                    "ref": effect,
                    "subject": "product marker",
                    "prior_cycle_count": 0,
                    "current_cycle_cost": 1,
                    "provenance": provenance,
                }
            ],
        }
        return path, self.outcome_accounting

    def add_effect_decision(
        self,
        effect: str = "docs/audits/outcome-review-source-20260101-1600.md#EFF-01",
        *,
        commit: bool = True,
    ) -> str:
        delivery = git(self.root, "log", "-1", "--format=%H", "--", "src/1.py")
        self.write(
            DECISION,
            "# Operator decisions — fixture\n\n## Finding decisions\n\n"
            "| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |\n"
            "|---|---|---|---|---|---|---|---|\n"
            f'| `{effect}` | landed | operator, fixture session | the effect landed in the delivery commit | the reading changes | `{delivery}` | `python3 -c "print(1)"` | at target |\n'
            + handoff(effect.rpartition("#")[0], "decided", f"`{effect}`"),
        )
        if commit:
            self.commit("record landed EFF-01 decision")
        return DECISION

    def discharge(self, finding: str, *cards: str) -> None:
        """A `discharged` row: one card is the sole planning card, partial.

        Several cards are the verified card that carried the finding and every
        card that cannot converge.
        """

        self.write(
            DECISION,
            "# Operator decisions — fixture\n\n## Finding decisions\n\n"
            "| Finding | Decision | Confirmed by | Reason | Revisit when | "
            "Convergence evidence |\n|---|---|---|---|---|---|\n"
            f"| `{finding}` | discharged | operator, fixture session | its planned work "
            "landed; the card's DoD reads recorded history | the reading turns | "
            + " and ".join(f"`{card}`" for card in cards)
            + f" as recorded in `{self.head}` |\n"
            + handoff("operator", "decided", f"`{finding}`"),
        )

    def decide(self, finding: str, word: str) -> None:
        """A `landed` or `rejected` row on ``finding``; the caller commits it."""

        delivery = git(self.root, "log", "-1", "--format=%H", "--", "src/1.py")
        tail = (
            (" Delivery commit | Read how | Value at decision |", "---|---|---|")
            if word == "landed"
            else ("", "")
        )
        cells = f' `{delivery}` | `python3 -c "print(1)"` | at target |'
        self.write(
            DECISION,
            "# Operator decisions — fixture\n\n## Finding decisions\n\n"
            f"| Finding | Decision | Confirmed by | Reason | Revisit when |{tail[0]}\n"
            f"|---|---|---|---|---|{tail[1]}\n"
            f"| `{finding}` | {word} | operator, fixture session | every planning card "
            "ran and stopped short | the reading turns |"
            + (cells if word == "landed" else "")
            + "\n"
            + handoff(finding.rpartition("#")[0], "decided", f"`{finding}`"),
        )

    def resume(self, **options: Any) -> tuple[Any, dict[str, Any]]:
        return subject.resume_machine(
            root=self.root,
            guide=GUIDE,
            verification=self.head or "",
            ledger=self.ledger,
            **options,
        )

    def cli(
        self,
        *,
        outcomes: tuple[str, ...] = (),
        outcome_accounting: dict[str, Any] | None = None,
        guide: str = GUIDE,
    ) -> dict[str, Any]:
        """The shipped `round_close.py resume` command, as its JSON."""

        out, err = io.StringIO(), io.StringIO()
        argv = [
            "resume",
            "--root",
            str(self.root),
            "--guide",
            guide,
            "--verification",
            self.head or "",
            "--ledger",
            str(self.ledger),
        ]
        for outcome in outcomes:
            argv.extend(("--outcome", outcome))
        with tempfile.TemporaryDirectory() as accounting_dir:
            if outcome_accounting is not None:
                accounting_path = Path(accounting_dir) / "accounting.json"
                accounting_path.write_text(json.dumps(outcome_accounting))
                argv.extend(("--outcome-accounting", str(accounting_path)))
            with redirect_stdout(out), redirect_stderr(err):
                code = subject.main(argv)
        if code != 0:
            raise AssertionError(err.getvalue())
        return dict(json.loads(out.getvalue()))


class NewLayoutCycle(Cycle):
    """The same history with every lifecycle artifact under `docs/plumbrule/`.

    The refs stay the folded identities; with ``physical`` set, the reports also
    spell every lifecycle ref under the new root, as a consumer writing exact
    paths does.
    """

    physical = False

    def write(self, path: str, text: str) -> None:
        if path.startswith(("docs/audits/", "docs/impl-guides/")):
            path = path.replace("docs/", "docs/plumbrule/", 1)
            if self.physical:
                for kind in ("audits", "impl-guides"):
                    text = text.replace(f"`docs/{kind}/", f"`docs/plumbrule/{kind}/")
        super().write(path, text)


class PhysicalNewLayoutCycle(NewLayoutCycle):
    physical = True


LAYOUTS = (Cycle, NewLayoutCycle, PhysicalNewLayoutCycle)


class CycleTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if shutil.which("git") is None:  # pragma: no cover - host without git
            raise unittest.SkipTest("git is not available")

    def cycle(
        self, sources: dict[str, tuple[str, ...]], layout: type[Cycle] = Cycle
    ) -> Cycle:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        return layout(Path(scratch.name), sources)


class EffectDecisionResumeTests(CycleTestCase):
    def emitted_effect(self) -> tuple[Cycle, str, dict[str, Any], str, str]:
        cycle = self.cycle({CARD_A: (OP_1,)})
        cycle.delivery(1, {CARD_A: "verified"}, touch=("src/1.py",))
        cycle.observe(1, 1, set())
        cycle.commit("O(1) after verification")
        cycle.observe(2, 1, set())
        cycle.commit("O(2) before closing outcome")
        outcome, accounting = cycle.add_effect_outcome()
        effect = f"{outcome}#EFF-01"
        before_decision = git(cycle.root, "rev-parse", "HEAD")
        return cycle, outcome, accounting, effect, before_decision

    def test_resume_closes_a_decided_effect_at_the_first_omitting_observation(
        self,
    ) -> None:
        cycle, outcome, accounting, effect, before_decision = self.emitted_effect()
        with tempfile.TemporaryDirectory() as worktree_parent:
            worktree = Path(worktree_parent) / "before-decision"
            git(
                cycle.root,
                "worktree",
                "add",
                "--quiet",
                "--detach",
                str(worktree),
                before_decision,
            )
            before = copy.copy(cycle)
            before.root = worktree
            before.ledger = worktree / "ledger.md"
            pending = before.cli(outcomes=(outcome,), outcome_accounting=accounting)
            self.assertFalse(pending["cycle_complete"])
            self.assertEqual([effect], pending["effect_pending"][0]["refs"])

            cycle.add_effect_decision(effect)
            cycle.observe(3, 1, set())
            cycle.commit("O(3) omits decided EFF-01")
            closed = cycle.cli(outcomes=(outcome,), outcome_accounting=accounting)

        self.assertTrue(closed["cycle_complete"])
        self.assertEqual([], closed["effect_pending"])
        self.assertEqual(pending["spent_rounds"], closed["spent_rounds"])

    def test_resume_requires_the_decision_at_the_omitting_observations_first_write(
        self,
    ) -> None:
        cycle, outcome, accounting, effect, _ = self.emitted_effect()
        cycle.observe(3, 1, set())
        cycle.commit("O(3) first omits EFF-01")
        cycle.add_effect_decision(effect)
        with self.assertRaisesRegex(subject.RoundCloseError, "was not committed by"):
            cycle.resume(outcomes=[outcome], outcome_accounting=accounting)

    def test_resume_refuses_an_uncommitted_effect_decision_report(self) -> None:
        cycle, outcome, accounting, effect, _ = self.emitted_effect()
        cycle.observe(3, 1, set())
        cycle.commit("O(3) first omits EFF-01")
        cycle.add_effect_decision(effect, commit=False)
        with self.assertRaisesRegex(
            subject.RoundCloseError,
            "lifecycle corpus identical to HEAD; uncommitted: docs/audits/operator-decisions-20260101-1500.md",
        ):
            cycle.resume(outcomes=[outcome], outcome_accounting=accounting)

    def shipped(self, *argv: str) -> tuple[int, str]:
        """The shipped `round_close.py` CLI's exit status and stderr."""

        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = subject.main(list(argv))
        return code, err.getvalue()

    def resume_then_observe(
        self, cycle: Cycle, outcome: str, accounting: dict[str, Any], iteration: int
    ) -> tuple[tuple[int, str], tuple[int, str], tuple[str, ...]]:
        """`resume --outcome`, then the shipped `observe` of ``iteration``."""

        path = cycle.root / ".git" / "accounting.json"
        path.write_text(json.dumps(accounting), encoding="utf-8")
        replay = ("--outcome", outcome, "--outcome-accounting", str(path))
        resume = ("resume", "--root", str(cycle.root), "--guide", GUIDE, *replay)
        resume += ("--verification", cycle.head or "", "--ledger", str(cycle.ledger))
        refused = self.shipped(*resume)
        previous = (
            cycle.root
            / subject.EVIDENCE_ROOT
            / "round-1"
            / f"ledger-open-refs-{iteration - 1}.json"
        )
        observed = self.shipped(
            *("observe", "--root", str(cycle.root), "--ledger", str(cycle.ledger)),
            *("--iter", str(iteration), "--delivery-round", "1", "--guide", GUIDE),
            *("--phase", "verify-complete", "--round-cost", "1", "--gate", "PASS"),
            *("--progress", "fixture", "--terminator", "none"),
            *("--previous", str(previous), *replay),
        )
        return refused, observed, resume

    def test_resume_before_the_omitting_observation_names_observe(self) -> None:
        # cr-v4-cycle on 16.12.29: a decision closed the closing outcome's queued
        # EFF-01, and `resume --outcome` refused without naming the next step.
        cycle, outcome, accounting, effect, _ = self.emitted_effect()
        cycle.add_effect_decision(effect)
        refused, observed, resume = self.resume_then_observe(
            cycle, outcome, accounting, 3
        )
        cycle.commit("O(3) omits decided EFF-01")
        self.assertEqual(
            [
                (
                    1,
                    "round close blocked: resume/outcome: replay does not reconcile "
                    "the current canonical open set; the open set changed since O(2); "
                    "write O(3) with round_close.py observe first; "
                    + next_step(subject.NEXT_OBSERVE.replace("<n>", "3"))
                    + "\n",
                ),
                (0, ""),
                (0, ""),
            ],
            [refused, observed, self.shipped(*resume)],
        )

    def test_a_stalled_history_is_not_sent_to_observe(self) -> None:
        cycle, outcome, accounting, effect, _ = self.emitted_effect()
        cycle.observe(3, 1, {effect})
        cycle.commit("O(3) holds EFF-01: a second empty left(n), so a stall")
        cycle.add_effect_decision(effect)
        resumed, observed, resume = self.resume_then_observe(
            cycle, outcome, accounting, 4
        )
        # pragmatic v122 CR-01: no O(4) may follow the stop, so resume reads the
        # decision against the stopping O(3) and keeps the stall.
        self.assertEqual(
            [
                (0, ""),
                (
                    1,
                    "round close blocked: resume: O(4) follows the terminal stall "
                    "stop; history after a stop is contradictory; "
                    + next_step(subject.NEXT_TERMINAL)
                    + "\n",
                ),
            ],
            [resumed, observed],
        )
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(io.StringIO()):
            self.assertEqual(0, subject.main(list(resume)))
        result = json.loads(out.getvalue())
        self.assertEqual(
            ("blocked", "stall", {effect: DECISION}),
            (result["phase"], result["stop_reason"], result["closed_after_stop"]),
        )


class MeasuredClassesTests(unittest.TestCase):
    """The one rule the closing, scoped and recovery readers share."""

    def test_each_finding_gets_one_class_from_its_rows(self) -> None:
        cases = {
            "one row": ([(OP_1, "a", "A")], {OP_1: "A"}),
            "unmet after achieved": (
                [(OP_1, "a", "achieved"), (OP_1, "b", "A")],
                {OP_1: "A"},
            ),
            "unmet before achieved": (
                [(OP_1, "b", "C"), (OP_1, "a", "achieved")],
                {OP_1: "C"},
            ),
            "two achieved": (
                [(OP_1, "a", "achieved"), (OP_1, "b", "achieved")],
                {OP_1: "achieved"},
            ),
            "two findings": (
                [(OP_1, "a", "achieved"), (OP_2, "a", "B")],
                {OP_1: "achieved", OP_2: "B"},
            ),
            "repeated row": ([(OP_1, "a", "achieved"), (OP_1, "a", "achieved")], None),
            "one observable, two classes": (
                [(OP_1, "a  b", "achieved"), (OP_1, "a b", "A")],
                None,
            ),
            "two unmet": ([(OP_1, "a", "A"), (OP_1, "b", "A")], None),
        }
        for name, (rows, expected) in cases.items():
            with self.subTest(name):
                self.assertEqual(expected, subject.measured_classes(rows))


class SeveralMeasurementRowsResumeTests(CycleTestCase):
    """A closing outcome may measure one finding against several Observables.

    Measured: the canonical-layout cycle's committed outcome holds OP-01's own
    reading (`achieved`) beside the source's closing acceptance (`A`, EFF-01),
    and 16.12.35 refused it as a duplicate (`pragmatic-review-report-v124.md`).
    """

    OWN, ACCEPTANCE = "product marker", "closing acceptance over a fresh review"

    def outcome(
        self, *rows: tuple[str, str]
    ) -> tuple[Cycle, str, dict[str, Any] | None]:
        cycle = self.cycle({CARD_A: (OP_1,)})
        cycle.delivery(1, {CARD_A: "verified"}, touch=("src/1.py",))
        cycle.observe(1, 1, set())
        cycle.commit("O(1) after verification")
        cycle.observe(2, 1, set())
        cycle.commit("O(2) before closing outcome")
        outcome, accounting = cycle.add_effect_outcome(rows)
        return cycle, outcome, accounting

    def test_an_achieved_row_beside_an_unmet_acceptance_queues_its_effect_and_a_rejection_completes(
        self,
    ) -> None:
        cycle, outcome, accounting = self.outcome(
            ("achieved", self.OWN), ("A", self.ACCEPTANCE)
        )
        effect = f"{outcome}#EFF-01"
        pending = cycle.cli(outcomes=(outcome,), outcome_accounting=accounting)
        self.assertEqual(
            (False, [[effect]]),
            (
                pending["cycle_complete"],
                [item["refs"] for item in pending["effect_pending"]],
            ),
        )
        cycle.write(
            DECISION,
            "# Operator decisions — fixture\n\n## Finding decisions\n\n"
            "| Finding | Decision | Confirmed by | Reason | Revisit when |\n"
            "|---|---|---|---|---|\n"
            f"| `{effect}` | rejected | operator, fixture session | one combined "
            "finding answers the acceptance | the acceptance is re-scoped |\n"
            + handoff(outcome, "decided", f"`{effect}`"),
        )
        cycle.commit("reject EFF-01")
        cycle.observe(3, 1, set())
        cycle.commit("O(3) omits rejected EFF-01")
        closed = cycle.cli(outcomes=(outcome,), outcome_accounting=accounting)
        self.assertEqual(
            (True, [], pending["spent_rounds"]),
            (
                closed["cycle_complete"],
                closed["effect_pending"],
                closed["spent_rounds"],
            ),
        )

    def test_two_achieved_rows_on_distinct_observables_complete_without_an_effect(
        self,
    ) -> None:
        cycle, outcome, accounting = self.outcome(
            ("achieved", self.OWN), ("achieved", self.ACCEPTANCE)
        )
        self.assertIsNone(accounting)
        closed = cycle.cli(outcomes=(outcome,))
        self.assertEqual(
            (True, []), (closed["cycle_complete"], closed["effect_pending"])
        )

    def test_a_repeated_row_or_two_unmet_rows_for_one_finding_refuse(self) -> None:
        for rows in (
            (("achieved", self.OWN), ("achieved", self.OWN)),
            (("achieved", self.OWN), ("A", self.OWN)),
            (("A", self.OWN), ("C", self.ACCEPTANCE)),
        ):
            with self.subTest(rows=rows):
                cycle, outcome, accounting = self.outcome(*rows)
                with self.assertRaisesRegex(
                    AssertionError, "resume/outcome: duplicate measured finding"
                ):
                    cycle.cli(outcomes=(outcome,), outcome_accounting=accounting)


class DischargedCardResumeTests(CycleTestCase):
    """`resume` replays a committed discharge at the observation that omits its Source."""

    def partial_round(
        self,
        sources: dict[str, tuple[str, ...]],
        verified: frozenset[str] = frozenset(),
    ) -> Cycle:
        """Round 1: IMPL-1 and ``verified`` verified, every other card partial; O(1)."""

        verified = verified | {CARD_A}
        cycle = self.cycle(sources)
        cycle.delivery(
            1,
            {card: "verified" if card in verified else "partial" for card in sources},
            touch=tuple(f"src/{card[-1]}.py" for card in sources),
        )
        cycle.observe(
            1,
            1,
            {
                ref
                for card, refs in sources.items()
                if card not in verified
                for ref in refs
            },
        )
        cycle.commit("O(1)")
        return cycle

    def test_a_discharged_sole_source_closes_its_partial_card(self) -> None:
        cycle = self.partial_round({CARD_A: (OP_1,), CARD_B: (OP_2,)})
        before = git(cycle.root, "rev-parse", "HEAD")
        cycle.discharge(OP_2, CARD_B)
        cycle.commit("discharge OP-02 on its sole partial card")
        cycle.observe(2, 1, set())
        cycle.commit("O(2) after the discharge")

        after = cycle.cli()
        self.assertEqual(
            {
                key: after[key]
                for key in ("phase", "dirty", "verified", "repair_selection")
            },
            {
                "phase": "verify clean",
                "dirty": [],
                "verified": [CARD_A],
                "repair_selection": [],
            },
        )
        self.assertEqual(
            (after["spent_rounds"], after["next_attempt"], after["repair_invocation"]),
            (1, 2, None),
        )
        machine_, _ = cycle.resume()
        self.assertIs(
            machine_.cumulative_outcomes[CARD_B], CONTRACT.CardOutcome.PARTIAL
        )

        # The control arm: the same history at the commit before the decision.
        git(cycle.root, "checkout", "--quiet", before)
        control = cycle.cli()
        self.assertEqual(
            {key: control[key] for key in ("phase", "dirty", "repair_selection")},
            {"phase": "verify dirty", "dirty": [CARD_B], "repair_selection": [CARD_B]},
        )
        self.assertEqual(control["spent_rounds"], after["spent_rounds"])

    def test_a_partial_card_with_an_open_source_stays_dirty(self) -> None:
        cycle = self.partial_round({CARD_A: (OP_1,), CARD_B: (OP_2, OP_3)})
        cycle.discharge(OP_2, CARD_B)
        cycle.observe(2, 1, {OP_3})
        cycle.commit("discharge one of two Sources")
        result = cycle.cli()
        self.assertEqual(
            (
                result["phase"],
                result["dirty"],
                result["verified"],
                result["spent_rounds"],
            ),
            ("verify dirty", [CARD_B], [CARD_A], 1),
        )

    def test_a_discharge_naming_another_card_leaves_this_card_dirty(self) -> None:
        cycle = self.partial_round({CARD_A: (OP_1,), CARD_B: (OP_2,), CARD_C: (OP_3,)})
        cycle.discharge(OP_3, CARD_C)
        cycle.observe(2, 1, {OP_2})
        cycle.commit("discharge OP-03 on IMPL-3")
        result = cycle.cli()
        self.assertEqual(
            (result["phase"], result["dirty"], result["repair_selection"]),
            ("verify dirty", [CARD_B], [CARD_B]),
        )

    def test_a_discharge_naming_every_foreclosed_card_closes_each_of_them(
        self,
    ) -> None:
        """The measured shape: one verified card, one `failed`, one `partial`.

        One operator decision foreclosed the two unverified cards of one finding.
        The guard admits the row naming all three, and `resume` releases both
        residue cards at the first O(n) omitting the finding, keeping each outcome
        and the spent round.
        """
        cycle = self.cycle({CARD_A: (OP_2,), CARD_B: (OP_2,), CARD_C: (OP_2,)})
        cycle.delivery(
            1,
            {CARD_A: "verified", CARD_B: "failed", CARD_C: "partial"},
            touch=("src/1.py", "src/2.py", "src/3.py"),
        )
        cycle.observe(1, 1, {OP_2})
        cycle.commit("O(1)")
        before = git(cycle.root, "rev-parse", "HEAD")
        cycle.discharge(OP_2, CARD_A, CARD_B, CARD_C)
        cycle.commit("discharge OP-02 on its two foreclosed cards")
        cycle.observe(2, 1, set())
        cycle.commit("O(2) after the discharge")

        guard = subject.report_preflight._guard()
        analysis = guard.analyze(cycle.root)
        self.assertEqual(analysis.errors, [])
        self.assertNotIn(OP_2, [ref for _, ref, _ in guard.open_findings(analysis)])
        after = cycle.cli()
        self.assertEqual(
            {
                key: after[key]
                for key in ("phase", "dirty", "verified", "repair_selection")
            },
            {
                "phase": "verify clean",
                "dirty": [],
                "verified": [CARD_A],
                "repair_selection": [],
            },
        )
        self.assertEqual(after["spent_rounds"], 1)
        machine_, _ = cycle.resume()
        self.assertEqual(
            (
                machine_.cumulative_outcomes[CARD_B],
                machine_.cumulative_outcomes[CARD_C],
            ),
            (CONTRACT.CardOutcome.FAILED, CONTRACT.CardOutcome.PARTIAL),
        )

        git(cycle.root, "checkout", "--quiet", before)
        control = cycle.cli()
        self.assertEqual(
            {key: control[key] for key in ("phase", "dirty")},
            {"phase": "verify dirty", "dirty": [CARD_B, CARD_C]},
        )

        # Two planning cards: the row names the verified card beside the partial
        # one, and that card is released too.
        shared = self.partial_round(
            {CARD_A: (OP_1,), CARD_B: (OP_2,), CARD_C: (OP_2,)}, frozenset({CARD_C})
        )
        shared.discharge(OP_2, CARD_C, CARD_B)
        shared.observe(2, 1, set())
        shared.commit("discharge OP-02 on IMPL-3 and IMPL-2")
        result = shared.cli()
        self.assertEqual(
            (result["phase"], result["dirty"], result["verified"]),
            ("verify clean", [], [CARD_A, CARD_C]),
        )

    def test_a_discharge_committed_after_the_observation_closes_nothing_yet(
        self,
    ) -> None:
        cycle = self.partial_round({CARD_A: (OP_1,), CARD_B: (OP_2,)})
        cycle.observe(2, 1, set())
        cycle.commit("O(2) omits OP-02 before any decision exists")
        cycle.discharge(OP_2, CARD_B)
        cycle.commit("the decision comes later")
        self.assertEqual(cycle.cli()["dirty"], [CARD_B])
        cycle.observe(3, 1, set())
        cycle.commit("O(3) after the decision")
        self.assertEqual(
            {key: cycle.cli()[key] for key in ("phase", "dirty")},
            {"phase": "verify clean", "dirty": []},
        )

    def test_an_uncommitted_discharge_is_refused_not_admitted(self) -> None:
        cycle = self.partial_round({CARD_A: (OP_1,), CARD_B: (OP_2,)})
        cycle.discharge(OP_2, CARD_B)
        # O(2) is committed and omits OP-02, which only the untracked decision closes.
        cycle.observe(2, 1, set())
        git(cycle.root, "add", "--", "ledger.md", subject.EVIDENCE_ROOT.as_posix())
        git(cycle.root, "commit", "--quiet", "--message", "O(2) without its decision")
        with self.assertRaisesRegex(
            subject.RoundCloseError,
            "a discharged-card closure is read only from a lifecycle corpus "
            f"identical to HEAD; uncommitted: {DECISION}",
        ):
            cycle.resume()

    def test_a_shallow_clone_cannot_read_the_observation_first_write(self) -> None:
        cycle = self.partial_round({CARD_A: (OP_1,), CARD_B: (OP_2,)})
        cycle.discharge(OP_2, CARD_B)
        cycle.observe(2, 1, set())
        cycle.commit("O(2) after the discharge")
        shallow = cycle.root.parent / f"{cycle.root.name}-shallow"
        self.addCleanup(shutil.rmtree, shallow, True)
        subprocess.run(
            [
                "git",
                "clone",
                "--quiet",
                "--depth",
                "1",
                cycle.root.as_uri(),
                str(shallow),
            ],
            capture_output=True,
            check=True,
        )
        cycle.root = shallow
        cycle.ledger = shallow / "ledger.md"
        with self.assertRaisesRegex(
            subject.RoundCloseError,
            "a discharged-card closure reads first writes from the whole history; "
            "this clone is shallow",
        ):
            cycle.resume()


class DecisionCardResumeTests(CycleTestCase):
    """`docs/audits/pragmatic-review-report-v152.md#CR-01`, in every layout.

    `resume` releases a dirty card whose every Source an admitted `landed` or
    `rejected` row closed, at the first O(n) omitting them; the card keeps its
    outcome and no round is refunded.
    """

    def blocked_round(
        self, layout: type[Cycle], sources: dict[str, tuple[str, ...]]
    ) -> Cycle:
        cycle = self.cycle(sources, layout)
        cycle.delivery(
            1,
            {card: "blocked" if card == CARD_A else "not checked" for card in sources},
            touch=("src/1.py",),
        )
        cycle.observe(1, 1, {ref for refs in sources.values() for ref in refs})
        cycle.commit("O(1): IMPL-1 verified blocked")
        return cycle

    def test_a_landed_or_rejected_sole_source_releases_its_blocked_card(self) -> None:
        for layout in LAYOUTS:
            for word in ("landed", "rejected"):
                with self.subTest(layout=layout.__name__, word=word):
                    cycle = self.blocked_round(layout, {CARD_A: (OP_1,)})
                    before = git(cycle.root, "rev-parse", "HEAD")
                    cycle.decide(OP_1, word)
                    cycle.commit("decide OP-01 on its abandoned planning")
                    cycle.observe(2, 1, set())
                    cycle.commit("O(2) after the decision")
                    after = cycle.cli()
                    machine_, _ = cycle.resume()
                    self.assertEqual(
                        (
                            after["phase"],
                            after["dirty"],
                            after["repair_selection"],
                            after["spent_rounds"],
                            machine_.cumulative_outcomes[CARD_A],
                        ),
                        ("verify clean", [], [], 1, CONTRACT.CardOutcome.BLOCKED),
                    )
                    git(cycle.root, "checkout", "--quiet", before)
                    control = cycle.cli()
                    self.assertEqual(
                        (control["phase"], control["dirty"], control["spent_rounds"]),
                        ("verify dirty", [CARD_A], 1),
                    )

    def test_an_effect_branch_whose_sole_card_is_blocked_completes(self) -> None:
        """The reported shape: the EFF guide's one card verified `blocked`, then
        a decision on EFF-01 and the observation that omits it."""
        for layout in LAYOUTS:
            for word in ("landed", "rejected"):
                with self.subTest(layout=layout.__name__, word=word):
                    cycle = self.cycle({CARD_A: (OP_1,)}, layout)
                    cycle.delivery(1, {CARD_A: "verified"}, touch=("src/1.py",))
                    cycle.observe(1, 1, set())
                    cycle.commit("O(1) after the clean verification")
                    outcome, accounting = cycle.add_effect_outcome()
                    effect = f"{outcome}#EFF-01"
                    cycle.write(
                        EFFECT_GUIDE,
                        f"# Implementation guide\n\n{cycle.package}"
                        f"**Source:** `{outcome}`\n\n## Cards\n\n### IMPL-1: Card 1\n\n"
                        f"**Source:** `{effect}`\n\n#### Scope\n- Files: `src/1.py`\n\n"
                        + handoff(outcome, "planned", f"`{effect}`"),
                    )
                    cycle.commit("plan the EFF branch on one card")
                    cycle.delivery(
                        2,
                        {f"{EFFECT_GUIDE}#IMPL-1": "blocked"},
                        touch=("src/1.py",),
                        guide=EFFECT_GUIDE,
                    )
                    cycle.observe(2, 2, {effect}, EFFECT_GUIDE)
                    cycle.commit("O(2): EFF-01 held over its blocked card")
                    cycle.decide(effect, word)
                    cycle.commit("decide EFF-01 on its abandoned planning")
                    cycle.observe(3, 2, set(), EFFECT_GUIDE)
                    cycle.commit("O(3) omits EFF-01")
                    result = cycle.cli(
                        outcomes=(outcome,),
                        outcome_accounting=accounting,
                        guide=EFFECT_GUIDE,
                    )
                    self.assertEqual(
                        {
                            key: result[key]
                            for key in (
                                "phase",
                                "dirty",
                                "effect_pending",
                                "spent_rounds",
                                "cycle_complete",
                            )
                        },
                        {
                            "phase": "verify clean",
                            "dirty": [],
                            "effect_pending": [],
                            "spent_rounds": 2,
                            "cycle_complete": True,
                        },
                    )

    def test_a_partially_closed_card_stays_dirty(self) -> None:
        for layout in LAYOUTS:
            with self.subTest(layout=layout.__name__):
                cycle = self.blocked_round(layout, {CARD_A: (OP_1, OP_2)})
                cycle.decide(OP_1, "landed")
                cycle.observe(2, 1, {OP_2})
                cycle.commit("O(2): OP-01 decided, OP-02 still open")
                result = cycle.cli()
                self.assertEqual(
                    (result["phase"], result["dirty"], result["repair_selection"]),
                    ("verify dirty", [CARD_A], [CARD_A]),
                )

    def test_a_decision_committed_after_the_observation_closes_nothing_yet(
        self,
    ) -> None:
        for layout in LAYOUTS:
            with self.subTest(layout=layout.__name__):
                cycle = self.blocked_round(layout, {CARD_A: (OP_1,)})
                cycle.observe(2, 1, set())
                cycle.commit("O(2) omits OP-01 before any decision exists")
                cycle.decide(OP_1, "rejected")
                cycle.commit("the decision comes later")
                self.assertEqual(cycle.cli()["dirty"], [CARD_A])
                cycle.observe(3, 1, set())
                cycle.commit("O(3) after the decision")
                self.assertEqual(
                    {key: cycle.cli()[key] for key in ("phase", "dirty")},
                    {"phase": "verify clean", "dirty": []},
                )

    def test_a_decision_on_live_planning_stays_refused_and_releases_nothing(
        self,
    ) -> None:
        # IMPL-2 also plans OP-01 and never ran, so the planning is live.
        cycle = self.blocked_round(Cycle, {CARD_A: (OP_1,), CARD_B: (OP_1,)})
        cycle.decide(OP_1, "landed")
        cycle.commit("a decision on live planning")
        with self.assertRaisesRegex(subject.RoundCloseError, "conflicts with"):
            cycle.resume()


class UnchangedScopePredicateTests(CycleTestCase):
    """The predicate's `not checked` half reads the declared scope between two commits."""

    def test_unchanged_changed_and_partial_cards(self) -> None:
        cycle = self.cycle({CARD_A: (OP_1,), CARD_B: (OP_2,), CARD_C: (OP_3,)})
        verified_at = git(cycle.root, "rev-parse", "HEAD")
        cycle.write("src/unrelated.py", "outside every declared scope\n")
        unrelated = cycle.commit("a change outside every declared scope")
        cycle.write("src/1.py", "changed\n")
        changed = cycle.commit("a change inside IMPL-1's declared scope")
        guide_text = (cycle.root / GUIDE).read_text(encoding="utf-8")
        rows = {CARD_A: "not checked", CARD_B: "not checked", CARD_C: "not checked"}
        cumulative = {
            CARD_A: CONTRACT.CardOutcome.VERIFIED,
            CARD_B: CONTRACT.CardOutcome.VERIFIED,
            CARD_C: CONTRACT.CardOutcome.PARTIAL,
        }
        last_verified = {
            CARD_A: (VERIFY_1, verified_at),
            CARD_B: (VERIFY_1, verified_at),
        }

        def admitted(measured: str | None, latest: Any = last_verified) -> list[str]:
            return [
                row.card
                for row in subject._unchanged_scope_evidence(
                    CONTRACT,
                    cycle.root,
                    guide_text,
                    VERIFY_2,
                    measured,
                    rows,
                    cumulative,
                    latest,
                )
            ]

        self.assertEqual(admitted(unrelated), [CARD_A, CARD_B])
        self.assertEqual(admitted(changed), [CARD_B])
        # No named measured commit, or one Git cannot read, admits nothing.
        self.assertEqual(admitted(None), [])
        self.assertEqual(admitted("f" * 40), [])
        self.assertEqual(admitted(unrelated, {CARD_A: (VERIFY_1, None)}), [])


class ScopedNotCheckedResumeTests(CycleTestCase):
    """Scoped admission and resume's replay admit an unchanged `not checked` card."""

    def repaired(self, *, touch: tuple[str, ...]) -> Cycle:
        """Round 1 verifies IMPL-1; round 2 repairs IMPL-2 and abstains on IMPL-1."""

        cycle = self.cycle({CARD_A: (OP_1,), CARD_B: (OP_2,)})
        cycle.delivery(
            1, {CARD_A: "verified", CARD_B: "partial"}, touch=("src/1.py", "src/2.py")
        )
        cycle.observe(1, 1, {OP_2})
        cycle.commit("O(1)")
        cycle.delivery(2, {CARD_A: "not checked", CARD_B: "verified"}, touch=touch)
        cycle.observe(2, 2, set())
        cycle.commit("O(2)")
        return cycle

    def begin(self, machine_: Any, cycle: Cycle) -> Any:
        return machine_.begin_scoped_outcome(
            source_report=SOURCE,
            verification_report=cycle.head,
            measurement_commit=git(cycle.root, "rev-parse", "HEAD"),
            outcome_report=SCOPED,
            finding_refs=frozenset({OP_1}),
            card_sources={CARD_A: frozenset({OP_1}), CARD_B: frozenset({OP_2})},
        )

    def scoped_report(self, cycle: Cycle, measured: str) -> str:
        return (
            "# Outcome Review\n\n## Review moment\n"
            "- **Date:** 2026-01-01 16:00:00\n- **Branch:** main\n"
            f"- **Commit:** `{measured}` — measured tree\n"
            f"- **Source report:** `{SOURCE}`\n- **Mode:** scoped\n"
            f"- **Verification report:** `{cycle.head}`\n"
            "- **Closing report:** none — scoped\n"
            f"- **Guide:** `{GUIDE}`\n- **Scoped findings:** `{OP_1}`\n"
            f"- **Scoped card evidence:** `{OP_1}` → `{CARD_A}` verified by `{VERIFY_1}`, "
            f"`not checked` in `{cycle.head}` with Files: `src/1.py` unchanged; "
            "New files: none\n"
            "- **Reviewer:** fixture\n\n## Measurements\n\n"
            "| Finding | Class | Observable | Value at emission | Value now | Read how |\n"
            "|---|---|---|---|---|---|\n"
            f"| `{OP_1}` | achieved | product marker | absent | present | independent fixture read |\n"
            + Cycle.admission("scoped-outcome", measured)
            + handoff(SOURCE, "reviewed", "none")
        )

    def test_a_cumulatively_verified_card_over_an_unchanged_scope_is_admitted_and_replayed(
        self,
    ) -> None:
        cycle = self.repaired(touch=("src/2.py",))
        machine_, _ = cycle.resume()
        admission = self.begin(copy.deepcopy(machine_), cycle)
        self.assertEqual([row.card for row in admission.unchanged_scope], [CARD_A])
        self.assertEqual(machine_.unchanged_scope_cards, frozenset({CARD_A}))
        # The committed scoped outcome that admission produced replays in resume.
        measured = git(cycle.root, "rev-parse", "HEAD")
        cycle.write(SCOPED, self.scoped_report(cycle, measured))
        cycle.commit("publish the scoped outcome")
        replayed, result = cycle.resume(
            outcomes=[SCOPED],
            outcome_accounting={
                "schema": "outcome-entering-ref-accounting-v1",
                "rows": [],
            },
        )
        self.assertEqual(result["replayed_outcomes"], [SCOPED])
        self.assertEqual(
            [
                (row.admission.outcome_report, row.achieved_refs)
                for row in replayed.scoped_outcomes
            ],
            [(SCOPED, frozenset({OP_1}))],
        )

    def test_a_not_checked_card_whose_declared_scope_changed_is_refused(self) -> None:
        cycle = self.repaired(touch=("src/1.py", "src/2.py"))
        machine_, _ = cycle.resume()
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation,
            f"scoped finding blocked by {CARD_A}: not checked",
        ):
            self.begin(machine_, cycle)
        self.assertEqual(machine_.unchanged_scope_cards, frozenset())
        # Resume's replay of a committed scoped report reads the same evidence.
        cycle.write(
            SCOPED, self.scoped_report(cycle, git(cycle.root, "rev-parse", "HEAD"))
        )
        cycle.commit("publish a scoped outcome over a changed scope")
        with self.assertRaisesRegex(
            subject.RoundCloseError,
            f"scoped card evidence does not prove {CARD_A} verified in declared scope",
        ):
            cycle.resume(
                outcomes=[SCOPED],
                outcome_accounting={
                    "schema": "outcome-entering-ref-accounting-v1",
                    "rows": [],
                },
            )

    # --- a zero-padded guide (pragmatic-review-report-v11.md#CR-03) --------------

    CLOSING = "docs/audits/outcome-review-source-20260101-1700.md"
    #: How the scoped report's inline evidence names IMPL-1's declared scope.
    NAMED_SCOPE = " with Files: `src/1.py` unchanged; New files: none"

    @staticmethod
    def zero_padded() -> Any:
        """Spell both cards `IMPL-0n`, as a zero-padded guide does.

        Every helper here reads `CARD_A` and `CARD_B` when it runs, so the guide's
        headings, both reports' rows and the scoped evidence all carry that spelling,
        while `round_evidence.card_sections` keys the card bodies `IMPL-n`.
        """

        return mock.patch.multiple(
            sys.modules[__name__], CARD_A=f"{GUIDE}#IMPL-01", CARD_B=f"{GUIDE}#IMPL-02"
        )

    @staticmethod
    def replay(cycle: Cycle, *outcomes: str) -> dict[str, Any]:
        _, result = cycle.resume(
            outcomes=list(outcomes),
            outcome_accounting={
                "schema": "outcome-entering-ref-accounting-v1",
                "rows": [],
            },
        )
        return result

    def closing_report(self, cycle: Cycle, measured: str, scope: str) -> str:
        """A closing outcome measuring OP-02 and reusing the scoped OP-01."""

        return (
            f"# Outcome review\n\n**Source report:** `{SOURCE}`\n"
            f"**Closing report:** `{cycle.head}`\n**Mode:** closing\n\n"
            "## Measurements\n\n"
            "| Finding | Class | Observable | Value at emission | Value now | Read how |\n"
            "|---|---|---|---|---|---|\n"
            f"| `{OP_2}` | achieved | product marker | absent | present | independent fixture read |\n"
            "\n## Reused scoped achievements (closing only)\n\n"
            "| Finding | Scoped report | Named measured commit | "
            "Covering cards and declared scope | Scope-change evidence |\n"
            "|---|---|---|---|---|\n"
            f"| `{OP_1}` | `{SCOPED}` | `{measured}` | `{CARD_A}` {scope} | "
            "no declared scope changes since the named measured commit |\n"
            + Cycle.admission("closing-outcome", measured)
            + handoff(SOURCE, "achieved", "none")
        )

    def test_a_zero_padded_guide_scoped_replay_reads_the_cards_declared_scope(
        self,
    ) -> None:
        with self.zero_padded():
            for names_scope in (True, False):
                cycle = self.repaired(touch=("src/2.py",))
                machine_, _ = cycle.resume()
                self.assertEqual(machine_.unchanged_scope_cards, frozenset({CARD_A}))
                text = self.scoped_report(cycle, git(cycle.root, "rev-parse", "HEAD"))
                if not names_scope:
                    text = text.replace(
                        self.NAMED_SCOPE, " with its declared scope unchanged"
                    )
                cycle.write(SCOPED, text)
                cycle.commit("publish the scoped outcome")
                if names_scope:
                    self.assertEqual(
                        self.replay(cycle, SCOPED)["replayed_outcomes"], [SCOPED]
                    )
                    continue
                with self.assertRaisesRegex(
                    subject.RoundCloseError,
                    f"scoped card evidence does not prove {CARD_A} verified in declared scope",
                ):
                    self.replay(cycle, SCOPED)

    def test_a_zero_padded_guide_closing_reuse_reads_the_cards_declared_scope(
        self,
    ) -> None:
        with self.zero_padded():
            for names_scope in (True, False):
                scope = (
                    "Files: `src/1.py`; New files: none"
                    if names_scope
                    else "with its declared scope unchanged"
                )
                cycle = self.repaired(touch=("src/2.py",))
                # Measured where the closing verification landed, so closing reuses it.
                measured = git(cycle.root, "log", "-1", "--format=%H", "--", cycle.head)
                cycle.write(SCOPED, self.scoped_report(cycle, measured))
                cycle.commit("publish the scoped outcome")
                cycle.write(self.CLOSING, self.closing_report(cycle, measured, scope))
                cycle.commit("publish the closing outcome")
                if names_scope:
                    self.assertEqual(
                        self.replay(cycle, SCOPED, self.CLOSING)["replayed_outcomes"],
                        [SCOPED, self.CLOSING],
                    )
                    continue
                with self.assertRaisesRegex(
                    subject.RoundCloseError,
                    "reused scoped evidence differs from its admitted report",
                ):
                    self.replay(cycle, SCOPED, self.CLOSING)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
