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
from typing import cast


class ContractViolation(ValueError):
    """The supplied Markdown-derived facts do not form a legal delivery chain."""


class EvidenceViolation(ContractViolation):
    """Evidence is absent, stale, ambiguous, or linked to the wrong artifact."""


class ScopeViolation(ContractViolation):
    """A selective pass or newly entered finding exceeds the declared target."""


class SeverityFloor(StrEnum):
    """The immutable full-cycle planning floor, distinct from one row's class."""

    CRITICAL = "critical"
    MEDIUM = "medium"
    LOW = "low"


class Phase(StrEnum):
    IMPLEMENT = "implement"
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


LIFECYCLE_ID = re.compile(r"(?:CR|LCR|PROD|PR|UX|CONV|LEG|VAULT|IV|OP|EFF|IMPL)-\d+")
SHA256_HEX = re.compile(r"^[0-9a-f]{64}$")
# A standalone Goal has no review-cycle artifact to use as a parent.  Keep the
# same exact sentinel used by the Goal-package resolver instead of inventing a
# synthetic Markdown path merely to satisfy terminal-ledger naming.
STANDALONE_PARENT_CYCLE = "none — standalone goal"


def _exact_markdown_path(value: str, *, kind: str) -> str:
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
    outcomes: Mapping[str, str],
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
        or outcomes.get(row.card) == "verified"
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
class PhasePointers:
    entry_projection: str | None
    root_sources: tuple[str, ...]
    work_source: str
    closure_guide: str
    current_guide: str
    target_open_refs: frozenset[str]
    global_open_set: frozenset[str]
    severity_floor: SeverityFloor
    round_bound: int

    def __post_init__(self) -> None:
        if self.entry_projection is not None:
            _exact_markdown_path(self.entry_projection, kind="entry projection")
        if not self.root_sources:
            raise EvidenceViolation("root_sources must contain at least one report")
        if len(set(self.root_sources)) != len(self.root_sources):
            raise EvidenceViolation("root_sources must be ordered and duplicate-free")
        for source in self.root_sources:
            _exact_markdown_path(source, kind="root source")
        if self.entry_projection in self.root_sources:
            raise EvidenceViolation("a combined entry projection is not a root source")
        _exact_markdown_path(self.work_source, kind="work source")
        _exact_markdown_path(self.closure_guide, kind="closure guide")
        _exact_markdown_path(self.current_guide, kind="current guide")
        if type(self.round_bound) is not int or self.round_bound < 1:
            raise EvidenceViolation("delivery round bound must be a positive int")
        for ref in self.target_open_refs | self.global_open_set:
            _exact_ref(ref)
        if not self.target_open_refs <= self.global_open_set:
            raise ScopeViolation("target subset must be contained in global O(n)")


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


GLOBAL_STALL_WINDOW = 2


def _require_disjoint_source_and_guide_paths(pointers: PhasePointers) -> None:
    """Allow same-role pointer aliases, never an artifact's source→guide swap."""

    source_paths = {*pointers.root_sources, pointers.work_source}
    if pointers.entry_projection is not None:
        source_paths.add(pointers.entry_projection)
    collisions = source_paths & {pointers.closure_guide, pointers.current_guide}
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
    if exact_terminal_context.severity_floor != pointers.severity_floor:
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
    pointers: PhasePointers,
    terminal_context: TerminalPackageContext,
    target_cards: frozenset[str],
    target_findings: frozenset[str],
    ledger_path: str,
    ledger_commit: str,
    ledger_sha256: str,
    spent_rounds: int,
) -> None:
    """Bind carried rounds to the fresh package and its current scope."""
    cards = _normalise_ref_set(
        target_cards,
        boundary="continuation resume scope",
        label="resume cards",
        prefix="IMPL-",
        nonempty=True,
    )
    if {card.rpartition("#")[0] for card in cards} != {pointers.current_guide}:
        raise ScopeViolation(
            "continuation resume cards must belong to the exact resume guide"
        )
    findings = _normalise_ref_set(
        target_findings,
        boundary="continuation resume scope",
        label="target findings",
        nonempty=True,
    )
    if {finding.rpartition("#")[0] for finding in findings} - set(
        pointers.root_sources
    ):
        raise ScopeViolation(
            "continuation target findings must belong to the exact resume roots"
        )
    _exact_markdown_path(ledger_path, kind="committed continuous ledger")
    if re.fullmatch(r"[0-9a-f]{40}", ledger_commit) is None:
        raise EvidenceViolation(
            "committed ledger cost commit must be canonical lowercase 40-hex"
        )
    _exact_sha256(ledger_sha256, label="committed ledger cost digest")
    if type(spent_rounds) is not int or spent_rounds < 1:
        raise EvidenceViolation(
            "committed ledger spent rounds must be a positive integer"
        )
    if spent_rounds > pointers.round_bound:
        raise EvidenceViolation(
            "committed ledger spent rounds exceed the active round bound"
        )
    if (
        terminal_context.severity_floor != pointers.severity_floor
        or terminal_context.entry_guide != pointers.current_guide
    ):
        raise EvidenceViolation(
            "committed ledger terminal context must equal the current package and guide"
        )
    if pointers.closure_guide != terminal_context.first_guide:
        raise EvidenceViolation(
            "committed ledger bootstrap closure guide must equal the package first guide"
        )
    if pointers.target_open_refs != findings:
        raise ScopeViolation(
            "committed ledger bootstrap target refs must equal the current target findings"
        )


