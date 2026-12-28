#!/usr/bin/env python3
"""Package bootstrap, observation targets and measurement evidence checks.

Markdown and Git supply the facts. These checks write no files.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace
from enum import StrEnum
from pathlib import PurePosixPath
import re
import unicodedata
from typing import cast


class ContractViolation(ValueError):
    """The supplied Markdown-derived facts do not form a legal delivery chain."""


class EvidenceViolation(ContractViolation):
    """Evidence is absent, stale, ambiguous, or linked to the wrong artifact."""


class ScopeViolation(ContractViolation):
    """A selective pass or newly entered finding exceeds the declared target."""


class CardOutcome(StrEnum):
    VERIFIED = "verified"
    PARTIAL = "partial"
    FAILED = "failed"
    NOT_CHECKED = "not checked"
    BLOCKED = "blocked"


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


#: The closed vocabulary of an iteration-ledger row's `Terminator` cell: `none` for a
#: running row, then the one terminal phase and every stop reason, never a spelling
#: of its own.
LEDGER_TERMINATORS = (
    "none",
    Phase.SUCCESS.value,
    *(reason.value for reason in StopReason),
)


class HandoverRoute(StrEnum):
    """The lawful route a BLOCKED handover names as data beside its `next_action`.

    The caller renders it as its own exact command (`tools/refusal_route.py`).
    """

    BUDGET_AMENDMENT = "budget amendment"
    GLOBAL_GATE_RESUMPTION = "global-gate resumption"


LIFECYCLE_ID = re.compile(r"(?:CR|LCR|PROD|PR|UX|CONV|LEG|VAULT|IV|OP|EFF|IMPL)-\d+")
SHA256_HEX = re.compile(r"^[0-9a-f]{64}$")
DEFAULT_ROUND_BOUND = 5
# A standalone Goal has no review-cycle artifact to use as a parent.  Keep the
# same exact sentinel used by the Goal-package resolver instead of inventing a
# synthetic Markdown path merely to satisfy terminal-ledger naming.
STANDALONE_PARENT_CYCLE = "none — standalone goal"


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


def _exact_parent_cycle(value: str, *, kind: str) -> None:
    """Admit one exact parent-cycle Markdown path or the standalone sentinel.

    A standalone Goal package has no parent artifact to name, so every reader
    of ``parent_cycle`` shares this single predicate rather than keeping a
    private copy that can drift out of agreement with its siblings.  It is the
    exact Markdown-path rule with the one exact sentinel exempted, and it
    stores nothing.
    """

    if value == STANDALONE_PARENT_CYCLE:
        return
    _exact_markdown_path(value, kind=kind)


def _exact_ref(value: str, *, prefix: str | None = None) -> str:
    if type(value) is not str:
        raise EvidenceViolation("Markdown identity must be an exact string")
    path, separator, identity = value.rpartition("#")
    if not separator or LIFECYCLE_ID.fullmatch(identity) is None:
        raise EvidenceViolation(f"{value!r} is not one exact Markdown identity")
    _exact_markdown_path(path, kind=f"identity path of {value!r}")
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


def _exact_sha256(value: object, *, label: str) -> str:
    if type(value) is not str or SHA256_HEX.fullmatch(value) is None:
        raise EvidenceViolation(f"{label} must be one exact lowercase SHA-256 digest")
    return value


@dataclass(frozen=True)
class TerminalPackageContext:
    """Immutable Goal-package facts checked at bootstrap."""

    goal_doc: str
    goal_sha256: str
    first_guide: str
    parent_cycle: str
    entry_guide: str
    severity_floor: SeverityFloor
    start_profile: str
    business_criterion_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        _exact_markdown_path(self.goal_doc, kind="terminal package Goal doc")
        _exact_sha256(self.goal_sha256, label="terminal package Goal digest")
        _exact_markdown_path(self.first_guide, kind="terminal package first guide")
        _exact_parent_cycle(
            self.parent_cycle,
            kind="terminal package parent cycle",
        )
        _exact_markdown_path(self.entry_guide, kind="terminal package entry guide")
        expected_goal = PurePosixPath(self.first_guide).with_name(
            f"{PurePosixPath(self.first_guide).stem}-goal.md"
        )
        if self.goal_doc != expected_goal.as_posix():
            raise EvidenceViolation(
                "terminal package Goal doc must be derived from the exact first guide"
            )
        if type(self.severity_floor) is not SeverityFloor:
            raise EvidenceViolation(
                "terminal package severity floor must be an exact SeverityFloor"
            )
        if type(self.start_profile) is not str or self.start_profile not in {
            "default",
            "promoted",
        }:
            raise EvidenceViolation(
                "terminal package start profile must be default or promoted"
            )
        if type(self.business_criterion_ids) is not tuple:
            raise EvidenceViolation(
                "terminal package BC inventory must be an exact tuple"
            )
        if any(
            type(identifier) is not str for identifier in self.business_criterion_ids
        ):
            raise EvidenceViolation(
                "terminal package BC inventory must contain exact string identities"
            )
        canonical_ids = tuple(
            f"BC-{number}" for number in range(1, len(self.business_criterion_ids) + 1)
        )
        if not canonical_ids or self.business_criterion_ids != canonical_ids:
            raise EvidenceViolation(
                "terminal package BC inventory must be complete canonical BC-1..BC-n"
            )


def _normalise_terminal_package_context(value: object) -> TerminalPackageContext:
    """Privately copy package facts before a machine treats them as truth."""

    if type(value) is not TerminalPackageContext:
        raise EvidenceViolation(
            "phase-machine construction requires exact TerminalPackageContext"
        )
    if type(value.business_criterion_ids) is not tuple:
        raise EvidenceViolation(
            "terminal package BC inventory must remain an exact tuple"
        )
    return TerminalPackageContext(
        goal_doc=value.goal_doc,
        goal_sha256=value.goal_sha256,
        first_guide=value.first_guide,
        parent_cycle=value.parent_cycle,
        entry_guide=value.entry_guide,
        severity_floor=value.severity_floor,
        start_profile=value.start_profile,
        business_criterion_ids=tuple(value.business_criterion_ids),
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


REPAIR_MEASUREMENT_PRESERVATION = (
    "source requirement; at_target; all other acceptance conjuncts"
)


@dataclass(frozen=True)
class RepairMeasurementCorrection:
    """One committed supplement read against an admitted independent probe IV.

    The artifact reader supplies the IV's exact location and recommendation; this
    oracle checks its current-head/card/target binding before spending a round.
    It grants permission to implement a reader repair, never a verified outcome.
    """

    supplement: str
    source: str
    card: str
    adjudication: str
    reader_scope: str
    adopted_reading: str
    preserved_acceptance: str = REPAIR_MEASUREMENT_PRESERVATION
    dependency_card: str | None = None
    dependency_source: str | None = None
    dependency_evidence: str | None = None
    finding_identity: str | None = None
    verification_head: str | None = None
    historical_closure: str | None = None
    execution_owner: str | None = None
    goal_doc: str | None = None
    goal_sha256: str | None = None

    def __post_init__(self) -> None:
        _exact_markdown_path(self.supplement, kind="measurement repair supplement")
        _exact_ref(self.source)
        _exact_ref(self.card, prefix="IMPL-")
        _exact_ref(self.adjudication, prefix="IV-")
        if self.finding_identity is not None:
            _exact_ref(self.finding_identity, prefix="IV-")
        if self.verification_head is not None:
            _exact_markdown_path(
                self.verification_head, kind="measurement repair verification head"
            )
        for label, value in (
            ("reader scope", self.reader_scope),
            ("adopted reading", self.adopted_reading),
        ):
            if type(value) is not str or not value.strip():
                raise EvidenceViolation(f"measurement repair requires exact {label}")
        if self.preserved_acceptance != REPAIR_MEASUREMENT_PRESERVATION:
            raise ScopeViolation("measurement repair cannot weaken product acceptance")
        historical = (
            self.historical_closure,
            self.execution_owner,
            self.goal_doc,
            self.goal_sha256,
        )
        if any(value is not None for value in historical):
            if not all(type(value) is str and value.strip() for value in historical):
                raise EvidenceViolation(
                    "historical reader needs closure, owner and unchanged Goal"
                )
            assert self.historical_closure is not None and self.goal_doc is not None
            _exact_markdown_path(
                self.historical_closure, kind="historical reader closure"
            )
            _exact_markdown_path(self.goal_doc, kind="historical reader Goal")
            if not re.fullmatch(r"[0-9a-f]{64}", self.goal_sha256 or ""):
                raise EvidenceViolation("historical reader needs exact Goal digest")
            if self.dependency_card is not None:
                raise ScopeViolation(
                    "historical reader has an execution owner, not an invented dependency card"
                )
        dependency = (
            self.dependency_card,
            self.dependency_source,
            self.dependency_evidence,
        )
        if any(value is not None for value in dependency):
            if not all(type(value) is str and value.strip() for value in dependency):
                raise EvidenceViolation(
                    "reader dependency needs card, source and independent evidence"
                )
            assert (
                self.dependency_card is not None and self.dependency_source is not None
            )
            _exact_ref(self.dependency_card, prefix="IMPL-")
            _exact_ref(self.dependency_source)
            if self.dependency_card == self.card:
                raise ScopeViolation("reader dependency must name another card")


def _normalise_measurement_corrections(
    values: object,
) -> tuple[RepairMeasurementCorrection, ...]:
    if type(values) is not tuple or any(
        type(value) is not RepairMeasurementCorrection for value in values
    ):
        raise EvidenceViolation("measurement corrections require exact typed tuple")
    rows = tuple(replace(value) for value in values)
    if len({(row.card, row.source) for row in rows}) != len(rows):
        raise EvidenceViolation("competing measurement repairs for one card/source")
    return rows


def measurement_check_violation(
    corrections: tuple[RepairMeasurementCorrection, ...],
    outcomes: Mapping[str, CardOutcome | str],
    checked: frozenset[str],
    dependencies_checked: frozenset[str],
) -> str | None:
    """Share resume and verification draft preflight's measurement-check rule.

    Every dependency and historical correction is owed, as is an own-reader
    correction when its card is verified. Each table must contain every owed
    ref and no ref outside its admitted correction set.
    """
    admitted = frozenset(row.adjudication for row in corrections)
    owed = frozenset(
        row.adjudication
        for row in corrections
        if row.dependency_card is not None
        or row.historical_closure is not None
        or outcomes.get(row.card) == CardOutcome.VERIFIED
    )
    if not owed <= checked <= admitted:
        return (
            "independent verification must check measurement corrections in "
            "## Repair measurement verification; "
            f"owed={sorted(owed)}, admitted={sorted(admitted)}, "
            f"checked={sorted(checked)}"
        )
    dependency_admitted = frozenset(
        row.adjudication for row in corrections if row.dependency_card is not None
    )
    if not dependency_admitted <= dependencies_checked <= dependency_admitted:
        return (
            "independent verification must check affected reader dependencies in "
            "## Reader dependency verification; "
            f"owed={sorted(dependency_admitted)}, "
            f"admitted={sorted(dependency_admitted)}, "
            f"checked={sorted(dependencies_checked)}"
        )
    return None


@dataclass(frozen=True)
class ImplementationAttemptAdmission:
    """A preflight accepted before `/start-impl` can launch agents."""

    guide: str
    delivery_round: int
    attempted_cards: frozenset[str]
    verification_feedback: str | None
    round_bound: int = DEFAULT_ROUND_BOUND
    measurement_corrections: tuple[RepairMeasurementCorrection, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "measurement_corrections",
            _normalise_measurement_corrections(self.measurement_corrections),
        )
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
    # Entering refs the observation attributed outside the cycle: carried in the
    # global sets and reported, never target work, so they owe no accounting row.
    outside_entered: frozenset[str] = frozenset()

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
            )
        if self.verification_chain_head is not None:
            _exact_markdown_path(
                self.verification_chain_head,
                kind="verification chain head",
                marker="-verify-report-",
            )
            # The module performs no I/O, so belonging is undecidable here.  The
            # spent delivery round is the derivable stand-in, because a seeded
            # verification_chain_head is only ever installed for current_guide by
            # a transition that already compared the two, and every such
            # transition advanced the round first.  Refusing a head at round zero
            # therefore refuses every head a construction did not earn.
            if self.delivery_round < 1:
                raise EvidenceViolation(
                    "a verification chain head requires at least one spent delivery round"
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
            | self.outside_entered
        ):
            _exact_ref(ref)
        if not self.outside_entered <= self.global_entered:
            raise ScopeViolation("outside-cycle refs must be globally entering refs")
        if self.outside_entered & self.target_subset:
            raise ScopeViolation("an outside-cycle ref cannot be in the target subset")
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
        if set(accounting_refs) != set(self.global_entered - self.outside_entered):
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
        lines = [f"{label}: {shown(value)}" for label, value in rows]
        if self.outside_entered:
            lines.append(f"outside_entered: {shown(self.outside_entered)}")
        return "\n".join(lines)


@dataclass(frozen=True)
class ContinuationPackageIdentity:
    """The immutable Goal-package tuple copied by a frozen predecessor attempt.

    A divergent history can be adopted only for the cycle that created it.  The
    tuple contains the exact Goal/package paths, immutable Goal digest and BC
    inventory, and the planning values that the Goal-loop contract keeps
    stable; it is not a second lifecycle store.
    """

    goal_doc: str
    goal_sha256: str
    first_guide: str
    parent_cycle: str
    severity_floor: SeverityFloor
    start_profile: str
    business_criterion_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        _exact_markdown_path(self.goal_doc, kind="continuation Goal doc")
        _exact_sha256(self.goal_sha256, label="continuation Goal digest")
        _exact_markdown_path(self.first_guide, kind="continuation first guide")
        _exact_parent_cycle(self.parent_cycle, kind="continuation parent cycle")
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
        if type(self.business_criterion_ids) is not tuple or any(
            type(identifier) is not str for identifier in self.business_criterion_ids
        ):
            raise EvidenceViolation(
                "continuation package BC inventory must be an exact string tuple"
            )
        canonical_ids = tuple(
            f"BC-{number}" for number in range(1, len(self.business_criterion_ids) + 1)
        )
        if not canonical_ids or self.business_criterion_ids != canonical_ids:
            raise EvidenceViolation(
                "continuation package BC inventory must be complete canonical BC-1..BC-n"
            )


def _normalise_continuation_package_identity(
    value: object, *, boundary: str
) -> ContinuationPackageIdentity:
    """Rebuild one package tuple before evidence adopts it as provenance."""

    if type(value) is not ContinuationPackageIdentity:
        raise EvidenceViolation(
            f"{boundary} requires exact ContinuationPackageIdentity"
        )
    if type(value.business_criterion_ids) is not tuple:
        raise EvidenceViolation(
            f"{boundary} continuation BC inventory must remain an exact tuple"
        )
    return ContinuationPackageIdentity(
        goal_doc=value.goal_doc,
        goal_sha256=value.goal_sha256,
        first_guide=value.first_guide,
        parent_cycle=value.parent_cycle,
        severity_floor=value.severity_floor,
        start_profile=value.start_profile,
        business_criterion_ids=tuple(value.business_criterion_ids),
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
class CommittedLedgerCostEvidence:
    """One committed ledger blob adopted only as a spent-attempt count.

    The ledger cannot supply a verification verdict, predecessor, current guide,
    package identity, or round bound. Those stay in the separately derived resume
    scope; this value binds only the immutable blob that carried the count.
    """

    resume_scope: ContinuationResumeScope
    ledger_path: str
    ledger_commit: str
    ledger_sha256: str
    spent_rounds: int

    def __post_init__(self) -> None:
        scope = _normalise_continuation_resume_scope(
            self.resume_scope,
            boundary="committed ledger cost resume scope",
        )
        _exact_markdown_path(self.ledger_path, kind="committed continuous ledger")
        if re.fullmatch(r"[0-9a-f]{40}", self.ledger_commit) is None:
            raise EvidenceViolation(
                "committed ledger cost commit must be canonical lowercase 40-hex"
            )
        _exact_sha256(self.ledger_sha256, label="committed ledger cost digest")
        if type(self.spent_rounds) is not int or self.spent_rounds < 1:
            raise EvidenceViolation(
                "committed ledger spent rounds must be a positive integer"
            )
        if self.spent_rounds > scope.active_round_bound:
            raise EvidenceViolation(
                "committed ledger spent rounds exceed the active round bound"
            )
        object.__setattr__(self, "resume_scope", scope)


def _normalise_committed_ledger_cost_evidence(
    value: object, *, boundary: str
) -> CommittedLedgerCostEvidence:
    if type(value) is not CommittedLedgerCostEvidence:
        raise EvidenceViolation(
            f"{boundary} requires exact CommittedLedgerCostEvidence"
        )
    return CommittedLedgerCostEvidence(
        resume_scope=value.resume_scope,
        ledger_path=value.ledger_path,
        ledger_commit=value.ledger_commit,
        ledger_sha256=value.ledger_sha256,
        spent_rounds=value.spent_rounds,
    )


def validate_observation_targets(
    *,
    open_set: frozenset[str],
    target_subset: frozenset[str],
    prior_targets: frozenset[str],
) -> None:
    """Keep the initial guide's still-open targets in the first observation."""
    if not target_subset <= open_set:
        raise ScopeViolation("target subset must be a subset of O(n)")
    required = open_set & prior_targets
    if not required <= target_subset:
        raise ScopeViolation(
            "ledger target subset must retain every still-open target ref; "
            f"required {sorted(required)}"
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
    outside_entered = pointers.outside_entered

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
            measurement_corrections=pending_attempt.measurement_corrections,
        )
    exact_latest_implementation_report = optional_path(
        latest_implementation_report,
        label="latest implementation report",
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
        outside_entered=exact_refs(outside_entered, label="outside entered"),
    )


