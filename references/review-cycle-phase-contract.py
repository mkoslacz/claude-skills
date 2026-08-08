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

    def require_complete(self) -> None:
        missing = [
            label
            for label, passed in (
                ("full regression", self.full_regression),
                ("quality gates", self.quality_gates),
                ("holistic audit", self.holistic_audit),
            )
            if not passed
        ]
        if missing:
            raise EvidenceViolation(
                "every verification, including a selective pass, requires: "
                + ", ".join(missing)
            )


@dataclass(frozen=True)
class PhasePointers:
    root_sources: tuple[str, ...]
    work_source: str
    effect_source: str
    current_guide: str
    latest_implementation_report: str | None = None
    verification_chain_head: str | None = None

    def __post_init__(self) -> None:
        if not self.root_sources:
            raise EvidenceViolation("root_sources must contain at least one report")
        for source in self.root_sources:
            _exact_markdown_path(source, kind="root source")
        _exact_markdown_path(self.work_source, kind="work source")
        _exact_markdown_path(self.effect_source, kind="effect source")
        _exact_markdown_path(self.current_guide, kind="current guide")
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


@dataclass(frozen=True)
class EffectBatch:
    source_report: str
    refs: tuple[str, ...]

    def __post_init__(self) -> None:
        _exact_markdown_path(self.source_report, kind="effect source")
        if not self.refs:
            raise EvidenceViolation("an effect batch must contain at least one EFF ref")
        for ref in self.refs:
            _exact_ref(ref, prefix="EFF-")
            if ref.rpartition("#")[0] != self.source_report:
                raise EvidenceViolation(
                    "every emitted EFF ref must belong to its exact outcome report"
                )


@dataclass
class OutcomeQueue:
    """Ordered root measurements followed by only the effect batches they emit."""

    root_pending: list[str]
    effect_pending: list[EffectBatch] = field(default_factory=list)
    current_source: str | None = None
    current_kind: str | None = None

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
            batch = self.effect_pending.pop(0)
            self.current_source = batch.source_report
            self.current_kind = "effect"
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
        if emitted_effect_refs:
            batch = EffectBatch(outcome_report, emitted_effect_refs)
            self.effect_pending.append(batch)
        self.current_source = None
        self.current_kind = None
        return batch

    @property
    def empty(self) -> bool:
        return (
            not self.root_pending
            and not self.effect_pending
            and self.current_source is None
        )


class DeliveryPhaseMachine:
    """Validate one guide's implementation/verification chain in memory."""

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
        self.pointers = pointers
        self.target_cards = target_cards
        self.target_findings = target_findings
        self.phase = Phase.IMPLEMENT
        self.terminal_reason: StopReason | None = None
        self.latest_measured_outcomes: dict[str, CardOutcome] = {}
        self.cumulative_outcomes: dict[str, CardOutcome] = {}
        self.open_target_ivs: dict[str, frozenset[str]] = {}
        self._latest_implementation: ImplementationEvidence | None = None
        self._last_verified_implementation_order = 0
        self._last_global_checks: GlobalChecks | None = None
        self.outcomes = OutcomeQueue.from_roots(pointers.root_sources)

    def required_implementation_cards(
        self, *, changed_declared_scope: frozenset[str] = frozenset()
    ) -> frozenset[str]:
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

    def accept_implementation(
        self,
        evidence: ImplementationEvidence,
        *,
        changed_declared_scope: frozenset[str] = frozenset(),
    ) -> None:
        if self.phase not in {Phase.IMPLEMENT, Phase.VERIFY_DIRTY}:
            raise TransitionViolation(f"cannot implement from {self.phase}")
        if evidence.guide != self.pointers.current_guide:
            raise EvidenceViolation("implementation report belongs to another guide")
        expected = self.required_implementation_cards(
            changed_declared_scope=changed_declared_scope
        )
        if evidence.attempted_cards != expected:
            raise ScopeViolation(
                "implementation attempt must equal the repair selection; "
                f"expected {sorted(expected)}, got {sorted(evidence.attempted_cards)}"
            )
        if (
            self._latest_implementation is not None
            and evidence.order <= self._latest_implementation.order
        ):
            raise EvidenceViolation("implementation evidence is stale")
        if self.pointers.verification_chain_head is not None:
            if evidence.feedback_verification != self.pointers.verification_chain_head:
                raise EvidenceViolation(
                    "repair implementation must name the exact verification-chain head"
                )
        elif evidence.feedback_verification is not None:
            raise EvidenceViolation(
                "an initial implementation has no verification feedback"
            )
        self._latest_implementation = evidence
        self.pointers = replace(
            self.pointers, latest_implementation_report=evidence.report
        )
        self.phase = Phase.VERIFY

    def accept_verification(self, evidence: VerificationEvidence) -> None:
        if self.phase is not Phase.VERIFY or self._latest_implementation is None:
            raise TransitionViolation(
                "verification requires a new accepted implementation report"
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
        evidence.global_checks.require_complete()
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
        self.phase = Phase.OUTCOME

    def begin_next_outcome(self) -> str:
        if self.phase is not Phase.OUTCOME:
            raise TransitionViolation("outcome queue can run only in the outcome phase")
        return self.outcomes.begin_next()

    def finish_outcome(
        self, *, outcome_report: str, emitted_effect_refs: tuple[str, ...]
    ) -> None:
        self.outcomes.finish_current(
            outcome_report=outcome_report, emitted_effect_refs=emitted_effect_refs
        )
        if not self.outcomes.root_pending and self.outcomes.effect_pending:
            next_batch = self.outcomes.effect_pending[0]
            self.pointers = replace(
                self.pointers,
                work_source=next_batch.source_report,
                effect_source=next_batch.source_report,
            )
            self.phase = Phase.EFFECT_PLAN

    def stop(self, reason: StopReason) -> None:
        if self.phase in {Phase.BLOCKED, Phase.SUCCESS}:
            raise TransitionViolation(f"delivery is already terminal: {self.phase}")
        self.terminal_reason = reason
        self.phase = Phase.BLOCKED

    def declare_success(self) -> None:
        if self.phase is Phase.BLOCKED:
            raise TransitionViolation(
                f"a {self.terminal_reason} stop is blocked, never success"
            )
        if self.phase is not Phase.OUTCOME or not self.outcomes.empty:
            raise TransitionViolation(
                "success requires completed outcomes after a cumulative clean chain"
            )
        self.phase = Phase.SUCCESS
