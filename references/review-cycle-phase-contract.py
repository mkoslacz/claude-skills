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
import unicodedata
from types import MappingProxyType
from typing import Any, cast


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


class FindingSeverity(StrEnum):
    """One normalised severity classified from a fresh finding row."""

    CRITICAL = "critical"
    MEDIUM = "medium"
    LOW = "low"


class SeverityFloor(StrEnum):
    """The immutable full-cycle planning floor, distinct from one row's class."""

    CRITICAL = "critical"
    MEDIUM = "medium"
    LOW = "low"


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
SEVERITY_RANK = MappingProxyType(
    {
        FindingSeverity.CRITICAL: 0,
        FindingSeverity.MEDIUM: 1,
        FindingSeverity.LOW: 2,
    }
)
SEVERITY_FLOOR_RANK = MappingProxyType(
    {
        SeverityFloor.CRITICAL: 0,
        SeverityFloor.MEDIUM: 1,
        SeverityFloor.LOW: 2,
    }
)
LIFECYCLE_ID = re.compile(r"(?:CR|LCR|PR|UX|CONV|LEG|VAULT|IV|OP|EFF|IMPL)-\d+")
CODE_REVIEW_REPORT = re.compile(r"^code-review-report-v(\d+)\.md$")
MAPPING_PROXY_TYPE: type[object] = type(MappingProxyType({}))
DEFAULT_ROUND_BOUND = 5


def _exact_markdown_path(value: str, *, kind: str, marker: str | None = None) -> str:
    if type(value) is not str:
        raise EvidenceViolation(f"{kind} must be an exact Markdown path string")
    if not value or value != value.strip() or "#" in value:
        raise EvidenceViolation(f"{kind} must be one exact Markdown path")
    path = PurePosixPath(value)
    if path.is_absolute() or path.suffix != ".md" or ".." in path.parts:
        raise EvidenceViolation(f"{kind} must be a repository-relative Markdown path")
    if path.as_posix() != value:
        raise EvidenceViolation(
            f"{kind} must use one canonical repository-relative Markdown path"
        )
    if any(token in value for token in ("*", "?", "{", "}")):
        raise EvidenceViolation(f"{kind} must not contain discovery syntax")
    if marker is not None and marker not in path.name:
        raise EvidenceViolation(f"{kind} must name an exact {marker} report")
    return value


def _exact_ref(value: str, *, prefix: str | None = None) -> str:
    if type(value) is not str:
        raise EvidenceViolation("Markdown identity must be an exact string")
    path, separator, identity = value.rpartition("#")
    if not separator or LIFECYCLE_ID.fullmatch(identity) is None:
        raise EvidenceViolation(f"{value!r} is not one exact Markdown identity")
    _exact_markdown_path(path, kind="identity path")
    if prefix is not None and not identity.startswith(prefix):
        raise EvidenceViolation(f"{value!r} must name a {prefix} identity")
    return value


def _normalise_ref_set(
    values: object,
    *,
    boundary: str,
    label: str,
    prefix: str | None = None,
    nonempty: bool = False,
) -> frozenset[str]:
    """Copy one exact set of Markdown identities at a public boundary."""

    if type(values) not in {frozenset, set, tuple}:
        raise EvidenceViolation(
            f"{boundary} {label} must be an exact frozenset, set, or tuple"
        )
    exact_values: list[str] = []
    exact_input = cast(frozenset[object] | set[object] | tuple[object, ...], values)
    for value in exact_input:
        if type(value) is not str:
            raise EvidenceViolation(
                f"{boundary} {label} must contain exact ref strings"
            )
        exact_values.append(_exact_ref(value, prefix=prefix))
    exact = frozenset(exact_values)
    if nonempty and not exact:
        raise ScopeViolation(f"{boundary} {label} must not be empty")
    return exact


def _normalise_card_source_mapping(
    values: object,
    *,
    boundary: str,
    source_prefix: str | None = None,
) -> Mapping[str, frozenset[str]]:
    """Copy exact card-source rows before a phase transition reads them."""

    if type(values) not in {dict, MAPPING_PROXY_TYPE}:
        raise EvidenceViolation(
            f"{boundary} card sources must be an exact dict or immutable mapping"
        )
    normalised: dict[str, frozenset[str]] = {}
    for card, sources in cast(Mapping[object, object], values).items():
        if type(card) is not str:
            raise EvidenceViolation(
                f"{boundary} card sources must use exact IMPL card identities"
            )
        exact_card = _exact_ref(card, prefix="IMPL-")
        exact_sources = _normalise_ref_set(
            sources,
            boundary=boundary,
            label=f"sources for {exact_card}",
            prefix=source_prefix,
            nonempty=True,
        )
        normalised[exact_card] = exact_sources
    return MappingProxyType(normalised)


def _code_review_version(value: str, *, kind: str) -> int:
    exact = _exact_markdown_path(value, kind=kind)
    path = PurePosixPath(exact)
    if path.parent != PurePosixPath("docs/audits"):
        raise EvidenceViolation(f"{kind} must live directly in docs/audits")
    match = CODE_REVIEW_REPORT.fullmatch(path.name)
    if match is None:
        raise EvidenceViolation(f"{kind} must name code-review-report-vN.md")
    return int(match.group(1))


def _canonical_subject(value: str, *, empty_message: str) -> str:
    """Return the stable recurrence identity for a human-authored subject.

    Artifact headings frequently differ only in line wrapping, indentation, or
    Unicode whitespace.  Those presentation differences must not let a fresh
    CR evade the required prior-open recurrence link.
    """

    if not isinstance(value, str):
        raise EvidenceViolation("recurrence subject must be text")
    canonical = unicodedata.normalize("NFC", " ".join(value.split()))
    if not canonical:
        raise EvidenceViolation(empty_message)
    return canonical


def _normalise_outcomes(
    outcomes: Mapping[str, CardOutcome | str],
) -> Mapping[str, CardOutcome]:
    if type(outcomes) not in {dict, MAPPING_PROXY_TYPE}:
        raise EvidenceViolation(
            "verification outcomes must be an exact dict or immutable mapping"
        )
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
    if type(iv_cards) not in {dict, MAPPING_PROXY_TYPE}:
        raise EvidenceViolation(
            "verification target IV rows must be an exact dict or immutable mapping"
        )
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

    def __post_init__(self) -> None:
        for label, value in (
            ("full regression", self.full_regression),
            ("quality gates", self.quality_gates),
            ("holistic audit", self.holistic_audit),
        ):
            if type(value) is not bool:
                raise EvidenceViolation(f"{label} check must be an exact bool")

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


