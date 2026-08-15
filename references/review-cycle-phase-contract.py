#!/usr/bin/env python3
"""Ephemeral, executable contract for one Review Cycle delivery chain.

Markdown and Git remain authoritative.  This module accepts facts already read
from those artifacts and validates their ordering in memory; it deliberately
has no serializer and writes no files.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from enum import StrEnum
from pathlib import PurePosixPath
import re
from types import MappingProxyType
from typing import cast


class ContractViolation(ValueError):
    """The supplied Markdown-derived facts do not form a legal delivery chain."""


class EvidenceViolation(ContractViolation):
    """Evidence is absent, stale, ambiguous, or linked to the wrong artifact."""


class ScopeViolation(ContractViolation):
    """A selective pass or newly entered finding exceeds the declared target."""


class TransitionViolation(ContractViolation):
    """The requested phase transition is not legal from the current phase."""


class CardOutcome(StrEnum):
    VERIFIED = "verified"
    PARTIAL = "partial"
    FAILED = "failed"
    NOT_CHECKED = "not checked"
    BLOCKED = "blocked"


class Phase(StrEnum):
    IMPLEMENT = "implement"
    VERIFY = "verify"
    VERIFY_DIRTY = "verify dirty"
    VERIFY_CLEAN = "verify clean"
    OUTCOME = "outcome"
    EFFECT_PLAN = "effect plan"
    BLOCKED = "blocked"
    SUCCESS = "success"


class StopReason(StrEnum):
    BOUND = "round bound"
    STALL = "stall"
    RECURRENCE = "subject recurrence"
    MATERIAL_DECISION = "material decision"
    GLOBAL_GATE = "global gate"
    OPERATOR_GATE = "operator gate"
    SCOPE_GATE = "scope gate"


REPAIRABLE_OUTCOMES = frozenset(
    {CardOutcome.FAILED, CardOutcome.PARTIAL, CardOutcome.BLOCKED}
)
LIFECYCLE_ID = re.compile(r"(?:CR|LCR|PR|UX|CONV|LEG|VAULT|IV|OP|EFF|IMPL)-\d+")


def _exact_markdown_path(value: str, *, kind: str, marker: str | None = None) -> str:
    if not value or value != value.strip() or "#" in value:
        raise EvidenceViolation(f"{kind} must be one exact Markdown path")
    path = PurePosixPath(value)
    if path.is_absolute() or path.suffix != ".md" or ".." in path.parts:
        raise EvidenceViolation(f"{kind} must be a repository-relative Markdown path")
    if any(token in value for token in ("*", "?", "{", "}")):
        raise EvidenceViolation(f"{kind} must not contain discovery syntax")
    if marker is not None and marker not in path.name:
        raise EvidenceViolation(f"{kind} must name an exact {marker} report")
    return value


def _exact_ref(value: str, *, prefix: str | None = None) -> str:
    path, separator, identity = value.rpartition("#")
    if not separator or LIFECYCLE_ID.fullmatch(identity) is None:
        raise EvidenceViolation(f"{value!r} is not one exact Markdown identity")
    _exact_markdown_path(path, kind="identity path")
    if prefix is not None and not identity.startswith(prefix):
        raise EvidenceViolation(f"{value!r} must name a {prefix} identity")
    return value


def _normalise_outcomes(
    outcomes: Mapping[str, CardOutcome | str],
) -> Mapping[str, CardOutcome]:
    normalised: dict[str, CardOutcome] = {}
    for card, raw_outcome in outcomes.items():
        _exact_ref(card, prefix="IMPL-")
        try:
            outcome = CardOutcome(raw_outcome)
        except ValueError as error:
            raise EvidenceViolation(
                f"invalid verification outcome {raw_outcome!r}"
            ) from error
        normalised[card] = outcome
    return MappingProxyType(normalised)


def _normalise_iv_cards(
    iv_cards: Mapping[str, frozenset[str] | set[str] | tuple[str, ...]],
) -> Mapping[str, frozenset[str]]:
    normalised: dict[str, frozenset[str]] = {}
    for finding, cards in iv_cards.items():
        _exact_ref(finding, prefix="IV-")
        exact_cards = frozenset(_exact_ref(card, prefix="IMPL-") for card in cards)
        if not exact_cards:
            raise EvidenceViolation(f"{finding} must name at least one card")
        normalised[finding] = exact_cards
    return MappingProxyType(normalised)


@dataclass(frozen=True)
class GlobalChecks:
    """Checks that stay global even when the per-card walk is selective."""

    full_regression: bool
    quality_gates: bool
    holistic_audit: bool

    @property
    def missing(self) -> tuple[str, ...]:
        return tuple(
            label
            for label, passed in (
                ("full regression", self.full_regression),
                ("quality gates", self.quality_gates),
                ("holistic audit", self.holistic_audit),
            )
            if not passed
        )

    def require_complete(self) -> None:
        if self.missing:
            raise EvidenceViolation(
                "every verification, including a selective pass, requires: "
                + ", ".join(self.missing)
            )


@dataclass(frozen=True)
class EffectBatch:
    """One effect branch, with a stable origin and replaceable latest source."""

    branch_origin: str
    source_report: str
    refs: tuple[str, ...]

    def __post_init__(self) -> None:
        _exact_markdown_path(self.branch_origin, kind="effect branch origin")
        _exact_markdown_path(self.source_report, kind="effect source")
        if not self.refs:
            raise EvidenceViolation("an effect batch must contain at least one EFF ref")
        for ref in self.refs:
            _exact_ref(ref, prefix="EFF-")
            if ref.rpartition("#")[0] != self.source_report:
                raise EvidenceViolation(
                    "every emitted EFF ref must belong to its exact outcome report"
                )


@dataclass(frozen=True)
class EnteringRefAccounting:
    ref: str
    subject: str
    prior_cycle_count: int
    current_cycle_cost: int

    def __post_init__(self) -> None:
        _exact_ref(self.ref)
        if not self.subject.strip():
            raise EvidenceViolation("entering-ref subject must be non-empty")
        if self.prior_cycle_count < 0:
            raise EvidenceViolation("prior cycle count must be non-negative")
        if self.current_cycle_cost < 1:
            raise EvidenceViolation("current cycle cost must be positive")


class VerificationRoute(StrEnum):
    INITIAL = "initial"
    SELECTIVE_REPAIR = "selective repair"
    PARTIAL_REPAIR = "partial repair"


class ImplementationRoute(StrEnum):
    INITIAL = "initial"
    REPAIR = "repair"


@dataclass(frozen=True)
class ImplementationInvocation:
    route: ImplementationRoute
    guide: str
    repair_cards: frozenset[str]
    verification_feedback: str | None
    interface_gate_open: bool
    prelude: str | None
    command: str


@dataclass(frozen=True)
class ImplementationAttemptAdmission:
    """A preflight accepted before `/start-impl` can launch agents."""

    guide: str
    delivery_round: int
    attempted_cards: frozenset[str]
    verification_feedback: str | None

    def __post_init__(self) -> None:
        _exact_markdown_path(self.guide, kind="implementation-attempt guide")
        if not 1 <= self.delivery_round <= 5:
            raise EvidenceViolation(
                "implementation-attempt round must be between one and five"
            )
        if not self.attempted_cards:
            raise EvidenceViolation("implementation-attempt admission needs cards")
        for card in self.attempted_cards:
            _exact_ref(card, prefix="IMPL-")
        if self.verification_feedback is not None:
            _exact_markdown_path(
                self.verification_feedback,
                kind="implementation-attempt verification feedback",
                marker="-verify-report-",
            )


@dataclass(frozen=True)
class VerificationInvocation:
    route: VerificationRoute
    guide: str
    implementation_report: str
    implementation_order: int
    chain_head_implementation_order: int
    interface_gate_open: bool
    prelude: str | None
    command: str


def invocation_interface_gate_open(
    *,
    interface_cards: frozenset[str],
    independently_verified_cards: frozenset[str],
    phase_contract_tests_green: bool,
) -> bool:
    """Open the target signatures only on independent closure plus green tests."""

    for card in interface_cards | independently_verified_cards:
        _exact_ref(card, prefix="IMPL-")
    return (
        bool(interface_cards)
        and phase_contract_tests_green
        and interface_cards <= independently_verified_cards
    )


def plan_implementation_invocation(
    *,
    route: ImplementationRoute | str,
    guide: str,
    repair_cards: frozenset[str] = frozenset(),
    verification_feedback: str | None = None,
    interface_gate_open: bool,
) -> ImplementationInvocation:
    """Return the exact initial or gate-aware selective-repair invocation."""

    try:
        exact_route = ImplementationRoute(route)
    except ValueError as error:
        raise EvidenceViolation(f"unknown implementation route {route!r}") from error
    _exact_markdown_path(guide, kind="implementation guide")
    for card in repair_cards:
        _exact_ref(card, prefix="IMPL-")
        if card.rpartition("#")[0] != guide:
            raise ScopeViolation("repair card belongs to another guide")
    if exact_route is ImplementationRoute.INITIAL:
        if repair_cards or verification_feedback is not None:
            raise EvidenceViolation(
                "initial implementation accepts no repair cards or verification feedback"
            )
        return ImplementationInvocation(
            route=exact_route,
            guide=guide,
            repair_cards=frozenset(),
            verification_feedback=None,
            interface_gate_open=interface_gate_open,
            prelude=None,
            command=f"/start-impl {guide}",
        )
    if not repair_cards or verification_feedback is None:
        raise EvidenceViolation(
            "repair implementation requires exact cards and verification feedback"
        )
    _exact_markdown_path(
        verification_feedback,
        kind="repair verification feedback",
        marker="-verify-report-",
    )
    repair_ids = ",".join(sorted(card.rpartition("#")[2] for card in repair_cards))
    # An open gate carries the path as an argument a validator reads, so the
    # prelude that announced it is retired rather than merely satisfied: printing
    # a path the caller already holds proves nothing. The closed branch keeps it,
    # because there the path reaches the callee by no other route.
    prelude = (
        None
        if interface_gate_open
        else f"Verification feedback: {verification_feedback}"
    )
    command = f"/start-impl {guide} {repair_ids}"
    if interface_gate_open:
        command += f" {verification_feedback}"
    return ImplementationInvocation(
        route=exact_route,
        guide=guide,
        repair_cards=repair_cards,
        verification_feedback=verification_feedback,
        interface_gate_open=interface_gate_open,
        prelude=prelude,
        command=command,
    )


def plan_verification_invocation(
    *,
    route: VerificationRoute | str,
    guide: str,
    implementation_report: str,
    implementation_order: int,
    chain_head_implementation_order: int,
    interface_gate_open: bool,
) -> VerificationInvocation:
    """Return the only legal command form; every route requires exact evidence."""

    try:
        exact_route = VerificationRoute(route)
    except ValueError as error:
        raise EvidenceViolation(f"unknown verification route {route!r}") from error
    _exact_markdown_path(guide, kind="verification guide")
    _exact_markdown_path(
        implementation_report,
        kind="verification implementation report",
        marker="-impl-report-",
    )
    if implementation_order < 1 or chain_head_implementation_order < 0:
        raise EvidenceViolation("implementation evidence order is invalid")
    if implementation_order <= chain_head_implementation_order:
        raise EvidenceViolation(
            "every verification route requires implementation evidence newer "
            "than the verification-chain head"
        )
    # Same rule as the repair prelude above: an open gate names the report as the
    # second argument, so the announcement is retired; a closed gate still needs it.
    prelude = (
        None
        if interface_gate_open
        else f"Implementation report under test: {implementation_report}"
    )
    command = (
        f"/impl-verify {guide} {implementation_report}"
        if interface_gate_open
        else f"/impl-verify {guide}"
    )
    return VerificationInvocation(
        route=exact_route,
        guide=guide,
        implementation_report=implementation_report,
        implementation_order=implementation_order,
        chain_head_implementation_order=chain_head_implementation_order,
        interface_gate_open=interface_gate_open,
        prelude=prelude,
        command=command,
    )


@dataclass(frozen=True)
class PhasePointers:
    entry_projection: str | None
    root_sources: tuple[str, ...]
    work_source: str
    effect_source: str | None
    closure_guide: str
    current_guide: str
    pending_implementation_attempt: ImplementationAttemptAdmission | None = None
    latest_implementation_report: str | None = None
    verification_chain_head: str | None = None
    outcome_pending: tuple[str, ...] = ()
    effect_queue: tuple[EffectBatch, ...] = ()
    current_effect_source: str | None = None
    repair_cards: frozenset[str] = frozenset()
    invocation_interface_cards: frozenset[str] = frozenset()
    target_open_refs: frozenset[str] = frozenset()
    global_open_set: frozenset[str] = frozenset()
    global_left: frozenset[str] = frozenset()
    global_entered: frozenset[str] = frozenset()
    target_subset: frozenset[str] = frozenset()
    entering_ref_accounting: tuple[EnteringRefAccounting, ...] = ()
    delivery_round: int = 0

    def __post_init__(self) -> None:
        if self.entry_projection is not None:
            _exact_markdown_path(self.entry_projection, kind="entry projection")
        if not self.root_sources:
            raise EvidenceViolation("root_sources must contain at least one report")
        if len(set(self.root_sources)) != len(self.root_sources):
            raise EvidenceViolation("root_sources must be ordered and duplicate-free")
        for source in self.root_sources:
            _exact_markdown_path(source, kind="root source")
        if (
            self.entry_projection is not None
            and self.entry_projection in self.root_sources
        ):
            raise EvidenceViolation("a combined entry projection is not a root source")
        _exact_markdown_path(self.work_source, kind="work source")
        if self.effect_source is not None:
            _exact_markdown_path(self.effect_source, kind="effect source")
            if self.effect_source == self.entry_projection:
                raise EvidenceViolation("an entry projection is never an effect source")
        _exact_markdown_path(self.closure_guide, kind="closure guide")
        _exact_markdown_path(self.current_guide, kind="current guide")
        if self.pending_implementation_attempt is not None:
            pending = self.pending_implementation_attempt
            if pending.guide != self.current_guide:
                raise EvidenceViolation(
                    "pending implementation attempt belongs to another guide"
                )
            if pending.delivery_round != self.delivery_round:
                raise EvidenceViolation(
                    "pending implementation attempt must match delivery round"
                )
            if pending.verification_feedback != self.verification_chain_head:
                raise EvidenceViolation(
                    "pending implementation attempt must bind the current verification head"
                )
        if self.latest_implementation_report is not None:
            _exact_markdown_path(
                self.latest_implementation_report,
                kind="latest implementation report",
                marker="-impl-report-",
            )
        if self.verification_chain_head is not None:
            _exact_markdown_path(
                self.verification_chain_head,
                kind="verification chain head",
                marker="-verify-report-",
            )
        for source in self.outcome_pending:
            _exact_markdown_path(source, kind="pending outcome source")
        expected_pending = (
            self.root_sources[-len(self.outcome_pending) :]
            if self.outcome_pending
            else ()
        )
        if self.outcome_pending != expected_pending:
            raise EvidenceViolation("outcome_pending must be an ordered root suffix")
        branch_origins = tuple(batch.branch_origin for batch in self.effect_queue)
        if len(set(branch_origins)) != len(branch_origins):
            raise EvidenceViolation("effect queue contains duplicate branches")
        if self.current_effect_source is not None:
            _exact_markdown_path(
                self.current_effect_source, kind="current effect source"
            )
        if self.effect_source is None and self.current_effect_source is not None:
            raise EvidenceViolation(
                "current_effect_source requires an exact effect_source"
            )
        if (
            self.current_effect_source is not None
            and self.current_effect_source != self.effect_source
        ):
            raise EvidenceViolation(
                "current_effect_source must equal the active effect_source"
            )
        for card in self.repair_cards | self.invocation_interface_cards:
            _exact_ref(card, prefix="IMPL-")
        for ref in (
            self.target_open_refs
            | self.global_open_set
            | self.global_left
            | self.global_entered
            | self.target_subset
        ):
            _exact_ref(ref)
        if self.target_open_refs != self.target_subset:
            raise ScopeViolation(
                "target_open_refs must equal the current target subset"
            )
        if not self.target_subset <= self.global_open_set:
            raise ScopeViolation("target subset must be contained in global O(n)")
        accounting_refs = tuple(item.ref for item in self.entering_ref_accounting)
        if len(set(accounting_refs)) != len(accounting_refs):
            raise EvidenceViolation("entering-ref accounting contains duplicate refs")
        if set(accounting_refs) != set(self.global_entered):
            raise EvidenceViolation(
                "every globally entering ref requires exactly one accounting row"
            )
        if self.delivery_round < 0 or self.delivery_round > 5:
            raise EvidenceViolation("delivery round must be between zero and five")

    def render(self) -> str:
        def shown(values: object) -> str:
            if isinstance(values, (frozenset, set)):
                return "[" + ", ".join(sorted(values)) + "]"
            if isinstance(values, tuple):
                return "[" + ", ".join(str(value) for value in values) + "]"
            return "none" if values is None else str(values)

        effect_queue = tuple(
            f"{batch.branch_origin}->{batch.source_report}#"
            f"{{{','.join(ref.rpartition('#')[2] for ref in batch.refs)}}}"
            for batch in self.effect_queue
        )
        accounting = tuple(
            f"{item.ref}|{item.subject}|{item.prior_cycle_count}|"
            f"{item.current_cycle_cost}"
            for item in self.entering_ref_accounting
        )
        pending = self.pending_implementation_attempt
        pending_shown = (
            None
            if pending is None
            else (
                f"{pending.guide}|round={pending.delivery_round}|"
                f"cards={','.join(sorted(pending.attempted_cards))}|"
                f"feedback={pending.verification_feedback or 'none'}"
            )
        )
        rows = (
            ("entry_projection", self.entry_projection),
            ("root_sources", self.root_sources),
            ("work_source", self.work_source),
            ("effect_source", self.effect_source),
            ("outcome_pending", self.outcome_pending),
            ("effect_queue", effect_queue),
            ("current_effect_source", self.current_effect_source),
            ("closure_guide", self.closure_guide),
            ("current_guide", self.current_guide),
            ("pending_implementation_attempt", pending_shown),
            ("latest_impl_report", self.latest_implementation_report),
            ("verification_chain_head", self.verification_chain_head),
            ("repair_cards", self.repair_cards),
            ("invocation_interface_cards", self.invocation_interface_cards),
            ("target_open_refs", self.target_open_refs),
            ("O(n)", self.global_open_set),
            ("left(n)", self.global_left),
            ("entered(n)", self.global_entered),
            ("target_subset", self.target_subset),
            ("entering_ref_accounting", accounting),
            ("delivery_round", f"{self.delivery_round}/5"),
        )
        return "\n".join(f"{label}: {shown(value)}" for label, value in rows)


@dataclass(frozen=True)
class ImplementationEvidence:
    report: str
    guide: str
    order: int
    attempted_cards: frozenset[str]
    feedback_verification: str | None = None

    def __post_init__(self) -> None:
        _exact_markdown_path(
            self.report, kind="implementation evidence", marker="-impl-report-"
        )
        _exact_markdown_path(self.guide, kind="implementation guide")
        if self.order < 1:
            raise EvidenceViolation("implementation evidence order must be positive")
        if not self.attempted_cards:
            raise EvidenceViolation("implementation evidence must name attempted cards")
        for card in self.attempted_cards:
            _exact_ref(card, prefix="IMPL-")
        if self.feedback_verification is not None:
            _exact_markdown_path(
                self.feedback_verification,
                kind="feedback verification",
                marker="-verify-report-",
            )


@dataclass(frozen=True)
class VerificationEvidence:
    report: str
    guide: str
    implementation_report: str
    implementation_order: int
    previous_verification_report: str | None
    outcomes: Mapping[str, CardOutcome | str]
    target_open_ivs: Mapping[str, frozenset[str] | set[str] | tuple[str, ...]]
    global_checks: GlobalChecks

    def __post_init__(self) -> None:
        _exact_markdown_path(
            self.report, kind="verification evidence", marker="-verify-report-"
        )
        _exact_markdown_path(self.guide, kind="verification guide")
        _exact_markdown_path(
            self.implementation_report,
            kind="verified implementation report",
            marker="-impl-report-",
        )
        if self.implementation_order < 1:
            raise EvidenceViolation("verified implementation order must be positive")
        if self.previous_verification_report is not None:
            _exact_markdown_path(
                self.previous_verification_report,
                kind="previous verification report",
                marker="-verify-report-",
            )
        object.__setattr__(self, "outcomes", _normalise_outcomes(self.outcomes))
        object.__setattr__(
            self, "target_open_ivs", _normalise_iv_cards(self.target_open_ivs)
        )


@dataclass(frozen=True)
class DirectTargetIVOriginProvenance:
    """One direct target IV linked to its original card and sole origin OP.

    This is a finite bridge for the first direct-IV replan only.  The current
    dirty verification remains the guide's sole direct root; the original card
    and OP are frozen proof that lets the repair card retain the Markdown
    closure source.  It is deliberately not an ancestry collection.
    """

    current_head: str
    direct_current_iv: str
    origin_card: str
    direct_current_iv_cards: frozenset[str] | set[str] | tuple[str, ...]
    origin_op: str
    origin_card_sources: frozenset[str] | set[str] | tuple[str, ...]

    def __post_init__(self) -> None:
        _exact_markdown_path(
            self.current_head,
            kind="direct-origin target-IV current dirty verification report",
            marker="-verify-report-",
        )
        _exact_ref(self.direct_current_iv, prefix="IV-")
        _exact_ref(self.origin_card, prefix="IMPL-")
        exact_direct_cards = frozenset(
            _exact_ref(card, prefix="IMPL-") for card in self.direct_current_iv_cards
        )
        _exact_ref(self.origin_op, prefix="OP-")
        exact_direct_origin_sources = frozenset(
            _exact_ref(source, prefix="OP-") for source in self.origin_card_sources
        )
        if not self.origin_op.rpartition("#")[0].startswith("docs/audits/"):
            raise EvidenceViolation(
                "direct-origin OP must be one exact docs/audits source finding"
            )
        direct_origin_iv_report = self.direct_current_iv.rpartition("#")[0]
        if direct_origin_iv_report != self.current_head:
            raise EvidenceViolation(
                "direct-origin current IV must belong to its exact dirty verification report"
            )
        if exact_direct_cards != frozenset({self.origin_card}):
            raise EvidenceViolation(
                "direct-origin current IV must name only the exact original guide card"
            )
        if exact_direct_origin_sources != frozenset({self.origin_op}):
            raise EvidenceViolation(
                "direct-origin original guide card must have the origin OP as its sole source"
            )
        object.__setattr__(self, "direct_current_iv_cards", exact_direct_cards)
        object.__setattr__(self, "origin_card_sources", exact_direct_origin_sources)


@dataclass(frozen=True)
class CarriedTargetIVProvenance:
    """One narrow, immutable transitive lineage for a current target-IV replan.

    The direct IV remains the finding emitted by the active dirty verification.
    A predecessor IV may be carried only when the current dirty verification's
    complete parent set names its exact report, and one canonical OP may
    accompany it only when that OP's complete parent set names this direct
    current IV.  The caller derives all of these facts from committed Markdown;
    this value only freezes and validates them in memory.
    """

    current_head: str
    direct_current_iv: str
    predecessor_report: str
    current_head_predecessor_reports: frozenset[str] | set[str] | tuple[str, ...]
    carried_predecessor_iv: str
    canonical_op: str
    canonical_op_parents: frozenset[str] | set[str] | tuple[str, ...]

    def __post_init__(self) -> None:
        _exact_markdown_path(
            self.current_head,
            kind="carried target-IV current dirty verification report",
            marker="-verify-report-",
        )
        _exact_ref(self.direct_current_iv, prefix="IV-")
        _exact_markdown_path(
            self.predecessor_report,
            kind="carried target-IV predecessor report",
            marker="-verify-report-",
        )
        exact_current_predecessors = frozenset(
            _exact_markdown_path(
                report,
                kind="carried target-IV current-head predecessor report",
                marker="-verify-report-",
            )
            for report in self.current_head_predecessor_reports
        )
        _exact_ref(self.carried_predecessor_iv, prefix="IV-")
        _exact_ref(self.canonical_op, prefix="OP-")
        if not self.canonical_op.rpartition("#")[0].startswith("docs/audits/"):
            raise EvidenceViolation(
                "canonical OP must be one exact docs/audits source finding"
            )
        exact_parents = frozenset(
            _exact_ref(parent, prefix="IV-") for parent in self.canonical_op_parents
        )
        if self.direct_current_iv.rpartition("#")[0] != self.current_head:
            raise EvidenceViolation(
                "direct current IV must belong to its exact current dirty verification report"
            )
        if self.carried_predecessor_iv.rpartition("#")[0] != self.predecessor_report:
            raise EvidenceViolation(
                "carried predecessor IV must belong to its exact predecessor report"
            )
        if exact_current_predecessors != frozenset({self.predecessor_report}):
            raise EvidenceViolation(
                "current dirty verification parent set must contain only the exact predecessor report"
            )
        if exact_parents != frozenset({self.direct_current_iv}):
            raise EvidenceViolation(
                "canonical OP parent set must contain only the direct current IV"
            )
        object.__setattr__(
            self, "current_head_predecessor_reports", exact_current_predecessors
        )
        object.__setattr__(self, "canonical_op_parents", exact_parents)


@dataclass(frozen=True)
class RecarriedTargetIVProvenance:
    """One fixed two-hop IV lineage with its canonical and origin OP proofs.

    This is intentionally a separate shape from ``CarriedTargetIVProvenance``.
    It admits exactly one current IV, one immediate predecessor IV, one ancestor
    IV, one canonical OP, and one origin OP.  The original guide card is proof
    connecting the ancestor IV to the origin OP; it is not a sixth finding and
    no arbitrary ancestry collection is accepted.
    """

    current_head: str
    direct_current_iv: str
    immediate_predecessor_report: str
    current_head_parent_reports: frozenset[str] | set[str] | tuple[str, ...]
    immediate_predecessor_iv: str
    ancestor_report: str
    immediate_predecessor_parent_reports: frozenset[str] | set[str] | tuple[str, ...]
    ancestor_iv: str
    canonical_op: str
    canonical_op_parents: frozenset[str] | set[str] | tuple[str, ...]
    origin_card: str
    ancestor_iv_cards: frozenset[str] | set[str] | tuple[str, ...]
    origin_op: str
    origin_card_sources: frozenset[str] | set[str] | tuple[str, ...]

    def __post_init__(self) -> None:
        _exact_markdown_path(
            self.current_head,
            kind="re-carried target-IV current dirty verification report",
            marker="-verify-report-",
        )
        _exact_ref(self.direct_current_iv, prefix="IV-")
        _exact_markdown_path(
            self.immediate_predecessor_report,
            kind="re-carried target-IV immediate predecessor report",
            marker="-verify-report-",
        )
        exact_current_parents = frozenset(
            _exact_markdown_path(
                report,
                kind="re-carried target-IV current-head parent report",
                marker="-verify-report-",
            )
            for report in self.current_head_parent_reports
        )
        _exact_ref(self.immediate_predecessor_iv, prefix="IV-")
        _exact_markdown_path(
            self.ancestor_report,
            kind="re-carried target-IV ancestor report",
            marker="-verify-report-",
        )
        exact_immediate_parents = frozenset(
            _exact_markdown_path(
                report,
                kind="re-carried target-IV immediate-predecessor parent report",
                marker="-verify-report-",
            )
            for report in self.immediate_predecessor_parent_reports
        )
        _exact_ref(self.ancestor_iv, prefix="IV-")
        _exact_ref(self.canonical_op, prefix="OP-")
        _exact_ref(self.origin_card, prefix="IMPL-")
        exact_ancestor_cards = frozenset(
            _exact_ref(card, prefix="IMPL-") for card in self.ancestor_iv_cards
        )
        _exact_ref(self.origin_op, prefix="OP-")
        exact_origin_sources = frozenset(
            _exact_ref(source, prefix="OP-") for source in self.origin_card_sources
        )
        exact_canonical_parents = frozenset(
            _exact_ref(parent, prefix="IV-") for parent in self.canonical_op_parents
        )
        for label, op in (
            ("canonical OP", self.canonical_op),
            ("origin OP", self.origin_op),
        ):
            if not op.rpartition("#")[0].startswith("docs/audits/"):
                raise EvidenceViolation(
                    f"{label} must be one exact docs/audits source finding"
                )
        reports = (
            self.current_head,
            self.immediate_predecessor_report,
            self.ancestor_report,
        )
        if len(set(reports)) != 3:
            raise EvidenceViolation(
                "re-carried target-IV ancestry requires three distinct reports"
            )
        findings = (
            self.direct_current_iv,
            self.immediate_predecessor_iv,
            self.ancestor_iv,
            self.canonical_op,
            self.origin_op,
        )
        if len(set(findings)) != 5:
            raise EvidenceViolation(
                "re-carried target-IV provenance requires exactly five distinct refs"
            )
        if self.direct_current_iv.rpartition("#")[0] != self.current_head:
            raise EvidenceViolation(
                "re-carried direct current IV must belong to its exact current head"
            )
        if (
            self.immediate_predecessor_iv.rpartition("#")[0]
            != self.immediate_predecessor_report
        ):
            raise EvidenceViolation(
                "re-carried immediate predecessor IV must belong to its exact report"
            )
        if self.ancestor_iv.rpartition("#")[0] != self.ancestor_report:
            raise EvidenceViolation(
                "re-carried ancestor IV must belong to its exact report"
            )
        if exact_current_parents != frozenset({self.immediate_predecessor_report}):
            raise EvidenceViolation(
                "current dirty verification parent set must contain only the exact immediate predecessor report"
            )
        if exact_immediate_parents != frozenset({self.ancestor_report}):
            raise EvidenceViolation(
                "immediate predecessor parent set must contain only the exact ancestor report"
            )
        if exact_canonical_parents != frozenset({self.immediate_predecessor_iv}):
            raise EvidenceViolation(
                "canonical OP parent set must contain only the immediate predecessor IV"
            )
        if exact_ancestor_cards != frozenset({self.origin_card}):
            raise EvidenceViolation(
                "ancestor IV must name only the exact original guide card"
            )
        if exact_origin_sources != frozenset({self.origin_op}):
            raise EvidenceViolation(
                "original guide card must have the origin OP as its sole source"
            )
        object.__setattr__(self, "current_head_parent_reports", exact_current_parents)
        object.__setattr__(
            self,
            "immediate_predecessor_parent_reports",
            exact_immediate_parents,
        )
        object.__setattr__(self, "canonical_op_parents", exact_canonical_parents)
        object.__setattr__(self, "ancestor_iv_cards", exact_ancestor_cards)
        object.__setattr__(self, "origin_card_sources", exact_origin_sources)


@dataclass(frozen=True)
class TargetIVReplanEvidence:
    """Immutable Markdown-derived lineage for one target-IV replan guide.

    ``source_reports`` is the guide's direct root only.  The direct-origin
    form, one-hop carried form, and separate fixed five-ref
    re-carried form hold typed transitive provenance, never additional direct
    roots.  The caller derives those facts from committed Markdown; this oracle
    validates them in memory and never opens a path, discovers artifacts, or
    persists a second lifecycle store.
    """

    guide: str
    source_reports: frozenset[str] | set[str] | tuple[str, ...]
    card_sources: Mapping[str, frozenset[str] | set[str] | tuple[str, ...]]
    direct_origin_provenance: DirectTargetIVOriginProvenance | None = None
    carried_provenance: CarriedTargetIVProvenance | None = None
    recarried_provenance: RecarriedTargetIVProvenance | None = None

    def __post_init__(self) -> None:
        _exact_markdown_path(self.guide, kind="target IV replan guide")
        exact_source_reports = frozenset(
            _exact_markdown_path(source, kind="target IV replan source report")
            for source in self.source_reports
        )
        if not exact_source_reports:
            raise EvidenceViolation(
                "target IV replan evidence requires complete guide source reports"
            )
        direct_origin = self.direct_origin_provenance
        if direct_origin is not None and not isinstance(
            direct_origin, DirectTargetIVOriginProvenance
        ):
            raise EvidenceViolation(
                "direct-origin target-IV provenance must be immutable DirectTargetIVOriginProvenance"
            )
        carried = self.carried_provenance
        if carried is not None and not isinstance(carried, CarriedTargetIVProvenance):
            raise EvidenceViolation(
                "carried target-IV provenance must be immutable CarriedTargetIVProvenance"
            )
        recarried = self.recarried_provenance
        if recarried is not None and not isinstance(
            recarried, RecarriedTargetIVProvenance
        ):
            raise EvidenceViolation(
                "re-carried target-IV provenance must be immutable RecarriedTargetIVProvenance"
            )
        provenance_forms = tuple(
            provenance
            for provenance in (direct_origin, carried, recarried)
            if provenance is not None
        )
        if len(provenance_forms) > 1:
            raise EvidenceViolation(
                "target-IV provenance must use either one direct-origin, one-carry, "
                "or re-carry shape, never more than one"
            )
        direct_origin_reports = (
            frozenset({direct_origin.origin_op.rpartition("#")[0]})
            if direct_origin is not None
            else frozenset()
        )
        carried_reports = (
            frozenset(
                {
                    carried.predecessor_report,
                    carried.canonical_op.rpartition("#")[0],
                }
            )
            if carried is not None
            else frozenset()
        )
        recarried_reports = (
            frozenset(
                {
                    recarried.immediate_predecessor_report,
                    recarried.ancestor_report,
                    recarried.canonical_op.rpartition("#")[0],
                    recarried.origin_op.rpartition("#")[0],
                }
            )
            if recarried is not None
            else frozenset()
        )
        permitted_reports = (
            exact_source_reports
            | direct_origin_reports
            | carried_reports
            | recarried_reports
        )
        exact_card_sources: dict[str, frozenset[str]] = {}
        for card, sources in self.card_sources.items():
            exact_card = _exact_ref(card, prefix="IMPL-")
            exact_sources = frozenset(_exact_ref(source) for source in sources)
            if not exact_sources:
                raise EvidenceViolation(
                    "target IV replan evidence requires sources for every mapped card"
                )
            if {
                source.rpartition("#")[0] for source in exact_sources
            } - permitted_reports:
                raise EvidenceViolation(
                    "target IV replan card sources must belong to its direct or typed transitive provenance reports"
                )
            exact_card_sources[exact_card] = exact_sources
        object.__setattr__(self, "source_reports", exact_source_reports)
        object.__setattr__(self, "card_sources", MappingProxyType(exact_card_sources))


def select_repair_cards(
    *,
    target_cards: frozenset[str],
    latest_measured_outcomes: Mapping[str, CardOutcome | str],
    changed_declared_scope: frozenset[str] = frozenset(),
) -> frozenset[str]:
    """Select only dirty cards plus prior cards whose declared scope changed."""

    exact_targets = frozenset(_exact_ref(card, prefix="IMPL-") for card in target_cards)
    if not exact_targets:
        raise ScopeViolation("repair selection requires target cards")
    outsiders = (set(latest_measured_outcomes) | set(changed_declared_scope)) - set(
        exact_targets
    )
    if outsiders:
        raise ScopeViolation(
            "repair selection contains non-target cards: "
            + ", ".join(sorted(outsiders))
        )
    outcomes = _normalise_outcomes(latest_measured_outcomes)
    repairable = {
        card for card, outcome in outcomes.items() if outcome in REPAIRABLE_OUTCOMES
    }
    return frozenset(repairable | set(changed_declared_scope))


@dataclass(frozen=True)
class LineageClassification:
    target_findings: frozenset[str]
    target_cards: frozenset[str]
    target_open: frozenset[str]
    legacy_open: frozenset[str]


def classify_open_lineage(
    *,
    open_refs: frozenset[str],
    target_sources: frozenset[str],
    card_sources: Mapping[str, frozenset[str]],
    iv_cards: Mapping[str, frozenset[str]],
) -> LineageClassification:
    """Derive target/legacy classification by fixed point from exact Markdown refs."""

    target_findings = {_exact_ref(ref) for ref in target_sources}
    normalised_card_sources = {
        _exact_ref(card, prefix="IMPL-"): frozenset(_exact_ref(ref) for ref in sources)
        for card, sources in card_sources.items()
    }
    normalised_ivs = _normalise_iv_cards(iv_cards)
    target_cards: set[str] = set()
    changed = True
    while changed:
        changed = False
        for card, sources in normalised_card_sources.items():
            if card not in target_cards and sources & target_findings:
                target_cards.add(card)
                changed = True
        for finding, named_cards in normalised_ivs.items():
            if finding not in target_findings and named_cards & target_cards:
                target_findings.add(finding)
                changed = True
    exact_open = frozenset(_exact_ref(ref) for ref in open_refs)
    target_open = exact_open & target_findings
    return LineageClassification(
        target_findings=frozenset(target_findings),
        target_cards=frozenset(target_cards),
        target_open=frozenset(target_open),
        legacy_open=frozenset(exact_open - target_open),
    )


@dataclass(frozen=True)
class IterationSnapshot:
    """One global open-set ledger observation, never a delivery round."""

    iteration: int
    open_set: frozenset[str]
    left: frozenset[str]
    entered: frozenset[str]
    target_subset: frozenset[str]

    @classmethod
    def derive(
        cls,
        *,
        iteration: int,
        previous_open: frozenset[str] | None,
        current_open: frozenset[str],
        target_subset: frozenset[str],
    ) -> IterationSnapshot:
        if iteration < 0 or (iteration == 0) != (previous_open is None):
            raise ContractViolation(
                "O(0) has no previous set; every later O(n) requires O(n-1)"
            )
        previous = frozenset() if previous_open is None else previous_open
        if not target_subset <= current_open:
            raise ScopeViolation("target subset must be a subset of O(n)")
        return cls(
            iteration=iteration,
            open_set=frozenset(current_open),
            left=frozenset(previous - current_open),
            entered=frozenset(current_open - previous) if iteration else frozenset(),
            target_subset=frozenset(target_subset),
        )

    def reject_entered_legacy(self, legacy_open: frozenset[str]) -> None:
        unexpected = self.entered & legacy_open
        if unexpected:
            raise ScopeViolation(
                f"entered({self.iteration}) contains refs outside target lineage: "
                + ", ".join(sorted(unexpected))
            )

    def render(self) -> str:
        def shown(name: str, values: frozenset[str]) -> str:
            return f"{name}={{{', '.join(sorted(values))}}}"

        return "; ".join(
            (
                shown(f"O({self.iteration})", self.open_set),
                shown(f"left({self.iteration})", self.left),
                shown(f"entered({self.iteration})", self.entered),
                shown("target", self.target_subset),
            )
        )


@dataclass
class OutcomeQueue:
    """Ordered roots, then ordered branches whose head is replaced in place."""

    root_pending: list[str]
    effect_pending: list[EffectBatch] = field(default_factory=list)
    current_source: str | None = None
    current_kind: str | None = None
    current_effect: EffectBatch | None = None

    @classmethod
    def from_roots(cls, roots: tuple[str, ...]) -> OutcomeQueue:
        if not roots:
            raise EvidenceViolation("outcome queue needs at least one root source")
        for root in roots:
            _exact_markdown_path(root, kind="outcome root source")
        return cls(root_pending=list(roots))

    def begin_next(self) -> str:
        if self.current_source is not None:
            raise TransitionViolation(
                "finish the current outcome before starting another"
            )
        if self.root_pending:
            self.current_source = self.root_pending.pop(0)
            self.current_kind = "root"
        elif self.effect_pending:
            batch = self.effect_pending[0]
            self.current_source = batch.source_report
            self.current_kind = "effect"
            self.current_effect = batch
        else:
            raise TransitionViolation("outcome queue is empty")
        return self.current_source

    def finish_current(
        self, *, outcome_report: str, emitted_effect_refs: tuple[str, ...]
    ) -> EffectBatch | None:
        if self.current_source is None:
            raise TransitionViolation("no outcome is currently running")
        _exact_markdown_path(outcome_report, kind="outcome report")
        batch = None
        if self.current_kind == "root":
            if emitted_effect_refs:
                batch = EffectBatch(
                    branch_origin=self.current_source,
                    source_report=outcome_report,
                    refs=emitted_effect_refs,
                )
                self.effect_pending.append(batch)
        elif self.current_kind == "effect":
            if self.current_effect is None or not self.effect_pending:
                raise TransitionViolation("effect outcome lost its current branch")
            if self.effect_pending[0] != self.current_effect:
                raise TransitionViolation("effect branch order changed while measuring")
            if emitted_effect_refs:
                batch = EffectBatch(
                    branch_origin=self.current_effect.branch_origin,
                    source_report=outcome_report,
                    refs=emitted_effect_refs,
                )
                self.effect_pending[0] = batch
            else:
                self.effect_pending.pop(0)
        else:
            raise TransitionViolation("outcome kind is missing")
        self.current_source = None
        self.current_kind = None
        self.current_effect = None
        return batch

    @property
    def empty(self) -> bool:
        return (
            not self.root_pending
            and not self.effect_pending
            and self.current_source is None
        )


@dataclass(frozen=True)
class BlockedHandover:
    stop_reason: StopReason
    phase_at_stop: Phase
    snapshot: PhasePointers
    triggering_evidence: str
    failed_global_checks: tuple[str, ...]
    unresolved_target_refs: frozenset[str]
    next_action: str

    def __post_init__(self) -> None:
        if not self.triggering_evidence.strip():
            raise EvidenceViolation("blocked handover needs triggering evidence")
        if not self.next_action.strip():
            raise EvidenceViolation("blocked handover needs one concrete next action")

    def render(self) -> str:
        failed = ", ".join(self.failed_global_checks) or "none"
        unresolved = ", ".join(sorted(self.unresolved_target_refs)) or "none"
        return "\n".join(
            (
                "state: BLOCKED",
                f"stop_reason: {self.stop_reason}",
                f"phase_at_stop: {self.phase_at_stop}",
                f"triggering_evidence: {self.triggering_evidence}",
                f"failed_global_checks: {failed}",
                f"unresolved_target_refs: {unresolved}",
                f"next_action: {self.next_action}",
                self.snapshot.render(),
            )
        )


class DeliveryPhaseMachine:
    """Validate one guide's delivery chain in memory.

    A guide prepares an executable attempt.  ``delivery_round`` advances only when
    that attempt's ``/start-impl`` begins, and the round ends at its fresh independent
    verification.  Guide execution waves and open-set ledger observations stay inside
    the attempt; a dirty verification's exact repair starts the next round.  Outcome
    measurement never advances ``delivery_round``.
    """

    MAX_DELIVERY_ROUNDS = 5
    GLOBAL_STALL_WINDOW = 2

    def __init__(
        self,
        *,
        pointers: PhasePointers,
        target_cards: frozenset[str],
        target_findings: frozenset[str],
    ) -> None:
        if not target_cards or not target_findings:
            raise ScopeViolation("delivery target must name cards and source findings")
        for card in target_cards:
            _exact_ref(card, prefix="IMPL-")
        for finding in target_findings:
            _exact_ref(finding)
        if pointers.outcome_pending != pointers.root_sources:
            raise EvidenceViolation(
                "a new delivery chain starts with every ordered root outcome pending"
            )
        if pointers.effect_source is not None:
            raise EvidenceViolation(
                "effect_source must be none before an EFF branch is dequeued"
            )
        if pointers.current_effect_source is not None or pointers.effect_queue:
            raise EvidenceViolation(
                "a new delivery chain cannot start inside an effect"
            )
        if pointers.delivery_round != 0:
            raise EvidenceViolation(
                "a new delivery chain must enter its first guide from delivery_round zero"
            )
        # A guide is admitted before its first executable attempt.  Round one begins
        # only when that guide's /start-impl evidence is accepted.
        self.pointers = pointers
        self.target_cards = target_cards
        self.target_findings = target_findings
        self.phase = Phase.IMPLEMENT
        self.terminal_reason: StopReason | None = None
        self.blocked_handover: BlockedHandover | None = None
        self.latest_measured_outcomes: dict[str, CardOutcome] = {}
        self.cumulative_outcomes: dict[str, CardOutcome] = {}
        self.open_target_ivs: dict[str, frozenset[str]] = {}
        self._latest_implementation: ImplementationEvidence | None = None
        self._last_verified_implementation_order = 0
        self._last_global_checks: GlobalChecks | None = None
        self._outcome_closing_head: str | None = None
        self._empty_left_streak = 0
        self._last_ledger_iteration = 0
        self.outcomes = OutcomeQueue.from_roots(pointers.outcome_pending)

    def _sync_outcome_pointers(self) -> None:
        self.pointers = replace(
            self.pointers,
            outcome_pending=tuple(self.outcomes.root_pending),
            effect_queue=tuple(self.outcomes.effect_pending),
            current_effect_source=(
                self.outcomes.current_source
                if self.outcomes.current_kind == "effect"
                else None
            ),
        )

    def begin_implementation_attempt(
        self,
        *,
        guide: str,
        attempted_cards: frozenset[str],
        changed_declared_scope: frozenset[str] = frozenset(),
    ) -> BlockedHandover | None:
        """Admit `/start-impl` before agents or an implementation report exist.

        The round limit is intentionally checked before guide/card validation: at the
        bound, a prospective sixth command is blocked without requiring a hypothetical
        report or allowing malformed prospective evidence to hide the terminal gate.
        """

        if self.phase not in {Phase.IMPLEMENT, Phase.VERIFY_DIRTY}:
            raise TransitionViolation(f"cannot begin implementation from {self.phase}")
        if self.pointers.pending_implementation_attempt is not None:
            raise TransitionViolation("an implementation attempt is already admitted")
        if self.pointers.delivery_round >= self.MAX_DELIVERY_ROUNDS:
            return self.stop(
                StopReason.BOUND,
                triggering_evidence=(
                    "delivery round bound reached: 5 completed implementation → "
                    "fresh-verification attempts; the next /start-impl attempt "
                    "would start delivery round 6 before agents or an "
                    "implementation report are created"
                ),
                next_action=(
                    "operator must open a new bounded run before the next "
                    "implementation attempt"
                ),
            )
        if self.phase is Phase.VERIFY_DIRTY and self.open_target_ivs:
            raise TransitionViolation(
                "an open target IV requires its replanned guide before another "
                "implementation attempt"
            )
        _exact_markdown_path(guide, kind="implementation-attempt guide")
        if guide != self.pointers.current_guide:
            raise EvidenceViolation("implementation attempt belongs to another guide")
        expected = self.required_implementation_cards(
            changed_declared_scope=changed_declared_scope
        )
        if attempted_cards != expected:
            raise ScopeViolation(
                "implementation attempt must equal the repair selection; "
                f"expected {sorted(expected)}, got {sorted(attempted_cards)}"
            )
        admission = ImplementationAttemptAdmission(
            guide=guide,
            delivery_round=self.pointers.delivery_round + 1,
            attempted_cards=attempted_cards,
            verification_feedback=self.pointers.verification_chain_head,
        )
        self.pointers = replace(
            self.pointers,
            delivery_round=admission.delivery_round,
            pending_implementation_attempt=admission,
        )
        return None

    def _reset_for_replanned_guide(
        self,
        *,
        guide: str,
        target_cards: frozenset[str],
        target_findings: frozenset[str],
        invocation_interface_cards: frozenset[str],
        work_source: str,
        target_open_refs: frozenset[str],
        global_open_set: frozenset[str],
        effect_source: str | None,
        current_effect_source: str | None,
    ) -> None:
        """Replace one guide's local verification chain without spending a round."""

        if self.pointers.pending_implementation_attempt is not None:
            raise TransitionViolation(
                "a replanned guide cannot replace an admitted implementation attempt"
            )

        self.target_cards = target_cards
        self.target_findings = target_findings
        self.latest_measured_outcomes = {}
        self.cumulative_outcomes = {}
        self.open_target_ivs = {}
        self._latest_implementation = None
        self._last_verified_implementation_order = 0
        self._last_global_checks = None
        self._outcome_closing_head = None
        self.pointers = replace(
            self.pointers,
            work_source=work_source,
            effect_source=effect_source,
            current_effect_source=current_effect_source,
            current_guide=guide,
            pending_implementation_attempt=None,
            latest_implementation_report=None,
            verification_chain_head=None,
            repair_cards=frozenset(),
            invocation_interface_cards=invocation_interface_cards,
            target_open_refs=target_open_refs,
            global_open_set=global_open_set,
            target_subset=target_open_refs,
        )
        self.phase = Phase.IMPLEMENT

    def record_iteration(
        self,
        snapshot: IterationSnapshot,
        *,
        entering_ref_accounting: tuple[EnteringRefAccounting, ...] = (),
        repair_cards: frozenset[str] = frozenset(),
        recurrence_refs: frozenset[str] = frozenset(),
    ) -> BlockedHandover | None:
        """Record one global ledger observation and apply automatic terminators.

        ``IterationSnapshot.iteration`` numbers observations of ``O(n)``.  It is
        deliberately independent from ``delivery_round``: all waves of one
        ``/start-impl`` attempt stay in its round, while a dirty repair → fresh
        verification attempt starts the next one.
        """

        if self.phase in {Phase.BLOCKED, Phase.SUCCESS}:
            raise TransitionViolation(f"delivery is already terminal: {self.phase}")
        if self.pointers.pending_implementation_attempt is not None:
            raise TransitionViolation(
                "cannot record a ledger observation while an implementation attempt is pending"
            )
        expected_iteration = self._last_ledger_iteration + 1
        if snapshot.iteration != expected_iteration:
            raise EvidenceViolation(
                f"expected ledger observation {expected_iteration}, "
                f"got {snapshot.iteration}"
            )
        accounting_refs = {item.ref for item in entering_ref_accounting}
        if accounting_refs != set(snapshot.entered):
            raise EvidenceViolation(
                "every globally entering ref requires exact subject/cycle/cost accounting"
            )
        if recurrence_refs - snapshot.entered:
            raise EvidenceViolation(
                "recurrence refs must be entering refs in this iteration"
            )
        for card in repair_cards:
            _exact_ref(card, prefix="IMPL-")
        self.pointers = replace(
            self.pointers,
            repair_cards=repair_cards,
            target_open_refs=snapshot.target_subset,
            global_open_set=snapshot.open_set,
            global_left=snapshot.left,
            global_entered=snapshot.entered,
            target_subset=snapshot.target_subset,
            entering_ref_accounting=entering_ref_accounting,
        )
        self._last_ledger_iteration = snapshot.iteration
        entered_legacy = snapshot.entered - snapshot.target_subset
        if entered_legacy:
            return self.stop(
                StopReason.SCOPE_GATE,
                triggering_evidence=(
                    f"entered({snapshot.iteration}) outside target lineage: "
                    + ", ".join(sorted(entered_legacy))
                ),
                next_action="operator must explicitly approve a new scoped run",
            )
        if recurrence_refs:
            return self.stop(
                StopReason.RECURRENCE,
                triggering_evidence=(
                    "non-converging entering subjects: "
                    + ", ".join(sorted(recurrence_refs))
                ),
                next_action="operator must decide whether the subject gets another cycle",
            )
        self._empty_left_streak = (
            self._empty_left_streak + 1 if not snapshot.left else 0
        )
        if self._empty_left_streak >= self.GLOBAL_STALL_WINDOW:
            return self.stop(
                StopReason.STALL,
                triggering_evidence=(
                    f"global left(n) was empty for {self._empty_left_streak} "
                    "consecutive ledger observations"
                ),
                next_action="operator must re-scope or end the work",
            )
        return None

    def required_implementation_cards(
        self, *, changed_declared_scope: frozenset[str] = frozenset()
    ) -> frozenset[str]:
        if self.open_target_ivs:
            raise TransitionViolation(
                "an open target IV requires its replanned guide before repair selection"
            )
        if not self.latest_measured_outcomes:
            outsiders = changed_declared_scope - self.target_cards
            if outsiders:
                raise ScopeViolation(
                    "declared-scope changes contain non-target cards: "
                    + ", ".join(sorted(outsiders))
                )
            return self.target_cards
        return select_repair_cards(
            target_cards=self.target_cards,
            latest_measured_outcomes=self.latest_measured_outcomes,
            changed_declared_scope=changed_declared_scope,
        )

    def accept_effect_guide(
        self,
        *,
        guide: str,
        target_cards: frozenset[str],
        invocation_interface_cards: frozenset[str],
    ) -> BlockedHandover | None:
        """Admit a guide for the next queued EFF branch; its attempt spends a round."""

        if self.phase is not Phase.EFFECT_PLAN or not self.outcomes.effect_pending:
            raise TransitionViolation("effect guide requires the next queued branch")
        _exact_markdown_path(guide, kind="effect guide")
        if not target_cards:
            raise ScopeViolation("effect guide must plan its emitted EFF refs")
        for card in target_cards | invocation_interface_cards:
            _exact_ref(card, prefix="IMPL-")
        batch = self.outcomes.effect_pending[0]
        all_effect_refs = frozenset(
            ref for pending in self.outcomes.effect_pending for ref in pending.refs
        )
        global_open = self.pointers.global_open_set | all_effect_refs
        target_open = self.pointers.target_open_refs | all_effect_refs
        self._reset_for_replanned_guide(
            guide=guide,
            target_cards=target_cards,
            target_findings=frozenset(batch.refs),
            invocation_interface_cards=invocation_interface_cards,
            work_source=batch.source_report,
            target_open_refs=frozenset(target_open),
            global_open_set=frozenset(global_open),
            effect_source=batch.source_report,
            current_effect_source=batch.source_report,
        )
        return None

    def accept_target_iv_guide(
        self,
        *,
        evidence: TargetIVReplanEvidence,
        target_cards: frozenset[str],
        invocation_interface_cards: frozenset[str],
    ) -> None:
        """Admit a replan for IVs emitted by the current dirty verification.

        The IVs must first appear in the current ledger observation with their exact
        entering-ref accounting.  Admission resets the local guide/cards/chain but the
        first ``/start-impl`` attempt, not this planning transition, spends the next
        delivery round.
        """

        if not isinstance(evidence, TargetIVReplanEvidence):
            raise EvidenceViolation(
                "target IV guide requires immutable TargetIVReplanEvidence"
            )
        if self.phase is not Phase.VERIFY_DIRTY or not self.open_target_ivs:
            raise TransitionViolation(
                "target IV guide requires a dirty verification with emitted target IVs"
            )
        guide = evidence.guide
        _exact_markdown_path(guide, kind="target IV guide")
        if not target_cards:
            raise ScopeViolation("target IV guide must plan its emitted IV refs")
        admitted_cards = target_cards | invocation_interface_cards
        for card in admitted_cards:
            _exact_ref(card, prefix="IMPL-")
        target_ivs = frozenset(self.open_target_ivs)
        chain_head = self.pointers.verification_chain_head
        if chain_head is None:
            raise EvidenceViolation(
                "target IV guide requires a verification-chain head"
            )
        if set(evidence.card_sources) != set(admitted_cards):
            raise EvidenceViolation(
                "target IV replan evidence must map exactly every admitted card"
            )
        if {card.rpartition("#")[0] for card in admitted_cards} != {guide}:
            raise ScopeViolation(
                "every target IV replan card must belong to its proposed guide"
            )
        card_sources = cast(Mapping[str, frozenset[str]], evidence.card_sources)
        direct_origin = getattr(evidence, "direct_origin_provenance", None)
        carried = getattr(evidence, "carried_provenance", None)
        recarried = getattr(evidence, "recarried_provenance", None)
        next_target_open_refs = self.pointers.target_open_refs
        if direct_origin is None and carried is None and recarried is None:
            # Preserve the original direct-only route exactly.  A current dirty
            # head remains its sole guide source and its IVs remain the sole
            # card sources and next target findings.
            if evidence.source_reports != frozenset({chain_head}):
                raise EvidenceViolation(
                    "target IV guide sources must equal the exact dirty verification report"
                )
            if any(sources - target_ivs for sources in card_sources.values()):
                raise EvidenceViolation(
                    "target IV replan card sources may name only current emitted target IV refs"
                )
            target_iv_sources = frozenset().union(
                *(card_sources[card] for card in target_cards)
            )
            if target_iv_sources != target_ivs:
                raise EvidenceViolation(
                    "target IV replan target-card sources must cover every emitted target IV"
                )
            if {finding.rpartition("#")[0] for finding in target_ivs} != {chain_head}:
                raise EvidenceViolation(
                    "target IV guide must be rooted only in the exact dirty verification report"
                )
            next_target_findings = target_ivs
        elif direct_origin is not None:
            # The finite direct-origin route binds one current IV to the exact
            # original target card it names and that card's sole originating
            # OP.  The dirty verification remains the only direct guide root;
            # the card and OP are typed closure proof, not general ancestry.
            assert isinstance(direct_origin, DirectTargetIVOriginProvenance)
            if direct_origin.current_head != chain_head:
                raise EvidenceViolation(
                    "direct-origin target-IV current report must equal the exact dirty verification head"
                )
            if target_ivs != frozenset({direct_origin.direct_current_iv}):
                raise EvidenceViolation(
                    "direct-origin target-IV replan requires exactly one direct current IV"
                )
            if (
                self.open_target_ivs[direct_origin.direct_current_iv]
                != direct_origin.direct_current_iv_cards
            ):
                raise EvidenceViolation(
                    "direct-origin current IV must name exactly its proven original guide card"
                )
            if direct_origin.origin_card not in self.target_cards:
                raise EvidenceViolation(
                    "direct-origin original guide card is not an active target card"
                )
            if (
                direct_origin.origin_card.rpartition("#")[0]
                != self.pointers.current_guide
            ):
                raise EvidenceViolation(
                    "direct-origin original target card belongs to another guide"
                )
            if direct_origin.origin_op not in self.target_findings:
                raise EvidenceViolation(
                    "direct-origin OP is not an active target finding"
                )
            if direct_origin.origin_op not in self.pointers.target_open_refs:
                raise EvidenceViolation(
                    "direct-origin OP is not open in the current target subset"
                )
            exact_direct_origin_refs = frozenset(
                {direct_origin.direct_current_iv, direct_origin.origin_op}
            )
            if not exact_direct_origin_refs <= self.pointers.global_open_set:
                raise EvidenceViolation(
                    "direct-origin IV and OP must remain open in global O(n)"
                )
            direct_origin_source_reports = frozenset({chain_head})
            if evidence.source_reports != direct_origin_source_reports:
                raise EvidenceViolation(
                    "direct-origin target-IV guide direct sources must equal the exact dirty verification report"
                )
            if any(
                card_sources[card] != exact_direct_origin_refs
                for card in admitted_cards
            ):
                raise EvidenceViolation(
                    "every direct-origin target-IV card must name exactly the current IV and origin OP"
                )
            next_target_findings = exact_direct_origin_refs
            next_target_open_refs = exact_direct_origin_refs
        elif carried is not None:
            # This is deliberately not a generic multi-source route.  The one
            # carried form has one current IV, one predecessor IV from the exact
            # previous chain head, and one canonical OP parented only by that
            # current IV.  Every fact is frozen in ``carried`` before admission.
            if carried.current_head != chain_head:
                raise EvidenceViolation(
                    "carried target-IV current report must equal the exact dirty verification head"
                )
            if target_ivs != frozenset({carried.direct_current_iv}):
                raise EvidenceViolation(
                    "carried target-IV replan requires exactly one direct current IV"
                )
            if carried.direct_current_iv.rpartition("#")[0] != chain_head:
                raise EvidenceViolation(
                    "carried target-IV direct IV must belong to the exact dirty verification report"
                )
            if carried.predecessor_report != self.pointers.work_source:
                raise EvidenceViolation(
                    "carried target-IV predecessor report is not in the current verification chain"
                )
            if carried.carried_predecessor_iv not in self.target_findings:
                raise EvidenceViolation(
                    "carried target-IV predecessor is not an active target finding"
                )
            if carried.carried_predecessor_iv not in self.pointers.target_open_refs:
                raise EvidenceViolation(
                    "carried target-IV predecessor is not open in the current target subset"
                )
            current_direct_sources = frozenset({chain_head})
            if evidence.source_reports != current_direct_sources:
                raise EvidenceViolation(
                    "carried target-IV guide direct sources must equal the exact dirty verification report"
                )
            carried_card_sources = frozenset(
                {
                    carried.direct_current_iv,
                    carried.carried_predecessor_iv,
                    carried.canonical_op,
                }
            )
            if any(sources - carried_card_sources for sources in card_sources.values()):
                raise EvidenceViolation(
                    "carried target-IV card sources may name only the exact direct IV, predecessor IV, and canonical OP"
                )
            if any(card_sources[card] != carried_card_sources for card in target_cards):
                raise EvidenceViolation(
                    "every carried target-IV target card must name the exact direct IV, predecessor IV, and canonical OP"
                )
            next_target_findings = target_ivs | frozenset(
                {carried.carried_predecessor_iv}
            )
        else:
            # This second fixed shape re-carries exactly two IV ancestry hops,
            # the canonical OP parented by the immediate IV, and the origin OP
            # proven through the sole original card named by the ancestor IV.
            # It is deliberately separate from the one-carry route above and
            # contains no general ancestry collection.
            assert isinstance(recarried, RecarriedTargetIVProvenance)
            if recarried.current_head != chain_head:
                raise EvidenceViolation(
                    "re-carried target-IV current report must equal the exact dirty verification head"
                )
            if target_ivs != frozenset({recarried.direct_current_iv}):
                raise EvidenceViolation(
                    "re-carried target-IV replan requires exactly one direct current IV"
                )
            if recarried.direct_current_iv.rpartition("#")[0] != chain_head:
                raise EvidenceViolation(
                    "re-carried target-IV direct IV must belong to the exact dirty verification report"
                )
            if recarried.immediate_predecessor_report != self.pointers.work_source:
                raise EvidenceViolation(
                    "re-carried immediate predecessor report is not the current work source"
                )
            carried_history = frozenset(
                {
                    recarried.immediate_predecessor_iv,
                    recarried.ancestor_iv,
                }
            )
            if not carried_history <= self.target_findings:
                raise EvidenceViolation(
                    "re-carried IV ancestry is not retained in active target findings"
                )
            exact_five_refs = frozenset(
                {
                    recarried.direct_current_iv,
                    recarried.immediate_predecessor_iv,
                    recarried.ancestor_iv,
                    recarried.canonical_op,
                    recarried.origin_op,
                }
            )
            current_four_refs = exact_five_refs - frozenset({recarried.origin_op})
            if self.pointers.target_open_refs not in {
                current_four_refs,
                exact_five_refs,
            }:
                raise EvidenceViolation(
                    "re-carried target subset must contain exactly the current IV, two ancestor IVs, canonical OP, and optionally the origin OP"
                )
            if not exact_five_refs <= self.pointers.global_open_set:
                raise EvidenceViolation(
                    "re-carried origin provenance must remain open in global O(n)"
                )
            recarried_direct_sources = frozenset({chain_head})
            if evidence.source_reports != recarried_direct_sources:
                raise EvidenceViolation(
                    "re-carried target-IV guide direct sources must equal the exact dirty verification report"
                )
            if any(sources - exact_five_refs for sources in card_sources.values()):
                raise EvidenceViolation(
                    "re-carried target-IV card sources may name only the exact five-ref lineage"
                )
            if any(card_sources[card] != exact_five_refs for card in target_cards):
                raise EvidenceViolation(
                    "every re-carried target-IV target card must name the exact five-ref lineage"
                )
            next_target_findings = exact_five_refs
            next_target_open_refs = exact_five_refs
        if not target_ivs <= self.pointers.target_open_refs:
            raise EvidenceViolation(
                "target IV guide requires the fresh ledger target subset to contain every IV"
            )
        self._reset_for_replanned_guide(
            guide=guide,
            target_cards=target_cards,
            target_findings=next_target_findings,
            invocation_interface_cards=invocation_interface_cards,
            work_source=chain_head,
            target_open_refs=next_target_open_refs,
            global_open_set=self.pointers.global_open_set,
            effect_source=self.pointers.effect_source,
            current_effect_source=self.pointers.current_effect_source,
        )

    def accept_implementation(
        self,
        evidence: ImplementationEvidence,
    ) -> None:
        """Accept evidence only for an already admitted `/start-impl` attempt."""

        if self.phase not in {Phase.IMPLEMENT, Phase.VERIFY_DIRTY}:
            raise TransitionViolation(f"cannot implement from {self.phase}")
        if self.open_target_ivs:
            raise TransitionViolation(
                "an open target IV requires its replanned guide before implementation evidence"
            )
        admission = self.pointers.pending_implementation_attempt
        if admission is None:
            raise TransitionViolation(
                "implementation evidence requires a prior begin_implementation_attempt admission"
            )
        if evidence.guide != admission.guide:
            raise EvidenceViolation("implementation report belongs to another guide")
        if evidence.attempted_cards != admission.attempted_cards:
            raise ScopeViolation(
                "implementation evidence must equal the admitted repair selection; "
                f"expected {sorted(admission.attempted_cards)}, "
                f"got {sorted(evidence.attempted_cards)}"
            )
        if (
            self._latest_implementation is not None
            and evidence.order <= self._latest_implementation.order
        ):
            raise EvidenceViolation("implementation evidence is stale")
        if evidence.feedback_verification != admission.verification_feedback:
            raise EvidenceViolation(
                "implementation evidence must name the verification feedback admitted before start"
            )
        self._latest_implementation = evidence
        self.pointers = replace(
            self.pointers,
            pending_implementation_attempt=None,
            latest_implementation_report=evidence.report,
            repair_cards=(
                evidence.attempted_cards
                if self.latest_measured_outcomes
                else frozenset()
            ),
        )
        self.phase = Phase.VERIFY

    def accept_verification(
        self, evidence: VerificationEvidence
    ) -> BlockedHandover | None:
        if self.phase is not Phase.VERIFY or self._latest_implementation is None:
            raise TransitionViolation(
                "verification requires a new accepted implementation report"
            )
        if self.open_target_ivs:
            raise TransitionViolation(
                "an open target IV requires its replanned guide before another verification"
            )
        implementation = self._latest_implementation
        if evidence.guide != self.pointers.current_guide:
            raise EvidenceViolation("verification report belongs to another guide")
        if (
            evidence.implementation_report != implementation.report
            or evidence.implementation_order != implementation.order
        ):
            raise EvidenceViolation(
                "verification must name the exact latest implementation report"
            )
        if evidence.implementation_order <= self._last_verified_implementation_order:
            raise EvidenceViolation(
                "verification requires implementation evidence newer than the chain head"
            )
        if (
            evidence.previous_verification_report
            != self.pointers.verification_chain_head
        ):
            raise EvidenceViolation(
                "verification must name the exact previous verification-chain head"
            )
        if evidence.global_checks.missing:
            return self.stop(
                StopReason.GLOBAL_GATE,
                triggering_evidence=(
                    "verification global checks incomplete: "
                    + ", ".join(evidence.global_checks.missing)
                ),
                failed_global_checks=evidence.global_checks.missing,
                next_action="fix the failed global gates before a new verification run",
            )
        outcomes = _normalise_outcomes(evidence.outcomes)
        target_open_ivs = _normalise_iv_cards(evidence.target_open_ivs)
        if set(outcomes) != set(self.target_cards):
            raise ScopeViolation(
                "verification rows must cover every target card, using not checked to abstain"
            )
        selected = implementation.attempted_cards
        selected_abstentions = {
            card for card in selected if outcomes[card] is CardOutcome.NOT_CHECKED
        }
        measured_outside_selection = {
            card
            for card in self.target_cards - selected
            if outcomes[card] is not CardOutcome.NOT_CHECKED
        }
        if selected_abstentions or measured_outside_selection:
            raise ScopeViolation(
                "selective verification must measure exactly the latest attempted cards; "
                f"abstained selected={sorted(selected_abstentions)}, "
                f"measured unselected={sorted(measured_outside_selection)}"
            )
        for finding, cards in target_open_ivs.items():
            outsiders = cards - self.target_cards
            if outsiders:
                raise ScopeViolation(
                    f"target IV {finding} names non-target cards: {sorted(outsiders)}"
                )
        downgraded = {
            card
            for card, outcome in outcomes.items()
            if self.cumulative_outcomes.get(card) is CardOutcome.VERIFIED
            and outcome in REPAIRABLE_OUTCOMES
        }
        iv_named_cards = (
            set().union(*target_open_ivs.values()) if target_open_ivs else set()
        )
        if not downgraded <= iv_named_cards:
            raise EvidenceViolation(
                "a downgrade of a cumulatively verified card requires a target IV naming it"
            )
        for card, outcome in outcomes.items():
            if outcome is CardOutcome.NOT_CHECKED:
                continue
            self.latest_measured_outcomes[card] = outcome
            if (
                self.cumulative_outcomes.get(card) is CardOutcome.VERIFIED
                or outcome is CardOutcome.VERIFIED
            ):
                self.cumulative_outcomes[card] = CardOutcome.VERIFIED
            else:
                self.cumulative_outcomes[card] = outcome
        self.open_target_ivs = dict(target_open_ivs)
        self._last_verified_implementation_order = evidence.implementation_order
        self._last_global_checks = evidence.global_checks
        self.pointers = replace(self.pointers, verification_chain_head=evidence.report)
        clean_cards = all(
            self.cumulative_outcomes.get(card) is CardOutcome.VERIFIED
            for card in self.target_cards
        )
        self.phase = (
            Phase.VERIFY_CLEAN
            if clean_cards and not self.open_target_ivs
            else Phase.VERIFY_DIRTY
        )
        return None

    def enter_outcome(self) -> None:
        if self.phase is not Phase.VERIFY_CLEAN:
            raise TransitionViolation(
                "outcome requires a cumulative clean verification chain"
            )
        if self.open_target_ivs:
            raise TransitionViolation(
                "outcome is blocked while a target IV remains open"
            )
        if self._last_global_checks is None:
            raise EvidenceViolation("outcome requires verification evidence")
        self._last_global_checks.require_complete()
        if any(
            self.cumulative_outcomes.get(card) is not CardOutcome.VERIFIED
            for card in self.target_cards
        ):
            raise TransitionViolation(
                "outcome requires every target card to be verified"
            )
        current_branch_open = self.pointers.target_open_refs & self.target_findings
        if current_branch_open:
            raise TransitionViolation(
                "outcome requires an empty target-open OP/IV/EFF subset for "
                "the current branch"
            )
        self.phase = Phase.OUTCOME

    def begin_next_outcome(self, closing_verification_chain_head: str) -> str:
        if self.phase is not Phase.OUTCOME:
            raise TransitionViolation("outcome queue can run only in the outcome phase")
        _exact_markdown_path(
            closing_verification_chain_head,
            kind="outcome closing verification-chain head",
            marker="-verify-report-",
        )
        if self.pointers.verification_chain_head is None:
            raise EvidenceViolation("outcome requires a verification-chain head")
        if closing_verification_chain_head != self.pointers.verification_chain_head:
            raise EvidenceViolation(
                "outcome must bind the exact current verification-chain head"
            )
        if self._outcome_closing_head is None:
            self._outcome_closing_head = closing_verification_chain_head
        elif closing_verification_chain_head != self._outcome_closing_head:
            raise EvidenceViolation(
                "all original root outcomes must share one closing chain head"
            )
        source = self.outcomes.begin_next()
        self._sync_outcome_pointers()
        return source

    def finish_outcome(
        self,
        *,
        outcome_report: str,
        emitted_effect_refs: tuple[str, ...],
        entering_ref_accounting: tuple[EnteringRefAccounting, ...] = (),
    ) -> None:
        if self.outcomes.current_source is None:
            raise TransitionViolation("no outcome is currently running")
        old_effect_refs = (
            frozenset(self.outcomes.current_effect.refs)
            if self.outcomes.current_kind == "effect"
            and self.outcomes.current_effect is not None
            else frozenset()
        )
        new_effect_refs = frozenset(emitted_effect_refs)
        if {item.ref for item in entering_ref_accounting} != set(new_effect_refs):
            raise EvidenceViolation(
                "every emitted EFF requires exact subject/cycle/cost accounting"
            )
        self.outcomes.finish_current(
            outcome_report=outcome_report, emitted_effect_refs=emitted_effect_refs
        )
        self._sync_outcome_pointers()
        target_open = (
            self.pointers.target_open_refs - old_effect_refs
        ) | new_effect_refs
        global_open = (
            self.pointers.global_open_set - old_effect_refs
        ) | new_effect_refs
        self.pointers = replace(
            self.pointers,
            target_open_refs=frozenset(target_open),
            global_open_set=frozenset(global_open),
            global_left=old_effect_refs,
            global_entered=new_effect_refs,
            target_subset=frozenset(target_open),
            entering_ref_accounting=entering_ref_accounting,
        )
        if not self.outcomes.root_pending and self.outcomes.effect_pending:
            next_batch = self.outcomes.effect_pending[0]
            self.pointers = replace(
                self.pointers,
                work_source=next_batch.source_report,
                effect_source=next_batch.source_report,
                current_effect_source=next_batch.source_report,
            )
            self.phase = Phase.EFFECT_PLAN

    def stop(
        self,
        reason: StopReason,
        *,
        triggering_evidence: str,
        failed_global_checks: tuple[str, ...] = (),
        next_action: str,
    ) -> BlockedHandover:
        if self.phase in {Phase.BLOCKED, Phase.SUCCESS}:
            raise TransitionViolation(f"delivery is already terminal: {self.phase}")
        phase_at_stop = self.phase
        self.terminal_reason = reason
        self.phase = Phase.BLOCKED
        self.blocked_handover = BlockedHandover(
            stop_reason=reason,
            phase_at_stop=phase_at_stop,
            snapshot=self.pointers,
            triggering_evidence=triggering_evidence,
            failed_global_checks=failed_global_checks,
            unresolved_target_refs=self.pointers.target_open_refs,
            next_action=next_action,
        )
        return self.blocked_handover

    def declare_success(self) -> None:
        if self.phase is Phase.BLOCKED:
            raise TransitionViolation(
                f"a {self.terminal_reason} stop is blocked, never success"
            )
        if self.phase is not Phase.OUTCOME or not self.outcomes.empty:
            raise TransitionViolation(
                "success requires completed outcomes after a cumulative clean chain"
            )
        if self.pointers.target_open_refs:
            raise TransitionViolation(
                "success requires an empty target-open OP/IV/EFF subset"
            )
        if self._last_global_checks is None:
            raise EvidenceViolation("success requires completed global checks")
        self._last_global_checks.require_complete()
        self.phase = Phase.SUCCESS