def _render_bound_stop(pointers: PhasePointers, target_findings: frozenset[str]) -> str:
    bound = pointers.round_bound
    roots = ", ".join(pointers.root_sources)
    targets = ", ".join(sorted(target_findings)) or "none"
    open_refs = ", ".join(sorted(pointers.target_open_refs))
    global_open = ", ".join(sorted(pointers.global_open_set))
    # Keep the replay reply readable by consumers of the original bootstrap.
    return "\n".join(
        (
            "state: BLOCKED",
            f"stop_reason: {StopReason.BOUND}",
            f"phase_at_stop: {Phase.IMPLEMENT}",
            f"triggering_evidence: {_bound_trigger(bound, bound + 1)}",
            "failed_global_checks: none",
            f"cycle_target_refs: {targets}",
            f"unresolved_target_refs: {open_refs or 'none'}",
            f"next_action: {_BOUND_ACTION}",
            f"entry_projection: {pointers.entry_projection or 'none'}",
            f"root_sources: [{roots}]",
            f"work_source: {pointers.work_source}",
            "effect_source: none",
            f"outcome_pending: [{roots}]",
            "effect_queue: []",
            "current_effect_source: none",
            f"closure_guide: {pointers.closure_guide}",
            f"current_guide: {pointers.current_guide}",
            "pending_implementation_attempt: none",
            "latest_impl_report: none",
            "verification_chain_head: none",
            "repair_cards: []",
            "invocation_interface_cards: []",
            f"target_open_refs: [{open_refs}]",
            f"O(n): [{global_open}]",
            "left(n): []",
            "entered(n): []",
            f"target_subset: [{open_refs}]",
            "entering_ref_accounting: []",
            f"severity_floor: {pointers.severity_floor}",
            f"delivery_round: {bound}/{bound}",
        )
    )


def admit_package_attempt(
    *,
    pointers: PhasePointers,
    terminal_context: TerminalPackageContext,
    target_cards: frozenset[str],
    target_findings: frozenset[str],
    attempted_cards: frozenset[str],
    spent_rounds: int = 0,
) -> dict[str, str | int | list[str]] | str:
    """Return the first admission or the rendered round-bound stop."""
    target_cards, target_findings = _initial_package_scope(
        pointers, terminal_context, target_cards, target_findings
    )
    if spent_rounds == pointers.round_bound:
        return _render_bound_stop(pointers, target_findings)
    attempted_cards = _normalise_ref_set(
        attempted_cards,
        boundary="begin_implementation_attempt",
        label="attempted cards",
        prefix="IMPL-",
        nonempty=True,
    )
    _require_attempt_selection(attempted_cards, target_cards)
    return {
        "guide": pointers.current_guide,
        "delivery_round": spent_rounds + 1,
        "round_bound": pointers.round_bound,
        "attempted_cards": sorted(attempted_cards),
    }