@dataclass(frozen=True)
class BlockedHandover:
    stop_reason: StopReason
    phase_at_stop: Phase
    snapshot: PhasePointers
    triggering_evidence: str
    failed_global_checks: tuple[str, ...]
    cycle_target_refs: frozenset[str]
    unresolved_target_refs: frozenset[str]
    next_action: str
    # A field, never a rendered line: `render()` and every frozen form keep their bytes.
    route: HandoverRoute | None = None

    def __post_init__(self) -> None:
        if not self.triggering_evidence.strip():
            raise EvidenceViolation("blocked handover needs triggering evidence")
        if not self.next_action.strip():
            raise EvidenceViolation("blocked handover needs one concrete next action")
        if type(self.cycle_target_refs) is not frozenset:
            raise EvidenceViolation(
                "blocked handover cycle target proof must be an exact frozenset"
            )
        if not self.unresolved_target_refs <= self.cycle_target_refs:
            raise ScopeViolation(
                "blocked handover unresolved targets must belong to its cycle lineage"
            )

    def render(self) -> str:
        failed = ", ".join(self.failed_global_checks) or "none"
        cycle_targets = ", ".join(sorted(self.cycle_target_refs)) or "none"
        unresolved = ", ".join(sorted(self.unresolved_target_refs)) or "none"
        return "\n".join(
            (
                "state: BLOCKED",
                f"stop_reason: {self.stop_reason}",
                f"phase_at_stop: {self.phase_at_stop}",
                f"triggering_evidence: {self.triggering_evidence}",
                f"failed_global_checks: {failed}",
                f"cycle_target_refs: {cycle_targets}",
                f"unresolved_target_refs: {unresolved}",
                f"next_action: {self.next_action}",
                self.snapshot.render(),
            )
        )