def _normalise_global_checks(value: object, *, boundary: str) -> GlobalChecks:
    """Rebuild global-gate facts before a transition trusts their properties."""

    if type(value) is not GlobalChecks:
        raise EvidenceViolation(f"{boundary} requires exact GlobalChecks")
    return GlobalChecks(
        full_regression=value.full_regression,
        quality_gates=value.quality_gates,
        holistic_audit=value.holistic_audit,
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
        object.__setattr__(
            self,
            "subject",
            _canonical_subject(
                self.subject,
                empty_message="entering-ref subject must be non-empty",
            ),
        )
        if self.prior_cycle_count < 0:
            raise EvidenceViolation("prior cycle count must be non-negative")
        if self.current_cycle_cost < 1:
            raise EvidenceViolation("current cycle cost must be positive")


@dataclass(frozen=True)
class PriorOpenRefAccounting:
    """Subject identity for one CR that was open in the preceding global set."""

    ref: str
    subject: str

    def __post_init__(self) -> None:
        _exact_ref(self.ref, prefix="CR-")
        object.__setattr__(
            self,
            "subject",
            _canonical_subject(
                self.subject,
                empty_message="prior-open CR subject must be non-empty",
            ),
        )


@dataclass(frozen=True)
class PriorOpenRecurrenceLink:
    """Bind one fresh full re-audit target to an already-open same-subject CR."""

    current_ref: str
    prior_ref: str
    subject: str

    def __post_init__(self) -> None:
        _exact_ref(self.current_ref, prefix="CR-")
        _exact_ref(self.prior_ref, prefix="CR-")
        if self.current_ref == self.prior_ref:
            raise EvidenceViolation(
                "a recurrence link needs distinct current and prior refs"
            )
        object.__setattr__(
            self,
            "subject",
            _canonical_subject(
                self.subject,
                empty_message="a recurrence link needs a non-empty subject",
            ),
        )


@dataclass(frozen=True)
class FreshCRSeverity:
    """One exact fresh-CR row and its normalised source severity."""

    ref: str
    severity: FindingSeverity

    def __post_init__(self) -> None:
        _exact_ref(self.ref, prefix="CR-")
        if type(self.severity) is not FindingSeverity:
            raise EvidenceViolation(
                "fresh CR severity must be an exact FindingSeverity value"
            )


def _normalise_entering_ref_accounting(
    rows: tuple[EnteringRefAccounting, ...], *, boundary: str
) -> tuple[EnteringRefAccounting, ...]:
    """Rebuild exact accounting rows before a public boundary consumes them.

    Type annotations do not validate callers.  In particular, a namespace with
    matching attributes would otherwise bypass the dataclass's subject
    canonicalisation and become durable pointer state.
    """

    if type(rows) is not tuple:
        raise EvidenceViolation(f"{boundary} must be a tuple of accounting rows")
    normalised: list[EnteringRefAccounting] = []
    for row in rows:
        if type(row) is not EnteringRefAccounting:
            raise EvidenceViolation(
                f"{boundary} must contain exact EnteringRefAccounting rows"
            )
        normalised.append(
            EnteringRefAccounting(
                ref=row.ref,
                subject=row.subject,
                prior_cycle_count=row.prior_cycle_count,
                current_cycle_cost=row.current_cycle_cost,
            )
        )
    return tuple(normalised)


def _normalise_prior_open_ref_accounting(
    rows: tuple[PriorOpenRefAccounting, ...], *, boundary: str
) -> tuple[PriorOpenRefAccounting, ...]:
    """Rebuild exact prior-open CR rows before recurrence matching."""

    if type(rows) is not tuple:
        raise EvidenceViolation(f"{boundary} must be a tuple of prior-open rows")
    normalised: list[PriorOpenRefAccounting] = []
    for row in rows:
        if type(row) is not PriorOpenRefAccounting:
            raise EvidenceViolation(
                f"{boundary} must contain exact PriorOpenRefAccounting rows"
            )
        normalised.append(PriorOpenRefAccounting(ref=row.ref, subject=row.subject))
    return tuple(normalised)


def _normalise_prior_open_recurrence_links(
    rows: tuple[PriorOpenRecurrenceLink, ...], *, boundary: str
) -> tuple[PriorOpenRecurrenceLink, ...]:
    """Rebuild exact recurrence links before their subject equality is trusted."""

    if type(rows) is not tuple:
        raise EvidenceViolation(f"{boundary} must be a tuple of recurrence links")
    normalised: list[PriorOpenRecurrenceLink] = []
    for row in rows:
        if type(row) is not PriorOpenRecurrenceLink:
            raise EvidenceViolation(
                f"{boundary} must contain exact PriorOpenRecurrenceLink rows"
            )
        normalised.append(
            PriorOpenRecurrenceLink(
                current_ref=row.current_ref,
                prior_ref=row.prior_ref,
                subject=row.subject,
            )
        )
    return tuple(normalised)


def _normalise_fresh_cr_severities(
    rows: tuple[FreshCRSeverity, ...], *, boundary: str
) -> tuple[FreshCRSeverity, ...]:
    """Rebuild typed fresh-row severity facts before target selection."""

    if type(rows) is not tuple:
        raise EvidenceViolation(f"{boundary} must be a tuple of fresh CR severity rows")
    normalised: list[FreshCRSeverity] = []
    for row in rows:
        if type(row) is not FreshCRSeverity:
            raise EvidenceViolation(
                f"{boundary} must contain exact FreshCRSeverity rows"
            )
        normalised.append(FreshCRSeverity(ref=row.ref, severity=row.severity))
    refs = tuple(row.ref for row in normalised)
    if len(set(refs)) != len(refs):
        raise EvidenceViolation("full re-audit fresh CR severity rows must be unique")
    return tuple(normalised)


def _targets_at_or_above_floor(
    rows: tuple[FreshCRSeverity, ...], *, floor: SeverityFloor
) -> frozenset[str]:
    """Derive the only fresh CRs that a full re-audit may plan."""

    if type(floor) is not SeverityFloor:
        raise EvidenceViolation("severity floor must be an exact SeverityFloor value")
    return frozenset(
        row.ref
        for row in rows
        if SEVERITY_RANK[row.severity] <= SEVERITY_FLOOR_RANK[floor]
    )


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
    round_bound: int = DEFAULT_ROUND_BOUND

    def __post_init__(self) -> None:
        _exact_markdown_path(self.guide, kind="implementation-attempt guide")
        if type(self.delivery_round) is not int or self.delivery_round < 1:
            raise EvidenceViolation("implementation-attempt round must be positive")
        if type(self.round_bound) is not int or self.round_bound < 1:
            raise EvidenceViolation(
                "implementation-attempt round bound must be positive"
            )
        if self.delivery_round > self.round_bound:
            raise EvidenceViolation(
                "implementation-attempt round must not exceed its round bound"
            )
        object.__setattr__(
            self,
            "attempted_cards",
            _normalise_ref_set(
                self.attempted_cards,
                boundary="implementation-attempt admission",
                label="attempted cards",
                prefix="IMPL-",
                nonempty=True,
            ),
        )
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
    severity_floor: SeverityFloor | None = None
    delivery_round: int = 0
    round_bound: int = DEFAULT_ROUND_BOUND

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
        if type(self.round_bound) is not int or self.round_bound < 1:
            raise EvidenceViolation("delivery round bound must be a positive int")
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
            if pending.round_bound != self.round_bound:
                raise EvidenceViolation(
                    "pending implementation attempt must match round bound"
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
        if (
            self.severity_floor is not None
            and type(self.severity_floor) is not SeverityFloor
        ):
            raise EvidenceViolation(
                "severity floor must be an exact SeverityFloor value"
            )
        entering_ref_accounting = _normalise_entering_ref_accounting(
            self.entering_ref_accounting,
            boundary="PhasePointers entering-ref accounting",
        )
        object.__setattr__(self, "entering_ref_accounting", entering_ref_accounting)
        accounting_refs = tuple(item.ref for item in entering_ref_accounting)
        if len(set(accounting_refs)) != len(accounting_refs):
            raise EvidenceViolation("entering-ref accounting contains duplicate refs")
        if set(accounting_refs) != set(self.global_entered):
            raise EvidenceViolation(
                "every globally entering ref requires exactly one accounting row"
            )
        if (
            type(self.delivery_round) is not int
            or self.delivery_round < 0
            or self.delivery_round > self.round_bound
        ):
            raise EvidenceViolation(
                "delivery round must be between zero and the configured round bound"
            )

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
            ("severity_floor", self.severity_floor),
            ("delivery_round", f"{self.delivery_round}/{self.round_bound}"),
        )
        return "\n".join(f"{label}: {shown(value)}" for label, value in rows)


@dataclass(frozen=True)
class ContinuationPackageIdentity:
    """The immutable Goal-package tuple copied by a frozen predecessor attempt.

    A divergent history can be adopted only for the cycle that created it.  The
    tuple deliberately contains paths and the two planning values that the
    Goal-loop contract keeps stable; it is not a second lifecycle store.
    """

    goal_doc: str
    first_guide: str
    parent_cycle: str
    severity_floor: SeverityFloor
    start_profile: str

    def __post_init__(self) -> None:
        _exact_markdown_path(self.goal_doc, kind="continuation Goal doc")
        _exact_markdown_path(self.first_guide, kind="continuation first guide")
        _exact_markdown_path(self.parent_cycle, kind="continuation parent cycle")
        if type(self.severity_floor) is not SeverityFloor:
            raise EvidenceViolation(
                "continuation package severity floor must be an exact SeverityFloor"
            )
        if type(self.start_profile) is not str or self.start_profile not in {
            "default",
            "promoted",
        }:
            raise EvidenceViolation(
                "continuation package start profile must be default or promoted"
            )


def _normalise_continuation_package_identity(
    value: object, *, boundary: str
) -> ContinuationPackageIdentity:
    """Rebuild one package tuple before evidence adopts it as provenance."""

    if type(value) is not ContinuationPackageIdentity:
        raise EvidenceViolation(
            f"{boundary} requires exact ContinuationPackageIdentity"
        )
    return ContinuationPackageIdentity(
        goal_doc=value.goal_doc,
        first_guide=value.first_guide,
        parent_cycle=value.parent_cycle,
        severity_floor=value.severity_floor,
        start_profile=value.start_profile,
    )


@dataclass(frozen=True)
class ContinuationResumeScope:
    """Caller-derived authority for the one branch a continuation may resume.

    The predecessor ledger proves only completed historical cost.  The caller
    separately derives this current scope from the retained Goal package and
    current Markdown, then the factory requires the ledger evidence to copy it
    exactly.  That separation keeps a self-consistent foreign ledger from
    selecting a new package, bound, cards, or findings by itself.
    """

    package_identity: ContinuationPackageIdentity
    resume_guide: str
    resume_roots: tuple[str, ...]
    active_round_bound: int
    resume_cards: frozenset[str] | set[str] | tuple[str, ...]
    target_findings: frozenset[str] | set[str] | tuple[str, ...]

    def __post_init__(self) -> None:
        package_identity = _normalise_continuation_package_identity(
            self.package_identity,
            boundary="continuation resume scope package identity",
        )
        _exact_markdown_path(self.resume_guide, kind="continuation resume guide")
        if type(self.resume_roots) is not tuple or not self.resume_roots:
            raise EvidenceViolation(
                "continuation resume roots must be a non-empty ordered tuple"
            )
        exact_roots = tuple(
            _exact_markdown_path(root, kind="continuation resume root")
            for root in self.resume_roots
        )
        if len(set(exact_roots)) != len(exact_roots):
            raise EvidenceViolation(
                "continuation resume roots must be ordered and duplicate-free"
            )
        if type(self.active_round_bound) is not int or self.active_round_bound < 1:
            raise EvidenceViolation("continuation active round bound must be positive")
        exact_cards = _normalise_ref_set(
            self.resume_cards,
            boundary="continuation resume scope",
            label="resume cards",
            prefix="IMPL-",
            nonempty=True,
        )
        if {card.rpartition("#")[0] for card in exact_cards} != {self.resume_guide}:
            raise ScopeViolation(
                "continuation resume cards must belong to the exact resume guide"
            )
        exact_findings = _normalise_ref_set(
            self.target_findings,
            boundary="continuation resume scope",
            label="target findings",
            nonempty=True,
        )
        if {finding.rpartition("#")[0] for finding in exact_findings} - set(
            exact_roots
        ):
            raise ScopeViolation(
                "continuation target findings must belong to the exact resume roots"
            )

        object.__setattr__(self, "package_identity", package_identity)
        object.__setattr__(self, "resume_roots", exact_roots)
        object.__setattr__(self, "resume_cards", exact_cards)
        object.__setattr__(self, "target_findings", exact_findings)


def _normalise_continuation_resume_scope(
    value: object, *, boundary: str
) -> ContinuationResumeScope:
    """Rebuild caller-derived current scope before the factory consumes it."""

    if type(value) is not ContinuationResumeScope:
        raise EvidenceViolation(f"{boundary} requires exact ContinuationResumeScope")
    return ContinuationResumeScope(
        package_identity=value.package_identity,
        resume_guide=value.resume_guide,
        resume_roots=value.resume_roots,
        active_round_bound=value.active_round_bound,
        resume_cards=value.resume_cards,
        target_findings=value.target_findings,
    )


@dataclass(frozen=True)
class FrozenPredecessorAttempt:
    """One Markdown/Git-derived completed attempt retained only as provenance.

    ``guide`` is the guide that owns both report facts.  The duplicated guide
    and order fields are deliberate: a caller extracts them from the two
    reports, and the oracle rejects a pair that merely *looks* associated from
    its filename.  ``previous_verification_report`` describes the old graph
    without making it the resumed branch's head.
    """

    delivery_round: int
    guide: str
    implementation_report: str
    implementation_guide: str
    implementation_order: int
    verification_report: str
    verification_guide: str
    verification_implementation_order: int
    verification_report_commit: str
    previous_verification_report: str | None
    package_identity: ContinuationPackageIdentity

    def __post_init__(self) -> None:
        if type(self.delivery_round) is not int or self.delivery_round < 1:
            raise EvidenceViolation("frozen predecessor round must be positive")
        _exact_markdown_path(self.guide, kind="frozen predecessor guide")
        _exact_markdown_path(
            self.implementation_report,
            kind="frozen predecessor implementation report",
            marker="-impl-report-",
        )
        _exact_markdown_path(
            self.implementation_guide,
            kind="frozen predecessor implementation guide",
        )
        if (
            type(self.implementation_order) is not int
            or self.implementation_order != self.delivery_round
        ):
            raise EvidenceViolation(
                "frozen predecessor implementation order must equal its round"
            )
        _exact_markdown_path(
            self.verification_report,
            kind="frozen predecessor verification report",
            marker="-verify-report-",
        )
        _exact_markdown_path(
            self.verification_guide,
            kind="frozen predecessor verification guide",
        )
        if (
            type(self.verification_implementation_order) is not int
            or self.verification_implementation_order != self.delivery_round
        ):
            raise EvidenceViolation(
                "frozen predecessor verification order must equal its round"
            )
        if (
            self.implementation_guide != self.guide
            or self.verification_guide != self.guide
        ):
            raise EvidenceViolation(
                "frozen predecessor implementation and verification guides must match"
            )
        if (
            type(self.verification_report_commit) is not str
            or re.fullmatch(r"[0-9a-f]{40}", self.verification_report_commit) is None
        ):
            raise EvidenceViolation(
                "frozen predecessor verification commit must be canonical lowercase 40-hex"
            )
        if self.previous_verification_report is not None:
            _exact_markdown_path(
                self.previous_verification_report,
                kind="frozen predecessor previous verification report",
                marker="-verify-report-",
            )
        object.__setattr__(
            self,
            "package_identity",
            _normalise_continuation_package_identity(
                self.package_identity,
                boundary="frozen predecessor package identity",
            ),
        )


def _normalise_frozen_predecessor_attempt(
    value: object, *, boundary: str
) -> FrozenPredecessorAttempt:
    """Rebuild one frozen attempt before a rehydration boundary consumes it."""

    if type(value) is not FrozenPredecessorAttempt:
        raise EvidenceViolation(f"{boundary} requires exact FrozenPredecessorAttempt")
    return FrozenPredecessorAttempt(
        delivery_round=value.delivery_round,
        guide=value.guide,
        implementation_report=value.implementation_report,
        implementation_guide=value.implementation_guide,
        implementation_order=value.implementation_order,
        verification_report=value.verification_report,
        verification_guide=value.verification_guide,
        verification_implementation_order=value.verification_implementation_order,
        verification_report_commit=value.verification_report_commit,
        previous_verification_report=value.previous_verification_report,
        package_identity=value.package_identity,
    )


@dataclass(frozen=True)
class ContinuationRehydrationEvidence:
    """A complete, cost-only adoption proof for a divergent completed history.

    Callers obtain the facts from committed Markdown and Git.  The contract
    validates the facts in memory and deliberately keeps the predecessor graph
    out of the resumed verification-chain state.
    """

    resume_scope: ContinuationResumeScope
    predecessor_attempts: tuple[FrozenPredecessorAttempt, ...]

    def __post_init__(self) -> None:
        resume_scope = _normalise_continuation_resume_scope(
            self.resume_scope,
            boundary="continuation rehydration resume scope",
        )
        if (
            type(self.predecessor_attempts) is not tuple
            or not self.predecessor_attempts
        ):
            raise EvidenceViolation(
                "continuation evidence requires a non-empty ordered attempt tuple"
            )
        attempts = tuple(
            _normalise_frozen_predecessor_attempt(
                attempt,
                boundary="continuation predecessor attempts",
            )
            for attempt in self.predecessor_attempts
        )
        expected_rounds = tuple(range(1, len(attempts) + 1))
        actual_rounds = tuple(attempt.delivery_round for attempt in attempts)
        if actual_rounds != expected_rounds:
            raise EvidenceViolation(
                "continuation predecessor rounds must be exact continuous 1..n order"
            )
        if len(attempts) >= resume_scope.active_round_bound:
            raise EvidenceViolation(
                "continuation predecessor rounds exhaust the active round bound"
            )
        if any(
            attempt.package_identity != resume_scope.package_identity
            for attempt in attempts
        ):
            raise EvidenceViolation(
                "every frozen predecessor attempt must copy one continuation package identity"
            )

        report_paths = tuple(
            path
            for attempt in attempts
            for path in (attempt.implementation_report, attempt.verification_report)
        )
        if len(set(report_paths)) != len(report_paths):
            raise EvidenceViolation(
                "continuation predecessor report artifacts must be unique"
            )
        guide_paths = {attempt.guide for attempt in attempts}
        if guide_paths & set(report_paths):
            raise EvidenceViolation(
                "continuation predecessor guide and report artifact roles must not collide"
            )

        prior_verification_reports: set[str] = set()
        for attempt in attempts:
            previous = attempt.previous_verification_report
            if previous is not None and previous not in prior_verification_reports:
                raise EvidenceViolation(
                    "continuation predecessor verification may name only an earlier predecessor head"
                )
            prior_verification_reports.add(attempt.verification_report)

        is_serial_chain = all(
            attempt.previous_verification_report
            == (None if index == 0 else attempts[index - 1].verification_report)
            for index, attempt in enumerate(attempts)
        )
        if is_serial_chain:
            raise EvidenceViolation(
                "continuation rehydration requires divergent predecessor evidence; "
                "a serial chain must use ordinary committed-chain replay"
            )

        object.__setattr__(self, "resume_scope", resume_scope)
        object.__setattr__(self, "predecessor_attempts", attempts)

    @property
    def spent_rounds(self) -> int:
        """The factory derives this count; callers never supply a counter."""

        return len(self.predecessor_attempts)

    @property
    def predecessor_artifact_paths(self) -> frozenset[str]:
        """Every historical guide/report path kept unavailable to new evidence."""

        return frozenset(
            path
            for attempt in self.predecessor_attempts
            for path in (
                attempt.guide,
                attempt.implementation_report,
                attempt.verification_report,
            )
        )


def _normalise_continuation_rehydration_evidence(
    value: object, *, boundary: str
) -> ContinuationRehydrationEvidence:
    """Freeze a full divergent-continuation proof at the factory boundary."""

    if type(value) is not ContinuationRehydrationEvidence:
        raise EvidenceViolation(
            f"{boundary} requires exact ContinuationRehydrationEvidence"
        )
    return ContinuationRehydrationEvidence(
        resume_scope=value.resume_scope,
        predecessor_attempts=value.predecessor_attempts,
    )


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
        if type(self.order) is not int or self.order < 1:
            raise EvidenceViolation("implementation evidence order must be positive")
        exact_attempted_cards = _normalise_ref_set(
            self.attempted_cards,
            boundary="implementation evidence",
            label="attempted cards",
            prefix="IMPL-",
        )
        if not exact_attempted_cards:
            raise EvidenceViolation("implementation evidence must name attempted cards")
        object.__setattr__(self, "attempted_cards", exact_attempted_cards)
        if self.feedback_verification is not None:
            _exact_markdown_path(
                self.feedback_verification,
                kind="feedback verification",
                marker="-verify-report-",
            )


def _normalise_implementation_evidence(
    value: object, *, boundary: str
) -> ImplementationEvidence:
    """Rebuild implementation evidence before it becomes machine state."""

    if type(value) is not ImplementationEvidence:
        raise EvidenceViolation(f"{boundary} requires exact ImplementationEvidence")
    return ImplementationEvidence(
        report=value.report,
        guide=value.guide,
        order=value.order,
        attempted_cards=value.attempted_cards,
        feedback_verification=value.feedback_verification,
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
        if type(self.implementation_order) is not int or self.implementation_order < 1:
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
        object.__setattr__(
            self,
            "global_checks",
            _normalise_global_checks(
                self.global_checks,
                boundary="verification evidence global checks",
            ),
        )


def _normalise_verification_evidence(
    value: object, *, boundary: str
) -> VerificationEvidence:
    """Rebuild verification facts so forged frozen rows cannot alter a gate."""

    if type(value) is not VerificationEvidence:
        raise EvidenceViolation(f"{boundary} requires exact VerificationEvidence")
    return VerificationEvidence(
        report=value.report,
        guide=value.guide,
        implementation_report=value.implementation_report,
        implementation_order=value.implementation_order,
        previous_verification_report=value.previous_verification_report,
        outcomes=value.outcomes,
        target_open_ivs=value.target_open_ivs,
        global_checks=value.global_checks,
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


def _normalise_direct_target_iv_origin(
    value: object, *, boundary: str
) -> DirectTargetIVOriginProvenance:
    """Rebuild the finite direct-origin proof at a public boundary."""

    if type(value) is not DirectTargetIVOriginProvenance:
        raise EvidenceViolation(
            f"{boundary} requires exact DirectTargetIVOriginProvenance"
        )
    return DirectTargetIVOriginProvenance(
        current_head=value.current_head,
        direct_current_iv=value.direct_current_iv,
        origin_card=value.origin_card,
        direct_current_iv_cards=value.direct_current_iv_cards,
        origin_op=value.origin_op,
        origin_card_sources=value.origin_card_sources,
    )


def _normalise_carried_target_iv_provenance(
    value: object, *, boundary: str
) -> CarriedTargetIVProvenance:
    """Rebuild the one-hop carried proof at a public boundary."""

    if type(value) is not CarriedTargetIVProvenance:
        raise EvidenceViolation(f"{boundary} requires exact CarriedTargetIVProvenance")
    return CarriedTargetIVProvenance(
        current_head=value.current_head,
        direct_current_iv=value.direct_current_iv,
        predecessor_report=value.predecessor_report,
        current_head_predecessor_reports=value.current_head_predecessor_reports,
        carried_predecessor_iv=value.carried_predecessor_iv,
        canonical_op=value.canonical_op,
        canonical_op_parents=value.canonical_op_parents,
    )


def _normalise_recarried_target_iv_provenance(
    value: object, *, boundary: str
) -> RecarriedTargetIVProvenance:
    """Rebuild the fixed two-hop carried proof at a public boundary."""

    if type(value) is not RecarriedTargetIVProvenance:
        raise EvidenceViolation(
            f"{boundary} requires exact RecarriedTargetIVProvenance"
        )
    return RecarriedTargetIVProvenance(
        current_head=value.current_head,
        direct_current_iv=value.direct_current_iv,
        immediate_predecessor_report=value.immediate_predecessor_report,
        current_head_parent_reports=value.current_head_parent_reports,
        immediate_predecessor_iv=value.immediate_predecessor_iv,
        ancestor_report=value.ancestor_report,
        immediate_predecessor_parent_reports=value.immediate_predecessor_parent_reports,
        ancestor_iv=value.ancestor_iv,
        canonical_op=value.canonical_op,
        canonical_op_parents=value.canonical_op_parents,
        origin_card=value.origin_card,
        ancestor_iv_cards=value.ancestor_iv_cards,
        origin_op=value.origin_op,
        origin_card_sources=value.origin_card_sources,
    )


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
        if type(self.source_reports) not in {frozenset, set, tuple}:
            raise EvidenceViolation(
                "target IV replan source reports must be an exact frozenset, set, or tuple"
            )
        exact_source_reports = frozenset(
            _exact_markdown_path(source, kind="target IV replan source report")
            for source in self.source_reports
        )
        if not exact_source_reports:
            raise EvidenceViolation(
                "target IV replan evidence requires complete guide source reports"
            )
        direct_origin = (
            None
            if self.direct_origin_provenance is None
            else _normalise_direct_target_iv_origin(
                self.direct_origin_provenance,
                boundary="target-IV evidence direct-origin provenance",
            )
        )
        carried = (
            None
            if self.carried_provenance is None
            else _normalise_carried_target_iv_provenance(
                self.carried_provenance,
                boundary="target-IV evidence carried provenance",
            )
        )
        recarried = (
            None
            if self.recarried_provenance is None
            else _normalise_recarried_target_iv_provenance(
                self.recarried_provenance,
                boundary="target-IV evidence re-carried provenance",
            )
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
        exact_card_sources = _normalise_card_source_mapping(
            self.card_sources,
            boundary="target IV replan evidence",
        )
        for exact_sources in exact_card_sources.values():
            if {
                source.rpartition("#")[0] for source in exact_sources
            } - permitted_reports:
                raise EvidenceViolation(
                    "target IV replan card sources must belong to its direct or typed transitive provenance reports"
                )
        object.__setattr__(self, "source_reports", exact_source_reports)
        object.__setattr__(self, "card_sources", exact_card_sources)
        object.__setattr__(self, "direct_origin_provenance", direct_origin)
        object.__setattr__(self, "carried_provenance", carried)
        object.__setattr__(self, "recarried_provenance", recarried)


def _normalise_target_iv_replan_evidence(
    value: object, *, boundary: str
) -> TargetIVReplanEvidence:
    """Rebuild the complete IV proof tree before it changes a live branch."""

    if type(value) is not TargetIVReplanEvidence:
        raise EvidenceViolation(f"{boundary} requires exact TargetIVReplanEvidence")
    return TargetIVReplanEvidence(
        guide=value.guide,
        source_reports=value.source_reports,
        card_sources=value.card_sources,
        direct_origin_provenance=value.direct_origin_provenance,
        carried_provenance=value.carried_provenance,
        recarried_provenance=value.recarried_provenance,
    )


@dataclass(frozen=True)
class EffectReplanEvidence:
    """Immutable Markdown-derived binding for one queued EFF replan guide.

    The current effect batch has exactly one outcome-report source.  Every
    planned target card must both belong to this proposed guide and retain one
    or more of that batch's exact ``EFF-nn`` rows.  This deliberately prevents
    a same-phase caller from substituting a plausible but unrelated guide.
    """

    guide: str
    source_report: str
    card_sources: Mapping[str, frozenset[str] | set[str] | tuple[str, ...]]

    def __post_init__(self) -> None:
        _exact_markdown_path(self.guide, kind="effect replan guide")
        _exact_markdown_path(self.source_report, kind="effect replan source report")
        exact_card_sources = _normalise_card_source_mapping(
            self.card_sources,
            boundary="effect replan evidence",
            source_prefix="EFF-",
        )
        for exact_sources in exact_card_sources.values():
            if {source.rpartition("#")[0] for source in exact_sources} != {
                self.source_report
            }:
                raise EvidenceViolation(
                    "effect replan card sources must belong only to its exact outcome report"
                )
        object.__setattr__(self, "card_sources", exact_card_sources)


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


def _normalise_iteration_snapshot(
    snapshot: IterationSnapshot, *, boundary: str
) -> IterationSnapshot:
    """Copy one exact snapshot before a boundary reads its ledger fields.

    A frozen dataclass is not a trust boundary: callers can mutate one through
    ``object.__setattr__`` and an attribute-compatible object can change values
    between the validation and commit reads.  Capture and validate every field
    once, then make the rest of the transition use this fresh frozen copy.
    """

    if type(snapshot) is not IterationSnapshot:
        raise EvidenceViolation(f"{boundary} requires an exact IterationSnapshot")

    iteration = snapshot.iteration
    open_set = snapshot.open_set
    left = snapshot.left
    entered = snapshot.entered
    target_subset = snapshot.target_subset
    if type(iteration) is not int or iteration < 0:
        raise EvidenceViolation(
            f"{boundary} snapshot iteration must be a non-negative int"
        )

    def exact_refs(values: frozenset[str], *, label: str) -> frozenset[str]:
        if type(values) is not frozenset:
            raise EvidenceViolation(f"{boundary} snapshot {label} must be a frozenset")
        normalised: list[str] = []
        for ref in values:
            if type(ref) is not str:
                raise EvidenceViolation(
                    f"{boundary} snapshot {label} must contain exact ref strings"
                )
            normalised.append(_exact_ref(ref))
        return frozenset(normalised)

    exact_open_set = exact_refs(open_set, label="open_set")
    exact_left = exact_refs(left, label="left")
    exact_entered = exact_refs(entered, label="entered")
    exact_target_subset = exact_refs(target_subset, label="target_subset")
    if not exact_target_subset <= exact_open_set:
        raise ScopeViolation("target subset must be a subset of O(n)")
    return IterationSnapshot(
        iteration=iteration,
        open_set=exact_open_set,
        left=exact_left,
        entered=exact_entered,
        target_subset=exact_target_subset,
    )


def _normalise_phase_pointers(
    pointers: PhasePointers, *, boundary: str
) -> PhasePointers:
    """Freeze one exact pointer bundle before the machine stores it.

    ``PhasePointers`` is intentionally a plain in-memory value.  Rebuilding it
    here keeps an attribute-compatible object, or a post-construction mutation
    of a frozen dataclass, from changing open-set or severity evidence after
    constructor validation.
    """

    if type(pointers) is not PhasePointers:
        raise EvidenceViolation(f"{boundary} requires exact PhasePointers")

    entry_projection = pointers.entry_projection
    root_sources = pointers.root_sources
    work_source = pointers.work_source
    effect_source = pointers.effect_source
    closure_guide = pointers.closure_guide
    current_guide = pointers.current_guide
    pending_attempt = pointers.pending_implementation_attempt
    latest_implementation_report = pointers.latest_implementation_report
    verification_chain_head = pointers.verification_chain_head
    outcome_pending = pointers.outcome_pending
    effect_queue = pointers.effect_queue
    current_effect_source = pointers.current_effect_source
    repair_cards = pointers.repair_cards
    invocation_interface_cards = pointers.invocation_interface_cards
    target_open_refs = pointers.target_open_refs
    global_open_set = pointers.global_open_set
    global_left = pointers.global_left
    global_entered = pointers.global_entered
    target_subset = pointers.target_subset
    entering_ref_accounting = pointers.entering_ref_accounting
    severity_floor = pointers.severity_floor
    delivery_round = pointers.delivery_round
    round_bound = pointers.round_bound

    def exact_path(value: object, *, label: str, marker: str | None = None) -> str:
        if type(value) is not str:
            raise EvidenceViolation(
                f"{boundary} {label} must be an exact Markdown path"
            )
        return _exact_markdown_path(value, kind=f"{boundary} {label}", marker=marker)

    def optional_path(
        value: object, *, label: str, marker: str | None = None
    ) -> str | None:
        if value is None:
            return None
        return exact_path(value, label=label, marker=marker)

    def exact_paths(
        value: object, *, label: str, marker: str | None = None
    ) -> tuple[str, ...]:
        if type(value) is not tuple:
            raise EvidenceViolation(
                f"{boundary} {label} must be a tuple of exact paths"
            )
        return tuple(exact_path(item, label=label, marker=marker) for item in value)

    def exact_refs(
        value: object, *, label: str, prefix: str | None = None
    ) -> frozenset[str]:
        if type(value) is not frozenset:
            raise EvidenceViolation(f"{boundary} {label} must be a frozenset")
        normalised: list[str] = []
        for ref in value:
            if type(ref) is not str:
                raise EvidenceViolation(
                    f"{boundary} {label} must contain exact ref strings"
                )
            normalised.append(_exact_ref(ref, prefix=prefix))
        return frozenset(normalised)

    exact_entry_projection = optional_path(entry_projection, label="entry projection")
    exact_root_sources = exact_paths(root_sources, label="root sources")
    exact_work_source = exact_path(work_source, label="work source")
    exact_effect_source = optional_path(effect_source, label="effect source")
    exact_closure_guide = exact_path(closure_guide, label="closure guide")
    exact_current_guide = exact_path(current_guide, label="current guide")
    if pending_attempt is None:
        exact_pending_attempt = None
    else:
        if type(pending_attempt) is not ImplementationAttemptAdmission:
            raise EvidenceViolation(
                f"{boundary} pending implementation attempt must be exact"
            )
        exact_pending_attempt = ImplementationAttemptAdmission(
            guide=exact_path(
                pending_attempt.guide,
                label="pending implementation guide",
            ),
            delivery_round=pending_attempt.delivery_round,
            attempted_cards=exact_refs(
                pending_attempt.attempted_cards,
                label="pending implementation cards",
                prefix="IMPL-",
            ),
            verification_feedback=optional_path(
                pending_attempt.verification_feedback,
                label="pending implementation verification feedback",
                marker="-verify-report-",
            ),
            round_bound=pending_attempt.round_bound,
        )
    exact_latest_implementation_report = optional_path(
        latest_implementation_report,
        label="latest implementation report",
        marker="-impl-report-",
    )
    exact_verification_chain_head = optional_path(
        verification_chain_head,
        label="verification chain head",
        marker="-verify-report-",
    )
    exact_outcome_pending = exact_paths(outcome_pending, label="outcome pending")
    if type(effect_queue) is not tuple:
        raise EvidenceViolation(f"{boundary} effect queue must be a tuple")
    exact_effect_queue: list[EffectBatch] = []
    for batch in effect_queue:
        if type(batch) is not EffectBatch:
            raise EvidenceViolation(
                f"{boundary} effect queue must contain exact EffectBatch rows"
            )
        if type(batch.refs) is not tuple:
            raise EvidenceViolation(f"{boundary} effect batch refs must be a tuple")
        exact_refs_in_batch: list[str] = []
        for ref in batch.refs:
            if type(ref) is not str:
                raise EvidenceViolation(
                    f"{boundary} effect batch refs must contain exact ref strings"
                )
            exact_refs_in_batch.append(_exact_ref(ref, prefix="EFF-"))
        exact_effect_queue.append(
            EffectBatch(
                branch_origin=exact_path(batch.branch_origin, label="effect origin"),
                source_report=exact_path(batch.source_report, label="effect source"),
                refs=tuple(exact_refs_in_batch),
            )
        )
    exact_current_effect_source = optional_path(
        current_effect_source,
        label="current effect source",
    )
    exact_repair_cards = exact_refs(repair_cards, label="repair cards", prefix="IMPL-")
    exact_interface_cards = exact_refs(
        invocation_interface_cards,
        label="invocation interface cards",
        prefix="IMPL-",
    )
    exact_target_open_refs = exact_refs(target_open_refs, label="target open refs")
    exact_global_open_set = exact_refs(global_open_set, label="global open set")
    exact_global_left = exact_refs(global_left, label="global left")
    exact_global_entered = exact_refs(global_entered, label="global entered")
    exact_target_subset = exact_refs(target_subset, label="target subset")
    exact_accounting = _normalise_entering_ref_accounting(
        entering_ref_accounting,
        boundary=f"{boundary} entering-ref accounting",
    )
    if severity_floor is not None and type(severity_floor) is not SeverityFloor:
        raise EvidenceViolation(f"{boundary} severity floor must be exact")
    if type(delivery_round) is not int:
        raise EvidenceViolation(f"{boundary} delivery round must be an int")
    if type(round_bound) is not int:
        raise EvidenceViolation(f"{boundary} round bound must be an int")
    return PhasePointers(
        entry_projection=exact_entry_projection,
        root_sources=exact_root_sources,
        work_source=exact_work_source,
        effect_source=exact_effect_source,
        closure_guide=exact_closure_guide,
        current_guide=exact_current_guide,
        pending_implementation_attempt=exact_pending_attempt,
        latest_implementation_report=exact_latest_implementation_report,
        verification_chain_head=exact_verification_chain_head,
        outcome_pending=exact_outcome_pending,
        effect_queue=tuple(exact_effect_queue),
        current_effect_source=exact_current_effect_source,
        repair_cards=exact_repair_cards,
        invocation_interface_cards=exact_interface_cards,
        target_open_refs=exact_target_open_refs,
        global_open_set=exact_global_open_set,
        global_left=exact_global_left,
        global_entered=exact_global_entered,
        target_subset=exact_target_subset,
        entering_ref_accounting=exact_accounting,
        severity_floor=severity_floor,
        delivery_round=delivery_round,
        round_bound=round_bound,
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
        if type(emitted_effect_refs) is not tuple:
            raise EvidenceViolation("emitted effect refs must be an exact tuple")
        exact_effect_refs = tuple(
            _exact_ref(ref, prefix="EFF-") for ref in emitted_effect_refs
        )
        if len(set(exact_effect_refs)) != len(exact_effect_refs):
            raise EvidenceViolation("emitted effect refs must be duplicate-free")
        batch = None
        if self.current_kind == "root":
            if exact_effect_refs:
                batch = EffectBatch(
                    branch_origin=self.current_source,
                    source_report=outcome_report,
                    refs=exact_effect_refs,
                )
                self.effect_pending.append(batch)
        elif self.current_kind == "effect":
            if self.current_effect is None or not self.effect_pending:
                raise TransitionViolation("effect outcome lost its current branch")
            if self.effect_pending[0] != self.current_effect:
                raise TransitionViolation("effect branch order changed while measuring")
            if exact_effect_refs:
                batch = EffectBatch(
                    branch_origin=self.current_effect.branch_origin,
                    source_report=outcome_report,
                    refs=exact_effect_refs,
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

    # Compatibility alias for callers that need the default. The machine snapshots
    # its plan-selected bound at construction; PhasePointers carries that value in
    # every rendered state transition.
    MAX_DELIVERY_ROUNDS = DEFAULT_ROUND_BOUND
    GLOBAL_STALL_WINDOW = 2

    @staticmethod
    def _require_disjoint_source_and_guide_paths(pointers: PhasePointers) -> None:
        """Allow same-role pointer aliases, never an artifact's source→guide swap."""

        source_paths = {
            *pointers.root_sources,
            pointers.work_source,
            *pointers.outcome_pending,
        }
        for path in (
            pointers.entry_projection,
            pointers.effect_source,
            pointers.current_effect_source,
        ):
            if path is not None:
                source_paths.add(path)
        for batch in pointers.effect_queue:
            source_paths.add(batch.branch_origin)
            source_paths.add(batch.source_report)

        guide_paths = {pointers.closure_guide, pointers.current_guide}
        if pointers.pending_implementation_attempt is not None:
            guide_paths.add(pointers.pending_implementation_attempt.guide)
        collisions = source_paths & guide_paths
        if collisions:
            raise EvidenceViolation(
                "one artifact path cannot hold both source and guide roles: "
                + ", ".join(sorted(collisions))
            )

    @property
    def pointers(self) -> PhasePointers:
        """Return a reconstructed pointer snapshot with private round authority.

        ``PhasePointers`` stays an inspectable plain value, so callers can
        accidentally or deliberately bypass its frozen dataclass guard with
        ``object.__setattr__``.  Returning a canonical snapshot makes that
        mutation affect only the caller's temporary value; admission, rendered
        handovers, and future snapshots retain the machine's private count.
        """

        return replace(
            self._pointers,
            delivery_round=self._spent_delivery_round,
            round_bound=self._round_bound,
        )

    @pointers.setter
    def pointers(self, value: PhasePointers) -> None:
        """Permit test/setup pointer replacement without replacing round state."""

        pointers = _normalise_phase_pointers(
            value,
            boundary="DeliveryPhaseMachine pointer assignment",
        )
        if pointers.round_bound != self._round_bound:
            raise EvidenceViolation(
                "a delivery machine cannot replace its authoritative round bound"
            )
        if pointers.delivery_round != self._spent_delivery_round:
            raise EvidenceViolation(
                "a delivery machine cannot replace its authoritative delivery round"
            )
        self._require_disjoint_source_and_guide_paths(pointers)
        self._pointers = pointers

    def __init__(
        self,
        *,
        pointers: PhasePointers,
        target_cards: frozenset[str],
        target_findings: frozenset[str],
        requires_closing_reaudit: bool = False,
    ) -> None:
        pointers = _normalise_phase_pointers(
            pointers,
            boundary="DeliveryPhaseMachine",
        )
        self._require_disjoint_source_and_guide_paths(pointers)
        target_cards = _normalise_ref_set(
            target_cards,
            boundary="DeliveryPhaseMachine",
            label="target cards",
            prefix="IMPL-",
            nonempty=True,
        )
        target_findings = _normalise_ref_set(
            target_findings,
            boundary="DeliveryPhaseMachine",
            label="target findings",
            nonempty=True,
        )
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
        self._round_bound = pointers.round_bound
        self._spent_delivery_round = pointers.delivery_round
        self._pointers = pointers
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
        self.requires_closing_reaudit = requires_closing_reaudit
        self.severity_floor: SeverityFloor | None = None
        self.closing_reaudit_report: str | None = None
        self._seen_guides = {pointers.current_guide, pointers.closure_guide}
        self._current_audit_report: str | None = None
        self._current_audit_version: int | None = None
        if requires_closing_reaudit:
            if len(pointers.root_sources) != 1:
                raise EvidenceViolation(
                    "a full pipeline must start from one exact opening code audit"
                )
            if type(pointers.severity_floor) is not SeverityFloor:
                raise EvidenceViolation(
                    "a full pipeline requires one exact stored SeverityFloor"
                )
            self.severity_floor = pointers.severity_floor
            self._current_audit_report = pointers.root_sources[0]
            self._current_audit_version = _code_review_version(
                pointers.root_sources[0], kind="full opening audit"
            )
        self.outcomes = OutcomeQueue.from_roots(pointers.outcome_pending)
        # A path can play one artifact role in one machine only.  Start with all
        # admitted source and guide paths, then retain successful report paths
        # even after a replan replaces the visible pointers.
        self._used_artifact_paths = self._active_artifact_role_paths()
        self._continuation_predecessor_artifact_paths: frozenset[str] = frozenset()

    @classmethod
    def rehydrate_continuation(
        cls,
        *,
        bootstrap_pointers: PhasePointers,
        resume_scope: ContinuationResumeScope,
        evidence: ContinuationRehydrationEvidence,
    ) -> DeliveryPhaseMachine:
        """Adopt divergent completed attempts as cost/provenance only.

        The ordinary constructor intentionally accepts a fresh round-zero chain
        only.  This is the sole nonzero entry: it validates a clean round-zero
        bootstrap and immutable predecessor facts, builds that ordinary fresh
        machine, then derives the spent count.  It never imports a predecessor
        implementation report, verification-chain head, outcome, IV, or global
        check into the new branch.
        """

        pointers = _normalise_phase_pointers(
            bootstrap_pointers,
            boundary="continuation rehydration bootstrap",
        )
        continuation = _normalise_continuation_rehydration_evidence(
            evidence,
            boundary="continuation rehydration",
        )
        exact_resume_scope = _normalise_continuation_resume_scope(
            resume_scope,
            boundary="continuation rehydration caller-derived scope",
        )

        if continuation.resume_scope != exact_resume_scope:
            raise EvidenceViolation(
                "continuation evidence scope must equal the caller-derived resume scope"
            )

        if pointers.delivery_round != 0:
            raise EvidenceViolation(
                "continuation rehydration requires a clean bootstrap at delivery_round zero"
            )
        if (
            pointers.pending_implementation_attempt is not None
            or pointers.latest_implementation_report is not None
            or pointers.verification_chain_head is not None
            or pointers.repair_cards
        ):
            raise EvidenceViolation(
                "continuation rehydration bootstrap must have no inherited implementation or verification chain state"
            )
        if (
            pointers.effect_source is not None
            or pointers.current_effect_source is not None
            or pointers.effect_queue
        ):
            raise EvidenceViolation(
                "continuation rehydration bootstrap must not inherit an effect branch"
            )
        if pointers.outcome_pending != pointers.root_sources:
            raise EvidenceViolation(
                "continuation rehydration bootstrap must have every resume root pending"
            )
        if (
            pointers.global_left
            or pointers.global_entered
            or pointers.entering_ref_accounting
        ):
            raise EvidenceViolation(
                "continuation rehydration requires a fresh O(0) without prior deltas"
            )
        if pointers.current_guide != exact_resume_scope.resume_guide:
            raise EvidenceViolation(
                "continuation rehydration bootstrap guide must equal the resume guide"
            )
        if pointers.root_sources != exact_resume_scope.resume_roots:
            raise EvidenceViolation(
                "continuation rehydration bootstrap roots must equal the resume roots"
            )
        if pointers.closure_guide != exact_resume_scope.package_identity.first_guide:
            raise EvidenceViolation(
                "continuation rehydration bootstrap closure guide must equal the package first guide"
            )
        if pointers.round_bound != exact_resume_scope.active_round_bound:
            raise EvidenceViolation(
                "continuation rehydration bootstrap bound must equal the active bound"
            )
        if (
            pointers.severity_floor
            != exact_resume_scope.package_identity.severity_floor
        ):
            raise EvidenceViolation(
                "continuation rehydration bootstrap severity floor must equal the package identity"
            )
        if pointers.target_open_refs != exact_resume_scope.target_findings:
            raise ScopeViolation(
                "continuation rehydration bootstrap target refs must equal the resume target findings"
            )
        if not exact_resume_scope.target_findings <= pointers.global_open_set:
            raise ScopeViolation(
                "continuation rehydration fresh O(0) must contain every target finding"
            )
        predecessor_paths = continuation.predecessor_artifact_paths
        if exact_resume_scope.resume_guide in predecessor_paths:
            raise EvidenceViolation(
                "continuation resume guide must not reuse a predecessor artifact"
            )
        bootstrap_source_report_paths = {
            *pointers.root_sources,
            pointers.work_source,
            *pointers.outcome_pending,
        }
        for path in (
            pointers.entry_projection,
            pointers.effect_source,
            pointers.current_effect_source,
            pointers.latest_implementation_report,
            pointers.verification_chain_head,
        ):
            if path is not None:
                bootstrap_source_report_paths.add(path)
        if pointers.pending_implementation_attempt is not None:
            feedback = pointers.pending_implementation_attempt.verification_feedback
            if feedback is not None:
                bootstrap_source_report_paths.add(feedback)
        for batch in pointers.effect_queue:
            bootstrap_source_report_paths.add(batch.branch_origin)
            bootstrap_source_report_paths.add(batch.source_report)
        collisions = predecessor_paths & bootstrap_source_report_paths
        if collisions:
            raise EvidenceViolation(
                "continuation bootstrap source/report roles must not reuse predecessor artifacts: "
                + ", ".join(sorted(collisions))
            )

        machine = cls(
            pointers=pointers,
            target_cards=cast(frozenset[str], exact_resume_scope.resume_cards),
            target_findings=cast(frozenset[str], exact_resume_scope.target_findings),
        )
        machine._install_delivery_round(continuation.spent_rounds)
        machine._continuation_predecessor_artifact_paths = (
            continuation.predecessor_artifact_paths
        )
        machine._used_artifact_paths.update(
            machine._continuation_predecessor_artifact_paths
        )
        return machine

    def _install_delivery_round(self, delivery_round: int, **changes: Any) -> None:
        """Install the only machine-authoritative delivery count and snapshot."""

        if type(delivery_round) is not int:
            raise EvidenceViolation("authoritative delivery round must be an int")
        if delivery_round < 0 or delivery_round > self._round_bound:
            raise EvidenceViolation(
                "authoritative delivery round must be between zero and the configured round bound"
            )
        next_pointers = replace(
            self._pointers,
            delivery_round=delivery_round,
            round_bound=self._round_bound,
            **changes,
        )
        self._spent_delivery_round = delivery_round
        self._pointers = next_pointers

    def _advance_delivery_round(self, **changes: Any) -> int:
        """Advance one admitted implementation attempt from private round state."""

        next_round = self._spent_delivery_round + 1
        self._install_delivery_round(next_round, **changes)
        return next_round

    def _replace_pointers(self, **changes: Any) -> None:
        """Carry private round state through every non-advancing transition."""

        if "round_bound" in changes:
            raise EvidenceViolation("a delivery machine cannot replace its round bound")
        if "delivery_round" in changes:
            raise EvidenceViolation(
                "a delivery machine cannot replace its authoritative delivery round"
            )
        self._install_delivery_round(self._spent_delivery_round, **changes)

    def _sync_outcome_pointers(self) -> None:
        self._replace_pointers(
            outcome_pending=tuple(self.outcomes.root_pending),
            effect_queue=tuple(self.outcomes.effect_pending),
            current_effect_source=(
                self.outcomes.current_source
                if self.outcomes.current_kind == "effect"
                else None
            ),
        )

    def _active_artifact_role_paths(self) -> set[str]:
        """Return every source, guide, and currently-addressable report path."""

        paths = set(self._seen_guides)
        pointers = self.pointers
        paths.update(pointers.root_sources)
        paths.add(pointers.work_source)
        for path in (
            pointers.entry_projection,
            pointers.effect_source,
            pointers.current_effect_source,
            pointers.latest_implementation_report,
            pointers.verification_chain_head,
            self.closing_reaudit_report,
            self._current_audit_report,
        ):
            if path is not None:
                paths.add(path)
        if pointers.pending_implementation_attempt is not None:
            paths.add(pointers.pending_implementation_attempt.guide)
            if (
                pointers.pending_implementation_attempt.verification_feedback
                is not None
            ):
                paths.add(pointers.pending_implementation_attempt.verification_feedback)
        paths.update(pointers.outcome_pending)
        paths.update(self.outcomes.root_pending)
        if self.outcomes.current_source is not None:
            paths.add(self.outcomes.current_source)
        batches = (
            *pointers.effect_queue,
            *self.outcomes.effect_pending,
        )
        if self.outcomes.current_effect is not None:
            batches = (*batches, self.outcomes.current_effect)
        for batch in batches:
            paths.add(batch.branch_origin)
            paths.add(batch.source_report)
        return paths

    def _require_fresh_artifact_path(self, path: str, *, kind: str) -> None:
        if path in self._used_artifact_paths | self._active_artifact_role_paths():
            raise EvidenceViolation(
                f"{kind} must be fresh and must not collide with an existing "
                "source, guide, or report"
            )

    def _remember_artifact_path(self, path: str) -> None:
        self._used_artifact_paths.add(path)

    def _require_next_snapshot(
        self,
        snapshot: IterationSnapshot,
        *,
        enforce_target_lineage: bool = True,
    ) -> IterationSnapshot:
        """Bind one canonical ledger observation to the stored O(n-1)."""

        exact_snapshot = _normalise_iteration_snapshot(
            snapshot,
            boundary="ledger observation",
        )

        expected_iteration = self._last_ledger_iteration + 1
        if exact_snapshot.iteration != expected_iteration:
            raise EvidenceViolation(
                f"expected ledger observation {expected_iteration}, "
                f"got {exact_snapshot.iteration}"
            )
        stored_open = self.pointers.global_open_set
        expected_left = stored_open - exact_snapshot.open_set
        expected_entered = exact_snapshot.open_set - stored_open
        if (
            exact_snapshot.left != expected_left
            or exact_snapshot.entered != expected_entered
        ):
            raise EvidenceViolation(
                "ledger snapshot deltas must derive from stored O(n-1); "
                f"expected left={sorted(expected_left)} and "
                f"entered={sorted(expected_entered)}"
            )
        if enforce_target_lineage:
            # A new ledger row may introduce a fresh target only when the
            # surrounding phase has its own typed evidence.  It must never
            # silently drop an already-open target or a fresh dirty-IV.  The
            # prior target projection is therefore a required subset, rather
            # than a closed universe that would reject legal re-carried rows.
            required_target_subset = (
                exact_snapshot.open_set & self.pointers.target_open_refs
            ) | frozenset(self.open_target_ivs)
            if not required_target_subset <= exact_snapshot.target_subset:
                raise ScopeViolation(
                    "ledger target subset must retain every still-open target ref; "
                    f"required {sorted(required_target_subset)}"
                )
        return exact_snapshot

    def begin_implementation_attempt(
        self,
        *,
        guide: str,
        attempted_cards: frozenset[str],
        changed_declared_scope: frozenset[str] = frozenset(),
    ) -> BlockedHandover | None:
        """Admit `/start-impl` before agents or an implementation report exist.

        The round limit is intentionally checked before guide/card validation: at the
        configured bound, a prospective next command is blocked without requiring a
        hypothetical report or allowing malformed prospective evidence to hide the
        terminal gate.
        """

        if self.phase not in {Phase.IMPLEMENT, Phase.VERIFY_DIRTY}:
            raise TransitionViolation(f"cannot begin implementation from {self.phase}")
        if self.pointers.pending_implementation_attempt is not None:
            raise TransitionViolation("an implementation attempt is already admitted")
        if self._spent_delivery_round >= self._round_bound:
            next_round = self._spent_delivery_round + 1
            return self.stop(
                StopReason.BOUND,
                triggering_evidence=(
                    "delivery round bound reached: "
                    f"{self._round_bound} completed implementation → "
                    "fresh-verification attempts; the next /start-impl attempt "
                    f"would start delivery round {next_round} before agents or an "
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
        exact_attempted_cards = _normalise_ref_set(
            attempted_cards,
            boundary="begin_implementation_attempt",
            label="attempted cards",
            prefix="IMPL-",
            nonempty=True,
        )
        exact_changed_declared_scope = _normalise_ref_set(
            changed_declared_scope,
            boundary="begin_implementation_attempt",
            label="changed declared scope",
            prefix="IMPL-",
        )
        expected = self.required_implementation_cards(
            changed_declared_scope=exact_changed_declared_scope
        )
        if exact_attempted_cards != expected:
            raise ScopeViolation(
                "implementation attempt must equal the repair selection; "
                f"expected {sorted(expected)}, got {sorted(exact_attempted_cards)}"
            )
        admission = ImplementationAttemptAdmission(
            guide=guide,
            delivery_round=self._spent_delivery_round + 1,
            attempted_cards=exact_attempted_cards,
            verification_feedback=self.pointers.verification_chain_head,
            round_bound=self._round_bound,
        )
        self._advance_delivery_round(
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
        _exact_markdown_path(guide, kind="replanned guide")
        if guide in self._seen_guides:
            raise EvidenceViolation("every IV/EFF replan requires a new exact guide")
        self._require_fresh_artifact_path(guide, kind="replanned guide")
        target_cards = _normalise_ref_set(
            target_cards,
            boundary="replanned guide",
            label="target cards",
            prefix="IMPL-",
            nonempty=True,
        )
        target_findings = _normalise_ref_set(
            target_findings,
            boundary="replanned guide",
            label="target findings",
            nonempty=True,
        )
        invocation_interface_cards = _normalise_ref_set(
            invocation_interface_cards,
            boundary="replanned guide",
            label="invocation interface cards",
            prefix="IMPL-",
        )
        target_open_refs = _normalise_ref_set(
            target_open_refs,
            boundary="replanned guide",
            label="target open refs",
        )
        global_open_set = _normalise_ref_set(
            global_open_set,
            boundary="replanned guide",
            label="global open set",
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
        self._replace_pointers(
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
        self._seen_guides.add(guide)
        self._remember_artifact_path(guide)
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
        exact_entering_ref_accounting = _normalise_entering_ref_accounting(
            entering_ref_accounting,
            boundary="record_iteration entering-ref accounting",
        )
        exact_repair_cards = _normalise_ref_set(
            repair_cards,
            boundary="record_iteration",
            label="repair cards",
            prefix="IMPL-",
        )
        exact_recurrence_refs = _normalise_ref_set(
            recurrence_refs,
            boundary="record_iteration",
            label="recurrence refs",
        )
        snapshot = self._require_next_snapshot(snapshot)
        accounting_refs = {item.ref for item in exact_entering_ref_accounting}
        if accounting_refs != set(snapshot.entered):
            raise EvidenceViolation(
                "every globally entering ref requires exact subject/cycle/cost accounting"
            )
        if exact_recurrence_refs - snapshot.entered:
            raise EvidenceViolation(
                "recurrence refs must be entering refs in this iteration"
            )
        self._replace_pointers(
            repair_cards=exact_repair_cards,
            target_open_refs=snapshot.target_subset,
            global_open_set=snapshot.open_set,
            global_left=snapshot.left,
            global_entered=snapshot.entered,
            target_subset=snapshot.target_subset,
            entering_ref_accounting=exact_entering_ref_accounting,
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
        if exact_recurrence_refs:
            return self.stop(
                StopReason.RECURRENCE,
                triggering_evidence=(
                    "non-converging entering subjects: "
                    + ", ".join(sorted(exact_recurrence_refs))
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
        changed_declared_scope = _normalise_ref_set(
            changed_declared_scope,
            boundary="required_implementation_cards",
            label="changed declared scope",
            prefix="IMPL-",
        )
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
        evidence: EffectReplanEvidence,
        target_cards: frozenset[str],
        invocation_interface_cards: frozenset[str],
    ) -> BlockedHandover | None:
        """Admit a guide for the next queued EFF branch; its attempt spends a round."""

        if self.phase is not Phase.EFFECT_PLAN or not self.outcomes.effect_pending:
            raise TransitionViolation("effect guide requires the next queued branch")
        if type(evidence) is not EffectReplanEvidence:
            raise EvidenceViolation(
                "effect guide requires immutable exact EffectReplanEvidence"
            )
        # Rebuild the frozen record at the public boundary so a caller cannot
        # mutate a previously admitted dataclass with ``object.__setattr__``.
        evidence = EffectReplanEvidence(
            guide=evidence.guide,
            source_report=evidence.source_report,
            card_sources=evidence.card_sources,
        )
        guide = evidence.guide
        card_sources = cast(Mapping[str, frozenset[str]], evidence.card_sources)
        exact_target_cards = _normalise_ref_set(
            target_cards,
            boundary="effect replan",
            label="target cards",
            prefix="IMPL-",
            nonempty=True,
        )
        exact_interface_cards = _normalise_ref_set(
            invocation_interface_cards,
            boundary="effect replan",
            label="invocation interface cards",
            prefix="IMPL-",
        )
        if {card.rpartition("#")[0] for card in exact_target_cards} != {guide}:
            raise ScopeViolation(
                "every effect replan target card must belong to its proposed guide"
            )
        batch = self.outcomes.effect_pending[0]
        if evidence.source_report != batch.source_report:
            raise EvidenceViolation(
                "effect replan guide must be rooted only in the first queued outcome report"
            )
        if set(card_sources) != set(exact_target_cards):
            raise EvidenceViolation(
                "effect replan evidence must map exactly every target card"
            )
        batch_refs = frozenset(batch.refs)
        if any(sources - batch_refs for sources in card_sources.values()):
            raise EvidenceViolation(
                "effect replan card sources may name only the first queued EFF refs"
            )
        if set().union(*card_sources.values()) != set(batch_refs):
            raise EvidenceViolation(
                "effect replan target-card sources must cover every queued EFF ref"
            )
        all_effect_refs = frozenset(
            ref for pending in self.outcomes.effect_pending for ref in pending.refs
        )
        global_open = self.pointers.global_open_set | all_effect_refs
        target_open = self.pointers.target_open_refs | all_effect_refs
        self._reset_for_replanned_guide(
            guide=guide,
            target_cards=exact_target_cards,
            target_findings=batch_refs,
            invocation_interface_cards=exact_interface_cards,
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

        evidence = _normalise_target_iv_replan_evidence(
            evidence,
            boundary="accept_target_iv_guide",
        )
        if self.phase is not Phase.VERIFY_DIRTY or not self.open_target_ivs:
            raise TransitionViolation(
                "target IV guide requires a dirty verification with emitted target IVs"
            )
        guide = evidence.guide
        _exact_markdown_path(guide, kind="target IV guide")
        target_cards = _normalise_ref_set(
            target_cards,
            boundary="target IV replan",
            label="target cards",
            prefix="IMPL-",
            nonempty=True,
        )
        invocation_interface_cards = _normalise_ref_set(
            invocation_interface_cards,
            boundary="target IV replan",
            label="invocation interface cards",
            prefix="IMPL-",
        )
        admitted_cards = target_cards | invocation_interface_cards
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
            if self.pointers.target_open_refs != target_ivs:
                raise ScopeViolation(
                    "a direct-only target-IV replan requires its IVs to be the "
                    "only remaining target-open refs; retain prior refs through "
                    "typed direct-origin or carried provenance"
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
            # Like both siblings it also declares the exact subset it inherits,
            # so no arm silently drops a planned, still-open target ref.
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
            if self.pointers.target_open_refs != exact_direct_origin_refs:
                raise ScopeViolation(
                    "a direct-origin target-IV replan requires its current IV and "
                    "origin OP to be the only remaining target-open refs; retain "
                    "any other still-open target ref through carried provenance"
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

        evidence = _normalise_implementation_evidence(
            evidence,
            boundary="accept_implementation",
        )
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
        self._require_fresh_artifact_path(
            evidence.report, kind="implementation evidence"
        )
        self._latest_implementation = evidence
        self._replace_pointers(
            pending_implementation_attempt=None,
            latest_implementation_report=evidence.report,
            repair_cards=(
                evidence.attempted_cards
                if self.latest_measured_outcomes
                else frozenset()
            ),
        )
        self.phase = Phase.VERIFY
        self._remember_artifact_path(evidence.report)

    def accept_verification(
        self, evidence: VerificationEvidence
    ) -> BlockedHandover | None:
        evidence = _normalise_verification_evidence(
            evidence,
            boundary="accept_verification",
        )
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
        self._require_fresh_artifact_path(evidence.report, kind="verification evidence")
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
        self._replace_pointers(verification_chain_head=evidence.report)
        clean_cards = all(
            self.cumulative_outcomes.get(card) is CardOutcome.VERIFIED
            for card in self.target_cards
        )
        self.phase = (
            Phase.VERIFY_CLEAN
            if clean_cards and not self.open_target_ivs
            else Phase.VERIFY_DIRTY
        )
        self._remember_artifact_path(evidence.report)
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
        if self.phase in {Phase.BLOCKED, Phase.SUCCESS}:
            raise TransitionViolation(f"delivery is already terminal: {self.phase}")
        if self.outcomes.current_source is None:
            raise TransitionViolation("no outcome is currently running")
        exact_outcome_report = _exact_markdown_path(
            outcome_report, kind="outcome report"
        )
        self._require_fresh_artifact_path(exact_outcome_report, kind="outcome report")
        if type(emitted_effect_refs) is not tuple:
            raise EvidenceViolation("emitted effect refs must be an exact tuple")
        exact_emitted_effect_refs = tuple(
            _exact_ref(ref, prefix="EFF-") for ref in emitted_effect_refs
        )
        if len(set(exact_emitted_effect_refs)) != len(exact_emitted_effect_refs):
            raise EvidenceViolation("emitted effect refs must be duplicate-free")
        exact_entering_ref_accounting = _normalise_entering_ref_accounting(
            entering_ref_accounting,
            boundary="finish_outcome entering-ref accounting",
        )
        old_effect_refs = (
            frozenset(self.outcomes.current_effect.refs)
            if self.outcomes.current_kind == "effect"
            and self.outcomes.current_effect is not None
            else frozenset()
        )
        new_effect_refs = frozenset(exact_emitted_effect_refs)
        if {item.ref for item in exact_entering_ref_accounting} != set(new_effect_refs):
            raise EvidenceViolation(
                "every emitted EFF requires exact subject/cycle/cost accounting"
            )
        self.outcomes.finish_current(
            outcome_report=exact_outcome_report,
            emitted_effect_refs=exact_emitted_effect_refs,
        )
        self._sync_outcome_pointers()
        target_open = (
            self.pointers.target_open_refs - old_effect_refs
        ) | new_effect_refs
        global_open = (
            self.pointers.global_open_set - old_effect_refs
        ) | new_effect_refs
        self._replace_pointers(
            target_open_refs=frozenset(target_open),
            global_open_set=frozenset(global_open),
            global_left=old_effect_refs,
            global_entered=new_effect_refs,
            target_subset=frozenset(target_open),
            entering_ref_accounting=exact_entering_ref_accounting,
        )
        if not self.outcomes.root_pending and self.outcomes.effect_pending:
            next_batch = self.outcomes.effect_pending[0]
            self._replace_pointers(
                work_source=next_batch.source_report,
                effect_source=next_batch.source_report,
                current_effect_source=next_batch.source_report,
            )
            self.phase = Phase.EFFECT_PLAN
        self._remember_artifact_path(exact_outcome_report)

    def accept_full_reaudit(
        self,
        *,
        report: str,
        report_refs: frozenset[str],
        fresh_cr_severities: tuple[FreshCRSeverity, ...],
        snapshot: IterationSnapshot,
        entering_ref_accounting: tuple[EnteringRefAccounting, ...] = (),
        recurrence_refs: frozenset[str] = frozenset(),
        guide: str | None = None,
        target_cards: frozenset[str] = frozenset(),
        guide_source_reports: frozenset[str] = frozenset(),
        prior_open_ref_accounting: tuple[PriorOpenRefAccounting, ...] = (),
        prior_open_recurrence_links: tuple[PriorOpenRecurrenceLink, ...] = (),
        card_sources: Mapping[
            str, frozenset[str] | set[str] | tuple[str, ...]
        ] = MappingProxyType({}),
        invocation_interface_cards: frozenset[str] = frozenset(),
    ) -> BlockedHandover | None:
        """Accept the fresh closing audit required by a ``full`` pipeline.

        The delivery oracle deliberately stays in ``OUTCOME`` after its queue drains.
        A full-cycle driver calls this method instead of ``declare_success``.  A clean
        re-audit closes the machine; target CR findings replace the current delivery
        root and guide while preserving the cycle-wide round, stall, and recurrence
        counters.  The stored floor and complete typed fresh-row classifications,
        not caller-selected refs, derive that target.  No second state store or
        nested round budget is created.
        """

        if not self.requires_closing_reaudit:
            raise TransitionViolation(
                "a closing re-audit is legal only for a full pipeline"
            )
        if self.phase is not Phase.OUTCOME or not self.outcomes.empty:
            raise TransitionViolation(
                "full re-audit requires drained outcomes after cumulative clean"
            )
        exact_entering_ref_accounting = _normalise_entering_ref_accounting(
            entering_ref_accounting,
            boundary="accept_full_reaudit entering-ref accounting",
        )
        exact_prior_open_ref_accounting = _normalise_prior_open_ref_accounting(
            prior_open_ref_accounting,
            boundary="accept_full_reaudit prior-open CR accounting",
        )
        exact_prior_open_recurrence_links = _normalise_prior_open_recurrence_links(
            prior_open_recurrence_links,
            boundary="accept_full_reaudit prior-open recurrence links",
        )
        exact_fresh_cr_severities = _normalise_fresh_cr_severities(
            fresh_cr_severities,
            boundary="accept_full_reaudit fresh CR severity evidence",
        )
        exact_card_sources = _normalise_card_source_mapping(
            card_sources,
            boundary="accept_full_reaudit",
            source_prefix="CR-",
        )
        exact_cards_argument = _normalise_ref_set(
            target_cards,
            boundary="accept_full_reaudit",
            label="target cards",
            prefix="IMPL-",
        )
        exact_interface_cards = _normalise_ref_set(
            invocation_interface_cards,
            boundary="accept_full_reaudit",
            label="invocation interface cards",
            prefix="IMPL-",
        )
        snapshot = self._require_next_snapshot(snapshot, enforce_target_lineage=False)
        exact_report = _exact_markdown_path(
            report,
            kind="full re-audit report",
            marker="code-review-report-v",
        )
        report_version = _code_review_version(
            exact_report, kind="full closing re-audit report"
        )
        if self._current_audit_version is None or self._current_audit_report is None:
            raise EvidenceViolation("full re-audit lost its opening audit lineage")
        if (
            exact_report == self._current_audit_report
            or report_version != self._current_audit_version + 1
        ):
            raise EvidenceViolation(
                "full re-audit must be the next immutable code-review version"
            )
        self._require_fresh_artifact_path(exact_report, kind="full re-audit report")
        if type(report_refs) is not frozenset:
            raise EvidenceViolation("full re-audit report refs must be a frozenset")
        exact_report_refs = frozenset(
            _exact_ref(ref, prefix="CR-") for ref in report_refs
        )
        if any(ref.rpartition("#")[0] != exact_report for ref in exact_report_refs):
            raise EvidenceViolation(
                "every full re-audit ref must belong to its exact report"
            )
        if {row.ref for row in exact_fresh_cr_severities} != set(exact_report_refs):
            raise EvidenceViolation(
                "full re-audit fresh CR severity evidence must cover every exact "
                "report ref"
            )
        if (
            type(self.pointers.severity_floor) is not SeverityFloor
            or self.pointers.severity_floor is not self.severity_floor
        ):
            raise EvidenceViolation("full pipeline lost its stored severity floor")
        exact_targets = _targets_at_or_above_floor(
            exact_fresh_cr_severities,
            floor=self.pointers.severity_floor,
        )
        if snapshot.target_subset != exact_targets:
            raise ScopeViolation(
                "full re-audit target subset must equal its at-or-above-floor CR refs"
            )
        if {item.ref for item in exact_entering_ref_accounting} != set(
            snapshot.entered
        ):
            raise EvidenceViolation(
                "every full re-audit ref requires exact subject/cycle/cost accounting"
            )
        exact_recurrence_refs = frozenset(
            _exact_ref(ref, prefix="CR-") for ref in recurrence_refs
        )
        if exact_recurrence_refs - snapshot.entered:
            raise EvidenceViolation(
                "full re-audit recurrence refs must be entering refs"
            )
        if snapshot.entered != exact_report_refs:
            unexpected = snapshot.entered - exact_report_refs
            if unexpected:
                self._replace_pointers(
                    global_open_set=snapshot.open_set,
                    global_left=snapshot.left,
                    global_entered=snapshot.entered,
                    target_open_refs=exact_targets,
                    target_subset=exact_targets,
                    entering_ref_accounting=exact_entering_ref_accounting,
                )
                self._last_ledger_iteration = snapshot.iteration
                self._empty_left_streak = (
                    self._empty_left_streak + 1 if not snapshot.left else 0
                )
                handover = self.stop(
                    StopReason.SCOPE_GATE,
                    triggering_evidence=(
                        f"entered({snapshot.iteration}) outside the exact full "
                        "re-audit report: " + ", ".join(sorted(unexpected))
                    ),
                    next_action="operator must explicitly approve a new scoped run",
                )
                self._remember_artifact_path(exact_report)
                return handover
            raise EvidenceViolation(
                "every ref from the fresh full re-audit must enter its ledger observation"
            )
        next_empty_left_streak = self._empty_left_streak + 1 if not snapshot.left else 0

        def commit_snapshot() -> None:
            self._replace_pointers(
                global_open_set=snapshot.open_set,
                global_left=snapshot.left,
                global_entered=snapshot.entered,
                target_open_refs=exact_targets,
                target_subset=exact_targets,
                entering_ref_accounting=exact_entering_ref_accounting,
            )
            self._last_ledger_iteration = snapshot.iteration
            self._empty_left_streak = next_empty_left_streak

        if exact_recurrence_refs:
            commit_snapshot()
            handover = self.stop(
                StopReason.RECURRENCE,
                triggering_evidence=(
                    "non-converging full re-audit subjects: "
                    + ", ".join(sorted(exact_recurrence_refs))
                ),
                next_action="operator must decide whether the subject gets another cycle",
            )
            self._remember_artifact_path(exact_report)
            return handover
        if next_empty_left_streak >= self.GLOBAL_STALL_WINDOW:
            commit_snapshot()
            handover = self.stop(
                StopReason.STALL,
                triggering_evidence=(
                    f"global left(n) was empty for {next_empty_left_streak} "
                    "consecutive ledger observations"
                ),
                next_action="operator must re-scope or end the work",
            )
            self._remember_artifact_path(exact_report)
            return handover

        exact_guide: str | None = None
        exact_cards: frozenset[str] = frozenset()
        normalised_sources: dict[str, frozenset[str]] = {}
        linked_recurrence_refs: frozenset[str] = frozenset()
        if not exact_targets:
            if (
                guide is not None
                or exact_cards_argument
                or guide_source_reports
                or exact_prior_open_ref_accounting
                or exact_prior_open_recurrence_links
                or exact_card_sources
                or exact_interface_cards
            ):
                raise ScopeViolation(
                    "a clean full re-audit with no target findings must not invent a guide"
                )
        else:
            if guide is None:
                raise EvidenceViolation(
                    "target findings from a full re-audit require a new exact impl-guide"
                )
            exact_guide = _exact_markdown_path(guide, kind="full re-audit guide")
            if exact_guide in self._seen_guides:
                raise EvidenceViolation(
                    "target findings from a full re-audit require a new guide"
                )
            if exact_guide == exact_report:
                raise EvidenceViolation(
                    "full re-audit guide must not collide with its fresh report"
                )
            self._require_fresh_artifact_path(exact_guide, kind="full re-audit guide")
            exact_guide_sources = frozenset(
                _exact_markdown_path(source, kind="full re-audit guide source")
                for source in guide_source_reports
            )
            if exact_guide_sources != frozenset({exact_report}):
                raise EvidenceViolation(
                    "full re-audit guide Handoff sources must equal the exact fresh report"
                )
            exact_cards = exact_cards_argument
            if not exact_cards:
                raise ScopeViolation("a target full re-audit guide must contain cards")
            if {card.rpartition("#")[0] for card in exact_cards} != {exact_guide}:
                raise ScopeViolation(
                    "every full re-audit card must belong to the new exact guide"
                )
            if set(exact_card_sources) != set(exact_cards):
                raise EvidenceViolation(
                    "full re-audit card sources must cover every new target card"
                )
            entering_subjects = {
                item.ref: item.subject for item in exact_entering_ref_accounting
            }
            prior_open_subjects: dict[str, str] = {}
            for item in exact_prior_open_ref_accounting:
                if item.ref in prior_open_subjects:
                    raise EvidenceViolation(
                        "full re-audit prior-open CR accounting must be unique"
                    )
                prior_open_subjects[item.ref] = item.subject
            stored_prior_crs = frozenset(
                ref
                for ref in self.pointers.global_open_set
                if ref.rpartition("#")[2].startswith("CR-")
            )
            if set(prior_open_subjects) != set(stored_prior_crs):
                raise EvidenceViolation(
                    "full re-audit prior-open CR accounting must cover every CR "
                    "in stored O(n-1)"
                )
            required_recurrence_pairs = frozenset(
                (current_ref, prior_ref)
                for current_ref in exact_targets
                for prior_ref, prior_subject in prior_open_subjects.items()
                if entering_subjects[current_ref] == prior_subject
            )
            recurrence_pairs = {
                (link.current_ref, link.prior_ref)
                for link in exact_prior_open_recurrence_links
            }
            if len(recurrence_pairs) != len(exact_prior_open_recurrence_links):
                raise EvidenceViolation("full re-audit recurrence links must be unique")
            if any(
                link.current_ref not in exact_targets
                or entering_subjects.get(link.current_ref) != link.subject
                or prior_open_subjects.get(link.prior_ref) != link.subject
                for link in exact_prior_open_recurrence_links
            ):
                raise ScopeViolation(
                    "each prior recurrence must bind open prior and fresh target CRs "
                    "with the same accounted subject"
                )
            if recurrence_pairs != set(required_recurrence_pairs):
                raise EvidenceViolation(
                    "full re-audit recurrence links must exhaustively cover every "
                    "same-subject prior-open CR"
                )
            linked_recurrence_refs = frozenset(
                current_ref for current_ref, _ in required_recurrence_pairs
            )
            exact_prior_sources = frozenset(
                prior_ref for _, prior_ref in required_recurrence_pairs
            )
            allowed_card_sources = exact_targets | exact_prior_sources
            normalised_sources = dict(exact_card_sources)
            if any(
                not sources or sources - allowed_card_sources
                for sources in normalised_sources.values()
            ):
                raise ScopeViolation(
                    "full re-audit cards may source only fresh targets and declared open recurrences"
                )
            for sources in normalised_sources.values():
                fresh_sources = sources & exact_targets
                if not fresh_sources:
                    raise ScopeViolation(
                        "every full re-audit card must source at least one fresh target"
                    )
                for prior_source in sources & exact_prior_sources:
                    if not any(
                        (fresh_source, prior_source) in recurrence_pairs
                        for fresh_source in fresh_sources
                    ):
                        raise ScopeViolation(
                            "a prior recurrence may accompany only its linked fresh same-subject target"
                        )
            for current_ref, prior_ref in required_recurrence_pairs:
                if not any(
                    {current_ref, prior_ref} <= set(sources)
                    for sources in normalised_sources.values()
                ):
                    raise EvidenceViolation(
                        "every prior recurrence must share a card-source row with "
                        "its linked fresh target"
                    )
            if set().union(*normalised_sources.values()) != set(allowed_card_sources):
                raise EvidenceViolation(
                    "the new full re-audit guide must plan every target and declared open recurrence"
                )
            if exact_interface_cards - exact_cards:
                raise ScopeViolation(
                    "full re-audit interface cards must belong to the new guide"
                )

        # Explicit terminal gates above may consume an observation before guide
        # evidence validates. A link-derived recurrence instead reaches here only
        # after its exhaustive evidence validates, preserving an atomic retry.
        if linked_recurrence_refs:
            commit_snapshot()
            handover = self.stop(
                StopReason.RECURRENCE,
                triggering_evidence=(
                    "non-converging full re-audit subjects: "
                    + ", ".join(sorted(linked_recurrence_refs))
                ),
                next_action="operator must decide whether the subject gets another cycle",
            )
            self._remember_artifact_path(exact_report)
            return handover
        commit_snapshot()

        if not exact_targets:
            self._current_audit_report = exact_report
            self._current_audit_version = report_version
            self.closing_reaudit_report = exact_report
            self.declare_success()
            self._remember_artifact_path(exact_report)
            return None

        assert exact_guide is not None

        self.target_cards = exact_cards
        self.target_findings = exact_targets
        self.latest_measured_outcomes = {}
        self.cumulative_outcomes = {}
        self.open_target_ivs = {}
        self._latest_implementation = None
        self._last_verified_implementation_order = 0
        self._last_global_checks = None
        self._outcome_closing_head = None
        self._current_audit_report = exact_report
        self._current_audit_version = report_version
        self._seen_guides.add(exact_guide)
        self._remember_artifact_path(exact_report)
        self._remember_artifact_path(exact_guide)
        self.closing_reaudit_report = None
        self.outcomes = OutcomeQueue.from_roots((exact_report,))
        self._replace_pointers(
            root_sources=(exact_report,),
            work_source=exact_report,
            effect_source=None,
            closure_guide=exact_guide,
            current_guide=exact_guide,
            pending_implementation_attempt=None,
            latest_implementation_report=None,
            verification_chain_head=None,
            outcome_pending=(exact_report,),
            effect_queue=(),
            current_effect_source=None,
            repair_cards=frozenset(),
            invocation_interface_cards=exact_interface_cards,
            target_open_refs=exact_targets,
            target_subset=exact_targets,
        )
        self.phase = Phase.IMPLEMENT
        return None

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
        self._replace_pointers()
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
        if self.terminal_reason is not None:
            raise TransitionViolation(
                f"a {self.terminal_reason} stop is blocked, never success"
            )
        if self.phase is not Phase.OUTCOME or not self.outcomes.empty:
            raise TransitionViolation(
                "success requires completed outcomes after a cumulative clean chain"
            )
        if self.requires_closing_reaudit and self.closing_reaudit_report is None:
            raise TransitionViolation(
                "full pipeline success requires an accepted closing fresh re-audit"
            )
        if self.pointers.target_open_refs:
            raise TransitionViolation(
                "success requires an empty target-open OP/IV/EFF subset"
            )
        if self._last_global_checks is None:
            raise EvidenceViolation("success requires completed global checks")
        self._last_global_checks.require_complete()
        self.phase = Phase.SUCCESS
