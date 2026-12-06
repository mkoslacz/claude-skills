from __future__ import annotations

import ast
import copy
import hashlib
import importlib.util
import inspect
import re
import sys
import tempfile
import types
import unittest
from dataclasses import replace
from pathlib import Path, PurePosixPath
from unittest.mock import patch

from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tests.test_skill_behaviour import (
    CONDITION_MARKERS,
    invocation_files,
    mandatory_references,
    skill_files,
)
from tools.round_evidence import card_scope_paths, card_sections, git, outside_ownership
from tools.tier_honouring import normalise_card
from tools.worker_terminal_record import git_changed_paths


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
TERMINAL_HEAD_COMMIT = "1" * 40
TERMINAL_GOAL_DIGEST = "9" * 64
TERMINAL_PARENT_CYCLE = "docs/impl-guides/review-cycle-parent.md"
TERMINAL_BUSINESS_CRITERIA = ("BC-1", "BC-2")
CARD_A = f"{GUIDE}#IMPL-01"
CARD_B = f"{GUIDE}#IMPL-02"
CARDS = frozenset({CARD_A, CARD_B})
IMPL_1 = "docs/impl-guides/guide-impl-report-20260808-1200.md"
VERIFY_1 = "docs/impl-guides/guide-verify-report-20260808-1201.md"
IMPL_2 = "docs/impl-guides/guide-impl-report-20260808-1202.md"
VERIFY_2 = "docs/impl-guides/guide-verify-report-20260808-1203.md"
CHECKS = CONTRACT.GlobalChecks(True, True, True)
FULL_OPENING = "docs/audits/code-review-report-v8.md"
FULL_OPENING_CR = f"{FULL_OPENING}#CR-01"
ORIGIN_GUIDE_CARD = (
    "docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-"
    "semantics-impl-guide-20260808-2137.md#IMPL-02"
)
REFERENCE = ROOT / "references" / "prototype-delivery-phase-machine.md"
REVIEW_CYCLE_SKILL = ROOT / "review-cycle" / "SKILL.md"
DIVERGENT_LEDGER_DISPATCH = ROOT / "references" / "divergent-ledger-dispatch.md"
GOAL_LOOP_REFERENCE = ROOT / "references" / "goal-loop.md"
START_IMPL_SKILL = ROOT / "start-impl" / "SKILL.md"
IMPL_GUIDE_SKILL = ROOT / "impl-guide" / "SKILL.md"
WORKER_PROTOCOL = ROOT / "references" / "worker-execution-protocol.md"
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
    "pending_implementation_attempt",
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
    "severity_floor",
    "delivery_round",
)

FORWARD_ROOT_A = (
    "docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md"
)
FORWARD_ROOT_B = (
    "docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md"
)
FORWARD_ENTRY_PROJECTION = "docs/audits/merged-review-v2.md"
FORWARD_GUIDE = "docs/impl-guides/forward-seven-source-guide.md"
FORWARD_INITIAL_IMPL = (
    "docs/impl-guides/forward-seven-source-guide-impl-report-20260808-1300.md"
)
FORWARD_INITIAL_VERIFY = (
    "docs/impl-guides/forward-seven-source-guide-verify-report-20260808-1301.md"
)
FORWARD_REPAIR_IMPL = (
    "docs/impl-guides/forward-seven-source-guide-impl-report-20260808-1302.md"
)
FORWARD_REPAIR_VERIFY = (
    "docs/impl-guides/forward-seven-source-guide-verify-report-20260808-1303.md"
)
FORWARD_TARGET_REFS = frozenset(
    {
        *(f"{FORWARD_ROOT_A}#OP-0{number}" for number in range(1, 6)),
        *(f"{FORWARD_ROOT_B}#OP-0{number}" for number in range(1, 3)),
    }
)
FORWARD_INITIAL_CARDS = frozenset(
    f"{FORWARD_GUIDE}#IMPL-{number:02d}" for number in range(1, 8)
)
FORWARD_INTERFACE_CARDS = frozenset(
    {
        f"{FORWARD_GUIDE}#IMPL-02",
        f"{FORWARD_GUIDE}#IMPL-03",
    }
)

CYCLE_A_PARENT = "docs/impl-guides/review-cycle-delivery-20260818-2235.md"
CYCLE_A_GOAL = "docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md"
CYCLE_A_FIRST_GUIDE = (
    "docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md"
)
CYCLE_A_RESUME_GUIDE = "docs/impl-guides/session-learnings-impl-guide-20260819-1620.md"
CYCLE_A_ROOTS = (
    "docs/audits/operator-findings-20260819-1230-session-waste.md",
    "docs/audits/operator-findings-20260819-1440-session-learnings-skills.md",
)
CYCLE_A_TARGET_FINDINGS = frozenset(
    {
        *(f"{CYCLE_A_ROOTS[0]}#OP-{number:02d}" for number in range(1, 18)),
        *(f"{CYCLE_A_ROOTS[1]}#OP-{number:02d}" for number in range(1, 3)),
    }
)
CYCLE_A_CARDS = frozenset(
    f"{CYCLE_A_RESUME_GUIDE}#IMPL-{number:02d}" for number in range(1, 20)
)
CYCLE_A_PREDECESSOR_ROWS = (
    (
        CYCLE_A_FIRST_GUIDE,
        "docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-impl-report-20260819-0109.md",
        "docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md",
        "143e0e28d91bf33da782fc5c2ea672fec3602e07",
        None,
    ),
    (
        "docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md",
        "docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-impl-report-20260819-0402.md",
        "docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0450.md",
        "dcc014d56935e993efd04970e7b496a19a20d18e",
        None,
    ),
    (
        "docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md",
        "docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-impl-report-20260819-0618.md",
        "docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0700.md",
        "10cec824f949e45da98cbeebfb8b89c89c611444",
        "docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0450.md",
    ),
    (
        "docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md",
        "docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528-impl-report-20260819-0618.md",
        "docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528-verify-report-20260819-0645.md",
        "00f06aa66f0ae0b8cb7ea72a8546f2564089b5bd",
        None,
    ),
    (
        "docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723.md",
        "docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723-impl-report-20260819-0840.md",
        "docs/impl-guides/v11-v12-backlog-iv3-impl-guide-20260819-0723-verify-report-20260819-0902.md",
        "a02f7c50c875145e6e5e2788f86a2a3006220f5e",
        None,
    ),
    (
        "docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md",
        "docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-impl-report-20260819-1630.md",
        "docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-verify-report-20260819-1707.md",
        "179c30b739cf71bffcdbdffd338fdb1695db4ab4",
        None,
    ),
)


def terminal_package_context(
    contract: object,
    *,
    first_guide: str = GUIDE,
    entry_guide: str | None = None,
    goal_doc: str | None = None,
    goal_sha256: str = TERMINAL_GOAL_DIGEST,
    parent_cycle: str = TERMINAL_PARENT_CYCLE,
    severity_floor: object | None = None,
    start_profile: str = "promoted",
    business_criterion_ids: tuple[str, ...] = TERMINAL_BUSINESS_CRITERIA,
) -> object:
    exact_goal = (
        goal_doc
        if goal_doc is not None
        else f"{first_guide.removesuffix('.md')}-goal.md"
    )
    return contract.TerminalPackageContext(
        goal_doc=exact_goal,
        goal_sha256=goal_sha256,
        first_guide=first_guide,
        parent_cycle=parent_cycle,
        entry_guide=entry_guide if entry_guide is not None else first_guide,
        severity_floor=(
            contract.SeverityFloor.MEDIUM if severity_floor is None else severity_floor
        ),
        start_profile=start_profile,
        business_criterion_ids=business_criterion_ids,
    )


def cycle_a_package_identity(
    contract: object,
    *,
    parent_cycle: str = CYCLE_A_PARENT,
) -> object:
    return contract.ContinuationPackageIdentity(
        goal_doc=CYCLE_A_GOAL,
        goal_sha256=TERMINAL_GOAL_DIGEST,
        first_guide=CYCLE_A_FIRST_GUIDE,
        parent_cycle=parent_cycle,
        severity_floor=contract.SeverityFloor.MEDIUM,
        start_profile="default",
        business_criterion_ids=TERMINAL_BUSINESS_CRITERIA,
    )


def cycle_a_predecessor_attempts(
    contract: object,
    *,
    package_identity: object | None = None,
) -> tuple[object, ...]:
    identity = (
        package_identity
        if package_identity is not None
        else cycle_a_package_identity(contract)
    )
    return tuple(
        contract.FrozenPredecessorAttempt(
            delivery_round=number,
            guide=guide,
            implementation_report=implementation_report,
            implementation_guide=guide,
            implementation_order=number,
            verification_report=verification_report,
            verification_guide=guide,
            verification_implementation_order=number,
            verification_report_commit=verification_commit,
            previous_verification_report=previous,
            package_identity=identity,
        )
        for number, (
            guide,
            implementation_report,
            verification_report,
            verification_commit,
            previous,
        ) in enumerate(CYCLE_A_PREDECESSOR_ROWS, start=1)
    )


def cycle_a_resume_scope(
    contract: object,
    *,
    package_identity: object | None = None,
    resume_guide: str = CYCLE_A_RESUME_GUIDE,
    resume_roots: tuple[str, ...] = CYCLE_A_ROOTS,
    active_round_bound: int = 12,
    resume_cards: frozenset[str] = CYCLE_A_CARDS,
    target_findings: frozenset[str] = CYCLE_A_TARGET_FINDINGS,
) -> object:
    identity = (
        package_identity
        if package_identity is not None
        else cycle_a_package_identity(contract)
    )
    return contract.ContinuationResumeScope(
        package_identity=identity,
        resume_guide=resume_guide,
        resume_roots=resume_roots,
        active_round_bound=active_round_bound,
        resume_cards=resume_cards,
        target_findings=target_findings,
    )


def cycle_a_continuation_evidence(
    contract: object,
    *,
    resume_scope: object | None = None,
    predecessor_attempts: tuple[object, ...] | None = None,
) -> object:
    scope = resume_scope if resume_scope is not None else cycle_a_resume_scope(contract)
    attempts = (
        predecessor_attempts
        if predecessor_attempts is not None
        else cycle_a_predecessor_attempts(
            contract,
            package_identity=scope.package_identity,
        )
    )
    return contract.ContinuationRehydrationEvidence(
        resume_scope=scope,
        predecessor_attempts=attempts,
    )


def continuation_terminal_context(contract: object, scope: object) -> object:
    identity = scope.package_identity
    return terminal_package_context(
        contract,
        first_guide=identity.first_guide,
        entry_guide=scope.resume_guide,
        goal_doc=identity.goal_doc,
        goal_sha256=identity.goal_sha256,
        parent_cycle=identity.parent_cycle,
        severity_floor=identity.severity_floor,
        start_profile=identity.start_profile,
        business_criterion_ids=identity.business_criterion_ids,
    )


def cycle_a_bootstrap(
    contract: object,
    *,
    target_open_refs: frozenset[str] = CYCLE_A_TARGET_FINDINGS,
    global_open_set: frozenset[str] = CYCLE_A_TARGET_FINDINGS,
    round_bound: int = 12,
) -> object:
    return contract.PhasePointers(
        entry_projection=None,
        root_sources=CYCLE_A_ROOTS,
        work_source=CYCLE_A_ROOTS[0],
        effect_source=None,
        closure_guide=CYCLE_A_FIRST_GUIDE,
        current_guide=CYCLE_A_RESUME_GUIDE,
        outcome_pending=CYCLE_A_ROOTS,
        target_open_refs=target_open_refs,
        global_open_set=global_open_set,
        target_subset=target_open_refs,
        severity_floor=contract.SeverityFloor.MEDIUM,
        round_bound=round_bound,
    )


def cycle_a_machine(
    contract: object,
    *,
    evidence: object | None = None,
    resume_scope: object | None = None,
    bootstrap: object | None = None,
    terminal_context: object | None = None,
) -> object:
    scope = resume_scope if resume_scope is not None else cycle_a_resume_scope(contract)
    return contract.DeliveryPhaseMachine.rehydrate_continuation(
        bootstrap_pointers=(
            bootstrap if bootstrap is not None else cycle_a_bootstrap(contract)
        ),
        resume_scope=scope,
        evidence=(
            evidence
            if evidence is not None
            else cycle_a_continuation_evidence(contract, resume_scope=scope)
        ),
        terminal_context=(
            terminal_context
            if terminal_context is not None
            else continuation_terminal_context(contract, scope)
        ),
    )


def machine(
    *,
    round_bound: int = 5,
    terminal_context: object | None = None,
) -> object:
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
            round_bound=round_bound,
        ),
        target_cards=CARDS,
        target_findings=frozenset({SOURCE_OP_01}),
        terminal_context=(
            terminal_context
            if terminal_context is not None
            else terminal_package_context(CONTRACT)
        ),
    )


def implementation(
    report: str,
    order: int,
    cards: frozenset[str],
    feedback: str | None = None,
    *,
    guide: str = GUIDE,
) -> object:
    return CONTRACT.ImplementationEvidence(
        report=report,
        guide=guide,
        order=order,
        attempted_cards=cards,
        feedback_verification=feedback,
    )


def admit_and_accept_implementation(
    subject: object,
    evidence: object,
    *,
    changed_declared_scope: frozenset[str] = frozenset(),
) -> object:
    """Model the required pre-start admission followed by report acceptance."""

    handover = subject.begin_implementation_attempt(
        guide=evidence.guide,
        attempted_cards=evidence.attempted_cards,
        changed_declared_scope=changed_declared_scope,
    )
    if handover is not None:
        return handover
    return CONTRACT.DeliveryPhaseMachine.accept_implementation(subject, evidence)


def verification(
    *,
    report: str,
    implementation_report: str,
    implementation_order: int,
    previous: str | None,
    outcomes: dict[str, str],
    target_ivs: dict[str, frozenset[str]] | None = None,
    checks: object = CHECKS,
    guide: str = GUIDE,
    holistic_ivs: frozenset[str] = frozenset(),
) -> object:
    return CONTRACT.VerificationEvidence(
        report=report,
        guide=guide,
        implementation_report=implementation_report,
        implementation_order=implementation_order,
        previous_verification_report=previous,
        outcomes=outcomes,
        target_open_ivs=target_ivs or {},
        holistic_ivs=holistic_ivs,
        global_checks=checks,
    )


def target_iv_replan_evidence(
    contract: object,
    *,
    guide: str,
    source_reports: frozenset[str] | set[str] | tuple[str, ...],
    card_sources: dict[str, frozenset[str] | set[str] | tuple[str, ...]],
    direct_origin_provenance: object | None = None,
    carried_provenance: object | None = None,
    recarried_provenance: object | None = None,
) -> object:
    """Build the immutable facts a caller derives from one IV guide's Markdown."""

    return contract.TargetIVReplanEvidence(
        guide=guide,
        source_reports=source_reports,
        card_sources=card_sources,
        direct_origin_provenance=direct_origin_provenance,
        carried_provenance=carried_provenance,
        recarried_provenance=recarried_provenance,
    )


def admit_effect_guide(
    subject: object,
    *,
    guide: str,
    target_cards: frozenset[str],
    invocation_interface_cards: frozenset[str],
    card_sources: dict[str, frozenset[str]] | None = None,
) -> object:
    """Model Markdown-derived EFF guide evidence for the current queue head."""

    batch = subject.outcomes.effect_pending[0]
    exact_sources = (
        card_sources
        if card_sources is not None
        else {card: frozenset(batch.refs) for card in target_cards}
    )
    return subject.accept_effect_guide(
        evidence=CONTRACT.EffectReplanEvidence(
            guide=guide,
            source_report=batch.source_report,
            card_sources=exact_sources,
        ),
        target_cards=target_cards,
        invocation_interface_cards=invocation_interface_cards,
    )


def dirty_target_iv_subject(
    contract: object,
    *,
    chain_head: str,
    target_ivs: dict[str, frozenset[str]],
) -> object:
    """Reach a recorded dirty IV boundary in either the real or a mutant oracle."""

    subject = contract.DeliveryPhaseMachine(
        pointers=contract.PhasePointers(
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
        terminal_context=terminal_package_context(contract),
    )
    initial = contract.ImplementationEvidence(
        report=IMPL_1,
        guide=GUIDE,
        order=1,
        attempted_cards=CARDS,
    )
    if (
        subject.begin_implementation_attempt(guide=GUIDE, attempted_cards=CARDS)
        is not None
    ):
        raise AssertionError("initial target-IV setup unexpectedly hit a terminal gate")
    subject.accept_implementation(initial)
    subject.accept_verification(
        contract.VerificationEvidence(
            report=chain_head,
            guide=GUIDE,
            implementation_report=IMPL_1,
            implementation_order=1,
            previous_verification_report=None,
            outcomes={CARD_A: "verified", CARD_B: "verified"},
            target_open_ivs=target_ivs,
            global_checks=contract.GlobalChecks(True, True, True),
        )
    )
    target_refs = frozenset(target_ivs)
    handover = subject.record_iteration(
        contract.IterationSnapshot.derive(
            iteration=1,
            previous_open=frozenset({SOURCE_OP_01}),
            current_open=target_refs,
            target_subset=target_refs,
        ),
        entering_ref_accounting=tuple(
            contract.EnteringRefAccounting(
                ref=target_iv,
                subject="target-IV replan admission",
                prior_cycle_count=1,
                current_cycle_cost=2,
            )
            for target_iv in sorted(target_refs)
        ),
    )
    if handover is not None:
        raise AssertionError("target-IV setup unexpectedly hit a terminal gate")
    return subject


def direct_origin_target_iv_subject(
    contract: object,
    *,
    chain_head: str = ("docs/impl-guides/direct-origin-verify-report-20260809-0300.md"),
) -> tuple[object, str, str]:
    """Reach a first direct IV with its original OP still open and targeted."""

    target_iv = f"{chain_head}#IV-01"
    subject = contract.DeliveryPhaseMachine(
        pointers=contract.PhasePointers(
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
        terminal_context=terminal_package_context(contract),
    )
    if (
        subject.begin_implementation_attempt(guide=GUIDE, attempted_cards=CARDS)
        is not None
    ):
        raise AssertionError("direct-origin setup unexpectedly hit a terminal gate")
    subject.accept_implementation(
        contract.ImplementationEvidence(
            report=IMPL_1,
            guide=GUIDE,
            order=1,
            attempted_cards=CARDS,
        )
    )
    subject.accept_verification(
        contract.VerificationEvidence(
            report=chain_head,
            guide=GUIDE,
            implementation_report=IMPL_1,
            implementation_order=1,
            previous_verification_report=None,
            outcomes={CARD_A: "verified", CARD_B: "verified"},
            target_open_ivs={target_iv: frozenset({CARD_B})},
            global_checks=contract.GlobalChecks(True, True, True),
        )
    )
    exact_open = frozenset({SOURCE_OP_01, target_iv})
    handover = subject.record_iteration(
        contract.IterationSnapshot.derive(
            iteration=1,
            previous_open=frozenset({SOURCE_OP_01}),
            current_open=exact_open,
            target_subset=exact_open,
        ),
        entering_ref_accounting=(
            contract.EnteringRefAccounting(
                ref=target_iv,
                subject="direct target-IV origin closure",
                prior_cycle_count=1,
                current_cycle_cost=2,
            ),
        ),
    )
    if handover is not None:
        raise AssertionError("direct-origin setup unexpectedly hit a terminal gate")
    return subject, chain_head, target_iv


def carried_target_iv_subject(
    contract: object,
    *,
    predecessor_report: str = (
        "docs/impl-guides/carried-predecessor-verify-report-20260808-2311.md"
    ),
    current_report: str = (
        "docs/impl-guides/carried-current-verify-report-20260808-2313.md"
    ),
) -> tuple[object, str, str, str, str]:
    """Reach a true current-IV → predecessor-IV chain, not a forged snapshot.

    The first IV replan is the existing direct-only route.  Its fresh dirty
    verification then emits the current IV while retaining the predecessor as
    the active target finding and exact work source.  The next guide can prove
    that relationship only by reading these committed-Markdown-derived facts.
    """

    predecessor_iv = f"{predecessor_report}#IV-01"
    intermediate_guide = "docs/impl-guides/carried-predecessor-iv-guide.md"
    intermediate_card = f"{intermediate_guide}#IMPL-01"
    intermediate_impl = (
        "docs/impl-guides/carried-predecessor-iv-impl-report-20260808-2312.md"
    )
    current_iv = f"{current_report}#IV-01"

    subject = contract.DeliveryPhaseMachine(
        pointers=contract.PhasePointers(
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
        terminal_context=terminal_package_context(contract),
    )
    initial = contract.ImplementationEvidence(
        report=IMPL_1,
        guide=GUIDE,
        order=1,
        attempted_cards=CARDS,
    )
    if (
        subject.begin_implementation_attempt(guide=GUIDE, attempted_cards=CARDS)
        is not None
    ):
        raise AssertionError("carried target-IV setup unexpectedly hit a terminal gate")
    subject.accept_implementation(initial)
    subject.accept_verification(
        contract.VerificationEvidence(
            report=predecessor_report,
            guide=GUIDE,
            implementation_report=IMPL_1,
            implementation_order=1,
            previous_verification_report=None,
            outcomes={CARD_A: "verified", CARD_B: "verified"},
            target_open_ivs={predecessor_iv: frozenset({CARD_A})},
            global_checks=contract.GlobalChecks(True, True, True),
        )
    )
    if (
        subject.record_iteration(
            contract.IterationSnapshot.derive(
                iteration=1,
                previous_open=frozenset({SOURCE_OP_01}),
                current_open=frozenset({predecessor_iv}),
                target_subset=frozenset({predecessor_iv}),
            ),
            entering_ref_accounting=(
                contract.EnteringRefAccounting(
                    ref=predecessor_iv,
                    subject="carried target-IV predecessor",
                    prior_cycle_count=0,
                    current_cycle_cost=1,
                ),
            ),
        )
        is not None
    ):
        raise AssertionError("carried predecessor unexpectedly hit a terminal gate")
    subject.accept_target_iv_guide(
        evidence=target_iv_replan_evidence(
            contract,
            guide=intermediate_guide,
            source_reports=frozenset({predecessor_report}),
            card_sources={intermediate_card: frozenset({predecessor_iv})},
        ),
        target_cards=frozenset({intermediate_card}),
        invocation_interface_cards=frozenset(),
    )
    if (
        subject.begin_implementation_attempt(
            guide=intermediate_guide,
            attempted_cards=frozenset({intermediate_card}),
        )
        is not None
    ):
        raise AssertionError("intermediate carried-IV attempt unexpectedly blocked")
    subject.accept_implementation(
        contract.ImplementationEvidence(
            report=intermediate_impl,
            guide=intermediate_guide,
            order=1,
            attempted_cards=frozenset({intermediate_card}),
        )
    )
    subject.accept_verification(
        contract.VerificationEvidence(
            report=current_report,
            guide=intermediate_guide,
            implementation_report=intermediate_impl,
            implementation_order=1,
            previous_verification_report=None,
            outcomes={intermediate_card: "verified"},
            target_open_ivs={current_iv: frozenset({intermediate_card})},
            global_checks=contract.GlobalChecks(True, True, True),
        )
    )
    if (
        subject.record_iteration(
            contract.IterationSnapshot.derive(
                iteration=2,
                previous_open=frozenset({predecessor_iv}),
                current_open=frozenset({predecessor_iv, current_iv}),
                target_subset=frozenset({predecessor_iv, current_iv}),
            ),
            entering_ref_accounting=(
                contract.EnteringRefAccounting(
                    ref=current_iv,
                    subject="current carried target-IV",
                    prior_cycle_count=1,
                    current_cycle_cost=2,
                ),
            ),
        )
        is not None
    ):
        raise AssertionError("current carried IV unexpectedly hit a terminal gate")
    return subject, predecessor_report, predecessor_iv, current_report, current_iv


SCOPED_CARRIED_ADMISSION_READING_COMMAND = (
    "python3 -B -c 'import json; from tests.test_review_cycle_phase_contract import "
    "scoped_carried_admission_reading; "
    "print(json.dumps(scoped_carried_admission_reading(), sort_keys=True))'"
)


def scoped_carried_admission_reading() -> dict[str, object]:
    """Read the carried admission repaired for the immutable IV and current EFF.

    Subject: `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md#IV-01`.
    Effect: `docs/audits/outcome-review-scoped-outcome-verify-report-20260917-1313-20260917-1825.md#EFF-01`.
    Run `SCOPED_CARRIED_ADMISSION_READING_COMMAND`. `admission-complete` means
    the returned admission retains current IV, predecessor IV, and canonical OP;
    `admission-incomplete` exposes its actual deficient mapping; `refusal` means
    only the final scoped-admission call raised the production `ScopeViolation`.
    """

    subject, predecessor_report, predecessor_iv, current_report, current_iv = (
        carried_target_iv_subject(CONTRACT)
    )
    guide = "docs/impl-guides/carried-current-iv-guide.md"
    card = f"{guide}#IMPL-01"
    canonical_op = "docs/audits/carried-canonical-op.md#OP-01"
    required_mapping = {card: frozenset({current_iv, predecessor_iv, canonical_op})}
    provenance = CONTRACT.CarriedTargetIVProvenance(
        current_head=current_report,
        direct_current_iv=current_iv,
        predecessor_report=predecessor_report,
        current_head_predecessor_reports=frozenset({predecessor_report}),
        carried_predecessor_iv=predecessor_iv,
        canonical_op=canonical_op,
        canonical_op_parents=frozenset({current_iv}),
    )
    subject.accept_target_iv_guide(
        evidence=CONTRACT.TargetIVReplanEvidence(
            guide=guide,
            source_reports=frozenset({current_report}),
            card_sources=required_mapping,
            carried_provenance=provenance,
        ),
        target_cards=frozenset({card}),
        invocation_interface_cards=frozenset(),
    )
    implementation_report = "docs/impl-guides/carried-current-iv-impl-report-3.md"
    verification_report = "docs/impl-guides/carried-current-iv-verify-report-3.md"
    admit_and_accept_implementation(
        subject,
        implementation(implementation_report, 1, frozenset({card}), guide=guide),
    )
    subject.accept_verification(
        verification(
            report=verification_report,
            implementation_report=implementation_report,
            implementation_order=1,
            previous=None,
            outcomes={card: "verified"},
            guide=guide,
        )
    )

    try:
        admission = subject.begin_scoped_outcome(
            source_report=current_report,
            verification_report=verification_report,
            measurement_commit="a" * 40,
            outcome_report="docs/audits/scoped-carried.md",
            finding_refs=frozenset({current_iv}),
            card_sources=required_mapping,
        )
    except CONTRACT.ScopeViolation as error:
        return {
            "admitted": False,
            "complete_provenance": None,
            "observation": "refusal",
            "refusal": str(error),
            "violation": type(error).__name__,
        }

    returned_mapping = dict(admission.card_sources)
    complete_provenance = returned_mapping == required_mapping
    return {
        "admitted": True,
        "card_sources": {
            card_ref: sorted(source_refs)
            for card_ref, source_refs in sorted(returned_mapping.items())
        },
        "complete_provenance": complete_provenance,
        "finding_refs": sorted(admission.finding_refs),
        "observation": (
            "admission-complete" if complete_provenance else "admission-incomplete"
        ),
    }


def recarried_target_iv_subject(
    contract: object,
) -> tuple[object, str, str, str, str, str, str, str, str]:
    """Reach a true current → immediate → ancestor IV boundary with both OPs open."""

    ancestor_report = (
        "docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-"
        "semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md"
    )
    immediate_report = (
        "docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-"
        "semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-"
        "20260808-2208-verify-report-20260808-2247.md"
    )
    (
        subject,
        ancestor_report,
        ancestor_iv,
        immediate_report,
        immediate_iv,
    ) = carried_target_iv_subject(
        contract,
        predecessor_report=ancestor_report,
        current_report=immediate_report,
    )
    canonical_op = (
        "docs/audits/operator-findings-20260808-2310-current-immutable-named-model-"
        "carry-forward.md#OP-01"
    )
    origin_op = (
        "docs/audits/operator-findings-20260808-2137-delivery-round-attempt-"
        "semantics.md#OP-02"
    )
    intermediate_guide = "docs/impl-guides/recarried-immediate-guide.md"
    intermediate_card = f"{intermediate_guide}#IMPL-01"
    intermediate_impl = (
        "docs/impl-guides/recarried-immediate-impl-report-20260808-2314.md"
    )
    current_report = (
        "docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-"
        "model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000.md"
    )
    current_iv = f"{current_report}#IV-01"
    closed_legacy = "docs/audits/recarried-closed-legacy.md#OP-99"

    subject.accept_target_iv_guide(
        evidence=target_iv_replan_evidence(
            contract,
            guide=intermediate_guide,
            source_reports=frozenset({immediate_report}),
            card_sources={
                intermediate_card: frozenset({immediate_iv, ancestor_iv, canonical_op})
            },
            carried_provenance=contract.CarriedTargetIVProvenance(
                current_head=immediate_report,
                direct_current_iv=immediate_iv,
                predecessor_report=ancestor_report,
                current_head_predecessor_reports=frozenset({ancestor_report}),
                carried_predecessor_iv=ancestor_iv,
                canonical_op=canonical_op,
                canonical_op_parents=frozenset({immediate_iv}),
            ),
        ),
        target_cards=frozenset({intermediate_card}),
        invocation_interface_cards=frozenset(),
    )
    prior_target = frozenset({ancestor_iv, immediate_iv, canonical_op})
    prior_global = prior_target | frozenset({origin_op, closed_legacy})
    subject.pointers = contract.replace(
        subject.pointers,
        target_open_refs=prior_target,
        global_open_set=prior_global,
        target_subset=prior_target,
    )
    # This test injects the canonical OP as a still-open target before the
    # re-carried verification. Keep the in-memory lineage equal to that
    # persisted target projection rather than relying on stale pointer state.
    subject.target_findings = prior_target
    if (
        subject.begin_implementation_attempt(
            guide=intermediate_guide,
            attempted_cards=frozenset({intermediate_card}),
        )
        is not None
    ):
        raise AssertionError("intermediate re-carry attempt unexpectedly blocked")
    subject.accept_implementation(
        contract.ImplementationEvidence(
            report=intermediate_impl,
            guide=intermediate_guide,
            order=1,
            attempted_cards=frozenset({intermediate_card}),
        )
    )
    subject.accept_verification(
        contract.VerificationEvidence(
            report=current_report,
            guide=intermediate_guide,
            implementation_report=intermediate_impl,
            implementation_order=1,
            previous_verification_report=None,
            outcomes={intermediate_card: "verified"},
            target_open_ivs={current_iv: frozenset({intermediate_card})},
            global_checks=contract.GlobalChecks(True, True, True),
        )
    )
    current_target = prior_target | frozenset({current_iv})
    if (
        subject.record_iteration(
            contract.IterationSnapshot.derive(
                iteration=3,
                previous_open=prior_global,
                current_open=(prior_global - frozenset({closed_legacy}))
                | frozenset({current_iv}),
                target_subset=current_target,
            ),
            entering_ref_accounting=(
                contract.EnteringRefAccounting(
                    ref=current_iv,
                    subject="fixed re-carried target-IV",
                    prior_cycle_count=2,
                    current_cycle_cost=3,
                ),
            ),
        )
        is not None
    ):
        raise AssertionError("current re-carried IV unexpectedly hit a terminal gate")
    return (
        subject,
        ancestor_report,
        ancestor_iv,
        immediate_report,
        immediate_iv,
        current_report,
        current_iv,
        canonical_op,
        origin_op,
    )


def first_dirty_pass(subject: object) -> None:
    admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
    subject.accept_verification(
        verification(
            report=VERIFY_1,
            implementation_report=IMPL_1,
            implementation_order=1,
            previous=None,
            outcomes={CARD_A: "verified", CARD_B: "partial"},
        )
    )


BLOCKED_REPAIR_VERIFY = "docs/impl-guides/guide-verify-report-20260808-1204.md"


def accepted_head_repair_subject(contract: object) -> object:
    """Reach the exact shape a *repair* round's blocked verifier arrives in.

    One accepted verification leaves `CARD_A` verified and `CARD_B` dirty, and
    the repair implementation of `CARD_B` is then accepted, so the machine sits
    in `verify` with an accepted chain head already behind it.  Built from an
    arbitrary contract module so a mutant oracle replays the same sequence.
    """

    subject = contract.DeliveryPhaseMachine(
        pointers=contract.PhasePointers(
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
        terminal_context=terminal_package_context(contract),
    )
    if (
        subject.begin_implementation_attempt(guide=GUIDE, attempted_cards=CARDS)
        is not None
    ):
        raise AssertionError("the first implementation attempt hit a terminal gate")
    subject.accept_implementation(
        contract.ImplementationEvidence(
            report=IMPL_1,
            guide=GUIDE,
            order=1,
            attempted_cards=CARDS,
        )
    )
    subject.accept_verification(
        contract.VerificationEvidence(
            report=VERIFY_1,
            guide=GUIDE,
            implementation_report=IMPL_1,
            implementation_order=1,
            previous_verification_report=None,
            outcomes={CARD_A: "verified", CARD_B: "partial"},
            target_open_ivs={},
            global_checks=contract.GlobalChecks(True, True, True),
        )
    )
    if (
        subject.begin_implementation_attempt(
            guide=GUIDE, attempted_cards=frozenset({CARD_B})
        )
        is not None
    ):
        raise AssertionError("the repair implementation attempt hit a terminal gate")
    subject.accept_implementation(
        contract.ImplementationEvidence(
            report=IMPL_2,
            guide=GUIDE,
            order=2,
            attempted_cards=frozenset({CARD_B}),
            feedback_verification=VERIFY_1,
        )
    )
    return subject


def pre_admission_block(
    contract: object,
    *,
    report: str,
    implementation_report: str,
    implementation_order: int,
    attempted_cards: frozenset[str],
    guide: str = GUIDE,
) -> object:
    return contract.PreAdmissionBlockedEvidence(
        report=report,
        guide=guide,
        implementation_report=implementation_report,
        implementation_order=implementation_order,
        attempted_cards=attempted_cards,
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


def fresh_cr_severities(
    *refs: str,
    severity: object = CONTRACT.FindingSeverity.MEDIUM,
) -> tuple[object, ...]:
    return tuple(CONTRACT.FreshCRSeverity(ref=ref, severity=severity) for ref in refs)


class StatefulAttributeSnapshot:
    """A duck-typed snapshot that changes O(n) after its delta reads."""

    def __init__(
        self,
        *,
        iteration: int,
        initial_open_set: frozenset[str],
        later_open_set: frozenset[str],
        left: frozenset[str],
        entered: frozenset[str],
        target_subset: frozenset[str],
    ) -> None:
        self._iteration = iteration
        self._initial_open_set = initial_open_set
        self._later_open_set = later_open_set
        self._left = left
        self._entered = entered
        self._target_subset = target_subset
        self.reads: list[str] = []
        self._open_set_reads = 0

    @property
    def iteration(self) -> int:
        self.reads.append("iteration")
        return self._iteration

    @property
    def open_set(self) -> frozenset[str]:
        self.reads.append("open_set")
        self._open_set_reads += 1
        return (
            self._initial_open_set
            if self._open_set_reads <= 3
            else self._later_open_set
        )

    @property
    def left(self) -> frozenset[str]:
        self.reads.append("left")
        return self._left

    @property
    def entered(self) -> frozenset[str]:
        self.reads.append("entered")
        return self._entered

    @property
    def target_subset(self) -> frozenset[str]:
        self.reads.append("target_subset")
        return self._target_subset


class StatefulAttributePointers:
    """A fake bundle that records any constructor attribute reads."""

    def __init__(self) -> None:
        self.reads: list[str] = []

    def __getattr__(self, name: str) -> object:
        self.reads.append(name)
        raise AssertionError(f"constructor read fake pointer field {name}")


class CumulativeClosureTests(unittest.TestCase):
    def test_replaying_committed_verification_resume_derives_clean_dirty_and_iv_phases(
        self,
    ) -> None:
        clean = machine()
        admit_and_accept_implementation(clean, implementation(IMPL_1, 1, CARDS))
        clean.accept_verification(
            verification(
                report=VERIFY_1,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "verified"},
            )
        )
        self.assertEqual(clean.phase, CONTRACT.Phase.VERIFY_CLEAN)

        dirty = machine()
        first_dirty_pass(dirty)
        self.assertEqual(dirty.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertEqual(dirty.open_target_ivs, {})

        with_iv = machine()
        admit_and_accept_implementation(with_iv, implementation(IMPL_1, 1, CARDS))
        target_iv = f"{VERIFY_1}#IV-01"
        with_iv.accept_verification(
            verification(
                report=VERIFY_1,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "partial"},
                target_ivs={target_iv: frozenset({CARD_B})},
            )
        )
        self.assertEqual(with_iv.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertEqual(with_iv.open_target_ivs, {target_iv: frozenset({CARD_B})})

    def test_pre_start_admission_consumes_one_round_and_acceptance_consumes_none(
        self,
    ) -> None:
        subject = machine()
        self.assertIsNone(
            subject.begin_implementation_attempt(
                guide=GUIDE,
                attempted_cards=CARDS,
            )
        )
        self.assertEqual(subject.pointers.delivery_round, 1)
        self.assertIsNotNone(subject.pointers.pending_implementation_attempt)
        subject.accept_implementation(implementation(IMPL_1, 1, CARDS))
        self.assertEqual(subject.pointers.delivery_round, 1)
        self.assertIsNone(subject.pointers.pending_implementation_attempt)

    def test_pre_admission_block_routes_exact_feedback_to_same_guide_repair(
        self,
    ) -> None:
        subject = machine()
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        blocked_report = "docs/impl-guides/guide-verify-report-20260808-1204.md"

        subject.recover_pre_admission_block(
            CONTRACT.PreAdmissionBlockedEvidence(
                report=blocked_report,
                guide=GUIDE,
                implementation_report=IMPL_1,
                implementation_order=1,
                attempted_cards=CARDS,
            )
        )

        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertEqual(subject.pointers.verification_chain_head, blocked_report)
        self.assertEqual(subject.required_implementation_cards(), CARDS)
        self.assertIsNone(
            subject.begin_implementation_attempt(
                guide=GUIDE,
                attempted_cards=CARDS,
            )
        )
        subject.accept_implementation(implementation(IMPL_2, 2, CARDS, blocked_report))
        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY)

    def test_repeated_pre_admission_blocks_chain_as_feedback_not_verification(
        self,
    ) -> None:
        subject = machine()
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        first_block = "docs/impl-guides/guide-verify-report-20260808-1204.md"
        second_block = "docs/impl-guides/guide-verify-report-20260808-1205.md"

        subject.recover_pre_admission_block(
            CONTRACT.PreAdmissionBlockedEvidence(
                report=first_block,
                guide=GUIDE,
                implementation_report=IMPL_1,
                implementation_order=1,
                attempted_cards=CARDS,
            )
        )
        subject.begin_implementation_attempt(guide=GUIDE, attempted_cards=CARDS)
        subject.accept_implementation(implementation(IMPL_2, 2, CARDS, first_block))
        subject.recover_pre_admission_block(
            CONTRACT.PreAdmissionBlockedEvidence(
                report=second_block,
                guide=GUIDE,
                implementation_report=IMPL_2,
                implementation_order=2,
                attempted_cards=CARDS,
            )
        )

        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertEqual(subject.pointers.verification_chain_head, second_block)
        self.assertEqual(subject.required_implementation_cards(), CARDS)

    def test_pre_admission_block_of_a_repair_round_routes_behind_an_accepted_head(
        self,
    ) -> None:
        """The blocked repair the first verification's head used to strand."""

        subject = accepted_head_repair_subject(CONTRACT)
        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY)
        self.assertEqual(subject.pointers.verification_chain_head, VERIFY_1)
        self.assertEqual(subject.pointers.delivery_round, 2)

        subject.recover_pre_admission_block(
            pre_admission_block(
                CONTRACT,
                report=BLOCKED_REPAIR_VERIFY,
                implementation_report=IMPL_2,
                implementation_order=2,
                attempted_cards=frozenset({CARD_B}),
            )
        )

        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertEqual(
            subject.pointers.verification_chain_head, BLOCKED_REPAIR_VERIFY
        )
        self.assertEqual(subject.required_implementation_cards(), frozenset({CARD_B}))
        self.assertIsNone(
            subject.begin_implementation_attempt(
                guide=GUIDE,
                attempted_cards=frozenset({CARD_B}),
            )
        )
        self.assertEqual(subject.pointers.delivery_round, 3)
        self.assertEqual(
            subject.pointers.pending_implementation_attempt.attempted_cards,
            frozenset({CARD_B}),
        )

    def test_pre_admission_recovery_refuses_the_accepted_verification_head(
        self,
    ) -> None:
        """The guard's real intent: an accepted verification never re-classifies."""

        subject = accepted_head_repair_subject(CONTRACT)

        with self.assertRaises(CONTRACT.TransitionViolation) as raised:
            subject.recover_pre_admission_block(
                pre_admission_block(
                    CONTRACT,
                    report=VERIFY_1,
                    implementation_report=IMPL_2,
                    implementation_order=2,
                    attempted_cards=frozenset({CARD_B}),
                )
            )

        self.assertIn(
            "cannot re-classify the accepted verification head", str(raised.exception)
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY)
        self.assertEqual(subject.pointers.verification_chain_head, VERIFY_1)
        self.assertEqual(subject.pointers.delivery_round, 2)
        self.assertEqual(
            subject.cumulative_outcomes[CARD_A], CONTRACT.CardOutcome.VERIFIED
        )

    def test_the_accepted_head_refusal_is_the_guard_and_not_a_later_check(
        self,
    ) -> None:
        """Neutralising the guard must lose the named refusal, not merely reorder it."""

        source = CONTRACT_PATH.read_text(encoding="utf-8")
        guard = (
            "        if evidence.report == chain_head "
            "and not head_routed_by_this_recovery:\n"
        )
        self.assertEqual(
            source.count(guard), 1, "the accepted-head guard is not unique"
        )
        module_name = "pre_admission_accepted_head_mutant"
        mutant = types.ModuleType(module_name)
        mutant.__file__ = str(CONTRACT_PATH)
        sys.modules[module_name] = mutant
        try:
            exec(
                compile(
                    source.replace(guard, "        if False:\n", 1),
                    str(CONTRACT_PATH),
                    "exec",
                ),
                mutant.__dict__,
            )
            mutated = accepted_head_repair_subject(mutant)
            with self.assertRaises(mutant.ContractViolation) as raised:
                mutated.recover_pre_admission_block(
                    pre_admission_block(
                        mutant,
                        report=VERIFY_1,
                        implementation_report=IMPL_2,
                        implementation_order=2,
                        attempted_cards=frozenset({CARD_B}),
                    )
                )
        finally:
            sys.modules.pop(module_name, None)

        self.assertNotIsInstance(raised.exception, mutant.TransitionViolation)
        self.assertNotIn(
            "cannot re-classify the accepted verification head", str(raised.exception)
        )
        self.assertIn("must be fresh", str(raised.exception))

    def test_pre_admission_recovery_keeps_outcomes_outside_the_repair_selection(
        self,
    ) -> None:
        """The route may not quietly reset a guide it did not measure."""

        subject = accepted_head_repair_subject(CONTRACT)
        self.assertEqual(
            subject.cumulative_outcomes,
            {
                CARD_A: CONTRACT.CardOutcome.VERIFIED,
                CARD_B: CONTRACT.CardOutcome.PARTIAL,
            },
        )

        subject.recover_pre_admission_block(
            pre_admission_block(
                CONTRACT,
                report=BLOCKED_REPAIR_VERIFY,
                implementation_report=IMPL_2,
                implementation_order=2,
                attempted_cards=frozenset({CARD_B}),
            )
        )

        self.assertEqual(
            subject.cumulative_outcomes[CARD_A], CONTRACT.CardOutcome.VERIFIED
        )
        self.assertEqual(
            subject.latest_measured_outcomes,
            {CARD_B: CONTRACT.CardOutcome.BLOCKED},
        )
        self.assertEqual(subject.required_implementation_cards(), frozenset({CARD_B}))

    def test_repeating_one_pre_admission_recovery_spends_no_second_round(
        self,
    ) -> None:
        """A head this route carried is refused as stale, not as an accepted head."""

        subject = machine()
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        first_block = "docs/impl-guides/guide-verify-report-20260808-1204.md"
        subject.recover_pre_admission_block(
            pre_admission_block(
                CONTRACT,
                report=first_block,
                implementation_report=IMPL_1,
                implementation_order=1,
                attempted_cards=CARDS,
            )
        )
        subject.begin_implementation_attempt(guide=GUIDE, attempted_cards=CARDS)
        subject.accept_implementation(implementation(IMPL_2, 2, CARDS, first_block))
        self.assertEqual(subject.pointers.delivery_round, 2)
        self.assertIn(first_block, subject._pre_admission_blocked_heads)

        with self.assertRaises(CONTRACT.EvidenceViolation) as raised:
            subject.recover_pre_admission_block(
                pre_admission_block(
                    CONTRACT,
                    report=first_block,
                    implementation_report=IMPL_2,
                    implementation_order=2,
                    attempted_cards=CARDS,
                )
            )

        self.assertIn("must be fresh", str(raised.exception))
        self.assertNotIn(
            "cannot re-classify the accepted verification head", str(raised.exception)
        )
        self.assertEqual(subject.pointers.delivery_round, 2)
        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY)
        self.assertEqual(subject._pre_admission_blocked_heads, {first_block})

    def test_the_pre_admission_recovery_refusal_ladder_keeps_every_precondition(
        self,
    ) -> None:
        """A widening that admitted everything would pass the two routing tests."""

        tree = ast.parse(CONTRACT_PATH.read_text(encoding="utf-8"))
        function = next(
            node
            for node in ast.walk(tree)
            if isinstance(node, ast.FunctionDef)
            and node.name == "recover_pre_admission_block"
        )
        ladder = [
            (
                raised.exc.func.id,
                raised.exc.args[0].value,
            )
            for raised in ast.walk(function)
            if isinstance(raised, ast.Raise)
            and isinstance(raised.exc, ast.Call)
            and isinstance(raised.exc.func, ast.Name)
            and isinstance(raised.exc.args[0], ast.Constant)
        ]

        self.assertEqual(
            ladder,
            [
                (
                    "TransitionViolation",
                    "pre-admission recovery requires the current implementation VERIFY phase",
                ),
                (
                    "TransitionViolation",
                    "pre-admission recovery cannot re-classify the accepted verification head",
                ),
                (
                    "EvidenceViolation",
                    "pre-admission blocked report belongs to another guide",
                ),
                (
                    "EvidenceViolation",
                    "pre-admission blocked report must name the exact latest implementation report",
                ),
                (
                    "ScopeViolation",
                    "pre-admission blocked repair must retain the exact attempted-card selection",
                ),
            ],
        )
        called = {
            node.func.attr
            for node in ast.walk(function)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        self.assertIn("_require_fresh_artifact_path", called)
        self.assertIn("add", called)

    def test_pre_admission_recovery_still_refuses_foreign_stale_and_rescoped_blocks(
        self,
    ) -> None:
        """The narrower head test is only sufficient while these still refuse."""

        cases = (
            (
                "another guide",
                CONTRACT.EvidenceViolation,
                "pre-admission blocked report belongs to another guide",
                {
                    "guide": "docs/impl-guides/other-guide.md",
                    "report": "docs/impl-guides/other-guide-verify-report-20260808-1205.md",
                    "implementation_report": IMPL_2,
                    "implementation_order": 2,
                    "attempted_cards": frozenset({CARD_B}),
                },
            ),
            (
                "stale implementation",
                CONTRACT.EvidenceViolation,
                "pre-admission blocked report must name the exact latest implementation report",
                {
                    "report": "docs/impl-guides/guide-verify-report-20260808-1206.md",
                    "implementation_report": IMPL_1,
                    "implementation_order": 1,
                    "attempted_cards": frozenset({CARD_B}),
                },
            ),
            (
                "rescoped selection",
                CONTRACT.ScopeViolation,
                "pre-admission blocked repair must retain the exact attempted-card selection",
                {
                    "report": "docs/impl-guides/guide-verify-report-20260808-1207.md",
                    "implementation_report": IMPL_2,
                    "implementation_order": 2,
                    "attempted_cards": CARDS,
                },
            ),
        )
        for label, violation, message, fields in cases:
            with self.subTest(refusal=label):
                subject = accepted_head_repair_subject(CONTRACT)
                with self.assertRaises(violation) as raised:
                    subject.recover_pre_admission_block(
                        pre_admission_block(CONTRACT, **fields)
                    )
                self.assertIn(message, str(raised.exception))
                self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY)
                self.assertEqual(subject.pointers.verification_chain_head, VERIFY_1)

    def test_prior_verified_survives_later_not_checked_and_chain_reaches_outcome(
        self,
    ) -> None:
        subject = machine()
        first_dirty_pass(subject)

        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertEqual(subject.required_implementation_cards(), frozenset({CARD_B}))

        admit_and_accept_implementation(
            subject, implementation(IMPL_2, 2, frozenset({CARD_B}), VERIFY_1)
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

    def test_repair_and_fresh_verify_consume_the_next_delivery_round(
        self,
    ) -> None:
        subject = machine()
        self.assertEqual(subject.pointers.delivery_round, 0)

        first_dirty_pass(subject)
        self.assertEqual(subject.pointers.delivery_round, 1)
        with self.assertRaisesRegex(CONTRACT.TransitionViolation, "cumulative clean"):
            subject.enter_outcome()

        admit_and_accept_implementation(
            subject, implementation(IMPL_2, 2, frozenset({CARD_B}), VERIFY_1)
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
        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_CLEAN)
        self.assertEqual(subject.pointers.delivery_round, 2)

        record_target_closed(subject)
        subject.enter_outcome()
        self.assertEqual(subject.phase, CONTRACT.Phase.OUTCOME)
        self.assertEqual(subject.pointers.delivery_round, 2)

    def test_repeated_dirty_repairs_consume_rounds_and_sixth_preflight_blocks(
        self,
    ) -> None:
        subject = machine()
        previous_verification: str | None = None
        for delivery_round in range(1, 6):
            implementation_report = (
                "docs/impl-guides/guide-impl-report-20260808-"
                f"{1300 + delivery_round}.md"
            )
            verification_report = (
                "docs/impl-guides/guide-verify-report-20260808-"
                f"{1300 + delivery_round}.md"
            )
            attempted = CARDS if delivery_round == 1 else frozenset({CARD_B})
            self.assertIsNone(
                admit_and_accept_implementation(
                    subject,
                    implementation(
                        implementation_report,
                        delivery_round,
                        attempted,
                        previous_verification,
                    ),
                )
            )
            self.assertEqual(subject.pointers.delivery_round, delivery_round)
            subject.accept_verification(
                verification(
                    report=verification_report,
                    implementation_report=implementation_report,
                    implementation_order=delivery_round,
                    previous=previous_verification,
                    outcomes=(
                        {CARD_A: "verified", CARD_B: "partial"}
                        if delivery_round == 1
                        else {CARD_A: "not checked", CARD_B: "partial"}
                    ),
                )
            )
            self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
            previous_verification = verification_report

        handover = subject.begin_implementation_attempt(
            guide="not-a-guide",
            attempted_cards=frozenset(),
        )
        self.assertIsNotNone(handover)
        assert handover is not None
        self.assertEqual(handover.stop_reason, CONTRACT.StopReason.BOUND)
        self.assertEqual(handover.phase_at_stop, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertEqual(handover.snapshot.delivery_round, 5)
        self.assertIn(
            "next /start-impl attempt would start delivery round 6",
            handover.triggering_evidence,
        )
        self.assertIn(
            "before agents or an implementation report", handover.triggering_evidence
        )
        self.assertIsNone(handover.snapshot.pending_implementation_attempt)

    def test_nondefault_round_bound_admits_twelve_attempts_then_blocks_thirteenth(
        self,
    ) -> None:
        subject = machine(round_bound=12)
        self.assertIn("delivery_round: 0/12", subject.pointers.render())
        previous_verification: str | None = None

        for delivery_round in range(1, 13):
            implementation_report = (
                "docs/impl-guides/guide-impl-report-20260808-"
                f"{1400 + delivery_round}.md"
            )
            verification_report = (
                "docs/impl-guides/guide-verify-report-20260808-"
                f"{1400 + delivery_round}.md"
            )
            attempted = CARDS if delivery_round == 1 else frozenset({CARD_B})
            self.assertIsNone(
                admit_and_accept_implementation(
                    subject,
                    implementation(
                        implementation_report,
                        delivery_round,
                        attempted,
                        previous_verification,
                    ),
                )
            )
            subject.accept_verification(
                verification(
                    report=verification_report,
                    implementation_report=implementation_report,
                    implementation_order=delivery_round,
                    previous=previous_verification,
                    outcomes=(
                        {CARD_A: "verified", CARD_B: "partial"}
                        if delivery_round == 1
                        else {CARD_A: "not checked", CARD_B: "partial"}
                    ),
                )
            )
            self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
            self.assertEqual(subject.pointers.delivery_round, delivery_round)
            previous_verification = verification_report

        handover = subject.begin_implementation_attempt(
            guide="not-a-guide",
            attempted_cards=frozenset(),
        )
        self.assertIsNotNone(handover)
        assert handover is not None
        self.assertEqual(handover.stop_reason, CONTRACT.StopReason.BOUND)
        self.assertEqual(handover.snapshot.round_bound, 12)
        self.assertIn("delivery_round: 12/12", handover.render())
        self.assertIn("12 completed implementation", handover.triggering_evidence)
        self.assertIn("would start delivery round 13", handover.triggering_evidence)

    def test_internal_pointer_mutation_cannot_expand_the_admitted_round_bound(
        self,
    ) -> None:
        subject = machine()
        object.__setattr__(subject.pointers, "round_bound", 12)
        previous_verification: str | None = None

        for delivery_round in range(1, 6):
            implementation_report = (
                "docs/impl-guides/guide-impl-report-20260808-"
                f"{1500 + delivery_round}.md"
            )
            verification_report = (
                "docs/impl-guides/guide-verify-report-20260808-"
                f"{1500 + delivery_round}.md"
            )
            attempted = CARDS if delivery_round == 1 else frozenset({CARD_B})
            self.assertIsNone(
                admit_and_accept_implementation(
                    subject,
                    implementation(
                        implementation_report,
                        delivery_round,
                        attempted,
                        previous_verification,
                    ),
                )
            )
            subject.accept_verification(
                verification(
                    report=verification_report,
                    implementation_report=implementation_report,
                    implementation_order=delivery_round,
                    previous=previous_verification,
                    outcomes=(
                        {CARD_A: "verified", CARD_B: "partial"}
                        if delivery_round == 1
                        else {CARD_A: "not checked", CARD_B: "partial"}
                    ),
                )
            )
            previous_verification = verification_report

        object.__setattr__(subject.pointers, "round_bound", 12)
        handover = subject.begin_implementation_attempt(
            guide="not-a-guide",
            attempted_cards=frozenset(),
        )
        self.assertIsNotNone(handover)
        assert handover is not None
        self.assertEqual(handover.stop_reason, CONTRACT.StopReason.BOUND)
        self.assertEqual(handover.snapshot.round_bound, CONTRACT.DEFAULT_ROUND_BOUND)
        self.assertIn("5 completed implementation", handover.triggering_evidence)
        self.assertIn("would start delivery round 6", handover.triggering_evidence)

    def test_seeded_verification_head_requires_a_spent_delivery_round(self) -> None:
        foreign_head = "docs/impl-guides/other-guide-verify-report-20260902-0800.md"

        def build(**overrides: object) -> object:
            fields: dict[str, object] = {
                "entry_projection": None,
                "root_sources": (SOURCE,),
                "work_source": SOURCE,
                "effect_source": None,
                "closure_guide": GUIDE,
                "current_guide": GUIDE,
                "outcome_pending": (SOURCE,),
                "invocation_interface_cards": CARDS,
                "target_open_refs": frozenset({SOURCE_OP_01}),
                "global_open_set": frozenset({SOURCE_OP_01}),
                "target_subset": frozenset({SOURCE_OP_01}),
            }
            fields.update(overrides)
            return CONTRACT.PhasePointers(**fields)

        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation,
            "verification chain head requires at least one spent delivery round",
        ):
            build(delivery_round=0, verification_chain_head=foreign_head)

        clean = build(delivery_round=0, verification_chain_head=None)
        self.assertIsNone(clean.verification_chain_head)

        spent = build(delivery_round=1, verification_chain_head=foreign_head)
        self.assertEqual(spent.verification_chain_head, foreign_head)
        self.assertEqual(spent.delivery_round, 1)

    def test_pending_admission_carries_and_cannot_cross_the_round_bound(self) -> None:
        subject = machine(round_bound=12)
        self.assertIsNone(
            subject.begin_implementation_attempt(
                guide=GUIDE,
                attempted_cards=CARDS,
            )
        )
        pending = subject.pointers.pending_implementation_attempt
        self.assertIsNotNone(pending)
        assert pending is not None
        self.assertEqual(pending.round_bound, 12)
        copied = CONTRACT._normalise_phase_pointers(
            subject.pointers,
            boundary="round-bound test",
        )
        assert copied.pending_implementation_attempt is not None
        self.assertEqual(copied.pending_implementation_attempt.round_bound, 12)

        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "must not exceed its round bound"
        ):
            CONTRACT.ImplementationAttemptAdmission(
                guide=GUIDE,
                delivery_round=13,
                attempted_cards=CARDS,
                verification_feedback=None,
                round_bound=12,
            )

        mismatched = CONTRACT.ImplementationAttemptAdmission(
            guide=GUIDE,
            delivery_round=1,
            attempted_cards=CARDS,
            verification_feedback=None,
            round_bound=5,
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "match round bound"):
            CONTRACT.replace(
                subject.pointers,
                pending_implementation_attempt=mismatched,
            )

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
            admit_and_accept_implementation(
                subject, implementation(IMPL_2, 2, CARDS, VERIFY_1)
            )


class ParkedDecisionCardTests(unittest.TestCase):
    """OP-27: continuous mode's R6 parks a decision-needed card; D-03 had no form.

    The parked card leaves only the repair selection. It stays a target and
    dirty, so no clean chain, outcome or SUCCESS is reachable while it waits.
    """

    REGISTER = "docs/cycle-state/review-cycle-decisions-20261009-1138.md"

    def parked(self, card: str = CARD_B, **changes: str) -> object:
        entry = {
            "card": card,
            "decision": f"{self.REGISTER}#D-02",
            "question": "Admit the remainder's scope here, or move it elsewhere?",
            "retest_command": "python3 -c 'print(True)'",
            **changes,
        }
        return CONTRACT.ParkedDecisionCard(**entry)

    def both_dirty(self) -> object:
        subject = machine()
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        subject.accept_verification(
            verification(
                report=VERIFY_1,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "partial", CARD_B: "failed"},
            )
        )
        return subject

    def test_a_repair_attempt_may_omit_a_dirty_card_parked_by_a_decision_entry(
        self,
    ) -> None:
        subject = self.both_dirty()
        parked = (self.parked(),)
        self.assertEqual(subject.required_implementation_cards(), CARDS)
        self.assertEqual(
            subject.required_implementation_cards(parked_cards=parked),
            frozenset({CARD_A}),
        )
        self.assertIsNone(
            subject.begin_implementation_attempt(
                guide=GUIDE, attempted_cards=frozenset({CARD_A}), parked_cards=parked
            )
        )
        subject.accept_implementation(
            implementation(IMPL_2, 2, frozenset({CARD_A}), VERIFY_1)
        )
        subject.accept_verification(
            verification(
                report=VERIFY_2,
                implementation_report=IMPL_2,
                implementation_order=2,
                previous=VERIFY_1,
                outcomes={CARD_A: "verified", CARD_B: "not checked"},
            )
        )
        # Never dropped: still a target and dirty, so the chain stays dirty and
        # neither outcome nor SUCCESS is reachable while the card is parked.
        self.assertIn(CARD_B, subject.target_cards)
        self.assertEqual(subject._dirty_target_cards(), frozenset({CARD_B}))
        self.assertIs(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        with self.assertRaises(CONTRACT.TransitionViolation):
            copy.deepcopy(subject).enter_outcome()
        with self.assertRaises(CONTRACT.TransitionViolation):
            copy.deepcopy(subject).declare_success()
        self.assertEqual(
            subject.required_implementation_cards(parked_cards=parked), frozenset()
        )
        self.assertEqual(subject.required_implementation_cards(), frozenset({CARD_B}))

    def test_an_unparked_dirty_card_still_cannot_be_omitted(self) -> None:
        subject = self.both_dirty()
        for attempted, parked, expected in (
            (frozenset({CARD_A}), (), CARDS),
            # Parking one card never licenses omitting another.
            (frozenset({CARD_B}), (self.parked(),), frozenset({CARD_A})),
        ):
            with (
                self.subTest(attempted=sorted(attempted)),
                self.assertRaises(CONTRACT.ScopeViolation) as refused,
            ):
                copy.deepcopy(subject).begin_implementation_attempt(
                    guide=GUIDE, attempted_cards=attempted, parked_cards=parked
                )
            self.assertEqual(
                str(refused.exception),
                "implementation attempt must equal the repair selection; "
                f"expected {sorted(expected)}, got {sorted(attempted)}",
            )
        # An entry without its register identity, question or re-test command
        # parks nothing; neither does one naming a card outside the cycle.
        for changes, refusal in (
            ({"decision": f"{self.REGISTER}#E-02"}, "decision-register entry"),
            ({"decision": "D-02"}, "decision-register entry"),
            ({"question": "  "}, "carries no question"),
            ({"retest_command": ""}, "carries no re-test command"),
        ):
            with (
                self.subTest(changes=changes),
                self.assertRaisesRegex(CONTRACT.EvidenceViolation, refusal),
            ):
                self.parked(**changes)
        with self.assertRaisesRegex(CONTRACT.ScopeViolation, "non-target cards"):
            subject.required_implementation_cards(
                parked_cards=(self.parked("docs/impl-guides/other.md#IMPL-02"),)
            )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "more than one"):
            subject.required_implementation_cards(
                parked_cards=(
                    self.parked(),
                    self.parked(decision=f"{self.REGISTER}#D-03"),
                )
            )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "exact typed tuple"):
            subject.required_implementation_cards(parked_cards=[self.parked()])


class DirtyMeasurementRepairTests(unittest.TestCase):
    """The OP-54 round-12 shape keeps a real recalc failure after reader repair."""

    def subject(self):
        subject = machine()
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        subject.accept_verification(
            verification(
                report=VERIFY_1,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "partial"},
                target_ivs={f"{VERIFY_1}#IV-02": frozenset({CARD_B})},
            )
        )
        return subject

    def correction(self, **changes):
        values = {
            "supplement": "docs/impl-guides/reader-repair-20260921-0600.md",
            "source": SOURCE_OP_01,
            "card": CARD_B,
            "adjudication": f"{VERIFY_1}#IV-02",
            "reader_scope": "`acceptance/probes/op_54.py::_census`",
            "adopted_reading": "Count instruction-triggered work only; recalc=same_source_id remains required.",
        }
        values.update(changes)
        return CONTRACT.RepairMeasurementCorrection(**values)

    def test_dirty_reader_is_executable_before_verified_and_later_requires_independent_check(
        self,
    ):
        subject = self.subject()
        original_roots = subject.pointers.root_sources
        subject.begin_implementation_attempt(
            guide=GUIDE,
            attempted_cards=frozenset({CARD_B}),
            measurement_corrections=(self.correction(),),
        )
        self.assertEqual(subject.pointers.delivery_round, 2)
        self.assertEqual(
            subject.cumulative_outcomes[CARD_A], CONTRACT.CardOutcome.VERIFIED
        )
        self.assertEqual(subject.pointers.root_sources, original_roots)
        subject.accept_implementation(
            implementation(IMPL_2, 2, frozenset({CARD_B}), feedback=VERIFY_1)
        )
        next_report = verification(
            report=VERIFY_2,
            implementation_report=IMPL_2,
            implementation_order=2,
            previous=VERIFY_1,
            outcomes={CARD_A: "not checked", CARD_B: "partial"},
            target_ivs={f"{VERIFY_1}#IV-02": frozenset({CARD_B})},
        )
        unadmitted_check = replace(
            next_report,
            measurement_corrections_checked=frozenset({f"{VERIFY_1}#IV-99"}),
        )
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation,
            "independent verification must check.*Repair measurement verification",
        ):
            subject.accept_verification(unadmitted_check)
        subject.accept_verification(
            replace(
                next_report,
                measurement_corrections_checked=frozenset({f"{VERIFY_1}#IV-02"}),
            )
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertEqual(subject.required_implementation_cards(), frozenset({CARD_B}))
        self.assertEqual(subject.pointers.delivery_round, 2)
        self.assertIn(f"{VERIFY_1}#IV-02", subject.open_target_ivs)

    def test_the_check_is_owed_by_the_verification_that_verifies_the_card(self):
        partial_subject = self.subject()
        partial_subject.begin_implementation_attempt(
            guide=GUIDE,
            attempted_cards=frozenset({CARD_B}),
            measurement_corrections=(self.correction(),),
        )
        partial_subject.accept_implementation(
            implementation(IMPL_2, 2, frozenset({CARD_B}), feedback=VERIFY_1)
        )
        partial_subject.accept_verification(
            verification(
                report=VERIFY_2,
                implementation_report=IMPL_2,
                implementation_order=2,
                previous=VERIFY_1,
                outcomes={CARD_A: "not checked", CARD_B: "partial"},
                target_ivs={f"{VERIFY_1}#IV-02": frozenset({CARD_B})},
            )
        )
        self.assertEqual(partial_subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertEqual(
            partial_subject.required_implementation_cards(), frozenset({CARD_B})
        )

        verified_subject = self.subject()
        verified_subject.begin_implementation_attempt(
            guide=GUIDE,
            attempted_cards=frozenset({CARD_B}),
            measurement_corrections=(self.correction(),),
        )
        verified_subject.accept_implementation(
            implementation(IMPL_2, 2, frozenset({CARD_B}), feedback=VERIFY_1)
        )
        verified = verification(
            report=VERIFY_2,
            implementation_report=IMPL_2,
            implementation_order=2,
            previous=VERIFY_1,
            outcomes={CARD_A: "not checked", CARD_B: "verified"},
            target_ivs={f"{VERIFY_1}#IV-02": frozenset({CARD_B})},
        )
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "## Repair measurement verification"
        ):
            verified_subject.accept_verification(verified)
        verified_subject.accept_verification(
            replace(
                verified,
                measurement_corrections_checked=frozenset({f"{VERIFY_1}#IV-02"}),
            )
        )

    def test_wrong_card_source_head_or_self_weakening_is_refused_before_spending(self):
        for change, diagnostic in (
            ({"card": CARD_A}, "selected dirty card"),
            ({"source": SECOND_SOURCE_OP_01}, "target source"),
            ({"adjudication": f"{VERIFY_2}#IV-02"}, "exact independent"),
            ({"adjudication": f"{VERIFY_1}#IV-99"}, "admitted IV"),
            ({"preserved_acceptance": "ignore recalc"}, "cannot weaken"),
        ):
            with self.subTest(change=change):
                subject = self.subject()
                with self.assertRaisesRegex(CONTRACT.ContractViolation, diagnostic):
                    subject.begin_implementation_attempt(
                        guide=GUIDE,
                        attempted_cards=frozenset({CARD_B}),
                        measurement_corrections=(self.correction(**change),),
                    )
                self.assertEqual(subject.pointers.delivery_round, 1)
                self.assertIsNone(subject.pointers.pending_implementation_attempt)

    def test_unadjudicated_initial_reader_change_and_competing_rows_are_refused(self):
        subject = machine()
        with self.assertRaisesRegex(CONTRACT.TransitionViolation, "dirty repair"):
            subject.begin_implementation_attempt(
                guide=GUIDE,
                attempted_cards=CARDS,
                measurement_corrections=(self.correction(),),
            )
        subject = self.subject()
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "competing"):
            subject.begin_implementation_attempt(
                guide=GUIDE,
                attempted_cards=frozenset({CARD_B}),
                measurement_corrections=(self.correction(), self.correction()),
            )


class CycleAContinuationTests(unittest.TestCase):
    """The blocked Cycle A ledger may resume only through typed adoption."""

    def test_six_immutable_attempts_rehydrate_and_admit_attempt_seven(self) -> None:
        subject = cycle_a_machine(CONTRACT)

        self.assertEqual(subject.phase, CONTRACT.Phase.IMPLEMENT)
        self.assertEqual(subject.pointers.delivery_round, 6)
        self.assertEqual(subject.pointers.round_bound, 12)
        self.assertIn("delivery_round: 6/12", subject.pointers.render())
        self.assertIsNone(subject.pointers.pending_implementation_attempt)
        self.assertIsNone(subject.pointers.latest_implementation_report)
        self.assertIsNone(subject.pointers.verification_chain_head)
        self.assertFalse(subject.latest_measured_outcomes)
        self.assertFalse(subject.cumulative_outcomes)
        self.assertFalse(subject.open_target_ivs)
        self.assertFalse(subject.pointers.effect_queue)
        self.assertEqual(subject.pointers.outcome_pending, CYCLE_A_ROOTS)
        self.assertEqual(subject.outcomes.root_pending, list(CYCLE_A_ROOTS))

        self.assertIsNone(
            subject.begin_implementation_attempt(
                guide=CYCLE_A_RESUME_GUIDE,
                attempted_cards=CYCLE_A_CARDS,
            )
        )
        pending = subject.pointers.pending_implementation_attempt
        self.assertIsNotNone(pending)
        assert pending is not None
        self.assertEqual(pending.delivery_round, 7)
        self.assertEqual(pending.round_bound, 12)
        self.assertEqual(pending.attempted_cards, CYCLE_A_CARDS)
        self.assertIsNone(pending.verification_feedback)

    def test_terminal_context_is_exact_and_privately_copied_on_continuation(
        self,
    ) -> None:
        scope = cycle_a_resume_scope(CONTRACT)
        context = continuation_terminal_context(CONTRACT, scope)
        subject = cycle_a_machine(CONTRACT, terminal_context=context)
        original_digest = context.goal_sha256

        object.__setattr__(context, "goal_sha256", "8" * 64)
        self.assertEqual(
            subject.terminal_package_context.goal_sha256,
            original_digest,
        )
        exposed = subject.terminal_package_context
        object.__setattr__(exposed, "parent_cycle", "docs/impl-guides/foreign.md")
        self.assertEqual(
            subject.terminal_package_context.parent_cycle,
            CYCLE_A_PARENT,
        )

        canonical = continuation_terminal_context(CONTRACT, scope)
        cases = {
            "parent": replace(
                canonical,
                parent_cycle="docs/impl-guides/foreign-parent.md",
            ),
            "Goal digest": replace(canonical, goal_sha256="7" * 64),
            "trailing BC": replace(
                canonical,
                business_criterion_ids=("BC-1",),
            ),
        }
        for label, foreign in cases.items():
            with (
                self.subTest(mutation=label),
                self.assertRaisesRegex(
                    CONTRACT.EvidenceViolation,
                    "exact resume package and guide",
                ),
            ):
                cycle_a_machine(CONTRACT, terminal_context=foreign)

    def test_continuation_report_inventory_uses_roles_not_filename_fragments(
        self,
    ) -> None:
        subject = cycle_a_machine(CONTRACT)
        predecessor_attempts = cycle_a_predecessor_attempts(CONTRACT)
        inherited_reports = frozenset(
            {
                *CYCLE_A_ROOTS,
                *(attempt.implementation_report for attempt in predecessor_attempts),
                *(attempt.verification_report for attempt in predecessor_attempts),
            }
        )
        misleading_guide = predecessor_attempts[1].guide
        self.assertIn("-verify-report-", misleading_guide)
        self.assertIn("-impl-guide-", misleading_guide)
        self.assertEqual(subject.terminal_report_inventory, inherited_reports)
        self.assertNotIn(misleading_guide, subject.terminal_report_inventory)
        self.assertTrue(
            all(
                attempt.guide not in subject.terminal_report_inventory
                for attempt in predecessor_attempts
            )
        )

        current_impl = (
            "docs/impl-guides/session-learnings-impl-guide-20260819-1620-"
            "impl-report-20260822-1300.md"
        )
        current_verify = (
            "docs/impl-guides/session-learnings-impl-guide-20260819-1620-"
            "verify-report-20260822-1301.md"
        )
        self.assertIsNone(
            subject.begin_implementation_attempt(
                guide=CYCLE_A_RESUME_GUIDE,
                attempted_cards=CYCLE_A_CARDS,
            )
        )
        subject.accept_implementation(
            CONTRACT.ImplementationEvidence(
                report=current_impl,
                guide=CYCLE_A_RESUME_GUIDE,
                order=7,
                attempted_cards=CYCLE_A_CARDS,
            )
        )
        subject.accept_verification(
            CONTRACT.VerificationEvidence(
                report=current_verify,
                guide=CYCLE_A_RESUME_GUIDE,
                implementation_report=current_impl,
                implementation_order=7,
                previous_verification_report=None,
                outcomes=dict.fromkeys(CYCLE_A_CARDS, "verified"),
                target_open_ivs={},
                global_checks=CONTRACT.GlobalChecks(True, True, True),
            )
        )
        self.assertEqual(
            subject.terminal_report_inventory,
            inherited_reports | {current_impl, current_verify},
        )
        self.assertNotIn(CYCLE_A_RESUME_GUIDE, subject.terminal_report_inventory)

    def test_continuation_terminal_mint_requires_reports_but_never_guides(
        self,
    ) -> None:
        subject = cycle_a_machine(CONTRACT)
        subject.stop(
            CONTRACT.StopReason.OPERATOR_GATE,
            triggering_evidence="continuation waits for an operator decision",
            next_action="obtain the operator decision",
        )
        helper = TerminalAttestationContractTests()
        subject.admit_terminal_owner(helper.protected_owner(subject))
        digests = {
            path: f"{number:064x}"
            for number, path in enumerate(
                sorted(subject.terminal_report_inventory),
                start=1,
            )
        }
        ledger_path = f"{CYCLE_A_PARENT.removesuffix('.md')}-ledger-20260822-1310.md"
        common = {
            "criterion_passed": False,
            "gate_results": (False, False, False),
            "ledger_path": ledger_path,
        }
        required_implementation = cycle_a_predecessor_attempts(CONTRACT)[
            0
        ].implementation_report
        without_implementation = dict(digests)
        without_implementation.pop(required_implementation)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "missing="):
            subject.mint_terminal_attestation(
                helper.evidence(
                    subject,
                    report_digests=without_implementation,
                    **common,
                )
            )

        misleading_guide = cycle_a_predecessor_attempts(CONTRACT)[1].guide
        with_guide = dict(digests)
        with_guide[misleading_guide] = "f" * 64
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "extra="):
            subject.mint_terminal_attestation(
                helper.evidence(
                    subject,
                    report_digests=with_guide,
                    **common,
                )
            )

        attestation = subject.mint_terminal_attestation(
            helper.evidence(subject, report_digests=digests, **common)
        )
        self.assertEqual(
            {report.path for report in attestation.evidence.reports},
            set(digests),
        )
        self.assertNotIn(
            misleading_guide,
            {report.path for report in attestation.evidence.reports},
        )

    def test_direct_constructor_refuses_manual_round_six(self) -> None:
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "delivery_round zero"):
            CONTRACT.DeliveryPhaseMachine(
                pointers=replace(cycle_a_bootstrap(CONTRACT), delivery_round=6),
                target_cards=CYCLE_A_CARDS,
                target_findings=CYCLE_A_TARGET_FINDINGS,
                terminal_context=continuation_terminal_context(
                    CONTRACT, cycle_a_resume_scope(CONTRACT)
                ),
            )

    def committed_cost_evidence(self, scope: object, *, spent: int = 6) -> object:
        return CONTRACT.CommittedLedgerCostEvidence(
            resume_scope=scope,
            ledger_path="docs/cycle-state/cycle-ledger.md",
            ledger_commit="a" * 40,
            ledger_sha256="b" * 64,
            spent_rounds=spent,
        )

    def test_committed_ledger_cost_resumes_without_a_prior_verdict(self) -> None:
        scope = cycle_a_resume_scope(CONTRACT)
        subject = CONTRACT.DeliveryPhaseMachine.rehydrate_committed_ledger_cost(
            bootstrap_pointers=cycle_a_bootstrap(CONTRACT),
            resume_scope=scope,
            evidence=self.committed_cost_evidence(scope),
            terminal_context=continuation_terminal_context(CONTRACT, scope),
        )
        self.assertEqual(subject.pointers.delivery_round, 6)
        self.assertIsNone(subject.pointers.verification_chain_head)
        self.assertIsNone(
            subject.begin_implementation_attempt(
                guide=CYCLE_A_RESUME_GUIDE,
                attempted_cards=CYCLE_A_CARDS,
            )
        )
        self.assertEqual(
            subject.pointers.pending_implementation_attempt.delivery_round, 7
        )
        self.assertIsNone(
            subject.pointers.pending_implementation_attempt.verification_feedback
        )

    def test_committed_ledger_cost_refuses_scope_or_digest_substitution(self) -> None:
        scope = cycle_a_resume_scope(CONTRACT)
        foreign = cycle_a_resume_scope(CONTRACT, active_round_bound=13)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "caller-derived resume scope"
        ):
            CONTRACT.DeliveryPhaseMachine.rehydrate_committed_ledger_cost(
                bootstrap_pointers=cycle_a_bootstrap(CONTRACT),
                resume_scope=scope,
                evidence=self.committed_cost_evidence(foreign),
                terminal_context=continuation_terminal_context(CONTRACT, scope),
            )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "digest"):
            CONTRACT.CommittedLedgerCostEvidence(
                resume_scope=scope,
                ledger_path="docs/cycle-state/cycle-ledger.md",
                ledger_commit="a" * 40,
                ledger_sha256="not-a-digest",
                spent_rounds=6,
            )

    def test_committed_ledger_cost_keeps_the_existing_bound(self) -> None:
        scope = cycle_a_resume_scope(CONTRACT, active_round_bound=6)
        subject = CONTRACT.DeliveryPhaseMachine.rehydrate_committed_ledger_cost(
            bootstrap_pointers=cycle_a_bootstrap(CONTRACT, round_bound=6),
            resume_scope=scope,
            evidence=self.committed_cost_evidence(scope),
            terminal_context=continuation_terminal_context(CONTRACT, scope),
        )
        blocked = subject.begin_implementation_attempt(
            guide=CYCLE_A_RESUME_GUIDE,
            attempted_cards=CYCLE_A_CARDS,
        )
        self.assertIsNotNone(blocked)
        self.assertEqual(blocked.stop_reason, CONTRACT.StopReason.BOUND)
        self.assertIsNone(subject.pointers.pending_implementation_attempt)

    def test_rehydration_rejects_gaps_duplicate_numbers_and_reordering(self) -> None:
        attempts = cycle_a_predecessor_attempts(CONTRACT)
        cases = {
            "gap": attempts[:2] + attempts[3:],
            "duplicate": attempts[:2]
            + (
                replace(
                    attempts[2],
                    delivery_round=2,
                    implementation_order=2,
                    verification_implementation_order=2,
                ),
            )
            + attempts[3:],
            "reordered": tuple(reversed(attempts)),
        }
        for label, mutated_attempts in cases.items():
            with (
                self.subTest(label=label),
                self.assertRaisesRegex(
                    CONTRACT.EvidenceViolation, "continuous 1..n order"
                ),
            ):
                cycle_a_continuation_evidence(
                    CONTRACT,
                    predecessor_attempts=mutated_attempts,
                )

    def test_rehydration_rejects_bad_sha_and_mismatched_package_tuple(self) -> None:
        attempts = cycle_a_predecessor_attempts(CONTRACT)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "canonical lowercase"):
            replace(attempts[0], verification_report_commit="F" * 40)

        foreign_identity = CONTRACT.ContinuationPackageIdentity(
            goal_doc="docs/impl-guides/foreign-goal.md",
            goal_sha256=TERMINAL_GOAL_DIGEST,
            first_guide=CYCLE_A_FIRST_GUIDE,
            parent_cycle=CYCLE_A_PARENT,
            severity_floor=CONTRACT.SeverityFloor.MEDIUM,
            start_profile="default",
            business_criterion_ids=TERMINAL_BUSINESS_CRITERIA,
        )
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "one continuation package"
        ):
            cycle_a_continuation_evidence(
                CONTRACT,
                predecessor_attempts=(
                    replace(attempts[0], package_identity=foreign_identity),
                    *attempts[1:],
                ),
            )

    def test_rehydration_rejects_exhausted_bound_and_resume_mismatch(self) -> None:
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "exhaust"):
            cycle_a_continuation_evidence(
                CONTRACT,
                resume_scope=cycle_a_resume_scope(CONTRACT, active_round_bound=6),
            )

        mismatched_scope = cycle_a_resume_scope(
            CONTRACT,
            resume_guide=CYCLE_A_FIRST_GUIDE,
            resume_cards=frozenset({f"{CYCLE_A_FIRST_GUIDE}#IMPL-01"}),
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "resume guide"):
            CONTRACT.DeliveryPhaseMachine.rehydrate_continuation(
                bootstrap_pointers=cycle_a_bootstrap(CONTRACT),
                resume_scope=mismatched_scope,
                evidence=cycle_a_continuation_evidence(
                    CONTRACT,
                    resume_scope=mismatched_scope,
                ),
                terminal_context=continuation_terminal_context(
                    CONTRACT, mismatched_scope
                ),
            )

    def test_rehydration_rejects_foreign_future_and_self_predecessor_heads(
        self,
    ) -> None:
        attempts = cycle_a_predecessor_attempts(CONTRACT)
        foreign = "docs/impl-guides/foreign-verify-report-20260821-0200.md"
        cases = {
            "foreign": replace(attempts[2], previous_verification_report=foreign),
            "future": replace(
                attempts[2],
                previous_verification_report=attempts[5].verification_report,
            ),
            "self": replace(
                attempts[2],
                previous_verification_report=attempts[2].verification_report,
            ),
        }
        for label, replacement in cases.items():
            with (
                self.subTest(label=label),
                self.assertRaisesRegex(
                    CONTRACT.EvidenceViolation, "earlier predecessor"
                ),
            ):
                cycle_a_continuation_evidence(
                    CONTRACT,
                    predecessor_attempts=(
                        *attempts[:2],
                        replacement,
                        *attempts[3:],
                    ),
                )

    def test_rehydration_rejects_reused_report_and_cross_role_artifacts(self) -> None:
        attempts = cycle_a_predecessor_attempts(CONTRACT)
        duplicate_report = replace(
            attempts[3], implementation_report=attempts[2].implementation_report
        )
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "artifacts must be unique"
        ):
            cycle_a_continuation_evidence(
                CONTRACT,
                predecessor_attempts=(*attempts[:3], duplicate_report, *attempts[4:]),
            )

        cross_role = replace(
            attempts[3],
            guide=attempts[0].implementation_report,
            implementation_guide=attempts[0].implementation_report,
            verification_guide=attempts[0].implementation_report,
        )
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "roles must not collide"
        ):
            cycle_a_continuation_evidence(
                CONTRACT,
                predecessor_attempts=(*attempts[:3], cross_role, *attempts[4:]),
            )

    def test_rehydration_requires_clean_bootstrap_and_fresh_target_observation(
        self,
    ) -> None:
        dirty_bootstrap = replace(
            cycle_a_bootstrap(CONTRACT),
            latest_implementation_report="docs/impl-guides/resume-impl-report-20260821-0200.md",
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "no inherited"):
            CONTRACT.DeliveryPhaseMachine.rehydrate_continuation(
                bootstrap_pointers=dirty_bootstrap,
                resume_scope=cycle_a_resume_scope(CONTRACT),
                evidence=cycle_a_continuation_evidence(CONTRACT),
                terminal_context=continuation_terminal_context(
                    CONTRACT, cycle_a_resume_scope(CONTRACT)
                ),
            )

        narrowed_scope = cycle_a_resume_scope(
            CONTRACT,
            target_findings=frozenset({next(iter(CYCLE_A_TARGET_FINDINGS))}),
        )
        with self.assertRaisesRegex(CONTRACT.ScopeViolation, "target refs must equal"):
            CONTRACT.DeliveryPhaseMachine.rehydrate_continuation(
                bootstrap_pointers=cycle_a_bootstrap(CONTRACT),
                resume_scope=narrowed_scope,
                evidence=cycle_a_continuation_evidence(
                    CONTRACT,
                    resume_scope=narrowed_scope,
                ),
                terminal_context=continuation_terminal_context(
                    CONTRACT, narrowed_scope
                ),
            )

    def test_rehydration_requires_the_full_caller_derived_resume_scope(self) -> None:
        canonical_scope = cycle_a_resume_scope(CONTRACT)
        foreign_identity = CONTRACT.ContinuationPackageIdentity(
            goal_doc="docs/impl-guides/foreign-goal.md",
            goal_sha256=TERMINAL_GOAL_DIGEST,
            first_guide="docs/impl-guides/foreign-first-guide.md",
            parent_cycle="docs/impl-guides/foreign-parent-cycle.md",
            severity_floor=CONTRACT.SeverityFloor.MEDIUM,
            start_profile="default",
            business_criterion_ids=TERMINAL_BUSINESS_CRITERIA,
        )
        cases = {
            "foreign package": cycle_a_resume_scope(
                CONTRACT,
                package_identity=foreign_identity,
            ),
            "foreign bound": cycle_a_resume_scope(CONTRACT, active_round_bound=99),
            "singleton scope": cycle_a_resume_scope(
                CONTRACT,
                resume_cards=frozenset({next(iter(CYCLE_A_CARDS))}),
                target_findings=frozenset({next(iter(CYCLE_A_TARGET_FINDINGS))}),
            ),
        }
        for label, foreign_scope in cases.items():
            with (
                self.subTest(scope=label),
                self.assertRaisesRegex(
                    CONTRACT.EvidenceViolation,
                    "caller-derived resume scope",
                ),
            ):
                CONTRACT.DeliveryPhaseMachine.rehydrate_continuation(
                    bootstrap_pointers=cycle_a_bootstrap(CONTRACT),
                    resume_scope=canonical_scope,
                    evidence=cycle_a_continuation_evidence(
                        CONTRACT,
                        resume_scope=foreign_scope,
                    ),
                    terminal_context=continuation_terminal_context(
                        CONTRACT, canonical_scope
                    ),
                )

    def test_resume_scope_rejects_malformed_local_authority(self) -> None:
        identity = cycle_a_package_identity(CONTRACT)
        cases = {
            "no roots": {
                "resume_roots": (),
                "message": "non-empty ordered",
            },
            "duplicate roots": {
                "resume_roots": CYCLE_A_ROOTS + (CYCLE_A_ROOTS[0],),
                "message": "duplicate-free",
            },
            "nonpositive bound": {
                "active_round_bound": 0,
                "message": "bound must be positive",
            },
            "foreign card guide": {
                "resume_cards": frozenset({"docs/impl-guides/foreign.md#IMPL-01"}),
                "message": "must belong to the exact resume guide",
            },
            "foreign target root": {
                "target_findings": frozenset({"docs/audits/foreign.md#OP-01"}),
                "message": "must belong to the exact resume roots",
            },
        }
        for label, mutation in cases.items():
            values = {
                "package_identity": identity,
                "resume_guide": CYCLE_A_RESUME_GUIDE,
                "resume_roots": CYCLE_A_ROOTS,
                "active_round_bound": 12,
                "resume_cards": CYCLE_A_CARDS,
                "target_findings": CYCLE_A_TARGET_FINDINGS,
            }
            message = mutation.pop("message")
            values.update(mutation)
            with (
                self.subTest(scope=label),
                self.assertRaisesRegex(CONTRACT.ContractViolation, message),
            ):
                CONTRACT.ContinuationResumeScope(**values)

    def test_rehydration_rejects_historical_collisions_at_entry(self) -> None:
        evidence = cycle_a_continuation_evidence(CONTRACT)
        predecessor = evidence.predecessor_attempts[0]
        historical_resume_scope = cycle_a_resume_scope(
            CONTRACT,
            resume_guide=predecessor.guide,
            resume_cards=frozenset({f"{predecessor.guide}#IMPL-01"}),
        )
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation,
            "resume guide must not reuse",
        ):
            CONTRACT.DeliveryPhaseMachine.rehydrate_continuation(
                bootstrap_pointers=replace(
                    cycle_a_bootstrap(CONTRACT),
                    current_guide=predecessor.guide,
                ),
                resume_scope=historical_resume_scope,
                evidence=cycle_a_continuation_evidence(
                    CONTRACT,
                    resume_scope=historical_resume_scope,
                ),
                terminal_context=continuation_terminal_context(
                    CONTRACT, historical_resume_scope
                ),
            )

        for label, path in (
            ("implementation report", predecessor.implementation_report),
            ("verification report", predecessor.verification_report),
        ):
            with (
                self.subTest(source_role=label),
                self.assertRaisesRegex(
                    CONTRACT.EvidenceViolation,
                    "source/report roles must not reuse",
                ),
            ):
                cycle_a_machine(
                    CONTRACT,
                    bootstrap=replace(
                        cycle_a_bootstrap(CONTRACT),
                        entry_projection=path,
                    ),
                )

    def test_rehydration_retains_history_as_unreusable_artifacts(self) -> None:
        subject = cycle_a_machine(CONTRACT)
        self.assertIsNone(
            subject.begin_implementation_attempt(
                guide=CYCLE_A_RESUME_GUIDE,
                attempted_cards=CYCLE_A_CARDS,
            )
        )
        predecessor_report = (
            cycle_a_continuation_evidence(CONTRACT)
            .predecessor_attempts[0]
            .implementation_report
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "must be fresh"):
            subject.accept_implementation(
                CONTRACT.ImplementationEvidence(
                    report=predecessor_report,
                    guide=CYCLE_A_RESUME_GUIDE,
                    order=7,
                    attempted_cards=CYCLE_A_CARDS,
                )
            )

    def test_pointer_delivery_round_mutations_cannot_fabricate_or_reset_authority(
        self,
    ) -> None:
        ordinary = machine(round_bound=12)
        object.__setattr__(ordinary.pointers, "delivery_round", 6)
        self.assertEqual(ordinary.pointers.delivery_round, 0)
        self.assertIn("delivery_round: 0/12", ordinary.pointers.render())
        self.assertIsNone(
            ordinary.begin_implementation_attempt(
                guide=GUIDE,
                attempted_cards=CARDS,
            )
        )
        ordinary_pending = ordinary.pointers.pending_implementation_attempt
        self.assertIsNotNone(ordinary_pending)
        assert ordinary_pending is not None
        self.assertEqual(ordinary_pending.delivery_round, 1)

        subject = cycle_a_machine(CONTRACT)
        object.__setattr__(subject.pointers, "round_bound", 99)
        object.__setattr__(subject.pointers, "delivery_round", 0)
        self.assertEqual(subject.pointers.delivery_round, 6)
        self.assertEqual(subject.pointers.round_bound, 12)
        self.assertIn("delivery_round: 6/12", subject.pointers.render())
        self.assertIsNone(
            subject.begin_implementation_attempt(
                guide=CYCLE_A_RESUME_GUIDE,
                attempted_cards=CYCLE_A_CARDS,
            )
        )
        pending = subject.pointers.pending_implementation_attempt
        self.assertIsNotNone(pending)
        assert pending is not None
        self.assertEqual(subject.pointers.delivery_round, 7)
        self.assertEqual(pending.delivery_round, 7)
        object.__setattr__(subject.pointers, "delivery_round", 0)
        self.assertIn("delivery_round: 7/12", subject.pointers.render())
        self.assertIn("round=7", subject.pointers.render())

    def test_private_round_writers_reject_public_counter_replacement(self) -> None:
        subject = machine(round_bound=12)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "must be an int"):
            subject._install_delivery_round("6")
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "between zero"):
            subject._install_delivery_round(13)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "round bound"):
            subject._replace_pointers(round_bound=99)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "delivery round"):
            subject._replace_pointers(delivery_round=6)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation,
            "authoritative round bound",
        ):
            subject.pointers = replace(subject.pointers, round_bound=99)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation,
            "authoritative delivery round",
        ):
            subject.pointers = replace(subject.pointers, delivery_round=6)

    def test_rehydration_rejects_a_serial_predecessor_chain(self) -> None:
        attempts = cycle_a_predecessor_attempts(CONTRACT)
        serial_attempts = tuple(
            replace(
                attempt,
                previous_verification_report=(
                    None if index == 0 else attempts[index - 1].verification_report
                ),
            )
            for index, attempt in enumerate(attempts)
        )
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "requires divergent predecessor evidence"
        ):
            cycle_a_continuation_evidence(
                CONTRACT,
                predecessor_attempts=serial_attempts,
            )

    def test_rehydration_accepts_singleton_predecessor_as_divergent_cost_only(
        self,
    ) -> None:
        attempts = cycle_a_predecessor_attempts(CONTRACT)[:1]
        subject = cycle_a_machine(
            CONTRACT,
            evidence=cycle_a_continuation_evidence(
                CONTRACT,
                predecessor_attempts=attempts,
            ),
        )

        self.assertEqual(subject.pointers.delivery_round, 1)
        self.assertEqual(subject.pointers.round_bound, 12)
        self.assertIsNone(subject.pointers.pending_implementation_attempt)
        self.assertIsNone(subject.pointers.latest_implementation_report)
        self.assertIsNone(subject.pointers.verification_chain_head)
        self.assertEqual(subject.pointers.current_guide, CYCLE_A_RESUME_GUIDE)
        self.assertEqual(
            subject._continuation_predecessor_artifact_paths,
            frozenset(
                {
                    attempts[0].guide,
                    attempts[0].implementation_report,
                    attempts[0].verification_report,
                }
            ),
        )

    def test_serial_constructor_and_resumed_new_verification_keep_head_rules(
        self,
    ) -> None:
        serial = machine(round_bound=12)
        first_dirty_pass(serial)
        self.assertIsNone(
            admit_and_accept_implementation(
                serial,
                implementation(IMPL_2, 2, frozenset({CARD_B}), VERIFY_1),
            )
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "exact previous"):
            serial.accept_verification(
                verification(
                    report=VERIFY_2,
                    implementation_report=IMPL_2,
                    implementation_order=2,
                    previous=None,
                    outcomes={CARD_A: "not checked", CARD_B: "verified"},
                )
            )

        subject = cycle_a_machine(CONTRACT)
        self.assertIsNone(
            subject.begin_implementation_attempt(
                guide=CYCLE_A_RESUME_GUIDE,
                attempted_cards=CYCLE_A_CARDS,
            )
        )
        resumed_impl = (
            "docs/impl-guides/session-learnings-impl-guide-20260819-1620-"
            "impl-report-20260821-0200.md"
        )
        subject.accept_implementation(
            CONTRACT.ImplementationEvidence(
                report=resumed_impl,
                guide=CYCLE_A_RESUME_GUIDE,
                order=7,
                attempted_cards=CYCLE_A_CARDS,
            )
        )
        predecessor_head = (
            cycle_a_continuation_evidence(CONTRACT)
            .predecessor_attempts[-1]
            .verification_report
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "exact previous"):
            subject.accept_verification(
                CONTRACT.VerificationEvidence(
                    report=(
                        "docs/impl-guides/session-learnings-impl-guide-20260819-1620-"
                        "verify-report-20260821-0201.md"
                    ),
                    guide=CYCLE_A_RESUME_GUIDE,
                    implementation_report=resumed_impl,
                    implementation_order=7,
                    previous_verification_report=predecessor_head,
                    outcomes=dict.fromkeys(CYCLE_A_CARDS, "verified"),
                    target_open_ivs={},
                    global_checks=CONTRACT.GlobalChecks(True, True, True),
                )
            )

    def test_standalone_and_parented_packages_rehydrate_alike(self) -> None:
        """The sole nonzero entry must admit a Goal package with no parent cycle."""

        def rehydrated(parent_cycle: str) -> object:
            scope = cycle_a_resume_scope(
                CONTRACT,
                package_identity=cycle_a_package_identity(
                    CONTRACT,
                    parent_cycle=parent_cycle,
                ),
            )
            return cycle_a_machine(CONTRACT, resume_scope=scope)

        standalone = rehydrated(CONTRACT.STANDALONE_PARENT_CYCLE)
        parented = rehydrated(CYCLE_A_PARENT)

        for label, subject, expected_parent, expected_stem in (
            (
                "standalone",
                standalone,
                CONTRACT.STANDALONE_PARENT_CYCLE,
                PurePosixPath(CYCLE_A_FIRST_GUIDE).stem,
            ),
            (
                "parented",
                parented,
                CYCLE_A_PARENT,
                PurePosixPath(CYCLE_A_PARENT).stem,
            ),
        ):
            with self.subTest(label=label):
                self.assertEqual(subject.phase, CONTRACT.Phase.IMPLEMENT)
                self.assertEqual(subject.target_cards, CYCLE_A_CARDS)
                self.assertEqual(subject.target_findings, CYCLE_A_TARGET_FINDINGS)
                self.assertEqual(
                    subject.terminal_package_context.parent_cycle,
                    expected_parent,
                )
                self.assertEqual(
                    CONTRACT._canonical_terminal_ledger_stem(
                        subject.terminal_package_context
                    ),
                    expected_stem,
                )
                self.assertIsNone(
                    subject.begin_implementation_attempt(
                        guide=CYCLE_A_RESUME_GUIDE,
                        attempted_cards=CYCLE_A_CARDS,
                    )
                )

        standalone_state = dict(rehydrated(CONTRACT.STANDALONE_PARENT_CYCLE).__dict__)
        parented_state = dict(rehydrated(CYCLE_A_PARENT).__dict__)
        self.assertEqual(
            replace(
                standalone_state.pop("_terminal_context"),
                parent_cycle=CYCLE_A_PARENT,
            ),
            parented_state.pop("_terminal_context"),
        )
        self.assertEqual(standalone_state, parented_state)

    def test_every_parent_cycle_reader_admits_one_exact_set(self) -> None:
        """The continuation and terminal package tuples may never drift apart."""

        admitted = (CONTRACT.STANDALONE_PARENT_CYCLE, CYCLE_A_PARENT)
        refused = (
            "",
            " ",
            "none",
            "none - standalone goal",
            "none — standalone goal ",
            "None — Standalone Goal",
            "this cycle has none — standalone goal as its parent",
            "docs/impl-guides/review-cycle-parent.txt",
            "docs/impl-guides/",
            "/docs/impl-guides/review-cycle-parent.md",
            "docs/../impl-guides/review-cycle-parent.md",
            "docs/impl-guides/*.md",
            f"{CYCLE_A_PARENT}#OP-01",
        )

        readers = {
            "continuation package identity": lambda value: cycle_a_package_identity(
                CONTRACT,
                parent_cycle=value,
            ),
            "terminal package context": lambda value: terminal_package_context(
                CONTRACT,
                parent_cycle=value,
            ),
        }
        for reader, build in readers.items():
            for value in admitted:
                with self.subTest(reader=reader, admitted=value):
                    self.assertEqual(build(value).parent_cycle, value)
            for value in refused:
                with (
                    self.subTest(reader=reader, refused=value),
                    self.assertRaises(CONTRACT.EvidenceViolation),
                ):
                    build(value)

    def test_standalone_sentinel_never_weakens_the_package_equality(self) -> None:
        """Admitting the sentinel must not let two packages disagree."""

        standalone_scope = cycle_a_resume_scope(
            CONTRACT,
            package_identity=cycle_a_package_identity(
                CONTRACT,
                parent_cycle=CONTRACT.STANDALONE_PARENT_CYCLE,
            ),
        )
        for label, parent_cycle in (
            ("parented context", CYCLE_A_PARENT),
            ("standalone identity", CONTRACT.STANDALONE_PARENT_CYCLE),
        ):
            scope = (
                standalone_scope
                if label == "parented context"
                else cycle_a_resume_scope(CONTRACT)
            )
            with (
                self.subTest(label=label),
                self.assertRaisesRegex(
                    CONTRACT.EvidenceViolation,
                    "must equal the exact resume package",
                ),
            ):
                cycle_a_machine(
                    CONTRACT,
                    resume_scope=scope,
                    terminal_context=replace(
                        continuation_terminal_context(CONTRACT, scope),
                        parent_cycle=parent_cycle,
                    ),
                )


class CycleAContinuationDocumentationTests(unittest.TestCase):
    """The divergent-ledger route must be visible where dispatch actually occurs."""

    SURFACES = {
        "phase reference": (
            REFERENCE,
            "## Divergent continuation rehydration",
            (
                "DeliveryPhaseMachine.rehydrate_continuation",
                "Markdown/Git facts",
                "caller-derived `ContinuationResumeScope`",
                "package tuple/roots/bound/cards/findings",
                "fresh `O(0)`",
                "Divergent ledger: cost-only",
                "`ContinuationRehydrationEvidence`",
                "Scope/evidence match",
                "continuous records",
                "derive count",
                "`delivery_round: 0/N`",
                "no admission/head/outcomes/IVs/effect/checks",
                "Cycle A `6/12` admits 19 cards as attempt 7/12",
                "Ordinary constructor",
                "`delivery_round = 6`",
                "direct `/start-impl` are refused",
                "serial paths replay",
            ),
        ),
        "Goal loop": (
            GOAL_LOOP_REFERENCE,
            "## Divergent blocked-ledger continuation",
            (
                "DeliveryPhaseMachine.rehydrate_continuation",
                "fresh `O(0)`",
                "not serial replay",
                "caller-derived `ContinuationResumeScope` (tuple/roots/bound/cards/findings)",
                "cost-only",
                "no head/outcomes/IVs/checks",
                "19-card",
                "session-learnings-impl-guide-20260819-1620.md",
                "attempt 7/12",
                "manual/direct BLOCKED",
                "serial replay",
                "scope/Goal unchanged",
            ),
        ),
        "Review Cycle": (
            DIVERGENT_LEDGER_DISPATCH,
            "## Divergent blocked ledger",
            (
                "DeliveryPhaseMachine.rehydrate_continuation",
                "before `/start-impl`",
                "fresh `O(0)`",
                "caller-derived `ContinuationResumeScope` (package tuple/roots/bound/cards/findings)",
                "cost-only",
                "no head/outcomes/IVs/checks",
                "19-card",
                "session-learnings-impl-guide-20260819-1620.md",
                "attempt 7/12",
                "manual/direct refused",
                "serial paths replay",
                "scope/Goal unchanged",
            ),
        ),
        "start-impl": (
            START_IMPL_SKILL,
            "### Restore before admission",
            (
                "round_close.py replay",
                "bootstraps carried historical cost",
                "ContinuationResumeScope",
                "DeliveryPhaseMachine.rehydrate_continuation",
                "imports no verification-chain head or outcomes",
                "round_close.py resume",
                "--verification <exact head> --ledger <ledger>",
                "reconstruct its rounds and dirty subset first",
                "Never reset cost or copy a head onto a bootstrap",
            ),
        ),
    }

    @staticmethod
    def _section(text: str, heading: str) -> str:
        start = text.index(heading)
        candidates = (
            index
            for marker in ("\n## ", "\n### ")
            if (index := text.find(marker, start + len(heading))) != -1
        )
        end = min(candidates, default=len(text))
        return text[start:end]

    @classmethod
    def _surface_has_required_clauses(
        cls,
        *,
        text: str,
        heading: str,
        clauses: tuple[str, ...],
    ) -> bool:
        section = " ".join(cls._section(text, heading).split())
        return all(" ".join(clause.split()) in section for clause in clauses)

    def test_all_dispatchers_require_typed_rehydration_for_a_divergent_ledger(
        self,
    ) -> None:
        for label, (path, heading, clauses) in self.SURFACES.items():
            with self.subTest(surface=label):
                text = path.read_text(encoding="utf-8")
                self.assertTrue(
                    self._surface_has_required_clauses(
                        text=text,
                        heading=heading,
                        clauses=clauses,
                    ),
                    f"{label} omits a required typed-continuation clause",
                )

    def test_each_dispatcher_clause_is_local_and_cannot_be_satisfied_elsewhere(
        self,
    ) -> None:
        for label, (path, heading, clauses) in self.SURFACES.items():
            with self.subTest(surface=label):
                text = path.read_text(encoding="utf-8")
                section = self._section(text, heading)
                clause = next(
                    clause for clause in reversed(clauses) if section.count(clause) == 1
                )
                self.assertIn(clause, section)
                mutated = (
                    text.replace(
                        section, section.replace(clause, "removed clause", 1), 1
                    )
                    + f"\n## Superficial mention\n{clause}\n"
                )
                self.assertFalse(
                    self._surface_has_required_clauses(
                        text=mutated,
                        heading=heading,
                        clauses=clauses,
                    ),
                    f"{label} accepted a continuation clause outside its dispatch section",
                )
                for other_label, (
                    other_path,
                    other_heading,
                    other_clauses,
                ) in self.SURFACES.items():
                    if other_label == label:
                        continue
                    self.assertTrue(
                        self._surface_has_required_clauses(
                            text=other_path.read_text(encoding="utf-8"),
                            heading=other_heading,
                            clauses=other_clauses,
                        ),
                        f"mutating {label} changed {other_label}'s independent route",
                    )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_review_cycle_cites_the_moved_reference_conditionally_in_its_section(
        self,
    ) -> None:
        skill = REVIEW_CYCLE_SKILL.read_text(encoding="utf-8")
        heading = "### Divergent blocked ledger"

        def conditional_citations(text: str) -> list[str]:
            surface = self._section(text, heading)
            return [
                line.strip()
                for line in surface.splitlines()
                if "references/divergent-ledger-dispatch.md" in line
                and set(re.findall(r"\w+", line.casefold())) & CONDITION_MARKERS
            ]

        citations = conditional_citations(skill)
        self.assertEqual(len(citations), 1)
        citation = citations[0]
        self.assertNotIn("divergent-ledger-dispatch.md", mandatory_references(skill))
        self.assertFalse(
            any(
                path.resolve() == DIVERGENT_LEDGER_DISPATCH.resolve()
                for skill_name in skill_files()
                for path in invocation_files(skill_name)
            )
        )

        without_citation = skill.replace(citation, "", 1)
        self.assertFalse(conditional_citations(without_citation))

    def test_phase_reference_keeps_the_ordinary_constructor_as_the_prohibited_shortcut(
        self,
    ) -> None:
        path, heading, clauses = self.SURFACES["phase reference"]
        section = self._section(path.read_text(encoding="utf-8"), heading)
        self.assertIn("Ordinary constructor", section)
        self.assertIn("`delivery_round = 6`", section)
        self.assertIn("direct `/start-impl` are refused", section)
        self.assertTrue(
            self._surface_has_required_clauses(
                text=path.read_text(encoding="utf-8"),
                heading=heading,
                clauses=clauses,
            )
        )

    def test_cost_only_dispatch_mutation_is_not_a_serial_replay(self) -> None:
        for label, (path, heading, clauses) in self.SURFACES.items():
            with self.subTest(surface=label):
                text = path.read_text(encoding="utf-8")
                section = self._section(text, heading)
                cost_clause = (
                    "cost-only"
                    if "cost-only" in section
                    else "bootstraps carried historical cost"
                    if label == "start-impl"
                    else "cost/provenance only"
                )
                self.assertIn(cost_clause, section)
                mutated = text.replace(
                    section,
                    section.replace(cost_clause, "serialized predecessor state", 1),
                    1,
                )
                self.assertFalse(
                    self._surface_has_required_clauses(
                        text=mutated,
                        heading=heading,
                        clauses=clauses,
                    ),
                    f"{label} accepted a serialized-adoption mutation",
                )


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

    def test_delivery_round_contract_is_one_attempt_not_a_wave_or_ledger_tick(
        self,
    ) -> None:
        phase_reference = " ".join(REFERENCE.read_text(encoding="utf-8").split())
        review_cycle = " ".join(REVIEW_CYCLE_SKILL.read_text(encoding="utf-8").split())
        goal_loop = " ".join(GOAL_LOOP_REFERENCE.read_text(encoding="utf-8").split())
        start_impl = " ".join(START_IMPL_SKILL.read_text(encoding="utf-8").split())

        self.assertEqual(CONTRACT.DEFAULT_ROUND_BOUND, 5)
        self.assertEqual(
            CONTRACT.DeliveryPhaseMachine.MAX_DELIVERY_ROUNDS,
            CONTRACT.DEFAULT_ROUND_BOUND,
        )
        self.assertIn("## Delivery-round boundary", phase_reference)
        self.assertIn(
            "counts one executable `/start-impl` attempt ending in its fresh independent",
            phase_reference,
        )
        self.assertIn(
            "the bound fires before implementation attempt `N + 1`",
            phase_reference,
        )
        self.assertIn(
            "plan-selected positive integer `N` is cycle-wide",
            review_cycle,
        )
        self.assertIn(
            "each dirty exact repair `/start-impl` → verify",
            review_cycle,
        )
        self.assertIn(
            "every dirty exact repair → fresh verify is the next",
            goal_loop,
        )
        self.assertIn("plan-selected positive bound `N`", goal_loop)
        self.assertIn(
            "selected numeric `N` and its numeric `N + 1`",
            goal_loop,
        )
        self.assertIn("dla próby {N + 1} po {N}-tym verify", goal_loop)
        recovery = (
            "PROCEED at expected HEAD: native shared writers need start-native PASS, others CLEAN; "
            "otherwise STOP. Never run Git recovery or discard work."
        )
        self.assertIn(recovery, WORKER_PROTOCOL.read_text(encoding="utf-8"))
        self.assertIn("tools/context_packet.py full-prefix", start_impl)
        collapsed_start = " ".join(start_impl.split())
        self.assertIn("emit", collapsed_start)
        self.assertIn("unchanged", collapsed_start)

    def test_target_iv_replan_gate_is_wired_through_operator_docs(self) -> None:
        documents = (
            (REFERENCE, "Cumulatively dirty cards take precedence"),
            (REVIEW_CYCLE_SKILL, "Cumulatively dirty cards take precedence"),
            (
                GOAL_LOOP_REFERENCE,
                "Cumulatively dirty cards repair their exact selection on the same guide, even with target IVs",
            ),
            (
                START_IMPL_SKILL,
                "While measured dirty cards remain, repair the exact same-guide selection first",
            ),
        )
        for document, required in documents:
            with self.subTest(document=document.name):
                self.assertIn(
                    required,
                    " ".join(document.read_text(encoding="utf-8").split()),
                )

    def test_delivery_round_identity_mutations_redden_subject_branch_contract(
        self,
    ) -> None:
        """A round is one subject/branch attempt, never a scheduling-unit counter."""

        source = REVIEW_CYCLE_SKILL.read_text(encoding="utf-8")
        subject_identity = (
            "one executable implementation → fresh independent\n"
            "verification attempt for one admitted topic/subject/branch"
        )
        non_equivalence = (
            "It is **not** a counter of guides, steps, workstreams, phases, guide execution waves, outcomes,\n"
            "or `O(n)` observations."
        )
        dirty_repair = "each dirty exact repair `/start-impl` → verify"

        def has_explicit_identity(document: str) -> bool:
            return (
                subject_identity in document
                and non_equivalence in document
                and dirty_repair in document
            )

        self.assertTrue(has_explicit_identity(source))
        for mutation, old, new in (
            (
                "workstream-in-place-of-subject",
                subject_identity,
                "one implementation workstream",
            ),
            (
                "counter-in-place-of-non-equivalence",
                non_equivalence,
                "It is a counter of steps.",
            ),
            (
                "ledger-observation-omitted",
                "or `O(n)` observations.",
                "",
            ),
            (
                "dirty-repair-no-longer-counts",
                dirty_repair,
                "each dirty exact repair stays in the previous attempt",
            ),
        ):
            with self.subTest(mutation=mutation):
                self.assertEqual(
                    source.count(old), 1, f"mutation target is not unique: {old!r}"
                )
                mutated = source.replace(old, new, 1)
                self.assertFalse(has_explicit_identity(mutated))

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

    def test_the_printout_bounds_o_n_and_states_its_equivalence(self) -> None:
        text = REFERENCE.read_text(encoding="utf-8")
        start = text.index("## Mandatory phase printout")
        end = text.index("## Conformance phases", start)
        printout = text[start:end]
        block = printout.split("```text", 1)[1].split("```", 1)[0]
        fields = {
            line.split(":", 1)[0].strip(): line.split(":", 1)[1].strip()
            for line in block.splitlines()
            if ":" in line
        }
        self.assertEqual(len(fields), len(MANDATORY_PHASE_FIELDS))
        open_set_field = fields["O(n)"]
        self.assertFalse(open_set_field.startswith("["))
        self.assertRegex(open_set_field, r"(?i)\bdigest\b")
        self.assertRegex(open_set_field, r"(?i)\bcardinality\b")
        self.assertRegex(open_set_field, r"(?i)global")
        # The two deltas stay full literal enumerations; the reconstruction needs them.
        for delta in ("left(n)", "entered(n)"):
            with self.subTest(field=delta):
                self.assertTrue(fields[delta].startswith("["))
                self.assertRegex(fields[delta], r"(?i)\ball\b")

        collapsed = " ".join(printout.split())
        self.assertIn("bounded stand-in", collapsed)
        self.assertIn(
            "stored `O(n-1)` minus the printed `left(n)` plus the printed "
            "`entered(n)` re-derives `O(n)` exactly",
            collapsed,
        )
        self.assertIn("printed digest", collapsed)
        self.assertIn("Cardinality alone never satisfies the check", collapsed)
        self.assertIn(
            "no cache, registry, sidecar, or second state store holds the digest",
            collapsed,
        )

    def test_the_emitting_skill_prints_the_same_bounded_o_n_as_the_machine(
        self,
    ) -> None:
        """`review-cycle` emits the printout; the phase machine only defines it.

        The two drifted once already: the machine bounded `O(n)` to a digest plus
        cardinality while the skill still told its agent to print exact identities
        in `O(n)`, and only the machine's side was pinned. This assertion is paired
        deliberately — it reads both documents and fails when either one moves
        without the other, so neither side can be changed alone again.
        """

        skill = REVIEW_CYCLE_SKILL.read_text(encoding="utf-8")
        machine = REFERENCE.read_text(encoding="utf-8")

        # The skill's own instruction for `O(n)`, sliced out of the surrounding
        # prose. Reading the whole document instead would find "digest" and
        # "cardinality" somewhere on the page whatever the instruction says,
        # which is a control that cannot fail.
        skill_open_set_marker = "Print `O(n)` as "
        skill_exact_marker = "Print exact identities in "
        ledger_heading = "| O(n) digest + cardinality |"

        def machine_open_set_field(document: str) -> str:
            printout = document[
                document.index("## Mandatory phase printout") : document.index(
                    "## Conformance phases"
                )
            ]
            block = printout.split("```text", 1)[1].split("```", 1)[0]
            for line in block.splitlines():
                if line.startswith("O(n):"):
                    return line.split(":", 1)[1].strip()
            return ""

        def skill_field(document: str, marker: str) -> str:
            collapsed = " ".join(document.split())
            if marker not in collapsed:
                return ""
            tail = collapsed[collapsed.index(marker) + len(marker) :]
            return tail.split(". ", 1)[0]

        def pins_the_bounded_form(skill_text: str, machine_text: str) -> bool:
            """The whole two-document contract, as one predicate every mutation feeds."""

            machine_field = machine_open_set_field(machine_text)
            if machine_field.startswith("[") or not (
                "digest" in machine_field and "cardinality" in machine_field
            ):
                return False
            skill_open_set = skill_field(skill_text, skill_open_set_marker)
            if not (
                "SHA-256 digest" in skill_open_set and "cardinality" in skill_open_set
            ):
                return False
            skill_exact = skill_field(skill_text, skill_exact_marker)
            if "`O(n)`" in skill_exact:
                return False
            if not all(
                field in skill_exact
                for field in ("`left(n)`", "`entered(n)`", "target subset")
            ):
                return False
            return ledger_heading in skill_text and "exact O(n)" not in skill_text

        self.assertTrue(pins_the_bounded_form(skill, machine))

        # Every mutation must break that one predicate. Each is applied to the
        # document it belongs to; the other document is passed unchanged, so a
        # mutation is only ever credited for the side it actually moved.
        for mutation, skill_text, machine_text in (
            (
                "skill-reverts-o-n-to-exact-identities",
                skill.replace(
                    "Print `O(n)` as one SHA-256 digest over its canonically "
                    "ordered refs plus that set's cardinality —\nthe bounded form "
                    "`references/prototype-delivery-phase-machine.md` pins, where "
                    "cardinality alone\nnever satisfies the check. Print exact "
                    "identities in `left(n)`, `entered(n)`, and the target\n"
                    "subset; counts never replace them there.",
                    "Print exact identities in `O(n)`, `left(n)`, `entered(n)`, "
                    "and the target subset; counts never\nreplace them.",
                    1,
                ),
                machine,
            ),
            (
                "skill-ledger-heading-reverts",
                skill.replace(ledger_heading, "| exact O(n) |", 1),
                machine,
            ),
            (
                "machine-drops-the-bound",
                skill,
                machine.replace(
                    "O(n): {sha256 digest of the canonically ordered globally open "
                    "refs}, cardinality {n}",
                    "O(n): [{all exact globally open refs}]",
                    1,
                ),
            ),
        ):
            with self.subTest(mutation=mutation):
                self.assertNotEqual(
                    (skill_text, machine_text),
                    (skill, machine),
                    f"mutation {mutation} changed nothing",
                )
                self.assertFalse(pins_the_bounded_form(skill_text, machine_text))

        # Turning any of the three exact fields into a digest breaks the same
        # predicate. The replacement is scoped to the exact-identity sentence,
        # not to the first occurrence in the file — `left(n)` appears five lines
        # earlier in the definition list, and mutating that one proves nothing.
        exact_sentence = (
            "Print exact identities in `left(n)`, `entered(n)`, and the target\n"
            "subset; counts never replace them there."
        )
        self.assertEqual(skill.count(exact_sentence), 1)
        for field in ("`left(n)`", "`entered(n)`", "the target\nsubset"):
            with self.subTest(digested=field):
                mutated = skill.replace(
                    exact_sentence,
                    exact_sentence.replace(field, "a digest of them"),
                    1,
                )
                self.assertNotEqual(mutated, skill)
                self.assertFalse(pins_the_bounded_form(mutated, machine))

    def test_the_opened_interface_gate_retires_both_preludes(self) -> None:
        text = REFERENCE.read_text(encoding="utf-8")
        start = text.index("## Invocation-interface gate")
        end = text.index("## Blocked ledger", start)
        gate = " ".join(text[start:end].split())

        for active_form in (
            "/start-impl {guide} {repair IDs} {exact verify report}",
            "/impl-verify {guide} {exact impl report}",
        ):
            with self.subTest(active_form=active_form):
                self.assertIn(active_form, gate)
        for retired in (
            "Verification feedback: {exact verify report}",
            "Implementation report under test: {exact impl report}",
        ):
            with self.subTest(retired=retired):
                self.assertNotIn(retired, gate)
        self.assertIn("are the active invocations", gate)
        self.assertIn(
            "passing tests without independent card verification never open a gate",
            gate,
        )

    def test_an_open_gate_emits_no_prelude_on_either_route(self) -> None:
        """The machine half of the retirement: an argument replaces the announcement.

        The closed branch keeps its prelude — there the path reaches the callee by
        no other route — so both directions are asserted and neither can be
        satisfied by deleting the field.
        """
        gate_open = CONTRACT.invocation_interface_gate_open(
            interface_cards=CARDS,
            independently_verified_cards=CARDS,
            phase_contract_tests_green=True,
        )
        self.assertTrue(gate_open)

        repair_open = CONTRACT.plan_implementation_invocation(
            route=CONTRACT.ImplementationRoute.REPAIR,
            guide=GUIDE,
            repair_cards=frozenset({CARD_B}),
            verification_feedback=VERIFY_1,
            interface_gate_open=True,
        )
        self.assertIsNone(repair_open.prelude)
        self.assertIn(VERIFY_1, repair_open.command)

        repair_closed = CONTRACT.plan_implementation_invocation(
            route=CONTRACT.ImplementationRoute.REPAIR,
            guide=GUIDE,
            repair_cards=frozenset({CARD_B}),
            verification_feedback=VERIFY_1,
            interface_gate_open=False,
        )
        self.assertEqual(repair_closed.prelude, f"Verification feedback: {VERIFY_1}")

        verify_open = CONTRACT.plan_verification_invocation(
            route=CONTRACT.VerificationRoute.INITIAL,
            guide=GUIDE,
            implementation_report=IMPL_1,
            implementation_order=1,
            chain_head_implementation_order=0,
            interface_gate_open=True,
        )
        self.assertIsNone(verify_open.prelude)
        self.assertIn(IMPL_1, verify_open.command)

        verify_closed = CONTRACT.plan_verification_invocation(
            route=CONTRACT.VerificationRoute.INITIAL,
            guide=GUIDE,
            implementation_report=IMPL_1,
            implementation_order=1,
            chain_head_implementation_order=0,
            interface_gate_open=False,
        )
        self.assertEqual(
            verify_closed.prelude, f"Implementation report under test: {IMPL_1}"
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
        self.assertIn("delivery_round: 0/5", rendered)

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
                terminal_context=terminal_package_context(CONTRACT),
            )

    def test_projection_is_legal_initial_work_but_never_a_singleton_root(self) -> None:
        initial = CONTRACT.PhasePointers(
            entry_projection=ENTRY_PROJECTION,
            root_sources=(SOURCE,),
            work_source=ENTRY_PROJECTION,
            effect_source=None,
            closure_guide=GUIDE,
            current_guide=GUIDE,
            outcome_pending=(SOURCE,),
            target_open_refs=frozenset({SOURCE_OP_01}),
            global_open_set=frozenset({SOURCE_OP_01}),
            target_subset=frozenset({SOURCE_OP_01}),
        )
        self.assertEqual(initial.work_source, ENTRY_PROJECTION)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "projection is not a root"
        ):
            CONTRACT.PhasePointers(
                entry_projection=ENTRY_PROJECTION,
                root_sources=(ENTRY_PROJECTION,),
                work_source=ENTRY_PROJECTION,
                effect_source=None,
                closure_guide=GUIDE,
                current_guide=GUIDE,
                outcome_pending=(ENTRY_PROJECTION,),
                target_open_refs=frozenset({f"{ENTRY_PROJECTION}#OP-01"}),
                global_open_set=frozenset({f"{ENTRY_PROJECTION}#OP-01"}),
                target_subset=frozenset({f"{ENTRY_PROJECTION}#OP-01"}),
            )

    def test_path_and_identity_mutations_fail_closed(self) -> None:
        cases = (
            ("/tmp/guide.md", "repository-relative"),
            ("docs/impl-guides/*.md", "discovery syntax"),
            (GUIDE, "cannot name its guide"),
        )
        for report, message in cases:
            with (
                self.subTest(report=report),
                self.assertRaisesRegex(CONTRACT.EvidenceViolation, message),
            ):
                implementation(report, 1, CARDS)
        # CR-01: a tokenless implementation report is admitted when structurally
        # classified as implementation, while a non-implementation role still refuses.
        tokenless = CONTRACT.ImplementationEvidence(
            report="docs/plumbrule/impl-guides/cheatboard-implementation-report-20261205-round1.md",
            guide=GUIDE,
            order=1,
            attempted_cards=CARDS,
            report_role="implementation",
        )
        self.assertEqual(tokenless.report_role, "implementation")
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "must have implementation role"
        ):
            CONTRACT.ImplementationEvidence(
                report="docs/impl-guides/not-an-impl.md",
                guide=GUIDE,
                order=1,
                attempted_cards=CARDS,
                report_role="guide-goal-plan",
            )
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
    def test_implementation_evidence_requires_pre_start_admission(self) -> None:
        subject = machine()
        with self.assertRaisesRegex(
            CONTRACT.TransitionViolation, "begin_implementation_attempt"
        ):
            subject.accept_implementation(implementation(IMPL_1, 1, CARDS))
        self.assertEqual(subject.pointers.delivery_round, 0)
        self.assertIsNone(subject.pointers.pending_implementation_attempt)
        self.assertIsNone(subject.pointers.latest_implementation_report)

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
        admit_and_accept_implementation(
            subject, implementation(IMPL_2, 2, frozenset({CARD_B}), VERIFY_1)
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

    def test_report_paths_are_single_role_and_failed_verification_can_retry(
        self,
    ) -> None:
        subject = machine()
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))

        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(CONTRACT.ScopeViolation, "cover every target"):
            subject.accept_verification(
                verification(
                    report=VERIFY_1,
                    implementation_report=IMPL_1,
                    implementation_order=1,
                    previous=None,
                    outcomes={CARD_A: "verified"},
                )
            )
        self.assertEqual(subject.__dict__, state_before)

        subject.accept_verification(
            verification(
                report=VERIFY_1,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "partial"},
            )
        )
        subject.begin_implementation_attempt(
            guide=GUIDE, attempted_cards=frozenset({CARD_B})
        )
        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "must be fresh"):
            subject.accept_implementation(
                implementation(IMPL_1, 2, frozenset({CARD_B}), VERIFY_1)
            )
        self.assertEqual(subject.__dict__, state_before)
        subject.accept_implementation(
            implementation(IMPL_2, 2, frozenset({CARD_B}), VERIFY_1)
        )

        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "must be fresh"):
            subject.accept_verification(
                verification(
                    report=VERIFY_1,
                    implementation_report=IMPL_2,
                    implementation_order=2,
                    previous=VERIFY_1,
                    outcomes={CARD_A: "not checked", CARD_B: "verified"},
                )
            )
        self.assertEqual(subject.__dict__, state_before)
        subject.accept_verification(
            verification(
                report=VERIFY_2,
                implementation_report=IMPL_2,
                implementation_order=2,
                previous=VERIFY_1,
                outcomes={CARD_A: "not checked", CARD_B: "verified"},
            )
        )

        dual_role = "docs/impl-guides/dual-impl-report-verify-report-20260808-1230.md"
        dual_subject = machine()
        admit_and_accept_implementation(
            dual_subject, implementation(dual_role, 1, CARDS)
        )
        state_before = copy.deepcopy(dual_subject.__dict__)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "must be fresh"):
            dual_subject.accept_verification(
                verification(
                    report=dual_role,
                    implementation_report=dual_role,
                    implementation_order=1,
                    previous=None,
                    outcomes={CARD_A: "verified", CARD_B: "verified"},
                )
            )
        self.assertEqual(dual_subject.__dict__, state_before)

    def test_verify_dirty_cannot_enter_outcome(self) -> None:
        subject = machine()
        first_dirty_pass(subject)
        with self.assertRaisesRegex(CONTRACT.TransitionViolation, "cumulative clean"):
            subject.enter_outcome()

    def test_holistic_iv_stays_open_without_a_card_and_cannot_license_a_downgrade(
        self,
    ) -> None:
        subject = machine()
        first_dirty_pass(subject)
        admit_and_accept_implementation(
            subject,
            implementation(IMPL_2, 2, CARDS, VERIFY_1),
            changed_declared_scope=frozenset({CARD_A}),
        )
        ref = f"{VERIFY_2}#IV-01"
        evidence = verification(
            report=VERIFY_2,
            implementation_report=IMPL_2,
            implementation_order=2,
            previous=VERIFY_1,
            outcomes={CARD_A: "partial", CARD_B: "verified"},
            target_ivs={ref: frozenset()},
            holistic_ivs=frozenset({ref}),
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "downgrade"):
            subject.accept_verification(evidence)
        subject.accept_verification(
            replace(evidence, outcomes={CARD_A: "verified", CARD_B: "verified"})
        )
        self.assertEqual(subject.open_target_ivs, {ref: frozenset()})
        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        with self.assertRaises(CONTRACT.TransitionViolation):
            subject.enter_outcome()

    def test_holistic_binding_is_explicit_exclusive_and_report_local(self) -> None:
        ref = f"{VERIFY_1}#IV-01"
        kwargs = {
            "report": VERIFY_1,
            "implementation_report": IMPL_1,
            "implementation_order": 1,
            "previous": None,
            "outcomes": {CARD_A: "verified", CARD_B: "verified"},
        }
        for cards, holistic in (
            (frozenset(), frozenset()),
            (frozenset({CARD_A}), frozenset({ref})),
        ):
            with (
                self.subTest(cards=cards, holistic=holistic),
                self.assertRaises(CONTRACT.EvidenceViolation),
            ):
                verification(**kwargs, target_ivs={ref: cards}, holistic_ivs=holistic)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "present"):
            verification(**kwargs, holistic_ivs=frozenset({ref}))
        subject = machine()
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        foreign = f"{VERIFY_2}#IV-01"
        with self.assertRaisesRegex(CONTRACT.ScopeViolation, "exact verification"):
            subject.accept_verification(
                verification(
                    **kwargs,
                    target_ivs={foreign: frozenset()},
                    holistic_ivs=frozenset({foreign}),
                )
            )

    def test_open_target_iv_blocks_outcome_even_when_cards_are_verified(self) -> None:
        subject = machine()
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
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

    def test_open_target_iv_admits_the_repair_it_orders_before_the_replan(self) -> None:
        """A dirty card is repaired on its own guide before the IV is replanned.

        Inverted from ``test_open_target_iv_requires_its_guide_before_repair_preflight``
        by ``docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-4``
        for ``docs/audits/operator-findings-20260902-0734-replan-strands-dirty-cards.md#OP-01``:
        the old assertion made the replan the only admissible move, and the replan
        moves the machine's single cursor off this guide for good.
        """

        subject = machine()
        iv_verify = "docs/impl-guides/guide-verify-report-20260808-1309.md"
        target_iv = f"{iv_verify}#IV-01"
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        subject.accept_verification(
            verification(
                report=iv_verify,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "partial"},
                target_ivs={target_iv: frozenset({CARD_A})},
            )
        )
        self.assertIsNone(
            subject.record_iteration(
                CONTRACT.IterationSnapshot.derive(
                    iteration=1,
                    previous_open=frozenset({SOURCE_OP_01}),
                    current_open=frozenset({target_iv}),
                    target_subset=frozenset({target_iv}),
                ),
                entering_ref_accounting=(
                    CONTRACT.EnteringRefAccounting(
                        ref=target_iv,
                        subject="target-IV orders repair before replan",
                        prior_cycle_count=1,
                        current_cycle_cost=2,
                    ),
                ),
            )
        )

        # Inverted at this line by IMPL-4 of
        # docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md for
        # docs/audits/operator-findings-20260902-0734-replan-strands-dirty-cards.md#OP-01:
        # this assertion used to be assertRaisesRegex on the open-IV refusal.
        self.assertEqual(subject.required_implementation_cards(), frozenset({CARD_B}))
        self.assertIsNone(
            subject.begin_implementation_attempt(
                guide=GUIDE,
                attempted_cards=frozenset({CARD_B}),
            )
        )

        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertEqual(subject.pointers.delivery_round, 2)
        admitted = subject.pointers.pending_implementation_attempt
        self.assertIsNotNone(admitted)
        assert admitted is not None
        self.assertEqual(admitted.guide, GUIDE)
        self.assertEqual(admitted.attempted_cards, frozenset({CARD_B}))
        self.assertEqual(admitted.verification_feedback, iv_verify)
        self.assertEqual(subject.pointers.current_guide, GUIDE)
        self.assertEqual(subject.pointers.verification_chain_head, iv_verify)
        self.assertIn(target_iv, subject.open_target_ivs)

    def test_replan_cannot_discard_a_pending_attempt_or_accept_its_repair_report(
        self,
    ) -> None:
        """Defend the invariant even if an old in-memory admission is supplied.

        The first half is inverted by
        ``docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-4``
        for ``docs/audits/operator-findings-20260902-0734-replan-strands-dirty-cards.md#OP-01``:
        while a target card is dirty the repair round is the admissible move, so its
        implementation evidence is accepted rather than refused for the open IV. The
        replanned-guide invariant itself is unchanged and is re-measured below on a
        machine whose cards are clean.
        """

        subject = machine()
        iv_verify = "docs/impl-guides/guide-verify-report-20260808-1308.md"
        target_iv = f"{iv_verify}#IV-01"
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        subject.accept_verification(
            verification(
                report=iv_verify,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "partial"},
                target_ivs={target_iv: frozenset({CARD_A})},
            )
        )
        self.assertIsNone(
            subject.record_iteration(
                CONTRACT.IterationSnapshot.derive(
                    iteration=1,
                    previous_open=frozenset({SOURCE_OP_01}),
                    current_open=frozenset({target_iv}),
                    target_subset=frozenset({target_iv}),
                ),
                entering_ref_accounting=(
                    CONTRACT.EnteringRefAccounting(
                        ref=target_iv,
                        subject="pending-attempt IV bypass probe",
                        prior_cycle_count=1,
                        current_cycle_cost=2,
                    ),
                ),
            )
        )
        pending = CONTRACT.ImplementationAttemptAdmission(
            guide=GUIDE,
            delivery_round=2,
            attempted_cards=frozenset({CARD_B}),
            verification_feedback=iv_verify,
        )
        subject._install_delivery_round(
            2,
            pending_implementation_attempt=pending,
        )

        # Inverted at this line by IMPL-4 of
        # docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md for
        # docs/audits/operator-findings-20260902-0734-replan-strands-dirty-cards.md#OP-01:
        # this assertion used to be assertRaisesRegex on the open-IV refusal.
        subject.accept_implementation(
            implementation(IMPL_2, 2, frozenset({CARD_B}), iv_verify)
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY)
        self.assertIsNone(subject.pointers.pending_implementation_attempt)
        self.assertEqual(subject.pointers.latest_implementation_report, IMPL_2)
        self.assertEqual(subject.pointers.current_guide, GUIDE)
        self.assertIn(target_iv, subject.open_target_ivs)

        clean = machine()
        clean_verify = "docs/impl-guides/guide-verify-report-20260808-1307.md"
        clean_iv = f"{clean_verify}#IV-01"
        admit_and_accept_implementation(clean, implementation(IMPL_1, 1, CARDS))
        clean.accept_verification(
            verification(
                report=clean_verify,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "verified"},
                target_ivs={clean_iv: frozenset({CARD_A})},
            )
        )
        self.assertIsNone(
            clean.record_iteration(
                CONTRACT.IterationSnapshot.derive(
                    iteration=1,
                    previous_open=frozenset({SOURCE_OP_01}),
                    current_open=frozenset({clean_iv}),
                    target_subset=frozenset({clean_iv}),
                ),
                entering_ref_accounting=(
                    CONTRACT.EnteringRefAccounting(
                        ref=clean_iv,
                        subject="clean pending-attempt IV bypass probe",
                        prior_cycle_count=1,
                        current_cycle_cost=2,
                    ),
                ),
            )
        )
        clean_pending = CONTRACT.ImplementationAttemptAdmission(
            guide=GUIDE,
            delivery_round=2,
            attempted_cards=frozenset({CARD_B}),
            verification_feedback=clean_verify,
        )
        clean._install_delivery_round(
            2,
            pending_implementation_attempt=clean_pending,
        )
        iv_guide = "docs/impl-guides/pending-iv-replan-guide.md"
        iv_card = f"{iv_guide}#IMPL-01"
        with self.assertRaisesRegex(
            CONTRACT.TransitionViolation,
            "cannot replace an admitted implementation attempt",
        ):
            clean.accept_target_iv_guide(
                evidence=target_iv_replan_evidence(
                    CONTRACT,
                    guide=iv_guide,
                    source_reports=frozenset({clean_verify}),
                    card_sources={iv_card: frozenset({clean_iv})},
                ),
                target_cards=frozenset({iv_card}),
                invocation_interface_cards=frozenset(),
            )

        self.assertEqual(clean.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertEqual(clean.pointers.delivery_round, 2)
        self.assertIs(clean.pointers.pending_implementation_attempt, clean_pending)
        self.assertEqual(clean.pointers.current_guide, GUIDE)
        self.assertEqual(clean.pointers.verification_chain_head, clean_verify)
        self.assertIn(clean_iv, clean.open_target_ivs)

    def _dirty_replan_subject(
        self,
        *,
        verify_report: str,
        outcomes: dict[str, str],
    ) -> tuple[object, str]:
        """Reach VERIFY_DIRTY with one emitted target IV and the given outcomes."""

        subject = machine()
        target_iv = f"{verify_report}#IV-01"
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        subject.accept_verification(
            verification(
                report=verify_report,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes=outcomes,
                target_ivs={target_iv: frozenset({CARD_A})},
            )
        )
        self.assertIsNone(
            subject.record_iteration(
                CONTRACT.IterationSnapshot.derive(
                    iteration=1,
                    previous_open=frozenset({SOURCE_OP_01}),
                    current_open=frozenset({target_iv}),
                    target_subset=frozenset({target_iv}),
                ),
                entering_ref_accounting=(
                    CONTRACT.EnteringRefAccounting(
                        ref=target_iv,
                        subject="replan ordering probe",
                        prior_cycle_count=1,
                        current_cycle_cost=2,
                    ),
                ),
            )
        )
        return subject, target_iv

    def test_target_iv_replan_refuses_while_dirty_and_names_every_dirty_card(
        self,
    ) -> None:
        """IMPL-4 / #OP-01 — the abandonment the replan used to perform silently."""

        iv_guide = "docs/impl-guides/dirty-ordering-iv-guide.md"
        iv_card = f"{iv_guide}#IMPL-01"

        dirty, dirty_iv = self._dirty_replan_subject(
            verify_report="docs/impl-guides/guide-verify-report-20260808-1420.md",
            outcomes={CARD_A: "partial", CARD_B: "failed"},
        )
        with self.assertRaises(CONTRACT.TransitionViolation) as raised:
            dirty.accept_target_iv_guide(
                evidence=target_iv_replan_evidence(
                    CONTRACT,
                    guide=iv_guide,
                    source_reports=frozenset({dirty_iv.rpartition("#")[0]}),
                    card_sources={iv_card: frozenset({dirty_iv})},
                ),
                target_cards=frozenset({iv_card}),
                invocation_interface_cards=frozenset(),
            )
        message = str(raised.exception)
        self.assertIn(CARD_A, message)
        self.assertIn(CARD_B, message)
        self.assertEqual(dirty.pointers.current_guide, GUIDE)
        self.assertEqual(dirty.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertIn(dirty_iv, dirty.open_target_ivs)
        # The refusal can never leave the machine with no admissible move: every
        # card it names is selected by the repair it demands.
        self.assertEqual(
            dirty.required_implementation_cards(), frozenset({CARD_A, CARD_B})
        )

        clean, clean_iv = self._dirty_replan_subject(
            verify_report="docs/impl-guides/guide-verify-report-20260808-1421.md",
            outcomes={CARD_A: "verified", CARD_B: "verified"},
        )
        self.assertIsNone(
            clean.accept_target_iv_guide(
                evidence=target_iv_replan_evidence(
                    CONTRACT,
                    guide=iv_guide,
                    source_reports=frozenset({clean_iv.rpartition("#")[0]}),
                    card_sources={iv_card: frozenset({clean_iv})},
                ),
                target_cards=frozenset({iv_card}),
                invocation_interface_cards=frozenset(),
            )
        )
        self.assertEqual(clean.pointers.current_guide, iv_guide)

    def test_direct_iv_replan_keeps_a_scoped_effect_queued_and_open(self) -> None:
        verify_report = "docs/impl-guides/scoped-eff-verify-report-20260808-1422.md"
        subject, target_iv = self._dirty_replan_subject(
            verify_report=verify_report,
            outcomes={CARD_A: "verified", CARD_B: "verified"},
        )
        outcome_report = "docs/audits/scoped-eff-outcome.md"
        admission = subject.begin_scoped_outcome(
            source_report=SOURCE,
            verification_report=verify_report,
            measurement_commit="a" * 40,
            outcome_report=outcome_report,
            finding_refs=frozenset({SOURCE_OP_01}),
            card_sources={
                CARD_A: frozenset({SOURCE_OP_01}),
                CARD_B: frozenset({SOURCE_OP_01}),
            },
        )
        effect_ref = f"{outcome_report}#EFF-01"
        subject.finish_scoped_outcome(
            admission=admission,
            measured_refs=frozenset({SOURCE_OP_01}),
            achieved_refs=frozenset(),
            emitted_effect_refs=(effect_ref,),
            entering_ref_accounting=entering_accounting(effect_ref),
        )
        iv_guide = "docs/impl-guides/scoped-eff-iv-guide.md"
        iv_card = f"{iv_guide}#IMPL-01"
        self.assertIsNone(
            subject.accept_target_iv_guide(
                evidence=target_iv_replan_evidence(
                    CONTRACT,
                    guide=iv_guide,
                    source_reports=frozenset({verify_report}),
                    card_sources={iv_card: frozenset({target_iv})},
                ),
                target_cards=frozenset({iv_card}),
                invocation_interface_cards=frozenset(),
            )
        )
        self.assertEqual(subject.outcomes.effect_pending, [])
        self.assertIn(effect_ref, subject.pointers.global_open_set)
        self.assertEqual(subject.pointers.current_guide, iv_guide)
        self.assertEqual(subject.pointers.target_open_refs, frozenset({target_iv}))

        still_open, open_iv = self._dirty_replan_subject(
            verify_report="docs/impl-guides/scoped-eff-open-op-verify-report-20260808-1423.md",
            outcomes={CARD_A: "verified", CARD_B: "verified"},
        )
        open_iv_admission = still_open.begin_scoped_outcome(
            source_report=SOURCE,
            verification_report=open_iv.rpartition("#")[0],
            measurement_commit="a" * 40,
            outcome_report="docs/audits/scoped-eff-open-op-outcome.md",
            finding_refs=frozenset({SOURCE_OP_01}),
            card_sources={
                CARD_A: frozenset({SOURCE_OP_01}),
                CARD_B: frozenset({SOURCE_OP_01}),
            },
        )
        open_effect = "docs/audits/scoped-eff-open-op-outcome.md#EFF-01"
        still_open.finish_scoped_outcome(
            admission=open_iv_admission,
            measured_refs=frozenset({SOURCE_OP_01}),
            achieved_refs=frozenset(),
            emitted_effect_refs=(open_effect,),
            entering_ref_accounting=entering_accounting(open_effect),
        )
        still_open._pointers = replace(
            still_open.pointers,
            target_open_refs=still_open.pointers.target_open_refs
            | frozenset({SOURCE_OP_01}),
            global_open_set=still_open.pointers.global_open_set
            | frozenset({SOURCE_OP_01}),
            target_subset=still_open.pointers.target_subset | frozenset({SOURCE_OP_01}),
        )
        open_guide = "docs/impl-guides/scoped-eff-open-op-iv-guide.md"
        open_card = f"{open_guide}#IMPL-01"
        with self.assertRaisesRegex(
            CONTRACT.ScopeViolation,
            "a direct-only target-IV replan requires its IVs to be the only remaining target-open refs",
        ):
            still_open.accept_target_iv_guide(
                evidence=target_iv_replan_evidence(
                    CONTRACT,
                    guide=open_guide,
                    source_reports=frozenset({open_iv.rpartition("#")[0]}),
                    card_sources={open_card: frozenset({open_iv})},
                ),
                target_cards=frozenset({open_card}),
                invocation_interface_cards=frozenset(),
            )

    def test_a_downgraded_but_cumulatively_verified_card_does_not_refuse_a_replan(
        self,
    ) -> None:
        """IMPL-4 / #OP-01 — the dirty set reads the optimistic union, not the round.

        `CARD_A` is `verified` in round 1 and `partial` in round 2 under a target IV
        that names it. The union keeps it `verified`, its downgrade is already carried
        by that mandatory `IV-nn` row, and the replan is therefore not refused.
        """

        subject = machine()
        first_verify = "docs/impl-guides/guide-verify-report-20260808-1430.md"
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        subject.accept_verification(
            verification(
                report=first_verify,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "partial"},
            )
        )
        self.assertIsNone(
            subject.begin_implementation_attempt(
                guide=GUIDE,
                attempted_cards=CARDS,
                changed_declared_scope=frozenset({CARD_A}),
            )
        )
        subject.accept_implementation(implementation(IMPL_2, 2, CARDS, first_verify))
        second_verify = "docs/impl-guides/guide-verify-report-20260808-1431.md"
        target_iv = f"{second_verify}#IV-01"
        self.assertIsNone(
            subject.accept_verification(
                verification(
                    report=second_verify,
                    implementation_report=IMPL_2,
                    implementation_order=2,
                    previous=first_verify,
                    outcomes={CARD_A: "partial", CARD_B: "verified"},
                    target_ivs={target_iv: frozenset({CARD_A})},
                )
            )
        )
        self.assertEqual(
            subject.latest_measured_outcomes[CARD_A], CONTRACT.CardOutcome.PARTIAL
        )
        self.assertEqual(
            subject.cumulative_outcomes[CARD_A], CONTRACT.CardOutcome.VERIFIED
        )
        self.assertEqual(subject._dirty_target_cards(), frozenset())
        self.assertIsNone(
            subject.record_iteration(
                CONTRACT.IterationSnapshot.derive(
                    iteration=1,
                    previous_open=frozenset({SOURCE_OP_01}),
                    current_open=frozenset({target_iv}),
                    target_subset=frozenset({target_iv}),
                ),
                entering_ref_accounting=(
                    CONTRACT.EnteringRefAccounting(
                        ref=target_iv,
                        subject="downgrade carried by its own IV row",
                        prior_cycle_count=1,
                        current_cycle_cost=2,
                    ),
                ),
            )
        )
        iv_guide = "docs/impl-guides/union-keeps-verified-iv-guide.md"
        iv_card = f"{iv_guide}#IMPL-01"
        self.assertIsNone(
            subject.accept_target_iv_guide(
                evidence=target_iv_replan_evidence(
                    CONTRACT,
                    guide=iv_guide,
                    source_reports=frozenset({second_verify}),
                    card_sources={iv_card: frozenset({target_iv})},
                ),
                target_cards=frozenset({iv_card}),
                invocation_interface_cards=frozenset(),
            )
        )
        self.assertEqual(subject.pointers.current_guide, iv_guide)

    def test_not_checked_never_makes_a_card_dirty_at_the_replan_boundary(self) -> None:
        """IMPL-4 / #OP-01 — an abstention is not a repairable outcome."""

        subject, target_iv = self._dirty_replan_subject(
            verify_report="docs/impl-guides/guide-verify-report-20260808-1432.md",
            outcomes={CARD_A: "verified", CARD_B: "verified"},
        )
        subject.cumulative_outcomes[CARD_A] = CONTRACT.CardOutcome.NOT_CHECKED
        self.assertEqual(subject._dirty_target_cards(), frozenset())
        iv_guide = "docs/impl-guides/abstention-is-not-dirty-iv-guide.md"
        iv_card = f"{iv_guide}#IMPL-01"
        self.assertIsNone(
            subject.accept_target_iv_guide(
                evidence=target_iv_replan_evidence(
                    CONTRACT,
                    guide=iv_guide,
                    source_reports=frozenset({target_iv.rpartition("#")[0]}),
                    card_sources={iv_card: frozenset({target_iv})},
                ),
                target_cards=frozenset({iv_card}),
                invocation_interface_cards=frozenset(),
            )
        )
        self.assertEqual(subject.pointers.current_guide, iv_guide)

    def test_open_target_iv_still_mandates_its_replan_once_no_card_is_dirty(
        self,
    ) -> None:
        """IMPL-4 / #OP-01 — re-gating orders the two moves, it does not drop one."""

        subject, target_iv = self._dirty_replan_subject(
            verify_report="docs/impl-guides/guide-verify-report-20260808-1422.md",
            outcomes={CARD_A: "verified", CARD_B: "verified"},
        )
        with self.assertRaisesRegex(
            CONTRACT.TransitionViolation,
            "open target IV requires its replanned guide before repair selection",
        ):
            subject.required_implementation_cards()
        with self.assertRaisesRegex(
            CONTRACT.TransitionViolation,
            "open target IV requires its replanned guide before another "
            "implementation attempt",
        ):
            subject.begin_implementation_attempt(
                guide=GUIDE,
                attempted_cards=frozenset({CARD_B}),
            )
        self.assertEqual(subject.pointers.delivery_round, 1)
        self.assertIn(target_iv, subject.open_target_ivs)

    def test_repair_verification_must_carry_every_target_iv_open_on_entry(
        self,
    ) -> None:
        """IMPL-4 / #OP-01 — the repair round may not empty the mandated IV set."""

        subject, target_iv = self._dirty_replan_subject(
            verify_report="docs/impl-guides/guide-verify-report-20260808-1423.md",
            outcomes={CARD_A: "verified", CARD_B: "partial"},
        )
        feedback = target_iv.rpartition("#")[0]
        self.assertIsNone(
            subject.begin_implementation_attempt(
                guide=GUIDE,
                attempted_cards=frozenset({CARD_B}),
            )
        )
        subject.accept_implementation(
            implementation(IMPL_2, 2, frozenset({CARD_B}), feedback)
        )
        before = dict(subject.open_target_ivs)
        repair_verify = "docs/impl-guides/guide-verify-report-20260808-1424.md"
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation,
            "must carry every target IV open on entry",
        ):
            subject.accept_verification(
                verification(
                    report=repair_verify,
                    implementation_report=IMPL_2,
                    implementation_order=2,
                    previous=feedback,
                    outcomes={CARD_A: "not checked", CARD_B: "verified"},
                    target_ivs={},
                )
            )
        self.assertEqual(subject.open_target_ivs, before)
        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY)

        reemitted = f"{repair_verify}#IV-01"
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "exact original card binding"
        ):
            subject.accept_verification(
                verification(
                    report=repair_verify,
                    implementation_report=IMPL_2,
                    implementation_order=2,
                    previous=feedback,
                    outcomes={CARD_A: "not checked", CARD_B: "verified"},
                    target_ivs={target_iv: frozenset({CARD_B})},
                )
            )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "exact original ref"):
            subject.accept_verification(
                verification(
                    report=repair_verify,
                    implementation_report=IMPL_2,
                    implementation_order=2,
                    previous=feedback,
                    outcomes={CARD_A: "not checked", CARD_B: "verified"},
                    target_ivs={reemitted: frozenset({CARD_B})},
                )
            )
        self.assertIsNone(
            subject.accept_verification(
                verification(
                    report=repair_verify,
                    implementation_report=IMPL_2,
                    implementation_order=2,
                    previous=feedback,
                    outcomes={CARD_A: "not checked", CARD_B: "verified"},
                    target_ivs={target_iv: frozenset({CARD_A})},
                )
            )
        )
        self.assertEqual(subject.open_target_ivs, {target_iv: frozenset({CARD_A})})

    def test_repair_before_replan_abandons_no_measured_dirty_card(self) -> None:
        """IMPL-4 / #OP-01 — the whole ordered sequence, end to end.

        The replan is refused while `IMPL-02` is dirty, the repair round it
        demands is admissible on the same guide, and the replan admits only once
        every parent target card is `verified` in `cumulative_outcomes`, so the
        reset abandons no measured-dirty card.
        """

        subject, first_iv = self._dirty_replan_subject(
            verify_report="docs/impl-guides/guide-verify-report-20260808-1425.md",
            outcomes={CARD_A: "verified", CARD_B: "partial"},
        )
        first_head = first_iv.rpartition("#")[0]
        iv_guide = "docs/impl-guides/ordered-replan-iv-guide.md"
        iv_card = f"{iv_guide}#IMPL-01"

        def replan(*, chain_head: str, target_iv: str) -> None:
            subject.accept_target_iv_guide(
                evidence=CONTRACT.TargetIVReplanEvidence(
                    guide=iv_guide,
                    source_reports=frozenset({chain_head}),
                    card_sources={iv_card: frozenset({target_iv})},
                    carried_target_ivs=(
                        frozenset({target_iv})
                        if target_iv.rpartition("#")[0] != chain_head
                        else frozenset()
                    ),
                ),
                target_cards=frozenset({iv_card}),
                invocation_interface_cards=frozenset(),
            )

        with self.assertRaises(CONTRACT.TransitionViolation):
            replan(chain_head=first_head, target_iv=first_iv)
        with self.assertRaises(CONTRACT.TransitionViolation):
            subject.enter_outcome()

        self.assertEqual(subject.required_implementation_cards(), frozenset({CARD_B}))
        self.assertIsNone(
            subject.begin_implementation_attempt(
                guide=GUIDE,
                attempted_cards=frozenset({CARD_B}),
            )
        )
        with self.assertRaises(CONTRACT.TransitionViolation):
            subject.enter_outcome()
        subject.accept_implementation(
            implementation(IMPL_2, 2, frozenset({CARD_B}), first_head)
        )
        with self.assertRaises(CONTRACT.TransitionViolation):
            subject.enter_outcome()

        repair_verify = "docs/impl-guides/guide-verify-report-20260808-1426.md"
        second_iv = first_iv
        self.assertIsNone(
            subject.accept_verification(
                verification(
                    report=repair_verify,
                    implementation_report=IMPL_2,
                    implementation_order=2,
                    previous=first_head,
                    outcomes={CARD_A: "not checked", CARD_B: "verified"},
                    target_ivs={second_iv: frozenset({CARD_A})},
                )
            )
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        with self.assertRaises(CONTRACT.TransitionViolation):
            subject.enter_outcome()
        self.assertIsNone(
            subject.record_iteration(
                CONTRACT.IterationSnapshot.derive(
                    iteration=2,
                    previous_open=frozenset({first_iv}),
                    current_open=frozenset({second_iv}),
                    target_subset=frozenset({second_iv}),
                ),
                entering_ref_accounting=(),
            )
        )

        self.assertEqual(
            {
                card: subject.cumulative_outcomes[card]
                for card in sorted(subject.target_cards)
            },
            {
                CARD_A: CONTRACT.CardOutcome.VERIFIED,
                CARD_B: CONTRACT.CardOutcome.VERIFIED,
            },
        )
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "accepted original open IV refs"
        ):
            replan(
                chain_head=repair_verify,
                target_iv="docs/impl-guides/unrelated-verify-report.md#IV-01",
            )
        replan(chain_head=repair_verify, target_iv=second_iv)
        self.assertEqual(subject.pointers.current_guide, iv_guide)
        self.assertEqual(subject.target_cards, frozenset({iv_card}))

    def test_target_iv_replan_resets_chain_then_its_first_attempt_starts_next_round(
        self,
    ) -> None:
        subject = machine()
        iv_verify = "docs/impl-guides/guide-verify-report-20260808-1310.md"
        target_iv = f"{iv_verify}#IV-01"
        self.assertIsNone(
            admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        )
        subject.accept_verification(
            verification(
                report=iv_verify,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "verified"},
                target_ivs={target_iv: frozenset({CARD_A})},
            )
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertIsNone(
            subject.record_iteration(
                CONTRACT.IterationSnapshot.derive(
                    iteration=1,
                    previous_open=frozenset({SOURCE_OP_01}),
                    current_open=frozenset({target_iv}),
                    target_subset=frozenset({target_iv}),
                ),
                entering_ref_accounting=(
                    CONTRACT.EnteringRefAccounting(
                        ref=target_iv,
                        subject="verified-card regression finding",
                        prior_cycle_count=1,
                        current_cycle_cost=2,
                    ),
                ),
            )
        )

        iv_guide = "docs/impl-guides/iv-replan-guide.md"
        iv_card = f"{iv_guide}#IMPL-01"
        subject.accept_target_iv_guide(
            evidence=target_iv_replan_evidence(
                CONTRACT,
                guide=iv_guide,
                source_reports=frozenset({iv_verify}),
                card_sources={iv_card: frozenset({target_iv})},
            ),
            target_cards=frozenset({iv_card}),
            invocation_interface_cards=frozenset(),
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.IMPLEMENT)
        self.assertEqual(subject.pointers.delivery_round, 1)
        self.assertEqual(subject.pointers.work_source, iv_verify)
        self.assertEqual(subject.pointers.current_guide, iv_guide)
        self.assertIsNone(subject.pointers.latest_implementation_report)
        self.assertIsNone(subject.pointers.verification_chain_head)
        self.assertEqual(subject.target_cards, frozenset({iv_card}))
        self.assertEqual(subject.target_findings, frozenset({target_iv}))
        self.assertEqual(subject.required_implementation_cards(), frozenset({iv_card}))

        iv_impl = "docs/impl-guides/iv-replan-impl-report-20260808-1311.md"
        iv_verify_clean = "docs/impl-guides/iv-replan-verify-report-20260808-1312.md"
        self.assertIsNone(
            admit_and_accept_implementation(
                subject,
                CONTRACT.ImplementationEvidence(
                    report=iv_impl,
                    guide=iv_guide,
                    order=1,
                    attempted_cards=frozenset({iv_card}),
                ),
            )
        )
        self.assertEqual(subject.pointers.delivery_round, 2)
        subject.accept_verification(
            CONTRACT.VerificationEvidence(
                report=iv_verify_clean,
                guide=iv_guide,
                implementation_report=iv_impl,
                implementation_order=1,
                previous_verification_report=None,
                outcomes={iv_card: "verified"},
                target_open_ivs={},
                global_checks=CHECKS,
            )
        )
        record_target_closed(subject, iteration=2)
        subject.enter_outcome()
        self.assertEqual(subject.begin_next_outcome(iv_verify_clean), SOURCE)

    def test_target_iv_replan_rejects_cross_guide_or_unproven_source(self) -> None:
        """Only a complete, immutable IV-guide lineage may reset the branch."""

        chain_head = "docs/impl-guides/guide-verify-report-20260808-1313.md"
        target_iv = f"{chain_head}#IV-01"
        foreign_head = "docs/impl-guides/foreign-verify-report-20260808-1314.md"
        foreign_iv = f"{foreign_head}#IV-01"
        unrelated_iv = f"{chain_head}#IV-09"
        iv_guide = "docs/impl-guides/exact-iv-replan-guide.md"
        iv_card = f"{iv_guide}#IMPL-01"
        foreign_guide = "docs/impl-guides/foreign-iv-replan-guide.md"
        foreign_card = f"{foreign_guide}#IMPL-01"

        mutable_source_reports = {chain_head}
        mutable_card_sources = {iv_card: {target_iv}}
        valid_evidence = target_iv_replan_evidence(
            CONTRACT,
            guide=iv_guide,
            source_reports=mutable_source_reports,
            card_sources=mutable_card_sources,
        )
        mutable_source_reports.add(foreign_head)
        mutable_card_sources[iv_card].add(unrelated_iv)
        self.assertEqual(valid_evidence.source_reports, frozenset({chain_head}))
        self.assertEqual(
            valid_evidence.card_sources,
            {iv_card: frozenset({target_iv})},
        )

        valid_subject = dirty_target_iv_subject(
            CONTRACT,
            chain_head=chain_head,
            target_ivs={target_iv: frozenset({CARD_A})},
        )
        valid_subject.accept_target_iv_guide(
            evidence=valid_evidence,
            target_cards=frozenset({iv_card}),
            invocation_interface_cards=frozenset(),
        )
        self.assertEqual(valid_subject.phase, CONTRACT.Phase.IMPLEMENT)
        self.assertEqual(valid_subject.pointers.current_guide, iv_guide)
        self.assertEqual(valid_subject.target_cards, frozenset({iv_card}))
        self.assertEqual(valid_subject.pointers.delivery_round, 1)

        def assert_refused(
            *,
            target_ivs: dict[str, frozenset[str]],
            evidence: object,
            target_cards: frozenset[str],
            invocation_cards: frozenset[str],
        ) -> None:
            subject = dirty_target_iv_subject(
                CONTRACT,
                chain_head=chain_head,
                target_ivs=target_ivs,
            )
            before_pointers = subject.pointers
            before_cards = subject.target_cards
            before_findings = subject.target_findings
            before_open_ivs = dict(subject.open_target_ivs)
            with self.assertRaises(
                (CONTRACT.EvidenceViolation, CONTRACT.ScopeViolation)
            ):
                subject.accept_target_iv_guide(
                    evidence=evidence,
                    target_cards=target_cards,
                    invocation_interface_cards=invocation_cards,
                )
            self.assertEqual(subject.pointers, before_pointers)
            self.assertEqual(subject.target_cards, before_cards)
            self.assertEqual(subject.target_findings, before_findings)
            self.assertEqual(subject.open_target_ivs, before_open_ivs)
            self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)

        one_iv = {target_iv: frozenset({CARD_A})}
        assert_refused(
            target_ivs=one_iv,
            evidence=types.SimpleNamespace(
                guide=iv_guide,
                source_reports=frozenset({chain_head}),
                card_sources={iv_card: frozenset({target_iv})},
            ),
            target_cards=frozenset({iv_card}),
            invocation_cards=frozenset(),
        )
        assert_refused(
            target_ivs=one_iv,
            evidence=target_iv_replan_evidence(
                CONTRACT,
                guide=iv_guide,
                source_reports=frozenset({chain_head}),
                card_sources={foreign_card: frozenset({target_iv})},
            ),
            target_cards=frozenset({foreign_card}),
            invocation_cards=frozenset(),
        )
        assert_refused(
            target_ivs=one_iv,
            evidence=target_iv_replan_evidence(
                CONTRACT,
                guide=iv_guide,
                source_reports=frozenset({chain_head}),
                card_sources={
                    iv_card: frozenset({target_iv}),
                    foreign_card: frozenset({target_iv}),
                },
            ),
            target_cards=frozenset({iv_card}),
            invocation_cards=frozenset({foreign_card}),
        )
        assert_refused(
            target_ivs=one_iv,
            evidence=target_iv_replan_evidence(
                CONTRACT,
                guide=iv_guide,
                source_reports=frozenset({foreign_head}),
                card_sources={iv_card: frozenset({foreign_iv})},
            ),
            target_cards=frozenset({iv_card}),
            invocation_cards=frozenset(),
        )
        assert_refused(
            target_ivs=one_iv,
            evidence=target_iv_replan_evidence(
                CONTRACT,
                guide=iv_guide,
                source_reports=frozenset({chain_head, foreign_head}),
                card_sources={iv_card: frozenset({target_iv})},
            ),
            target_cards=frozenset({iv_card}),
            invocation_cards=frozenset(),
        )
        assert_refused(
            target_ivs=one_iv,
            evidence=target_iv_replan_evidence(
                CONTRACT,
                guide=iv_guide,
                source_reports=frozenset({chain_head}),
                card_sources={f"{iv_guide}#IMPL-99": frozenset({target_iv})},
            ),
            target_cards=frozenset({iv_card}),
            invocation_cards=frozenset(),
        )
        assert_refused(
            target_ivs=one_iv,
            evidence=target_iv_replan_evidence(
                CONTRACT,
                guide=iv_guide,
                source_reports=frozenset({chain_head}),
                card_sources={iv_card: frozenset({target_iv, unrelated_iv})},
            ),
            target_cards=frozenset({iv_card}),
            invocation_cards=frozenset(),
        )

        second_iv = f"{chain_head}#IV-02"
        assert_refused(
            target_ivs={
                target_iv: frozenset({CARD_A}),
                second_iv: frozenset({CARD_B}),
            },
            evidence=target_iv_replan_evidence(
                CONTRACT,
                guide=iv_guide,
                source_reports=frozenset({chain_head}),
                card_sources={iv_card: frozenset({target_iv})},
            ),
            target_cards=frozenset({iv_card}),
            invocation_cards=frozenset(),
        )

        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "must belong"):
            target_iv_replan_evidence(
                CONTRACT,
                guide=iv_guide,
                source_reports=frozenset({chain_head}),
                card_sources={iv_card: frozenset({foreign_iv})},
            )

    def test_target_iv_replan_association_mutations_redden(self) -> None:
        """Each association guard is necessary for the matching refusal above."""

        source = CONTRACT_PATH.read_text(encoding="utf-8")
        chain_head = "docs/impl-guides/guide-verify-report-20260808-1315.md"
        target_iv = f"{chain_head}#IV-01"
        second_iv = f"{chain_head}#IV-02"
        foreign_head = "docs/impl-guides/foreign-verify-report-20260808-1316.md"
        iv_guide = "docs/impl-guides/mutant-iv-replan-guide.md"
        iv_card = f"{iv_guide}#IMPL-01"
        foreign_card = "docs/impl-guides/foreign-mutant-guide.md#IMPL-01"

        mutations = (
            (
                "evidence-type-boundary",
                "    if type(value) is not TargetIVReplanEvidence:",
                {target_iv: frozenset({CARD_A})},
                frozenset({iv_card}),
                frozenset(),
                lambda _contract: types.SimpleNamespace(
                    guide=iv_guide,
                    source_reports=frozenset({chain_head}),
                    card_sources={iv_card: frozenset({target_iv})},
                    direct_origin_provenance=None,
                    carried_provenance=None,
                    recarried_provenance=None,
                    carried_target_ivs=frozenset(),
                    historical_target_ivs=(),
                ),
            ),
            (
                "guide-source-equality",
                "        if evidence.source_reports != frozenset({chain_head}):",
                {target_iv: frozenset({CARD_A})},
                frozenset({iv_card}),
                frozenset(),
                lambda contract: target_iv_replan_evidence(
                    contract,
                    guide=iv_guide,
                    source_reports=frozenset({chain_head, foreign_head}),
                    card_sources={iv_card: frozenset({target_iv})},
                ),
            ),
            (
                "card-guide-equality",
                '        if {card.rpartition("#")[0] for card in admitted_cards} != {guide}:',
                {target_iv: frozenset({CARD_A})},
                frozenset({foreign_card}),
                frozenset(),
                lambda contract: target_iv_replan_evidence(
                    contract,
                    guide=iv_guide,
                    source_reports=frozenset({chain_head}),
                    card_sources={foreign_card: frozenset({target_iv})},
                ),
            ),
            (
                "card-map-exactness",
                "        if set(evidence.card_sources) != set(admitted_cards):",
                {target_iv: frozenset({CARD_A})},
                frozenset({iv_card}),
                frozenset(),
                lambda contract: target_iv_replan_evidence(
                    contract,
                    guide=iv_guide,
                    source_reports=frozenset({chain_head}),
                    card_sources={
                        iv_card: frozenset({target_iv}),
                        f"{iv_guide}#IMPL-02": frozenset({target_iv}),
                    },
                ),
            ),
            (
                "target-source-restriction",
                "            if any(sources - retained for sources in card_sources.values()):",
                {target_iv: frozenset({CARD_A})},
                frozenset({iv_card}),
                frozenset({f"{iv_guide}#IMPL-02"}),
                lambda contract: target_iv_replan_evidence(
                    contract,
                    guide=iv_guide,
                    source_reports=frozenset({chain_head}),
                    card_sources={
                        iv_card: frozenset({target_iv}),
                        f"{iv_guide}#IMPL-02": frozenset({f"{chain_head}#IV-09"}),
                    },
                ),
            ),
            (
                "all-target-iv-coverage",
                "            if target_iv_sources != retained:",
                {
                    target_iv: frozenset({CARD_A}),
                    second_iv: frozenset({CARD_B}),
                },
                frozenset({iv_card}),
                frozenset(),
                lambda contract: target_iv_replan_evidence(
                    contract,
                    guide=iv_guide,
                    source_reports=frozenset({chain_head}),
                    card_sources={iv_card: frozenset({target_iv})},
                ),
            ),
        )

        for index, (
            label,
            guard,
            target_ivs,
            target_cards,
            invocation_cards,
            build_evidence,
        ) in enumerate(mutations, start=1):
            with self.subTest(mutation=label):
                self.assertEqual(
                    source.count(guard), 1, f"guard is not unique: {guard!r}"
                )
                indent = guard[: len(guard) - len(guard.lstrip())]
                mutated_source = source.replace(guard, f"{indent}if False:", 1)
                module_name = f"target_iv_replan_mutant_{index}"
                mutant = types.ModuleType(module_name)
                mutant.__file__ = str(CONTRACT_PATH)
                sys.modules[module_name] = mutant
                try:
                    exec(
                        compile(mutated_source, str(CONTRACT_PATH), "exec"),
                        mutant.__dict__,
                    )
                    subject = dirty_target_iv_subject(
                        mutant,
                        chain_head=chain_head,
                        target_ivs=target_ivs,
                    )
                    evidence = build_evidence(mutant)
                    with (
                        self.assertRaises(AssertionError),
                        self.assertRaises(
                            (mutant.EvidenceViolation, mutant.ScopeViolation)
                        ),
                    ):
                        subject.accept_target_iv_guide(
                            evidence=evidence,
                            target_cards=target_cards,
                            invocation_interface_cards=invocation_cards,
                        )
                finally:
                    sys.modules.pop(module_name, None)

    def test_direct_origin_target_iv_requires_the_exact_two_ref_chain(self) -> None:
        """One current IV may retain only its active card's sole origin OP."""

        repair_guide = "docs/impl-guides/direct-origin-repair-guide.md"
        repair_card = f"{repair_guide}#IMPL-01"
        subject, chain_head, target_iv = direct_origin_target_iv_subject(CONTRACT)
        mutable_iv_cards = {CARD_B}
        mutable_origin_sources = {SOURCE_OP_01}
        provenance = CONTRACT.DirectTargetIVOriginProvenance(
            current_head=chain_head,
            direct_current_iv=target_iv,
            origin_card=CARD_B,
            direct_current_iv_cards=mutable_iv_cards,
            origin_op=SOURCE_OP_01,
            origin_card_sources=mutable_origin_sources,
        )
        mutable_iv_cards.add(CARD_A)
        mutable_origin_sources.clear()
        self.assertEqual(provenance.direct_current_iv_cards, frozenset({CARD_B}))
        self.assertEqual(provenance.origin_card_sources, frozenset({SOURCE_OP_01}))
        evidence = target_iv_replan_evidence(
            CONTRACT,
            guide=repair_guide,
            source_reports=frozenset({chain_head}),
            card_sources={repair_card: frozenset({target_iv, SOURCE_OP_01})},
            direct_origin_provenance=provenance,
        )
        global_before = subject.pointers.global_open_set

        subject.accept_target_iv_guide(
            evidence=evidence,
            target_cards=frozenset({repair_card}),
            invocation_interface_cards=frozenset(),
        )

        exact_two = frozenset({target_iv, SOURCE_OP_01})
        self.assertEqual(subject.phase, CONTRACT.Phase.IMPLEMENT)
        self.assertEqual(subject.pointers.current_guide, repair_guide)
        self.assertEqual(subject.pointers.work_source, chain_head)
        self.assertEqual(subject.pointers.delivery_round, 1)
        self.assertIsNone(subject.pointers.pending_implementation_attempt)
        self.assertIsNone(subject.pointers.verification_chain_head)
        self.assertEqual(subject.target_cards, frozenset({repair_card}))
        self.assertEqual(subject.target_findings, exact_two)
        self.assertEqual(subject.pointers.target_open_refs, exact_two)
        self.assertEqual(subject.pointers.target_subset, exact_two)
        self.assertEqual(subject.pointers.global_open_set, global_before)
        self.assertIsNone(
            subject.begin_implementation_attempt(
                guide=repair_guide,
                attempted_cards=frozenset({repair_card}),
            )
        )
        self.assertEqual(subject.pointers.delivery_round, 2)
        self.assertEqual(
            subject.pointers.pending_implementation_attempt.attempted_cards,
            frozenset({repair_card}),
        )

    def test_direct_origin_target_iv_refuses_an_unrelated_still_open_target_op(
        self,
    ) -> None:
        """A planned OP this route cannot retain blocks the replan, never vanishes."""

        repair_guide = "docs/impl-guides/direct-origin-subset-guide.md"
        repair_card = f"{repair_guide}#IMPL-01"

        def evidence_for(chain_head: str, target_iv: str) -> object:
            return target_iv_replan_evidence(
                CONTRACT,
                guide=repair_guide,
                source_reports=frozenset({chain_head}),
                card_sources={repair_card: frozenset({target_iv, SOURCE_OP_01})},
                direct_origin_provenance=CONTRACT.DirectTargetIVOriginProvenance(
                    current_head=chain_head,
                    direct_current_iv=target_iv,
                    origin_card=CARD_B,
                    direct_current_iv_cards=frozenset({CARD_B}),
                    origin_op=SOURCE_OP_01,
                    origin_card_sources=frozenset({SOURCE_OP_01}),
                ),
            )

        subject, chain_head, target_iv = direct_origin_target_iv_subject(CONTRACT)
        widened = subject.pointers.target_open_refs | frozenset({SECOND_SOURCE_OP_01})
        subject.pointers = CONTRACT.replace(
            subject.pointers,
            target_open_refs=widened,
            global_open_set=subject.pointers.global_open_set
            | frozenset({SECOND_SOURCE_OP_01}),
            target_subset=widened,
        )
        subject.target_findings = subject.target_findings | frozenset(
            {SECOND_SOURCE_OP_01}
        )
        before = (
            subject.pointers,
            subject.target_cards,
            subject.target_findings,
            dict(subject.open_target_ivs),
            subject.phase,
        )

        with self.assertRaisesRegex(
            CONTRACT.ScopeViolation, "only remaining target-open refs"
        ):
            subject.accept_target_iv_guide(
                evidence=evidence_for(chain_head, target_iv),
                target_cards=frozenset({repair_card}),
                invocation_interface_cards=frozenset(),
            )

        self.assertEqual(
            (
                subject.pointers,
                subject.target_cards,
                subject.target_findings,
                dict(subject.open_target_ivs),
                subject.phase,
            ),
            before,
        )

        exact_subject, exact_head, exact_iv = direct_origin_target_iv_subject(CONTRACT)
        exact_subject.accept_target_iv_guide(
            evidence=evidence_for(exact_head, exact_iv),
            target_cards=frozenset({repair_card}),
            invocation_interface_cards=frozenset(),
        )
        exact_two = frozenset({exact_iv, SOURCE_OP_01})
        self.assertEqual(exact_subject.pointers.target_open_refs, exact_two)
        self.assertEqual(exact_subject.pointers.target_subset, exact_two)
        self.assertEqual(exact_subject.target_findings, exact_two)

    def test_direct_origin_target_iv_refusals_are_atomic(self) -> None:
        """Malformed roots, relations, and card sources never reset the branch."""

        repair_guide = "docs/impl-guides/direct-origin-refusal-guide.md"
        repair_card = f"{repair_guide}#IMPL-01"
        foreign_head = (
            "docs/impl-guides/direct-origin-foreign-verify-report-20260809-0301.md"
        )
        foreign_iv = f"{foreign_head}#IV-01"
        same_head_extra_iv = (
            "docs/impl-guides/direct-origin-verify-report-20260809-0300.md#IV-02"
        )
        foreign_op = "docs/audits/direct-origin-foreign.md#OP-09"
        same_guide_foreign_card = f"{GUIDE}#IMPL-99"
        cross_guide_card = "docs/impl-guides/foreign-origin-guide.md#IMPL-01"

        def provenance_for(
            contract: object,
            *,
            current_head: str,
            current_iv: str,
            origin_card: str = CARD_B,
            iv_cards: frozenset[str] | None = None,
            origin_op: str = SOURCE_OP_01,
            origin_sources: frozenset[str] | None = None,
        ) -> object:
            return contract.DirectTargetIVOriginProvenance(
                current_head=current_head,
                direct_current_iv=current_iv,
                origin_card=origin_card,
                direct_current_iv_cards=(
                    iv_cards if iv_cards is not None else frozenset({origin_card})
                ),
                origin_op=origin_op,
                origin_card_sources=(
                    origin_sources
                    if origin_sources is not None
                    else frozenset({origin_op})
                ),
            )

        def evidence_for(
            contract: object,
            *,
            chain_head: str,
            target_iv: str,
            source_reports: frozenset[str] | None = None,
            card_sources: frozenset[str] | None = None,
            provenance: object | None = None,
        ) -> object:
            return target_iv_replan_evidence(
                contract,
                guide=repair_guide,
                source_reports=(
                    source_reports
                    if source_reports is not None
                    else frozenset({chain_head})
                ),
                card_sources={
                    repair_card: (
                        card_sources
                        if card_sources is not None
                        else frozenset({target_iv, SOURCE_OP_01})
                    )
                },
                direct_origin_provenance=(
                    provenance
                    if provenance is not None
                    else provenance_for(
                        contract,
                        current_head=chain_head,
                        current_iv=target_iv,
                    )
                ),
            )

        def assert_refused(
            build: object,
            *,
            prepare: object | None = None,
        ) -> None:
            subject, chain_head, target_iv = direct_origin_target_iv_subject(CONTRACT)
            if prepare is not None:
                prepare(subject, chain_head, target_iv)
            before = (
                subject.pointers,
                subject.target_cards,
                subject.target_findings,
                dict(subject.open_target_ivs),
                subject.phase,
            )
            evidence = build(chain_head, target_iv)
            with self.assertRaises(
                (CONTRACT.EvidenceViolation, CONTRACT.ScopeViolation)
            ):
                subject.accept_target_iv_guide(
                    evidence=evidence,
                    target_cards=frozenset({repair_card}),
                    invocation_interface_cards=frozenset(),
                )
            self.assertEqual(
                (
                    subject.pointers,
                    subject.target_cards,
                    subject.target_findings,
                    dict(subject.open_target_ivs),
                    subject.phase,
                ),
                before,
            )

        refusal_cases = {
            "multiple direct roots": lambda head, iv: evidence_for(
                CONTRACT,
                chain_head=head,
                target_iv=iv,
                source_reports=frozenset({head, foreign_head}),
            ),
            "stale current head and IV": lambda _head, _iv: evidence_for(
                CONTRACT,
                chain_head=foreign_head,
                target_iv=foreign_iv,
                card_sources=frozenset({foreign_iv, SOURCE_OP_01}),
            ),
            "omitted origin source": lambda head, iv: evidence_for(
                CONTRACT,
                chain_head=head,
                target_iv=iv,
                card_sources=frozenset({iv}),
            ),
            "extra current-head source": lambda head, iv: evidence_for(
                CONTRACT,
                chain_head=head,
                target_iv=iv,
                card_sources=frozenset({iv, SOURCE_OP_01, same_head_extra_iv}),
            ),
            "foreign active-source claim": lambda head, iv: evidence_for(
                CONTRACT,
                chain_head=head,
                target_iv=iv,
                card_sources=frozenset({iv, foreign_op}),
                provenance=provenance_for(
                    CONTRACT,
                    current_head=head,
                    current_iv=iv,
                    origin_op=foreign_op,
                ),
            ),
        }
        for name, build in refusal_cases.items():
            with self.subTest(case=name):
                if name == "foreign active-source claim":
                    assert_refused(
                        build,
                        prepare=lambda subject, _head, iv: setattr(
                            subject,
                            "pointers",
                            CONTRACT.replace(
                                subject.pointers,
                                target_open_refs=frozenset({iv, foreign_op}),
                                global_open_set=frozenset({iv, foreign_op}),
                                target_subset=frozenset({iv, foreign_op}),
                            ),
                        ),
                    )
                else:
                    assert_refused(build)

        def card_prepare(card: str) -> object:
            def prepare(subject: object, _head: str, target_iv: str) -> None:
                subject.open_target_ivs = {target_iv: frozenset({card})}

            return prepare

        assert_refused(
            lambda head, iv: evidence_for(
                CONTRACT,
                chain_head=head,
                target_iv=iv,
                provenance=provenance_for(
                    CONTRACT,
                    current_head=head,
                    current_iv=iv,
                    origin_card=same_guide_foreign_card,
                ),
            ),
            prepare=card_prepare(same_guide_foreign_card),
        )

        def cross_guide_prepare(subject: object, _head: str, target_iv: str) -> None:
            subject.target_cards = frozenset({cross_guide_card})
            subject.open_target_ivs = {target_iv: frozenset({cross_guide_card})}

        assert_refused(
            lambda head, iv: evidence_for(
                CONTRACT,
                chain_head=head,
                target_iv=iv,
                provenance=provenance_for(
                    CONTRACT,
                    current_head=head,
                    current_iv=iv,
                    origin_card=cross_guide_card,
                ),
            ),
            prepare=cross_guide_prepare,
        )
        assert_refused(
            lambda head, iv: evidence_for(CONTRACT, chain_head=head, target_iv=iv),
            prepare=lambda subject, _head, iv: setattr(
                subject,
                "open_target_ivs",
                {iv: frozenset({CARD_A})},
            ),
        )
        assert_refused(
            lambda head, iv: evidence_for(CONTRACT, chain_head=head, target_iv=iv),
            prepare=lambda subject, _head, iv: setattr(
                subject,
                "pointers",
                CONTRACT.replace(
                    subject.pointers,
                    target_open_refs=frozenset({iv}),
                    target_subset=frozenset({iv}),
                ),
            ),
        )

        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "name only"):
            provenance_for(
                CONTRACT,
                current_head=foreign_head,
                current_iv=foreign_iv,
                iv_cards=frozenset({CARD_A, CARD_B}),
            )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "sole source"):
            provenance_for(
                CONTRACT,
                current_head=foreign_head,
                current_iv=foreign_iv,
                origin_sources=frozenset(),
            )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "sole source"):
            provenance_for(
                CONTRACT,
                current_head=foreign_head,
                current_iv=foreign_iv,
                origin_sources=frozenset({SOURCE_OP_01, foreign_op}),
            )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "docs/audits"):
            provenance_for(
                CONTRACT,
                current_head=foreign_head,
                current_iv=foreign_iv,
                origin_op="docs/impl-guides/not-an-origin.md#OP-01",
            )
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "exact DirectTargetIVOriginProvenance"
        ):
            target_iv_replan_evidence(
                CONTRACT,
                guide=repair_guide,
                source_reports=frozenset({foreign_head}),
                card_sources={repair_card: frozenset({foreign_iv, SOURCE_OP_01})},
                direct_origin_provenance=types.SimpleNamespace(),
            )

        valid_direct = provenance_for(
            CONTRACT,
            current_head=foreign_head,
            current_iv=foreign_iv,
        )
        valid_carried = CONTRACT.CarriedTargetIVProvenance(
            current_head=foreign_head,
            direct_current_iv=foreign_iv,
            predecessor_report=(
                "docs/impl-guides/direct-origin-predecessor-verify-report-"
                "20260809-0259.md"
            ),
            current_head_predecessor_reports=frozenset(
                {
                    "docs/impl-guides/direct-origin-predecessor-verify-report-"
                    "20260809-0259.md"
                }
            ),
            carried_predecessor_iv=(
                "docs/impl-guides/direct-origin-predecessor-verify-report-"
                "20260809-0259.md#IV-01"
            ),
            canonical_op=foreign_op,
            canonical_op_parents=frozenset({foreign_iv}),
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "either one"):
            target_iv_replan_evidence(
                CONTRACT,
                guide=repair_guide,
                source_reports=frozenset({foreign_head}),
                card_sources={repair_card: frozenset({foreign_iv, SOURCE_OP_01})},
                direct_origin_provenance=valid_direct,
                carried_provenance=valid_carried,
            )

        pending_subject, pending_head, pending_iv = direct_origin_target_iv_subject(
            CONTRACT
        )
        pending = CONTRACT.ImplementationAttemptAdmission(
            guide=GUIDE,
            delivery_round=2,
            attempted_cards=frozenset({CARD_B}),
            verification_feedback=pending_head,
        )
        pending_subject._install_delivery_round(
            2,
            pending_implementation_attempt=pending,
        )
        pending_before = (
            pending_subject.pointers,
            pending_subject.target_cards,
            pending_subject.target_findings,
            dict(pending_subject.open_target_ivs),
            pending_subject.phase,
        )
        with self.assertRaisesRegex(
            CONTRACT.TransitionViolation,
            "cannot replace an admitted implementation attempt",
        ):
            pending_subject.accept_target_iv_guide(
                evidence=evidence_for(
                    CONTRACT,
                    chain_head=pending_head,
                    target_iv=pending_iv,
                ),
                target_cards=frozenset({repair_card}),
                invocation_interface_cards=frozenset(),
            )
        self.assertEqual(
            (
                pending_subject.pointers,
                pending_subject.target_cards,
                pending_subject.target_findings,
                dict(pending_subject.open_target_ivs),
                pending_subject.phase,
            ),
            pending_before,
        )

    def test_direct_origin_target_iv_guards_have_failure_oriented_mutations(
        self,
    ) -> None:
        """Every finite provenance and admission relation can redden its test."""

        source = CONTRACT_PATH.read_text(encoding="utf-8")
        chain_head = "docs/impl-guides/direct-origin-verify-report-20260809-0300.md"
        target_iv = f"{chain_head}#IV-01"
        repair_guide = "docs/impl-guides/direct-origin-mutation-guide.md"
        repair_card = f"{repair_guide}#IMPL-01"
        foreign_head = (
            "docs/impl-guides/direct-origin-foreign-verify-report-20260809-0302.md"
        )
        foreign_iv = f"{foreign_head}#IV-01"
        foreign_op = "docs/audits/direct-origin-mutation-foreign.md#OP-09"
        foreign_card = f"{GUIDE}#IMPL-99"
        cross_guide_card = "docs/impl-guides/direct-origin-cross-guide.md#IMPL-01"

        def load_mutant(label: str, guards: tuple[str, ...]) -> tuple[object, str]:
            mutated = source
            for guard in guards:
                self.assertEqual(
                    mutated.count(guard), 1, f"guard is not unique: {label}"
                )
                first_line = guard.splitlines()[0]
                indent = first_line[: len(first_line) - len(first_line.lstrip())]
                mutated = mutated.replace(guard, f"{indent}if False:", 1)
            module_name = f"direct_origin_target_iv_mutant_{label}"
            mutant = types.ModuleType(module_name)
            mutant.__file__ = str(CONTRACT_PATH)
            sys.modules[module_name] = mutant
            exec(compile(mutated, str(CONTRACT_PATH), "exec"), mutant.__dict__)
            return mutant, module_name

        def provenance_for(
            contract: object,
            *,
            current_head: str = chain_head,
            current_iv: str = target_iv,
            origin_card: str = CARD_B,
            iv_cards: frozenset[str] | None = None,
            origin_op: str = SOURCE_OP_01,
            origin_sources: frozenset[str] | None = None,
        ) -> object:
            return contract.DirectTargetIVOriginProvenance(
                current_head=current_head,
                direct_current_iv=current_iv,
                origin_card=origin_card,
                direct_current_iv_cards=(
                    iv_cards if iv_cards is not None else frozenset({origin_card})
                ),
                origin_op=origin_op,
                origin_card_sources=(
                    origin_sources
                    if origin_sources is not None
                    else frozenset({origin_op})
                ),
            )

        def evidence_for(
            contract: object,
            *,
            provenance: object | None = None,
            source_reports: frozenset[str] | None = None,
            card_sources: frozenset[str] | None = None,
        ) -> object:
            return target_iv_replan_evidence(
                contract,
                guide=repair_guide,
                source_reports=(
                    source_reports
                    if source_reports is not None
                    else frozenset({chain_head})
                ),
                card_sources={
                    repair_card: (
                        card_sources
                        if card_sources is not None
                        else frozenset({target_iv, SOURCE_OP_01})
                    )
                },
                direct_origin_provenance=(
                    provenance if provenance is not None else provenance_for(contract)
                ),
            )

        construction_mutations = (
            (
                "iv_report",
                "        if direct_origin_iv_report != self.current_head:",
                {
                    "current_head": chain_head,
                    "current_iv": foreign_iv,
                },
            ),
            (
                "iv_card",
                "        if exact_direct_cards != frozenset({self.origin_card}):",
                {"iv_cards": frozenset()},
            ),
            (
                "origin_source",
                "        if exact_direct_origin_sources != frozenset({self.origin_op}):",
                {"origin_sources": frozenset({foreign_op})},
            ),
            (
                "origin_report",
                '        if not self.origin_op.rpartition("#")[0].startswith("docs/audits/"): ',
                {"origin_op": "docs/impl-guides/not-an-origin.md#OP-01"},
            ),
        )
        for label, guard, overrides in construction_mutations:
            with self.subTest(mutation=label):
                exact_guard = guard.rstrip()
                mutant, module_name = load_mutant(label, (exact_guard,))
                try:
                    with (
                        self.assertRaises(AssertionError),
                        self.assertRaises(mutant.EvidenceViolation),
                    ):
                        provenance_for(mutant, **overrides)
                finally:
                    sys.modules.pop(module_name, None)

        exclusivity_guard = "        if len(provenance_forms) > 1:"
        exclusivity_mutant, exclusivity_name = load_mutant(
            "exclusive_shape", (exclusivity_guard,)
        )
        try:
            predecessor_report = (
                "docs/impl-guides/direct-origin-predecessor-verify-report-"
                "20260809-0259.md"
            )
            carried = exclusivity_mutant.CarriedTargetIVProvenance(
                current_head=chain_head,
                direct_current_iv=target_iv,
                predecessor_report=predecessor_report,
                current_head_predecessor_reports=frozenset({predecessor_report}),
                carried_predecessor_iv=f"{predecessor_report}#IV-01",
                canonical_op=foreign_op,
                canonical_op_parents=frozenset({target_iv}),
            )
            with (
                self.assertRaises(AssertionError),
                self.assertRaises(exclusivity_mutant.EvidenceViolation),
            ):
                target_iv_replan_evidence(
                    exclusivity_mutant,
                    guide=repair_guide,
                    source_reports=frozenset({chain_head}),
                    card_sources={repair_card: frozenset({target_iv, SOURCE_OP_01})},
                    direct_origin_provenance=provenance_for(exclusivity_mutant),
                    carried_provenance=carried,
                )
        finally:
            sys.modules.pop(exclusivity_name, None)

        # The inherited-subset guard co-guards every state that leaves a target
        # ref this route cannot retain, so a case whose own guard also protects
        # such a state disables both, exactly as the global-open case below does.
        subset_guard = "            if typed_open_refs != exact_direct_origin_refs:"
        acceptance_mutations = (
            (
                "current_head",
                ("            if direct_origin.current_head != chain_head:",),
                lambda contract, subject: (
                    setattr(
                        subject,
                        "pointers",
                        contract.replace(
                            subject.pointers, verification_chain_head=foreign_head
                        ),
                    ),
                    evidence_for(contract),
                )[1],
                lambda evidence: object.__setattr__(
                    evidence, "source_reports", frozenset({foreign_head})
                ),
            ),
            (
                "one_current_iv",
                (
                    "            if target_ivs != frozenset({direct_origin.direct_current_iv}):",
                    subset_guard,
                ),
                lambda contract, subject: (
                    setattr(
                        subject,
                        "open_target_ivs",
                        {
                            target_iv: frozenset({CARD_B}),
                            f"{chain_head}#IV-02": frozenset({CARD_A}),
                        },
                    ),
                    setattr(
                        subject,
                        "pointers",
                        contract.replace(
                            subject.pointers,
                            target_open_refs=subject.pointers.target_open_refs
                            | frozenset({f"{chain_head}#IV-02"}),
                            global_open_set=subject.pointers.global_open_set
                            | frozenset({f"{chain_head}#IV-02"}),
                            target_subset=subject.pointers.target_subset
                            | frozenset({f"{chain_head}#IV-02"}),
                        ),
                    ),
                    evidence_for(contract),
                )[2],
                lambda _evidence: None,
            ),
            (
                "iv_names_origin_card",
                (
                    "            if (\n"
                    "                self.open_target_ivs[direct_origin.direct_current_iv]\n"
                    "                != direct_origin.direct_current_iv_cards\n"
                    "            ):",
                ),
                lambda contract, subject: (
                    setattr(
                        subject,
                        "open_target_ivs",
                        {target_iv: frozenset({CARD_A})},
                    ),
                    evidence_for(contract),
                )[1],
                lambda _evidence: None,
            ),
            (
                "origin_card_active",
                ("            if direct_origin.origin_card not in self.target_cards:",),
                lambda contract, subject: (
                    setattr(
                        subject,
                        "open_target_ivs",
                        {target_iv: frozenset({foreign_card})},
                    ),
                    evidence_for(
                        contract,
                        provenance=provenance_for(
                            contract,
                            origin_card=foreign_card,
                        ),
                    ),
                )[1],
                lambda _evidence: None,
            ),
            (
                "origin_card_guide",
                (
                    "            if (\n"
                    '                direct_origin.origin_card.rpartition("#")[0]\n'
                    "                != self.pointers.current_guide\n"
                    "            ):",
                ),
                lambda contract, subject: (
                    setattr(subject, "target_cards", frozenset({cross_guide_card})),
                    setattr(
                        subject,
                        "open_target_ivs",
                        {target_iv: frozenset({cross_guide_card})},
                    ),
                    evidence_for(
                        contract,
                        provenance=provenance_for(
                            contract,
                            origin_card=cross_guide_card,
                        ),
                    ),
                )[2],
                lambda _evidence: None,
            ),
            (
                "origin_target_finding",
                (
                    "            if direct_origin.origin_op not in self.target_findings:",
                ),
                lambda contract, subject: (
                    setattr(
                        subject,
                        "pointers",
                        contract.replace(
                            subject.pointers,
                            target_open_refs=frozenset({target_iv, foreign_op}),
                            global_open_set=frozenset({target_iv, foreign_op}),
                            target_subset=frozenset({target_iv, foreign_op}),
                        ),
                    ),
                    evidence_for(
                        contract,
                        provenance=provenance_for(contract, origin_op=foreign_op),
                        card_sources=frozenset({target_iv, foreign_op}),
                    ),
                )[1],
                lambda _evidence: None,
            ),
            (
                "origin_target_open",
                (
                    "            if direct_origin.origin_op not in typed_open_refs:",
                    subset_guard,
                ),
                lambda contract, subject: (
                    setattr(
                        subject,
                        "pointers",
                        contract.replace(
                            subject.pointers,
                            target_open_refs=frozenset({target_iv}),
                            target_subset=frozenset({target_iv}),
                        ),
                    ),
                    evidence_for(contract),
                )[1],
                lambda _evidence: None,
            ),
            (
                "exact_inherited_subset",
                (subset_guard,),
                lambda contract, subject: (
                    setattr(
                        subject,
                        "target_findings",
                        subject.target_findings | frozenset({SECOND_SOURCE_OP_01}),
                    ),
                    setattr(
                        subject,
                        "pointers",
                        contract.replace(
                            subject.pointers,
                            target_open_refs=subject.pointers.target_open_refs
                            | frozenset({SECOND_SOURCE_OP_01}),
                            global_open_set=subject.pointers.global_open_set
                            | frozenset({SECOND_SOURCE_OP_01}),
                            target_subset=subject.pointers.target_subset
                            | frozenset({SECOND_SOURCE_OP_01}),
                        ),
                    ),
                    evidence_for(contract),
                )[2],
                lambda _evidence: None,
            ),
            (
                "singleton_root",
                (
                    "            if evidence.source_reports != direct_origin_source_reports:",
                ),
                lambda contract, _subject: evidence_for(contract),
                lambda evidence: object.__setattr__(
                    evidence,
                    "source_reports",
                    frozenset({chain_head, foreign_head}),
                ),
            ),
            (
                "exact_repair_sources",
                (
                    "            if any(\n"
                    "                card_sources[card] != exact_direct_origin_refs\n"
                    "                for card in admitted_cards\n"
                    "            ):",
                ),
                lambda contract, _subject: evidence_for(
                    contract, card_sources=frozenset({target_iv})
                ),
                lambda _evidence: None,
            ),
        )
        for label, guards, prepare, mutate_evidence in acceptance_mutations:
            with self.subTest(mutation=label):
                mutant, module_name = load_mutant(label, guards)
                try:
                    subject, _, _ = direct_origin_target_iv_subject(mutant)
                    evidence = prepare(mutant, subject)
                    mutate_evidence(evidence)
                    if label == "current_head":
                        # The typed proof is independently rehydrated at the
                        # public boundary, so removing one later equality
                        # check must still fail closed.
                        with self.assertRaises(
                            (mutant.EvidenceViolation, mutant.ScopeViolation)
                        ):
                            subject.accept_target_iv_guide(
                                evidence=evidence,
                                target_cards=frozenset({repair_card}),
                                invocation_interface_cards=frozenset(),
                            )
                    else:
                        with (
                            self.assertRaises(AssertionError),
                            self.assertRaises(
                                (mutant.EvidenceViolation, mutant.ScopeViolation)
                            ),
                        ):
                            subject.accept_target_iv_guide(
                                evidence=evidence,
                                target_cards=frozenset({repair_card}),
                                invocation_interface_cards=frozenset(),
                            )
                finally:
                    sys.modules.pop(module_name, None)

        global_guards = (
            "            if not exact_direct_origin_refs <= self.pointers.global_open_set:",
            "        if not self.target_subset <= self.global_open_set:",
        )
        global_mutant, global_name = load_mutant("global_open", global_guards)
        try:
            subject, _, _ = direct_origin_target_iv_subject(global_mutant)
            object.__setattr__(
                subject.pointers,
                "global_open_set",
                frozenset({target_iv}),
            )
            with (
                self.assertRaises(AssertionError),
                self.assertRaises(
                    (global_mutant.EvidenceViolation, global_mutant.ScopeViolation)
                ),
            ):
                subject.accept_target_iv_guide(
                    evidence=evidence_for(global_mutant),
                    target_cards=frozenset({repair_card}),
                    invocation_interface_cards=frozenset(),
                )
        finally:
            sys.modules.pop(global_name, None)

        state_mutations = (
            (
                "target_findings_state",
                "            next_target_findings = exact_direct_origin_refs",
                "            next_target_findings = target_ivs",
            ),
            (
                "target_open_state",
                "            next_target_open_refs = exact_direct_origin_refs",
                "            next_target_open_refs = target_ivs",
            ),
            (
                "target_findings_state_missing_current_iv",
                "            next_target_findings = exact_direct_origin_refs",
                "            next_target_findings = frozenset({direct_origin.origin_op})",
            ),
            (
                "target_open_state_missing_current_iv",
                "            next_target_open_refs = exact_direct_origin_refs",
                "            next_target_open_refs = frozenset({direct_origin.origin_op})",
            ),
        )
        for label, guard, replacement in state_mutations:
            with self.subTest(mutation=label):
                self.assertEqual(source.count(guard), 1)
                mutated_source = source.replace(guard, replacement, 1)
                module_name = f"direct_origin_target_iv_mutant_{label}"
                mutant = types.ModuleType(module_name)
                mutant.__file__ = str(CONTRACT_PATH)
                sys.modules[module_name] = mutant
                try:
                    exec(
                        compile(mutated_source, str(CONTRACT_PATH), "exec"),
                        mutant.__dict__,
                    )
                    subject, _, _ = direct_origin_target_iv_subject(mutant)
                    subject.accept_target_iv_guide(
                        evidence=evidence_for(mutant),
                        target_cards=frozenset({repair_card}),
                        invocation_interface_cards=frozenset(),
                    )
                    exact_two = frozenset({target_iv, SOURCE_OP_01})
                    with self.assertRaises(AssertionError):
                        self.assertEqual(subject.target_findings, exact_two)
                        self.assertEqual(subject.pointers.target_open_refs, exact_two)
                finally:
                    sys.modules.pop(module_name, None)

    def test_carried_target_iv_replan_requires_one_direct_chain_and_parented_op(
        self,
    ) -> None:
        """The sole carried route closes current + predecessor IVs, nothing else."""

        canonical_op_report = "docs/audits/carried-canonical-op.md"
        canonical_op = f"{canonical_op_report}#OP-01"
        carried_guide = "docs/impl-guides/carried-current-iv-guide.md"
        carried_card = f"{carried_guide}#IMPL-01"
        foreign_report = "docs/impl-guides/foreign-verify-report-20260808-2314.md"
        foreign_iv = f"{foreign_report}#IV-01"

        (
            subject,
            predecessor_report,
            predecessor_iv,
            current_report,
            current_iv,
        ) = carried_target_iv_subject(CONTRACT)

        def evidence_for(
            contract: object,
            *,
            source_reports: frozenset[str] | None = None,
            current_predecessors: frozenset[str] | None = None,
            predecessor: str | None = None,
            carried_iv: str | None = None,
            op_parents: frozenset[str] | None = None,
            card_sources: frozenset[str] | None = None,
        ) -> object:
            exact_predecessor = predecessor or predecessor_report
            exact_carried_iv = carried_iv or predecessor_iv
            provenance = contract.CarriedTargetIVProvenance(
                current_head=current_report,
                direct_current_iv=current_iv,
                predecessor_report=exact_predecessor,
                current_head_predecessor_reports=(
                    current_predecessors
                    if current_predecessors is not None
                    else frozenset({exact_predecessor})
                ),
                carried_predecessor_iv=exact_carried_iv,
                canonical_op=canonical_op,
                canonical_op_parents=(
                    op_parents if op_parents is not None else frozenset({current_iv})
                ),
            )
            return target_iv_replan_evidence(
                contract,
                guide=carried_guide,
                source_reports=(
                    source_reports
                    if source_reports is not None
                    else frozenset({current_report})
                ),
                card_sources={
                    carried_card: (
                        card_sources
                        if card_sources is not None
                        else frozenset({current_iv, predecessor_iv, canonical_op})
                    )
                },
                carried_provenance=provenance,
            )

        subject.accept_target_iv_guide(
            evidence=evidence_for(CONTRACT),
            target_cards=frozenset({carried_card}),
            invocation_interface_cards=frozenset(),
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.IMPLEMENT)
        self.assertEqual(subject.pointers.current_guide, carried_guide)
        self.assertEqual(subject.pointers.work_source, current_report)
        self.assertEqual(subject.pointers.delivery_round, 2)
        self.assertEqual(
            subject.target_findings, frozenset({current_iv, predecessor_iv})
        )
        self.assertEqual(
            subject.pointers.target_open_refs, frozenset({current_iv, predecessor_iv})
        )

        def assert_refused(build_evidence: object) -> None:
            (
                fresh,
                fresh_predecessor_report,
                fresh_predecessor_iv,
                fresh_current_report,
                fresh_current_iv,
            ) = carried_target_iv_subject(CONTRACT)
            self.assertEqual(fresh_predecessor_report, predecessor_report)
            self.assertEqual(fresh_predecessor_iv, predecessor_iv)
            self.assertEqual(fresh_current_report, current_report)
            self.assertEqual(fresh_current_iv, current_iv)
            before = (
                fresh.pointers,
                fresh.target_cards,
                fresh.target_findings,
                dict(fresh.open_target_ivs),
                fresh.phase,
            )
            with self.assertRaises(
                (CONTRACT.EvidenceViolation, CONTRACT.ScopeViolation)
            ):
                fresh.accept_target_iv_guide(
                    evidence=build_evidence,
                    target_cards=frozenset({carried_card}),
                    invocation_interface_cards=frozenset(),
                )
            self.assertEqual(
                (
                    fresh.pointers,
                    fresh.target_cards,
                    fresh.target_findings,
                    dict(fresh.open_target_ivs),
                    fresh.phase,
                ),
                before,
            )

        assert_refused(
            evidence_for(
                CONTRACT,
                source_reports=frozenset({current_report, foreign_report}),
            )
        )
        for parents in (
            frozenset(),
            frozenset({foreign_report}),
            frozenset({predecessor_report, foreign_report}),
        ):
            with (
                self.subTest(current_head_parents=parents),
                self.assertRaisesRegex(
                    CONTRACT.EvidenceViolation, "current dirty verification parent set"
                ),
            ):
                evidence_for(CONTRACT, current_predecessors=parents)
        for parents in (
            frozenset({current_iv, predecessor_iv}),
            frozenset({foreign_iv}),
        ):
            with (
                self.subTest(op_parents=parents),
                self.assertRaisesRegex(
                    CONTRACT.EvidenceViolation, "canonical OP parent set"
                ),
            ):
                evidence_for(CONTRACT, op_parents=parents)
        assert_refused(
            evidence_for(
                CONTRACT,
                card_sources=frozenset({current_iv, predecessor_iv}),
            )
        )
        forged_current_head = evidence_for(CONTRACT)
        assert forged_current_head.carried_provenance is not None
        object.__setattr__(
            forged_current_head.carried_provenance, "current_head", foreign_report
        )
        # The phase pointer still names the true predecessor.  This must refuse
        # the forged typed snapshot because its current head is not the dirty
        # verification chain head; ``work_source`` is only a consistency check.
        assert_refused(forged_current_head)
        foreign_predecessor = f"{foreign_report}#IV-02"
        assert_refused(
            evidence_for(
                CONTRACT,
                predecessor=foreign_report,
                carried_iv=foreign_predecessor,
                current_predecessors=frozenset({foreign_report}),
                card_sources=frozenset({current_iv, foreign_predecessor, canonical_op}),
            )
        )

    def test_carried_target_iv_guards_have_failure_oriented_mutations(self) -> None:
        """Every carried-link guard must be capable of admitting its bad mutation."""

        source = CONTRACT_PATH.read_text(encoding="utf-8")
        canonical_op = "docs/audits/carried-canonical-op.md#OP-01"
        carried_guide = "docs/impl-guides/carried-current-mutation-guide.md"
        carried_card = f"{carried_guide}#IMPL-01"
        foreign_report = "docs/impl-guides/foreign-verify-report-20260808-2315.md"
        foreign_iv = f"{foreign_report}#IV-01"

        def valid_evidence(
            contract: object,
            *,
            predecessor_report: str,
            predecessor_iv: str,
            current_report: str,
            current_iv: str,
            current_predecessors: frozenset[str] | None = None,
            op_parents: frozenset[str] | None = None,
            source_reports: frozenset[str] | None = None,
            card_sources: frozenset[str] | None = None,
        ) -> object:
            return target_iv_replan_evidence(
                contract,
                guide=carried_guide,
                source_reports=(
                    source_reports
                    if source_reports is not None
                    else frozenset({current_report})
                ),
                card_sources={
                    carried_card: (
                        card_sources
                        if card_sources is not None
                        else frozenset({current_iv, predecessor_iv, canonical_op})
                    )
                },
                carried_provenance=contract.CarriedTargetIVProvenance(
                    current_head=current_report,
                    direct_current_iv=current_iv,
                    predecessor_report=predecessor_report,
                    current_head_predecessor_reports=(
                        current_predecessors
                        if current_predecessors is not None
                        else frozenset({predecessor_report})
                    ),
                    carried_predecessor_iv=predecessor_iv,
                    canonical_op=canonical_op,
                    canonical_op_parents=(
                        op_parents
                        if op_parents is not None
                        else frozenset({current_iv})
                    ),
                ),
            )

        def current_subject(contract: object) -> tuple[object, str, str, str, str]:
            return carried_target_iv_subject(contract)

        def forged_current_head_evidence(
            contract: object, values: tuple[object, str, str, str, str]
        ) -> object:
            evidence = valid_evidence(
                contract,
                predecessor_report=values[1],
                predecessor_iv=values[2],
                current_report=values[3],
                current_iv=values[4],
            )
            assert evidence.carried_provenance is not None
            object.__setattr__(
                evidence.carried_provenance, "current_head", foreign_report
            )
            return evidence

        mutations = (
            (
                "current-head-parent-set",
                "        if exact_current_predecessors != frozenset({self.predecessor_report}):",
                lambda contract, values: valid_evidence(
                    contract,
                    predecessor_report=values[1],
                    predecessor_iv=values[2],
                    current_report=values[3],
                    current_iv=values[4],
                    current_predecessors=frozenset(),
                ),
                lambda _subject, _values: None,
            ),
            (
                "canonical-op-parent-set",
                "        if exact_parents != frozenset({self.direct_current_iv}):",
                lambda contract, values: valid_evidence(
                    contract,
                    predecessor_report=values[1],
                    predecessor_iv=values[2],
                    current_report=values[3],
                    current_iv=values[4],
                    op_parents=frozenset({values[4], values[2]}),
                ),
                lambda _subject, _values: None,
            ),
            (
                "current-head-equality",
                "            if carried.current_head != chain_head:",
                forged_current_head_evidence,
                lambda _subject, _values: None,
            ),
            (
                "one-direct-source",
                "            if evidence.source_reports != current_direct_sources:",
                lambda contract, values: valid_evidence(
                    contract,
                    predecessor_report=values[1],
                    predecessor_iv=values[2],
                    current_report=values[3],
                    current_iv=values[4],
                    source_reports=frozenset({values[3], foreign_report}),
                ),
                lambda _subject, _values: None,
            ),
            (
                "one-direct-current-iv",
                "            if target_ivs != frozenset({carried.direct_current_iv}):",
                lambda contract, values: valid_evidence(
                    contract,
                    predecessor_report=values[1],
                    predecessor_iv=values[2],
                    current_report=values[3],
                    current_iv=values[4],
                ),
                lambda subject, values: (
                    setattr(
                        subject,
                        "open_target_ivs",
                        {
                            values[4]: frozenset({carried_card}),
                            f"{values[3]}#IV-02": frozenset({carried_card}),
                        },
                    ),
                    setattr(
                        subject,
                        "pointers",
                        CONTRACT.replace(
                            subject.pointers,
                            target_open_refs=frozenset(
                                {values[2], values[4], f"{values[3]}#IV-02"}
                            ),
                            global_open_set=frozenset(
                                {values[2], values[4], f"{values[3]}#IV-02"}
                            ),
                            target_subset=frozenset(
                                {values[2], values[4], f"{values[3]}#IV-02"}
                            ),
                        ),
                    ),
                ),
            ),
            (
                "predecessor-chain-consistency",
                "            if carried.predecessor_report != self.pointers.work_source:",
                lambda contract, values: valid_evidence(
                    contract,
                    predecessor_report=foreign_report,
                    predecessor_iv=foreign_iv,
                    current_report=values[3],
                    current_iv=values[4],
                    current_predecessors=frozenset({foreign_report}),
                    card_sources=frozenset({values[4], foreign_iv, canonical_op}),
                ),
                lambda subject, values: (
                    setattr(subject, "target_findings", frozenset({foreign_iv})),
                    setattr(
                        subject,
                        "pointers",
                        CONTRACT.replace(
                            subject.pointers,
                            target_open_refs=frozenset({values[4], foreign_iv}),
                            global_open_set=frozenset({values[4], foreign_iv}),
                            target_subset=frozenset({values[4], foreign_iv}),
                        ),
                    ),
                ),
            ),
            (
                "complete-card-provenance",
                "            if any(card_sources[card] != carried_card_sources for card in target_cards):",
                lambda contract, values: valid_evidence(
                    contract,
                    predecessor_report=values[1],
                    predecessor_iv=values[2],
                    current_report=values[3],
                    current_iv=values[4],
                    card_sources=frozenset({values[4], values[2]}),
                ),
                lambda _subject, _values: None,
            ),
        )

        for index, (label, guard, build_evidence, prepare) in enumerate(
            mutations, start=1
        ):
            with self.subTest(mutation=label):
                self.assertEqual(source.count(guard), 1, guard)
                first_guard_line = guard.splitlines()[0]
                indent = first_guard_line[
                    : len(first_guard_line) - len(first_guard_line.lstrip())
                ]
                mutated_source = source.replace(guard, f"{indent}if False:", 1)
                module_name = f"carried_target_iv_mutant_{index}"
                mutant = types.ModuleType(module_name)
                mutant.__file__ = str(CONTRACT_PATH)
                sys.modules[module_name] = mutant
                try:
                    exec(
                        compile(mutated_source, str(CONTRACT_PATH), "exec"),
                        mutant.__dict__,
                    )
                    values = current_subject(mutant)
                    subject = values[0]
                    prepare(subject, values)
                    evidence = build_evidence(mutant, values)
                    if label == "current-head-equality":
                        # Rehydrating the carried proof keeps the earlier
                        # constructor invariant live even if this redundant
                        # admission equality is removed.
                        with self.assertRaises(
                            (mutant.EvidenceViolation, mutant.ScopeViolation)
                        ):
                            subject.accept_target_iv_guide(
                                evidence=evidence,
                                target_cards=frozenset({carried_card}),
                                invocation_interface_cards=frozenset(),
                            )
                    else:
                        with (
                            self.assertRaises(AssertionError),
                            self.assertRaises(
                                (mutant.EvidenceViolation, mutant.ScopeViolation)
                            ),
                        ):
                            subject.accept_target_iv_guide(
                                evidence=evidence,
                                target_cards=frozenset({carried_card}),
                                invocation_interface_cards=frozenset(),
                            )
                finally:
                    sys.modules.pop(module_name, None)

    def test_recarried_target_iv_requires_exact_five_ref_provenance(self) -> None:
        """The fixed re-carry route admits five refs and refuses every expansion."""

        recarried_guide = "docs/impl-guides/fixed-recarried-guide.md"
        recarried_card = f"{recarried_guide}#IMPL-01"
        origin_card = ORIGIN_GUIDE_CARD
        foreign_report = "docs/impl-guides/foreign-verify-report-20260808-2316.md"
        foreign_iv = f"{foreign_report}#IV-01"
        foreign_op = "docs/audits/foreign-origin.md#OP-09"

        def evidence_for(
            contract: object,
            values: tuple[object, str, str, str, str, str, str, str, str],
            *,
            source_reports: frozenset[str] | None = None,
            current_parents: frozenset[str] | None = None,
            immediate_parents: frozenset[str] | None = None,
            canonical_parents: frozenset[str] | None = None,
            ancestor_cards: frozenset[str] | None = None,
            origin_sources: frozenset[str] | None = None,
            card_sources: frozenset[str] | None = None,
            carried_provenance: object | None = None,
        ) -> object:
            (
                _,
                ancestor_report,
                ancestor_iv,
                immediate_report,
                immediate_iv,
                current_report,
                current_iv,
                canonical_op,
                origin_op,
            ) = values
            exact_five = frozenset(
                {current_iv, immediate_iv, ancestor_iv, canonical_op, origin_op}
            )
            provenance = contract.RecarriedTargetIVProvenance(
                current_head=current_report,
                direct_current_iv=current_iv,
                immediate_predecessor_report=immediate_report,
                current_head_parent_reports=(
                    current_parents
                    if current_parents is not None
                    else frozenset({immediate_report})
                ),
                immediate_predecessor_iv=immediate_iv,
                ancestor_report=ancestor_report,
                immediate_predecessor_parent_reports=(
                    immediate_parents
                    if immediate_parents is not None
                    else frozenset({ancestor_report})
                ),
                ancestor_iv=ancestor_iv,
                canonical_op=canonical_op,
                canonical_op_parents=(
                    canonical_parents
                    if canonical_parents is not None
                    else frozenset({immediate_iv})
                ),
                origin_card=origin_card,
                ancestor_iv_cards=(
                    ancestor_cards
                    if ancestor_cards is not None
                    else frozenset({origin_card})
                ),
                origin_op=origin_op,
                origin_card_sources=(
                    origin_sources
                    if origin_sources is not None
                    else frozenset({origin_op})
                ),
            )
            return target_iv_replan_evidence(
                contract,
                guide=recarried_guide,
                source_reports=(
                    source_reports
                    if source_reports is not None
                    else frozenset({current_report})
                ),
                card_sources={
                    recarried_card: (
                        card_sources if card_sources is not None else exact_five
                    )
                },
                carried_provenance=carried_provenance,
                recarried_provenance=provenance,
            )

        values = recarried_target_iv_subject(CONTRACT)
        subject = values[0]
        mutable_current_parents = {values[3]}
        mutable_ancestor_cards = {origin_card}
        evidence = evidence_for(
            CONTRACT,
            values,
            current_parents=mutable_current_parents,
            ancestor_cards=mutable_ancestor_cards,
        )
        mutable_current_parents.add(foreign_report)
        mutable_ancestor_cards.add(f"{origin_card.rpartition('#')[0]}#IMPL-09")
        provenance = evidence.recarried_provenance
        assert provenance is not None
        self.assertEqual(provenance.current_head_parent_reports, frozenset({values[3]}))
        self.assertEqual(provenance.ancestor_iv_cards, frozenset({origin_card}))

        subject.accept_target_iv_guide(
            evidence=evidence,
            target_cards=frozenset({recarried_card}),
            invocation_interface_cards=frozenset(),
        )
        exact_five = frozenset({values[2], values[4], values[6], values[7], values[8]})
        self.assertEqual(evidence.source_reports, frozenset({values[5]}))
        self.assertEqual(evidence.card_sources[recarried_card], exact_five)
        self.assertEqual(subject.target_findings, exact_five)
        self.assertEqual(subject.pointers.target_open_refs, exact_five)
        self.assertEqual(subject.pointers.target_subset, exact_five)
        self.assertIsNone(
            subject.begin_implementation_attempt(
                guide=recarried_guide,
                attempted_cards=frozenset({recarried_card}),
            )
        )
        self.assertEqual(subject.pointers.delivery_round, 4)
        self.assertIsNotNone(subject.pointers.pending_implementation_attempt)

        def assert_admission_refused(
            build: object,
            *,
            prepare: object | None = None,
        ) -> None:
            fresh_values = recarried_target_iv_subject(CONTRACT)
            fresh = fresh_values[0]
            if prepare is not None:
                prepare(fresh, fresh_values)
            before = (
                fresh.pointers,
                fresh.target_cards,
                fresh.target_findings,
                dict(fresh.open_target_ivs),
                fresh.phase,
            )
            with self.assertRaises(
                (CONTRACT.EvidenceViolation, CONTRACT.ScopeViolation)
            ):
                fresh.accept_target_iv_guide(
                    evidence=build(fresh_values),
                    target_cards=frozenset({recarried_card}),
                    invocation_interface_cards=frozenset(),
                )
            self.assertEqual(
                (
                    fresh.pointers,
                    fresh.target_cards,
                    fresh.target_findings,
                    dict(fresh.open_target_ivs),
                    fresh.phase,
                ),
                before,
            )

        assert_admission_refused(
            lambda fresh_values: evidence_for(
                CONTRACT,
                fresh_values,
                source_reports=frozenset({fresh_values[5], foreign_report}),
            )
        )
        for missing_ref in exact_five:
            with self.subTest(missing_card_source=missing_ref):
                assert_admission_refused(
                    lambda fresh_values, missing_ref=missing_ref: evidence_for(
                        CONTRACT,
                        fresh_values,
                        card_sources=frozenset(
                            {
                                fresh_values[2],
                                fresh_values[4],
                                fresh_values[6],
                                fresh_values[7],
                                fresh_values[8],
                            }
                            - {missing_ref}
                        ),
                    )
                )
        assert_admission_refused(
            lambda fresh_values: evidence_for(
                CONTRACT,
                fresh_values,
                card_sources=frozenset(
                    {
                        fresh_values[2],
                        fresh_values[4],
                        fresh_values[6],
                        fresh_values[7],
                        fresh_values[8],
                        foreign_iv,
                    }
                ),
            )
        )
        assert_admission_refused(
            lambda fresh_values: evidence_for(CONTRACT, fresh_values),
            prepare=lambda fresh, fresh_values: setattr(
                fresh,
                "pointers",
                CONTRACT.replace(
                    fresh.pointers,
                    global_open_set=fresh.pointers.global_open_set
                    - frozenset({fresh_values[8]}),
                ),
            ),
        )
        assert_admission_refused(
            lambda fresh_values: evidence_for(CONTRACT, fresh_values),
            prepare=lambda fresh, fresh_values: setattr(
                fresh,
                "pointers",
                CONTRACT.replace(
                    fresh.pointers,
                    target_open_refs=fresh.pointers.target_open_refs
                    - frozenset({fresh_values[7]}),
                    target_subset=fresh.pointers.target_subset
                    - frozenset({fresh_values[7]}),
                ),
            ),
        )
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "current dirty verification parent set"
        ):
            evidence_for(CONTRACT, values, current_parents=frozenset())
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "current dirty verification parent set"
        ):
            evidence_for(
                CONTRACT,
                values,
                current_parents=frozenset({values[3], foreign_report}),
            )
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "immediate predecessor parent set"
        ):
            evidence_for(CONTRACT, values, immediate_parents=frozenset())
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "canonical OP parent"):
            evidence_for(CONTRACT, values, canonical_parents=frozenset())
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "ancestor IV"):
            evidence_for(CONTRACT, values, ancestor_cards=frozenset())
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "sole source"):
            evidence_for(CONTRACT, values, origin_sources=frozenset())
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "sole source"):
            evidence_for(
                CONTRACT,
                values,
                origin_sources=frozenset({values[8], foreign_op}),
            )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "either"):
            carried = CONTRACT.CarriedTargetIVProvenance(
                current_head=values[5],
                direct_current_iv=values[6],
                predecessor_report=values[3],
                current_head_predecessor_reports=frozenset({values[3]}),
                carried_predecessor_iv=values[4],
                canonical_op=values[7],
                canonical_op_parents=frozenset({values[6]}),
            )
            evidence_for(CONTRACT, values, carried_provenance=carried)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "exact RecarriedTargetIVProvenance"
        ):
            target_iv_replan_evidence(
                CONTRACT,
                guide=recarried_guide,
                source_reports=frozenset({values[5]}),
                card_sources={recarried_card: exact_five},
                recarried_provenance=types.SimpleNamespace(),
            )

    def test_recarried_target_iv_keeps_either_op_from_outcome(self) -> None:
        recarried_guide = "docs/impl-guides/fixed-recarried-outcome-guide.md"
        recarried_card = f"{recarried_guide}#IMPL-01"
        origin_card = ORIGIN_GUIDE_CARD

        def close_to(remaining_op_index: int) -> object:
            values = recarried_target_iv_subject(CONTRACT)
            (
                subject,
                ancestor_report,
                ancestor_iv,
                immediate_report,
                immediate_iv,
                current_report,
                current_iv,
                canonical_op,
                origin_op,
            ) = values
            exact_five = frozenset(
                {current_iv, immediate_iv, ancestor_iv, canonical_op, origin_op}
            )
            subject.accept_target_iv_guide(
                evidence=target_iv_replan_evidence(
                    CONTRACT,
                    guide=recarried_guide,
                    source_reports=frozenset({current_report}),
                    card_sources={recarried_card: exact_five},
                    recarried_provenance=CONTRACT.RecarriedTargetIVProvenance(
                        current_head=current_report,
                        direct_current_iv=current_iv,
                        immediate_predecessor_report=immediate_report,
                        current_head_parent_reports=frozenset({immediate_report}),
                        immediate_predecessor_iv=immediate_iv,
                        ancestor_report=ancestor_report,
                        immediate_predecessor_parent_reports=frozenset(
                            {ancestor_report}
                        ),
                        ancestor_iv=ancestor_iv,
                        canonical_op=canonical_op,
                        canonical_op_parents=frozenset({immediate_iv}),
                        origin_card=origin_card,
                        ancestor_iv_cards=frozenset({origin_card}),
                        origin_op=origin_op,
                        origin_card_sources=frozenset({origin_op}),
                    ),
                ),
                target_cards=frozenset({recarried_card}),
                invocation_interface_cards=frozenset(),
            )
            impl = "docs/impl-guides/fixed-recarried-impl-report-20260808-2316.md"
            verify = "docs/impl-guides/fixed-recarried-verify-report-20260808-2317.md"
            self.assertIsNone(
                subject.begin_implementation_attempt(
                    guide=recarried_guide,
                    attempted_cards=frozenset({recarried_card}),
                )
            )
            subject.accept_implementation(
                CONTRACT.ImplementationEvidence(
                    report=impl,
                    guide=recarried_guide,
                    order=1,
                    attempted_cards=frozenset({recarried_card}),
                )
            )
            subject.accept_verification(
                CONTRACT.VerificationEvidence(
                    report=verify,
                    guide=recarried_guide,
                    implementation_report=impl,
                    implementation_order=1,
                    previous_verification_report=None,
                    outcomes={recarried_card: "verified"},
                    target_open_ivs={},
                    global_checks=CHECKS,
                )
            )
            remaining = values[remaining_op_index]
            self.assertIsNone(
                subject.record_iteration(
                    CONTRACT.IterationSnapshot.derive(
                        iteration=4,
                        previous_open=subject.pointers.global_open_set,
                        current_open=frozenset({remaining}),
                        target_subset=frozenset({remaining}),
                    )
                )
            )
            with self.assertRaisesRegex(CONTRACT.TransitionViolation, "target-open"):
                subject.enter_outcome()
            self.assertIsNone(
                subject.record_iteration(
                    CONTRACT.IterationSnapshot.derive(
                        iteration=5,
                        previous_open=frozenset({remaining}),
                        current_open=frozenset(),
                        target_subset=frozenset(),
                    )
                )
            )
            subject.enter_outcome()
            return subject

        canonical_subject = close_to(7)
        origin_subject = close_to(8)
        self.assertEqual(canonical_subject.phase, CONTRACT.Phase.OUTCOME)
        self.assertEqual(origin_subject.phase, CONTRACT.Phase.OUTCOME)

    def test_recarried_target_iv_guards_have_failure_oriented_mutations(self) -> None:
        """Every fixed ancestry, target-state, and OP outcome guard can redden."""

        source = CONTRACT_PATH.read_text(encoding="utf-8")
        guide = "docs/impl-guides/recarried-mutation-guide.md"
        card = f"{guide}#IMPL-01"
        origin_card = ORIGIN_GUIDE_CARD
        foreign_report = "docs/impl-guides/foreign-verify-report-20260808-2318.md"
        foreign_op = "docs/audits/foreign-origin.md#OP-09"

        def load_mutant(label: str, guard: str) -> tuple[object, str]:
            self.assertEqual(source.count(guard), 1, f"guard is not unique: {label}")
            first_line = guard.splitlines()[0]
            indent = first_line[: len(first_line) - len(first_line.lstrip())]
            mutated_source = source.replace(guard, f"{indent}if False:", 1)
            module_name = f"recarried_target_iv_mutant_{label}"
            mutant = types.ModuleType(module_name)
            mutant.__file__ = str(CONTRACT_PATH)
            sys.modules[module_name] = mutant
            exec(compile(mutated_source, str(CONTRACT_PATH), "exec"), mutant.__dict__)
            return mutant, module_name

        def evidence_for(
            contract: object,
            values: tuple[object, str, str, str, str, str, str, str, str],
            *,
            current_parents: frozenset[str] | None = None,
            immediate_parents: frozenset[str] | None = None,
            canonical_parents: frozenset[str] | None = None,
            ancestor_cards: frozenset[str] | None = None,
            origin_sources: frozenset[str] | None = None,
            source_reports: frozenset[str] | None = None,
            card_sources: frozenset[str] | None = None,
        ) -> object:
            (
                _,
                ancestor_report,
                ancestor_iv,
                immediate_report,
                immediate_iv,
                current_report,
                current_iv,
                canonical_op,
                origin_op,
            ) = values
            exact_five = frozenset(
                {current_iv, immediate_iv, ancestor_iv, canonical_op, origin_op}
            )
            exact_source_reports = (
                frozenset({current_report, foreign_report})
                if source_reports == frozenset({"__SECOND_ROOT__"})
                else source_reports
            )
            exact_card_sources = (
                exact_five - frozenset({origin_op})
                if card_sources == frozenset({"__MISSING_ORIGIN__"})
                else card_sources
            )
            return target_iv_replan_evidence(
                contract,
                guide=guide,
                source_reports=(
                    exact_source_reports
                    if exact_source_reports is not None
                    else frozenset({current_report})
                ),
                card_sources={
                    card: (
                        exact_card_sources
                        if exact_card_sources is not None
                        else exact_five
                    )
                },
                recarried_provenance=contract.RecarriedTargetIVProvenance(
                    current_head=current_report,
                    direct_current_iv=current_iv,
                    immediate_predecessor_report=immediate_report,
                    current_head_parent_reports=(
                        current_parents
                        if current_parents is not None
                        else frozenset({immediate_report})
                    ),
                    immediate_predecessor_iv=immediate_iv,
                    ancestor_report=ancestor_report,
                    immediate_predecessor_parent_reports=(
                        immediate_parents
                        if immediate_parents is not None
                        else frozenset({ancestor_report})
                    ),
                    ancestor_iv=ancestor_iv,
                    canonical_op=canonical_op,
                    canonical_op_parents=(
                        canonical_parents
                        if canonical_parents is not None
                        else frozenset({immediate_iv})
                    ),
                    origin_card=origin_card,
                    ancestor_iv_cards=(
                        ancestor_cards
                        if ancestor_cards is not None
                        else frozenset({origin_card})
                    ),
                    origin_op=origin_op,
                    origin_card_sources=(
                        origin_sources
                        if origin_sources is not None
                        else frozenset({origin_op})
                    ),
                ),
            )

        construction_mutations = (
            (
                "current_parent",
                "        if exact_current_parents != frozenset({self.immediate_predecessor_report}):",
                {"current_parents": frozenset()},
            ),
            (
                "immediate_parent",
                "        if exact_immediate_parents != frozenset({self.ancestor_report}):",
                {"immediate_parents": frozenset({foreign_report})},
            ),
            (
                "canonical_parent",
                "        if exact_canonical_parents != frozenset({self.immediate_predecessor_iv}):",
                {"canonical_parents": frozenset()},
            ),
            (
                "ancestor_card",
                "        if exact_ancestor_cards != frozenset({self.origin_card}):",
                {"ancestor_cards": frozenset()},
            ),
            (
                "origin_source",
                "        if exact_origin_sources != frozenset({self.origin_op}):",
                {"origin_sources": frozenset({foreign_op})},
            ),
        )
        for label, guard, overrides in construction_mutations:
            with self.subTest(mutation=label):
                mutant, module_name = load_mutant(label, guard)
                try:
                    values = recarried_target_iv_subject(mutant)
                    with (
                        self.assertRaises(AssertionError),
                        self.assertRaises(mutant.EvidenceViolation),
                    ):
                        evidence_for(mutant, values, **overrides)
                finally:
                    sys.modules.pop(module_name, None)

        acceptance_mutations = (
            (
                "work_source",
                "            if recarried.immediate_predecessor_report != self.pointers.work_source:",
                {},
                lambda subject, _values: setattr(
                    subject,
                    "pointers",
                    CONTRACT.replace(subject.pointers, work_source=foreign_report),
                ),
            ),
            (
                "active_ancestry",
                "            if not carried_history <= self.target_findings:",
                {},
                lambda subject, values: setattr(
                    subject,
                    "target_findings",
                    subject.target_findings - frozenset({values[2]}),
                ),
            ),
            (
                "target_state",
                "            if typed_open_refs not in {\n"
                "                current_four_refs,\n"
                "                exact_five_refs,\n"
                "            }:",
                {},
                lambda subject, values: setattr(
                    subject,
                    "pointers",
                    CONTRACT.replace(
                        subject.pointers,
                        target_open_refs=subject.pointers.target_open_refs
                        - frozenset({values[7]}),
                        target_subset=subject.pointers.target_subset
                        - frozenset({values[7]}),
                    ),
                ),
            ),
            (
                "direct_root",
                "            if evidence.source_reports != recarried_direct_sources:",
                {"source_reports": frozenset({"__SECOND_ROOT__"})},
                lambda _subject, values: None,
            ),
            (
                "exact_card_refs",
                "            if any(card_sources[card] != exact_five_refs for card in target_cards):",
                {"card_sources": frozenset({"__MISSING_ORIGIN__"})},
                lambda _subject, _values: None,
            ),
        )
        for label, guard, overrides, prepare in acceptance_mutations:
            with self.subTest(mutation=label):
                mutant, module_name = load_mutant(label, guard)
                try:
                    values = recarried_target_iv_subject(mutant)
                    subject = values[0]
                    prepare(subject, values)
                    evidence = evidence_for(mutant, values, **overrides)
                    with (
                        self.assertRaises(AssertionError),
                        self.assertRaises(
                            (mutant.EvidenceViolation, mutant.ScopeViolation)
                        ),
                    ):
                        subject.accept_target_iv_guide(
                            evidence=evidence,
                            target_cards=frozenset({card}),
                            invocation_interface_cards=frozenset(),
                        )
                finally:
                    sys.modules.pop(module_name, None)

        origin_guard = (
            "            if not exact_five_refs <= self.pointers.global_open_set:"
        )
        global_guard = "        if not self.target_subset <= self.global_open_set:"
        self.assertEqual(source.count(origin_guard), 1)
        self.assertEqual(source.count(global_guard), 1)
        origin_source = source.replace(origin_guard, "            if False:", 1)
        origin_source = origin_source.replace(global_guard, "        if False:", 1)
        origin_name = "recarried_target_iv_mutant_origin_global"
        origin_mutant = types.ModuleType(origin_name)
        origin_mutant.__file__ = str(CONTRACT_PATH)
        sys.modules[origin_name] = origin_mutant
        try:
            exec(
                compile(origin_source, str(CONTRACT_PATH), "exec"),
                origin_mutant.__dict__,
            )
            values = recarried_target_iv_subject(origin_mutant)
            subject = values[0]
            subject.pointers = origin_mutant.replace(
                subject.pointers,
                global_open_set=subject.pointers.global_open_set
                - frozenset({values[8]}),
            )
            with (
                self.assertRaises(AssertionError),
                self.assertRaises(
                    (origin_mutant.EvidenceViolation, origin_mutant.ScopeViolation)
                ),
            ):
                subject.accept_target_iv_guide(
                    evidence=evidence_for(origin_mutant, values),
                    target_cards=frozenset({card}),
                    invocation_interface_cards=frozenset(),
                )
        finally:
            sys.modules.pop(origin_name, None)

        state_guard = "            next_target_findings = exact_five_refs"
        self.assertEqual(source.count(state_guard), 1)
        state_source = source.replace(
            state_guard,
            "            next_target_findings = carried_history",
            1,
        )
        state_name = "recarried_target_iv_mutant_target_findings"
        state_mutant = types.ModuleType(state_name)
        state_mutant.__file__ = str(CONTRACT_PATH)
        sys.modules[state_name] = state_mutant
        try:
            exec(
                compile(state_source, str(CONTRACT_PATH), "exec"),
                state_mutant.__dict__,
            )
            values = recarried_target_iv_subject(state_mutant)
            subject = values[0]
            subject.accept_target_iv_guide(
                evidence=evidence_for(state_mutant, values),
                target_cards=frozenset({card}),
                invocation_interface_cards=frozenset(),
            )
            exact_five = frozenset(
                {values[2], values[4], values[6], values[7], values[8]}
            )
            with self.assertRaises(AssertionError):
                self.assertEqual(subject.target_findings, exact_five)
        finally:
            sys.modules.pop(state_name, None)

        outcome_guard = "        current_branch_open = self.pointers.target_open_refs & self.target_findings"
        self.assertEqual(source.count(outcome_guard), 1)
        outcome_source = source.replace(
            outcome_guard,
            "        current_branch_open = frozenset()",
            1,
        )
        outcome_name = "recarried_target_iv_mutant_outcome"
        outcome_mutant = types.ModuleType(outcome_name)
        outcome_mutant.__file__ = str(CONTRACT_PATH)
        sys.modules[outcome_name] = outcome_mutant
        try:
            exec(
                compile(outcome_source, str(CONTRACT_PATH), "exec"),
                outcome_mutant.__dict__,
            )
            values = recarried_target_iv_subject(outcome_mutant)
            subject = values[0]
            subject.accept_target_iv_guide(
                evidence=evidence_for(outcome_mutant, values),
                target_cards=frozenset({card}),
                invocation_interface_cards=frozenset(),
            )
            impl = "docs/impl-guides/recarried-mutation-impl-report-20260808-2319.md"
            verify = (
                "docs/impl-guides/recarried-mutation-verify-report-20260808-2320.md"
            )
            subject.begin_implementation_attempt(
                guide=guide, attempted_cards=frozenset({card})
            )
            subject.accept_implementation(
                outcome_mutant.ImplementationEvidence(
                    report=impl,
                    guide=guide,
                    order=1,
                    attempted_cards=frozenset({card}),
                )
            )
            subject.accept_verification(
                outcome_mutant.VerificationEvidence(
                    report=verify,
                    guide=guide,
                    implementation_report=impl,
                    implementation_order=1,
                    previous_verification_report=None,
                    outcomes={card: "verified"},
                    target_open_ivs={},
                    global_checks=outcome_mutant.GlobalChecks(True, True, True),
                )
            )
            with (
                self.assertRaises(AssertionError),
                self.assertRaises(outcome_mutant.TransitionViolation),
            ):
                subject.enter_outcome()
        finally:
            sys.modules.pop(outcome_name, None)

    def test_target_iv_guide_after_five_attempts_blocks_its_first_implementation(
        self,
    ) -> None:
        subject = machine()
        previous_verify: str | None = None
        final_iv = ""
        for delivery_round in range(1, 6):
            implementation_report = (
                "docs/impl-guides/guide-impl-report-20260808-"
                f"{1320 + delivery_round}.md"
            )
            verification_report = (
                "docs/impl-guides/guide-verify-report-20260808-"
                f"{1320 + delivery_round}.md"
            )
            attempted = CARDS if delivery_round == 1 else frozenset({CARD_B})
            self.assertIsNone(
                admit_and_accept_implementation(
                    subject,
                    implementation(
                        implementation_report,
                        delivery_round,
                        attempted,
                        previous_verify,
                    ),
                )
            )
            target_ivs = {}
            if delivery_round == 5:
                final_iv = f"{verification_report}#IV-01"
                target_ivs = {final_iv: frozenset({CARD_B})}
            subject.accept_verification(
                verification(
                    report=verification_report,
                    implementation_report=implementation_report,
                    implementation_order=delivery_round,
                    previous=previous_verify,
                    outcomes=(
                        {CARD_A: "verified", CARD_B: "partial"}
                        if delivery_round == 1
                        else {
                            CARD_A: "not checked",
                            # IMPL-4 / #OP-01: the fifth round repairs CARD_B, so
                            # the replan this test measures is not the refused
                            # kind that would strand a still-dirty card.
                            CARD_B: ("verified" if delivery_round == 5 else "partial"),
                        }
                    ),
                    target_ivs=target_ivs,
                )
            )
            previous_verify = verification_report

        self.assertEqual(subject.pointers.delivery_round, 5)
        self.assertTrue(final_iv)
        self.assertIsNone(
            subject.record_iteration(
                CONTRACT.IterationSnapshot.derive(
                    iteration=1,
                    previous_open=frozenset({SOURCE_OP_01}),
                    current_open=frozenset({final_iv}),
                    target_subset=frozenset({final_iv}),
                ),
                entering_ref_accounting=(
                    CONTRACT.EnteringRefAccounting(
                        ref=final_iv,
                        subject="fifth-attempt IV replan",
                        prior_cycle_count=4,
                        current_cycle_cost=5,
                    ),
                ),
            )
        )
        iv_guide = "docs/impl-guides/fifth-attempt-iv-guide.md"
        iv_card = f"{iv_guide}#IMPL-01"
        subject.accept_target_iv_guide(
            evidence=target_iv_replan_evidence(
                CONTRACT,
                guide=iv_guide,
                source_reports=frozenset({verification_report}),
                card_sources={iv_card: frozenset({final_iv})},
            ),
            target_cards=frozenset({iv_card}),
            invocation_interface_cards=frozenset(),
        )
        handover = subject.begin_implementation_attempt(
            guide="not-a-guide",
            attempted_cards=frozenset(),
        )
        self.assertIsNotNone(handover)
        assert handover is not None
        self.assertEqual(handover.stop_reason, CONTRACT.StopReason.BOUND)
        self.assertEqual(handover.phase_at_stop, CONTRACT.Phase.IMPLEMENT)
        self.assertEqual(handover.snapshot.delivery_round, 5)
        self.assertEqual(handover.snapshot.current_guide, iv_guide)

    def test_every_global_check_is_mandatory_on_selective_verification(self) -> None:
        for field in ("full_regression", "quality_gates", "holistic_audit"):
            with self.subTest(field=field):
                subject = machine()
                first_dirty_pass(subject)
                admit_and_accept_implementation(
                    subject, implementation(IMPL_2, 2, frozenset({CARD_B}), VERIFY_1)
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

    def test_verification_rehydrates_global_checks_before_a_gate_can_run(self) -> None:
        """A subclass or post-construction mutation cannot spoof global gates."""

        subject = machine()
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))

        class ForgedChecks(CONTRACT.GlobalChecks):
            @property
            def missing(self) -> tuple[str, ...]:
                return ()

        forged = verification(
            report=VERIFY_1,
            implementation_report=IMPL_1,
            implementation_order=1,
            previous=None,
            outcomes={CARD_A: "verified", CARD_B: "verified"},
        )
        object.__setattr__(forged, "global_checks", ForgedChecks(False, False, False))
        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "exact GlobalChecks"):
            subject.accept_verification(forged)
        self.assertEqual(subject.__dict__, state_before)

        mutated = verification(
            report=VERIFY_1,
            implementation_report=IMPL_1,
            implementation_order=1,
            previous=None,
            outcomes={CARD_A: "verified", CARD_B: "verified"},
        )
        object.__setattr__(mutated.global_checks, "full_regression", False)
        handover = subject.accept_verification(mutated)
        self.assertIsNotNone(handover)
        assert handover is not None
        self.assertEqual(handover.stop_reason, CONTRACT.StopReason.GLOBAL_GATE)
        self.assertEqual(handover.failed_global_checks, ("full regression",))

    def test_target_iv_replan_rehydrates_proof_maps_and_target_cards(self) -> None:
        """IV planning copies all caller-owned proof and card inputs atomically."""

        subject, chain_head, target_iv = direct_origin_target_iv_subject(CONTRACT)
        replan_guide = "docs/impl-guides/direct-origin-boundary-replan-guide.md"
        replan_card_a = f"{replan_guide}#IMPL-01"
        replan_card_b = f"{replan_guide}#IMPL-02"
        proof = CONTRACT.DirectTargetIVOriginProvenance(
            current_head=chain_head,
            direct_current_iv=target_iv,
            origin_card=CARD_B,
            direct_current_iv_cards=frozenset({CARD_B}),
            origin_op=SOURCE_OP_01,
            origin_card_sources=frozenset({SOURCE_OP_01}),
        )
        evidence = target_iv_replan_evidence(
            CONTRACT,
            guide=replan_guide,
            source_reports=frozenset({chain_head}),
            card_sources={
                replan_card_a: frozenset({target_iv, SOURCE_OP_01}),
                replan_card_b: frozenset({target_iv, SOURCE_OP_01}),
            },
            direct_origin_provenance=proof,
        )
        object.__setattr__(
            evidence.direct_origin_provenance,
            "origin_card_sources",
            frozenset({"docs/audits/foreign.md#OP-01"}),
        )
        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "sole source"):
            subject.accept_target_iv_guide(
                evidence=evidence,
                target_cards=frozenset({replan_card_a, replan_card_b}),
                invocation_interface_cards=frozenset(),
            )
        self.assertEqual(subject.__dict__, state_before)

        valid_proof = CONTRACT.DirectTargetIVOriginProvenance(
            current_head=chain_head,
            direct_current_iv=target_iv,
            origin_card=CARD_B,
            direct_current_iv_cards=frozenset({CARD_B}),
            origin_op=SOURCE_OP_01,
            origin_card_sources=frozenset({SOURCE_OP_01}),
        )
        valid_evidence = target_iv_replan_evidence(
            CONTRACT,
            guide=replan_guide,
            source_reports=frozenset({chain_head}),
            card_sources={
                replan_card_a: frozenset({target_iv, SOURCE_OP_01}),
                replan_card_b: frozenset({target_iv, SOURCE_OP_01}),
            },
            direct_origin_provenance=valid_proof,
        )
        mutable_cards = {replan_card_a, replan_card_b}
        subject.accept_target_iv_guide(
            evidence=valid_evidence,
            target_cards=mutable_cards,
            invocation_interface_cards=set(),
        )
        mutable_cards.remove(replan_card_b)
        self.assertEqual(
            subject.target_cards, frozenset({replan_card_a, replan_card_b})
        )
        with self.assertRaisesRegex(CONTRACT.ScopeViolation, "repair selection"):
            subject.begin_implementation_attempt(
                guide=replan_guide,
                attempted_cards=frozenset({replan_card_a}),
            )

    def test_ledger_retains_existing_target_refs_and_machine_copies_initial_sets(
        self,
    ) -> None:
        """A caller cannot erase a target via either input alias or O(n)."""

        mutable_cards = set(CARDS)
        mutable_findings = {SOURCE_OP_01}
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
                global_open_set=frozenset({SOURCE_OP_01}),
                target_subset=frozenset({SOURCE_OP_01}),
            ),
            target_cards=mutable_cards,
            target_findings=mutable_findings,
            terminal_context=terminal_package_context(CONTRACT),
        )
        mutable_cards.remove(CARD_B)
        mutable_findings.clear()
        self.assertEqual(subject.target_cards, CARDS)
        self.assertEqual(subject.target_findings, frozenset({SOURCE_OP_01}))
        with self.assertRaisesRegex(CONTRACT.ScopeViolation, "repair selection"):
            subject.begin_implementation_attempt(
                guide=GUIDE,
                attempted_cards=frozenset({CARD_A}),
            )

        dropped = CONTRACT.IterationSnapshot.derive(
            iteration=1,
            previous_open=subject.pointers.global_open_set,
            current_open=frozenset({SOURCE_OP_01}),
            target_subset=frozenset(),
        )
        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(CONTRACT.ScopeViolation, "retain every"):
            subject.record_iteration(dropped)
        self.assertEqual(subject.__dict__, state_before)
        subject.record_iteration(
            CONTRACT.IterationSnapshot.derive(
                iteration=1,
                previous_open=subject.pointers.global_open_set,
                current_open=frozenset({SOURCE_OP_01}),
                target_subset=frozenset({SOURCE_OP_01}),
            )
        )

    def test_scope_changed_card_is_measured_while_unselected_cards_abstain(
        self,
    ) -> None:
        subject = machine()
        first_dirty_pass(subject)
        admit_and_accept_implementation(
            subject,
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
    def test_explicit_holistic_iv_is_target_open_without_claiming_any_card(
        self,
    ) -> None:
        ref = f"{VERIFY_1}#IV-01"
        result = CONTRACT.classify_open_lineage(
            open_refs=frozenset({ref}),
            target_sources=frozenset(),
            card_sources={},
            iv_cards={ref: frozenset()},
            holistic_ivs=frozenset({ref}),
        )
        self.assertEqual(result.target_open, frozenset({ref}))
        self.assertFalse(result.target_cards)
        self.assertFalse(result.legacy_open)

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
        digest = hashlib.sha256(
            "\n".join(sorted((SOURCE_OP_01, entered))).encode("utf-8")
        ).hexdigest()
        self.assertEqual(
            snapshot.render(),
            f"O(2)=sha256:{digest}|2; "
            "left(2)={docs/audits/source.md#OP-00}; "
            "entered(2)={docs/impl-guides/verify-report-20260808-1200.md#IV-01}; "
            "target={docs/audits/source.md#OP-01, "
            "docs/impl-guides/verify-report-20260808-1200.md#IV-01}",
        )
        # The bounded stand-in replaces the enumeration; the two deltas stay literal.
        self.assertNotIn(f"O(2)={{{SOURCE_OP_01}", snapshot.render())

    def test_open_set_digest_is_canonical_and_never_caller_supplied(self) -> None:
        refs = (
            SOURCE_OP_01,
            "docs/audits/source.md#OP-02",
            "docs/impl-guides/verify-report-20260808-1200.md#IV-01",
        )
        expected = hashlib.sha256("\n".join(sorted(refs)).encode("utf-8")).hexdigest()
        forward = CONTRACT.IterationSnapshot.derive(
            iteration=0,
            previous_open=None,
            current_open=frozenset(refs),
            target_subset=frozenset(),
        )
        backward = CONTRACT.IterationSnapshot.derive(
            iteration=0,
            previous_open=None,
            current_open=frozenset(reversed(refs)),
            target_subset=frozenset(),
        )
        self.assertEqual(forward.open_set_digest, expected)
        self.assertEqual(backward.open_set_digest, expected)
        # Cardinality alone never satisfies the reconstruction: a same-size set
        # with one ref swapped carries a different digest.
        same_size = CONTRACT.IterationSnapshot.derive(
            iteration=0,
            previous_open=None,
            current_open=frozenset((*refs[:2], "docs/audits/source.md#OP-03")),
            target_subset=frozenset(),
        )
        self.assertEqual(len(same_size.open_set), len(forward.open_set))
        self.assertNotEqual(same_size.open_set_digest, forward.open_set_digest)
        with self.assertRaises(TypeError):
            CONTRACT.IterationSnapshot.derive(
                iteration=0,
                previous_open=None,
                current_open=frozenset(refs),
                target_subset=frozenset(),
                open_set_digest="0" * 64,
            )

    def test_ledger_rejects_a_hand_edited_open_set_digest(self) -> None:
        subject = machine()
        entered = f"{VERIFY_1}#IV-01"
        current = frozenset({SOURCE_OP_01, entered})
        snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=1,
            previous_open=subject.pointers.global_open_set,
            current_open=current,
            target_subset=current,
        )
        # The digest of a set carrying one extra ref: the printed deltas stay
        # correct, so only the reconstruction check can catch this.
        object.__setattr__(
            snapshot,
            "open_set_digest",
            hashlib.sha256(
                "\n".join(sorted({*current, "docs/audits/source.md#OP-09"})).encode(
                    "utf-8"
                )
            ).hexdigest(),
        )
        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, r"digest must equal the digest of"
        ):
            subject.record_iteration(
                snapshot,
                entering_ref_accounting=entering_accounting(entered),
            )
        self.assertEqual(subject.__dict__, state_before)

        corrected = CONTRACT.IterationSnapshot.derive(
            iteration=1,
            previous_open=subject.pointers.global_open_set,
            current_open=current,
            target_subset=current,
        )
        self.assertIsNone(
            subject.record_iteration(
                corrected,
                entering_ref_accounting=entering_accounting(entered),
            )
        )
        # record_iteration still stores the whole set forward as the next O(n-1).
        self.assertEqual(subject.pointers.global_open_set, current)

    def test_a_correct_digest_never_rescues_a_wrong_delta(self) -> None:
        """The two ledger checks are independent, not one subsuming the other."""

        subject = machine()
        entered = f"{VERIFY_1}#IV-01"
        current = frozenset({SOURCE_OP_01, entered})
        forged = CONTRACT.IterationSnapshot.derive(
            iteration=1,
            previous_open=frozenset(),
            current_open=current,
            target_subset=current,
        )
        self.assertEqual(
            forged.open_set_digest,
            hashlib.sha256("\n".join(sorted(current)).encode("utf-8")).hexdigest(),
        )
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "derive from stored O.n-1."
        ):
            subject.record_iteration(
                forged,
                entering_ref_accounting=entering_accounting(SOURCE_OP_01, entered),
            )

    def test_the_digest_is_compared_against_a_reconstruction_not_the_open_set(
        self,
    ) -> None:
        """`IV-31`: replacing the reconstruction with `open_set` must redden.

        Downstream of the delta check the two are equal by algebra — once
        `left` and `entered` are known to derive from O(n-1),
        `(O(n-1) - left) | entered` *is* `open_set` — so the comparison was a
        tautology no snapshot could distinguish, and the sibling test above
        never reached it because the delta check raised first. The digest
        comparison now runs ahead of the delta check, and this snapshot is what
        separates the two expressions: its printed deltas do not reconstruct its
        own open set, so the reconstruction digests `{IV-01}` while the snapshot
        carries the digest of `{OP-01, IV-01}`. The assertion is on the digest
        message specifically — with the reconstruction replaced by `open_set`
        the digest check passes and the delta check raises its own, different
        message instead.
        """

        subject = machine()
        entered = f"{VERIFY_1}#IV-01"
        current = frozenset({SOURCE_OP_01, entered})
        snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=1,
            previous_open=subject.pointers.global_open_set,
            current_open=current,
            target_subset=current,
        )
        # Self-consistent as a printed row — a departed ref and an entering one —
        # while `(O(n-1) - left) | entered` is `{IV-01}`, not `current`.
        object.__setattr__(snapshot, "left", frozenset({SOURCE_OP_01}))
        object.__setattr__(snapshot, "entered", frozenset({entered}))
        self.assertEqual(
            snapshot.open_set_digest,
            hashlib.sha256("\n".join(sorted(current)).encode("utf-8")).hexdigest(),
        )
        self.assertNotEqual(
            (subject.pointers.global_open_set - snapshot.left) | snapshot.entered,
            snapshot.open_set,
        )

        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, r"digest must equal the digest of"
        ):
            subject.record_iteration(
                snapshot,
                entering_ref_accounting=entering_accounting(entered),
            )
        self.assertEqual(subject.__dict__, state_before)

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


class ScopedCarriedAdmissionReadingTests(unittest.TestCase):
    def test_scoped_carried_admission_reading_reports_complete_returned_mapping(
        self,
    ) -> None:
        self.assertEqual(
            scoped_carried_admission_reading(),
            {
                "admitted": True,
                "card_sources": {
                    "docs/impl-guides/carried-current-iv-guide.md#IMPL-01": [
                        "docs/audits/carried-canonical-op.md#OP-01",
                        "docs/impl-guides/carried-current-verify-report-20260808-2313.md#IV-01",
                        "docs/impl-guides/carried-predecessor-verify-report-20260808-2311.md#IV-01",
                    ]
                },
                "complete_provenance": True,
                "finding_refs": [
                    "docs/impl-guides/carried-current-verify-report-20260808-2313.md#IV-01"
                ],
                "observation": "admission-complete",
            },
        )

    def test_scoped_carried_admission_reading_normalizes_only_final_scope_refusal(
        self,
    ) -> None:
        with patch.object(
            CONTRACT.DeliveryPhaseMachine,
            "begin_scoped_outcome",
            side_effect=CONTRACT.ScopeViolation("recognized final refusal"),
        ):
            self.assertEqual(
                scoped_carried_admission_reading(),
                {
                    "admitted": False,
                    "complete_provenance": None,
                    "observation": "refusal",
                    "refusal": "recognized final refusal",
                    "violation": "ScopeViolation",
                },
            )

        with (
            patch.object(
                CONTRACT.DeliveryPhaseMachine,
                "begin_scoped_outcome",
                side_effect=RuntimeError("unrelated final failure"),
            ),
            self.assertRaisesRegex(RuntimeError, "unrelated final failure"),
        ):
            scoped_carried_admission_reading()

        with (
            patch.object(
                CONTRACT.DeliveryPhaseMachine,
                "accept_target_iv_guide",
                side_effect=CONTRACT.ScopeViolation("setup scope violation"),
            ),
            self.assertRaisesRegex(CONTRACT.ScopeViolation, "setup scope violation"),
        ):
            scoped_carried_admission_reading()


class ScopedOutcomeTests(unittest.TestCase):
    CARD_C = f"{GUIDE}#IMPL-03"
    REF_2 = f"{SOURCE}#OP-02"
    REF_3 = f"{SOURCE}#OP-03"
    REPORT = "docs/audits/scoped-outcome.md"
    COMMIT = "a" * 40

    def make_subject(
        self, *, outcome: str = "partial", verify: bool = True, round_bound: int = 5
    ) -> object:
        refs = frozenset({SOURCE_OP_01, self.REF_2, self.REF_3, SECOND_SOURCE_OP_01})
        subject = CONTRACT.DeliveryPhaseMachine(
            pointers=CONTRACT.PhasePointers(
                entry_projection=ENTRY_PROJECTION,
                root_sources=(SOURCE, SECOND_SOURCE),
                work_source=ENTRY_PROJECTION,
                effect_source=None,
                closure_guide=GUIDE,
                current_guide=GUIDE,
                outcome_pending=(SOURCE, SECOND_SOURCE),
                target_open_refs=refs,
                global_open_set=refs,
                target_subset=refs,
                round_bound=round_bound,
            ),
            target_cards=CARDS | {self.CARD_C},
            target_findings=refs,
            terminal_context=terminal_package_context(CONTRACT),
        )
        if verify:
            admit_and_accept_implementation(
                subject, implementation(IMPL_1, 1, subject.target_cards)
            )
            subject.accept_verification(
                verification(
                    report=VERIFY_1,
                    implementation_report=IMPL_1,
                    implementation_order=1,
                    previous=None,
                    outcomes={
                        CARD_A: "verified",
                        CARD_B: outcome,
                        self.CARD_C: "verified",
                    },
                )
            )
        return subject

    def mapping(self) -> dict[str, frozenset[str]]:
        return {
            CARD_A: frozenset({SOURCE_OP_01, self.REF_2}),
            CARD_B: frozenset({self.REF_3}),
            self.CARD_C: frozenset({SECOND_SOURCE_OP_01}),
        }

    def begin(self, subject: object, **overrides: object) -> object:
        args = {
            "source_report": SOURCE,
            "verification_report": VERIFY_1,
            "measurement_commit": self.COMMIT,
            "outcome_report": self.REPORT,
            "finding_refs": frozenset({SOURCE_OP_01, self.REF_2}),
            "card_sources": self.mapping(),
        }
        args.update(overrides)
        return subject.begin_scoped_outcome(**args)

    def finish(self, subject: object, admitted: object, **overrides: object) -> object:
        args = {
            "admission": admitted,
            "measured_refs": admitted.finding_refs,
            "achieved_refs": admitted.finding_refs,
        }
        args.update(overrides)
        return subject.finish_scoped_outcome(**args)

    def repair(self, subject: object) -> None:
        if subject.pointers.pending_implementation_attempt is None:
            subject.begin_implementation_attempt(
                guide=GUIDE, attempted_cards=frozenset({CARD_B})
            )
        subject.accept_implementation(
            implementation(IMPL_2, 2, frozenset({CARD_B}), VERIFY_1)
        )
        subject.accept_verification(
            verification(
                report=VERIFY_2,
                implementation_report=IMPL_2,
                implementation_order=2,
                previous=VERIFY_1,
                outcomes={
                    CARD_A: "not checked",
                    CARD_B: "verified",
                    self.CARD_C: "not checked",
                },
            )
        )

    def changes(
        self,
        *,
        report: str | None = None,
        changed: frozenset[str] = frozenset(),
        verification_report: str = VERIFY_2,
    ) -> object:
        return CONTRACT.ScopedScopeChange(
            outcome_report=self.REPORT if report is None else report,
            measurement_commit=self.COMMIT,
            closing_verification_report=verification_report,
            changed_declared_scope=changed,
        )

    def assert_atomic(self, subject: object, action: object, message: str) -> None:
        before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(CONTRACT.ContractViolation, message):
            action()
        self.assertEqual(subject.__dict__, before)

    def carried_scope(self, *, dirty: bool = False) -> tuple[object, dict, object]:
        subject, prior_report, prior_iv, current_report, current_iv = (
            carried_target_iv_subject(CONTRACT)
        )
        guide = "docs/impl-guides/carried-current-iv-guide.md"
        card, interface, covering = (f"{guide}#IMPL-{n:02}" for n in (1, 2, 3))
        canonical = "docs/audits/carried-canonical-op.md#OP-01"
        refs = frozenset({current_iv, prior_iv, canonical})
        sources = {card: refs, interface: frozenset({current_iv})}
        targets = frozenset({card, covering} if dirty else {card})
        if dirty:
            sources[covering] = refs
        evidence = CONTRACT.TargetIVReplanEvidence(
            guide=guide,
            source_reports=frozenset({current_report}),
            card_sources=sources,
            carried_provenance=CONTRACT.CarriedTargetIVProvenance(
                current_head=current_report,
                direct_current_iv=current_iv,
                predecessor_report=prior_report,
                current_head_predecessor_reports=frozenset({prior_report}),
                carried_predecessor_iv=prior_iv,
                canonical_op=canonical,
                canonical_op_parents=frozenset({current_iv}),
            ),
        )
        subject.accept_target_iv_guide(
            evidence=evidence,
            target_cards=targets,
            invocation_interface_cards=frozenset({interface}),
        )
        impl = "docs/impl-guides/carried-current-iv-impl-report-3.md"
        report = "docs/impl-guides/carried-current-iv-verify-report-3.md"
        admit_and_accept_implementation(
            subject, implementation(impl, 1, targets, guide=guide)
        )
        subject.accept_verification(
            verification(
                report=report,
                implementation_report=impl,
                implementation_order=1,
                previous=None,
                guide=guide,
                outcomes={
                    c: "partial" if c == covering else "verified" for c in targets
                },
            )
        )
        return (
            subject,
            {
                "source_report": current_report,
                "verification_report": report,
                "measurement_commit": self.COMMIT,
                "outcome_report": self.REPORT,
                "finding_refs": frozenset({current_iv}),
                "card_sources": {c: sources[c] for c in targets},
            },
            evidence,
        )

    def test_scoped_preserves_carried_iv_provenance(self) -> None:
        subject, args, evidence = self.carried_scope()
        expected_sources = tuple(sorted(args["card_sources"].items()))
        object.__setattr__(evidence, "card_sources", {})
        subject = copy.deepcopy(subject)
        admission = subject.begin_scoped_outcome(**args)
        self.assertEqual(admission.card_sources, expected_sources)
        self.assertEqual(len(admission.card_sources[0][1]), 3)
        self.assertEqual(admission.finding_refs, args["finding_refs"])
        self.assertEqual({c for c, _ in admission.card_sources}, subject.target_cards)
        result = self.finish(subject, admission)
        self.assertEqual(result.measured_refs, args["finding_refs"])
        self.assertEqual(result.achieved_refs, args["finding_refs"])

    def test_scoped_carried_provenance_refusals_are_atomic(self) -> None:
        subject, args, evidence = self.carried_scope()
        card = next(iter(args["card_sources"]))
        refs = args["card_sources"][card]
        canonical = evidence.carried_provenance.canonical_op
        foreign = "docs/audits/foreign.md#OP-01"
        for changed in (
            refs - {canonical},
            refs | {foreign},
            refs - {canonical} | {foreign},
        ):
            with self.subTest(sources=changed):
                self.assert_atomic(
                    subject,
                    lambda changed=changed: subject.begin_scoped_outcome(
                        **(args | {"card_sources": {card: changed}})
                    ),
                    "provenance contradicts",
                )
        self.assert_atomic(
            subject,
            lambda: subject.begin_scoped_outcome(
                **(
                    args
                    | {
                        "source_report": canonical.split("#")[0],
                        "finding_refs": frozenset({canonical}),
                    }
                )
            ),
            "current target findings",
        )
        self.assert_atomic(
            subject,
            lambda: subject.begin_scoped_outcome(
                **(args | {"card_sources": evidence.card_sources})
            ),
            "every target card",
        )
        dirty, dirty_args, _ = self.carried_scope(dirty=True)
        self.assert_atomic(
            dirty,
            lambda: dirty.begin_scoped_outcome(**dirty_args),
            "IMPL-03: partial",
        )

    def test_scoped_mapping_authority_precedes_first_measurement(self) -> None:
        initial = self.make_subject()
        extra = self.mapping()
        extra[CARD_A] |= {"docs/audits/foreign.md#OP-01"}
        self.assert_atomic(
            initial,
            lambda: self.begin(initial, card_sources=extra),
            "exactly the current target findings",
        )
        ivs = (f"{VERIFY_1}#IV-01", f"{VERIFY_1}#IV-02")
        subject = dirty_target_iv_subject(
            CONTRACT,
            chain_head=VERIFY_1,
            target_ivs={ivs[0]: frozenset({CARD_A}), ivs[1]: frozenset({CARD_B})},
        )
        guide = "docs/impl-guides/direct-scoped-guide.md"
        cards = (f"{guide}#IMPL-01", f"{guide}#IMPL-02")
        mapping = {card: frozenset({ref}) for card, ref in zip(cards, ivs, strict=True)}
        subject.accept_target_iv_guide(
            evidence=CONTRACT.TargetIVReplanEvidence(
                guide=guide,
                source_reports=frozenset({VERIFY_1}),
                card_sources=mapping,
            ),
            target_cards=frozenset(cards),
            invocation_interface_cards=frozenset(),
        )
        admit_and_accept_implementation(
            subject, implementation(IMPL_2, 1, frozenset(cards), guide=guide)
        )
        subject.accept_verification(
            verification(
                report=VERIFY_2,
                implementation_report=IMPL_2,
                implementation_order=1,
                previous=None,
                guide=guide,
                outcomes=dict.fromkeys(cards, "verified"),
            )
        )
        args = {
            "source_report": VERIFY_1,
            "verification_report": VERIFY_2,
            "finding_refs": frozenset({ivs[0]}),
            "card_sources": mapping,
        }
        swapped = {cards[0]: mapping[cards[1]], cards[1]: mapping[cards[0]]}
        self.assert_atomic(
            subject,
            lambda: self.begin(subject, **(args | {"card_sources": swapped})),
            "provenance contradicts",
        )
        admission = self.begin(subject, **args)
        self.assertEqual(admission.card_sources, tuple(sorted(mapping.items())))

    def test_closing_scope_is_derived_from_committed_git_paths(self) -> None:
        child = "src/feature/only.py"
        sibling = "src/feature-extra/keep.py"
        renamed = "elsewhere/moved.py"
        cases = {
            "directory": {child},
            "exact": {"exact.py"},
            "new": {"new.py"},
            "rename": {child, renamed},
            "delete": {child},
            "unrelated": {"src/feature-other/change.py"},
        }
        for case, expected_paths in cases.items():
            with self.subTest(case=case), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                git(root, "init", "-q")
                git(root, "config", "user.email", "test@example.invalid")
                git(root, "config", "user.name", "fixture")
                guide = root / GUIDE
                guide.parent.mkdir(parents=True)
                guide.write_text(
                    "### IMPL-01: Changed achievement\n#### Scope\n"
                    "- Files: `exact.py`, `src/feature/`\n- New files: `new.py`\n\n"
                    "### IMPL-02: Dirty repair\n#### Scope\n- Files: `repair.py`\n\n"
                    "### IMPL-03: Untouched achievement\n#### Scope\n"
                    "- Files: `src/feature-extra/`\n"
                )
                for path in (child, sibling, "exact.py", "repair.py"):
                    file = root / path
                    file.parent.mkdir(parents=True, exist_ok=True)
                    file.write_text(f"original {path}\n")
                git(root, "add", ".")
                git(root, "commit", "-qm", "scoped measurement")
                measured = git(root, "rev-parse", "HEAD").decode().strip()
                self.assertRegex(measured, r"^[0-9a-f]{40}$")
                subject = self.make_subject()
                mapping = self.mapping() | {
                    CARD_A: frozenset({SOURCE_OP_01}),
                    self.CARD_C: frozenset({self.REF_2, SECOND_SOURCE_OP_01}),
                }
                admitted = self.begin(
                    subject, measurement_commit=measured, card_sources=mapping
                )
                self.finish(subject, admitted)
                self.assertEqual(admitted.measurement_commit, measured)
                if case == "rename":
                    (root / renamed).parent.mkdir()
                    (root / child).rename(root / renamed)
                elif case == "delete":
                    (root / child).unlink()
                    (root / child).parent.rmdir()
                else:
                    for path in expected_paths:
                        file = root / path
                        file.parent.mkdir(parents=True, exist_ok=True)
                        file.write_text("repair\n")
                git(root, "add", ".")
                git(root, "commit", "-qm", "repair")
                repair_commit = git(root, "rev-parse", "HEAD").decode().strip()
                self.assertNotEqual(repair_commit, measured)
                self.assertEqual(git(root, "status", "--porcelain"), b"")
                paths = git_changed_paths(root, measured)
                self.assertEqual(paths, expected_paths)
                self.assertNotIn(sibling, paths)
                sections = card_sections(
                    git(root, "show", f"{measured}:{GUIDE}").decode()
                )
                changed = frozenset(
                    card
                    for card in subject.target_cards
                    if set(paths)
                    - set(
                        outside_ownership(
                            card_scope_paths(
                                sections[normalise_card(card.split("#")[1])]
                            ),
                            sorted(paths),
                        )
                    )
                )
                expected_cards = (
                    frozenset() if case == "unrelated" else frozenset({CARD_A})
                )
                self.assertEqual(changed, expected_cards)
                selected = CONTRACT.select_repair_cards(
                    target_cards=subject.target_cards,
                    latest_measured_outcomes=dict(admitted.verification_rows),
                    changed_declared_scope=changed,
                )
                self.assertEqual(selected, expected_cards | {CARD_B})
                self.repair(subject)
                record_target_closed(subject)
                subject.enter_outcome()
                subject.begin_next_outcome(
                    VERIFY_2,
                    scope_changes=(
                        CONTRACT.ScopedScopeChange(
                            outcome_report=self.REPORT,
                            measurement_commit=measured,
                            closing_verification_report=VERIFY_2,
                            changed_declared_scope=changed,
                        ),
                    ),
                )
                scope = subject.current_closing_scope
                reused = {row.finding_ref for row in scope.reused}
                self.assertEqual(
                    reused,
                    {self.REF_2} if expected_cards else {SOURCE_OP_01, self.REF_2},
                )
                self.assertEqual(
                    scope.fresh_refs, {SOURCE_OP_01, self.REF_2, self.REF_3} - reused
                )
                self.assertEqual(
                    {row.measurement_commit for row in scope.reused}, {measured}
                )

    def test_scoped_verified_subset_is_exact(self) -> None:
        subject = self.make_subject()
        before = subject.pointers
        admission = self.begin(subject)
        self.assertIs(type(admission), CONTRACT.ScopedOutcomeAdmission)
        self.assertEqual(admission.finding_refs, frozenset({SOURCE_OP_01, self.REF_2}))
        self.assertEqual(
            dict(admission.verification_rows)[CARD_B], CONTRACT.CardOutcome.PARTIAL
        )
        self.assertEqual(admission.card_sources, tuple(sorted(self.mapping().items())))
        self.assertEqual(
            admission.command,
            f"/outcome-review {SOURCE} {VERIFY_1} --scoped {SOURCE_OP_01},{self.REF_2}",
        )
        for value in (
            "outcome_mode: scoped",
            SOURCE,
            VERIFY_1,
            self.COMMIT,
            self.REPORT,
            CARD_A,
        ):
            self.assertIn(value, admission.render())
        self.assertEqual(subject.pointers, before)
        result = self.finish(subject, admission)
        self.assertEqual(result.measured_refs, admission.finding_refs)
        self.assertEqual(result.achieved_refs, admission.finding_refs)
        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertEqual(subject.pointers.target_open_refs, before.target_open_refs)
        self.assertEqual(subject.pointers.outcome_pending, (SOURCE, SECOND_SOURCE))
        self.assertEqual(subject.pending_scoped_outcomes, ())
        self.assertIn(self.REPORT, subject.terminal_report_inventory)

    def test_scoped_dirty_cards_are_refused_with_outcome(self) -> None:
        for outcome in ("partial", "failed", "blocked"):
            with self.subTest(outcome=outcome):
                subject = self.make_subject(outcome=outcome)
                self.assert_atomic(
                    subject,
                    lambda subject=subject: self.begin(
                        subject, finding_refs=frozenset({self.REF_3})
                    ),
                    f"{CARD_B}: {outcome}",
                )
                shared = self.mapping()
                shared[CARD_B] |= {SOURCE_OP_01}
                self.assert_atomic(
                    subject,
                    lambda subject=subject, shared=shared: self.begin(
                        subject, card_sources=shared
                    ),
                    f"{CARD_B}: {outcome}",
                )

    def test_scoped_outcome_and_repair_coexist(self) -> None:
        for repair_first in (False, True):
            with self.subTest(repair_first=repair_first):
                subject = self.make_subject()
                if repair_first:
                    subject.begin_implementation_attempt(
                        guide=GUIDE, attempted_cards=frozenset({CARD_B})
                    )
                admission = self.begin(subject)
                if not repair_first:
                    subject.begin_implementation_attempt(
                        guide=GUIDE, attempted_cards=frozenset({CARD_B})
                    )
                pending = subject.pointers.pending_implementation_attempt
                effect = f"{self.REPORT}#EFF-01"
                self.finish(
                    subject,
                    admission,
                    achieved_refs=frozenset(),
                    emitted_effect_refs=(effect,),
                    entering_ref_accounting=entering_accounting(effect),
                )
                self.assertEqual(
                    subject.pointers.pending_implementation_attempt, pending
                )
                self.assertEqual(subject.pointers.delivery_round, 2)
                self.assertEqual(subject.pointers.current_guide, GUIDE)
                self.assertEqual(
                    subject.pointers.outcome_pending, (SOURCE, SECOND_SOURCE)
                )
                self.assertEqual(
                    subject.outcomes.effect_pending,
                    [],
                )
                self.assertIn(effect, subject.pointers.global_entered)
                self.assertIn(effect, subject.pointers.global_open_set)
                self.assertNotIn(effect, subject.pointers.target_open_refs)
                self.assertNotIn(effect, subject.terminal_target_lineage)
                self.assertEqual(
                    subject.scoped_outcomes[0].admission.source_report, SOURCE
                )
                self.repair(subject)
                self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_CLEAN)
                self.assertNotIn(effect, subject.pointers.target_open_refs)
                self.assert_atomic(subject, subject.declare_success, "success requires")

    def test_closing_remeasures_only_changed_scoped_achievements(self) -> None:
        for changed in (frozenset(), frozenset({CARD_A}), frozenset({CARD_B})):
            with self.subTest(changed=changed):
                subject = self.make_subject()
                self.finish(subject, self.begin(subject))
                second_report = "docs/audits/scoped-second.md"
                self.finish(
                    subject,
                    self.begin(
                        subject,
                        source_report=SECOND_SOURCE,
                        outcome_report=second_report,
                        finding_refs=frozenset({SECOND_SOURCE_OP_01}),
                    ),
                )
                self.repair(subject)
                record_target_closed(subject)
                subject.enter_outcome()
                subject.begin_next_outcome(
                    VERIFY_2, scope_changes=(self.changes(changed=changed),)
                )
                scope = subject.current_closing_scope
                reused = frozenset(row.finding_ref for row in scope.reused)
                expected_reused = (
                    frozenset()
                    if CARD_A in changed
                    else frozenset({SOURCE_OP_01, self.REF_2})
                )
                self.assertEqual(reused, expected_reused)
                self.assertEqual(
                    scope.fresh_refs,
                    frozenset({SOURCE_OP_01, self.REF_2, self.REF_3}) - expected_reused,
                )
                self.assertEqual(
                    scope.finding_refs,
                    frozenset({SOURCE_OP_01, self.REF_2, self.REF_3}),
                )
                for row in scope.reused:
                    self.assertEqual(
                        (
                            row.cards,
                            row.outcome_report,
                            row.verification_report,
                            row.measurement_commit,
                        ),
                        (frozenset({CARD_A}), self.REPORT, VERIFY_1, self.COMMIT),
                    )
                subject.finish_outcome(
                    outcome_report="docs/audits/closing-first.md",
                    emitted_effect_refs=(),
                    measured_refs=scope.fresh_refs,
                )
                subject.begin_next_outcome(
                    VERIFY_2,
                    scope_changes=(
                        self.changes(report=second_report, changed=changed),
                    ),
                )
                self.assertEqual(subject.current_closing_scope.fresh_refs, frozenset())
                self.assertEqual(
                    subject.current_closing_scope.reused[0].finding_ref,
                    SECOND_SOURCE_OP_01,
                )
                subject.finish_outcome(
                    outcome_report="docs/audits/closing-second.md",
                    emitted_effect_refs=(),
                    measured_refs=frozenset(),
                )
                subject.declare_success()
                self.assertEqual(subject.phase, CONTRACT.Phase.SUCCESS)

    def test_closing_requires_clean_and_covers_all_roots(self) -> None:
        subject = self.make_subject()
        self.finish(subject, self.begin(subject))
        self.assert_atomic(subject, subject.enter_outcome, "cumulative clean")
        self.repair(subject)
        self.assert_atomic(subject, subject.enter_outcome, "empty target-open")
        record_target_closed(subject)
        subject.enter_outcome()
        subject.begin_next_outcome(VERIFY_2, scope_changes=(self.changes(),))
        self.assert_atomic(
            subject,
            lambda: subject.finish_outcome(
                outcome_report="docs/audits/closing-first.md",
                emitted_effect_refs=(),
                measured_refs=frozenset(),
            ),
            "exactly the fresh",
        )
        subject.finish_outcome(
            outcome_report="docs/audits/closing-first.md",
            emitted_effect_refs=(),
            measured_refs=frozenset({self.REF_3}),
        )
        self.assert_atomic(subject, subject.declare_success, "completed outcomes")
        self.assertEqual(subject.begin_next_outcome(VERIFY_2), SECOND_SOURCE)
        self.assertEqual(
            subject.current_closing_scope.fresh_refs, frozenset({SECOND_SOURCE_OP_01})
        )
        subject.finish_outcome(
            outcome_report="docs/audits/closing-second.md",
            emitted_effect_refs=(),
            measured_refs=frozenset({SECOND_SOURCE_OP_01}),
        )
        subject.declare_success()
        self.assertEqual(subject.phase, CONTRACT.Phase.SUCCESS)

    def test_scoped_absent_stale_foreign_empty_and_incomplete_mapping_are_atomic(
        self,
    ) -> None:
        unverified = self.make_subject(verify=False)
        self.assert_atomic(
            unverified, lambda: self.begin(unverified), "current accepted verification"
        )
        subject = self.make_subject()
        cases = (
            ({"verification_report": VERIFY_2}, "current accepted verification"),
            ({"verification_report": ""}, "exact Markdown"),
            ({"source_report": SECOND_SOURCE}, "exact source report"),
            ({"finding_refs": frozenset()}, "must not be empty"),
            ({"finding_refs": frozenset({f"{SOURCE}#OP-99"})}, "no mapped cards"),
            (
                {"card_sources": {CARD_A: frozenset({SOURCE_OP_01})}},
                "every target card.*IMPL-02",
            ),
            (
                {
                    "card_sources": dict.fromkeys(
                        subject.target_cards, frozenset({SOURCE_OP_01})
                    )
                },
                "exactly.*target findings",
            ),
            ({"measurement_commit": "HEAD"}, "exact Git commit"),
            ({"outcome_report": VERIFY_1}, "fresh.*collide"),
        )
        for overrides, message in cases:
            with self.subTest(overrides=overrides):
                self.assert_atomic(
                    subject,
                    lambda overrides=overrides: self.begin(subject, **overrides),
                    message,
                )

    def test_new_scoped_begin_cannot_use_historical_union_or_stale_report(self) -> None:
        subject = self.make_subject()
        self.repair(subject)
        self.assertEqual(
            subject.cumulative_outcomes[CARD_A], CONTRACT.CardOutcome.VERIFIED
        )
        self.assert_atomic(
            subject, lambda: self.begin(subject), "current accepted verification"
        )
        self.assert_atomic(
            subject,
            lambda: self.begin(subject, verification_report=VERIFY_2),
            f"{CARD_A}: not checked",
        )
        admission = self.begin(
            subject, verification_report=VERIFY_2, finding_refs=frozenset({self.REF_3})
        )
        self.assertEqual(admission.verification_report, VERIFY_2)

    def test_late_scoped_finish_uses_frozen_admission_and_joins_before_closing(
        self,
    ) -> None:
        subject = self.make_subject()
        admission = self.begin(subject)
        self.repair(subject)
        record_target_closed(subject)
        self.assert_atomic(subject, subject.enter_outcome, "join pending scoped")
        self.assert_atomic(subject, subject.declare_success, "joining pending scoped")
        self.finish(subject, admission)
        self.assertEqual(
            subject.scoped_outcomes[0].admission.verification_report, VERIFY_1
        )
        self.assertEqual(subject.pointers.verification_chain_head, VERIFY_2)
        subject.enter_outcome()
        self.assert_atomic(subject, lambda: self.begin(subject), "cannot begin scoped")

    def test_scoped_finish_rejects_forgery_partial_measurement_and_bad_eff_atomically(
        self,
    ) -> None:
        subject = self.make_subject()
        admission = self.begin(subject)
        effect = f"{self.REPORT}#EFF-01"
        cases = (
            ({"measured_refs": frozenset({SOURCE_OP_01})}, "exactly the admitted"),
            ({"achieved_refs": frozenset({self.REF_3})}, "subset of measured"),
            (
                {"admission": types.SimpleNamespace(**admission.__dict__)},
                "exact ScopedOutcomeAdmission",
            ),
            (
                {"admission": replace(admission, measurement_commit="b" * 40)},
                "exact pending admission",
            ),
            ({"emitted_effect_refs": (effect,)}, "accounting"),
            ({"emitted_effect_refs": [effect]}, "exact tuple"),
            ({"emitted_effect_refs": (effect, effect)}, "duplicate-free"),
            ({"emitted_effect_refs": (f"{SOURCE}#EFF-01",)}, "exact outcome report"),
            ({"entering_ref_accounting": entering_accounting(effect)}, "accounting"),
            (
                {
                    "emitted_effect_refs": (effect,),
                    "entering_ref_accounting": entering_accounting(effect, effect),
                },
                "duplicate",
            ),
        )
        for overrides, message in cases:
            with self.subTest(overrides=overrides):
                self.assert_atomic(
                    subject,
                    lambda overrides=overrides: self.finish(
                        subject, admission, **overrides
                    ),
                    message,
                )
        self.finish(subject, admission)
        self.assert_atomic(
            subject, lambda: self.finish(subject, admission), "exact pending admission"
        )
        self.assert_atomic(subject, lambda: self.begin(subject), "fresh.*collide")

    def test_scoped_public_values_are_copied_and_revalidated(self) -> None:
        subject = self.make_subject()
        admission = self.begin(subject)
        before = copy.deepcopy(subject.__dict__)
        object.__setattr__(admission, "verification_rows", ((CARD_A, "verified"),))
        self.assert_atomic(
            subject, lambda: self.finish(subject, admission), "exact CardOutcome"
        )
        self.assertEqual(subject.__dict__, before)
        original = subject.pending_scoped_outcomes[0]
        for field, bad in (
            ("card_sources", []),
            ("verification_rows", ((CARD_A,),)),
            (
                "verification_rows",
                original.verification_rows + original.verification_rows,
            ),
        ):
            forged = copy.deepcopy(original)
            object.__setattr__(forged, field, bad)
            self.assert_atomic(
                subject,
                lambda forged=forged: self.finish(subject, forged),
                "pairs|duplicate",
            )
        self.finish(subject, original)
        result = subject.scoped_outcomes[0]
        object.__setattr__(result.admission, "measurement_commit", "forged")
        self.assertEqual(
            subject.scoped_outcomes[0].admission.measurement_commit, self.COMMIT
        )

    def test_scoped_eff_drains_normally_and_preserves_active_effect_repair(
        self,
    ) -> None:
        subject = self.make_subject(round_bound=7)
        admission = self.begin(subject)
        effects = (f"{self.REPORT}#EFF-01", f"{self.REPORT}#EFF-02")
        self.finish(
            subject,
            admission,
            achieved_refs=frozenset(),
            emitted_effect_refs=effects,
            entering_ref_accounting=entering_accounting(*effects),
        )
        self.assertEqual(subject.outcomes.effect_pending, [])
        self.assertTrue(set(effects) <= subject.pointers.global_open_set)
        self.assertFalse(set(effects) & subject.pointers.target_open_refs)
        self.repair(subject)
        record_target_closed(
            subject,
            remaining_global=frozenset(effects),
            remaining_target=frozenset(),
        )
        subject.enter_outcome()
        subject.begin_next_outcome(VERIFY_2)
        self.assertEqual(subject.current_closing_scope.reused, ())
        closing_report = "docs/audits/closing-root-eff.md"
        closing_effect = f"{closing_report}#EFF-01"
        closing_effect_b = f"{closing_report}#EFF-02"
        subject.finish_outcome(
            outcome_report=closing_report,
            emitted_effect_refs=(closing_effect, closing_effect_b),
            entering_ref_accounting=entering_accounting(
                closing_effect, closing_effect_b
            ),
            measured_refs=frozenset({SOURCE_OP_01, self.REF_2, self.REF_3}),
        )
        subject.begin_next_outcome(VERIFY_2)
        subject.finish_outcome(
            outcome_report="docs/audits/closing-second.md",
            emitted_effect_refs=(),
            measured_refs=frozenset({SECOND_SOURCE_OP_01}),
        )
        self.assertEqual(
            [batch.branch_origin for batch in subject.outcomes.effect_pending],
            [SOURCE],
        )
        effect_guide = "docs/impl-guides/scoped-effect-guide.md"
        effect_cards = frozenset({f"{effect_guide}#IMPL-01", f"{effect_guide}#IMPL-02"})
        effect_a, effect_b = sorted(effect_cards)
        effect_mapping = {
            effect_a: frozenset({closing_effect}),
            effect_b: frozenset({closing_effect_b}),
        }
        admit_effect_guide(
            subject,
            guide=effect_guide,
            target_cards=effect_cards,
            invocation_interface_cards=frozenset(),
            card_sources=effect_mapping,
        )
        self.assertEqual(effect_cards, subject.target_cards)
        effect_impl = "docs/impl-guides/scoped-effect-impl-report-1.md"
        effect_verify = "docs/impl-guides/scoped-effect-verify-report-1.md"
        admit_and_accept_implementation(
            subject, implementation(effect_impl, 1, effect_cards, guide=effect_guide)
        )
        subject.accept_verification(
            verification(
                report=effect_verify,
                implementation_report=effect_impl,
                implementation_order=1,
                previous=None,
                guide=effect_guide,
                outcomes={effect_a: "verified", effect_b: "partial"},
            )
        )
        nested_report = "docs/audits/scoped-effect-outcome.md"
        nested = subject.begin_scoped_outcome(
            source_report=closing_report,
            verification_report=effect_verify,
            outcome_report=nested_report,
            measurement_commit="b" * 40,
            finding_refs=effect_mapping[effect_a],
            card_sources=effect_mapping,
        )
        subject.begin_implementation_attempt(
            guide=effect_guide, attempted_cards=frozenset({effect_b})
        )
        pending = subject.pointers.pending_implementation_attempt
        nested_effect = f"{nested_report}#EFF-01"
        subject.finish_scoped_outcome(
            admission=nested,
            measured_refs=nested.finding_refs,
            achieved_refs=frozenset(),
            emitted_effect_refs=(nested_effect,),
            entering_ref_accounting=entering_accounting(nested_effect),
        )
        self.assertNotIn(nested_effect, subject.pointers.target_open_refs)
        self.assertIn(nested_effect, subject.pointers.global_open_set)
        self.assertEqual(
            [batch.branch_origin for batch in subject.outcomes.effect_pending], [SOURCE]
        )
        self.assertEqual(subject.pointers.current_effect_source, closing_report)
        self.assertEqual(subject.pointers.effect_source, closing_report)
        self.assertEqual(subject.pointers.pending_implementation_attempt, pending)
        self.assertEqual(subject.pointers.outcome_pending, ())

    def test_later_nonachievement_replaces_older_achievement_even_with_late_finish(
        self,
    ) -> None:
        subject = self.make_subject()
        first = self.begin(subject)
        second = self.begin(
            subject,
            outcome_report="docs/audits/scoped-later.md",
            measurement_commit="b" * 40,
        )
        self.finish(subject, second, achieved_refs=frozenset())
        self.finish(subject, first)
        self.repair(subject)
        record_target_closed(subject)
        subject.enter_outcome()
        subject.begin_next_outcome(VERIFY_2)
        self.assertEqual(subject.current_closing_scope.reused, ())
        self.assertEqual(
            subject.current_closing_scope.fresh_refs,
            frozenset({SOURCE_OP_01, self.REF_2, self.REF_3}),
        )

    def test_closing_refuses_missing_wrong_and_foreign_baseline_facts(self) -> None:
        subject = self.make_subject()
        self.finish(subject, self.begin(subject))
        self.repair(subject)
        record_target_closed(subject)
        subject.enter_outcome()
        valid = self.changes()
        cases = (
            ((), "baseline facts"),
            (
                (replace(valid, measurement_commit="b" * 40),),
                "named measurement commit",
            ),
            (
                (replace(valid, closing_verification_report=VERIFY_1),),
                "current verification",
            ),
            ((replace(valid, outcome_report=SOURCE),), "baseline facts"),
            ((valid, valid), "duplicate"),
            ((types.SimpleNamespace(**valid.__dict__),), "exact ScopedScopeChange"),
            (
                (
                    replace(
                        valid, changed_declared_scope=frozenset({f"{GUIDE}#IMPL-99"})
                    ),
                ),
                "non-target cards",
            ),
        )
        for changes, message in cases:
            with self.subTest(changes=changes):
                self.assert_atomic(
                    subject,
                    lambda changes=changes: subject.begin_next_outcome(
                        VERIFY_2, scope_changes=changes
                    ),
                    message,
                )
        subject.begin_next_outcome(VERIFY_2, scope_changes=(valid,))
        scope = subject.current_closing_scope
        object.__setattr__(scope.reused[0], "measurement_commit", "forged")
        self.assertEqual(
            subject.current_closing_scope.reused[0].measurement_commit, self.COMMIT
        )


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
            terminal_context=terminal_package_context(CONTRACT),
        )

    def full_machine(
        self,
        *,
        severity_floor: object = CONTRACT.SeverityFloor.MEDIUM,
    ) -> object:
        return CONTRACT.DeliveryPhaseMachine(
            pointers=CONTRACT.PhasePointers(
                entry_projection=None,
                root_sources=(FULL_OPENING,),
                work_source=FULL_OPENING,
                effect_source=None,
                closure_guide=GUIDE,
                current_guide=GUIDE,
                outcome_pending=(FULL_OPENING,),
                invocation_interface_cards=CARDS,
                target_open_refs=frozenset({FULL_OPENING_CR}),
                global_open_set=frozenset({FULL_OPENING_CR}),
                target_subset=frozenset({FULL_OPENING_CR}),
                severity_floor=severity_floor,
            ),
            target_cards=CARDS,
            target_findings=frozenset({FULL_OPENING_CR}),
            terminal_context=terminal_package_context(
                CONTRACT, severity_floor=severity_floor
            ),
            requires_closing_reaudit=True,
        )

    def make_clean(
        self,
        subject: object,
        *,
        remaining_global: frozenset[str] = frozenset(),
    ) -> None:
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        subject.accept_verification(
            verification(
                report=VERIFY_1,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "verified"},
            )
        )
        record_target_closed(subject, remaining_global=remaining_global)
        subject.enter_outcome()

    def drain_full_outcomes(
        self,
        subject: object,
        *,
        remaining_global: frozenset[str] = frozenset(),
    ) -> None:
        self.make_clean(subject, remaining_global=remaining_global)
        subject.begin_next_outcome(VERIFY_1)
        subject.finish_outcome(
            outcome_report="docs/audits/outcome-source-20260808-1210.md",
            emitted_effect_refs=(),
        )

    def full_machine_with_prior(self, prior: str) -> object:
        return CONTRACT.DeliveryPhaseMachine(
            pointers=CONTRACT.PhasePointers(
                entry_projection=None,
                root_sources=(FULL_OPENING,),
                work_source=FULL_OPENING,
                effect_source=None,
                closure_guide=GUIDE,
                current_guide=GUIDE,
                outcome_pending=(FULL_OPENING,),
                invocation_interface_cards=CARDS,
                target_open_refs=frozenset({FULL_OPENING_CR}),
                global_open_set=frozenset({FULL_OPENING_CR, prior}),
                target_subset=frozenset({FULL_OPENING_CR}),
                severity_floor=CONTRACT.SeverityFloor.MEDIUM,
            ),
            target_cards=CARDS,
            target_findings=frozenset({FULL_OPENING_CR}),
            terminal_context=terminal_package_context(CONTRACT),
            requires_closing_reaudit=True,
        )

    def test_full_pipeline_requires_one_typed_stored_severity_floor(self) -> None:
        initial = self.full_machine()
        missing_floor = replace(initial.pointers, severity_floor=None)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "exact stored SeverityFloor"
        ):
            CONTRACT.DeliveryPhaseMachine(
                pointers=missing_floor,
                target_cards=CARDS,
                target_findings=frozenset({FULL_OPENING_CR}),
                terminal_context=terminal_package_context(CONTRACT),
                requires_closing_reaudit=True,
            )
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "exact SeverityFloor value"
        ):
            replace(initial.pointers, severity_floor="medium")

    def test_full_reaudit_derives_complete_above_floor_targets_atomically(self) -> None:
        subject = self.full_machine()
        self.drain_full_outcomes(subject)
        report = "docs/audits/code-review-report-v9.md"
        critical = f"{report}#CR-01"
        medium = f"{report}#CR-02"
        low = f"{report}#CR-03"
        targets = frozenset({critical, medium})
        next_guide = "docs/impl-guides/code-review-report-v9-impl-guide.md"
        critical_card = f"{next_guide}#IMPL-01"
        medium_card = f"{next_guide}#IMPL-02"
        severities = (
            CONTRACT.FreshCRSeverity(
                ref=critical,
                severity=CONTRACT.FindingSeverity.CRITICAL,
            ),
            CONTRACT.FreshCRSeverity(
                ref=medium,
                severity=CONTRACT.FindingSeverity.MEDIUM,
            ),
            CONTRACT.FreshCRSeverity(
                ref=low,
                severity=CONTRACT.FindingSeverity.LOW,
            ),
        )
        malicious_snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=subject.pointers.global_open_set,
            current_open=frozenset({critical, medium, low}),
            target_subset=frozenset({critical}),
        )
        evidence = {
            "report": report,
            "report_refs": frozenset({critical, medium, low}),
            "fresh_cr_severities": severities,
            "snapshot": malicious_snapshot,
            "entering_ref_accounting": entering_accounting(critical, medium, low),
            "guide": next_guide,
            "target_cards": frozenset({critical_card, medium_card}),
            "guide_source_reports": frozenset({report}),
            "card_sources": {
                critical_card: frozenset({critical}),
                medium_card: frozenset({medium}),
            },
        }
        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(
            CONTRACT.ScopeViolation, "at-or-above-floor CR refs"
        ):
            subject.accept_full_reaudit(**evidence)
        self.assertEqual(subject.__dict__, state_before)
        self.assertEqual(subject.phase, CONTRACT.Phase.OUTCOME)
        self.assertIsNone(subject.closing_reaudit_report)

        corrected_snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=subject.pointers.global_open_set,
            current_open=frozenset({critical, medium, low}),
            target_subset=targets,
        )
        evidence["snapshot"] = corrected_snapshot
        self.assertIsNone(subject.accept_full_reaudit(**evidence))
        self.assertEqual(subject.phase, CONTRACT.Phase.IMPLEMENT)
        self.assertEqual(subject.target_findings, targets)
        self.assertEqual(subject.pointers.target_subset, targets)
        self.assertEqual(subject.severity_floor, CONTRACT.SeverityFloor.MEDIUM)
        self.assertEqual(subject.pointers.severity_floor, CONTRACT.SeverityFloor.MEDIUM)

    def test_full_reaudit_uses_each_stored_severity_floor_for_target_selection(
        self,
    ) -> None:
        report = "docs/audits/code-review-report-v9.md"
        critical = f"{report}#CR-01"
        medium = f"{report}#CR-02"
        low = f"{report}#CR-03"
        all_refs = frozenset({critical, medium, low})
        severities = (
            CONTRACT.FreshCRSeverity(
                ref=critical,
                severity=CONTRACT.FindingSeverity.CRITICAL,
            ),
            CONTRACT.FreshCRSeverity(
                ref=medium,
                severity=CONTRACT.FindingSeverity.MEDIUM,
            ),
            CONTRACT.FreshCRSeverity(
                ref=low,
                severity=CONTRACT.FindingSeverity.LOW,
            ),
        )
        cases = (
            (CONTRACT.SeverityFloor.CRITICAL, frozenset({critical})),
            (CONTRACT.SeverityFloor.MEDIUM, frozenset({critical, medium})),
            (CONTRACT.SeverityFloor.LOW, all_refs),
        )
        for floor, expected_targets in cases:
            with self.subTest(severity_floor=floor):
                subject = self.full_machine(severity_floor=floor)
                self.drain_full_outcomes(subject)
                guide = f"docs/impl-guides/code-review-report-v9-{floor}-impl-guide.md"
                cards = frozenset(
                    f"{guide}#IMPL-0{index}"
                    for index, _ in enumerate(sorted(expected_targets), start=1)
                )
                sources = {
                    card: frozenset({ref})
                    for card, ref in zip(
                        sorted(cards), sorted(expected_targets), strict=True
                    )
                }
                incorrect_targets = all_refs - expected_targets
                rejected_snapshot = CONTRACT.IterationSnapshot.derive(
                    iteration=2,
                    previous_open=subject.pointers.global_open_set,
                    current_open=all_refs,
                    target_subset=incorrect_targets,
                )
                evidence = {
                    "report": report,
                    "report_refs": all_refs,
                    "fresh_cr_severities": severities,
                    "snapshot": rejected_snapshot,
                    "entering_ref_accounting": entering_accounting(*sorted(all_refs)),
                    "guide": guide,
                    "target_cards": cards,
                    "guide_source_reports": frozenset({report}),
                    "card_sources": sources,
                }
                state_before = copy.deepcopy(subject.__dict__)
                with self.assertRaisesRegex(
                    CONTRACT.ScopeViolation, "at-or-above-floor CR refs"
                ):
                    subject.accept_full_reaudit(**evidence)
                self.assertEqual(subject.__dict__, state_before)

                evidence["snapshot"] = CONTRACT.IterationSnapshot.derive(
                    iteration=2,
                    previous_open=subject.pointers.global_open_set,
                    current_open=all_refs,
                    target_subset=expected_targets,
                )
                self.assertIsNone(subject.accept_full_reaudit(**evidence))
                self.assertEqual(subject.phase, CONTRACT.Phase.IMPLEMENT)
                self.assertEqual(subject.target_findings, expected_targets)
                self.assertEqual(subject.pointers.target_subset, expected_targets)
                self.assertEqual(subject.pointers.severity_floor, floor)

    def test_full_reaudit_severity_evidence_is_typed_complete_unique_and_retryable(
        self,
    ) -> None:
        subject = self.full_machine()
        self.drain_full_outcomes(subject)
        report = "docs/audits/code-review-report-v9.md"
        target = f"{report}#CR-01"
        guide = "docs/impl-guides/code-review-report-v9-impl-guide.md"
        card = f"{guide}#IMPL-01"
        snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=subject.pointers.global_open_set,
            current_open=frozenset({target}),
            target_subset=frozenset({target}),
        )
        valid_row = CONTRACT.FreshCRSeverity(
            ref=target,
            severity=CONTRACT.FindingSeverity.MEDIUM,
        )
        forged_severity = CONTRACT.FreshCRSeverity(
            ref=target,
            severity=CONTRACT.FindingSeverity.MEDIUM,
        )
        object.__setattr__(forged_severity, "severity", "medium")
        foreign_row = CONTRACT.FreshCRSeverity(
            ref=f"{report}#CR-02",
            severity=CONTRACT.FindingSeverity.MEDIUM,
        )
        evidence = {
            "report": report,
            "report_refs": frozenset({target}),
            "fresh_cr_severities": (valid_row,),
            "snapshot": snapshot,
            "entering_ref_accounting": entering_accounting(target),
            "guide": guide,
            "target_cards": frozenset({card}),
            "guide_source_reports": frozenset({report}),
            "card_sources": {card: frozenset({target})},
        }
        cases = (
            (
                "missing",
                {"fresh_cr_severities": ()},
                "cover every exact report ref",
            ),
            (
                "foreign",
                {"fresh_cr_severities": (foreign_row,)},
                "cover every exact report ref",
            ),
            (
                "duplicate",
                {"fresh_cr_severities": (valid_row, valid_row)},
                "must be unique",
            ),
            (
                "attribute-compatible",
                {
                    "fresh_cr_severities": (
                        types.SimpleNamespace(
                            ref=target,
                            severity=CONTRACT.FindingSeverity.MEDIUM,
                        ),
                    ),
                },
                "exact FreshCRSeverity rows",
            ),
            (
                "forged-severity",
                {"fresh_cr_severities": (forged_severity,)},
                "exact FindingSeverity value",
            ),
            (
                "non-tuple",
                {"fresh_cr_severities": [valid_row]},
                "tuple of fresh CR severity rows",
            ),
            (
                "untyped-report-refs",
                {"report_refs": {target}},
                "report refs must be a frozenset",
            ),
        )
        for label, overrides, message in cases:
            with self.subTest(evidence=label):
                state_before = copy.deepcopy(subject.__dict__)
                bad_evidence = dict(evidence)
                bad_evidence.update(overrides)
                with self.assertRaisesRegex(CONTRACT.EvidenceViolation, message):
                    subject.accept_full_reaudit(**bad_evidence)
                self.assertEqual(subject.__dict__, state_before)

        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "exact FindingSeverity value"
        ):
            CONTRACT.FreshCRSeverity(ref=target, severity="medium")
        self.assertIsNone(subject.accept_full_reaudit(**evidence))
        self.assertEqual(subject.phase, CONTRACT.Phase.IMPLEMENT)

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

    def test_outcome_reports_are_fresh_and_sequential_roots_remain_legal(self) -> None:
        subject = self.combined_machine()
        self.make_clean(subject)
        self.assertEqual(subject.begin_next_outcome(VERIFY_1), SOURCE)

        for colliding_path in (SOURCE, SECOND_SOURCE):
            with self.subTest(colliding_path=colliding_path):
                state_before = copy.deepcopy(subject.__dict__)
                with self.assertRaisesRegex(
                    CONTRACT.EvidenceViolation, "must be fresh"
                ):
                    subject.finish_outcome(
                        outcome_report=colliding_path,
                        emitted_effect_refs=(),
                    )
                self.assertEqual(subject.__dict__, state_before)

        first_outcome = "docs/audits/outcome-first-fresh.md"
        subject.finish_outcome(outcome_report=first_outcome, emitted_effect_refs=())
        self.assertEqual(subject.begin_next_outcome(VERIFY_1), SECOND_SOURCE)

        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "must be fresh"):
            subject.finish_outcome(
                outcome_report=first_outcome,
                emitted_effect_refs=(),
            )
        self.assertEqual(subject.__dict__, state_before)

        subject.finish_outcome(
            outcome_report="docs/audits/outcome-second-fresh.md",
            emitted_effect_refs=(),
        )
        subject.declare_success()
        self.assertEqual(subject.phase, CONTRACT.Phase.SUCCESS)

    def test_effect_replan_binds_guide_cards_and_first_queued_eff_refs_atomically(
        self,
    ) -> None:
        subject = self.combined_machine()
        self.make_clean(subject)
        first_outcome = "docs/audits/outcome-source-20260808-1210.md"
        second_outcome = "docs/audits/outcome-second-20260808-1211.md"
        first_refs = frozenset({f"{first_outcome}#EFF-01", f"{first_outcome}#EFF-02"})
        second_ref = f"{second_outcome}#EFF-01"
        self.assertEqual(subject.begin_next_outcome(VERIFY_1), SOURCE)
        subject.finish_outcome(
            outcome_report=first_outcome,
            emitted_effect_refs=tuple(sorted(first_refs)),
            entering_ref_accounting=entering_accounting(*sorted(first_refs)),
        )
        self.assertEqual(subject.begin_next_outcome(VERIFY_1), SECOND_SOURCE)
        subject.finish_outcome(
            outcome_report=second_outcome,
            emitted_effect_refs=(second_ref,),
            entering_ref_accounting=entering_accounting(second_ref),
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.EFFECT_PLAN)
        effect_guide = "docs/impl-guides/first-queued-effect-guide.md"
        effect_card_a = f"{effect_guide}#IMPL-01"
        effect_card_b = f"{effect_guide}#IMPL-02"
        effect_cards = frozenset({effect_card_a, effect_card_b})

        foreign_guide = "docs/impl-guides/unrelated-effect-guide.md"
        cases = (
            (
                "foreign-guide",
                CONTRACT.EffectReplanEvidence(
                    guide=foreign_guide,
                    source_report=first_outcome,
                    card_sources={CARD_A: first_refs},
                ),
                frozenset({CARD_A}),
                frozenset(),
                CONTRACT.ScopeViolation,
                "belong to its proposed guide",
            ),
            (
                "later-branch-source",
                CONTRACT.EffectReplanEvidence(
                    guide=effect_guide,
                    source_report=second_outcome,
                    card_sources={effect_card_a: frozenset({second_ref})},
                ),
                frozenset({effect_card_a}),
                frozenset(),
                CONTRACT.EvidenceViolation,
                "first queued outcome report",
            ),
            (
                "partial-first-batch",
                CONTRACT.EffectReplanEvidence(
                    guide=effect_guide,
                    source_report=first_outcome,
                    card_sources={effect_card_a: frozenset({min(first_refs)})},
                ),
                frozenset({effect_card_a}),
                frozenset(),
                CONTRACT.EvidenceViolation,
                "cover every queued EFF ref",
            ),
            (
                "missing-card-map",
                CONTRACT.EffectReplanEvidence(
                    guide=effect_guide,
                    source_report=first_outcome,
                    card_sources={effect_card_a: first_refs},
                ),
                effect_cards,
                frozenset(),
                CONTRACT.EvidenceViolation,
                "map exactly every target card",
            ),
        )
        for label, evidence, cards, interface_cards, error, message in cases:
            with self.subTest(rejection=label):
                state_before = copy.deepcopy(subject.__dict__)
                with self.assertRaisesRegex(error, message):
                    subject.accept_effect_guide(
                        evidence=evidence,
                        target_cards=cards,
                        invocation_interface_cards=interface_cards,
                    )
                self.assertEqual(subject.__dict__, state_before)

        self.assertIsNone(
            admit_effect_guide(
                subject,
                guide=effect_guide,
                target_cards=effect_cards,
                invocation_interface_cards=CARDS,
                card_sources={effect_card_a: first_refs, effect_card_b: first_refs},
            )
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.IMPLEMENT)
        self.assertEqual(subject.target_findings, first_refs)

    def not_read_batch(self) -> tuple[object, object]:
        subject = machine()
        self.make_clean(subject)
        source = "docs/audits/outcome-review-unread-20261002-1200.md"
        refs = frozenset({f"{source}#EFF-01", f"{source}#EFF-02"})
        subject.begin_next_outcome(VERIFY_1)
        subject.finish_outcome(
            outcome_report=source,
            emitted_effect_refs=tuple(sorted(refs)),
            entering_ref_accounting=entering_accounting(*sorted(refs)),
        )
        evidence = CONTRACT.NotReadRecoveryEvidence(
            report="docs/audits/outcome-review-recovery-20261002-1201.md",
            source_report=source,
            exact_refs=refs,
            achieved_refs=refs,
            evidence_digest="a" * 64,
            measurement_cost_seconds=2.5,
            owner="fresh-independent-owner",
            original_classes=tuple((ref, "not read") for ref in sorted(refs)),
        )
        return subject, evidence

    def test_not_read_recovery_closes_only_achieved_without_spending_a_round(
        self,
    ) -> None:
        subject, evidence = self.not_read_batch()
        before = subject.pointers
        lineage = subject.terminal_target_lineage
        iteration = subject._last_ledger_iteration
        streak = subject._empty_left_streak
        subject.finish_not_read_recovery(evidence=evidence)
        self.assertEqual(subject.pointers.delivery_round, before.delivery_round)
        self.assertEqual(subject.pointers.round_bound, before.round_bound)
        self.assertEqual(subject.pointers.current_guide, before.current_guide)
        self.assertEqual(subject.pointers.closure_guide, before.closure_guide)
        self.assertEqual(
            subject.pointers.latest_implementation_report,
            before.latest_implementation_report,
        )
        self.assertEqual(
            subject.pointers.verification_chain_head, before.verification_chain_head
        )
        self.assertEqual(subject.terminal_target_lineage, lineage)
        self.assertEqual(subject._last_ledger_iteration, iteration)
        self.assertEqual(subject._empty_left_streak, streak)
        self.assertEqual(subject.pointers.global_left, evidence.achieved_refs)
        self.assertFalse(subject.pointers.global_entered)
        self.assertFalse(subject.pointers.target_open_refs)
        self.assertTrue(subject.outcomes.empty)
        self.assertIn(evidence.report, subject.terminal_report_inventory)
        subject.declare_success()
        self.assertEqual(subject.phase, CONTRACT.Phase.SUCCESS)

    def test_not_read_recovery_miss_keeps_original_eff_for_ordinary_repair(
        self,
    ) -> None:
        for achieved in (frozenset(), frozenset({1})):
            with self.subTest(achieved=bool(achieved)):
                subject, evidence = self.not_read_batch()
                first = min(evidence.exact_refs)
                evidence = replace(
                    evidence,
                    achieved_refs=frozenset({first}) if achieved else frozenset(),
                )
                subject.finish_not_read_recovery(evidence=evidence)
                remaining = evidence.exact_refs - evidence.achieved_refs
                self.assertEqual(subject.pointers.target_open_refs, remaining)
                self.assertEqual(subject.phase, CONTRACT.Phase.EFFECT_PLAN)
                batch = subject.outcomes.effect_pending[0]
                self.assertEqual(batch.source_report, evidence.source_report)
                self.assertEqual(frozenset(batch.refs), remaining)
                with self.assertRaises(CONTRACT.TransitionViolation):
                    subject.declare_success()
                guide = "docs/impl-guides/ordinary-eff-repair.md"
                card = f"{guide}#IMPL-01"
                admit_effect_guide(
                    subject,
                    guide=guide,
                    target_cards=frozenset({card}),
                    invocation_interface_cards=frozenset(),
                    card_sources={card: remaining},
                )
                self.assertEqual(subject.phase, CONTRACT.Phase.IMPLEMENT)
                self.assertEqual(subject.pointers.delivery_round, 1)

    def test_not_read_recovery_rejects_wrong_refs_classes_and_reuse_atomically(
        self,
    ) -> None:
        subject, evidence = self.not_read_batch()
        subset = frozenset({min(evidence.exact_refs)})
        foreign_source = "docs/audits/outcome-review-foreign.md"
        foreign = frozenset({f"{foreign_source}#EFF-01"})
        wrong_source = replace(
            evidence,
            source_report=foreign_source,
            exact_refs=foreign,
            achieved_refs=foreign,
            original_classes=tuple((ref, "not read") for ref in foreign),
        )
        partial = replace(
            evidence,
            exact_refs=subset,
            achieved_refs=subset,
            original_classes=tuple((ref, "not read") for ref in subset),
        )
        forged = replace(evidence)
        object.__setattr__(
            forged, "original_classes", tuple((ref, "A") for ref in evidence.exact_refs)
        )
        for bad in (wrong_source, partial, forged, types.SimpleNamespace()):
            with self.subTest(evidence=bad):
                before = copy.deepcopy(subject.__dict__)
                with self.assertRaises(CONTRACT.ContractViolation):
                    subject.finish_not_read_recovery(evidence=bad)
                self.assertEqual(subject.__dict__, before)
        subject.finish_not_read_recovery(
            evidence=replace(evidence, achieved_refs=frozenset())
        )
        for reused in (
            evidence,
            replace(evidence, report="docs/audits/recovery-owner-reused.md"),
            replace(
                evidence,
                report="docs/audits/recovery-proof-reused.md",
                owner="new-owner",
            ),
        ):
            before = copy.deepcopy(subject.__dict__)
            with self.assertRaises(CONTRACT.EvidenceViolation):
                subject.finish_not_read_recovery(evidence=reused)
            self.assertEqual(subject.__dict__, before)

    def test_not_read_recovery_evidence_rejects_malformed_class_cost_and_scope(
        self,
    ) -> None:
        _, evidence = self.not_read_batch()
        for fields in (
            {"exact_refs": set(evidence.exact_refs)},
            {"achieved_refs": set()},
            {"achieved_refs": frozenset({f"{evidence.source_report}#EFF-99"})},
            {"original_classes": ()},
            {"original_classes": tuple((ref, "B") for ref in evidence.exact_refs)},
            {"original_classes": (evidence.original_classes[0],) * 2},
            {"original_classes": list(evidence.original_classes)},
            {"evidence_digest": "not-a-digest"},
            {"measurement_cost_seconds": -1},
            {"measurement_cost_seconds": float("nan")},
            {"measurement_cost_seconds": float("inf")},
            {"measurement_cost_seconds": True},
            {"owner": ""},
            {"owner": " padded "},
            {"report": evidence.source_report},
        ):
            with (
                self.subTest(fields=fields),
                self.assertRaises(CONTRACT.ContractViolation),
            ):
                replace(evidence, **fields)

    def test_not_read_recovery_requires_effect_plan_and_respects_next_sibling(
        self,
    ) -> None:
        subject, evidence = self.not_read_batch()
        clean = machine()
        with self.assertRaises(CONTRACT.TransitionViolation):
            clean.finish_not_read_recovery(evidence=evidence)
        combined = self.combined_machine()
        self.make_clean(combined)
        combined.begin_next_outcome(VERIFY_1)
        combined.finish_outcome(
            outcome_report=evidence.source_report,
            emitted_effect_refs=tuple(sorted(evidence.exact_refs)),
            entering_ref_accounting=entering_accounting(*sorted(evidence.exact_refs)),
        )
        with self.assertRaises(CONTRACT.TransitionViolation):
            combined.finish_not_read_recovery(evidence=evidence)
        sibling = "docs/audits/outcome-review-sibling.md"
        ref = f"{sibling}#EFF-01"
        combined.begin_next_outcome(VERIFY_1)
        combined.finish_outcome(
            outcome_report=sibling,
            emitted_effect_refs=(ref,),
            entering_ref_accounting=entering_accounting(ref),
        )
        combined.finish_not_read_recovery(evidence=evidence)
        self.assertEqual(combined.phase, CONTRACT.Phase.EFFECT_PLAN)
        self.assertEqual(combined.pointers.target_open_refs, frozenset({ref}))
        self.assertEqual(combined.pointers.current_effect_source, sibling)
        self.assertEqual(combined.outcomes.effect_pending[0].refs, (ref,))

    def test_outcome_rejects_missing_wrong_or_stale_closing_head(self) -> None:
        subject = machine()
        self.make_clean(subject)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "exact Markdown path"):
            subject.begin_next_outcome("")
        wrong = "docs/impl-guides/wrong-verify-report-20260808-1204.md"
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "exact current"):
            subject.begin_next_outcome(wrong)
        self.assertEqual(subject.begin_next_outcome(VERIFY_1), SOURCE)

    def test_accounting_persistence_boundaries_reject_fakes_and_rebuild_typed_rows(
        self,
    ) -> None:
        entered = f"{VERIFY_1}#IV-01"
        fake = types.SimpleNamespace(
            ref=entered,
            subject="\tforged\nsubject ",
            prior_cycle_count=0,
            current_cycle_cost=1,
        )
        pointer_fields = {
            "entry_projection": None,
            "root_sources": (SOURCE,),
            "work_source": SOURCE,
            "effect_source": None,
            "closure_guide": GUIDE,
            "current_guide": GUIDE,
            "target_open_refs": frozenset({SOURCE_OP_01, entered}),
            "global_open_set": frozenset({SOURCE_OP_01, entered}),
            "global_entered": frozenset({entered}),
            "target_subset": frozenset({SOURCE_OP_01, entered}),
        }
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "exact EnteringRefAccounting rows"
        ):
            CONTRACT.PhasePointers(
                **pointer_fields,
                entering_ref_accounting=(fake,),
            )

        typed = CONTRACT.EnteringRefAccounting(
            ref=entered,
            subject="original subject",
            prior_cycle_count=0,
            current_cycle_cost=1,
        )
        object.__setattr__(typed, "subject", "\tcanonical\n subject ")
        pointers = CONTRACT.PhasePointers(
            **pointer_fields,
            entering_ref_accounting=(typed,),
        )
        self.assertEqual(
            pointers.entering_ref_accounting[0].subject, "canonical subject"
        )
        self.assertIsNot(pointers.entering_ref_accounting[0], typed)

        subject = machine()
        snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=1,
            previous_open=subject.pointers.global_open_set,
            current_open=frozenset({SOURCE_OP_01, entered}),
            target_subset=frozenset({SOURCE_OP_01, entered}),
        )
        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "exact EnteringRefAccounting rows"
        ):
            subject.record_iteration(
                snapshot,
                entering_ref_accounting=(fake,),
            )
        self.assertEqual(subject.__dict__, state_before)

        self.assertIsNone(
            subject.record_iteration(
                snapshot,
                entering_ref_accounting=(typed,),
            )
        )
        self.assertEqual(
            subject.pointers.entering_ref_accounting[0].subject,
            "canonical subject",
        )

        outcome_subject = self.combined_machine()
        self.make_clean(outcome_subject)
        self.assertEqual(outcome_subject.begin_next_outcome(VERIFY_1), SOURCE)
        outcome = "docs/audits/outcome-source-20260808-1210.md"
        effect = f"{outcome}#EFF-01"
        fake_effect = types.SimpleNamespace(
            ref=effect,
            subject="forged effect",
            prior_cycle_count=0,
            current_cycle_cost=1,
        )
        state_before = copy.deepcopy(outcome_subject.__dict__)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "exact EnteringRefAccounting rows"
        ):
            outcome_subject.finish_outcome(
                outcome_report=outcome,
                emitted_effect_refs=(effect,),
                entering_ref_accounting=(fake_effect,),
            )
        self.assertEqual(outcome_subject.__dict__, state_before)
        outcome_subject.finish_outcome(
            outcome_report=outcome,
            emitted_effect_refs=(effect,),
            entering_ref_accounting=(
                CONTRACT.EnteringRefAccounting(
                    ref=effect,
                    subject="\tcanonical\n effect ",
                    prior_cycle_count=0,
                    current_cycle_cost=1,
                ),
            ),
        )
        self.assertEqual(
            outcome_subject.pointers.entering_ref_accounting[0].subject,
            "canonical effect",
        )

    def test_machine_constructor_refuses_a_seeded_verification_chain_head(self) -> None:
        foreign_head = "docs/impl-guides/other-guide-verify-report-20260902-0800.md"
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation,
            "verification chain head requires at least one spent delivery round",
        ):
            CONTRACT.DeliveryPhaseMachine(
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
                    verification_chain_head=foreign_head,
                ),
                target_cards=CARDS,
                target_findings=frozenset({SOURCE_OP_01}),
                terminal_context=terminal_package_context(CONTRACT),
            )

    def test_derived_verification_head_survives_the_spent_round_clause(self) -> None:
        subject, chain_head, _target_iv = direct_origin_target_iv_subject(CONTRACT)
        self.assertEqual(subject.pointers.verification_chain_head, chain_head)
        self.assertEqual(subject.pointers.delivery_round, 1)

    def test_machine_constructor_rejects_fake_pointers_and_freezes_a_copy(self) -> None:
        fake = StatefulAttributePointers()
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "requires exact PhasePointers"
        ):
            CONTRACT.DeliveryPhaseMachine(
                pointers=fake,
                target_cards=CARDS,
                target_findings=frozenset({SOURCE_OP_01}),
                terminal_context=terminal_package_context(CONTRACT),
            )
        self.assertEqual(fake.reads, [])

        original = self.full_machine().pointers
        subject = CONTRACT.DeliveryPhaseMachine(
            pointers=original,
            target_cards=CARDS,
            target_findings=frozenset({FULL_OPENING_CR}),
            terminal_context=terminal_package_context(CONTRACT),
            requires_closing_reaudit=True,
        )
        self.assertIsNot(subject.pointers, original)
        original_open = subject.pointers.global_open_set
        original_floor = subject.pointers.severity_floor
        object.__setattr__(
            original,
            "global_open_set",
            frozenset({FULL_OPENING_CR, "docs/audits/foreign.md#CR-01"}),
        )
        object.__setattr__(original, "severity_floor", CONTRACT.SeverityFloor.LOW)
        self.assertEqual(subject.pointers.global_open_set, original_open)
        self.assertEqual(subject.pointers.severity_floor, original_floor)
        self.assertEqual(subject.severity_floor, CONTRACT.SeverityFloor.MEDIUM)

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

        effect_a_guide = "docs/impl-guides/effect-a-guide.md"
        effect_a_cards = frozenset(
            {f"{effect_a_guide}#IMPL-01", f"{effect_a_guide}#IMPL-02"}
        )
        admit_effect_guide(
            subject,
            guide=effect_a_guide,
            target_cards=effect_a_cards,
            invocation_interface_cards=CARDS,
        )
        admit_and_accept_implementation(
            subject,
            implementation(IMPL_2, 2, effect_a_cards, guide=effect_a_guide),
        )
        subject.accept_verification(
            verification(
                report=VERIFY_2,
                implementation_report=IMPL_2,
                implementation_order=2,
                previous=None,
                outcomes=dict.fromkeys(effect_a_cards, "verified"),
                guide=effect_a_guide,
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
        effect_a2_guide = "docs/impl-guides/effect-a2-guide.md"
        effect_a2_cards = frozenset(
            {f"{effect_a2_guide}#IMPL-01", f"{effect_a2_guide}#IMPL-02"}
        )
        admit_effect_guide(
            subject,
            guide=effect_a2_guide,
            target_cards=effect_a2_cards,
            invocation_interface_cards=CARDS,
        )
        admit_and_accept_implementation(
            subject,
            implementation(impl_3, 3, effect_a2_cards, guide=effect_a2_guide),
        )
        subject.accept_verification(
            verification(
                report=verify_3,
                implementation_report=impl_3,
                implementation_order=3,
                previous=None,
                outcomes=dict.fromkeys(effect_a2_cards, "verified"),
                guide=effect_a2_guide,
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
        effect_b_guide = "docs/impl-guides/effect-b-guide.md"
        effect_b_cards = frozenset(
            {f"{effect_b_guide}#IMPL-01", f"{effect_b_guide}#IMPL-02"}
        )
        admit_effect_guide(
            subject,
            guide=effect_b_guide,
            target_cards=effect_b_cards,
            invocation_interface_cards=CARDS,
        )
        admit_and_accept_implementation(
            subject,
            implementation(impl_4, 4, effect_b_cards, guide=effect_b_guide),
        )
        subject.accept_verification(
            verification(
                report=verify_4,
                implementation_report=impl_4,
                implementation_order=4,
                previous=None,
                outcomes=dict.fromkeys(effect_b_cards, "verified"),
                guide=effect_b_guide,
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

    def test_full_pipeline_cannot_succeed_before_clean_closing_reaudit(
        self,
    ) -> None:
        subject = self.full_machine()
        self.make_clean(subject)
        subject.begin_next_outcome(VERIFY_1)
        subject.finish_outcome(
            outcome_report="docs/audits/outcome-source-20260808-1210.md",
            emitted_effect_refs=(),
        )
        with self.assertRaisesRegex(
            CONTRACT.TransitionViolation, "closing fresh re-audit"
        ):
            subject.declare_success()

        report = "docs/audits/code-review-report-v9.md"
        below_floor = f"{report}#CR-09"
        snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=subject.pointers.global_open_set,
            current_open=frozenset({below_floor}),
            target_subset=frozenset(),
        )
        self.assertIsNone(
            subject.accept_full_reaudit(
                report=report,
                report_refs=frozenset({below_floor}),
                fresh_cr_severities=fresh_cr_severities(
                    below_floor,
                    severity=CONTRACT.FindingSeverity.LOW,
                ),
                snapshot=snapshot,
                entering_ref_accounting=entering_accounting(below_floor),
            )
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.SUCCESS)
        self.assertEqual(subject.closing_reaudit_report, report)
        self.assertEqual(subject.pointers.global_open_set, frozenset({below_floor}))

    def test_full_reaudit_target_creates_new_guide_and_preserves_cycle_bound(
        self,
    ) -> None:
        subject = self.full_machine()
        self.make_clean(subject)
        subject.begin_next_outcome(VERIFY_1)
        subject.finish_outcome(
            outcome_report="docs/audits/outcome-source-20260808-1210.md",
            emitted_effect_refs=(),
        )

        report = "docs/audits/code-review-report-v9.md"
        target = f"{report}#CR-01"
        below_floor = f"{report}#CR-02"
        next_guide = "docs/impl-guides/code-review-report-v9-impl-guide.md"
        next_card = f"{next_guide}#IMPL-01"
        snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=subject.pointers.global_open_set,
            current_open=frozenset({target, below_floor}),
            target_subset=frozenset({target}),
        )
        self.assertIsNone(
            subject.accept_full_reaudit(
                report=report,
                report_refs=frozenset({target, below_floor}),
                fresh_cr_severities=(
                    CONTRACT.FreshCRSeverity(
                        ref=target,
                        severity=CONTRACT.FindingSeverity.MEDIUM,
                    ),
                    CONTRACT.FreshCRSeverity(
                        ref=below_floor,
                        severity=CONTRACT.FindingSeverity.LOW,
                    ),
                ),
                snapshot=snapshot,
                entering_ref_accounting=entering_accounting(target, below_floor),
                guide=next_guide,
                target_cards=frozenset({next_card}),
                guide_source_reports=frozenset({report}),
                card_sources={next_card: frozenset({target})},
            )
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.IMPLEMENT)
        self.assertEqual(subject.pointers.current_guide, next_guide)
        self.assertEqual(subject.pointers.root_sources, (report,))
        self.assertEqual(subject.pointers.delivery_round, 1)

        next_impl = "docs/impl-guides/redo-impl-report-20260808-1212.md"
        next_verify = "docs/impl-guides/redo-verify-report-20260808-1213.md"
        evidence = CONTRACT.ImplementationEvidence(
            report=next_impl,
            guide=next_guide,
            order=2,
            attempted_cards=frozenset({next_card}),
            feedback_verification=None,
        )
        admit_and_accept_implementation(subject, evidence)
        subject.accept_verification(
            CONTRACT.VerificationEvidence(
                report=next_verify,
                guide=next_guide,
                implementation_report=next_impl,
                implementation_order=2,
                previous_verification_report=None,
                outcomes={next_card: "verified"},
                target_open_ivs={},
                global_checks=CHECKS,
            )
        )
        record_target_closed(
            subject,
            iteration=3,
            remaining_global=frozenset({below_floor}),
        )
        subject.enter_outcome()
        self.assertEqual(subject.begin_next_outcome(next_verify), report)
        subject.finish_outcome(
            outcome_report="docs/audits/outcome-redo-20260808-1214.md",
            emitted_effect_refs=(),
        )
        self.assertEqual(subject.pointers.delivery_round, 2)

        closing = "docs/audits/code-review-report-v10.md"
        closing_snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=4,
            previous_open=subject.pointers.global_open_set,
            current_open=frozenset({below_floor}),
            target_subset=frozenset(),
        )
        self.assertIsNone(
            subject.accept_full_reaudit(
                report=closing,
                report_refs=frozenset(),
                fresh_cr_severities=(),
                snapshot=closing_snapshot,
            )
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.SUCCESS)
        self.assertEqual(subject.closing_reaudit_report, closing)

    def test_full_reaudit_scope_exception_rejects_simultaneous_outside_ref(
        self,
    ) -> None:
        subject = self.full_machine()
        self.make_clean(subject)
        subject.begin_next_outcome(VERIFY_1)
        subject.finish_outcome(
            outcome_report="docs/audits/outcome-source-20260808-1210.md",
            emitted_effect_refs=(),
        )
        report = "docs/audits/code-review-report-v9.md"
        target = f"{report}#CR-01"
        outside = "docs/audits/unrelated.md#OP-01"
        snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=subject.pointers.global_open_set,
            current_open=frozenset({target, outside}),
            target_subset=frozenset({target}),
        )
        handover = subject.accept_full_reaudit(
            report=report,
            report_refs=frozenset({target}),
            fresh_cr_severities=fresh_cr_severities(target),
            snapshot=snapshot,
            entering_ref_accounting=entering_accounting(target, outside),
        )
        self.assertIsNotNone(handover)
        assert handover is not None
        self.assertEqual(handover.stop_reason, CONTRACT.StopReason.SCOPE_GATE)
        self.assertEqual(subject.phase, CONTRACT.Phase.BLOCKED)
        self.assertEqual(handover.snapshot, subject.pointers)
        self.assertEqual(subject._last_ledger_iteration, 2)
        self.assertEqual(handover.snapshot.global_entered, frozenset({target, outside}))
        self.assertEqual(handover.snapshot.target_subset, frozenset({target}))
        self.assertIn(outside, handover.snapshot.global_open_set)
        self.assertIn(outside, handover.triggering_evidence)

    def test_full_reaudit_rejects_report_ref_missing_from_ledger_atomically(
        self,
    ) -> None:
        """A fresh CR already in O(n-1) is not an entered closing-audit ref."""

        report = "docs/audits/code-review-report-v9.md"
        target = f"{report}#CR-01"
        subject = self.full_machine_with_prior(target)
        self.drain_full_outcomes(
            subject,
            remaining_global=frozenset({target}),
        )
        snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=subject.pointers.global_open_set,
            current_open=frozenset({target}),
            target_subset=frozenset({target}),
        )
        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation,
            "every ref from the fresh full re-audit must enter",
        ):
            subject.accept_full_reaudit(
                report=report,
                report_refs=frozenset({target}),
                fresh_cr_severities=fresh_cr_severities(target),
                snapshot=snapshot,
                entering_ref_accounting=(),
            )
        self.assertEqual(subject.__dict__, state_before)

    def test_full_reaudit_rejects_stale_report_reused_guide_and_wrong_handoff_source(
        self,
    ) -> None:
        def drained() -> object:
            subject = self.full_machine()
            self.make_clean(subject)
            subject.begin_next_outcome(VERIFY_1)
            subject.finish_outcome(
                outcome_report="docs/audits/outcome-source-20260808-1210.md",
                emitted_effect_refs=(),
            )
            return subject

        stale = drained()
        stale_snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=stale.pointers.global_open_set,
            current_open=frozenset(),
            target_subset=frozenset(),
        )
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "next immutable code-review version"
        ):
            stale.accept_full_reaudit(
                report=FULL_OPENING,
                report_refs=frozenset(),
                fresh_cr_severities=(),
                snapshot=stale_snapshot,
            )

        report = "docs/audits/code-review-report-v9.md"
        target = f"{report}#CR-01"
        for label, guide, sources, message in (
            (
                "reused-guide",
                GUIDE,
                frozenset({report}),
                "require a new guide",
            ),
            (
                "wrong-handoff-source",
                "docs/impl-guides/code-review-report-v9-impl-guide.md",
                frozenset({FULL_OPENING}),
                "Handoff sources must equal",
            ),
        ):
            with self.subTest(label=label):
                subject = drained()
                card = f"{guide}#IMPL-01"
                snapshot = CONTRACT.IterationSnapshot.derive(
                    iteration=2,
                    previous_open=subject.pointers.global_open_set,
                    current_open=frozenset({target}),
                    target_subset=frozenset({target}),
                )
                with self.assertRaisesRegex(CONTRACT.EvidenceViolation, message):
                    subject.accept_full_reaudit(
                        report=report,
                        report_refs=frozenset({target}),
                        fresh_cr_severities=fresh_cr_severities(target),
                        snapshot=snapshot,
                        entering_ref_accounting=entering_accounting(target),
                        guide=guide,
                        target_cards=frozenset({card}),
                        guide_source_reports=sources,
                        card_sources={card: frozenset({target})},
                    )

    def test_invalid_full_reaudit_guide_is_atomic_and_corrected_retry_is_legal(
        self,
    ) -> None:
        subject = self.full_machine()
        self.make_clean(subject)
        subject.begin_next_outcome(VERIFY_1)
        subject.finish_outcome(
            outcome_report="docs/audits/outcome-source-20260808-1210.md",
            emitted_effect_refs=(),
        )
        report = "docs/audits/code-review-report-v9.md"
        target = f"{report}#CR-01"
        snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=subject.pointers.global_open_set,
            current_open=frozenset({target}),
            target_subset=frozenset({target}),
        )
        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "require a new guide"):
            subject.accept_full_reaudit(
                report=report,
                report_refs=frozenset({target}),
                fresh_cr_severities=fresh_cr_severities(target),
                snapshot=snapshot,
                entering_ref_accounting=entering_accounting(target),
                guide=GUIDE,
                target_cards=frozenset({CARD_A}),
                guide_source_reports=frozenset({report}),
                card_sources={CARD_A: frozenset({target})},
            )
        self.assertEqual(subject.__dict__, state_before)
        self.assertEqual(subject._last_ledger_iteration, 1)

        next_guide = "docs/impl-guides/code-review-report-v9-impl-guide.md"
        next_card = f"{next_guide}#IMPL-01"
        self.assertIsNone(
            subject.accept_full_reaudit(
                report=report,
                report_refs=frozenset({target}),
                fresh_cr_severities=fresh_cr_severities(target),
                snapshot=snapshot,
                entering_ref_accounting=entering_accounting(target),
                guide=next_guide,
                target_cards=frozenset({next_card}),
                guide_source_reports=frozenset({report}),
                card_sources={next_card: frozenset({target})},
            )
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.IMPLEMENT)
        self.assertEqual(subject.pointers.current_guide, next_guide)

    def test_full_reaudit_linked_prior_open_recurrence_blocks_before_implementation(
        self,
    ) -> None:
        prior = f"{FULL_OPENING}#CR-02"
        subject = CONTRACT.DeliveryPhaseMachine(
            pointers=CONTRACT.PhasePointers(
                entry_projection=None,
                root_sources=(FULL_OPENING,),
                work_source=FULL_OPENING,
                effect_source=None,
                closure_guide=GUIDE,
                current_guide=GUIDE,
                outcome_pending=(FULL_OPENING,),
                invocation_interface_cards=CARDS,
                target_open_refs=frozenset({FULL_OPENING_CR}),
                global_open_set=frozenset({FULL_OPENING_CR, prior}),
                target_subset=frozenset({FULL_OPENING_CR}),
                severity_floor=CONTRACT.SeverityFloor.MEDIUM,
            ),
            target_cards=CARDS,
            target_findings=frozenset({FULL_OPENING_CR}),
            terminal_context=terminal_package_context(CONTRACT),
            requires_closing_reaudit=True,
        )
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        subject.accept_verification(
            verification(
                report=VERIFY_1,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "verified"},
            )
        )
        record_target_closed(subject, remaining_global=frozenset({prior}))
        subject.enter_outcome()
        subject.begin_next_outcome(VERIFY_1)
        subject.finish_outcome(
            outcome_report="docs/audits/outcome-source-20260808-1210.md",
            emitted_effect_refs=(),
        )

        report = "docs/audits/code-review-report-v9.md"
        target = f"{report}#CR-01"
        next_guide = "docs/impl-guides/code-review-report-v9-impl-guide.md"
        next_card = f"{next_guide}#IMPL-01"
        snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=subject.pointers.global_open_set,
            current_open=frozenset({prior, target}),
            target_subset=frozenset({target}),
        )
        target_accounting = (
            CONTRACT.EnteringRefAccounting(
                ref=target,
                subject="failed-payment retry",
                prior_cycle_count=1,
                current_cycle_cost=1,
            ),
        )
        recurrence_link = CONTRACT.PriorOpenRecurrenceLink(
            current_ref=target,
            prior_ref=prior,
            subject="failed-payment retry",
        )
        legacy_only_card = f"{next_guide}#IMPL-02"
        with self.assertRaisesRegex(
            CONTRACT.ScopeViolation, "every full re-audit card must source"
        ):
            subject.accept_full_reaudit(
                report=report,
                report_refs=frozenset({target}),
                fresh_cr_severities=fresh_cr_severities(target),
                snapshot=snapshot,
                entering_ref_accounting=target_accounting,
                guide=next_guide,
                target_cards=frozenset({next_card, legacy_only_card}),
                guide_source_reports=frozenset({report}),
                prior_open_ref_accounting=(
                    CONTRACT.PriorOpenRefAccounting(
                        ref=prior,
                        subject="failed-payment retry",
                    ),
                ),
                prior_open_recurrence_links=(recurrence_link,),
                card_sources={
                    next_card: frozenset({target}),
                    legacy_only_card: frozenset({prior}),
                },
            )
        handover = subject.accept_full_reaudit(
            report=report,
            report_refs=frozenset({target}),
            fresh_cr_severities=fresh_cr_severities(target),
            snapshot=snapshot,
            entering_ref_accounting=target_accounting,
            guide=next_guide,
            target_cards=frozenset({next_card}),
            guide_source_reports=frozenset({report}),
            prior_open_ref_accounting=(
                CONTRACT.PriorOpenRefAccounting(
                    ref=prior,
                    subject="failed-payment retry",
                ),
            ),
            prior_open_recurrence_links=(recurrence_link,),
            card_sources={next_card: frozenset({target, prior})},
        )
        self.assertIsNotNone(handover)
        assert handover is not None
        self.assertEqual(handover.stop_reason, CONTRACT.StopReason.RECURRENCE)
        self.assertEqual(subject.phase, CONTRACT.Phase.BLOCKED)
        self.assertEqual(subject.pointers.global_open_set, frozenset({prior, target}))
        with self.assertRaises(CONTRACT.TransitionViolation):
            subject.begin_implementation_attempt(
                guide=next_guide,
                attempted_cards=frozenset({next_card}),
            )
        with self.assertRaises(CONTRACT.TransitionViolation):
            subject.declare_success()

    def test_full_reaudit_rejects_omitted_same_subject_prior_open_recurrence(
        self,
    ) -> None:
        """The source LCR's exact recurrence regression remains directly runnable."""

        prior = f"{FULL_OPENING}#CR-02"
        subject = self.full_machine_with_prior(prior)
        self.drain_full_outcomes(
            subject,
            remaining_global=frozenset({prior}),
        )
        report = "docs/audits/code-review-report-v9.md"
        target = f"{report}#CR-01"
        guide = "docs/impl-guides/code-review-report-v9-impl-guide.md"
        card = f"{guide}#IMPL-01"
        snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=subject.pointers.global_open_set,
            current_open=frozenset({prior, target}),
            target_subset=frozenset({target}),
        )
        target_accounting = (
            CONTRACT.EnteringRefAccounting(
                ref=target,
                subject="persisted defect",
                prior_cycle_count=1,
                current_cycle_cost=1,
            ),
        )
        prior_accounting = (
            CONTRACT.PriorOpenRefAccounting(
                ref=prior,
                subject="persisted defect",
            ),
        )
        evidence = {
            "report": report,
            "report_refs": frozenset({target}),
            "fresh_cr_severities": fresh_cr_severities(target),
            "snapshot": snapshot,
            "entering_ref_accounting": target_accounting,
            "guide": guide,
            "target_cards": frozenset({card}),
            "guide_source_reports": frozenset({report}),
            "prior_open_ref_accounting": prior_accounting,
            "card_sources": {card: frozenset({target, prior})},
        }
        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation,
            "recurrence links must exhaustively cover",
        ):
            subject.accept_full_reaudit(
                **evidence,
                prior_open_recurrence_links=(),
            )
        self.assertEqual(subject.__dict__, state_before)

        link = CONTRACT.PriorOpenRecurrenceLink(
            current_ref=target,
            prior_ref=prior,
            subject="persisted defect",
        )
        handover = subject.accept_full_reaudit(
            **evidence,
            prior_open_recurrence_links=(link,),
        )
        self.assertIsNotNone(handover)
        assert handover is not None
        self.assertEqual(handover.stop_reason, CONTRACT.StopReason.RECURRENCE)
        self.assertEqual(handover.snapshot, subject.pointers)
        self.assertEqual(subject.phase, CONTRACT.Phase.BLOCKED)

    def test_record_iteration_rejects_snapshot_not_derived_from_stored_open_set(
        self,
    ) -> None:
        subject = machine()
        entered = f"{VERIFY_1}#IV-01"
        current = frozenset({SOURCE_OP_01, entered})
        forged = CONTRACT.IterationSnapshot.derive(
            iteration=1,
            previous_open=frozenset(),
            current_open=current,
            target_subset=current,
        )
        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "derive from stored O.n-1."
        ):
            subject.record_iteration(
                forged,
                entering_ref_accounting=entering_accounting(SOURCE_OP_01, entered),
            )
        self.assertEqual(subject.__dict__, state_before)

        corrected = CONTRACT.IterationSnapshot.derive(
            iteration=1,
            previous_open=subject.pointers.global_open_set,
            current_open=current,
            target_subset=current,
        )
        self.assertIsNone(
            subject.record_iteration(
                corrected,
                entering_ref_accounting=entering_accounting(entered),
            )
        )

    def test_snapshot_boundaries_reject_stateful_fakes_atomically_then_retry(
        self,
    ) -> None:
        recorded = machine()
        entered = f"{VERIFY_1}#IV-01"
        real_record_snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=1,
            previous_open=recorded.pointers.global_open_set,
            current_open=frozenset({SOURCE_OP_01, entered}),
            target_subset=frozenset({SOURCE_OP_01, entered}),
        )
        forged_record_snapshot = StatefulAttributeSnapshot(
            iteration=1,
            initial_open_set=real_record_snapshot.open_set,
            later_open_set=frozenset(
                {SOURCE_OP_01, entered, "docs/audits/foreign.md#OP-01"}
            ),
            left=real_record_snapshot.left,
            entered=real_record_snapshot.entered,
            target_subset=real_record_snapshot.target_subset,
        )
        state_before = copy.deepcopy(recorded.__dict__)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "exact IterationSnapshot"
        ):
            recorded.record_iteration(
                forged_record_snapshot,
                entering_ref_accounting=entering_accounting(entered),
            )
        self.assertEqual(forged_record_snapshot.reads, [])
        self.assertEqual(recorded.__dict__, state_before)
        self.assertIsNone(
            recorded.record_iteration(
                real_record_snapshot,
                entering_ref_accounting=entering_accounting(entered),
            )
        )
        self.assertEqual(
            recorded.pointers.global_open_set, real_record_snapshot.open_set
        )

        subject = self.full_machine()
        self.drain_full_outcomes(subject)
        report = "docs/audits/code-review-report-v9.md"
        target = f"{report}#CR-01"
        guide = "docs/impl-guides/code-review-report-v9-impl-guide.md"
        card = f"{guide}#IMPL-01"
        real_full_snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=subject.pointers.global_open_set,
            current_open=frozenset({target}),
            target_subset=frozenset({target}),
        )
        forged_full_snapshot = StatefulAttributeSnapshot(
            iteration=2,
            initial_open_set=real_full_snapshot.open_set,
            later_open_set=frozenset({target, "docs/audits/foreign.md#OP-01"}),
            left=real_full_snapshot.left,
            entered=real_full_snapshot.entered,
            target_subset=real_full_snapshot.target_subset,
        )
        evidence = {
            "report": report,
            "report_refs": frozenset({target}),
            "fresh_cr_severities": fresh_cr_severities(target),
            "snapshot": forged_full_snapshot,
            "entering_ref_accounting": entering_accounting(target),
            "guide": guide,
            "target_cards": frozenset({card}),
            "guide_source_reports": frozenset({report}),
            "card_sources": {card: frozenset({target})},
        }
        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "exact IterationSnapshot"
        ):
            subject.accept_full_reaudit(**evidence)
        self.assertEqual(forged_full_snapshot.reads, [])
        self.assertEqual(subject.__dict__, state_before)

        evidence["snapshot"] = real_full_snapshot
        self.assertIsNone(subject.accept_full_reaudit(**evidence))
        self.assertEqual(subject.phase, CONTRACT.Phase.IMPLEMENT)
        self.assertEqual(subject.pointers.global_open_set, frozenset({target}))

    def test_full_reaudit_rejects_snapshot_whose_delta_does_not_match_stored_open_set(
        self,
    ) -> None:
        prior = "docs/audits/code-review-report-v7.md#CR-09"
        subject = self.full_machine_with_prior(prior)
        self.drain_full_outcomes(subject, remaining_global=frozenset({prior}))
        report = "docs/audits/code-review-report-v9.md"
        target = f"{report}#CR-01"
        guide = "docs/impl-guides/code-review-report-v9-impl-guide.md"
        card = f"{guide}#IMPL-01"
        forged = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=frozenset({prior}),
            current_open=frozenset({target}),
            target_subset=frozenset({target}),
        )
        # A phantom departure: `left` names a ref O(n-1) never held. The
        # reconstruction absorbs it — `(O(n-1) - left) | entered` is still
        # `{target}` — so the digest check is satisfied and this snapshot
        # reaches the delta check, which is the one this test is about.
        object.__setattr__(
            forged, "left", frozenset({prior, "docs/audits/phantom.md#CR-99"})
        )
        target_accounting = (
            CONTRACT.EnteringRefAccounting(
                ref=target,
                subject="fresh target",
                prior_cycle_count=0,
                current_cycle_cost=1,
            ),
        )
        prior_accounting = (
            CONTRACT.PriorOpenRefAccounting(ref=prior, subject="unrelated legacy"),
        )
        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "derive from stored O.n-1."
        ):
            subject.accept_full_reaudit(
                report=report,
                report_refs=frozenset({target}),
                fresh_cr_severities=fresh_cr_severities(target),
                snapshot=forged,
                entering_ref_accounting=target_accounting,
                guide=guide,
                target_cards=frozenset({card}),
                guide_source_reports=frozenset({report}),
                prior_open_ref_accounting=prior_accounting,
                card_sources={card: frozenset({target})},
            )
        self.assertEqual(subject.__dict__, state_before)

        corrected = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=subject.pointers.global_open_set,
            current_open=frozenset({target}),
            target_subset=frozenset({target}),
        )
        self.assertIsNone(
            subject.accept_full_reaudit(
                report=report,
                report_refs=frozenset({target}),
                fresh_cr_severities=fresh_cr_severities(target),
                snapshot=corrected,
                entering_ref_accounting=target_accounting,
                guide=guide,
                target_cards=frozenset({card}),
                guide_source_reports=frozenset({report}),
                prior_open_ref_accounting=prior_accounting,
                card_sources={card: frozenset({target})},
            )
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.IMPLEMENT)
        self.assertEqual(subject.pointers.global_left, frozenset({prior}))

    def test_full_reaudit_normalises_subject_identity_before_recurrence_linking(
        self,
    ) -> None:
        prior = "docs/audits/code-review-report-v7.md#CR-09"
        subject = self.full_machine_with_prior(prior)
        self.drain_full_outcomes(subject, remaining_global=frozenset({prior}))
        report = "docs/audits/code-review-report-v9.md"
        target = f"{report}#CR-01"
        guide = "docs/impl-guides/code-review-report-v9-impl-guide.md"
        card = f"{guide}#IMPL-01"
        snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=subject.pointers.global_open_set,
            current_open=frozenset({prior, target}),
            target_subset=frozenset({target}),
        )
        target_accounting = (
            CONTRACT.EnteringRefAccounting(
                ref=target,
                subject="\u00a0same\tpersisted\n defect  ",
                prior_cycle_count=1,
                current_cycle_cost=1,
            ),
        )
        prior_accounting = (
            CONTRACT.PriorOpenRefAccounting(
                ref=prior,
                subject="same\u00a0 persisted  defect\n",
            ),
        )
        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "exhaustively cover"):
            subject.accept_full_reaudit(
                report=report,
                report_refs=frozenset({target}),
                fresh_cr_severities=fresh_cr_severities(target),
                snapshot=snapshot,
                entering_ref_accounting=target_accounting,
                guide=guide,
                target_cards=frozenset({card}),
                guide_source_reports=frozenset({report}),
                prior_open_ref_accounting=prior_accounting,
                card_sources={card: frozenset({target})},
            )
        self.assertEqual(subject.__dict__, state_before)
        with self.assertRaises(CONTRACT.TransitionViolation):
            subject.begin_implementation_attempt(
                guide=guide,
                attempted_cards=frozenset({card}),
            )
        with self.assertRaises(CONTRACT.TransitionViolation):
            subject.declare_success()

        link = CONTRACT.PriorOpenRecurrenceLink(
            current_ref=target,
            prior_ref=prior,
            subject="same  persisted\tdefect",
        )
        self.assertEqual(target_accounting[0].subject, "same persisted defect")
        self.assertEqual(prior_accounting[0].subject, "same persisted defect")
        self.assertEqual(link.subject, "same persisted defect")
        handover = subject.accept_full_reaudit(
            report=report,
            report_refs=frozenset({target}),
            fresh_cr_severities=fresh_cr_severities(target),
            snapshot=snapshot,
            entering_ref_accounting=target_accounting,
            guide=guide,
            target_cards=frozenset({card}),
            guide_source_reports=frozenset({report}),
            prior_open_ref_accounting=prior_accounting,
            prior_open_recurrence_links=(link,),
            card_sources={card: frozenset({target, prior})},
        )
        self.assertIsNotNone(handover)
        assert handover is not None
        self.assertEqual(handover.stop_reason, CONTRACT.StopReason.RECURRENCE)
        self.assertEqual(subject.phase, CONTRACT.Phase.BLOCKED)

    def test_full_reaudit_rejects_forged_recurrence_rows_atomically_then_blocks(
        self,
    ) -> None:
        prior = "docs/audits/code-review-report-v7.md#CR-09"
        subject = self.full_machine_with_prior(prior)
        self.drain_full_outcomes(subject, remaining_global=frozenset({prior}))
        report = "docs/audits/code-review-report-v9.md"
        target = f"{report}#CR-01"
        guide = "docs/impl-guides/code-review-report-v9-impl-guide.md"
        card = f"{guide}#IMPL-01"
        snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=subject.pointers.global_open_set,
            current_open=frozenset({prior, target}),
            target_subset=frozenset({target}),
        )
        entering = (
            CONTRACT.EnteringRefAccounting(
                ref=target,
                subject="same persisted defect",
                prior_cycle_count=1,
                current_cycle_cost=1,
            ),
        )
        prior_rows = (
            CONTRACT.PriorOpenRefAccounting(
                ref=prior,
                subject="same persisted defect",
            ),
        )
        links = (
            CONTRACT.PriorOpenRecurrenceLink(
                current_ref=target,
                prior_ref=prior,
                subject="same persisted defect",
            ),
        )
        evidence = {
            "report": report,
            "report_refs": frozenset({target}),
            "fresh_cr_severities": fresh_cr_severities(target),
            "snapshot": snapshot,
            "entering_ref_accounting": entering,
            "guide": guide,
            "target_cards": frozenset({card}),
            "guide_source_reports": frozenset({report}),
            "prior_open_ref_accounting": prior_rows,
            "prior_open_recurrence_links": links,
            "card_sources": {card: frozenset({target, prior})},
        }
        forged_cases = (
            (
                "entering row",
                "entering_ref_accounting",
                (
                    types.SimpleNamespace(
                        ref=target,
                        subject="same persisted defect ",
                        prior_cycle_count=1,
                        current_cycle_cost=1,
                    ),
                ),
                "exact EnteringRefAccounting rows",
            ),
            (
                "prior-open row",
                "prior_open_ref_accounting",
                (
                    types.SimpleNamespace(
                        ref=prior,
                        subject="same persisted defect ",
                    ),
                ),
                "exact PriorOpenRefAccounting rows",
            ),
            (
                "recurrence link",
                "prior_open_recurrence_links",
                (
                    types.SimpleNamespace(
                        current_ref=target,
                        prior_ref=prior,
                        subject="same persisted defect ",
                    ),
                ),
                "exact PriorOpenRecurrenceLink rows",
            ),
        )
        for label, field, forged_rows, message in forged_cases:
            with self.subTest(row=label):
                state_before = copy.deepcopy(subject.__dict__)
                forged_evidence = dict(evidence)
                forged_evidence[field] = forged_rows
                with self.assertRaisesRegex(CONTRACT.EvidenceViolation, message):
                    subject.accept_full_reaudit(**forged_evidence)
                self.assertEqual(subject.__dict__, state_before)

        handover = subject.accept_full_reaudit(**evidence)
        self.assertIsNotNone(handover)
        assert handover is not None
        self.assertEqual(handover.stop_reason, CONTRACT.StopReason.RECURRENCE)
        self.assertEqual(subject.phase, CONTRACT.Phase.BLOCKED)

    def test_full_reaudit_rejects_fresh_v10_directly_after_v8_atomically(
        self,
    ) -> None:
        subject = self.full_machine()
        self.drain_full_outcomes(subject)
        snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=subject.pointers.global_open_set,
            current_open=frozenset(),
            target_subset=frozenset(),
        )
        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "next immutable code-review version"
        ):
            subject.accept_full_reaudit(
                report="docs/audits/code-review-report-v10.md",
                report_refs=frozenset(),
                fresh_cr_severities=(),
                snapshot=snapshot,
            )
        self.assertEqual(subject.__dict__, state_before)

        self.assertIsNone(
            subject.accept_full_reaudit(
                report="docs/audits/code-review-report-v9.md",
                report_refs=frozenset(),
                fresh_cr_severities=(),
                snapshot=snapshot,
            )
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.SUCCESS)

    def test_full_reaudit_recurrence_and_stall_commit_terminal_snapshots(self) -> None:
        report = "docs/audits/code-review-report-v9.md"
        target = f"{report}#CR-01"

        recurrence = self.full_machine()
        self.drain_full_outcomes(recurrence)
        recurrence_snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=recurrence.pointers.global_open_set,
            current_open=frozenset({target}),
            target_subset=frozenset({target}),
        )
        recurrence_accounting = (
            CONTRACT.EnteringRefAccounting(
                ref=target,
                subject="recurring defect",
                prior_cycle_count=1,
                current_cycle_cost=1,
            ),
        )
        recurrence_handover = recurrence.accept_full_reaudit(
            report=report,
            report_refs=frozenset({target}),
            fresh_cr_severities=fresh_cr_severities(target),
            snapshot=recurrence_snapshot,
            entering_ref_accounting=recurrence_accounting,
            recurrence_refs=frozenset({target}),
        )
        self.assertIsNotNone(recurrence_handover)
        assert recurrence_handover is not None
        self.assertEqual(
            recurrence_handover.stop_reason, CONTRACT.StopReason.RECURRENCE
        )
        self.assertEqual(recurrence_handover.snapshot, recurrence.pointers)
        self.assertEqual(recurrence.pointers.global_entered, frozenset({target}))
        frozen_recurrence = recurrence.blocked_handover
        with self.assertRaises(CONTRACT.TransitionViolation):
            recurrence.accept_full_reaudit(
                report=report,
                report_refs=frozenset({target}),
                fresh_cr_severities=fresh_cr_severities(target),
                snapshot=recurrence_snapshot,
                entering_ref_accounting=recurrence_accounting,
            )
        self.assertEqual(recurrence.blocked_handover, frozen_recurrence)

        stall = self.full_machine()
        self.drain_full_outcomes(stall)
        first_empty_left = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=stall.pointers.global_open_set,
            current_open=stall.pointers.global_open_set,
            target_subset=frozenset(),
        )
        self.assertIsNone(stall.record_iteration(first_empty_left))
        stall_snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=3,
            previous_open=stall.pointers.global_open_set,
            current_open=frozenset({target}),
            target_subset=frozenset({target}),
        )
        stall_handover = stall.accept_full_reaudit(
            report=report,
            report_refs=frozenset({target}),
            fresh_cr_severities=fresh_cr_severities(target),
            snapshot=stall_snapshot,
            entering_ref_accounting=entering_accounting(target),
        )
        self.assertIsNotNone(stall_handover)
        assert stall_handover is not None
        self.assertEqual(stall_handover.stop_reason, CONTRACT.StopReason.STALL)
        self.assertEqual(stall_handover.snapshot, stall.pointers)
        self.assertEqual(stall.pointers.global_entered, frozenset({target}))
        self.assertEqual(stall._last_ledger_iteration, 3)

    def test_full_reaudit_rejects_non_entering_recurrence_refs_atomically(
        self,
    ) -> None:
        subject = self.full_machine()
        self.drain_full_outcomes(subject)
        report = "docs/audits/code-review-report-v9.md"
        target = f"{report}#CR-01"
        guide = "docs/impl-guides/code-review-report-v9-impl-guide.md"
        card = f"{guide}#IMPL-01"
        snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=subject.pointers.global_open_set,
            current_open=frozenset({target}),
            target_subset=frozenset({target}),
        )
        evidence = {
            "report": report,
            "report_refs": frozenset({target}),
            "fresh_cr_severities": fresh_cr_severities(target),
            "snapshot": snapshot,
            "entering_ref_accounting": entering_accounting(target),
            "guide": guide,
            "target_cards": frozenset({card}),
            "guide_source_reports": frozenset({report}),
            "card_sources": {card: frozenset({target})},
        }
        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "recurrence refs must be entering refs"
        ):
            subject.accept_full_reaudit(
                **evidence,
                recurrence_refs=frozenset({FULL_OPENING_CR}),
            )
        self.assertEqual(subject.__dict__, state_before)

        self.assertIsNone(subject.accept_full_reaudit(**evidence))
        self.assertEqual(subject.phase, CONTRACT.Phase.IMPLEMENT)

    def test_full_reaudit_invalid_recurrence_link_matrix_is_atomic_and_retryable(
        self,
    ) -> None:
        prior = "docs/audits/code-review-report-v7.md#CR-09"
        foreign = "docs/audits/code-review-report-v7.md#CR-77"
        report = "docs/audits/code-review-report-v9.md"
        target = f"{report}#CR-01"
        other_target = f"{report}#CR-02"
        guide = "docs/impl-guides/code-review-report-v9-impl-guide.md"
        card = f"{guide}#IMPL-01"
        other_card = f"{guide}#IMPL-02"
        legacy_only_card = f"{guide}#IMPL-03"
        target_accounting = (
            CONTRACT.EnteringRefAccounting(
                ref=target,
                subject="persisted defect",
                prior_cycle_count=1,
                current_cycle_cost=1,
            ),
            CONTRACT.EnteringRefAccounting(
                ref=other_target,
                subject="new defect",
                prior_cycle_count=0,
                current_cycle_cost=1,
            ),
        )
        prior_row = CONTRACT.PriorOpenRefAccounting(
            ref=prior,
            subject="persisted defect",
        )
        correct_link = CONTRACT.PriorOpenRecurrenceLink(
            current_ref=target,
            prior_ref=prior,
            subject="persisted defect",
        )
        correct_cards = frozenset({card, other_card})
        correct_sources = {
            card: frozenset({target, prior}),
            other_card: frozenset({other_target}),
        }
        cases = (
            (
                "missing-prior-accounting",
                {"prior_open_ref_accounting": ()},
                CONTRACT.EvidenceViolation,
                "cover every CR",
            ),
            (
                "duplicate-prior-accounting",
                {"prior_open_ref_accounting": (prior_row, prior_row)},
                CONTRACT.EvidenceViolation,
                "must be unique",
            ),
            (
                "foreign-prior-accounting",
                {
                    "prior_open_ref_accounting": (
                        prior_row,
                        CONTRACT.PriorOpenRefAccounting(
                            ref=foreign,
                            subject="persisted defect",
                        ),
                    )
                },
                CONTRACT.EvidenceViolation,
                "cover every CR",
            ),
            (
                "omitted-link",
                {"prior_open_recurrence_links": ()},
                CONTRACT.EvidenceViolation,
                "exhaustively cover",
            ),
            (
                "non-open-prior-link",
                {
                    "prior_open_recurrence_links": (
                        CONTRACT.PriorOpenRecurrenceLink(
                            current_ref=target,
                            prior_ref=foreign,
                            subject="persisted defect",
                        ),
                    )
                },
                CONTRACT.ScopeViolation,
                "bind open prior",
            ),
            (
                "subject-mismatch",
                {
                    "prior_open_recurrence_links": (
                        CONTRACT.PriorOpenRecurrenceLink(
                            current_ref=target,
                            prior_ref=prior,
                            subject="new defect",
                        ),
                    )
                },
                CONTRACT.ScopeViolation,
                "same accounted subject",
            ),
            (
                "duplicate-link",
                {"prior_open_recurrence_links": (correct_link, correct_link)},
                CONTRACT.EvidenceViolation,
                "links must be unique",
            ),
            (
                "linked-prior-omitted-from-cards",
                {
                    "card_sources": {
                        card: frozenset({target}),
                        other_card: frozenset({other_target}),
                    }
                },
                CONTRACT.EvidenceViolation,
                "share a card-source row",
            ),
            (
                "prior-paired-with-wrong-fresh-target",
                {
                    "card_sources": {
                        card: frozenset({target}),
                        other_card: frozenset({other_target, prior}),
                    }
                },
                CONTRACT.ScopeViolation,
                "linked fresh same-subject target",
            ),
            (
                "undeclared-card-source",
                {
                    "card_sources": {
                        card: frozenset({target, prior, foreign}),
                        other_card: frozenset({other_target}),
                    }
                },
                CONTRACT.ScopeViolation,
                "may source only fresh targets",
            ),
            (
                "fresh-target-unplanned",
                {
                    "card_sources": {
                        card: frozenset({target, prior}),
                        other_card: frozenset({target}),
                    }
                },
                CONTRACT.EvidenceViolation,
                "plan every target",
            ),
            (
                "legacy-only-card",
                {
                    "target_cards": frozenset({card, other_card, legacy_only_card}),
                    "card_sources": {
                        card: frozenset({target, prior}),
                        other_card: frozenset({other_target}),
                        legacy_only_card: frozenset({prior}),
                    },
                },
                CONTRACT.ScopeViolation,
                "must source at least one fresh target",
            ),
            (
                "foreign-interface-card",
                {
                    "invocation_interface_cards": frozenset(
                        {"docs/impl-guides/foreign-guide.md#IMPL-01"}
                    )
                },
                CONTRACT.ScopeViolation,
                "interface cards must belong",
            ),
        )

        for label, overrides, error_type, message in cases:
            with self.subTest(label=label):
                subject = self.full_machine_with_prior(prior)
                self.drain_full_outcomes(
                    subject,
                    remaining_global=frozenset({prior}),
                )
                snapshot = CONTRACT.IterationSnapshot.derive(
                    iteration=2,
                    previous_open=subject.pointers.global_open_set,
                    current_open=frozenset({prior, target, other_target}),
                    target_subset=frozenset({target, other_target}),
                )
                evidence = {
                    "report": report,
                    "report_refs": frozenset({target, other_target}),
                    "fresh_cr_severities": fresh_cr_severities(target, other_target),
                    "snapshot": snapshot,
                    "entering_ref_accounting": target_accounting,
                    "guide": guide,
                    "target_cards": correct_cards,
                    "guide_source_reports": frozenset({report}),
                    "prior_open_ref_accounting": (prior_row,),
                    "prior_open_recurrence_links": (correct_link,),
                    "card_sources": correct_sources,
                }
                evidence.update(overrides)
                state_before = copy.deepcopy(subject.__dict__)
                with self.assertRaisesRegex(error_type, message):
                    subject.accept_full_reaudit(**evidence)
                self.assertEqual(subject.__dict__, state_before)

                handover = subject.accept_full_reaudit(
                    report=report,
                    report_refs=frozenset({target, other_target}),
                    fresh_cr_severities=fresh_cr_severities(target, other_target),
                    snapshot=snapshot,
                    entering_ref_accounting=target_accounting,
                    guide=guide,
                    target_cards=correct_cards,
                    guide_source_reports=frozenset({report}),
                    prior_open_ref_accounting=(prior_row,),
                    prior_open_recurrence_links=(correct_link,),
                    card_sources=correct_sources,
                )
                self.assertIsNotNone(handover)
                assert handover is not None
                self.assertEqual(handover.stop_reason, CONTRACT.StopReason.RECURRENCE)
                self.assertEqual(subject.phase, CONTRACT.Phase.BLOCKED)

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

    def test_two_global_empty_left_observations_block_automatically_with_handover(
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
        self.assertEqual(handover.snapshot.delivery_round, 0)
        for pointer in MANDATORY_PHASE_FIELDS:
            self.assertIn(f"{pointer}:", rendered)

    def test_multi_wave_guide_keeps_one_delivery_round_across_ledger_observations(
        self,
    ) -> None:
        subject = machine()
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        previous = frozenset({SOURCE_OP_01})
        for iteration in range(1, 6):
            entered = (
                f"docs/impl-guides/guide-wave-{iteration}-verify-report-20260808-12"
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
            self.assertIsNone(handover)
            self.assertEqual(subject.pointers.delivery_round, 1)

    def test_fifth_eff_attempt_can_outcome_and_sixth_attempt_blocks_with_ledger_cost(
        self,
    ) -> None:
        subject = machine()
        self.assertIsNone(
            admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        )
        subject.accept_verification(
            verification(
                report=VERIFY_1,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "verified"},
            )
        )
        record_target_closed(subject, iteration=1)
        subject.enter_outcome()
        self.assertEqual(subject.begin_next_outcome(VERIFY_1), SOURCE)

        previous_outcome = "docs/audits/outcome-round-1.md"
        next_effect = f"{previous_outcome}#EFF-01"
        subject.finish_outcome(
            outcome_report=previous_outcome,
            emitted_effect_refs=(next_effect,),
            entering_ref_accounting=(
                CONTRACT.EnteringRefAccounting(
                    ref=next_effect,
                    subject="bounded delivery effect",
                    prior_cycle_count=0,
                    current_cycle_cost=1,
                ),
            ),
        )

        for delivery_round in range(2, 6):
            guide = f"docs/impl-guides/bound-round-{delivery_round}-guide.md"
            card = f"{guide}#IMPL-01"
            implementation_report = (
                "docs/impl-guides/"
                f"bound-round-{delivery_round}-impl-report-20260808-12"
                f"{delivery_round:02d}.md"
            )
            verification_report = (
                "docs/impl-guides/"
                f"bound-round-{delivery_round}-verify-report-20260808-12"
                f"{delivery_round:02d}.md"
            )
            self.assertIsNone(
                admit_effect_guide(
                    subject,
                    guide=guide,
                    target_cards=frozenset({card}),
                    invocation_interface_cards=frozenset(),
                )
            )
            self.assertEqual(subject.pointers.delivery_round, delivery_round - 1)
            self.assertIsNone(
                admit_and_accept_implementation(
                    subject,
                    CONTRACT.ImplementationEvidence(
                        report=implementation_report,
                        guide=guide,
                        order=1,
                        attempted_cards=frozenset({card}),
                    ),
                )
            )
            self.assertEqual(subject.pointers.delivery_round, delivery_round)
            subject.accept_verification(
                CONTRACT.VerificationEvidence(
                    report=verification_report,
                    guide=guide,
                    implementation_report=implementation_report,
                    implementation_order=1,
                    previous_verification_report=None,
                    outcomes={card: "verified"},
                    target_open_ivs={},
                    global_checks=CHECKS,
                )
            )
            record_target_closed(subject, iteration=delivery_round)
            subject.enter_outcome()
            if delivery_round == 5:
                self.assertEqual(subject.pointers.delivery_round, 5)
                self.assertEqual(subject.phase, CONTRACT.Phase.OUTCOME)
            self.assertEqual(
                subject.begin_next_outcome(verification_report), previous_outcome
            )

            previous_outcome = f"docs/audits/outcome-round-{delivery_round}.md"
            next_effect = f"{previous_outcome}#EFF-01"
            subject.finish_outcome(
                outcome_report=previous_outcome,
                emitted_effect_refs=(next_effect,),
                entering_ref_accounting=(
                    CONTRACT.EnteringRefAccounting(
                        ref=next_effect,
                        subject="bounded delivery effect",
                        prior_cycle_count=delivery_round - 1,
                        current_cycle_cost=delivery_round,
                    ),
                ),
            )

        sixth_guide = "docs/impl-guides/bound-round-6-guide.md"
        sixth_card = f"{sixth_guide}#IMPL-01"
        self.assertIsNone(
            admit_effect_guide(
                subject,
                guide=sixth_guide,
                target_cards=frozenset({sixth_card}),
                invocation_interface_cards=frozenset(),
            )
        )
        handover = subject.begin_implementation_attempt(
            guide="not-a-guide",
            attempted_cards=frozenset(),
        )

        self.assertIsNotNone(handover)
        assert handover is not None
        self.assertEqual(handover.stop_reason, CONTRACT.StopReason.BOUND)
        self.assertEqual(handover.phase_at_stop, CONTRACT.Phase.IMPLEMENT)
        self.assertEqual(handover.snapshot.delivery_round, 5)
        self.assertIsNone(handover.snapshot.pending_implementation_attempt)
        self.assertEqual(
            handover.snapshot.entering_ref_accounting,
            (
                CONTRACT.EnteringRefAccounting(
                    ref=next_effect,
                    subject="bounded delivery effect",
                    prior_cycle_count=4,
                    current_cycle_cost=5,
                ),
            ),
        )
        self.assertIn("5 completed implementation", handover.triggering_evidence)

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
            terminal_context=terminal_package_context(CONTRACT),
        )
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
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

    def test_stalled_outcome_refuses_to_finish_and_cannot_launder_into_success(
        self,
    ) -> None:
        """A terminator fired mid-outcome must not be laundered into success.

        Reproduces the exact defect: an outcome is begun, a global stall fires
        and blocks the machine, yet ``outcomes.current_source`` is still set.
        Before the guard, ``finish_outcome`` would complete anyway and set
        ``Phase.EFFECT_PLAN``, overwriting ``Phase.BLOCKED``; ``declare_success``
        would then see a non-``BLOCKED`` phase and let the stop through.
        """

        subject = machine()
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        subject.accept_verification(
            verification(
                report=VERIFY_1,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "verified"},
            )
        )
        record_target_closed(subject, iteration=1)
        subject.enter_outcome()
        self.assertEqual(subject.begin_next_outcome(VERIFY_1), SOURCE)

        empty = subject.pointers.global_open_set
        self.assertEqual(empty, frozenset())
        first_quiet = CONTRACT.IterationSnapshot.derive(
            iteration=2,
            previous_open=empty,
            current_open=empty,
            target_subset=frozenset(),
        )
        self.assertIsNone(subject.record_iteration(first_quiet))
        second_quiet = CONTRACT.IterationSnapshot.derive(
            iteration=3,
            previous_open=empty,
            current_open=empty,
            target_subset=frozenset(),
        )
        handover = subject.record_iteration(second_quiet)
        self.assertIsNotNone(handover)
        assert handover is not None
        self.assertEqual(handover.stop_reason, CONTRACT.StopReason.STALL)
        self.assertEqual(subject.phase, CONTRACT.Phase.BLOCKED)
        self.assertEqual(subject.terminal_reason, CONTRACT.StopReason.STALL)
        self.assertIsNotNone(subject.outcomes.current_source)

        # Half one: the outcome begun before the stall must not be allowed to
        # finish on the now-terminal machine.
        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(CONTRACT.TransitionViolation, "already terminal"):
            subject.finish_outcome(
                outcome_report="docs/audits/outcome-source-20260808-1210.md",
                emitted_effect_refs=(),
            )
        self.assertEqual(subject.__dict__, state_before)
        self.assertEqual(subject.phase, CONTRACT.Phase.BLOCKED)
        self.assertIsNotNone(subject.outcomes.current_source)

        # Half two: even if some future path mutated ``phase`` away from
        # BLOCKED while the terminator stayed fired -- exactly what the
        # pre-fix ``finish_outcome`` did by setting ``Phase.EFFECT_PLAN`` --
        # ``declare_success`` must still refuse, because it now gates on
        # ``terminal_reason`` rather than on the phase label.
        subject.phase = CONTRACT.Phase.EFFECT_PLAN
        with self.assertRaisesRegex(CONTRACT.TransitionViolation, "never success"):
            subject.declare_success()


class SevenSourceForwardDeliveryTests(unittest.TestCase):
    """A real seven-ref delivery: two roots, then branch-local EFF replacement."""

    def make_machine(self) -> object:
        return CONTRACT.DeliveryPhaseMachine(
            pointers=CONTRACT.PhasePointers(
                entry_projection=FORWARD_ENTRY_PROJECTION,
                root_sources=(FORWARD_ROOT_A, FORWARD_ROOT_B),
                work_source=FORWARD_ENTRY_PROJECTION,
                effect_source=None,
                closure_guide=FORWARD_GUIDE,
                current_guide=FORWARD_GUIDE,
                outcome_pending=(FORWARD_ROOT_A, FORWARD_ROOT_B),
                invocation_interface_cards=FORWARD_INTERFACE_CARDS,
                target_open_refs=FORWARD_TARGET_REFS,
                global_open_set=FORWARD_TARGET_REFS,
                target_subset=FORWARD_TARGET_REFS,
            ),
            target_cards=FORWARD_INITIAL_CARDS,
            target_findings=FORWARD_TARGET_REFS,
            terminal_context=terminal_package_context(
                CONTRACT, first_guide=FORWARD_GUIDE
            ),
        )

    def close_effect_branch(
        self,
        subject: object,
        *,
        guide: str,
        card: str,
        implementation_report: str,
        verification_report: str,
        order: int,
        iteration: int,
        remaining_open: frozenset[str],
    ) -> None:
        admit_effect_guide(
            subject,
            guide=guide,
            target_cards=frozenset({card}),
            invocation_interface_cards=FORWARD_INTERFACE_CARDS,
        )
        admit_and_accept_implementation(
            subject,
            CONTRACT.ImplementationEvidence(
                report=implementation_report,
                guide=guide,
                order=order,
                attempted_cards=frozenset({card}),
            ),
        )
        self.assertIsNone(
            subject.accept_verification(
                CONTRACT.VerificationEvidence(
                    report=verification_report,
                    guide=guide,
                    implementation_report=implementation_report,
                    implementation_order=order,
                    previous_verification_report=None,
                    outcomes={card: "verified"},
                    target_open_ivs={},
                    global_checks=CHECKS,
                )
            )
        )
        previous_open = subject.pointers.global_open_set
        self.assertIsNone(
            subject.record_iteration(
                CONTRACT.IterationSnapshot.derive(
                    iteration=iteration,
                    previous_open=previous_open,
                    current_open=remaining_open,
                    target_subset=remaining_open,
                )
            )
        )
        subject.enter_outcome()

    def test_exact_seven_ref_forward_chain_keeps_roots_separate_and_drains_branches(
        self,
    ) -> None:
        subject = self.make_machine()
        self.assertEqual(len(FORWARD_TARGET_REFS), 7)
        self.assertEqual(subject.pointers.work_source, FORWARD_ENTRY_PROJECTION)
        self.assertNotIn(FORWARD_ENTRY_PROJECTION, subject.pointers.root_sources)
        self.assertIsNone(subject.pointers.effect_source)
        self.assertFalse(
            CONTRACT.invocation_interface_gate_open(
                interface_cards=FORWARD_INTERFACE_CARDS,
                independently_verified_cards=frozenset(),
                phase_contract_tests_green=True,
            )
        )

        repair_card = f"{FORWARD_GUIDE}#IMPL-07"
        admit_and_accept_implementation(
            subject,
            CONTRACT.ImplementationEvidence(
                report=FORWARD_INITIAL_IMPL,
                guide=FORWARD_GUIDE,
                order=1,
                attempted_cards=FORWARD_INITIAL_CARDS,
            ),
        )
        self.assertIsNone(
            subject.accept_verification(
                CONTRACT.VerificationEvidence(
                    report=FORWARD_INITIAL_VERIFY,
                    guide=FORWARD_GUIDE,
                    implementation_report=FORWARD_INITIAL_IMPL,
                    implementation_order=1,
                    previous_verification_report=None,
                    outcomes={
                        card: "partial" if card == repair_card else "verified"
                        for card in FORWARD_INITIAL_CARDS
                    },
                    target_open_ivs={},
                    global_checks=CHECKS,
                )
            )
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertEqual(
            subject.required_implementation_cards(), frozenset({repair_card})
        )
        bootstrap_repair = CONTRACT.plan_implementation_invocation(
            route=CONTRACT.ImplementationRoute.REPAIR,
            guide=FORWARD_GUIDE,
            repair_cards=frozenset({repair_card}),
            verification_feedback=FORWARD_INITIAL_VERIFY,
            interface_gate_open=False,
        )
        self.assertEqual(
            bootstrap_repair.prelude,
            f"Verification feedback: {FORWARD_INITIAL_VERIFY}",
        )
        self.assertEqual(
            bootstrap_repair.command, f"/start-impl {FORWARD_GUIDE} IMPL-07"
        )
        bootstrap_verify = CONTRACT.plan_verification_invocation(
            route=CONTRACT.VerificationRoute.SELECTIVE_REPAIR,
            guide=FORWARD_GUIDE,
            implementation_report=FORWARD_REPAIR_IMPL,
            implementation_order=2,
            chain_head_implementation_order=1,
            interface_gate_open=False,
        )
        self.assertEqual(
            bootstrap_verify.prelude,
            f"Implementation report under test: {FORWARD_REPAIR_IMPL}",
        )
        self.assertEqual(bootstrap_verify.command, f"/impl-verify {FORWARD_GUIDE}")
        admit_and_accept_implementation(
            subject,
            CONTRACT.ImplementationEvidence(
                report=FORWARD_REPAIR_IMPL,
                guide=FORWARD_GUIDE,
                order=2,
                attempted_cards=frozenset({repair_card}),
                feedback_verification=FORWARD_INITIAL_VERIFY,
            ),
        )
        self.assertIsNone(
            subject.accept_verification(
                CONTRACT.VerificationEvidence(
                    report=FORWARD_REPAIR_VERIFY,
                    guide=FORWARD_GUIDE,
                    implementation_report=FORWARD_REPAIR_IMPL,
                    implementation_order=2,
                    previous_verification_report=FORWARD_INITIAL_VERIFY,
                    outcomes={
                        card: "verified" if card == repair_card else "not checked"
                        for card in FORWARD_INITIAL_CARDS
                    },
                    target_open_ivs={},
                    global_checks=CHECKS,
                )
            )
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_CLEAN)
        self.assertTrue(
            all(
                outcome is CONTRACT.CardOutcome.VERIFIED
                for outcome in subject.cumulative_outcomes.values()
            )
        )
        initial_open = subject.pointers.global_open_set
        self.assertIsNone(
            subject.record_iteration(
                CONTRACT.IterationSnapshot.derive(
                    iteration=1,
                    previous_open=initial_open,
                    current_open=frozenset(),
                    target_subset=frozenset(),
                )
            )
        )
        subject.enter_outcome()

        outcome_a = "docs/audits/outcome-review-forward-root-a.md"
        outcome_b = "docs/audits/outcome-review-forward-root-b.md"
        effect_a = f"{outcome_a}#EFF-01"
        effect_b = f"{outcome_b}#EFF-01"
        self.assertEqual(
            subject.begin_next_outcome(FORWARD_REPAIR_VERIFY), FORWARD_ROOT_A
        )
        subject.finish_outcome(
            outcome_report=outcome_a,
            emitted_effect_refs=(effect_a,),
            entering_ref_accounting=entering_accounting(effect_a),
        )
        self.assertEqual(
            subject.begin_next_outcome(FORWARD_REPAIR_VERIFY), FORWARD_ROOT_B
        )
        subject.finish_outcome(
            outcome_report=outcome_b,
            emitted_effect_refs=(effect_b,),
            entering_ref_accounting=entering_accounting(effect_b),
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.EFFECT_PLAN)
        self.assertEqual(subject.pointers.effect_source, outcome_a)
        self.assertEqual(
            [
                (batch.branch_origin, batch.source_report)
                for batch in subject.outcomes.effect_pending
            ],
            [(FORWARD_ROOT_A, outcome_a), (FORWARD_ROOT_B, outcome_b)],
        )

        effect_a_guide = "docs/impl-guides/forward-effect-a-guide.md"
        effect_a_card = f"{effect_a_guide}#IMPL-01"
        effect_a_impl = "docs/impl-guides/forward-effect-a-impl-report-20260808-1304.md"
        effect_a_verify = (
            "docs/impl-guides/forward-effect-a-verify-report-20260808-1305.md"
        )
        self.close_effect_branch(
            subject,
            guide=effect_a_guide,
            card=effect_a_card,
            implementation_report=effect_a_impl,
            verification_report=effect_a_verify,
            order=3,
            iteration=2,
            remaining_open=frozenset({effect_b}),
        )
        self.assertEqual(subject.begin_next_outcome(effect_a_verify), outcome_a)
        outcome_a2 = "docs/audits/outcome-review-forward-root-a2.md"
        effect_a2 = f"{outcome_a2}#EFF-01"
        subject.finish_outcome(
            outcome_report=outcome_a2,
            emitted_effect_refs=(effect_a2,),
            entering_ref_accounting=(
                CONTRACT.EnteringRefAccounting(
                    ref=effect_a2,
                    subject="forward root A unresolved effect",
                    prior_cycle_count=1,
                    current_cycle_cost=2,
                ),
            ),
        )
        self.assertEqual(subject.pointers.effect_source, outcome_a2)
        self.assertEqual(
            [
                (batch.branch_origin, batch.source_report)
                for batch in subject.outcomes.effect_pending
            ],
            [(FORWARD_ROOT_A, outcome_a2), (FORWARD_ROOT_B, outcome_b)],
        )

        effect_a2_guide = "docs/impl-guides/forward-effect-a2-guide.md"
        effect_a2_card = f"{effect_a2_guide}#IMPL-01"
        effect_a2_impl = (
            "docs/impl-guides/forward-effect-a2-impl-report-20260808-1306.md"
        )
        effect_a2_verify = (
            "docs/impl-guides/forward-effect-a2-verify-report-20260808-1307.md"
        )
        self.close_effect_branch(
            subject,
            guide=effect_a2_guide,
            card=effect_a2_card,
            implementation_report=effect_a2_impl,
            verification_report=effect_a2_verify,
            order=4,
            iteration=3,
            remaining_open=frozenset({effect_b}),
        )
        self.assertEqual(subject.begin_next_outcome(effect_a2_verify), outcome_a2)
        subject.finish_outcome(
            outcome_report="docs/audits/outcome-review-forward-root-a-achieved.md",
            emitted_effect_refs=(),
        )

        effect_b_guide = "docs/impl-guides/forward-effect-b-guide.md"
        effect_b_card = f"{effect_b_guide}#IMPL-01"
        effect_b_impl = "docs/impl-guides/forward-effect-b-impl-report-20260808-1308.md"
        effect_b_verify = (
            "docs/impl-guides/forward-effect-b-verify-report-20260808-1309.md"
        )
        self.close_effect_branch(
            subject,
            guide=effect_b_guide,
            card=effect_b_card,
            implementation_report=effect_b_impl,
            verification_report=effect_b_verify,
            order=5,
            iteration=4,
            remaining_open=frozenset(),
        )
        self.assertEqual(subject.begin_next_outcome(effect_b_verify), outcome_b)
        subject.finish_outcome(
            outcome_report="docs/audits/outcome-review-forward-root-b-achieved.md",
            emitted_effect_refs=(),
        )
        subject.declare_success()

        self.assertEqual(subject.phase, CONTRACT.Phase.SUCCESS)
        self.assertTrue(subject.outcomes.empty)
        self.assertEqual(subject.pointers.target_open_refs, frozenset())
        self.assertEqual(subject.pointers.delivery_round, 5)

    def test_foreign_entering_ref_stops_the_fixed_seven_ref_scope(self) -> None:
        subject = self.make_machine()
        foreign = "docs/audits/legacy-backlog.md#CR-99"
        snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=1,
            previous_open=FORWARD_TARGET_REFS,
            current_open=FORWARD_TARGET_REFS | frozenset({foreign}),
            target_subset=FORWARD_TARGET_REFS,
        )
        handover = subject.record_iteration(
            snapshot,
            entering_ref_accounting=(
                CONTRACT.EnteringRefAccounting(
                    ref=foreign,
                    subject="foreign legacy backlog",
                    prior_cycle_count=0,
                    current_cycle_cost=1,
                ),
            ),
        )
        self.assertIsNotNone(handover)
        assert handover is not None
        self.assertEqual(handover.stop_reason, CONTRACT.StopReason.SCOPE_GATE)
        self.assertEqual(subject.phase, CONTRACT.Phase.BLOCKED)
        self.assertIn(foreign, handover.snapshot.global_open_set)
        self.assertNotIn(foreign, handover.snapshot.target_subset)

    def test_a_declared_outside_entering_ref_owes_no_accounting_or_gate(
        self,
    ) -> None:
        subject = self.make_machine()
        foreign = "docs/audits/legacy-backlog.md#CR-99"
        snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=1,
            previous_open=FORWARD_TARGET_REFS,
            current_open=FORWARD_TARGET_REFS | frozenset({foreign}),
            target_subset=FORWARD_TARGET_REFS,
        )
        self.assertIsNone(
            subject.record_iteration(snapshot, outside_cycle_refs=frozenset({foreign}))
        )
        self.assertNotEqual(subject.phase, CONTRACT.Phase.BLOCKED)
        self.assertEqual(subject.pointers.global_entered, frozenset({foreign}))
        self.assertEqual(subject.pointers.outside_entered, frozenset({foreign}))
        self.assertEqual(subject.pointers.entering_ref_accounting, ())
        self.assertIn("outside_entered: [" + foreign, subject.pointers.render())
        self.assertNotIn(foreign, subject.terminal_target_lineage)

    def test_a_cycle_ref_cannot_be_declared_outside_the_cycle(self) -> None:
        subject = self.make_machine()
        # A new row of the cycle's own source report is never outside it.
        own = f"{FORWARD_ROOT_A}#OP-09"
        snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=1,
            previous_open=FORWARD_TARGET_REFS,
            current_open=FORWARD_TARGET_REFS | frozenset({own}),
            target_subset=FORWARD_TARGET_REFS,
        )
        with self.assertRaisesRegex(
            CONTRACT.ScopeViolation, "cannot be declared outside it"
        ):
            subject.record_iteration(snapshot, outside_cycle_refs=frozenset({own}))


class ArtifactFreshnessTests(unittest.TestCase):
    """Every delivery artifact has one fresh role inside one phase machine."""

    def test_constructor_rejects_a_path_that_is_both_source_and_guide(self) -> None:
        source_card = f"{SOURCE}#IMPL-01"
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "both source and guide roles"
        ):
            CONTRACT.DeliveryPhaseMachine(
                pointers=CONTRACT.PhasePointers(
                    entry_projection=None,
                    root_sources=(SOURCE,),
                    work_source=SOURCE,
                    effect_source=None,
                    closure_guide=SOURCE,
                    current_guide=SOURCE,
                    outcome_pending=(SOURCE,),
                    invocation_interface_cards=frozenset({source_card}),
                    target_open_refs=frozenset({SOURCE_OP_01}),
                    global_open_set=frozenset({SOURCE_OP_01}),
                    target_subset=frozenset({SOURCE_OP_01}),
                ),
                target_cards=frozenset({source_card}),
                target_findings=frozenset({SOURCE_OP_01}),
                terminal_context=terminal_package_context(CONTRACT, first_guide=SOURCE),
            )

    def _clean_combined_machine(self) -> object:
        helper = OutcomeAndTerminalTests()
        subject = helper.combined_machine()
        helper.make_clean(subject)
        return subject

    def test_outcome_reports_are_fresh_for_each_root_and_role(self) -> None:
        subject = self._clean_combined_machine()
        self.assertEqual(subject.begin_next_outcome(VERIFY_1), SOURCE)

        for collision in (SOURCE, VERIFY_1):
            with self.subTest(collision=collision):
                state_before = copy.deepcopy(subject.__dict__)
                with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "fresh"):
                    subject.finish_outcome(
                        outcome_report=collision,
                        emitted_effect_refs=(),
                    )
                self.assertEqual(subject.__dict__, state_before)

        first_outcome = "docs/audits/outcome-fresh-root-a.md"
        subject.finish_outcome(
            outcome_report=first_outcome,
            emitted_effect_refs=(),
        )
        self.assertEqual(subject.begin_next_outcome(VERIFY_1), SECOND_SOURCE)
        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "fresh"):
            subject.finish_outcome(
                outcome_report=first_outcome,
                emitted_effect_refs=(),
            )
        self.assertEqual(subject.__dict__, state_before)

        subject.finish_outcome(
            outcome_report="docs/audits/outcome-fresh-root-b.md",
            emitted_effect_refs=(),
        )
        subject.declare_success()
        self.assertEqual(subject.phase, CONTRACT.Phase.SUCCESS)

    def test_repair_reports_cannot_reuse_or_self_certify_an_earlier_role(self) -> None:
        subject = machine()
        first_dirty_pass(subject)
        self.assertIsNone(
            subject.begin_implementation_attempt(
                guide=GUIDE,
                attempted_cards=frozenset({CARD_B}),
            )
        )
        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "fresh"):
            subject.accept_implementation(
                implementation(IMPL_1, 2, frozenset({CARD_B}), VERIFY_1)
            )
        self.assertEqual(subject.__dict__, state_before)

        fresh_impl = "docs/impl-guides/guide-impl-report-20260808-1204.md"
        subject.accept_implementation(
            implementation(fresh_impl, 2, frozenset({CARD_B}), VERIFY_1)
        )
        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "fresh"):
            subject.accept_verification(
                verification(
                    report=VERIFY_1,
                    implementation_report=fresh_impl,
                    implementation_order=2,
                    previous=VERIFY_1,
                    outcomes={CARD_A: "not checked", CARD_B: "verified"},
                )
            )
        self.assertEqual(subject.__dict__, state_before)

        subject.accept_verification(
            verification(
                report="docs/impl-guides/guide-verify-report-20260808-1205.md",
                implementation_report=fresh_impl,
                implementation_order=2,
                previous=VERIFY_1,
                outcomes={CARD_A: "not checked", CARD_B: "verified"},
            )
        )
        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_CLEAN)

    def test_one_dual_marker_path_cannot_be_implementation_and_verification(
        self,
    ) -> None:
        subject = machine()
        dual_role_report = (
            "docs/impl-guides/dual-impl-report-20260808-1200-"
            "verify-report-20260808-1201.md"
        )
        admit_and_accept_implementation(
            subject,
            implementation(dual_role_report, 1, CARDS),
        )
        state_before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "fresh"):
            subject.accept_verification(
                verification(
                    report=dual_role_report,
                    implementation_report=dual_role_report,
                    implementation_order=1,
                    previous=None,
                    outcomes={CARD_A: "verified", CARD_B: "verified"},
                )
            )
        self.assertEqual(subject.__dict__, state_before)

    def test_artifact_paths_reject_hash_divergent_string_subclasses(self) -> None:
        class HashDivergentPath(str):
            def __hash__(self) -> int:
                return id(self)

        dual_role_report = HashDivergentPath(
            "docs/impl-guides/dual-impl-report-20260808-1200-"
            "verify-report-20260808-1201.md"
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "exact Markdown path"):
            CONTRACT.ImplementationEvidence(
                report=dual_role_report,
                guide=GUIDE,
                order=1,
                attempted_cards=CARDS,
            )


class TerminalAttestationContractTests(unittest.TestCase):
    GOAL = "docs/impl-guides/guide-goal.md"
    LEDGER = "docs/impl-guides/review-cycle-parent-ledger-20260822-1200.md"
    OUTCOME = "docs/audits/outcome-source-20260808-1210.md"
    HEAD_COMMIT = TERMINAL_HEAD_COMMIT
    GOAL_DIGEST = TERMINAL_GOAL_DIGEST
    LEDGER_DIGEST = "a" * 64
    REPORT_DIGESTS = {
        SOURCE: "b" * 64,
        IMPL_1: "c" * 64,
        VERIFY_1: "d" * 64,
        OUTCOME: "e" * 64,
    }

    def test_normal_construction_freezes_exact_terminal_package_context(self) -> None:
        context = terminal_package_context(CONTRACT)
        subject = machine(terminal_context=context)
        expected = subject.terminal_package_context

        object.__setattr__(context, "goal_sha256", "8" * 64)
        object.__setattr__(context, "business_criterion_ids", ("BC-1",))
        self.assertEqual(subject.terminal_package_context, expected)
        exposed = subject.terminal_package_context
        object.__setattr__(
            exposed,
            "parent_cycle",
            "docs/impl-guides/foreign-parent.md",
        )
        self.assertEqual(subject.terminal_package_context, expected)

        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "exact TerminalPackageContext"
        ):
            machine(terminal_context=types.SimpleNamespace())
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "entry guide"):
            machine(
                terminal_context=replace(
                    terminal_package_context(CONTRACT),
                    entry_guide="docs/impl-guides/foreign-entry.md",
                )
            )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "first guide"):
            machine(
                terminal_context=terminal_package_context(
                    CONTRACT,
                    first_guide="docs/impl-guides/foreign-first.md",
                    entry_guide=GUIDE,
                )
            )

        base = machine().pointers
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "severity floor"):
            CONTRACT.DeliveryPhaseMachine(
                pointers=replace(
                    base,
                    severity_floor=CONTRACT.SeverityFloor.MEDIUM,
                ),
                target_cards=CARDS,
                target_findings=frozenset({SOURCE_OP_01}),
                terminal_context=terminal_package_context(
                    CONTRACT,
                    severity_floor=CONTRACT.SeverityFloor.LOW,
                ),
            )

    def test_standalone_parent_cycle_uses_first_guide_for_ledger_stem(self) -> None:
        context = terminal_package_context(
            CONTRACT,
            parent_cycle=CONTRACT.STANDALONE_PARENT_CYCLE,
        )
        subject = machine(terminal_context=context)
        self.assertEqual(
            subject.terminal_package_context.parent_cycle,
            CONTRACT.STANDALONE_PARENT_CYCLE,
        )

        self.assertEqual(
            CONTRACT._canonical_terminal_ledger_stem(context),
            "guide",
        )

    def test_noncanonical_standalone_parent_cycle_is_still_rejected(self) -> None:
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation,
            "repository-relative Markdown path",
        ):
            terminal_package_context(CONTRACT, parent_cycle="none")

    def protected_owner(
        self,
        subject: object | None = None,
        *,
        package_context: object | None = None,
        admitted_head_commit: str | None = None,
    ) -> object:
        context = (
            package_context
            if package_context is not None
            else (
                subject.terminal_package_context
                if subject is not None
                else terminal_package_context(CONTRACT)
            )
        )
        return CONTRACT.ProtectedPhaseOwner(
            owner_id="verdict-owner:terminal",
            authority="final",
            capability=CONTRACT.TERMINAL_ATTESTATION_CAPABILITY,
            reasoning_tier=(
                "standard" if context.start_profile == "promoted" else "high"
            ),
            start_profile=context.start_profile,
            admitted_head_commit=(
                self.HEAD_COMMIT
                if admitted_head_commit is None
                else admitted_head_commit
            ),
            goal_doc=context.goal_doc,
        )

    def successful_machine(
        self,
        *,
        admit_owner: bool = True,
        terminal_context: object | None = None,
    ) -> object:
        subject = machine(terminal_context=terminal_context)
        helper = OutcomeAndTerminalTests()
        helper.make_clean(subject)
        self.assertEqual(subject.begin_next_outcome(VERIFY_1), SOURCE)
        subject.finish_outcome(
            outcome_report=self.OUTCOME,
            emitted_effect_refs=(),
        )
        subject.declare_success()
        if admit_owner:
            subject.admit_terminal_owner(self.protected_owner(subject))
        return subject

    def test_terminal_owner_admission_is_required_terminal_one_shot_and_copied(
        self,
    ) -> None:
        nonterminal = machine()
        with self.assertRaisesRegex(CONTRACT.TransitionViolation, "SUCCESS or BLOCKED"):
            nonterminal.admit_terminal_owner(self.protected_owner(nonterminal))

        subject = self.successful_machine(admit_owner=False)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "admitted protected"):
            subject.mint_terminal_attestation(self.evidence(subject))

        foreign_goal_owner = replace(
            self.protected_owner(subject),
            goal_doc="docs/impl-guides/foreign-goal.md",
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "package Goal"):
            subject.admit_terminal_owner(foreign_goal_owner)

        package_entry_head = self.HEAD_COMMIT
        final_owner_head = "2" * 40
        self.assertNotEqual(package_entry_head, final_owner_head)
        owner = self.protected_owner(
            subject,
            admitted_head_commit=final_owner_head,
        )
        subject.admit_terminal_owner(owner)
        object.__setattr__(owner, "admitted_head_commit", "3" * 40)
        attestation = subject.mint_terminal_attestation(
            self.evidence(
                subject,
                owner=self.protected_owner(
                    subject,
                    admitted_head_commit=final_owner_head,
                ),
            )
        )
        self.assertEqual(attestation.evidence.head_commit, final_owner_head)
        with self.assertRaisesRegex(CONTRACT.TransitionViolation, "one-shot"):
            subject.admit_terminal_owner(self.protected_owner(subject))

    def evidence(
        self,
        subject: object,
        *,
        report_paths: tuple[str, ...] | None = None,
        report_digests: dict[str, str] | None = None,
        criterion_passed: bool = True,
        gate_results: tuple[bool, bool, bool] = (True, True, True),
        target_open_refs: frozenset[str] | None = None,
        package_context: object | None = None,
        owner: object | None = None,
        ledger_path: str | None = None,
        ledger_digest: str | None = None,
    ) -> object:
        context = (
            package_context
            if package_context is not None
            else subject.terminal_package_context
        )
        digests = report_digests if report_digests is not None else self.REPORT_DIGESTS
        paths = (
            tuple(sorted(report_paths))
            if report_paths is not None
            else tuple(sorted(digests))
        )
        reports = tuple(
            CONTRACT.TerminalArtifactDigest(
                path=path,
                sha256=digests[path],
            )
            for path in paths
        )
        exact_owner = (
            owner
            if owner is not None
            else self.protected_owner(package_context=context)
        )
        exact_ledger_digest = (
            self.LEDGER_DIGEST if ledger_digest is None else ledger_digest
        )
        return CONTRACT.TerminalAttestationEvidence(
            owner=exact_owner,
            package_context=context,
            head_commit=exact_owner.admitted_head_commit,
            business_criteria_source=CONTRACT.TerminalArtifactDigest(
                path=context.goal_doc,
                sha256=context.goal_sha256,
            ),
            ledger=CONTRACT.TerminalArtifactDigest(
                path=self.LEDGER if ledger_path is None else ledger_path,
                sha256=exact_ledger_digest,
            ),
            reports=reports,
            business_criterion_ids=frozenset(context.business_criterion_ids),
            business_criteria=tuple(
                CONTRACT.TerminalCriterionResult(
                    identifier=identifier,
                    passed=(criterion_passed if identifier == "BC-1" else True),
                    evidence_sha256=exact_ledger_digest,
                )
                for identifier in context.business_criterion_ids
            ),
            global_gates=tuple(
                CONTRACT.TerminalGateResult(
                    name=name,
                    passed=passed,
                    evidence_sha256=(
                        digests[VERIFY_1] if VERIFY_1 in paths else exact_ledger_digest
                    ),
                )
                for name, passed in zip(
                    CONTRACT.TERMINAL_GLOBAL_GATE_NAMES,
                    gate_results,
                    strict=True,
                )
            ),
            target_refs=subject.terminal_target_lineage,
            target_open_refs=(
                subject.pointers.target_open_refs
                if target_open_refs is None
                else target_open_refs
            ),
        )

    def test_success_mints_one_frozen_v1_marker_that_only_exact_matches(self) -> None:
        subject = self.successful_machine()
        attestation = subject.mint_terminal_attestation(self.evidence(subject))

        self.assertEqual(
            attestation.version,
            CONTRACT.TERMINAL_ATTESTATION_VERSION,
        )
        self.assertEqual(attestation.state, CONTRACT.Phase.SUCCESS)
        self.assertIsNone(attestation.stop_reason)
        self.assertEqual(attestation.render(), attestation.marker)
        self.assertTrue(
            CONTRACT.match_terminal_attestation(attestation, attestation.marker)
        )
        self.assertFalse(
            CONTRACT.match_terminal_attestation(
                attestation,
                f"{attestation.marker} ",
            )
        )
        self.assertFalse(
            CONTRACT.match_terminal_attestation(
                types.SimpleNamespace(marker=attestation.marker),
                attestation.marker,
            )
        )
        self.assertFalse(
            CONTRACT.match_terminal_attestation(
                object.__new__(CONTRACT.TerminalAttestation),
                attestation.marker,
            )
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "only a terminal"):
            CONTRACT.TerminalAttestation()
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "only a terminal"):
            CONTRACT.TerminalAttestation._mint(
                state=CONTRACT.Phase.SUCCESS,
                stop_reason=None,
                evidence=self.evidence(subject),
                mint_authority=object(),
            )

    def test_terminal_mint_rejects_self_consistent_foreign_package_facts(self) -> None:
        subject = self.successful_machine()
        canonical = subject.terminal_package_context

        foreign_digest_context = replace(canonical, goal_sha256="8" * 64)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "phase-machine package truth"
        ):
            subject.mint_terminal_attestation(
                self.evidence(subject, package_context=foreign_digest_context)
            )

        foreign_head_owner = self.protected_owner(
            subject,
            admitted_head_commit="2" * 40,
        )
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "admitted protected phase owner"
        ):
            subject.mint_terminal_attestation(
                self.evidence(
                    subject,
                    owner=foreign_head_owner,
                )
            )

        foreign_goal_context = terminal_package_context(
            CONTRACT,
            first_guide="docs/impl-guides/foreign-terminal-guide.md",
            entry_guide=GUIDE,
        )
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "admitted protected phase owner"
        ):
            subject.mint_terminal_attestation(
                self.evidence(
                    subject,
                    package_context=foreign_goal_context,
                    owner=self.protected_owner(package_context=foreign_goal_context),
                )
            )

    def test_terminal_mint_rejects_a_self_consistent_trailing_bc_omission(
        self,
    ) -> None:
        package = terminal_package_context(
            CONTRACT,
            business_criterion_ids=("BC-1", "BC-2", "BC-3"),
        )
        subject = self.successful_machine(terminal_context=package)
        truncated = replace(
            subject.terminal_package_context,
            business_criterion_ids=("BC-1", "BC-2"),
        )

        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "phase-machine package truth"
        ):
            subject.mint_terminal_attestation(
                self.evidence(subject, package_context=truncated)
            )

    def test_goal_digest_cannot_stand_in_for_ledger_or_report_evidence(self) -> None:
        subject = self.successful_machine()
        valid = self.evidence(subject)
        goal_only = replace(
            valid.business_criteria[0],
            evidence_sha256=valid.business_criteria_source.sha256,
        )
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "ledger or report digest"
        ):
            replace(
                valid,
                business_criteria=(goal_only, *valid.business_criteria[1:]),
            )

    def test_terminal_ledger_path_is_derived_from_the_parent_cycle(self) -> None:
        subject = self.successful_machine()
        valid = self.evidence(subject)
        for path in (
            "README.md",
            "docs/impl-guides/unrelated-ledger-20260822-1200.md",
            "docs/impl-guides/review-cycle-parent-ledger.md",
        ):
            with (
                self.subTest(path=path),
                self.assertRaisesRegex(
                    CONTRACT.EvidenceViolation,
                    "canonical parent-cycle ledger path",
                ),
            ):
                replace(
                    valid,
                    ledger=replace(valid.ledger, path=path),
                )

    def test_terminal_mint_is_idempotent_only_for_byte_exact_evidence(self) -> None:
        subject = self.successful_machine()
        evidence = self.evidence(subject)
        first = subject.mint_terminal_attestation(evidence)

        self.assertIs(
            subject.mint_terminal_attestation(self.evidence(subject)),
            first,
        )

        changed_digest = "f" * 64
        changed_criteria = tuple(
            replace(result, evidence_sha256=changed_digest)
            for result in evidence.business_criteria
        )
        changed_ledger = replace(evidence.ledger, sha256=changed_digest)
        changed = replace(
            evidence,
            ledger=changed_ledger,
            business_criteria=changed_criteria,
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "already sealed"):
            subject.mint_terminal_attestation(changed)

    def test_goal_handoff_supplies_the_sealed_expected_object_before_transcript_match(
        self,
    ) -> None:
        subject = self.successful_machine()
        attestation = subject.mint_terminal_attestation(self.evidence(subject))
        handoff = CONTRACT.terminal_goal_handoff(
            attestation,
            attestation.marker,
        )

        self.assertIsInstance(handoff, str)
        assert handoff is not None
        self.assertTrue(
            handoff.startswith(f"{CONTRACT.TERMINAL_GOAL_HANDOFF_VERSION}:success:")
        )
        self.assertNotEqual(handoff, attestation.marker)
        self.assertIsNone(
            CONTRACT.terminal_goal_handoff(
                attestation,
                f"{attestation.marker[:-1]}0",
            )
        )
        self.assertIsNone(
            CONTRACT.terminal_goal_handoff(
                types.SimpleNamespace(marker=attestation.marker),
                attestation.marker,
            )
        )
        self.assertIsNone(
            CONTRACT.terminal_goal_handoff(
                attestation,
                attestation.marker,
                required_state=CONTRACT.Phase.BLOCKED,
            )
        )

    def test_nonterminal_or_unprotected_owner_cannot_mint(self) -> None:
        nonterminal = machine()
        partial_evidence = self.evidence(
            nonterminal,
            report_paths=(SOURCE,),
        )
        with self.assertRaisesRegex(CONTRACT.TransitionViolation, "SUCCESS or BLOCKED"):
            nonterminal.mint_terminal_attestation(partial_evidence)

        subject = self.successful_machine()
        for field, mutation, message in (
            ("authority", "evidence-only", "final authority"),
            ("capability", "gate-runner", "protected attestation capability"),
            ("reasoning_tier", "economy", "standard/promoted or a high tier"),
            ("start_profile", "default", "promoted start profile"),
        ):
            with self.subTest(field=field):
                evidence = self.evidence(subject)
                object.__setattr__(evidence.owner, field, mutation)
                with self.assertRaisesRegex(CONTRACT.EvidenceViolation, message):
                    subject.mint_terminal_attestation(evidence)

    def test_terminal_row_shape_rejections_are_executable(self) -> None:
        subject = self.successful_machine()
        valid = self.evidence(subject)
        digest = self.LEDGER_DIGEST
        owner_fields = {
            "owner_id": "verdict-owner:terminal",
            "authority": "final",
            "capability": CONTRACT.TERMINAL_ATTESTATION_CAPABILITY,
            "reasoning_tier": "standard",
            "start_profile": "promoted",
            "admitted_head_commit": self.HEAD_COMMIT,
            "goal_doc": self.GOAL,
        }
        foreign = "docs/audits/foreign-terminal-target.md#OP-01"
        cases = (
            (
                "empty-owner-id",
                lambda: CONTRACT.ProtectedPhaseOwner(
                    **(owner_fields | {"owner_id": ""})
                ),
                "non-empty string",
            ),
            (
                "invalid-owner-profile",
                lambda: CONTRACT.ProtectedPhaseOwner(
                    **(owner_fields | {"start_profile": "economy"})
                ),
                "default or promoted",
            ),
            (
                "invalid-owner-head",
                lambda: CONTRACT.ProtectedPhaseOwner(
                    **(owner_fields | {"admitted_head_commit": "head"})
                ),
                "exact HEAD commit",
            ),
            (
                "invalid-owner-goal",
                lambda: CONTRACT.ProtectedPhaseOwner(
                    **(owner_fields | {"goal_doc": "docs/impl-guides/plan.md"})
                ),
                "active package Goal doc",
            ),
            (
                "invalid-bc-id",
                lambda: CONTRACT.TerminalCriterionResult(
                    identifier="BC-X", passed=True, evidence_sha256=digest
                ),
                "BC-n identity",
            ),
            (
                "invalid-bc-result",
                lambda: CONTRACT.TerminalCriterionResult(
                    identifier="BC-1", passed=1, evidence_sha256=digest
                ),
                "exact bool",
            ),
            (
                "invalid-gate-name",
                lambda: CONTRACT.TerminalGateResult(
                    name="partial regression", passed=True, evidence_sha256=digest
                ),
                "canonical global-gate name",
            ),
            (
                "invalid-gate-result",
                lambda: CONTRACT.TerminalGateResult(
                    name="full regression", passed=1, evidence_sha256=digest
                ),
                "exact bool",
            ),
            (
                "fake-owner-row",
                lambda: replace(valid, owner=types.SimpleNamespace()),
                "exact protected phase-owner",
            ),
            (
                "fake-package-context-row",
                lambda: replace(valid, package_context=types.SimpleNamespace()),
                "exact terminal package context",
            ),
            (
                "fake-goal-row",
                lambda: replace(
                    valid,
                    business_criteria_source=types.SimpleNamespace(),
                ),
                "exact Goal-doc digest",
            ),
            (
                "fake-ledger-row",
                lambda: replace(valid, ledger=types.SimpleNamespace()),
                "immutable ledger digest",
            ),
            (
                "fake-report-row",
                lambda: replace(valid, reports=(types.SimpleNamespace(),)),
                "exact typed rows",
            ),
            (
                "duplicate-report",
                lambda: replace(
                    valid,
                    reports=(valid.reports[0], valid.reports[0]),
                ),
                "duplicate-free",
            ),
            (
                "ledger-report-collision",
                lambda: replace(valid, ledger=valid.reports[0]),
                "distinct from every bound report",
            ),
            (
                "goal-ledger-collision",
                lambda: replace(
                    valid,
                    ledger=CONTRACT.TerminalArtifactDigest(
                        path=self.GOAL,
                        sha256="8" * 64,
                    ),
                ),
                "Goal doc must be distinct",
            ),
            (
                "empty-bc-inventory",
                lambda: replace(
                    valid,
                    business_criterion_ids=frozenset(),
                    business_criteria=(),
                ),
                "at least one business criterion",
            ),
            (
                "non-tuple-bc-results",
                lambda: replace(valid, business_criteria=[]),
                "results must be an exact tuple",
            ),
            (
                "non-tuple-gates",
                lambda: replace(valid, global_gates=[]),
                "global-gate results must be an exact tuple",
            ),
            (
                "open-target-outside-lineage",
                lambda: replace(valid, target_open_refs=frozenset({foreign})),
                "contained in the target proof",
            ),
        )
        for label, action, message in cases:
            with (
                self.subTest(case=label),
                self.assertRaisesRegex(CONTRACT.ContractViolation, message),
            ):
                action()

    def test_missing_report_or_digest_is_rejected_before_mint(self) -> None:
        subject = self.successful_machine()
        missing_known_report = self.evidence(
            subject,
            report_paths=(SOURCE, IMPL_1, self.OUTCOME),
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "exact phase-machine"):
            subject.mint_terminal_attestation(missing_known_report)

        extra_report = "docs/audits/unbound-terminal-report.md"
        valid = self.evidence(subject)
        extra_row = CONTRACT.TerminalArtifactDigest(
            path=extra_report,
            sha256="8" * 64,
        )
        unexpected_report = replace(
            valid,
            reports=tuple(
                sorted(
                    (*valid.reports, extra_row),
                    key=lambda report: report.path,
                )
            ),
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "extra="):
            subject.mint_terminal_attestation(unexpected_report)

        missing_digest = self.evidence(subject)
        object.__setattr__(missing_digest.reports[0], "sha256", "")
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "SHA-256"):
            subject.mint_terminal_attestation(missing_digest)

        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "non-empty"):
            replace(self.evidence(subject), reports=())

    def test_red_bc_red_gate_or_open_target_cannot_attest_success(self) -> None:
        subject = self.successful_machine()
        foreign_target = "docs/audits/foreign-terminal-target.md#OP-01"
        cases = (
            (
                "red-bc",
                self.evidence(subject, criterion_passed=False),
                CONTRACT.EvidenceViolation,
                "every BC",
            ),
            (
                "red-gate",
                self.evidence(subject, gate_results=(True, False, True)),
                CONTRACT.EvidenceViolation,
                "every global gate",
            ),
            (
                "open-target",
                self.evidence(
                    subject,
                    target_open_refs=frozenset({SOURCE_OP_01}),
                ),
                CONTRACT.ScopeViolation,
                "phase machine snapshot",
            ),
            (
                "foreign-target-lineage",
                replace(
                    self.evidence(subject),
                    target_refs=frozenset({foreign_target}),
                ),
                CONTRACT.ScopeViolation,
                "phase-machine lineage",
            ),
        )
        for label, evidence, error, message in cases:
            with self.subTest(case=label), self.assertRaisesRegex(error, message):
                subject.mint_terminal_attestation(evidence)

    def test_bc_and_gate_inventories_are_complete_and_digest_bound(self) -> None:
        subject = self.successful_machine()
        valid = self.evidence(subject)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "canonical path order"):
            replace(valid, reports=tuple(reversed(valid.reports)))
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "canonical BC order"):
            replace(
                valid,
                business_criteria=tuple(reversed(valid.business_criteria)),
            )
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "exact declared inventory"
        ):
            replace(valid, business_criteria=valid.business_criteria[:1])
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "canonical ordered gate set"
        ):
            replace(valid, global_gates=valid.global_gates[:2])
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "frozen package inventory"
        ):
            replace(
                valid,
                business_criterion_ids=frozenset({"BC-1", "BC-3"}),
                business_criteria=(
                    valid.business_criteria[0],
                    CONTRACT.TerminalCriterionResult(
                        identifier="BC-3",
                        passed=True,
                        evidence_sha256=self.LEDGER_DIGEST,
                    ),
                ),
            )
        foreign_digest = CONTRACT.TerminalCriterionResult(
            identifier="BC-1",
            passed=True,
            evidence_sha256="f" * 64,
        )
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "ledger or report digest"
        ):
            replace(
                valid,
                business_criteria=(foreign_digest, valid.business_criteria[1]),
            )

    def test_commit_goal_and_frozen_inventory_mutations_are_revalidated(self) -> None:
        subject = self.successful_machine()
        mutations = (
            (
                "head-commit",
                "head_commit",
                "not-a-commit",
                "40-hex HEAD commit",
            ),
            (
                "bc-inventory-set",
                "business_criterion_ids",
                {"BC-1", "BC-2"},
                "BC inventory frozenset",
            ),
            (
                "target-set",
                "target_refs",
                {SOURCE_OP_01},
                "target proof frozenset",
            ),
            (
                "open-target-list",
                "target_open_refs",
                [],
                "open-target proof frozenset",
            ),
        )
        for label, field, value, message in mutations:
            with (
                self.subTest(mutation=label),
                self.assertRaisesRegex(CONTRACT.EvidenceViolation, message),
            ):
                evidence = self.evidence(subject)
                object.__setattr__(evidence, field, value)
                subject.mint_terminal_attestation(evidence)

        package_inventory_list = self.evidence(subject)
        object.__setattr__(
            package_inventory_list.package_context,
            "business_criterion_ids",
            ["BC-1", "BC-2"],
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "exact tuple"):
            subject.mint_terminal_attestation(package_inventory_list)

        wrong_but_well_formed_targets = replace(
            self.evidence(subject),
            target_refs=frozenset({"docs/audits/foreign.md#OP-99"}),
        )
        with self.assertRaisesRegex(CONTRACT.ScopeViolation, "target proof"):
            subject.mint_terminal_attestation(wrong_but_well_formed_targets)

        wrong_admitted_head = self.evidence(subject)
        object.__setattr__(wrong_admitted_head, "head_commit", "2" * 40)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "admission HEAD"):
            subject.mint_terminal_attestation(wrong_admitted_head)

        wrong_active_goal = self.evidence(subject)
        object.__setattr__(
            wrong_active_goal.business_criteria_source,
            "path",
            "docs/impl-guides/different-package-goal.md",
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "active package Goal"):
            subject.mint_terminal_attestation(wrong_active_goal)

        wrong_goal = self.evidence(subject)
        object.__setattr__(
            wrong_goal.business_criteria_source,
            "path",
            "docs/impl-guides/not-a-plan.md",
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "Goal doc"):
            subject.mint_terminal_attestation(wrong_goal)

    def test_matcher_recomputes_the_marker_after_nested_byte_tampering(self) -> None:
        subject = self.successful_machine()
        attestation = subject.mint_terminal_attestation(self.evidence(subject))
        original_marker = attestation.marker

        object.__setattr__(attestation.evidence.reports[0], "sha256", "f" * 64)

        self.assertFalse(
            CONTRACT.match_terminal_attestation(attestation, original_marker)
        )

    def test_effect_replan_terminal_proof_retains_the_cycle_wide_lineage(self) -> None:
        subject = machine()
        helper = OutcomeAndTerminalTests()
        helper.make_clean(subject)
        root_outcome = "docs/audits/outcome-root-with-effect.md"
        effect_ref = f"{root_outcome}#EFF-01"
        self.assertEqual(subject.begin_next_outcome(VERIFY_1), SOURCE)
        subject.finish_outcome(
            outcome_report=root_outcome,
            emitted_effect_refs=(effect_ref,),
            entering_ref_accounting=entering_accounting(effect_ref),
        )

        effect_guide = "docs/impl-guides/terminal-effect-guide.md"
        effect_card = f"{effect_guide}#IMPL-01"
        effect_cards = frozenset({effect_card})
        admit_effect_guide(
            subject,
            guide=effect_guide,
            target_cards=effect_cards,
            invocation_interface_cards=CARDS,
        )
        admit_and_accept_implementation(
            subject,
            implementation(IMPL_2, 2, effect_cards, guide=effect_guide),
        )
        subject.accept_verification(
            verification(
                report=VERIFY_2,
                implementation_report=IMPL_2,
                implementation_order=2,
                previous=None,
                outcomes={effect_card: "verified"},
                guide=effect_guide,
            )
        )
        record_target_closed(subject, iteration=2)
        subject.enter_outcome()
        self.assertEqual(subject.begin_next_outcome(VERIFY_2), root_outcome)
        achieved = "docs/audits/outcome-effect-achieved.md"
        subject.finish_outcome(outcome_report=achieved, emitted_effect_refs=())
        subject.declare_success()
        subject.admit_terminal_owner(self.protected_owner(subject))

        cycle_targets = frozenset({SOURCE_OP_01, effect_ref})
        self.assertEqual(subject.target_findings, frozenset({effect_ref}))
        self.assertEqual(subject.terminal_target_lineage, cycle_targets)
        report_paths = {
            SOURCE,
            IMPL_1,
            VERIFY_1,
            root_outcome,
            IMPL_2,
            VERIFY_2,
            achieved,
        }
        report_digests = {
            path: f"{number:064x}"
            for number, path in enumerate(sorted(report_paths), start=1)
        }
        attestation = subject.mint_terminal_attestation(
            self.evidence(subject, report_digests=report_digests)
        )

        self.assertEqual(attestation.evidence.target_refs, cycle_targets)
        self.assertEqual(attestation.evidence.target_open_refs, frozenset())
        self.assertEqual(
            len(attestation.evidence.target_refs)
            - len(attestation.evidence.target_open_refs),
            2,
        )

    def test_blocked_attestation_is_exact_and_never_matches_success(self) -> None:
        subject = machine()
        handover = subject.stop(
            CONTRACT.StopReason.OPERATOR_GATE,
            triggering_evidence="operator decision is still required",
            next_action="obtain the operator decision",
        )
        self.assertEqual(handover.cycle_target_refs, frozenset({SOURCE_OP_01}))
        self.assertIn("cycle_target_refs:", handover.render())
        subject.admit_terminal_owner(self.protected_owner(subject))
        evidence = self.evidence(
            subject,
            report_paths=(SOURCE,),
            criterion_passed=False,
            gate_results=(False, False, False),
        )
        attestation = subject.mint_terminal_attestation(evidence)

        self.assertEqual(attestation.state, CONTRACT.Phase.BLOCKED)
        self.assertEqual(
            attestation.stop_reason,
            CONTRACT.StopReason.OPERATOR_GATE,
        )
        self.assertFalse(
            CONTRACT.match_terminal_attestation(attestation, attestation.marker)
        )
        self.assertTrue(
            CONTRACT.match_terminal_attestation(
                attestation,
                attestation.marker,
                required_state=CONTRACT.Phase.BLOCKED,
            )
        )
        wrong_target_proof = replace(
            evidence,
            target_open_refs=frozenset(),
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "already sealed"):
            subject.mint_terminal_attestation(wrong_target_proof)

    def test_blocked_global_gate_binds_the_failed_verification_report(self) -> None:
        subject = machine()
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        handover = subject.accept_verification(
            verification(
                report=VERIFY_1,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "verified"},
                checks=CONTRACT.GlobalChecks(True, False, True),
            )
        )
        self.assertIsNotNone(handover)
        subject.admit_terminal_owner(self.protected_owner(subject))
        evidence = self.evidence(
            subject,
            report_paths=(SOURCE, IMPL_1, VERIFY_1),
            criterion_passed=False,
            gate_results=(True, False, True),
        )

        attestation = subject.mint_terminal_attestation(evidence)

        self.assertEqual(attestation.state, CONTRACT.Phase.BLOCKED)
        self.assertEqual(
            {report.path for report in attestation.evidence.reports},
            {SOURCE, IMPL_1, VERIFY_1},
        )


IV_GUIDE = "docs/impl-guides/target-iv-impl-guide-20260902-1100.md"
SECOND_GUIDE = "docs/impl-guides/second-impl-guide-20260902-1101.md"
THIRD_GUIDE = "docs/impl-guides/third-impl-guide-20260902-1102.md"
SECOND_CARD_A = f"{SECOND_GUIDE}#IMPL-01"
SECOND_IMPL = "docs/impl-guides/second-impl-report-20260902-1103.md"
THIRD_VERIFY = "docs/impl-guides/third-verify-report-20260902-1104.md"


def planned(kind: str, **fields: object) -> object:
    """One declared step, addressed by the transition name the plan prints."""

    return CONTRACT.PlannedStep(kind=CONTRACT.PlannedStepKind(kind), **fields)


def begin_step(guide: str, cards: frozenset[str]) -> object:
    return planned("begin_implementation_attempt", guide=guide, attempted_cards=cards)


def implementation_step(
    report: str,
    order: int,
    cards: frozenset[str],
    feedback: str | None = None,
    *,
    guide: str = GUIDE,
) -> object:
    return planned(
        "accept_implementation",
        evidence=implementation(report, order, cards, feedback, guide=guide),
    )


def verification_step(
    *,
    report: str,
    implementation_report: str,
    implementation_order: int,
    previous: str | None,
    outcomes: dict[str, str],
    guide: str = GUIDE,
) -> object:
    return planned(
        "accept_verification",
        evidence=verification(
            report=report,
            implementation_report=implementation_report,
            implementation_order=implementation_order,
            previous=previous,
            outcomes=outcomes,
            guide=guide,
        ),
    )


CLEAN_OUTCOMES = {CARD_A: "verified", CARD_B: "verified"}
DIRTY_OUTCOMES = {CARD_A: "verified", CARD_B: "failed"}


def admissible_round(outcomes: dict[str, str]) -> tuple[object, ...]:
    """One complete `/start-impl` → report → fresh verification round."""

    return (
        begin_step(GUIDE, CARDS),
        implementation_step(IMPL_1, 1, CARDS),
        verification_step(
            report=VERIFY_1,
            implementation_report=IMPL_1,
            implementation_order=1,
            previous=None,
            outcomes=outcomes,
        ),
    )


class PlanDryRunTests(unittest.TestCase):
    """Replay a proposed multi-admission sequence before its artifacts exist."""

    def test_admissible_sequence_replays_without_any_artifact_on_disk(self) -> None:
        subject = machine()
        for prospective in (GUIDE, IMPL_1, VERIFY_1):
            self.assertFalse((ROOT / prospective).exists(), prospective)
        before_phase = subject.phase
        self.assertIsNone(
            CONTRACT.dry_run_planned_sequence(
                machine=subject, steps=admissible_round(CLEAN_OUTCOMES)
            )
        )
        # The caller owns the machine: an admissible replay leaves it advanced,
        # which is why the contract is a throwaway built for this replay.
        self.assertEqual(before_phase, CONTRACT.Phase.IMPLEMENT)
        self.assertEqual(subject.phase, CONTRACT.Phase.VERIFY_CLEAN)
        self.assertEqual(subject.pointers.delivery_round, 1)

    def test_the_declared_plan_cannot_be_cloned_so_ownership_is_the_contract(
        self,
    ) -> None:
        steps = admissible_round(CLEAN_OUTCOMES)
        with self.assertRaises(TypeError) as raised:
            copy.deepcopy(steps)
        self.assertIn("mappingproxy", str(raised.exception))

    def test_a_second_attempt_on_another_guide_is_refused_at_its_own_index(
        self,
    ) -> None:
        subject = machine()
        steps = admissible_round(DIRTY_OUTCOMES) + (
            begin_step(SECOND_GUIDE, frozenset({CARD_B})),
        )
        refusal = CONTRACT.dry_run_planned_sequence(machine=subject, steps=steps)
        self.assertIsNotNone(refusal)
        self.assertEqual(refusal.step_index, 3)
        self.assertEqual(
            refusal.kind, CONTRACT.PlannedStepKind.BEGIN_IMPLEMENTATION_ATTEMPT
        )
        self.assertEqual(refusal.violation, "EvidenceViolation")
        self.assertEqual(
            refusal.message, "implementation attempt belongs to another guide"
        )
        self.assertIsNone(refusal.stop_reason)
        self.assertIsNone(refusal.triggering_evidence)
        self.assertEqual(
            refusal.render(),
            "step 3 begin_implementation_attempt refused by EvidenceViolation: "
            "implementation attempt belongs to another guide",
        )

    def test_the_keyword_only_parameters_are_exactly_machine_and_steps(self) -> None:
        parameters = inspect.signature(CONTRACT.dry_run_planned_sequence).parameters
        self.assertEqual(tuple(parameters), ("machine", "steps"))
        self.assertEqual(
            {name: parameter.kind for name, parameter in parameters.items()},
            {
                "machine": inspect.Parameter.KEYWORD_ONLY,
                "steps": inspect.Parameter.KEYWORD_ONLY,
            },
        )
        with self.assertRaises(TypeError):
            CONTRACT.dry_run_planned_sequence(
                machine=machine(),
                steps=admissible_round(CLEAN_OUTCOMES),
                verification_chain_head=VERIFY_1,
            )

    def test_more_admissions_than_the_round_bound_return_the_bound_stop(self) -> None:
        subject = machine(round_bound=1)
        steps = admissible_round(DIRTY_OUTCOMES) + (
            begin_step(GUIDE, frozenset({CARD_B})),
        )
        refusal = CONTRACT.dry_run_planned_sequence(machine=subject, steps=steps)
        self.assertIsNotNone(refusal)
        self.assertEqual(refusal.step_index, 3)
        self.assertEqual(refusal.stop_reason, CONTRACT.StopReason.BOUND)
        self.assertIsNone(refusal.violation)
        self.assertIn("delivery round bound reached:", refusal.message)
        self.assertEqual(refusal.triggering_evidence, refusal.message)
        self.assertIn("round bound", refusal.render())

    def test_replay_halts_at_the_first_refusal_and_applies_no_later_step(self) -> None:
        subject = machine()
        probe = planned(
            "accept_target_iv_guide",
            evidence=target_iv_replan_evidence(
                CONTRACT,
                guide=IV_GUIDE,
                source_reports=frozenset({VERIFY_1}),
                card_sources={f"{IV_GUIDE}#IMPL-01": frozenset({f"{VERIFY_1}#IV-01"})},
            ),
            target_cards=frozenset({f"{IV_GUIDE}#IMPL-01"}),
            invocation_interface_cards=frozenset(),
        )
        steps = (
            begin_step(GUIDE, CARDS),
            implementation_step(IMPL_1, 1, CARDS, guide=SECOND_GUIDE),
            probe,
        )
        self.assertIsNone(
            CONTRACT.dry_run_planned_sequence(machine=subject, steps=steps[:1])
        )
        phase_before_index_1 = subject.phase

        subject = machine()
        refusal = CONTRACT.dry_run_planned_sequence(machine=subject, steps=steps)
        self.assertIsNotNone(refusal)
        self.assertEqual(refusal.step_index, 1)
        self.assertEqual(refusal.violation, "EvidenceViolation")
        self.assertEqual(subject.phase, phase_before_index_1)
        self.assertEqual(subject.pointers.current_guide, GUIDE)
        self.assertIsNone(subject.pointers.latest_implementation_report)

    def test_a_repair_naming_an_already_verified_card_is_refused(self) -> None:
        subject = machine()
        steps = admissible_round(DIRTY_OUTCOMES) + (begin_step(GUIDE, CARDS),)
        refusal = CONTRACT.dry_run_planned_sequence(machine=subject, steps=steps)
        self.assertIsNotNone(refusal)
        self.assertEqual(refusal.step_index, 3)
        self.assertEqual(refusal.violation, "ScopeViolation")
        self.assertTrue(
            refusal.message.startswith(
                "implementation attempt must equal the repair selection;"
            ),
            refusal.message,
        )
        self.assertIn(f"expected {sorted(frozenset({CARD_B}))}", refusal.message)
        self.assertIn(f"got {sorted(CARDS)}", refusal.message)

    def test_an_admissible_target_iv_replan_step_moves_the_cursor(self) -> None:
        chain_head = "docs/impl-guides/dirty-verify-report-20260902-1105.md"
        target_iv = f"{chain_head}#IV-01"
        iv_card = f"{IV_GUIDE}#IMPL-01"
        subject = dirty_target_iv_subject(
            CONTRACT, chain_head=chain_head, target_ivs={target_iv: frozenset({CARD_A})}
        )
        step = planned(
            "accept_target_iv_guide",
            evidence=target_iv_replan_evidence(
                CONTRACT,
                guide=IV_GUIDE,
                source_reports=frozenset({chain_head}),
                card_sources={iv_card: frozenset({target_iv})},
            ),
            target_cards=frozenset({iv_card}),
            invocation_interface_cards=frozenset(),
        )
        self.assertIsNone(
            CONTRACT.dry_run_planned_sequence(machine=subject, steps=(step,))
        )
        self.assertEqual(subject.pointers.current_guide, IV_GUIDE)

    def test_the_measured_six_command_plan_is_refused_at_its_second_start_impl(
        self,
    ) -> None:
        """The session's own failure, replayed from paths that exist nowhere."""

        plan = admissible_round(DIRTY_OUTCOMES) + (
            begin_step(SECOND_GUIDE, frozenset({CARD_B})),
            implementation_step(
                SECOND_IMPL, 2, frozenset({SECOND_CARD_A}), guide=SECOND_GUIDE
            ),
            verification_step(
                report=THIRD_VERIFY,
                implementation_report=SECOND_IMPL,
                implementation_order=2,
                previous=VERIFY_1,
                outcomes=CLEAN_OUTCOMES,
                guide=THIRD_GUIDE,
            ),
        )
        self.assertEqual(len(plan), 6)
        for prospective in (SECOND_GUIDE, THIRD_GUIDE, SECOND_IMPL, THIRD_VERIFY):
            self.assertFalse((ROOT / prospective).exists(), prospective)
        refusal = CONTRACT.dry_run_planned_sequence(machine=machine(), steps=plan)
        self.assertIsNotNone(refusal)
        self.assertEqual(refusal.step_index, 3)
        self.assertEqual(
            refusal.message, "implementation attempt belongs to another guide"
        )

    def test_a_declared_step_pairs_one_kind_with_that_transitions_arguments(
        self,
    ) -> None:
        cases = (
            (
                "a begin_implementation_attempt step carries no evidence class",
                {
                    "kind": CONTRACT.PlannedStepKind.BEGIN_IMPLEMENTATION_ATTEMPT,
                    "guide": GUIDE,
                    "evidence": implementation(IMPL_1, 1, CARDS),
                },
            ),
            (
                "a begin_implementation_attempt step must name its exact guide",
                {"kind": CONTRACT.PlannedStepKind.BEGIN_IMPLEMENTATION_ATTEMPT},
            ),
            (
                "takes no target-IV replan card sets",
                {
                    "kind": CONTRACT.PlannedStepKind.BEGIN_IMPLEMENTATION_ATTEMPT,
                    "guide": GUIDE,
                    "attempted_cards": CARDS,
                    "target_cards": CARDS,
                },
            ),
            (
                "takes its guide from its evidence payload",
                {
                    "kind": CONTRACT.PlannedStepKind.ACCEPT_IMPLEMENTATION,
                    "guide": GUIDE,
                    "evidence": implementation(IMPL_1, 1, CARDS),
                },
            ),
            (
                "takes no loose attempt fields",
                {
                    "kind": CONTRACT.PlannedStepKind.ACCEPT_IMPLEMENTATION,
                    "attempted_cards": CARDS,
                    "evidence": implementation(IMPL_1, 1, CARDS),
                },
            ),
            (
                "requires exact VerificationEvidence",
                {
                    "kind": CONTRACT.PlannedStepKind.ACCEPT_VERIFICATION,
                    "evidence": implementation(IMPL_1, 1, CARDS),
                },
            ),
            (
                "planned step kind must be an exact PlannedStepKind",
                {"kind": "begin_implementation_attempt", "guide": GUIDE},
            ),
        )
        for message, fields in cases:
            with self.subTest(message=message):
                with self.assertRaises(CONTRACT.EvidenceViolation) as raised:
                    CONTRACT.PlannedStep(**fields)
                self.assertIn(message, str(raised.exception))

    def test_a_refusal_names_exactly_one_cause_at_a_zero_based_index(self) -> None:
        kind = CONTRACT.PlannedStepKind.ACCEPT_VERIFICATION
        cases = (
            (
                "zero-based step index",
                {
                    "step_index": -1,
                    "kind": kind,
                    "message": "x",
                    "violation": "ScopeViolation",
                },
            ),
            (
                "exact step kind",
                {
                    "step_index": 0,
                    "kind": "accept_verification",
                    "message": "x",
                    "violation": "ScopeViolation",
                },
            ),
            (
                "refusal text",
                {
                    "step_index": 0,
                    "kind": kind,
                    "message": "  ",
                    "violation": "ScopeViolation",
                },
            ),
            (
                "never both and never neither",
                {"step_index": 0, "kind": kind, "message": "x"},
            ),
            (
                "never both and never neither",
                {
                    "step_index": 0,
                    "kind": kind,
                    "message": "x",
                    "violation": "ScopeViolation",
                    "stop_reason": CONTRACT.StopReason.BOUND,
                },
            ),
        )
        for message, fields in cases:
            with self.subTest(message=message):
                with self.assertRaises(CONTRACT.EvidenceViolation) as raised:
                    CONTRACT.PlanDryRunRefusal(**fields)
                self.assertIn(message, str(raised.exception))

    def test_the_replay_container_is_exact_and_never_a_contract_violation(
        self,
    ) -> None:
        cases = (
            ("one exact DeliveryPhaseMachine", {"machine": object(), "steps": ()}),
            (
                "steps must be an exact tuple",
                {"machine": machine(), "steps": list(admissible_round(CLEAN_OUTCOMES))},
            ),
            (
                "step 1 must be an exact PlannedStep",
                {
                    "machine": machine(),
                    "steps": (begin_step(GUIDE, CARDS), "accept_implementation"),
                },
            ),
        )
        for message, fields in cases:
            with self.subTest(message=message):
                with self.assertRaises(TypeError) as raised:
                    CONTRACT.dry_run_planned_sequence(**fields)
                self.assertIn(message, str(raised.exception))
                self.assertNotIsInstance(raised.exception, CONTRACT.ContractViolation)

    def test_the_module_the_replay_runs_in_still_performs_no_io(self) -> None:
        """The recorded measurement, re-run: a later I/O import fails here."""

        tree = ast.parse(CONTRACT_PATH.read_text(encoding="utf-8"))
        imported: set[str] = set()
        pathlib_names: set[str] = set()
        opened: list[str] = []
        attributes: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                if node.module is not None:
                    imported.add(node.module.split(".")[0])
                if node.module == "pathlib":
                    pathlib_names.update(alias.name for alias in node.names)
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                if node.func.id == "open":
                    opened.append(node.func.id)
            elif isinstance(node, ast.Attribute):
                attributes.add(node.attr)
        self.assertEqual(imported & {"os", "subprocess", "glob", "shutil", "io"}, set())
        self.assertEqual(pathlib_names, {"PurePosixPath"})
        self.assertEqual(opened, [])
        self.assertEqual(attributes & {"read_text", "write_text", "open"}, set())

    def test_the_rule_is_owned_by_the_phase_machine_reference_and_mandated(
        self,
    ) -> None:
        reference = REFERENCE.read_text(encoding="utf-8")
        self.assertIn("\n## Plan dry run\n", reference)
        section = reference.split("\n## Plan dry run\n", 1)[1].split("\n## ", 1)[0]
        flat = " ".join(section.split())
        for claim in (
            "more than one admission",
            "before its first artifact is written",
            "PhasePointers",
            "step index",
            "plan intent",
            "`begin_implementation_attempt` remains the sole admission",
            "admissible, not that the planned work is right",
        ):
            with self.subTest(claim=claim):
                self.assertIn(claim, flat)

        planner = IMPL_GUIDE_SKILL.read_text(encoding="utf-8")
        step_six = planner.split("### Step 6: Save and display", 1)[1].split(
            "\n### ", 1
        )[0]
        mandate = next(
            sentence
            for sentence in re.split(r"(?<=[.;])\s+", " ".join(step_six.split()))
            if "prototype-delivery-phase-machine.md" in sentence
        )
        self.assertIn("replay the proposed", mandate.lower())
        self.assertLess(
            step_six.index("prototype-delivery-phase-machine.md"),
            step_six.index("lossless check"),
            "the mandate must fire before save and the lossless check",
        )
        self.assertNotIn(
            "prototype-delivery-phase-machine.md", mandatory_references(planner)
        )


HISTORICAL_IV = "docs/audits/historical-reader-adjudication-op16-20260923.md#IV-01"
HISTORICAL_SOURCE = f"{SOURCE}#OP-16"
HISTORICAL_CARD = "docs/impl-guides/original-impl-guide-20260916-2326.md#IMPL-16"
HISTORICAL_CLOSURE = (
    "docs/impl-guides/original-impl-guide-20260916-2326-verify-report-20260917-1338.md"
)
HISTORICAL_GUIDE = "docs/impl-guides/historical-iv-guide.md"
HISTORICAL_IMPL = "docs/impl-guides/historical-iv-guide-impl-report-20260924-1500.md"
HISTORICAL_VERIFY = (
    "docs/impl-guides/historical-iv-guide-verify-report-20260924-1501.md"
)
CARRIED_IV = f"{VERIFY_1}#IV-01"
CURRENT_IV = f"{VERIFY_2}#IV-02"
IV_CARD_CARRIED = f"{HISTORICAL_GUIDE}#IMPL-01"
IV_CARD_CURRENT = f"{HISTORICAL_GUIDE}#IMPL-02"
IV_CARD_HISTORICAL = f"{HISTORICAL_GUIDE}#IMPL-03"


class HistoricalTargetIVAndRemeasurementTests(unittest.TestCase):
    """T3A re-measurement scope and T2 ordinary historical-IV closure."""

    def observe(self, subject: object, iteration: int, current_open: frozenset[str]):
        snapshot = CONTRACT.IterationSnapshot.derive(
            iteration=iteration,
            previous_open=subject.pointers.global_open_set,
            current_open=current_open,
            target_subset=current_open,
        )
        return subject.record_iteration(
            snapshot, entering_ref_accounting=entering_accounting(*snapshot.entered)
        )

    def provenance(self, **changes: str) -> object:
        return CONTRACT.HistoricalTargetIVProvenance(
            **(
                {
                    "adjudication_iv": HISTORICAL_IV,
                    "source": HISTORICAL_SOURCE,
                    "original_card": HISTORICAL_CARD,
                    "historical_closure": HISTORICAL_CLOSURE,
                }
                | changes
            )
        )

    def first_dirty(self, subject: object, ivs: dict | None = None) -> object:
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        subject.accept_verification(
            verification(
                report=VERIFY_1,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "partial"},
                target_ivs=ivs,
            )
        )
        return subject

    def repair_b(self, subject: object) -> None:
        admit_and_accept_implementation(
            subject, implementation(IMPL_2, 2, frozenset({CARD_B}), VERIFY_1)
        )

    def repair_verification(self, outcomes: dict, **changes: object) -> object:
        return replace(
            verification(
                report=VERIFY_2,
                implementation_report=IMPL_2,
                implementation_order=2,
                previous=VERIFY_1,
                outcomes=outcomes,
            ),
            **changes,
        )

    # T3A -------------------------------------------------------------

    def test_remeasured_verified_card_keeps_its_real_downgrade_with_an_iv(self):
        subject = self.first_dirty(machine())
        self.repair_b(subject)
        regression = f"{VERIFY_2}#IV-01"
        subject.accept_verification(
            self.repair_verification(
                {CARD_A: "partial", CARD_B: "verified"},
                remeasured_cards=frozenset({CARD_A}),
                target_open_ivs={regression: frozenset({CARD_A})},
            )
        )
        self.assertIs(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertIs(
            subject.cumulative_outcomes[CARD_A], CONTRACT.CardOutcome.VERIFIED
        )
        self.assertIs(
            subject.latest_measured_outcomes[CARD_A], CONTRACT.CardOutcome.PARTIAL
        )
        self.assertEqual(set(subject.open_target_ivs), {regression})

    def test_a_mixed_downgrade_admits_the_latest_measured_selection_only(self):
        """Admission selects latest-measured rows; routing keeps the cumulative set.

        A verified A re-measured `partial` beside a still-dirty B: the union keeps
        A closed, so the dirty routing set is `{B}`, while the next attempt must
        repair both measured rows. Replay of Asystent's 1146 head rendered the
        routing set as the terminal ledger's `repair_cards`; admission refuses it.
        """
        subject = self.first_dirty(machine())
        self.repair_b(subject)
        regression = f"{VERIFY_2}#IV-01"
        subject.accept_verification(
            self.repair_verification(
                {CARD_A: "partial", CARD_B: "partial"},
                remeasured_cards=frozenset({CARD_A}),
                target_open_ivs={regression: frozenset({CARD_A})},
            )
        )
        self.assertIs(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertEqual(subject.required_implementation_cards(), CARDS)
        self.assertEqual(subject._dirty_target_cards(), frozenset({CARD_B}))
        self.assertFalse(subject._target_iv_replan_due())
        with self.assertRaises(CONTRACT.ScopeViolation) as refused:
            copy.deepcopy(subject).begin_implementation_attempt(
                guide=GUIDE, attempted_cards=frozenset({CARD_B})
            )
        self.assertEqual(
            str(refused.exception),
            "implementation attempt must equal the repair selection; "
            f"expected {sorted(CARDS)}, got {[CARD_B]}",
        )
        self.assertIsNone(
            subject.begin_implementation_attempt(guide=GUIDE, attempted_cards=CARDS)
        )
        self.assertEqual(set(subject.open_target_ivs), {regression})

    def test_an_only_downgrade_admits_no_repair_and_routes_to_the_replan(self):
        subject = self.first_dirty(machine())
        self.repair_b(subject)
        regression = f"{VERIFY_2}#IV-01"
        subject.accept_verification(
            self.repair_verification(
                {CARD_A: "partial", CARD_B: "verified"},
                remeasured_cards=frozenset({CARD_A}),
                target_open_ivs={regression: frozenset({CARD_A})},
            )
        )
        self.assertEqual(subject._dirty_target_cards(), frozenset())
        self.assertTrue(subject._target_iv_replan_due())
        replan = (
            "an open target IV requires its replanned guide before another "
            "implementation attempt, once no target card is dirty"
        )
        with self.assertRaises(CONTRACT.TransitionViolation) as refused:
            subject.begin_implementation_attempt(
                guide=GUIDE, attempted_cards=frozenset({CARD_A})
            )
        self.assertEqual(str(refused.exception), replan)

    def test_remeasured_downgrade_without_an_iv_is_refused(self):
        subject = self.first_dirty(machine())
        self.repair_b(subject)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "downgrade"):
            subject.accept_verification(
                self.repair_verification(
                    {CARD_A: "partial", CARD_B: "verified"},
                    remeasured_cards=frozenset({CARD_A}),
                )
            )

    def test_remeasured_cards_must_be_verified_targets_outside_the_attempt(self):
        foreign = "docs/impl-guides/other.md#IMPL-09"
        for remeasured in (frozenset({CARD_B}), frozenset({CARD_A, foreign})):
            subject = self.first_dirty(machine())
            self.repair_b(subject)
            with (
                self.subTest(remeasured=sorted(remeasured)),
                self.assertRaisesRegex(
                    CONTRACT.ScopeViolation, "re-measured cards must be cumulatively"
                ),
            ):
                subject.accept_verification(
                    self.repair_verification(
                        {CARD_A: "verified", CARD_B: "verified"},
                        remeasured_cards=remeasured,
                    )
                )
        # A card never verified reaches measurement only through the selection.
        subject = machine()
        admit_and_accept_implementation(
            subject,
            implementation(IMPL_1, 1, frozenset({CARD_B})),
            changed_declared_scope=frozenset({CARD_B}),
        )
        subject.accept_verification(
            verification(
                report=VERIFY_1,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "not checked", CARD_B: "partial"},
            )
        )
        self.repair_b(subject)
        with self.assertRaisesRegex(
            CONTRACT.ScopeViolation, "re-measured cards must be cumulatively"
        ):
            subject.accept_verification(
                self.repair_verification(
                    {CARD_A: "verified", CARD_B: "verified"},
                    remeasured_cards=frozenset({CARD_A}),
                )
            )

    def test_declared_remeasured_row_must_carry_a_measured_outcome(self):
        subject = self.first_dirty(machine())
        self.repair_b(subject)
        with self.assertRaisesRegex(
            CONTRACT.ScopeViolation, r"re-measured=\[.*abstained selected=\['docs"
        ):
            subject.accept_verification(
                self.repair_verification(
                    {CARD_A: "not checked", CARD_B: "verified"},
                    remeasured_cards=frozenset({CARD_A}),
                )
            )

    def test_undeclared_measured_card_is_still_refused_and_empty_keeps_old_rule(self):
        subject = self.first_dirty(machine())
        self.repair_b(subject)
        with self.assertRaisesRegex(
            CONTRACT.ScopeViolation, r"re-measured=\[\].*measured unselected=\['docs"
        ):
            subject.accept_verification(
                self.repair_verification({CARD_A: "verified", CARD_B: "verified"})
            )
        subject.accept_verification(
            self.repair_verification({CARD_A: "not checked", CARD_B: "verified"})
        )
        self.assertIs(subject.phase, CONTRACT.Phase.VERIFY_CLEAN)
        self.assertIs(
            subject.latest_measured_outcomes[CARD_A], CONTRACT.CardOutcome.VERIFIED
        )

    # T2 --------------------------------------------------------------

    def mixed_subject(self) -> object:
        """H enters beside a carried and a fresh current target IV."""

        subject = self.first_dirty(machine(), {CARRIED_IV: frozenset({CARD_A})})
        self.observe(subject, 1, frozenset({SOURCE_OP_01, CARRIED_IV, HISTORICAL_IV}))
        self.repair_b(subject)
        subject.accept_verification(
            self.repair_verification(
                {CARD_A: "not checked", CARD_B: "verified"},
                target_open_ivs={
                    CARRIED_IV: frozenset({CARD_A}),
                    CURRENT_IV: frozenset({CARD_B}),
                },
            )
        )
        self.assertIs(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.observe(subject, 2, frozenset({CARRIED_IV, CURRENT_IV, HISTORICAL_IV}))
        return subject

    def replan(
        self,
        card_sources: dict,
        historical: tuple = (),
        **changes: object,
    ) -> object:
        return CONTRACT.TargetIVReplanEvidence(
            **(
                {
                    "guide": HISTORICAL_GUIDE,
                    "source_reports": frozenset({VERIFY_2}),
                    "card_sources": card_sources,
                    "carried_target_ivs": frozenset({CARRIED_IV}),
                    "historical_target_ivs": historical,
                }
                | changes
            )
        )

    MIXED_CARDS = {
        IV_CARD_CARRIED: frozenset({CARRIED_IV}),
        IV_CARD_CURRENT: frozenset({CURRENT_IV}),
        IV_CARD_HISTORICAL: frozenset({HISTORICAL_IV}),
    }

    def admit(self, subject: object, evidence: object) -> None:
        subject.accept_target_iv_guide(
            evidence=evidence,
            target_cards=frozenset(evidence.card_sources),
            invocation_interface_cards=frozenset(),
        )

    def run_replanned(self, subject: object, outcomes: dict) -> None:
        cards = frozenset(outcomes)
        admit_and_accept_implementation(
            subject, implementation(HISTORICAL_IMPL, 3, cards, guide=HISTORICAL_GUIDE)
        )
        subject.accept_verification(
            verification(
                report=HISTORICAL_VERIFY,
                implementation_report=HISTORICAL_IMPL,
                implementation_order=3,
                previous=None,
                outcomes=outcomes,
                guide=HISTORICAL_GUIDE,
            )
        )

    def test_historical_iv_is_carded_beside_current_ivs_and_closes_ordinarily(self):
        subject = self.mixed_subject()
        self.assertEqual(subject._open_historical_ivs(), frozenset({HISTORICAL_IV}))
        with self.assertRaisesRegex(
            CONTRACT.ScopeViolation, "exactly the open historical adjudication IVs"
        ):
            self.admit(
                subject,
                self.replan(
                    {
                        IV_CARD_CARRIED: frozenset({CARRIED_IV}),
                        IV_CARD_CURRENT: frozenset({CURRENT_IV}),
                    }
                ),
            )
        self.admit(subject, self.replan(self.MIXED_CARDS, (self.provenance(),)))
        retained = frozenset({CARRIED_IV, CURRENT_IV, HISTORICAL_IV})
        self.assertEqual(subject.target_findings, retained)
        self.assertEqual(subject.pointers.target_open_refs, retained)
        self.assertEqual(subject._open_historical_ivs(), frozenset())
        self.assertIs(subject.phase, CONTRACT.Phase.IMPLEMENT)
        self.run_replanned(subject, dict.fromkeys(self.MIXED_CARDS, "verified"))
        self.assertIs(subject.phase, CONTRACT.Phase.VERIFY_CLEAN)
        self.observe(subject, 3, frozenset())
        subject.enter_outcome()
        self.assertIs(subject.phase, CONTRACT.Phase.OUTCOME)

    def test_partial_historical_card_keeps_the_new_guide_dirty(self):
        subject = self.mixed_subject()
        self.admit(subject, self.replan(self.MIXED_CARDS, (self.provenance(),)))
        self.run_replanned(
            subject,
            {
                IV_CARD_CARRIED: "verified",
                IV_CARD_CURRENT: "verified",
                IV_CARD_HISTORICAL: "partial",
            },
        )
        self.assertIs(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertEqual(subject._dirty_target_cards(), frozenset({IV_CARD_HISTORICAL}))
        self.assertIn(HISTORICAL_IV, subject.target_findings)

    def test_clean_chain_with_only_a_historical_iv_open_requires_its_replan(self):
        subject = self.first_dirty(machine())
        self.observe(subject, 1, frozenset({SOURCE_OP_01, HISTORICAL_IV}))
        self.repair_b(subject)
        subject.accept_verification(
            self.repair_verification({CARD_A: "not checked", CARD_B: "verified"})
        )
        self.assertIs(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertEqual(subject._dirty_target_cards(), frozenset())
        with self.assertRaisesRegex(
            CONTRACT.TransitionViolation, "requires its replanned guide"
        ):
            subject.begin_implementation_attempt(
                guide=GUIDE, attempted_cards=frozenset({CARD_B})
            )
        with self.assertRaises(CONTRACT.TransitionViolation):
            subject.enter_outcome()
        self.observe(subject, 2, frozenset({HISTORICAL_IV}))
        self.assertIs(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        with self.assertRaises(CONTRACT.TransitionViolation):
            subject.enter_outcome()
        self.admit(
            subject,
            self.replan(
                {IV_CARD_HISTORICAL: frozenset({HISTORICAL_IV})},
                (self.provenance(),),
                carried_target_ivs=frozenset(),
            ),
        )
        self.assertEqual(subject.target_findings, frozenset({HISTORICAL_IV}))
        self.run_replanned(subject, {IV_CARD_HISTORICAL: "verified"})
        self.observe(subject, 3, frozenset())
        subject.enter_outcome()
        self.assertIs(subject.phase, CONTRACT.Phase.OUTCOME)

    def test_historical_iv_entering_a_clean_chain_blocks_outcome(self):
        subject = self.first_dirty(machine())
        self.repair_b(subject)
        subject.accept_verification(
            self.repair_verification({CARD_A: "not checked", CARD_B: "verified"})
        )
        self.assertIs(subject.phase, CONTRACT.Phase.VERIFY_CLEAN)
        self.observe(subject, 1, frozenset({HISTORICAL_IV}))
        self.assertIs(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        with self.assertRaises(CONTRACT.TransitionViolation):
            subject.enter_outcome()

    def test_historical_replan_negatives_refuse(self):
        cases = (
            (
                "no card",
                lambda: self.replan(
                    {
                        IV_CARD_CARRIED: frozenset({CARRIED_IV}),
                        IV_CARD_CURRENT: frozenset({CURRENT_IV}),
                    },
                    (self.provenance(),),
                ),
                CONTRACT.EvidenceViolation,
                "must cover every emitted target IV",
            ),
            (
                "card sources H plus another ref",
                lambda: self.replan(
                    {
                        IV_CARD_CARRIED: frozenset({CARRIED_IV}),
                        IV_CARD_CURRENT: frozenset({CURRENT_IV, HISTORICAL_IV}),
                    },
                    (self.provenance(),),
                ),
                CONTRACT.EvidenceViolation,
                "must name only that IV",
            ),
            (
                "extra provenance",
                lambda: self.replan(
                    self.MIXED_CARDS,
                    (
                        self.provenance(),
                        self.provenance(
                            adjudication_iv=HISTORICAL_IV.replace("IV-01", "IV-02")
                        ),
                    ),
                ),
                CONTRACT.ScopeViolation,
                "exactly the open historical adjudication IVs",
            ),
            (
                "source outside roots",
                lambda: self.replan(
                    self.MIXED_CARDS,
                    (self.provenance(source="docs/audits/foreign.md#OP-16"),),
                ),
                CONTRACT.ScopeViolation,
                "preserve original Goal acceptance",
            ),
            (
                "source already a current target finding",
                lambda: self.replan(
                    self.MIXED_CARDS, (self.provenance(source=SOURCE_OP_01),)
                ),
                CONTRACT.ScopeViolation,
                "preserve original Goal acceptance",
            ),
            (
                "original card inside current target cards",
                lambda: self.replan(
                    self.MIXED_CARDS, (self.provenance(original_card=CARD_A),)
                ),
                CONTRACT.ScopeViolation,
                "preserve original Goal acceptance",
            ),
        )
        for label, build, error, message in cases:
            subject = self.mixed_subject()
            with self.subTest(case=label), self.assertRaisesRegex(error, message):
                self.admit(subject, build())
            self.assertEqual(subject.pointers.current_guide, GUIDE)
        # Without provenance the H card has no permitted source report.
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "typed transitive provenance reports"
        ):
            self.replan(self.MIXED_CARDS)

    def test_historical_provenance_rows_are_exact(self):
        for changes, message in (
            (
                {"adjudication_iv": f"{VERIFY_1}#IV-01"},
                "not a verification report",
            ),
            ({"historical_closure": "docs/audits/closure.md"}, "-verify-report-"),
            ({"original_card": f"{SOURCE}#OP-16"}, "IMPL-"),
            ({"source": "docs/audits/source.md"}, "exact Markdown identity"),
        ):
            with (
                self.subTest(changes=changes),
                self.assertRaisesRegex(CONTRACT.EvidenceViolation, message),
            ):
                self.provenance(**changes)
        with self.assertRaisesRegex(
            CONTRACT.EvidenceViolation, "each adjudication IV once"
        ):
            self.replan(self.MIXED_CARDS, (self.provenance(), self.provenance()))
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "exact tuple"):
            self.replan(self.MIXED_CARDS, [self.provenance()])

    def test_historical_iv_is_refused_on_typed_routes(self):
        direct_origin = CONTRACT.DirectTargetIVOriginProvenance(
            current_head=VERIFY_2,
            direct_current_iv=CURRENT_IV,
            origin_card=CARD_B,
            direct_current_iv_cards=frozenset({CARD_B}),
            origin_op=SOURCE_OP_01,
            origin_card_sources=frozenset({SOURCE_OP_01}),
        )
        subject = self.mixed_subject()
        evidence = self.replan(
            {IV_CARD_CURRENT: frozenset({CURRENT_IV, SOURCE_OP_01})},
            (self.provenance(),),
            carried_target_ivs=frozenset(),
            direct_origin_provenance=direct_origin,
        )
        with self.assertRaisesRegex(
            CONTRACT.ScopeViolation, "never a typed provenance route"
        ):
            self.admit(subject, evidence)

    def test_typed_route_carries_an_uncarded_historical_iv_forward(self):
        subject, chain_head, target_iv = direct_origin_target_iv_subject(CONTRACT)
        # The synthetic shape has no leaving ref; the stall window is not under test.
        subject._empty_left_streak = 0
        self.assertIsNone(
            self.observe(
                subject, 2, frozenset({SOURCE_OP_01, target_iv, HISTORICAL_IV})
            )
        )
        self.assertEqual(frozenset({HISTORICAL_IV}), subject._open_historical_ivs())
        guide = "docs/impl-guides/direct-origin-historical-guide.md"
        card = f"{guide}#IMPL-01"
        subject.accept_target_iv_guide(
            evidence=target_iv_replan_evidence(
                CONTRACT,
                guide=guide,
                source_reports=frozenset({chain_head}),
                card_sources={card: frozenset({target_iv, SOURCE_OP_01})},
                direct_origin_provenance=CONTRACT.DirectTargetIVOriginProvenance(
                    current_head=chain_head,
                    direct_current_iv=target_iv,
                    origin_card=CARD_B,
                    direct_current_iv_cards=frozenset({CARD_B}),
                    origin_op=SOURCE_OP_01,
                    origin_card_sources=frozenset({SOURCE_OP_01}),
                ),
            ),
            target_cards=frozenset({card}),
            invocation_interface_cards=frozenset(),
        )
        # The typed shape is admitted without the historical IV, which stays
        # target-open and uncarded for the next direct-only replan.
        self.assertEqual(frozenset({target_iv, SOURCE_OP_01}), subject.target_findings)
        self.assertIn(HISTORICAL_IV, subject.pointers.target_open_refs)
        self.assertEqual(frozenset({HISTORICAL_IV}), subject._open_historical_ivs())
        self.assertIn(HISTORICAL_IV, subject.terminal_target_lineage)

    def test_a_bound_stop_hands_over_an_uncarded_historical_iv(self):
        subject = self.first_dirty(machine(round_bound=2))
        self.observe(subject, 1, frozenset({SOURCE_OP_01, HISTORICAL_IV}))
        self.repair_b(subject)
        subject.accept_verification(
            self.repair_verification({CARD_A: "not checked", CARD_B: "partial"})
        )
        handover = subject.begin_implementation_attempt(
            guide=GUIDE, attempted_cards=frozenset({CARD_B})
        )
        self.assertIsNotNone(handover)
        self.assertIs(CONTRACT.StopReason.BOUND, handover.stop_reason)
        self.assertIs(handover, subject.blocked_handover)
        self.assertIn(HISTORICAL_IV, handover.unresolved_target_refs)

    def test_operator_decision_removing_the_historical_iv_still_admits_plain_replan(
        self,
    ):
        subject = self.mixed_subject()
        self.observe(subject, 3, frozenset({CARRIED_IV, CURRENT_IV}))
        self.assertEqual(subject._open_historical_ivs(), frozenset())
        self.admit(
            subject,
            self.replan(
                {
                    IV_CARD_CARRIED: frozenset({CARRIED_IV}),
                    IV_CARD_CURRENT: frozenset({CURRENT_IV}),
                }
            ),
        )
        self.assertEqual(subject.target_findings, frozenset({CARRIED_IV, CURRENT_IV}))

    def test_operator_decision_on_a_clean_chain_restores_outcome(self):
        subject = self.first_dirty(machine())
        self.observe(subject, 1, frozenset({SOURCE_OP_01, HISTORICAL_IV}))
        self.repair_b(subject)
        subject.accept_verification(
            self.repair_verification({CARD_A: "not checked", CARD_B: "verified"})
        )
        self.assertIs(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.observe(subject, 2, frozenset())
        self.assertIs(subject.phase, CONTRACT.Phase.VERIFY_CLEAN)
        subject.enter_outcome()
        self.assertIs(subject.phase, CONTRACT.Phase.OUTCOME)


DECISION_REPORT = "docs/audits/operator-decisions-20260808-1300.md"
DECISION_LEDGER_COMMIT = "5" * 40


def decision_closure(ref: str, **changes: object) -> object:
    fields = {
        "ref": ref,
        "decision_report": DECISION_REPORT,
        "decision": "landed",
        "omitting_commit": DECISION_LEDGER_COMMIT,
        **changes,
    }
    return CONTRACT.TargetIVDecisionClosure(**fields)


class TargetIVDecisionClosureTests(unittest.TestCase):
    """A committed operator decision releases a held target IV at its observation.

    Measured on asystent-2: verification 1142 emitted `IV-01` against the still
    `partial` IMPL-135, 1620 carried it, and the operator's committed `landed`
    row closed it before the terminal. O(3) omitted it, and no ledger row could
    satisfy the oracle: a held IV was required whether or not O(n) listed it.
    """

    IV_1 = f"{VERIFY_1}#IV-01"
    IV_2 = f"{VERIFY_1}#IV-02"

    def held(
        self,
        outcomes: dict[str, str],
        ivs: dict[str, frozenset[str]],
        *,
        round_bound: int = 5,
    ) -> object:
        """VERIFY_DIRTY after round 1, every emitted IV observed at O(1)."""

        subject = machine(round_bound=round_bound)
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        subject.accept_verification(
            verification(
                report=VERIFY_1,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes=outcomes,
                target_ivs=ivs,
            )
        )
        # The source OP leaves O(n) once every card is verified.
        opened = frozenset(ivs) | (
            frozenset()
            if set(outcomes.values()) == {"verified"}
            else frozenset({SOURCE_OP_01})
        )
        self.assertIsNone(
            subject.record_iteration(
                CONTRACT.IterationSnapshot.derive(
                    iteration=1,
                    previous_open=subject.pointers.global_open_set,
                    current_open=opened,
                    target_subset=opened,
                ),
                entering_ref_accounting=tuple(
                    CONTRACT.EnteringRefAccounting(
                        ref=ref,
                        subject=f"subject of {ref}",
                        prior_cycle_count=0,
                        current_cycle_cost=1,
                    )
                    for ref in sorted(ivs)
                ),
            )
        )
        return subject

    def omit(self, subject: object, *refs: str) -> object:
        """The next observation, whose O(n) no longer lists ``refs``."""

        remaining = subject.pointers.global_open_set - frozenset(refs)
        return CONTRACT.IterationSnapshot.derive(
            iteration=subject._last_ledger_iteration + 1,
            previous_open=subject.pointers.global_open_set,
            current_open=remaining,
            target_subset=remaining,
        )

    def test_a_committed_decision_releases_only_the_held_iv_it_names(self) -> None:
        subject = self.held(
            {CARD_A: "partial", CARD_B: "verified"},
            {self.IV_1: frozenset({CARD_A}), self.IV_2: frozenset({CARD_A})},
        )
        snapshot = self.omit(subject, self.IV_1)
        before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(CONTRACT.ScopeViolation, "retain every"):
            subject.record_iteration(snapshot)
        self.assertEqual(subject.__dict__, before)

        self.assertIsNone(
            subject.record_iteration(
                snapshot, decision_closures=(decision_closure(self.IV_1),)
            )
        )
        self.assertEqual(subject.open_target_ivs, {self.IV_2: frozenset({CARD_A})})
        self.assertEqual(
            subject.pointers.target_open_refs, frozenset({SOURCE_OP_01, self.IV_2})
        )
        self.assertEqual(subject.pointers.global_left, frozenset({self.IV_1}))
        self.assertEqual(
            subject.terminal_target_lineage,
            frozenset({SOURCE_OP_01, self.IV_1, self.IV_2}),
        )
        self.assertIn(DECISION_REPORT, subject.terminal_report_inventory)
        # The closure verifies no card and spends or refunds no round.
        self.assertEqual(
            subject.cumulative_outcomes,
            {
                CARD_A: CONTRACT.CardOutcome.PARTIAL,
                CARD_B: CONTRACT.CardOutcome.VERIFIED,
            },
        )
        self.assertEqual(subject._spent_delivery_round, 1)
        self.assertIs(subject.phase, CONTRACT.Phase.VERIFY_DIRTY)
        self.assertEqual(subject.required_implementation_cards(), frozenset({CARD_A}))

    def test_a_closure_the_observation_does_not_bear_out_is_refused(self) -> None:
        subject = self.held(
            {CARD_A: "partial", CARD_B: "verified"},
            {self.IV_1: frozenset({CARD_A}), self.IV_2: frozenset({CARD_A})},
        )
        left_none = self.omit(subject)
        left_one = self.omit(subject, self.IV_1)
        left_both = self.omit(subject, self.IV_1, self.IV_2)
        cases = (
            # Another ref's decision never releases the IV that left.
            (left_one, (decision_closure(self.IV_2),), "retain every"),
            (left_none, (decision_closure(self.IV_2),), "only at the observation"),
            (left_one, (decision_closure(f"{VERIFY_1}#IV-09"),), "held target IV"),
            # One decision leaves every other held IV protected.
            (left_both, (decision_closure(self.IV_1),), "retain every"),
            (
                left_one,
                (decision_closure(self.IV_1, decision_report=SOURCE),),
                "also be",
            ),
            (
                left_one,
                (decision_closure(self.IV_1), decision_closure(self.IV_1)),
                "once",
            ),
            (left_one, [decision_closure(self.IV_1)], "tuple"),
        )
        for snapshot, closures, message in cases:
            with self.subTest(message=message):
                before = copy.deepcopy(subject.__dict__)
                with self.assertRaisesRegex(CONTRACT.ContractViolation, message):
                    subject.record_iteration(snapshot, decision_closures=closures)
                self.assertEqual(subject.__dict__, before)
        malformed = (
            {"decision": "deferred"},
            {"decision_report": "docs/impl-guides/operator-decisions-1300.md"},
            {"decision_report": "docs/plumbrule/audits/operator-decisions-1300.md"},
            {"omitting_commit": "5a11fdc"},
        )
        for changes in malformed:
            with (
                self.subTest(changes=changes),
                self.assertRaises(CONTRACT.EvidenceViolation),
            ):
                decision_closure(self.IV_1, **changes)
        with self.assertRaises(CONTRACT.EvidenceViolation):
            decision_closure(self.IV_1.replace("docs/", "docs/plumbrule/", 1))

    def test_a_carry_row_written_before_the_decision_does_not_reopen_it(self) -> None:
        subject = self.held(
            {CARD_A: "partial", CARD_B: "verified"},
            {self.IV_1: frozenset({CARD_A}), self.IV_2: frozenset({CARD_B})},
        )
        subject.record_iteration(
            self.omit(subject, self.IV_1),
            decision_closures=(decision_closure(self.IV_1),),
        )
        admit_and_accept_implementation(
            subject, implementation(IMPL_2, 2, frozenset({CARD_A}), VERIFY_1)
        )
        stale_carry = {self.IV_1: frozenset({CARD_A}), self.IV_2: frozenset({CARD_B})}
        subject.accept_verification(
            verification(
                report=VERIFY_2,
                implementation_report=IMPL_2,
                implementation_order=2,
                previous=VERIFY_1,
                outcomes={CARD_A: "partial", CARD_B: "not checked"},
                target_ivs=stale_carry,
            )
        )
        self.assertEqual(subject.open_target_ivs, {self.IV_2: frozenset({CARD_B})})
        # The next observation needs no second closure for the stale carry.
        self.assertIsNone(
            subject.record_iteration(
                CONTRACT.IterationSnapshot.derive(
                    iteration=3,
                    previous_open=subject.pointers.global_open_set,
                    current_open=subject.pointers.global_open_set,
                    target_subset=subject.pointers.global_open_set,
                )
            )
        )

    def test_a_holistic_iv_closed_by_decision_may_be_carried_later(self) -> None:
        subject = machine()
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        subject.accept_verification(
            verification(
                report=VERIFY_1,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "partial", CARD_B: "verified"},
                target_ivs={self.IV_1: frozenset()},
                holistic_ivs=frozenset({self.IV_1}),
            )
        )
        opened = frozenset({SOURCE_OP_01, self.IV_1})
        subject.record_iteration(
            CONTRACT.IterationSnapshot.derive(
                iteration=1,
                previous_open=subject.pointers.global_open_set,
                current_open=opened,
                target_subset=opened,
            ),
            entering_ref_accounting=(
                CONTRACT.EnteringRefAccounting(
                    ref=self.IV_1,
                    subject="holistic",
                    prior_cycle_count=0,
                    current_cycle_cost=1,
                ),
            ),
        )
        subject.record_iteration(
            self.omit(subject, self.IV_1),
            decision_closures=(decision_closure(self.IV_1),),
        )
        self.repaired(subject)
        subject.accept_verification(
            verification(
                report=VERIFY_2,
                implementation_report=IMPL_2,
                implementation_order=2,
                previous=VERIFY_1,
                outcomes={CARD_A: "partial", CARD_B: "not checked"},
                target_ivs={self.IV_1: frozenset()},
                holistic_ivs=frozenset({self.IV_1}),
            )
        )
        self.assertEqual(subject.open_target_ivs, {})

    def test_a_closed_iv_cannot_account_for_a_downgrade(self) -> None:
        subject = self.held(
            {CARD_A: "partial", CARD_B: "verified"},
            {self.IV_1: frozenset({CARD_B}), self.IV_2: frozenset({CARD_A})},
        )
        subject.record_iteration(
            self.omit(subject, self.IV_1),
            decision_closures=(decision_closure(self.IV_1),),
        )
        admit_and_accept_implementation(
            subject, implementation(IMPL_2, 2, frozenset({CARD_A}), VERIFY_1)
        )
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "downgrade"):
            subject.accept_verification(
                CONTRACT.VerificationEvidence(
                    report=VERIFY_2,
                    guide=GUIDE,
                    implementation_report=IMPL_2,
                    implementation_order=2,
                    previous_verification_report=VERIFY_1,
                    outcomes={CARD_A: "verified", CARD_B: "partial"},
                    target_open_ivs={
                        self.IV_1: frozenset({CARD_B}),
                        self.IV_2: frozenset({CARD_A}),
                    },
                    holistic_ivs=frozenset(),
                    global_checks=CHECKS,
                    remeasured_cards=frozenset({CARD_B}),
                )
            )

    def test_closing_the_last_iv_of_a_verified_chain_restores_outcome(self) -> None:
        subject = self.held(
            {CARD_A: "verified", CARD_B: "verified"}, {self.IV_1: frozenset({CARD_A})}
        )
        self.assertTrue(subject._target_iv_replan_due())
        subject.record_iteration(
            self.omit(subject, self.IV_1),
            decision_closures=(decision_closure(self.IV_1, decision="rejected"),),
        )
        self.assertFalse(subject._target_iv_replan_due())
        self.assertIs(subject.phase, CONTRACT.Phase.VERIFY_CLEAN)
        subject.enter_outcome()
        self.assertIs(subject.phase, CONTRACT.Phase.OUTCOME)

    def test_a_dirty_chain_at_its_bound_stays_bound_after_the_closure(self) -> None:
        subject = self.held(
            {CARD_A: "partial", CARD_B: "verified"},
            {self.IV_1: frozenset({CARD_A})},
            round_bound=1,
        )
        subject.record_iteration(
            self.omit(subject, self.IV_1),
            decision_closures=(decision_closure(self.IV_1),),
        )
        stop = subject.begin_implementation_attempt(
            guide=GUIDE, attempted_cards=frozenset({CARD_A})
        )
        self.assertIs(stop.stop_reason, CONTRACT.StopReason.BOUND)
        self.assertEqual(stop.unresolved_target_refs, frozenset({SOURCE_OP_01}))
        self.assertEqual(stop.cycle_target_refs, frozenset({SOURCE_OP_01, self.IV_1}))
        self.assertEqual(subject._spent_delivery_round, 1)

    def repaired(self, subject: object) -> None:
        """Admit and accept round 2, the repair of the partial CARD_A."""
        admit_and_accept_implementation(
            subject, implementation(IMPL_2, 2, frozenset({CARD_A}), VERIFY_1)
        )

    def test_a_verification_written_after_the_decision_may_omit_its_iv(self) -> None:
        # The operator closes IV_1 after O(1) listed it; the repair verifier then
        # carries only what is still open.
        subject = self.held(
            {CARD_A: "partial", CARD_B: "verified"},
            {self.IV_1: frozenset({CARD_A}), self.IV_2: frozenset({CARD_A})},
        )
        self.repaired(subject)
        omitting = verification(
            report=VERIFY_2,
            implementation_report=IMPL_2,
            implementation_order=2,
            previous=VERIFY_1,
            outcomes={CARD_A: "partial", CARD_B: "not checked"},
            target_ivs={self.IV_2: frozenset({CARD_A})},
        )
        wrong_head = verification(
            report=VERIFY_2,
            implementation_report=IMPL_2,
            implementation_order=2,
            previous=None,
            outcomes={CARD_A: "partial", CARD_B: "not checked"},
            target_ivs={self.IV_2: frozenset({CARD_A})},
        )
        for evidence, closures, error, message in (
            (omitting, (), CONTRACT.EvidenceViolation, "carry every target IV"),
            (
                omitting,
                (decision_closure(self.IV_2),),
                CONTRACT.EvidenceViolation,
                "omits; carried",
            ),
            (
                wrong_head,
                (decision_closure(self.IV_1),),
                CONTRACT.EvidenceViolation,
                "previous verification-chain head",
            ),
        ):
            with self.subTest(message=message):
                before = copy.deepcopy(subject.__dict__)
                with self.assertRaisesRegex(error, message):
                    subject.accept_verification(evidence, decision_closures=closures)
                self.assertEqual(subject.__dict__, before)
        self.assertIsNone(
            subject.accept_verification(
                omitting, decision_closures=(decision_closure(self.IV_1),)
            )
        )
        self.assertEqual(subject.open_target_ivs, {self.IV_2: frozenset({CARD_A})})
        self.assertIn(DECISION_REPORT, subject.terminal_report_inventory)
        self.assertEqual(subject._spent_delivery_round, 2)
        # The observation that records IV_1 leaving needs no second closure.
        self.assertIsNone(subject.record_iteration(self.omit(subject, self.IV_1)))
        self.assertEqual(
            subject.pointers.target_open_refs, frozenset({SOURCE_OP_01, self.IV_2})
        )

    def test_a_replan_written_after_the_decision_may_leave_its_iv_uncarded(
        self,
    ) -> None:
        subject = self.held(
            {CARD_A: "verified", CARD_B: "verified"},
            {self.IV_1: frozenset({CARD_A}), self.IV_2: frozenset({CARD_B})},
        )
        iv_guide = "docs/impl-guides/decided-iv-guide.md"
        iv_card = f"{iv_guide}#IMPL-01"

        def replan(sources: frozenset[str], closures: tuple[object, ...]) -> None:
            subject.accept_target_iv_guide(
                evidence=target_iv_replan_evidence(
                    CONTRACT,
                    guide=iv_guide,
                    source_reports=sources,
                    card_sources={iv_card: frozenset({self.IV_2})},
                ),
                target_cards=frozenset({iv_card}),
                invocation_interface_cards=frozenset(),
                decision_closures=closures,
            )

        for sources, closures, message in (
            (frozenset({VERIFY_1}), (), "cover every emitted target IV"),
            (frozenset({VERIFY_1}), (decision_closure(self.IV_2),), "uncarded"),
            (frozenset({SOURCE}), (decision_closure(self.IV_1),), "provenance reports"),
        ):
            with self.subTest(message=message):
                before = copy.deepcopy(subject.__dict__)
                with self.assertRaisesRegex(CONTRACT.ContractViolation, message):
                    replan(sources, closures)
                self.assertEqual(subject.__dict__, before)
        replan(frozenset({VERIFY_1}), (decision_closure(self.IV_1),))
        self.assertEqual(
            (subject.pointers.current_guide, subject.target_findings),
            (iv_guide, frozenset({self.IV_2})),
        )
        self.assertIn(self.IV_1, subject.terminal_target_lineage)

    def test_a_closed_iv_cannot_reenter_and_the_word_is_exact(self) -> None:
        subject = self.held(
            {CARD_A: "partial", CARD_B: "verified"}, {self.IV_1: frozenset({CARD_A})}
        )
        subject.record_iteration(
            self.omit(subject, self.IV_1),
            decision_closures=(decision_closure(self.IV_1),),
        )
        reopened = subject.pointers.global_open_set | {self.IV_1}
        before = copy.deepcopy(subject.__dict__)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "re-enter"):
            subject.record_iteration(
                CONTRACT.IterationSnapshot.derive(
                    iteration=3,
                    previous_open=subject.pointers.global_open_set,
                    current_open=reopened,
                    target_subset=reopened,
                ),
                entering_ref_accounting=(
                    CONTRACT.EnteringRefAccounting(
                        ref=self.IV_1,
                        subject="reopened",
                        prior_cycle_count=1,
                        current_cycle_cost=1,
                    ),
                ),
            )
        self.assertEqual(subject.__dict__, before)
        for word in (["landed"], "Landed"):
            with self.subTest(word=word), self.assertRaises(CONTRACT.EvidenceViolation):
                decision_closure(self.IV_1, decision=word)

    def dirty_two(self) -> object:
        return self.held(
            {CARD_A: "partial", CARD_B: "verified"},
            {self.IV_1: frozenset({CARD_A}), self.IV_2: frozenset({CARD_A})},
        )

    def omitting_v2(self, carried: dict[str, frozenset[str]]) -> object:
        return verification(
            report=VERIFY_2,
            implementation_report=IMPL_2,
            implementation_order=2,
            previous=VERIFY_1,
            outcomes={CARD_A: "partial", CARD_B: "not checked"},
            target_ivs=carried,
        )

    # C04: one decision report closes a second IV at a later transition.
    def test_one_decision_report_closes_ivs_at_two_transitions(self) -> None:
        subject = self.dirty_two()
        self.repaired(subject)
        # The verifier's carry predates the decision for IV_2 only.
        subject.accept_verification(
            self.omitting_v2({self.IV_2: frozenset({CARD_A})}),
            decision_closures=(decision_closure(self.IV_1),),
        )
        self.assertIsNone(
            subject.record_iteration(
                self.omit(subject, self.IV_1, self.IV_2),
                decision_closures=(decision_closure(self.IV_2),),
            )
        )
        self.assertEqual(subject.open_target_ivs, {})

    # C08: a verification-time closure, then an observation still listing it.
    def test_a_closed_iv_still_in_the_target_subset_refuses(self) -> None:
        subject = self.dirty_two()
        self.repaired(subject)
        subject.accept_verification(
            self.omitting_v2({self.IV_2: frozenset({CARD_A})}),
            decision_closures=(decision_closure(self.IV_1),),
        )
        kept = subject.pointers.global_open_set
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "re-enter"):
            subject.record_iteration(
                CONTRACT.IterationSnapshot.derive(
                    iteration=2,
                    previous_open=kept,
                    current_open=kept,
                    target_subset=kept,
                )
            )

    # C09: re-entering O(n) outside the target subset still refuses.
    def test_a_closed_iv_reentering_outside_the_target_subset_refuses(self) -> None:
        subject = self.held(
            {CARD_A: "partial", CARD_B: "verified"}, {self.IV_1: frozenset({CARD_A})}
        )
        subject.record_iteration(
            self.omit(subject, self.IV_1),
            decision_closures=(decision_closure(self.IV_1),),
        )
        previous = subject.pointers.global_open_set
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "re-enter"):
            subject.record_iteration(
                CONTRACT.IterationSnapshot.derive(
                    iteration=3,
                    previous_open=previous,
                    current_open=previous | {self.IV_1},
                    target_subset=previous,
                ),
                entering_ref_accounting=(
                    CONTRACT.EnteringRefAccounting(
                        ref=self.IV_1,
                        subject="reopened",
                        prior_cycle_count=1,
                        current_cycle_cost=1,
                    ),
                ),
            )

    # C10 C11
    def test_a_str_subclass_word_is_not_exact(self) -> None:
        class Word(str):
            """A `str` subclass is not the exact word."""

        with self.assertRaises(CONTRACT.EvidenceViolation):
            decision_closure(self.IV_1, decision=Word("landed"))

    # C47: every vocabulary word constructs.
    def test_every_decision_word_constructs(self) -> None:
        for word in ("rejected", "discharged", "landed"):
            self.assertEqual(decision_closure(self.IV_1, decision=word).decision, word)

    # C19: restore on any exception, not only a contract violation.
    def test_release_restores_on_a_non_contract_exception(self) -> None:
        subject = self.dirty_two()
        self.repaired(subject)
        before = copy.deepcopy(subject.__dict__)
        with (
            patch.object(
                type(subject), "_accept_verification", side_effect=RuntimeError("boom")
            ),
            self.assertRaises(RuntimeError),
        ):
            subject.accept_verification(
                self.omitting_v2({self.IV_2: frozenset({CARD_A})}),
                decision_closures=(decision_closure(self.IV_1),),
            )
        self.assertEqual(subject.__dict__, before)

    # C25: held and role checks bind at accept_verification too.
    def test_verification_closures_are_held_and_role_checked(self) -> None:
        subject = self.dirty_two()
        self.repaired(subject)
        for closure, message in (
            (decision_closure(f"{VERIFY_1}#IV-09"), "held target IV"),
            (decision_closure(self.IV_1, decision_report=SOURCE), "also be"),
        ):
            with self.subTest(message=message):
                before = copy.deepcopy(subject.__dict__)
                with self.assertRaisesRegex(CONTRACT.EvidenceViolation, message):
                    subject.accept_verification(
                        self.omitting_v2({self.IV_2: frozenset({CARD_A})}),
                        decision_closures=(closure,),
                    )
                self.assertEqual(subject.__dict__, before)

    # C26: held and role checks bind at accept_target_iv_guide too.
    def test_replan_closures_are_held_and_role_checked(self) -> None:
        subject = self.held(
            {CARD_A: "verified", CARD_B: "verified"},
            {self.IV_1: frozenset({CARD_A}), self.IV_2: frozenset({CARD_B})},
        )
        iv_guide = "docs/impl-guides/decided-iv-guide.md"
        iv_card = f"{iv_guide}#IMPL-01"
        for closure, message in (
            (decision_closure(f"{VERIFY_1}#IV-09"), "held target IV"),
            (decision_closure(self.IV_1, decision_report=SOURCE), "also be"),
        ):
            with self.subTest(message=message):
                before = copy.deepcopy(subject.__dict__)
                with self.assertRaisesRegex(CONTRACT.EvidenceViolation, message):
                    subject.accept_target_iv_guide(
                        evidence=target_iv_replan_evidence(
                            CONTRACT,
                            guide=iv_guide,
                            source_reports=frozenset({VERIFY_1}),
                            card_sources={iv_card: frozenset({self.IV_2})},
                        ),
                        target_cards=frozenset({iv_card}),
                        invocation_interface_cards=frozenset(),
                        decision_closures=(closure,),
                    )
                self.assertEqual(subject.__dict__, before)

    # C38 C39: only exact, re-validated closure rows.
    def test_closure_rows_are_exact_and_revalidated(self) -> None:
        subject = self.dirty_two()
        snapshot = self.omit(subject, self.IV_1)
        tampered = decision_closure(self.IV_1)
        object.__setattr__(tampered, "decision", "deferred")
        duck = type(
            "Row",
            (),
            {
                "ref": self.IV_1,
                "decision_report": DECISION_REPORT,
                "decision": "landed",
                "omitting_commit": "5" * 40,
            },
        )()
        for row in (tampered, duck):
            with self.subTest(row=row), self.assertRaises(CONTRACT.EvidenceViolation):
                subject.record_iteration(snapshot, decision_closures=(row,))

    # C43 C44
    def test_closure_ref_and_report_are_exact(self) -> None:
        for changes in (
            {"ref": SOURCE_OP_01},
            {
                "decision_report": "docs/audits/../impl-guides/operator-decisions-1300.md"
            },
        ):
            with (
                self.subTest(changes=changes),
                self.assertRaises(CONTRACT.EvidenceViolation),
            ):
                decision_closure(**{"ref": self.IV_1, **changes})

    def test_the_commit_is_exact_and_a_retired_role_path_stays_taken(self) -> None:
        class Sha(str):
            """A `str` subclass is not the exact commit."""

        with self.assertRaises(CONTRACT.EvidenceViolation):
            decision_closure(self.IV_1, omitting_commit=Sha("5" * 40))
        subject = self.held(
            {CARD_A: "partial", CARD_B: "verified"}, {self.IV_1: frozenset({CARD_A})}
        )
        retired = "docs/audits/operator-findings-retired.md"
        subject._used_artifact_paths.add(retired)
        with self.assertRaisesRegex(CONTRACT.EvidenceViolation, "also be"):
            subject.record_iteration(
                self.omit(subject, self.IV_1),
                decision_closures=(
                    decision_closure(self.IV_1, decision_report=retired),
                ),
            )

    def test_a_replan_reads_a_carry_table_the_decision_came_after(self) -> None:
        subject = self.held(
            {CARD_A: "partial", CARD_B: "verified"}, {self.IV_1: frozenset({CARD_A})}
        )
        admit_and_accept_implementation(
            subject, implementation(IMPL_2, 2, frozenset({CARD_A}), VERIFY_1)
        )
        emitted = f"{VERIFY_2}#IV-02"
        subject.accept_verification(
            verification(
                report=VERIFY_2,
                implementation_report=IMPL_2,
                implementation_order=2,
                previous=VERIFY_1,
                outcomes={CARD_A: "verified", CARD_B: "not checked"},
                target_ivs={
                    self.IV_1: frozenset({CARD_A}),
                    emitted: frozenset({CARD_B}),
                },
            )
        )
        subject.record_iteration(
            CONTRACT.IterationSnapshot.derive(
                iteration=2,
                previous_open=subject.pointers.global_open_set,
                current_open=frozenset({self.IV_1, emitted}),
                target_subset=frozenset({self.IV_1, emitted}),
            ),
            entering_ref_accounting=(
                CONTRACT.EnteringRefAccounting(
                    ref=emitted,
                    subject="second subject",
                    prior_cycle_count=0,
                    current_cycle_cost=2,
                ),
            ),
        )
        subject.record_iteration(
            self.omit(subject, self.IV_1),
            decision_closures=(decision_closure(self.IV_1),),
        )
        iv_guide = "docs/impl-guides/decided-carry-iv-guide.md"
        iv_card = f"{iv_guide}#IMPL-01"
        evidence = CONTRACT.TargetIVReplanEvidence(
            guide=iv_guide,
            source_reports=frozenset({VERIFY_2}),
            card_sources={iv_card: frozenset({emitted})},
            # VERIFY_2's own carry table, written before the decision.
            carried_target_ivs=frozenset({self.IV_1}),
        )
        subject.accept_target_iv_guide(
            evidence=evidence,
            target_cards=frozenset({iv_card}),
            invocation_interface_cards=frozenset(),
        )
        self.assertEqual(subject.target_findings, frozenset({emitted}))
        self.assertEqual(subject.pointers.current_guide, iv_guide)


class ExactRefTests(unittest.TestCase):
    def test_a_comma_joined_identity_names_its_value(self) -> None:
        value = "docs/audits/a.md#CR-01,docs/audits/b.md#CR-02"

        with self.assertRaises(CONTRACT.EvidenceViolation) as caught:
            CONTRACT._exact_ref(value)

        self.assertEqual(
            str(caught.exception),
            "identity path of 'docs/audits/a.md#CR-01,docs/audits/b.md#CR-02' "
            "must be one exact Markdown path",
        )
        exact = "docs/audits/a.md#CR-01"
        self.assertEqual(CONTRACT._exact_ref(exact), exact)

        with self.assertRaises(CONTRACT.EvidenceViolation) as caught:
            CONTRACT._normalise_ref_set(
                {value}, boundary="public input", label="sources"
            )
        self.assertIn(value, str(caught.exception))


class BelowFloorIvTests(unittest.TestCase):
    """G-242: an IV below the stored severity floor stays open and visible only."""

    IV = f"{VERIFY_1}#IV-01"

    def subject(self, floor: object = CONTRACT.SeverityFloor.MEDIUM) -> object:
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
                severity_floor=floor,
                target_open_refs=frozenset({SOURCE_OP_01}),
                global_open_set=frozenset({SOURCE_OP_01}),
                target_subset=frozenset({SOURCE_OP_01}),
                round_bound=5,
            ),
            target_cards=CARDS,
            target_findings=frozenset({SOURCE_OP_01}),
            terminal_context=terminal_package_context(CONTRACT),
        )

    def verify(
        self,
        subject: object,
        severity: object,
        *,
        outcomes: dict[str, str] | None = None,
        cards: frozenset[str] = frozenset(),
    ) -> None:
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        subject.accept_verification(
            CONTRACT.VerificationEvidence(
                report=VERIFY_1,
                guide=GUIDE,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous_verification_report=None,
                outcomes=outcomes or {CARD_A: "verified", CARD_B: "verified"},
                target_open_ivs={self.IV: cards},
                holistic_ivs=frozenset() if cards else frozenset({self.IV}),
                global_checks=CHECKS,
                iv_severities=(
                    CONTRACT.VerificationIVSeverity(ref=self.IV, severity=severity),
                ),
            )
        )

    def test_a_low_iv_under_a_medium_floor_leaves_the_chain_clean(self) -> None:
        subject = self.subject()
        self.verify(subject, CONTRACT.FindingSeverity.LOW)

        self.assertEqual(
            (CONTRACT.Phase.VERIFY_CLEAN, {}, frozenset({self.IV})),
            (subject.phase, subject.open_target_ivs, subject.below_floor_ivs),
        )
        self.assertFalse(subject._target_iv_replan_due())
        self.assertNotIn(self.IV, subject.terminal_target_lineage)

    def test_a_medium_iv_under_a_medium_floor_stays_target_work(self) -> None:
        subject = self.subject()
        self.verify(subject, CONTRACT.FindingSeverity.MEDIUM)

        self.assertEqual(
            (CONTRACT.Phase.VERIFY_DIRTY, {self.IV: frozenset()}, frozenset()),
            (subject.phase, subject.open_target_ivs, subject.below_floor_ivs),
        )
        self.assertTrue(subject._target_iv_replan_due())

    def test_a_low_iv_naming_a_downgraded_card_stays_target_work(self) -> None:
        subject = self.subject()
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        subject.accept_verification(
            verification(
                report=VERIFY_1,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "partial"},
            )
        )
        admit_and_accept_implementation(
            subject, implementation(IMPL_2, 2, frozenset({CARD_B}), VERIFY_1)
        )
        iv = f"{VERIFY_2}#IV-01"
        subject.accept_verification(
            CONTRACT.VerificationEvidence(
                report=VERIFY_2,
                guide=GUIDE,
                implementation_report=IMPL_2,
                implementation_order=2,
                previous_verification_report=VERIFY_1,
                outcomes={CARD_A: "partial", CARD_B: "verified"},
                target_open_ivs={iv: frozenset({CARD_A})},
                global_checks=CHECKS,
                remeasured_cards=frozenset({CARD_A}),
                iv_severities=(
                    CONTRACT.VerificationIVSeverity(
                        ref=iv, severity=CONTRACT.FindingSeverity.LOW
                    ),
                ),
            )
        )

        self.assertEqual(
            (CONTRACT.Phase.VERIFY_DIRTY, {iv: frozenset({CARD_A})}, frozenset()),
            (subject.phase, subject.open_target_ivs, subject.below_floor_ivs),
        )

    def test_a_held_low_iv_a_later_downgrade_names_leaves_the_held_set(self) -> None:
        """v120 CR-02: V2 downgrades CARD_A, which V1's held low IV names and V2 carries.

        Target work like the fresh IV above, it leaves the held set, so the `observe`
        ban that reads that set no longer refuses the subset retention requires, and
        V3, which re-verifies CARD_A, does not file it below the floor again.
        """
        subject = self.subject()
        self.verify(
            subject,
            CONTRACT.FindingSeverity.LOW,
            outcomes={CARD_A: "verified", CARD_B: "partial"},
            cards=frozenset({CARD_A}),
        )
        carried = {self.IV: frozenset({CARD_A})}
        impl_3 = "docs/impl-guides/guide-impl-report-20260808-1204.md"
        verify_3 = "docs/impl-guides/guide-verify-report-20260808-1205.md"
        for report, impl, order, previous, outcomes in (
            (VERIFY_2, IMPL_2, 2, VERIFY_1, {CARD_A: "partial", CARD_B: "partial"}),
            (verify_3, impl_3, 3, VERIFY_2, {CARD_A: "verified", CARD_B: "verified"}),
        ):
            attempted = frozenset({CARD_B}) if order == 2 else CARDS
            admit_and_accept_implementation(
                subject, implementation(impl, order, attempted, previous)
            )
            subject.accept_verification(
                CONTRACT.VerificationEvidence(
                    report=report,
                    guide=GUIDE,
                    implementation_report=impl,
                    implementation_order=order,
                    previous_verification_report=previous,
                    outcomes=outcomes,
                    target_open_ivs=carried,
                    global_checks=CHECKS,
                    remeasured_cards=CARDS - attempted,
                )
            )
            with self.subTest(report=report):
                self.assertEqual(
                    (CONTRACT.Phase.VERIFY_DIRTY, carried, frozenset()),
                    (subject.phase, subject.open_target_ivs, subject.below_floor_ivs),
                )

    def test_an_observation_omitting_a_below_floor_iv_fires_no_scope_gate(
        self,
    ) -> None:
        subject = self.subject()
        self.verify(subject, CONTRACT.FindingSeverity.LOW)

        self.assertIsNone(
            subject.record_iteration(
                CONTRACT.IterationSnapshot.derive(
                    iteration=1,
                    previous_open=subject.pointers.global_open_set,
                    current_open=frozenset({self.IV}),
                    target_subset=frozenset(),
                ),
                entering_ref_accounting=entering_accounting(self.IV),
            )
        )
        self.assertEqual(
            (CONTRACT.Phase.VERIFY_CLEAN, None, frozenset(), frozenset({self.IV})),
            (
                subject.phase,
                subject.terminal_reason,
                subject.pointers.target_open_refs,
                subject.below_floor_ivs,
            ),
        )

    def test_an_observation_naming_a_below_floor_iv_promotes_it_to_target_work(
        self,
    ) -> None:
        subject = self.subject()
        self.verify(subject, CONTRACT.FindingSeverity.LOW)
        current = frozenset({self.IV})

        self.assertIsNone(
            subject.record_iteration(
                CONTRACT.IterationSnapshot.derive(
                    iteration=1,
                    previous_open=subject.pointers.global_open_set,
                    current_open=current,
                    target_subset=current,
                ),
                entering_ref_accounting=entering_accounting(self.IV),
            )
        )
        self.assertEqual(
            (
                CONTRACT.Phase.VERIFY_DIRTY,
                None,
                {self.IV: frozenset()},
                frozenset(),
                current,
            ),
            (
                subject.phase,
                subject.terminal_reason,
                subject.open_target_ivs,
                subject.below_floor_ivs,
                subject.pointers.target_open_refs,
            ),
        )
        self.assertTrue(subject._target_iv_replan_due())
        self.assertIn(self.IV, subject.terminal_target_lineage)

    def test_without_a_stored_floor_a_low_iv_stays_target_work(self) -> None:
        subject = self.subject(floor=None)
        self.verify(subject, CONTRACT.FindingSeverity.LOW)

        self.assertEqual(
            (CONTRACT.Phase.VERIFY_DIRTY, {self.IV: frozenset()}, frozenset()),
            (subject.phase, subject.open_target_ivs, subject.below_floor_ivs),
        )

    def test_a_carried_below_floor_iv_stays_below_floor(self) -> None:
        subject = self.subject()
        self.verify(
            subject,
            CONTRACT.FindingSeverity.LOW,
            outcomes={CARD_A: "verified", CARD_B: "partial"},
            cards=frozenset({CARD_B}),
        )
        self.assertEqual(
            (CONTRACT.Phase.VERIFY_DIRTY, {}, frozenset({self.IV})),
            (subject.phase, subject.open_target_ivs, subject.below_floor_ivs),
        )
        admit_and_accept_implementation(
            subject, implementation(IMPL_2, 2, frozenset({CARD_B}), VERIFY_1)
        )
        subject.accept_verification(
            verification(
                report=VERIFY_2,
                implementation_report=IMPL_2,
                implementation_order=2,
                previous=VERIFY_1,
                outcomes={CARD_A: "not checked", CARD_B: "verified"},
                target_ivs={self.IV: frozenset({CARD_B})},
            )
        )

        self.assertEqual(
            (CONTRACT.Phase.VERIFY_CLEAN, {}, frozenset({self.IV})),
            (subject.phase, subject.open_target_ivs, subject.below_floor_ivs),
        )
        self.assertNotIn(self.IV, subject.terminal_target_lineage)

    def carry_low_beside(self, *at_floor: str) -> object:
        """V1 holds this class's IV below the floor beside medium ``at_floor`` IVs.

        V2 repairs CARD_B, carries all of them and emits a medium IV-03, and the
        next observation targets exactly the target IVs, as `observe` must.
        """
        subject = self.subject()
        medium = CONTRACT.FindingSeverity.MEDIUM
        held = {ref: frozenset({CARD_B}) for ref in (self.IV, *at_floor)}
        emitted = f"{VERIFY_2}#IV-03"
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        subject.accept_verification(
            CONTRACT.VerificationEvidence(
                report=VERIFY_1,
                guide=GUIDE,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous_verification_report=None,
                outcomes={CARD_A: "verified", CARD_B: "partial"},
                target_open_ivs=held,
                global_checks=CHECKS,
                iv_severities=tuple(
                    CONTRACT.VerificationIVSeverity(
                        ref=ref,
                        severity=CONTRACT.FindingSeverity.LOW
                        if ref == self.IV
                        else medium,
                    )
                    for ref in held
                ),
            )
        )
        admit_and_accept_implementation(
            subject, implementation(IMPL_2, 2, frozenset({CARD_B}), VERIFY_1)
        )
        subject.accept_verification(
            CONTRACT.VerificationEvidence(
                report=VERIFY_2,
                guide=GUIDE,
                implementation_report=IMPL_2,
                implementation_order=2,
                previous_verification_report=VERIFY_1,
                outcomes={CARD_A: "not checked", CARD_B: "verified"},
                target_open_ivs={**held, emitted: frozenset({CARD_B})},
                global_checks=CHECKS,
                iv_severities=(
                    CONTRACT.VerificationIVSeverity(ref=emitted, severity=medium),
                ),
            )
        )
        targets = frozenset({emitted, *at_floor})
        subject.record_iteration(
            CONTRACT.IterationSnapshot.derive(
                iteration=1,
                previous_open=subject.pointers.global_open_set,
                current_open=targets | {self.IV},
                target_subset=targets,
            ),
            entering_ref_accounting=entering_accounting(*sorted(targets | {self.IV})),
        )
        return subject

    def replan(self, subject: object, carried: frozenset[str], *sources: str) -> None:
        guide = "docs/impl-guides/below-floor-carry-iv-guide.md"
        cards = {
            f"{guide}#IMPL-0{number}": frozenset({ref})
            for number, ref in enumerate(sources, start=1)
        }
        subject.accept_target_iv_guide(
            evidence=CONTRACT.TargetIVReplanEvidence(
                guide=guide,
                source_reports=frozenset({VERIFY_2}),
                card_sources=cards,
                carried_target_ivs=carried,
            ),
            target_cards=frozenset(cards),
            invocation_interface_cards=frozenset(),
        )

    def test_a_replan_reads_a_carried_below_floor_row_as_its_head_did(self) -> None:
        """v120 CR-01: the head carries a held low IV; its replan cards IV-03 only."""
        subject = self.carry_low_beside()
        emitted = f"{VERIFY_2}#IV-03"
        # V2's own carry table, as `round_close` reads it: the held row included.
        self.replan(subject, frozenset({self.IV}), emitted)
        self.assertEqual(
            (frozenset({emitted}), frozenset({self.IV})),
            (subject.target_findings, subject.below_floor_ivs),
        )

    def test_an_omitted_at_floor_carried_iv_still_refuses(self) -> None:
        """Only a held row leaves the projection; an at-floor carried IV still binds.

        Omitted from the head's projection, or from the replan's cards, it refuses.
        """
        at_floor, emitted = f"{VERIFY_1}#IV-02", f"{VERIFY_2}#IV-03"
        subject = self.carry_low_beside(at_floor)
        for carried, refusal in (
            (
                frozenset({self.IV}),
                "target IV carry projection must equal the accepted original open IV refs",
            ),
            (
                frozenset({self.IV, at_floor}),
                "target IV replan target-card sources must cover every emitted target IV",
            ),
        ):
            with self.subTest(refusal=refusal):
                with self.assertRaises(CONTRACT.EvidenceViolation) as caught:
                    self.replan(subject, carried, emitted)
                self.assertEqual(refusal, str(caught.exception))
        self.replan(subject, frozenset({self.IV, at_floor}), emitted, at_floor)
        self.assertEqual(frozenset({emitted, at_floor}), subject.target_findings)

    def test_given_severity_rows_must_cover_every_emitted_iv(self) -> None:
        other = f"{VERIFY_1}#IV-02"
        with self.assertRaises(CONTRACT.EvidenceViolation) as caught:
            CONTRACT.VerificationEvidence(
                report=VERIFY_1,
                guide=GUIDE,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous_verification_report=None,
                outcomes={CARD_A: "verified", CARD_B: "verified"},
                target_open_ivs={self.IV: frozenset(), other: frozenset()},
                holistic_ivs=frozenset({self.IV, other}),
                global_checks=CHECKS,
                iv_severities=(
                    CONTRACT.VerificationIVSeverity(
                        ref=self.IV, severity=CONTRACT.FindingSeverity.LOW
                    ),
                ),
            )
        self.assertIn(f"unclassified ['{other}']", str(caught.exception))


def base_render(handover: object) -> str:
    """`BlockedHandover.render()`'s bytes at `9c900289`, before a handover had a route."""

    return "\n".join(
        (
            "state: BLOCKED",
            f"stop_reason: {handover.stop_reason}",
            f"phase_at_stop: {handover.phase_at_stop}",
            f"triggering_evidence: {handover.triggering_evidence}",
            f"failed_global_checks: {', '.join(handover.failed_global_checks) or 'none'}",
            f"cycle_target_refs: {', '.join(sorted(handover.cycle_target_refs)) or 'none'}",
            "unresolved_target_refs: "
            + (", ".join(sorted(handover.unresolved_target_refs)) or "none"),
            f"next_action: {handover.next_action}",
            handover.snapshot.render(),
        )
    )


class HandoverRouteTests(unittest.TestCase):
    """A handover states its lawful route as data and renders the base's bytes."""

    def verified_round(self, subject: object, checks: object) -> object:
        admit_and_accept_implementation(subject, implementation(IMPL_1, 1, CARDS))
        return subject.accept_verification(
            verification(
                report=VERIFY_1,
                implementation_report=IMPL_1,
                implementation_order=1,
                previous=None,
                outcomes={CARD_A: "verified", CARD_B: "partial"},
                checks=checks,
            )
        )

    def test_each_stop_that_carries_a_route_states_it(self) -> None:
        bound = machine(round_bound=1)
        self.assertIsNone(self.verified_round(bound, CHECKS))
        spent = bound.begin_implementation_attempt(
            guide=GUIDE, attempted_cards=frozenset({CARD_B})
        )
        gated = self.verified_round(
            machine(), CONTRACT.GlobalChecks(False, False, True)
        )
        stall = machine().stop(
            CONTRACT.StopReason.STALL,
            triggering_evidence="left(n) empty",
            next_action="operator must re-scope or end the work",
        )
        self.assertEqual(
            [
                (CONTRACT.StopReason.BOUND, CONTRACT.HandoverRoute.BUDGET_AMENDMENT),
                (
                    CONTRACT.StopReason.GLOBAL_GATE,
                    CONTRACT.HandoverRoute.GLOBAL_GATE_RESUMPTION,
                ),
                (CONTRACT.StopReason.STALL, None),
            ],
            [(h.stop_reason, h.route) for h in (spent, gated, stall)],
        )
        for handover in (spent, gated, stall):
            with self.subTest(stop=str(handover.stop_reason)):
                self.assertEqual(base_render(handover), handover.render())

    def test_render_is_the_base_bytes_for_every_stop_reason(self) -> None:
        for reason in CONTRACT.StopReason:
            for route in (None, *CONTRACT.HandoverRoute):
                with self.subTest(reason=str(reason), route=route):
                    handover = machine().stop(
                        reason,
                        triggering_evidence="evidence",
                        failed_global_checks=("quality gates",),
                        next_action="act",
                        route=route,
                    )
                    self.assertEqual(route, handover.route)
                    self.assertEqual(base_render(handover), handover.render())
                    self.assertEqual(
                        replace(handover, route=None).render(), handover.render()
                    )


if __name__ == "__main__":
    unittest.main()