GLOBAL_STALL_WINDOW = 2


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


def _initial_package_scope(
    pointers: PhasePointers,
    exact_terminal_context: TerminalPackageContext,
    target_cards: frozenset[str],
    target_findings: frozenset[str],
) -> tuple[frozenset[str], frozenset[str]]:
    """Validate the scope of a package before its first executable attempt."""
    _require_disjoint_source_and_guide_paths(pointers)
    if exact_terminal_context.first_guide != pointers.closure_guide:
        raise EvidenceViolation(
            "terminal package first guide must equal the machine closure guide"
        )
    if exact_terminal_context.entry_guide != pointers.current_guide:
        raise EvidenceViolation(
            "terminal package entry guide must equal the machine entry guide"
        )
    if (
        pointers.severity_floor is not None
        and exact_terminal_context.severity_floor != pointers.severity_floor
    ):
        raise EvidenceViolation(
            "terminal package severity floor must equal the machine severity floor"
        )
    target_cards = _normalise_ref_set(
        target_cards,
        boundary="package admission",
        label="target cards",
        prefix="IMPL-",
        nonempty=True,
    )
    target_findings = _normalise_ref_set(
        target_findings,
        boundary="package admission",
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
        raise EvidenceViolation("a new delivery chain cannot start inside an effect")
    if pointers.delivery_round != 0:
        raise EvidenceViolation(
            "a new delivery chain must enter its first guide from delivery_round zero"
        )
    return target_cards, target_findings


def _require_attempt_selection(
    exact_attempted_cards: frozenset[str], expected: frozenset[str]
) -> None:
    if exact_attempted_cards != expected:
        raise ScopeViolation(
            "implementation attempt must equal the repair selection; "
            f"expected {sorted(expected)}, got {sorted(exact_attempted_cards)}"
        )


_BOUND_ACTION = (
    "operator must approve a budget amendment (references/package-intake.md) "
    "or open a new bounded run before the next implementation attempt"
)


def _bound_trigger(bound: int, next_round: int) -> str:
    return (
        f"delivery round bound reached: {bound} completed implementation → "
        "fresh-verification attempts; the next /start-impl attempt "
        f"would start delivery round {next_round} before agents or an "
        "implementation report are created"
    )


def validate_committed_ledger_bootstrap(
    *,
    bootstrap_pointers: PhasePointers,
    resume_scope: ContinuationResumeScope,
    evidence: CommittedLedgerCostEvidence,
    terminal_context: TerminalPackageContext,
) -> None:
    """Bind carried rounds to the fresh package and its current scope."""
    pointers = _normalise_phase_pointers(
        bootstrap_pointers,
        boundary="committed ledger cost bootstrap",
    )
    exact_scope = _normalise_continuation_resume_scope(
        resume_scope,
        boundary="committed ledger cost caller-derived scope",
    )
    cost = _normalise_committed_ledger_cost_evidence(
        evidence,
        boundary="committed ledger cost rehydration",
    )
    exact_terminal_context = _normalise_terminal_package_context(terminal_context)
    if cost.resume_scope != exact_scope:
        raise EvidenceViolation(
            "committed ledger cost scope must equal the caller-derived resume scope"
        )
    package = exact_scope.package_identity
    if (
        exact_terminal_context.goal_doc != package.goal_doc
        or exact_terminal_context.goal_sha256 != package.goal_sha256
        or exact_terminal_context.first_guide != package.first_guide
        or exact_terminal_context.parent_cycle != package.parent_cycle
        or exact_terminal_context.severity_floor != package.severity_floor
        or exact_terminal_context.start_profile != package.start_profile
        or exact_terminal_context.entry_guide != exact_scope.resume_guide
        or exact_terminal_context.business_criterion_ids
        != package.business_criterion_ids
    ):
        raise EvidenceViolation(
            "committed ledger terminal context must equal the current package and guide"
        )
    if pointers.delivery_round != 0:
        raise EvidenceViolation(
            "committed ledger cost rehydration requires a clean round-zero bootstrap"
        )
    if (
        pointers.pending_implementation_attempt is not None
        or pointers.latest_implementation_report is not None
        or pointers.verification_chain_head is not None
        or pointers.repair_cards
    ):
        raise EvidenceViolation(
            "committed ledger cost bootstrap cannot import an implementation or verification verdict"
        )
    if (
        pointers.effect_source is not None
        or pointers.current_effect_source is not None
        or pointers.effect_queue
    ):
        raise EvidenceViolation(
            "committed ledger cost bootstrap cannot import an effect branch"
        )
    if pointers.outcome_pending != pointers.root_sources:
        raise EvidenceViolation(
            "committed ledger cost bootstrap must keep every current root outcome pending"
        )
    if (
        pointers.global_left
        or pointers.global_entered
        or pointers.entering_ref_accounting
        or pointers.outside_entered
    ):
        raise EvidenceViolation(
            "committed ledger cost rehydration requires a fresh O(0)"
        )
    if pointers.current_guide != exact_scope.resume_guide:
        raise EvidenceViolation(
            "committed ledger bootstrap guide must equal the current resume guide"
        )
    if pointers.root_sources != exact_scope.resume_roots:
        raise EvidenceViolation(
            "committed ledger bootstrap roots must equal the current resume roots"
        )
    if pointers.closure_guide != package.first_guide:
        raise EvidenceViolation(
            "committed ledger bootstrap closure guide must equal the package first guide"
        )
    if pointers.round_bound != exact_scope.active_round_bound:
        raise EvidenceViolation(
            "committed ledger bootstrap bound must equal the current active bound"
        )
    if pointers.severity_floor != package.severity_floor:
        raise EvidenceViolation(
            "committed ledger bootstrap severity floor must equal the current package"
        )
    if (
        pointers.target_open_refs != exact_scope.target_findings
        or pointers.target_subset != exact_scope.target_findings
    ):
        raise ScopeViolation(
            "committed ledger bootstrap target refs must equal the current target findings"
        )
    if not exact_scope.target_findings <= pointers.global_open_set:
        raise ScopeViolation(
            "committed ledger fresh O(0) must contain every current target finding"
        )


def admit_package_attempt(
    *,
    pointers: PhasePointers,
    terminal_context: TerminalPackageContext,
    target_cards: frozenset[str],
    target_findings: frozenset[str],
    attempted_cards: frozenset[str],
    spent_rounds: int = 0,
) -> ImplementationAttemptAdmission | BlockedHandover:
    """Read the first admission from the approved scope and the proven cost."""
    pointers = _normalise_phase_pointers(pointers, boundary="package admission")
    target_cards, target_findings = _initial_package_scope(
        pointers, terminal_context, target_cards, target_findings
    )
    if spent_rounds == pointers.round_bound:
        return BlockedHandover(
            stop_reason=StopReason.BOUND,
            phase_at_stop=Phase.IMPLEMENT,
            snapshot=replace(pointers, delivery_round=spent_rounds),
            triggering_evidence=_bound_trigger(pointers.round_bound, spent_rounds + 1),
            failed_global_checks=(),
            cycle_target_refs=target_findings,
            unresolved_target_refs=pointers.target_open_refs,
            next_action=_BOUND_ACTION,
            route=HandoverRoute.BUDGET_AMENDMENT,
        )
    attempted_cards = _normalise_ref_set(
        attempted_cards,
        boundary="begin_implementation_attempt",
        label="attempted cards",
        prefix="IMPL-",
        nonempty=True,
    )
    _require_attempt_selection(attempted_cards, target_cards)
    return ImplementationAttemptAdmission(
        guide=pointers.current_guide,
        delivery_round=spent_rounds + 1,
        attempted_cards=attempted_cards,
        verification_feedback=None,
        round_bound=pointers.round_bound,
    )
