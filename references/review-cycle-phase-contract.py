#!/usr/bin/env python3
"""Ephemeral, executable contract for one Review Cycle delivery chain.

Markdown and Git remain authoritative.  This module accepts facts already read
from those artifacts and validates their ordering in memory; it deliberately
has no serializer and writes no files.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
import copy
from dataclasses import dataclass, field, replace
from enum import StrEnum
import hashlib
import json
import math
from pathlib import PurePosixPath
import re
import unicodedata
from types import MappingProxyType
from typing import Any, TypeVar, cast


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


class HandoverRoute(StrEnum):
    """The lawful route a BLOCKED handover names as data beside its `next_action`.

    The caller renders it as its own exact command (`tools/refusal_route.py`).
    """

    BUDGET_AMENDMENT = "budget amendment"
    GLOBAL_GATE_RESUMPTION = "global-gate resumption"


REPAIRABLE_OUTCOMES = frozenset(
    {CardOutcome.FAILED, CardOutcome.PARTIAL, CardOutcome.BLOCKED}
)
# A card a committed `discharged` row may close: it ran and stopped short.
DISCHARGEABLE_OUTCOMES = frozenset({CardOutcome.FAILED, CardOutcome.PARTIAL})
# The card each admitted decision word closes. `landed` and `rejected` close
# planned work only once every planning card ran and stopped short (abandoned
# planning, `blocked` included), so any dirty card; `discharged` closes residue.
CARD_CLOSURE_OUTCOMES = MappingProxyType(
    {
        "discharged": DISCHARGEABLE_OUTCOMES,
        "landed": REPAIRABLE_OUTCOMES,
        "rejected": REPAIRABLE_OUTCOMES,
    }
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
LIFECYCLE_ID = re.compile(r"(?:CR|LCR|PROD|PR|UX|CONV|LEG|VAULT|IV|OP|EFF|IMPL)-\d+")
CODE_REVIEW_REPORT = re.compile(r"^code-review-report-v(\d+)\.md$")
SHA256_HEX = re.compile(r"^[0-9a-f]{64}$")
GIT_COMMIT_HEX = re.compile(r"^[0-9a-f]{40}$")
BUSINESS_CRITERION_ID = re.compile(r"^BC-[1-9]\d*$")
MAPPING_PROXY_TYPE: type[object] = type(MappingProxyType({}))
DEFAULT_ROUND_BOUND = 5
TERMINAL_ATTESTATION_VERSION = "review-cycle-terminal-attestation/v1"
TERMINAL_GOAL_HANDOFF_VERSION = "review-cycle-terminal-goal-handoff/v1"
TERMINAL_ATTESTATION_CAPABILITY = "review-cycle-terminal-attestation"
TERMINAL_GLOBAL_GATE_NAMES = (
    "full regression",
    "quality gates",
    "holistic audit",
)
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
    holistic_ivs: frozenset[str] = frozenset(),
) -> Mapping[str, frozenset[str]]:
    if type(iv_cards) not in {dict, MAPPING_PROXY_TYPE}:
        raise EvidenceViolation(
            "verification target IV rows must be an exact dict or immutable mapping"
        )
    holistic = _normalise_ref_set(
        holistic_ivs, boundary="verification", label="holistic IVs", prefix="IV-"
    )
    if not holistic <= iv_cards.keys():
        raise EvidenceViolation("holistic IVs must be present in target IV rows")
    normalised: dict[str, frozenset[str]] = {}
    for finding, cards in iv_cards.items():
        _exact_ref(finding, prefix="IV-")
        exact_cards = frozenset(_exact_ref(card, prefix="IMPL-") for card in cards)
        if finding in holistic:
            if exact_cards:
                raise EvidenceViolation(f"holistic IV {finding} must not name cards")
        elif not exact_cards:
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


def _exact_sha256(value: object, *, label: str) -> str:
    if type(value) is not str or SHA256_HEX.fullmatch(value) is None:
        raise EvidenceViolation(f"{label} must be one exact lowercase SHA-256 digest")
    return value


def _canonical_artifact_ref(ref: str) -> str:
    """Match finding_guard identity without using a physical path as identity."""
    return (
        ref.replace("docs/plumbrule/", "docs/", 1)
        if ref.startswith(("docs/plumbrule/audits/", "docs/plumbrule/impl-guides/"))
        else ref
    )


def _open_set_digest(refs: frozenset[str]) -> str:
    """Digest one open set canonically, so iteration order never changes it.

    The mandatory phase printout carries ``O(n)`` as this digest plus the set's
    cardinality instead of a full literal enumeration, while the ledger keeps
    storing the whole set forward.  Sorting first is what makes the printed
    value reproducible from the reconstruction the oracle recomputes.
    """

    payload = "\n".join(sorted({_canonical_artifact_ref(ref) for ref in refs})).encode(
        "utf-8"
    )
    return hashlib.sha256(payload).hexdigest()


def _exact_terminal_label(value: object, *, label: str) -> str:
    if type(value) is not str or not value or value != value.strip():
        raise EvidenceViolation(f"{label} must be one exact non-empty string")
    return value


@dataclass(frozen=True)
class TerminalArtifactDigest:
    """One immutable Markdown artifact identity used by a terminal attestation."""

    path: str
    sha256: str

    def __post_init__(self) -> None:
        _exact_markdown_path(self.path, kind="terminal artifact")
        _exact_sha256(self.sha256, label=f"terminal artifact {self.path!r} digest")


@dataclass(frozen=True)
class TerminalCriterionResult:
    """One complete BC-n result bound to bytes in the terminal artifact set."""

    identifier: str
    passed: bool
    evidence_sha256: str

    def __post_init__(self) -> None:
        if (
            type(self.identifier) is not str
            or BUSINESS_CRITERION_ID.fullmatch(self.identifier) is None
        ):
            raise EvidenceViolation(
                "terminal business criterion must be one exact BC-n identity"
            )
        if type(self.passed) is not bool:
            raise EvidenceViolation(
                f"terminal business criterion {self.identifier} result must be an exact bool"
            )
        _exact_sha256(
            self.evidence_sha256,
            label=f"terminal business criterion {self.identifier} evidence digest",
        )


@dataclass(frozen=True)
class TerminalGateResult:
    """One canonical global-gate result bound to terminal artifact bytes."""

    name: str
    passed: bool
    evidence_sha256: str

    def __post_init__(self) -> None:
        if type(self.name) is not str or self.name not in TERMINAL_GLOBAL_GATE_NAMES:
            raise EvidenceViolation(
                "terminal global gate must use one canonical global-gate name"
            )
        if type(self.passed) is not bool:
            raise EvidenceViolation(
                f"terminal global gate {self.name!r} result must be an exact bool"
            )
        _exact_sha256(
            self.evidence_sha256,
            label=f"terminal global gate {self.name!r} evidence digest",
        )


@dataclass(frozen=True)
class ProtectedPhaseOwner:
    """Fresh final owner admitted to mint, never an economy evidence runner."""

    owner_id: str
    authority: str
    capability: str
    reasoning_tier: str
    start_profile: str
    admitted_head_commit: str
    goal_doc: str

    def __post_init__(self) -> None:
        _exact_terminal_label(self.owner_id, label="terminal phase owner")
        if type(self.authority) is not str or self.authority != "final":
            raise EvidenceViolation(
                "terminal phase owner requires exact final authority"
            )
        if (
            type(self.capability) is not str
            or self.capability != TERMINAL_ATTESTATION_CAPABILITY
        ):
            raise EvidenceViolation(
                "terminal phase owner lacks the protected attestation capability"
            )
        if type(self.reasoning_tier) is not str or self.reasoning_tier not in {
            "standard",
            "high",
        }:
            raise EvidenceViolation(
                "terminal phase owner must use standard/promoted or a high tier"
            )
        if type(self.start_profile) is not str or self.start_profile not in {
            "default",
            "promoted",
        }:
            raise EvidenceViolation(
                "terminal phase owner start profile must be default or promoted"
            )
        if self.reasoning_tier == "standard" and self.start_profile != "promoted":
            raise EvidenceViolation(
                "terminal phase owner at standard requires the promoted start profile"
            )
        if (
            type(self.admitted_head_commit) is not str
            or GIT_COMMIT_HEX.fullmatch(self.admitted_head_commit) is None
        ):
            raise EvidenceViolation(
                "terminal phase owner requires the protected admission's exact HEAD commit"
            )
        _exact_markdown_path(self.goal_doc, kind="terminal phase-owner Goal doc")
        if not self.goal_doc.endswith("-goal.md"):
            raise EvidenceViolation(
                "terminal phase owner requires the active package Goal doc"
            )


def _normalise_protected_phase_owner(value: object) -> ProtectedPhaseOwner:
    """Rebuild an owner receipt before retaining or comparing it."""

    if type(value) is not ProtectedPhaseOwner:
        raise EvidenceViolation(
            "terminal owner admission requires exact owner evidence"
        )
    return ProtectedPhaseOwner(
        owner_id=value.owner_id,
        authority=value.authority,
        capability=value.capability,
        reasoning_tier=value.reasoning_tier,
        start_profile=value.start_profile,
        admitted_head_commit=value.admitted_head_commit,
        goal_doc=value.goal_doc,
    )


@dataclass(frozen=True)
class TerminalPackageContext:
    """Immutable Goal-package facts admitted when the phase machine is built."""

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


def _canonical_terminal_ledger_stem(
    package_context: TerminalPackageContext,
) -> str:
    """Return the immutable ledger stem for cycle and standalone packages."""

    if package_context.parent_cycle == STANDALONE_PARENT_CYCLE:
        return PurePosixPath(package_context.first_guide).stem
    return PurePosixPath(package_context.parent_cycle).stem


def validate_terminal_ledger_path(
    package_context: TerminalPackageContext, path: str
) -> None:
    """Apply the same package-owned ledger identity before dispatch and attestation."""
    ledger_path = PurePosixPath(path)
    parent_stem = _canonical_terminal_ledger_stem(package_context)
    if (
        ledger_path.parent.as_posix() != "docs/impl-guides"
        or re.fullmatch(
            rf"{re.escape(parent_stem)}-ledger-[0-9]{{8}}-[0-9]{{4}}\.md",
            ledger_path.name,
        )
        is None
    ):
        raise EvidenceViolation(
            "terminal ledger must use the exact canonical parent-cycle ledger path"
        )


@dataclass(frozen=True)
class TerminalAttestationEvidence:
    """Complete frozen v1 evidence accepted only by the terminal phase machine.

    ``target_refs`` is the cycle-wide union of every admitted OP/IV/EFF/CR
    target, while ``target_open_refs`` is the exact terminal snapshot. The two
    sets therefore preserve total/open/closed counts after guide-local replans.
    """

    owner: ProtectedPhaseOwner
    package_context: TerminalPackageContext
    head_commit: str
    business_criteria_source: TerminalArtifactDigest
    ledger: TerminalArtifactDigest
    reports: tuple[TerminalArtifactDigest, ...]
    business_criterion_ids: frozenset[str]
    business_criteria: tuple[TerminalCriterionResult, ...]
    global_gates: tuple[TerminalGateResult, ...]
    target_refs: frozenset[str]
    target_open_refs: frozenset[str]

    def __post_init__(self) -> None:
        if type(self.owner) is not ProtectedPhaseOwner:
            raise EvidenceViolation(
                "terminal attestation requires exact protected phase-owner evidence"
            )
        if type(self.package_context) is not TerminalPackageContext:
            raise EvidenceViolation(
                "terminal attestation requires exact terminal package context"
            )
        if (
            type(self.head_commit) is not str
            or GIT_COMMIT_HEX.fullmatch(self.head_commit) is None
        ):
            raise EvidenceViolation(
                "terminal attestation requires one exact lowercase 40-hex HEAD commit"
            )
        if type(self.business_criteria_source) is not TerminalArtifactDigest:
            raise EvidenceViolation(
                "terminal attestation requires one exact Goal-doc digest"
            )
        if not self.business_criteria_source.path.endswith("-goal.md"):
            raise EvidenceViolation(
                "terminal business-criterion source must be an exact Goal doc"
            )
        if self.head_commit != self.owner.admitted_head_commit:
            raise EvidenceViolation(
                "terminal HEAD commit must equal the protected admission HEAD"
            )
        if (
            self.business_criteria_source.path != self.owner.goal_doc
            or self.business_criteria_source.path != self.package_context.goal_doc
            or self.business_criteria_source.sha256 != self.package_context.goal_sha256
        ):
            raise EvidenceViolation(
                "terminal BC source must equal the active package Goal path and digest"
            )
        if self.owner.start_profile != self.package_context.start_profile:
            raise EvidenceViolation(
                "terminal owner start profile must equal the frozen package profile"
            )
        if type(self.ledger) is not TerminalArtifactDigest:
            raise EvidenceViolation(
                "terminal attestation requires one exact immutable ledger digest"
            )
        if type(self.reports) is not tuple or not self.reports:
            raise EvidenceViolation(
                "terminal attestation requires a non-empty exact report-digest tuple"
            )
        if any(type(report) is not TerminalArtifactDigest for report in self.reports):
            raise EvidenceViolation(
                "terminal attestation report digests must be exact typed rows"
            )
        report_paths = tuple(report.path for report in self.reports)
        if len(set(report_paths)) != len(report_paths):
            raise EvidenceViolation(
                "terminal attestation report paths must be duplicate-free"
            )
        if report_paths != tuple(sorted(report_paths)):
            raise EvidenceViolation(
                "terminal attestation reports must use canonical path order"
            )
        if self.ledger.path in report_paths:
            raise EvidenceViolation(
                "terminal ledger must be distinct from every bound report"
            )
        if self.business_criteria_source.path in {
            self.ledger.path,
            *report_paths,
        }:
            raise EvidenceViolation(
                "terminal Goal doc must be distinct from the ledger and reports"
            )
        validate_terminal_ledger_path(self.package_context, self.ledger.path)

        if type(self.business_criterion_ids) is not frozenset:
            raise EvidenceViolation(
                "terminal business-criterion inventory must be an exact frozenset"
            )
        for identifier in self.business_criterion_ids:
            if (
                type(identifier) is not str
                or BUSINESS_CRITERION_ID.fullmatch(identifier) is None
            ):
                raise EvidenceViolation(
                    "terminal business-criterion inventory must contain exact BC-n identities"
                )
        if not self.business_criterion_ids:
            raise EvidenceViolation(
                "terminal attestation requires at least one business criterion"
            )
        if self.business_criterion_ids != frozenset(
            self.package_context.business_criterion_ids
        ):
            raise EvidenceViolation(
                "terminal BC inventory must equal the frozen package inventory"
            )
        criterion_numbers = sorted(
            int(identifier.partition("-")[2])
            for identifier in self.business_criterion_ids
        )
        if criterion_numbers != list(range(1, criterion_numbers[-1] + 1)):
            raise EvidenceViolation(
                "terminal business-criterion inventory must be contiguous from BC-1"
            )
        if type(self.business_criteria) is not tuple:
            raise EvidenceViolation(
                "terminal business-criterion results must be an exact tuple"
            )
        if any(
            type(result) is not TerminalCriterionResult
            for result in self.business_criteria
        ):
            raise EvidenceViolation(
                "terminal business-criterion results must be exact typed rows"
            )
        criterion_ids = tuple(result.identifier for result in self.business_criteria)
        if len(set(criterion_ids)) != len(criterion_ids):
            raise EvidenceViolation(
                "terminal business-criterion results must be duplicate-free"
            )
        if set(criterion_ids) != set(self.business_criterion_ids):
            raise EvidenceViolation(
                "terminal business-criterion results must cover the exact declared inventory"
            )
        canonical_criterion_ids = tuple(
            f"BC-{number}" for number in range(1, len(criterion_ids) + 1)
        )
        if criterion_ids != canonical_criterion_ids:
            raise EvidenceViolation(
                "terminal business-criterion results must use canonical BC order"
            )

        if type(self.global_gates) is not tuple:
            raise EvidenceViolation(
                "terminal global-gate results must be an exact tuple"
            )
        if any(type(result) is not TerminalGateResult for result in self.global_gates):
            raise EvidenceViolation(
                "terminal global-gate results must be exact typed rows"
            )
        if (
            tuple(result.name for result in self.global_gates)
            != TERMINAL_GLOBAL_GATE_NAMES
        ):
            raise EvidenceViolation(
                "terminal global-gate results must cover the canonical ordered gate set"
            )

        if type(self.target_refs) is not frozenset:
            raise EvidenceViolation("terminal target proof must be an exact frozenset")
        exact_targets = _normalise_ref_set(
            self.target_refs,
            boundary="terminal attestation",
            label="target proof",
            nonempty=True,
        )
        if type(self.target_open_refs) is not frozenset:
            raise EvidenceViolation(
                "terminal open-target proof must be an exact frozenset"
            )
        exact_open = _normalise_ref_set(
            self.target_open_refs,
            boundary="terminal attestation",
            label="open-target proof",
        )
        if not exact_open <= exact_targets:
            raise ScopeViolation(
                "terminal open-target proof must be contained in the target proof"
            )

        artifact_digests = {
            self.ledger.sha256,
            *(report.sha256 for report in self.reports),
        }
        result_digests = {
            *(result.evidence_sha256 for result in self.business_criteria),
            *(result.evidence_sha256 for result in self.global_gates),
        }
        if not result_digests <= artifact_digests:
            raise EvidenceViolation(
                "terminal BC and gate results must bind a ledger or report digest"
            )


def _normalise_terminal_attestation_evidence(
    value: object,
) -> TerminalAttestationEvidence:
    """Rebuild every frozen attestation row before the machine trusts it."""

    if type(value) is not TerminalAttestationEvidence:
        raise EvidenceViolation(
            "terminal mint requires exact TerminalAttestationEvidence"
        )
    evidence = value
    if type(evidence.owner) is not ProtectedPhaseOwner:
        raise EvidenceViolation(
            "terminal mint requires exact protected phase-owner evidence"
        )
    if type(evidence.package_context) is not TerminalPackageContext:
        raise EvidenceViolation("terminal mint requires exact terminal package context")
    if type(evidence.business_criteria_source) is not TerminalArtifactDigest:
        raise EvidenceViolation("terminal mint requires an exact Goal-doc digest")
    if type(evidence.ledger) is not TerminalArtifactDigest:
        raise EvidenceViolation("terminal mint requires an exact ledger digest")
    if type(evidence.reports) is not tuple or any(
        type(row) is not TerminalArtifactDigest for row in evidence.reports
    ):
        raise EvidenceViolation("terminal mint requires exact typed report digests")
    if type(evidence.business_criteria) is not tuple or any(
        type(row) is not TerminalCriterionResult for row in evidence.business_criteria
    ):
        raise EvidenceViolation("terminal mint requires exact typed BC results")
    if type(evidence.global_gates) is not tuple or any(
        type(row) is not TerminalGateResult for row in evidence.global_gates
    ):
        raise EvidenceViolation(
            "terminal mint requires exact typed global-gate results"
        )
    if type(evidence.business_criterion_ids) is not frozenset:
        raise EvidenceViolation(
            "terminal mint requires an exact BC inventory frozenset"
        )
    if type(evidence.target_refs) is not frozenset:
        raise EvidenceViolation(
            "terminal mint requires an exact target proof frozenset"
        )
    if type(evidence.target_open_refs) is not frozenset:
        raise EvidenceViolation(
            "terminal mint requires an exact open-target proof frozenset"
        )
    return TerminalAttestationEvidence(
        owner=_normalise_protected_phase_owner(evidence.owner),
        package_context=_normalise_terminal_package_context(evidence.package_context),
        head_commit=evidence.head_commit,
        business_criteria_source=TerminalArtifactDigest(
            path=evidence.business_criteria_source.path,
            sha256=evidence.business_criteria_source.sha256,
        ),
        ledger=TerminalArtifactDigest(
            path=evidence.ledger.path,
            sha256=evidence.ledger.sha256,
        ),
        reports=tuple(
            TerminalArtifactDigest(path=report.path, sha256=report.sha256)
            for report in evidence.reports
        ),
        business_criterion_ids=frozenset(evidence.business_criterion_ids),
        business_criteria=tuple(
            TerminalCriterionResult(
                identifier=result.identifier,
                passed=result.passed,
                evidence_sha256=result.evidence_sha256,
            )
            for result in evidence.business_criteria
        ),
        global_gates=tuple(
            TerminalGateResult(
                name=result.name,
                passed=result.passed,
                evidence_sha256=result.evidence_sha256,
            )
            for result in evidence.global_gates
        ),
        target_refs=frozenset(evidence.target_refs),
        target_open_refs=frozenset(evidence.target_open_refs),
    )


_TERMINAL_ATTESTATION_MINT_SEAL = object()


def _terminal_attestation_payload(
    *,
    state: Phase,
    stop_reason: StopReason | None,
    evidence: TerminalAttestationEvidence,
) -> dict[str, object]:
    return {
        "version": TERMINAL_ATTESTATION_VERSION,
        "state": state.value,
        "stop_reason": stop_reason.value if stop_reason is not None else None,
        "owner": {
            "owner_id": evidence.owner.owner_id,
            "authority": evidence.owner.authority,
            "capability": evidence.owner.capability,
            "reasoning_tier": evidence.owner.reasoning_tier,
            "start_profile": evidence.owner.start_profile,
            "admitted_head_commit": evidence.owner.admitted_head_commit,
            "goal_doc": evidence.owner.goal_doc,
        },
        "package_context": {
            "goal_doc": evidence.package_context.goal_doc,
            "goal_sha256": evidence.package_context.goal_sha256,
            "first_guide": evidence.package_context.first_guide,
            "parent_cycle": evidence.package_context.parent_cycle,
            "entry_guide": evidence.package_context.entry_guide,
            "severity_floor": evidence.package_context.severity_floor.value,
            "start_profile": evidence.package_context.start_profile,
            "business_criterion_ids": list(
                evidence.package_context.business_criterion_ids
            ),
        },
        "head_commit": evidence.head_commit,
        "business_criteria_source": {
            "path": evidence.business_criteria_source.path,
            "sha256": evidence.business_criteria_source.sha256,
        },
        "ledger": {
            "path": evidence.ledger.path,
            "sha256": evidence.ledger.sha256,
        },
        "reports": [
            {"path": report.path, "sha256": report.sha256}
            for report in evidence.reports
        ],
        "business_criterion_ids": sorted(evidence.business_criterion_ids),
        "business_criteria": [
            {
                "identifier": result.identifier,
                "passed": result.passed,
                "evidence_sha256": result.evidence_sha256,
            }
            for result in evidence.business_criteria
        ],
        "global_gates": [
            {
                "name": result.name,
                "passed": result.passed,
                "evidence_sha256": result.evidence_sha256,
            }
            for result in evidence.global_gates
        ],
        "target_refs": sorted(evidence.target_refs),
        "target_open_refs": sorted(evidence.target_open_refs),
    }


def _terminal_attestation_marker(
    *,
    state: Phase,
    stop_reason: StopReason | None,
    evidence: TerminalAttestationEvidence,
) -> str:
    encoded = json.dumps(
        _terminal_attestation_payload(
            state=state,
            stop_reason=stop_reason,
            evidence=evidence,
        ),
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    digest = hashlib.sha256(encoded).hexdigest()
    return f"{TERMINAL_ATTESTATION_VERSION}:{state.value}:{digest}"


@dataclass(frozen=True, init=False)
class TerminalAttestation:
    """A machine-minted frozen v1 marker; construction is deliberately private."""

    version: str
    state: Phase
    stop_reason: StopReason | None
    evidence: TerminalAttestationEvidence
    marker: str
    _mint_seal: object = field(repr=False, compare=False)

    def __init__(self) -> None:
        raise EvidenceViolation(
            "only a terminal DeliveryPhaseMachine may mint an attestation"
        )

    @classmethod
    def _mint(
        cls,
        *,
        state: Phase,
        stop_reason: StopReason | None,
        evidence: TerminalAttestationEvidence,
        mint_authority: object,
    ) -> TerminalAttestation:
        if mint_authority is not _TERMINAL_ATTESTATION_MINT_SEAL:
            raise EvidenceViolation(
                "only a terminal DeliveryPhaseMachine may mint an attestation"
            )
        attestation = object.__new__(cls)
        object.__setattr__(attestation, "version", TERMINAL_ATTESTATION_VERSION)
        object.__setattr__(attestation, "state", state)
        object.__setattr__(attestation, "stop_reason", stop_reason)
        object.__setattr__(attestation, "evidence", evidence)
        object.__setattr__(
            attestation,
            "marker",
            _terminal_attestation_marker(
                state=state,
                stop_reason=stop_reason,
                evidence=evidence,
            ),
        )
        object.__setattr__(
            attestation,
            "_mint_seal",
            _TERMINAL_ATTESTATION_MINT_SEAL,
        )
        return attestation

    def render(self) -> str:
        return self.marker


def match_terminal_attestation(
    expected: object,
    observed_marker: object,
    *,
    required_state: Phase = Phase.SUCCESS,
) -> bool:
    """Mechanically match a phase-owner marker without deriving a verdict."""

    if (
        type(required_state) is not Phase
        or required_state not in {Phase.SUCCESS, Phase.BLOCKED}
        or type(expected) is not TerminalAttestation
        or type(observed_marker) is not str
    ):
        return False
    attestation = expected
    try:
        if (
            attestation._mint_seal is not _TERMINAL_ATTESTATION_MINT_SEAL
            or attestation.version != TERMINAL_ATTESTATION_VERSION
            or attestation.state is not required_state
            or observed_marker != attestation.marker
        ):
            return False
        canonical = _terminal_attestation_marker(
            state=attestation.state,
            stop_reason=attestation.stop_reason,
            evidence=attestation.evidence,
        )
    except (AttributeError, TypeError, ValueError):
        return False
    return canonical == attestation.marker


def terminal_goal_handoff(
    expected: object,
    observed_marker: object,
    *,
    required_state: Phase = Phase.SUCCESS,
) -> str | None:
    """Emit the reserved Goal line only after matching the sealed expected object."""

    if not match_terminal_attestation(
        expected,
        observed_marker,
        required_state=required_state,
    ):
        return None
    attestation = expected
    assert type(attestation) is TerminalAttestation
    digest = attestation.marker.rsplit(":", 1)[-1]
    return f"{TERMINAL_GOAL_HANDOFF_VERSION}:{required_state.value}:{digest}"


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


_Result = TypeVar("_Result")

#: The closure words of a `## Finding decisions` row; `finding_guard.py`
#: (`DECISION_WORDS`) owns the vocabulary and validates each row against it.
TARGET_IV_DECISION_WORDS = frozenset({"rejected", "discharged", "landed"})


@dataclass(frozen=True)
class TargetIVDecisionClosure:
    """One committed operator decision that closed a held target ref.

    An emitted or carried target IV otherwise leaves the chain only through its
    replan, so the ledger may omit it only with this evidence. The caller derives
    it from committed Markdown: a row the canonical finding reader accepts, in a
    decision report that already held its committed bytes at ``omitting_commit``,
    the commit that first wrote the observation, verification or replan guide
    that omits the ref. This oracle opens no path; the transition that consumes a
    closure checks that its artifact does omit the ref.
    """

    ref: str
    decision_report: str
    decision: str
    omitting_commit: str

    def __post_init__(self) -> None:
        suffix = self.ref.rpartition("#")[2] if isinstance(self.ref, str) else ""
        prefix = "EFF-" if suffix.startswith("EFF-") else "IV-"
        _exact_ref(self.ref, prefix=prefix)
        _exact_markdown_path(self.decision_report, kind="decision report")
        if _canonical_artifact_ref(self.ref) != self.ref or not (
            self.decision_report.startswith("docs/audits/")
        ):
            raise EvidenceViolation(
                "a decision closure names one canonical target ref and one canonical "
                "docs/audits/ decision report"
            )
        if (
            type(self.decision) is not str
            or self.decision not in TARGET_IV_DECISION_WORDS
        ):
            raise EvidenceViolation(
                f"decision closure word must be one of {sorted(TARGET_IV_DECISION_WORDS)}"
            )
        if (
            type(self.omitting_commit) is not str
            or GIT_COMMIT_HEX.fullmatch(self.omitting_commit) is None
        ):
            raise EvidenceViolation(
                "decision closure omitting commit must be one full lowercase commit SHA"
            )


def _normalise_target_iv_decision_closures(
    rows: tuple[TargetIVDecisionClosure, ...], *, boundary: str
) -> tuple[TargetIVDecisionClosure, ...]:
    """Rebuild exact decision closures before they remove a held target ref."""

    if type(rows) is not tuple:
        raise EvidenceViolation(f"{boundary} must be a tuple of decision closures")
    normalised: list[TargetIVDecisionClosure] = []
    for row in rows:
        if type(row) is not TargetIVDecisionClosure:
            raise EvidenceViolation(
                f"{boundary} must contain exact TargetIVDecisionClosure rows"
            )
        normalised.append(
            TargetIVDecisionClosure(
                ref=row.ref,
                decision_report=row.decision_report,
                decision=row.decision,
                omitting_commit=row.omitting_commit,
            )
        )
    if len({row.ref for row in normalised}) != len(normalised):
        raise EvidenceViolation(f"{boundary} closes one target ref at most once")
    return tuple(normalised)


@dataclass(frozen=True)
class DischargedCardClosure:
    """One target card whose every Source a committed decision row closed.

    The caller derives it from committed Markdown: rows the canonical finding
    reader admits — a `discharged` row naming this card as a residue card, or a
    `landed` or `rejected` row on abandoned planning — in decision reports that
    already held their committed bytes at ``observation_commit``, the commit
    that first wrote the observation whose O(n) omits every closed finding.
    ``decision`` is `discharged` when any Source was discharged on the card.
    The card leaves the dirty set and the clean-phase test; it keeps its
    recorded outcome, so it is never verified, and no round is refunded.
    """

    card: str
    discharges: tuple[tuple[str, str], ...]
    observation_commit: str
    decision: str = "discharged"

    def __post_init__(self) -> None:
        _exact_ref(self.card, prefix="IMPL-")
        if type(self.decision) is not str or self.decision not in CARD_CLOSURE_OUTCOMES:
            raise EvidenceViolation(
                f"card closure decision word must be one of {sorted(CARD_CLOSURE_OUTCOMES)}"
            )
        if (
            type(self.discharges) is not tuple
            or not self.discharges
            or any(type(row) is not tuple or len(row) != 2 for row in self.discharges)
        ):
            raise EvidenceViolation(
                "a discharged-card closure pairs each closed Source with its decision report"
            )
        for finding, report in self.discharges:
            _exact_ref(finding)
            _exact_markdown_path(report, kind="decision report")
            if _canonical_artifact_ref(finding) != finding or not report.startswith(
                "docs/audits/"
            ):
                raise EvidenceViolation(
                    "a discharged-card closure names canonical findings and canonical "
                    "docs/audits/ decision reports"
                )
        if len({finding for finding, _ in self.discharges}) != len(self.discharges):
            raise EvidenceViolation("a discharged-card closure names each Source once")
        object.__setattr__(self, "discharges", tuple(sorted(self.discharges)))
        if (
            type(self.observation_commit) is not str
            or GIT_COMMIT_HEX.fullmatch(self.observation_commit) is None
        ):
            raise EvidenceViolation(
                "discharged-card closure observation commit must be one full lowercase commit SHA"
            )


def _normalise_discharged_card_closures(
    rows: tuple[DischargedCardClosure, ...], *, boundary: str
) -> tuple[DischargedCardClosure, ...]:
    """Rebuild exact discharged-card closures before they leave the dirty set."""

    if type(rows) is not tuple or any(
        type(row) is not DischargedCardClosure for row in rows
    ):
        raise EvidenceViolation(
            f"{boundary} must be a tuple of exact DischargedCardClosure rows"
        )
    normalised = tuple(replace(row) for row in rows)
    if len({row.card for row in normalised}) != len(normalised):
        raise EvidenceViolation(f"{boundary} closes one card at most once")
    return normalised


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


@dataclass(frozen=True)
class VerificationIVSeverity:
    """One exact ``IV-nn`` row a verification emits and its normalised severity."""

    ref: str
    severity: FindingSeverity

    def __post_init__(self) -> None:
        _exact_ref(self.ref, prefix="IV-")
        if type(self.severity) is not FindingSeverity:
            raise EvidenceViolation(
                "verification IV severity must be an exact FindingSeverity value"
            )


def _normalise_verification_iv_severities(
    rows: object, *, report: str, iv_refs: frozenset[str]
) -> tuple[VerificationIVSeverity, ...]:
    """Rebuild typed IV severity rows and check they cover the report's own rows.

    No rows is the legacy form: every IV then stays target work. Rows that are
    given cover exactly the IV rows the report emits, and may also classify a
    copied row the reader aliased to an earlier identity.
    """

    if type(rows) is not tuple:
        raise EvidenceViolation("verification IV severities must be an exact tuple")
    normalised: list[VerificationIVSeverity] = []
    for row in rows:
        if type(row) is not VerificationIVSeverity:
            raise EvidenceViolation(
                "verification IV severities must contain exact VerificationIVSeverity rows"
            )
        normalised.append(VerificationIVSeverity(ref=row.ref, severity=row.severity))
    refs = frozenset(row.ref for row in normalised)
    if len(refs) != len(normalised):
        raise EvidenceViolation("verification IV severity rows must be unique")
    own = frozenset(ref for ref in iv_refs if ref.rpartition("#")[0] == report)
    if normalised and (not refs <= iv_refs or not own <= refs):
        raise EvidenceViolation(
            "verification IV severity rows must exactly cover the report's IV rows; "
            f"unclassified {sorted(own - refs)}, foreign {sorted(refs - iv_refs)}"
        )
    return tuple(normalised)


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


DECISION_ENTRY_ID = re.compile(r"D-\d+")


@dataclass(frozen=True)
class ParkedDecisionCard:
    """One card continuous mode parks behind a decision-register entry (R6).

    The caller reads the entry from its register as committed; this value is
    the entry's identity: the card it names, its question and its re-test
    command. A parked card leaves the repair selection while it stays a target
    and dirty, so it is never dropped and it still blocks SUCCESS.
    """

    card: str
    decision: str
    question: str
    retest_command: str

    def __post_init__(self) -> None:
        _exact_ref(self.card, prefix="IMPL-")
        register, separator, entry = (
            self.decision.rpartition("#")
            if type(self.decision) is str
            else ("", "", "")
        )
        if not separator or DECISION_ENTRY_ID.fullmatch(entry) is None:
            raise EvidenceViolation(
                f"{self.decision!r} is not one exact decision-register entry"
            )
        _exact_markdown_path(register, kind="decision register")
        for label, value in (
            ("question", self.question),
            ("re-test command", self.retest_command),
        ):
            if type(value) is not str or not value.strip():
                raise EvidenceViolation(f"a parking decision entry carries no {label}")


def _normalise_parked_cards(values: object) -> tuple[ParkedDecisionCard, ...]:
    if type(values) is not tuple or any(
        type(value) is not ParkedDecisionCard for value in values
    ):
        raise EvidenceViolation("parked cards require an exact typed tuple")
    rows = tuple(replace(value) for value in values)
    if len({row.card for row in rows}) != len(rows):
        raise EvidenceViolation("one card is parked by more than one decision entry")
    return rows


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
    )
    if implementation_report == guide:
        raise EvidenceViolation(
            "verification implementation report cannot name its guide"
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
        )
        _exact_markdown_path(
            self.implementation_guide,
            kind="frozen predecessor implementation guide",
        )
        if self.implementation_report in {self.guide, self.implementation_guide}:
            raise EvidenceViolation(
                "frozen predecessor implementation report cannot name a guide"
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

        # A singleton has no internal predecessor edge that could be replayed.
        # Its fresh round-zero bootstrap and new resume guide are the divergent
        # boundary; only a multi-record serial graph is the replay path this
        # oracle must refuse.
        is_serial_chain = len(attempts) > 1 and all(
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
    report_role: str | None = None

    def __post_init__(self) -> None:
        _exact_markdown_path(self.report, kind="implementation evidence")
        _exact_markdown_path(self.guide, kind="implementation guide")
        if self.report == self.guide:
            raise EvidenceViolation("implementation evidence cannot name its guide")
        if self.report_role is not None and self.report_role != "implementation":
            raise EvidenceViolation(
                f"implementation evidence must have implementation role, got {self.report_role!r}"
            )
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
class GlobalGateResumption:
    """Committed operator permission to continue one GLOBAL_GATE-blocked attempt.

    This is repair feedback, never an accepted semantic verification.
    """

    decision: str
    guide: str
    report: str
    implementation_report: str
    implementation_order: int
    round_bound: int
    failed_global_checks: tuple[str, ...]
    # Only a `quality gates` NOT RUN for a gate the act declares after the stop.
    kept_verdicts: bool = False

    def __post_init__(self) -> None:
        _exact_terminal_label(self.decision, label="global-gate resumption decision")
        path, marker, identifier = self.decision.rpartition("#")
        _exact_markdown_path(path, kind="global-gate resumption decision")
        if marker != "#" or re.fullmatch(r"RESUME-\d+", identifier) is None:
            raise EvidenceViolation(
                "global-gate resumption needs an exact RESUME reference"
            )
        _exact_markdown_path(self.guide, kind="global-gate resumption guide")
        _exact_markdown_path(
            self.report, kind="global-gate blocked report", marker="-verify-report-"
        )
        _exact_markdown_path(
            self.implementation_report,
            kind="global-gate blocked implementation",
        )
        if self.implementation_report == self.report:
            raise EvidenceViolation(
                "global-gate blocked implementation cannot name its verification report"
            )
        if type(self.implementation_order) is not int or self.implementation_order < 1:
            raise EvidenceViolation(
                "global-gate resumption implementation order must be positive"
            )
        if type(self.round_bound) is not int or self.round_bound < 1:
            raise EvidenceViolation(
                "global-gate resumption round bound must be positive"
            )
        if (
            type(self.failed_global_checks) is not tuple
            or not self.failed_global_checks
            or any(type(check) is not str for check in self.failed_global_checks)
        ):
            raise EvidenceViolation(
                "global-gate resumption must name the failed global checks"
            )
        if type(self.kept_verdicts) is not bool or (
            self.kept_verdicts and self.failed_global_checks != ("quality gates",)
        ):
            raise EvidenceViolation(
                "global-gate resumption keeps verdicts only for quality gates alone"
            )


@dataclass(frozen=True)
class PreAdmissionBlockedEvidence:
    """A fresh verifier's blocked-before-admission report used for repair routing."""

    report: str
    guide: str
    implementation_report: str
    implementation_order: int
    attempted_cards: frozenset[str] | set[str] | tuple[str, ...]

    def __post_init__(self) -> None:
        _exact_markdown_path(
            self.report, kind="pre-admission blocked evidence", marker="-verify-report-"
        )
        _exact_markdown_path(self.guide, kind="pre-admission blocked guide")
        _exact_markdown_path(
            self.implementation_report,
            kind="pre-admission blocked implementation report",
        )
        if self.implementation_report == self.guide:
            raise EvidenceViolation(
                "pre-admission blocked implementation report cannot name its guide"
            )
        if type(self.implementation_order) is not int or self.implementation_order < 1:
            raise EvidenceViolation(
                "pre-admission blocked implementation order must be positive"
            )
        object.__setattr__(
            self,
            "attempted_cards",
            _normalise_ref_set(
                self.attempted_cards,
                boundary="pre-admission blocked evidence",
                label="attempted cards",
                prefix="IMPL-",
                nonempty=True,
            ),
        )


def _normalise_pre_admission_blocked_evidence(
    value: object, *, boundary: str
) -> PreAdmissionBlockedEvidence:
    """Rebuild the blocked-before-admission repair handoff at the boundary."""

    if type(value) is not PreAdmissionBlockedEvidence:
        raise EvidenceViolation(
            f"{boundary} requires exact PreAdmissionBlockedEvidence"
        )
    return PreAdmissionBlockedEvidence(
        report=value.report,
        guide=value.guide,
        implementation_report=value.implementation_report,
        implementation_order=value.implementation_order,
        attempted_cards=value.attempted_cards,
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
    measurement_corrections_checked: frozenset[str] = frozenset()
    measurement_dependencies_checked: frozenset[str] = frozenset()
    remeasured_cards: frozenset[str] = frozenset()
    holistic_ivs: frozenset[str] = frozenset()
    iv_severities: tuple[VerificationIVSeverity, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "remeasured_cards",
            _normalise_ref_set(
                self.remeasured_cards,
                boundary="verification",
                label="re-measured cards",
                prefix="IMPL-",
            ),
        )
        object.__setattr__(
            self,
            "measurement_dependencies_checked",
            _normalise_ref_set(
                self.measurement_dependencies_checked,
                boundary="verification",
                label="measurement dependencies checked",
                prefix="IV-",
            ),
        )
        object.__setattr__(
            self,
            "measurement_corrections_checked",
            _normalise_ref_set(
                self.measurement_corrections_checked,
                boundary="verification",
                label="measurement corrections checked",
                prefix="IV-",
            ),
        )
        _exact_markdown_path(
            self.report, kind="verification evidence", marker="-verify-report-"
        )
        _exact_markdown_path(self.guide, kind="verification guide")
        _exact_markdown_path(
            self.implementation_report,
            kind="verified implementation report",
        )
        if self.implementation_report == self.guide:
            raise EvidenceViolation(
                "verified implementation report cannot name its guide"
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
            self,
            "target_open_ivs",
            _normalise_iv_cards(self.target_open_ivs, self.holistic_ivs),
        )
        object.__setattr__(self, "holistic_ivs", frozenset(self.holistic_ivs))
        object.__setattr__(
            self,
            "iv_severities",
            _normalise_verification_iv_severities(
                self.iv_severities,
                report=self.report,
                iv_refs=frozenset(self.target_open_ivs),
            ),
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
        measurement_corrections_checked=value.measurement_corrections_checked,
        measurement_dependencies_checked=value.measurement_dependencies_checked,
        remeasured_cards=value.remeasured_cards,
        holistic_ivs=value.holistic_ivs,
        iv_severities=value.iv_severities,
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
class HistoricalTargetIVProvenance:
    """One open historical reader-adjudication IV carded by a direct-only replan.

    The IV belongs to an adjudication report, not a verification report, and
    binds an original Goal source and card of an earlier guide whose recorded
    closure stays untouched.  The replan cards the IV itself, so its own
    independent verification closes it the ordinary way.
    """

    adjudication_iv: str
    source: str
    original_card: str
    historical_closure: str

    def __post_init__(self) -> None:
        _exact_ref(self.adjudication_iv, prefix="IV-")
        if (
            "-verify-report-"
            in PurePosixPath(self.adjudication_iv.rpartition("#")[0]).name
        ):
            raise EvidenceViolation(
                "historical target IV must belong to an adjudication report, "
                "not a verification report"
            )
        _exact_ref(self.source)
        _exact_ref(self.original_card, prefix="IMPL-")
        _exact_markdown_path(
            self.historical_closure,
            kind="historical target IV closure",
            marker="-verify-report-",
        )


def _normalise_historical_target_ivs(
    values: object, *, boundary: str
) -> tuple[HistoricalTargetIVProvenance, ...]:
    if type(values) is not tuple:
        raise EvidenceViolation(
            f"{boundary} historical target IVs must be an exact tuple"
        )
    rows: list[HistoricalTargetIVProvenance] = []
    for value in cast(tuple[object, ...], values):
        if type(value) is not HistoricalTargetIVProvenance:
            raise EvidenceViolation(
                f"{boundary} requires exact HistoricalTargetIVProvenance rows"
            )
        rows.append(
            HistoricalTargetIVProvenance(
                adjudication_iv=value.adjudication_iv,
                source=value.source,
                original_card=value.original_card,
                historical_closure=value.historical_closure,
            )
        )
    if len({row.adjudication_iv for row in rows}) != len(rows):
        raise EvidenceViolation(
            f"{boundary} historical target IVs must name each adjudication IV once"
        )
    return tuple(rows)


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
    carried_target_ivs: frozenset[str] = frozenset()
    historical_target_ivs: tuple[HistoricalTargetIVProvenance, ...] = ()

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
        carried_targets = _normalise_ref_set(
            self.carried_target_ivs,
            boundary="target IV replan evidence",
            label="carried target IVs",
            prefix="IV-",
        )
        if carried_targets and provenance_forms:
            raise EvidenceViolation(
                "carried target IV projection cannot mix typed provenance forms"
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
        historical = _normalise_historical_target_ivs(
            self.historical_target_ivs, boundary="target IV replan evidence"
        )
        permitted_reports = (
            exact_source_reports
            | direct_origin_reports
            | carried_reports
            | recarried_reports
            | {row.adjudication_iv.rpartition("#")[0] for row in historical}
        )
        exact_card_sources = _normalise_card_source_mapping(
            self.card_sources,
            boundary="target IV replan evidence",
        )
        for exact_sources in exact_card_sources.values():
            foreign_sources = {
                source
                for source in exact_sources
                if source.rpartition("#")[0] not in permitted_reports
            }
            foreign_sources -= carried_targets
            if foreign_sources:
                raise EvidenceViolation(
                    "target IV replan card sources must belong to its direct or typed transitive provenance reports"
                )
        object.__setattr__(self, "source_reports", exact_source_reports)
        object.__setattr__(self, "card_sources", exact_card_sources)
        object.__setattr__(self, "direct_origin_provenance", direct_origin)
        object.__setattr__(self, "carried_provenance", carried)
        object.__setattr__(self, "recarried_provenance", recarried)
        object.__setattr__(self, "carried_target_ivs", carried_targets)
        object.__setattr__(self, "historical_target_ivs", historical)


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
        carried_target_ivs=value.carried_target_ivs,
        historical_target_ivs=value.historical_target_ivs,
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


@dataclass(frozen=True)
class NotReadRecoveryEvidence:
    """One independently validated reading of an unchanged not-read EFF batch.

    The Markdown/Git reader owns the permission, native execution and unchanged
    subject proofs named by ``evidence_digest``. This boundary owns queue scope
    and the only resulting state change: achieved EFF refs leave the open set.
    """

    report: str
    source_report: str
    exact_refs: frozenset[str]
    achieved_refs: frozenset[str]
    evidence_digest: str
    measurement_cost_seconds: float
    owner: str
    original_classes: tuple[tuple[str, str], ...]

    def __post_init__(self) -> None:
        _exact_markdown_path(self.report, kind="not-read recovery report")
        _exact_markdown_path(self.source_report, kind="not-read recovery source")
        if self.report == self.source_report:
            raise EvidenceViolation("not-read recovery requires an additive report")
        for label, refs in (
            ("exact refs", self.exact_refs),
            ("achieved refs", self.achieved_refs),
        ):
            if type(refs) is not frozenset:
                raise EvidenceViolation(
                    f"not-read recovery {label} require a frozenset"
                )
            for ref in refs:
                _exact_ref(ref, prefix="EFF-")
        if not self.exact_refs or {
            ref.rpartition("#")[0] for ref in self.exact_refs
        } != {self.source_report}:
            raise ScopeViolation(
                "not-read recovery refs must belong to its exact source"
            )
        if not self.achieved_refs <= self.exact_refs:
            raise ScopeViolation(
                "not-read recovery achieved refs exceed its exact refs"
            )
        if (
            type(self.original_classes) is not tuple
            or any(
                type(row) is not tuple
                or len(row) != 2
                or type(row[0]) is not str
                or type(row[1]) is not str
                or row[1] != "not read"
                for row in self.original_classes
            )
            or len(self.original_classes) != len(self.exact_refs)
            or {row[0] for row in self.original_classes} != self.exact_refs
        ):
            raise EvidenceViolation(
                "not-read recovery requires exactly one original not read class per ref"
            )
        if (
            type(self.evidence_digest) is not str
            or SHA256_HEX.fullmatch(self.evidence_digest) is None
        ):
            raise EvidenceViolation(
                "not-read recovery requires a SHA-256 evidence digest"
            )
        if (
            type(self.measurement_cost_seconds) not in {int, float}
            or not math.isfinite(self.measurement_cost_seconds)
            or self.measurement_cost_seconds < 0
        ):
            raise EvidenceViolation(
                "not-read recovery cost must be finite and nonnegative"
            )
        if (
            type(self.owner) is not str
            or not self.owner
            or self.owner != self.owner.strip()
            or any(ord(character) < 32 for character in self.owner)
        ):
            raise EvidenceViolation(
                "not-read recovery requires an exact independent owner"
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
class UnchangedScopeEvidence:
    """A `not checked` card the chain holds verified over an unchanged declared scope.

    The caller derives it from Git, which this oracle never reads: no file the
    card's `- Files:` or `- New files:` entries name changed between
    ``verified_commit``, the commit read by ``verified_report`` (the verification
    that last measured the card `verified`), and ``measured_commit``, the commit
    read by ``verification_report``, the current report that abstained on it.
    """

    card: str
    verification_report: str
    measured_commit: str
    verified_report: str
    verified_commit: str

    def __post_init__(self) -> None:
        _exact_ref(self.card, prefix="IMPL-")
        for report in (self.verification_report, self.verified_report):
            _exact_markdown_path(
                report, kind="unchanged-scope verification", marker="-verify-report-"
            )
        if self.verified_report == self.verification_report:
            raise EvidenceViolation(
                "unchanged-scope evidence needs an earlier verified measurement"
            )
        if any(
            type(commit) is not str or GIT_COMMIT_HEX.fullmatch(commit) is None
            for commit in (self.measured_commit, self.verified_commit)
        ):
            raise EvidenceViolation(
                "unchanged-scope evidence requires two exact Git commits"
            )


def _normalise_unchanged_scope(
    rows: tuple[UnchangedScopeEvidence, ...], *, boundary: str
) -> tuple[UnchangedScopeEvidence, ...]:
    if type(rows) is not tuple or any(
        type(row) is not UnchangedScopeEvidence for row in rows
    ):
        raise EvidenceViolation(
            f"{boundary} must be a tuple of exact UnchangedScopeEvidence rows"
        )
    normalised = tuple(sorted((replace(row) for row in rows), key=lambda row: row.card))
    if len({row.card for row in normalised}) != len(normalised):
        raise EvidenceViolation(f"{boundary} names each card once")
    return normalised


@dataclass(frozen=True)
class ScopedOutcomeAdmission:
    """Frozen Markdown rows for one measurement, independent of the repair cursor.

    A mapped card the current report marks `not checked` is admitted only where
    ``unchanged_scope`` names it for that report; every other outcome but
    `verified` blocks the finding.
    """

    source_report: str
    verification_report: str
    measurement_commit: str
    outcome_report: str
    finding_refs: frozenset[str]
    card_sources: tuple[tuple[str, frozenset[str]], ...]
    verification_rows: tuple[tuple[str, CardOutcome], ...]
    unchanged_scope: tuple[UnchangedScopeEvidence, ...] = ()

    def __post_init__(self) -> None:
        for path in (self.source_report, self.outcome_report):
            _exact_markdown_path(path, kind="scoped outcome source/destination")
        _exact_markdown_path(
            self.verification_report,
            kind="scoped verification",
            marker="-verify-report-",
        )
        if (
            type(self.measurement_commit) is not str
            or GIT_COMMIT_HEX.fullmatch(self.measurement_commit) is None
        ):
            raise EvidenceViolation("scoped measurement requires an exact Git commit")
        refs = _normalise_ref_set(
            self.finding_refs,
            boundary="scoped outcome",
            label="findings",
            nonempty=True,
        )
        if {ref.rpartition("#")[0] for ref in refs} != {self.source_report}:
            raise ScopeViolation(
                "scoped findings must belong to the exact source report"
            )
        for rows in (self.card_sources, self.verification_rows):
            if type(rows) is not tuple or any(
                type(row) is not tuple or len(row) != 2 for row in rows
            ):
                raise EvidenceViolation(
                    "scoped report rows must be exact pairs in a tuple"
                )
            cards = tuple(_exact_ref(row[0], prefix="IMPL-") for row in rows)
            if len(set(cards)) != len(cards):
                raise EvidenceViolation("scoped report rows contain duplicate cards")
        sources = _normalise_card_source_mapping(
            dict(self.card_sources), boundary="scoped outcome"
        )
        if any(
            type(outcome) is not CardOutcome for _, outcome in self.verification_rows
        ):
            raise EvidenceViolation(
                "scoped verification rows require exact CardOutcome values"
            )
        outcomes = dict(self.verification_rows)
        if set(sources) != set(outcomes):
            raise EvidenceViolation("scoped mapping must cover every verification card")
        if not refs <= frozenset(ref for values in sources.values() for ref in values):
            raise ScopeViolation("scoped findings have no mapped cards")
        unchanged = _normalise_unchanged_scope(
            self.unchanged_scope, boundary="scoped unchanged-scope evidence"
        )
        if any(
            row.verification_report != self.verification_report
            or outcomes.get(row.card) is not CardOutcome.NOT_CHECKED
            for row in unchanged
        ):
            raise EvidenceViolation(
                "unchanged-scope evidence must name not checked cards of the scoped verification"
            )
        admitted = {row.card for row in unchanged}
        for card, values in sources.items():
            if (
                values & refs
                and outcomes[card] is not CardOutcome.VERIFIED
                and card not in admitted
            ):
                raise EvidenceViolation(
                    f"scoped finding blocked by {card}: {outcomes[card]}"
                )
        object.__setattr__(self, "finding_refs", refs)
        object.__setattr__(self, "card_sources", tuple(sorted(sources.items())))
        object.__setattr__(self, "verification_rows", tuple(sorted(outcomes.items())))
        object.__setattr__(self, "unchanged_scope", unchanged)

    @property
    def command(self) -> str:
        return (
            f"/outcome-review {self.source_report} {self.verification_report} "
            f"--scoped {','.join(sorted(self.finding_refs))}"
        )

    def render(self) -> str:
        cards = sorted(
            card for card, refs in self.card_sources if refs & self.finding_refs
        )
        return "\n".join(
            (
                "outcome_mode: scoped",
                f"source_report: {self.source_report}",
                f"verification_report: {self.verification_report}",
                f"measurement_commit: {self.measurement_commit}",
                f"outcome_report: {self.outcome_report}",
                f"measured_refs: {', '.join(sorted(self.finding_refs))}",
                f"cards: {', '.join(cards)}",
                f"command: {self.command}",
            )
        )


def _normalise_scoped_admission(value: object) -> ScopedOutcomeAdmission:
    if type(value) is not ScopedOutcomeAdmission:
        raise EvidenceViolation("scoped outcome requires exact ScopedOutcomeAdmission")
    return replace(value)


@dataclass(frozen=True)
class ScopedOutcomeEvidence:
    admission: ScopedOutcomeAdmission
    measured_refs: frozenset[str]
    achieved_refs: frozenset[str]

    def __post_init__(self) -> None:
        admission = _normalise_scoped_admission(self.admission)
        for label in ("measured_refs", "achieved_refs"):
            object.__setattr__(
                self,
                label,
                _normalise_ref_set(
                    getattr(self, label), boundary="scoped finish", label=label
                ),
            )
        if self.measured_refs != admission.finding_refs:
            raise ScopeViolation(
                "scoped finish must measure exactly the admitted findings"
            )
        if not self.achieved_refs <= self.measured_refs:
            raise ScopeViolation(
                "scoped achievements must be a subset of measured findings"
            )
        object.__setattr__(self, "admission", admission)


@dataclass(frozen=True)
class ScopedScopeChange:
    """Caller-derived Git facts using the existing declared-card-scope predicate."""

    outcome_report: str
    measurement_commit: str
    closing_verification_report: str
    changed_declared_scope: frozenset[str]

    def __post_init__(self) -> None:
        _exact_markdown_path(self.outcome_report, kind="scoped change baseline report")
        _exact_markdown_path(
            self.closing_verification_report,
            kind="scope change closing verification",
            marker="-verify-report-",
        )
        if (
            type(self.measurement_commit) is not str
            or GIT_COMMIT_HEX.fullmatch(self.measurement_commit) is None
        ):
            raise EvidenceViolation(
                "scope change requires the exact measurement commit"
            )
        object.__setattr__(
            self,
            "changed_declared_scope",
            _normalise_ref_set(
                self.changed_declared_scope,
                boundary="scoped change",
                label="changed cards",
                prefix="IMPL-",
            ),
        )


@dataclass(frozen=True)
class ScopedAchievement:
    finding_ref: str
    cards: frozenset[str]
    outcome_report: str
    verification_report: str
    measurement_commit: str


@dataclass(frozen=True)
class ClosingOutcomeScope:
    source_report: str
    verification_report: str
    fresh_refs: frozenset[str]
    reused: tuple[ScopedAchievement, ...]

    @property
    def finding_refs(self) -> frozenset[str]:
        return self.fresh_refs | frozenset(row.finding_ref for row in self.reused)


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
    holistic_ivs: frozenset[str] = frozenset(),
) -> LineageClassification:
    """Derive target/legacy classification by fixed point from exact Markdown refs."""

    target_findings = {_exact_ref(ref) for ref in target_sources}
    normalised_card_sources = {
        _exact_ref(card, prefix="IMPL-"): frozenset(_exact_ref(ref) for ref in sources)
        for card, sources in card_sources.items()
    }
    normalised_ivs = _normalise_iv_cards(iv_cards, holistic_ivs)
    target_findings.update(holistic_ivs)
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
    open_set_digest: str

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
        previous = frozenset(
            _canonical_artifact_ref(ref) for ref in (previous_open or ())
        )
        current_open = frozenset(_canonical_artifact_ref(ref) for ref in current_open)
        target_subset = frozenset(_canonical_artifact_ref(ref) for ref in target_subset)
        if not target_subset <= current_open:
            raise ScopeViolation("target subset must be a subset of O(n)")
        open_set = frozenset(current_open)
        return cls(
            iteration=iteration,
            open_set=open_set,
            left=frozenset(previous - current_open),
            entered=frozenset(current_open - previous) if iteration else frozenset(),
            target_subset=frozenset(target_subset),
            # Derived here from the set this snapshot stores; ``derive`` takes no
            # digest argument, so a caller can never supply one.
            open_set_digest=_open_set_digest(open_set),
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
                f"O({self.iteration})=sha256:{self.open_set_digest}"
                f"|{len(self.open_set)}",
                shown(f"left({self.iteration})", self.left),
                shown(f"entered({self.iteration})", self.entered),
                shown("target", self.target_subset),
            )
        )


def validate_observation_targets(
    *,
    open_set: frozenset[str],
    target_subset: frozenset[str],
    prior_targets: frozenset[str],
    held_target_ivs: frozenset[str] = frozenset(),
    decision_closed: frozenset[str] = frozenset(),
) -> None:
    """The shared target-retention rule for prospective and replayed observations.

    Callers obtain held IVs and typed decision closures through phase replay; an
    IV's absence from the global set alone never releases it from this rule.
    """
    if not target_subset <= open_set:
        raise ScopeViolation("target subset must be a subset of O(n)")
    required = (open_set & prior_targets) | (held_target_ivs - decision_closed)
    if not required <= target_subset:
        raise ScopeViolation(
            "ledger target subset must retain every still-open target ref; "
            f"required {sorted(required)}"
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
    open_set_digest = snapshot.open_set_digest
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
            normalised.append(_canonical_artifact_ref(_exact_ref(ref)))
        return frozenset(normalised)

    exact_open_set = exact_refs(open_set, label="open_set")
    exact_left = exact_refs(left, label="left")
    exact_entered = exact_refs(entered, label="entered")
    exact_target_subset = exact_refs(target_subset, label="target_subset")
    if not exact_target_subset <= exact_open_set:
        raise ScopeViolation("target subset must be a subset of O(n)")
    # The digest is copied, never recomputed: a hand-edited one has to survive
    # this boundary so the ledger check below can reject it against the stored
    # O(n-1) reconstruction.
    exact_digest = _exact_sha256(
        open_set_digest, label=f"{boundary} snapshot open-set digest"
    )
    return IterationSnapshot(
        iteration=iteration,
        open_set=exact_open_set,
        left=exact_left,
        entered=exact_entered,
        target_subset=exact_target_subset,
        open_set_digest=exact_digest,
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

    @property
    def terminal_target_lineage(self) -> frozenset[str]:
        """Return every target identity admitted anywhere in this cycle."""

        return frozenset(self._cycle_target_lineage)

    @property
    def terminal_package_context(self) -> TerminalPackageContext:
        """Return a reconstructed copy of the package facts frozen at entry."""

        return _normalise_terminal_package_context(self._terminal_context)

    @property
    def terminal_report_inventory(self) -> frozenset[str]:
        """Return paths admitted in report roles, never name-derived guide aliases."""

        return frozenset(self._terminal_report_paths)

    def __init__(
        self,
        *,
        pointers: PhasePointers,
        target_cards: frozenset[str],
        target_findings: frozenset[str],
        terminal_context: TerminalPackageContext,
        requires_closing_reaudit: bool = False,
    ) -> None:
        exact_terminal_context = _normalise_terminal_package_context(terminal_context)
        pointers = _normalise_phase_pointers(
            pointers,
            boundary="DeliveryPhaseMachine",
        )
        self._require_disjoint_source_and_guide_paths(pointers)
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
        self._terminal_context = exact_terminal_context
        self._terminal_owner: ProtectedPhaseOwner | None = None
        self._sealed_terminal_attestation: TerminalAttestation | None = None
        self.target_cards = target_cards
        self.target_findings = target_findings
        self._admitted_card_sources: tuple[tuple[str, frozenset[str]], ...] | None = (
            None
        )
        # Immutable union of every OP/IV/EFF/CR target admitted during this
        # delivery cycle. ``target_findings`` remains the current guide-local
        # subset; terminal evidence proves closure against the cycle-wide union.
        self._cycle_target_lineage = target_findings
        self.phase = Phase.IMPLEMENT
        self.terminal_reason: StopReason | None = None
        self.blocked_handover: BlockedHandover | None = None
        self.latest_measured_outcomes: dict[str, CardOutcome] = {}
        self.cumulative_outcomes: dict[str, CardOutcome] = {}
        self.open_target_ivs: dict[str, frozenset[str]] = {}
        # IVs a verification emitted below the stored severity floor. They stay
        # in the global open set but owe no replan or carry and keep the phase
        # out of `verify dirty` until an observation's target subset names one,
        # which promotes it to target work.
        self._below_floor_ivs: dict[str, frozenset[str]] = {}
        # Held target IVs a committed operator decision closed at the first
        # observation, verification or replan that omitted them. They stay closed
        # for this cycle: a carry row still naming one is history written before
        # the decision, never a reopening.
        self._decision_closures: dict[str, TargetIVDecisionClosure] = {}
        self._card_closures: dict[str, DischargedCardClosure] = {}
        self._latest_implementation: ImplementationEvidence | None = None
        self._blocked_global_verification: VerificationEvidence | None = None
        self._global_gate_resumptions: dict[str, GlobalGateResumption] = {}
        self._global_gate_recovery_cards: frozenset[str] = frozenset()
        self._active_measurement_corrections: tuple[
            RepairMeasurementCorrection, ...
        ] = ()
        self._last_verified_implementation_order = 0
        self._last_global_checks: GlobalChecks | None = None
        self._outcome_closing_head: str | None = None
        self._accepted_verification_report: str | None = None
        self._current_verification_rows: tuple[tuple[str, CardOutcome], ...] = ()
        self._unchanged_scope: tuple[UnchangedScopeEvidence, ...] = ()
        self._scoped_admissions: dict[str, ScopedOutcomeAdmission] = {}
        self._scoped_results: dict[str, ScopedOutcomeEvidence] = {}
        self._not_read_recoveries: dict[str, NotReadRecoveryEvidence] = {}
        self._current_closing_scope: ClosingOutcomeScope | None = None
        self._closing_covered_refs: frozenset[str] = frozenset()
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
        # Terminal evidence binds semantic artifact roles, never filename
        # substrings. A guide may legitimately inherit ``-verify-report-`` in
        # its stem, so report identity is recorded only at typed transitions.
        self._terminal_report_paths = {
            *pointers.root_sources,
            pointers.work_source,
        }
        if pointers.entry_projection is not None:
            self._terminal_report_paths.add(pointers.entry_projection)
        # A path can play one artifact role in one machine only.  Start with all
        # admitted source and guide paths, then retain successful report paths
        # even after a replan replaces the visible pointers.
        self._used_artifact_paths = self._active_artifact_role_paths()
        self._continuation_predecessor_artifact_paths: frozenset[str] = frozenset()
        # A verifier may block repeatedly before semantic admission (for example
        # when a launcher receipt is unavailable).  Those blocked reports form a
        # feedback chain, but they are not accepted verification heads.  Keep the
        # distinction explicit so a later exact repair can replace such a head
        # without allowing recovery to overwrite a real verification result.
        self._pre_admission_blocked_heads: set[str] = set()

    @classmethod
    def rehydrate_committed_ledger_cost(
        cls,
        *,
        bootstrap_pointers: PhasePointers,
        resume_scope: ContinuationResumeScope,
        evidence: CommittedLedgerCostEvidence,
        terminal_context: TerminalPackageContext,
    ) -> DeliveryPhaseMachine:
        """Resume from an incomplete history using committed cost alone."""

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
        machine = cls(
            pointers=pointers,
            target_cards=cast(frozenset[str], exact_scope.resume_cards),
            target_findings=cast(frozenset[str], exact_scope.target_findings),
            terminal_context=exact_terminal_context,
        )
        machine._install_delivery_round(cost.spent_rounds)
        return machine

    @classmethod
    def rehydrate_continuation(
        cls,
        *,
        bootstrap_pointers: PhasePointers,
        resume_scope: ContinuationResumeScope,
        evidence: ContinuationRehydrationEvidence,
        terminal_context: TerminalPackageContext,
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
        exact_terminal_context = _normalise_terminal_package_context(terminal_context)

        if continuation.resume_scope != exact_resume_scope:
            raise EvidenceViolation(
                "continuation evidence scope must equal the caller-derived resume scope"
            )

        package_identity = exact_resume_scope.package_identity
        if (
            exact_terminal_context.goal_doc != package_identity.goal_doc
            or exact_terminal_context.goal_sha256 != package_identity.goal_sha256
            or exact_terminal_context.first_guide != package_identity.first_guide
            or exact_terminal_context.parent_cycle != package_identity.parent_cycle
            or exact_terminal_context.severity_floor != package_identity.severity_floor
            or exact_terminal_context.start_profile != package_identity.start_profile
            or exact_terminal_context.entry_guide != exact_resume_scope.resume_guide
            or exact_terminal_context.business_criterion_ids
            != package_identity.business_criterion_ids
        ):
            raise EvidenceViolation(
                "continuation terminal package context must equal the exact resume package and guide"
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
            or pointers.outside_entered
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
            terminal_context=exact_terminal_context,
        )
        machine._install_delivery_round(continuation.spent_rounds)
        machine._continuation_predecessor_artifact_paths = (
            continuation.predecessor_artifact_paths
        )
        machine._used_artifact_paths.update(
            machine._continuation_predecessor_artifact_paths
        )
        machine._terminal_report_paths.update(
            attempt.implementation_report
            for attempt in continuation.predecessor_attempts
        )
        machine._terminal_report_paths.update(
            attempt.verification_report for attempt in continuation.predecessor_attempts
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
        if "global_entered" in changes:
            # Only the observation that attributed them may keep outside refs.
            changes.setdefault("outside_entered", frozenset())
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

    def _remember_report_path(self, path: str) -> None:
        """Retain one path accepted through a typed report transition."""

        self._remember_artifact_path(path)
        self._terminal_report_paths.add(path)

    def _require_next_snapshot(
        self,
        snapshot: IterationSnapshot,
        *,
        enforce_target_lineage: bool = True,
        decision_closed: frozenset[str] = frozenset(),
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
        # The digest comparison runs **first**, and that order is the contract.
        # The printed O(n) is a bounded stand-in, so the digest must re-derive
        # from O(n-1) - left + entered — a reconstruction, never the snapshot's
        # own open set. Downstream of the delta check it could not be either:
        # once the deltas are known to derive from O(n-1), the reconstruction
        # *equals* `open_set` by algebra, so `reconstructed` and
        # `exact_snapshot.open_set` were interchangeable and the comparison
        # asserted nothing about the printed digest that the delta check had not
        # already settled. Ahead of it, a snapshot whose deltas do not
        # reconstruct its own open set is caught here, by digest, and the two
        # checks are genuinely independent rather than one subsuming the other.
        reconstructed = (stored_open - exact_snapshot.left) | exact_snapshot.entered
        expected_digest = _open_set_digest(reconstructed)
        if exact_snapshot.open_set_digest != expected_digest:
            raise EvidenceViolation(
                "ledger snapshot digest must equal the digest of "
                f"O(n-1) - left(n) + entered(n); expected {expected_digest}"
            )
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
            # A held target IV is required whether or not O(n) still lists it;
            # its replan or a typed committed decision closure releases it (here,
            # or earlier at the verification or replan that omitted it), never
            # its mere absence from O(n).
            validate_observation_targets(
                open_set=exact_snapshot.open_set,
                target_subset=exact_snapshot.target_subset,
                prior_targets=self.pointers.target_open_refs,
                held_target_ivs=frozenset(self.open_target_ivs),
                decision_closed=decision_closed,
            )
        return exact_snapshot

    def begin_implementation_attempt(
        self,
        *,
        guide: str,
        attempted_cards: frozenset[str],
        changed_declared_scope: frozenset[str] = frozenset(),
        measurement_corrections: tuple[RepairMeasurementCorrection, ...] = (),
        parked_cards: tuple[ParkedDecisionCard, ...] = (),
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
                    "operator must approve a budget amendment "
                    "(references/package-intake.md) or open a new bounded run "
                    "before the next implementation attempt"
                ),
                route=HandoverRoute.BUDGET_AMENDMENT,
            )
        if self.phase is Phase.VERIFY_DIRTY and self._target_iv_replan_due():
            raise TransitionViolation(
                "an open target IV requires its replanned guide before another "
                "implementation attempt, once no target card is dirty"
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
            changed_declared_scope=exact_changed_declared_scope,
            parked_cards=parked_cards,
        )
        if exact_attempted_cards != expected:
            raise ScopeViolation(
                "implementation attempt must equal the repair selection; "
                f"expected {sorted(expected)}, got {sorted(exact_attempted_cards)}"
            )
        corrections = _normalise_measurement_corrections(measurement_corrections)
        for correction in corrections:
            if self.phase is not Phase.VERIFY_DIRTY:
                raise TransitionViolation(
                    "measurement correction requires dirty repair"
                )
            if (
                correction.verification_head
                or correction.adjudication.rpartition("#")[0]
            ) != self.pointers.verification_chain_head:
                raise EvidenceViolation(
                    "measurement correction requires the exact independent verification head"
                )
            if correction.historical_closure is not None:
                context = self._terminal_context
                if (
                    context is None
                    or (correction.goal_doc, correction.goal_sha256)
                    != (context.goal_doc, context.goal_sha256)
                    or correction.source.rpartition("#")[0]
                    not in self.pointers.root_sources
                    or correction.card in self.target_cards
                    or correction.source in self.target_findings
                ):
                    raise ScopeViolation(
                        "historical reader must preserve original Goal acceptance outside recovery cards"
                    )
                continue
            if correction.dependency_card is not None:
                if (
                    correction.dependency_card not in exact_attempted_cards
                    or correction.dependency_card not in self._dirty_target_cards()
                    or correction.dependency_source not in self.target_findings
                    or correction.card not in self.target_cards
                    or self.cumulative_outcomes.get(correction.card)
                    is not CardOutcome.VERIFIED
                ):
                    raise ScopeViolation(
                        "reader dependency requires a verified owner and a selected dirty target source/card"
                    )
            elif (
                correction.card not in exact_attempted_cards
                or correction.card not in self._dirty_target_cards()
            ):
                raise ScopeViolation(
                    "measurement correction must belong to a selected dirty card"
                )
            if correction.card not in self._admitted_iv_cards(
                correction.finding_identity or correction.adjudication
            ):
                raise EvidenceViolation(
                    "measurement correction requires the admitted IV for its exact card"
                )
            if correction.source not in self.target_findings:
                raise ScopeViolation(
                    "measurement correction must retain the target source requirement"
                )
        admission = ImplementationAttemptAdmission(
            guide=guide,
            delivery_round=self._spent_delivery_round + 1,
            attempted_cards=exact_attempted_cards,
            verification_feedback=self.pointers.verification_chain_head,
            round_bound=self._round_bound,
            measurement_corrections=corrections,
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
        card_sources: Mapping[str, frozenset[str]],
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
        self._admitted_card_sources = tuple(
            (card, card_sources[card]) for card in sorted(target_cards)
        )
        self._cycle_target_lineage = frozenset(
            self._cycle_target_lineage | target_findings
        )
        self.latest_measured_outcomes = {}
        self.cumulative_outcomes = {}
        self.open_target_ivs = {}
        self._latest_implementation = None
        self._last_verified_implementation_order = 0
        self._last_global_checks = None
        self._outcome_closing_head = None
        self._accepted_verification_report = None
        self._current_verification_rows = ()
        self._unchanged_scope = ()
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

    def _check_decision_closures(
        self,
        closures: tuple[TargetIVDecisionClosure, ...],
        *,
        allow_effects: bool = False,
    ) -> frozenset[str]:
        """Bind closures to held IVs and, at observations, queued effects."""

        closed = frozenset(row.ref for row in closures)
        effect_refs = frozenset(ref for ref in closed if "#EFF-" in ref)
        if effect_refs and not allow_effects:
            raise EvidenceViolation(
                "this decision-closure boundary accepts held target IVs only; "
                "EFF closures apply at record_iteration"
            )
        iv_refs = closed - effect_refs
        not_held = iv_refs - frozenset(self.open_target_ivs)
        if not_held:
            raise EvidenceViolation(
                "a decision closure must name a held target IV; not held: "
                + ", ".join(sorted(not_held))
            )
        if effect_refs:
            queued = frozenset(
                ref for batch in self.outcomes.effect_pending for ref in batch.refs
            )
            current = (
                frozenset(self.outcomes.current_effect.refs)
                if self.outcomes.current_kind == "effect"
                and self.outcomes.current_effect is not None
                else frozenset()
            )
            not_queued = effect_refs - queued
            if not_queued:
                raise EvidenceViolation(
                    "an EFF decision closure must name a queued effect; not queued: "
                    + ", ".join(sorted(not_queued))
                )
            running = effect_refs & current
            if running:
                raise EvidenceViolation(
                    "an EFF decision closure cannot close the currently running "
                    "outcome; refs: " + ", ".join(sorted(running))
                )
        role_paths = self._decision_role_paths()
        if any(row.decision_report in role_paths for row in closures):
            raise EvidenceViolation(
                "a decision report cannot also be a source, guide or delivery report"
            )
        return closed

    def _decision_role_paths(self) -> frozenset[str]:
        """Paths a decision report may not share: every role but another decision."""

        decisions = {row.decision_report for row in self._decision_closures.values()}
        decisions.update(
            report
            for row in self._card_closures.values()
            for _, report in row.discharges
        )
        return frozenset(
            self._active_artifact_role_paths() | (self._used_artifact_paths - decisions)
        )

    def _record_decision_closures(
        self, closures: tuple[TargetIVDecisionClosure, ...]
    ) -> None:
        closed = frozenset(row.ref for row in closures)
        self.open_target_ivs = {
            ref: cards
            for ref, cards in self.open_target_ivs.items()
            if ref not in closed
        }
        for row in closures:
            self._decision_closures[row.ref] = row
            self._remember_report_path(row.decision_report)
        closed_effects = frozenset(ref for ref in closed if "#EFF-" in ref)
        if closed_effects:
            pending = []
            for batch in self.outcomes.effect_pending:
                remaining = tuple(
                    ref for ref in batch.refs if ref not in closed_effects
                )
                if remaining:
                    pending.append(
                        EffectBatch(
                            branch_origin=batch.branch_origin,
                            source_report=batch.source_report,
                            refs=remaining,
                        )
                    )
            self.outcomes.effect_pending = pending
            self._sync_outcome_pointers()
            if self.phase is Phase.EFFECT_PLAN:
                if pending:
                    next_batch = pending[0]
                    self._replace_pointers(
                        work_source=next_batch.source_report,
                        effect_source=next_batch.source_report,
                        current_effect_source=next_batch.source_report,
                    )
                elif not self.outcomes.root_pending:
                    self.phase = Phase.OUTCOME

    def _check_card_closures(
        self, closures: tuple[DischargedCardClosure, ...], open_set: frozenset[str]
    ) -> None:
        """Bind exact card closures to the cards their decision word closes and O(n)."""

        outsiders = sorted(
            row.card for row in closures if row.card not in self.target_cards
        )
        if outsiders:
            raise EvidenceViolation(
                "a discharged-card closure must name a target card; not target: "
                + ", ".join(outsiders)
            )
        unsettled = sorted(
            row.card
            for row in closures
            if row.card in self._card_closures
            or self.cumulative_outcomes.get(row.card)
            not in CARD_CLOSURE_OUTCOMES[row.decision]
        )
        if unsettled:
            raise EvidenceViolation(
                "a discharged-card closure closes a card recorded partial or failed, "
                "once (blocked too, under a landed or rejected row); got "
                + ", ".join(unsettled)
            )
        findings = {finding for row in closures for finding, _ in row.discharges}
        targets = {_canonical_artifact_ref(ref) for ref in self.target_findings}
        if not findings <= targets:
            raise EvidenceViolation(
                "a discharged-card closure closes only target findings; got "
                + ", ".join(sorted(findings - targets))
            )
        still_open = findings & {_canonical_artifact_ref(ref) for ref in open_set}
        if still_open:
            raise EvidenceViolation(
                "a discharged-card closure applies only at the observation whose "
                "O(n) omits every finding it closes; still open: "
                + ", ".join(sorted(still_open))
            )
        role_paths = self._decision_role_paths()
        if any(
            report in role_paths for row in closures for _, report in row.discharges
        ):
            raise EvidenceViolation(
                "a decision report cannot also be a source, guide or delivery report"
            )

    def _record_card_closures(
        self, closures: tuple[DischargedCardClosure, ...]
    ) -> None:
        for row in closures:
            self._card_closures[row.card] = row
            for _, report in row.discharges:
                self._remember_report_path(report)

    def _cards_settled(self) -> bool:
        """Every target card is verified or closed by a discharged-card closure."""

        return all(
            self.cumulative_outcomes.get(card) is CardOutcome.VERIFIED
            or card in self._card_closures
            for card in self.target_cards
        )

    def _released_before(
        self,
        closures: tuple[TargetIVDecisionClosure, ...],
        transition: Callable[[], _Result],
    ) -> _Result:
        """Run ``transition`` with ``closures`` applied, undone if it refuses.

        A verification or replan written after the decision omits the IV, so the
        release must precede the transition that reads the held set; the
        transition's own refusal then leaves this machine exactly as it was.
        """

        saved = (
            dict(self.open_target_ivs),
            dict(self._below_floor_ivs),
            dict(self._decision_closures),
            self._pointers,
            set(self._terminal_report_paths),
            set(self._used_artifact_paths),
        )
        closed = frozenset(row.ref for row in closures)
        self._record_decision_closures(closures)
        remaining = self.pointers.target_open_refs - closed
        self._replace_pointers(target_open_refs=remaining, target_subset=remaining)
        try:
            return transition()
        except BaseException:
            (
                self.open_target_ivs,
                self._below_floor_ivs,
                self._decision_closures,
                self._pointers,
                self._terminal_report_paths,
                self._used_artifact_paths,
            ) = saved
            raise

    def record_iteration(
        self,
        snapshot: IterationSnapshot,
        *,
        entering_ref_accounting: tuple[EnteringRefAccounting, ...] = (),
        repair_cards: frozenset[str] = frozenset(),
        recurrence_refs: frozenset[str] = frozenset(),
        decision_closures: tuple[TargetIVDecisionClosure, ...] = (),
        outside_cycle_refs: frozenset[str] = frozenset(),
        card_closures: tuple[DischargedCardClosure, ...] = (),
    ) -> BlockedHandover | None:
        """Record one global ledger observation and apply automatic terminators.

        ``IterationSnapshot.iteration`` numbers observations of ``O(n)``.  It is
        deliberately independent from ``delivery_round``: all waves of one
        ``/start-impl`` attempt stay in its round, while a dirty repair → fresh
        verification attempt starts the next one.

        ``decision_closures`` releases held target refs at the first observation
        whose O(n) omits them, each through a committed operator decision. The
        ref stays in the cycle's lineage and leaves only the open target refs; it
        verifies no card and spends or refunds no round.

        ``outside_cycle_refs`` names entering refs the caller attributed to no
        part of this cycle, such as a finding of an unrelated report committed
        while the cycle runs. They stay in the global sets and are reported, never
        adopted: they owe no entering accounting and do not fire the scope gate.
        A ref of the cycle's target lineage, target subset, decision closures or
        any of its own sources, guides and reports can never be declared outside;
        every other entering ref keeps the exact accounting and the scope gate.

        ``card_closures`` takes a dirty target card out of the dirty set at the
        first observation whose O(n) omits every Source a committed decision row
        closed on it, so a chain whose only unverified cards are closed this way
        is clean. The card keeps its outcome and leaves every repair selection.
        """

        if self.phase in {Phase.BLOCKED, Phase.SUCCESS}:
            raise TransitionViolation(f"delivery is already terminal: {self.phase}")
        if self.pointers.pending_implementation_attempt is not None:
            raise TransitionViolation(
                "cannot record a ledger observation while an implementation attempt is pending"
            )
        exact_card_closures = _normalise_discharged_card_closures(
            card_closures, boundary="record_iteration card closures"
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
        exact_decision_closures = _normalise_target_iv_decision_closures(
            decision_closures,
            boundary="record_iteration decision closures",
        )
        exact_outside_refs = frozenset(
            _canonical_artifact_ref(ref)
            for ref in _normalise_ref_set(
                outside_cycle_refs,
                boundary="record_iteration",
                label="outside-cycle refs",
            )
        )
        decision_closed = self._check_decision_closures(
            exact_decision_closures, allow_effects=True
        )
        snapshot = self._require_next_snapshot(
            snapshot, decision_closed=decision_closed
        )
        # A target subset that names a held below-floor IV promotes it to target
        # work from this observation on; only an IV nobody targets stays held.
        promoted = snapshot.target_subset & frozenset(self._below_floor_ivs)
        below_floor = frozenset(self._below_floor_ivs) - promoted
        if exact_outside_refs - snapshot.entered:
            raise EvidenceViolation(
                "outside-cycle refs must be entering refs in this iteration"
            )
        own_artifacts = self._used_artifact_paths | self._active_artifact_role_paths()
        claimed = frozenset(
            ref
            for ref in exact_outside_refs
            if ref in snapshot.target_subset
            or ref in self._cycle_target_lineage
            or ref in self.target_findings
            or ref in self._decision_closures
            or ref in exact_recurrence_refs
            or ref.rpartition("#")[0] in own_artifacts
        )
        if claimed:
            raise ScopeViolation(
                "a ref of the cycle's own lineage cannot be declared outside it: "
                + ", ".join(sorted(claimed))
            )
        if decision_closed & snapshot.open_set:
            raise EvidenceViolation(
                "a decision closure applies only at the observation whose O(n) "
                "omits its target ref; still open: "
                + ", ".join(sorted(decision_closed & snapshot.open_set))
            )
        reentered = (snapshot.entered | snapshot.target_subset) & frozenset(
            self._decision_closures
        )
        if reentered:
            raise EvidenceViolation(
                "a target ref a committed operator decision closed cannot re-enter the "
                "target lineage: " + ", ".join(sorted(reentered))
            )
        accounting_refs = {item.ref for item in exact_entering_ref_accounting}
        if accounting_refs != set(snapshot.entered - exact_outside_refs):
            raise EvidenceViolation(
                "every globally entering ref requires exact subject/cycle/cost accounting"
            )
        if exact_recurrence_refs - snapshot.entered:
            raise EvidenceViolation(
                "recurrence refs must be entering refs in this iteration"
            )
        self._check_card_closures(exact_card_closures, snapshot.open_set)
        closed_cards = frozenset(self._card_closures) | {
            row.card for row in exact_card_closures
        }
        self._replace_pointers(
            repair_cards=exact_repair_cards - closed_cards,
            target_open_refs=snapshot.target_subset,
            global_open_set=snapshot.open_set,
            global_left=snapshot.left,
            global_entered=snapshot.entered,
            target_subset=snapshot.target_subset,
            entering_ref_accounting=exact_entering_ref_accounting,
            outside_entered=exact_outside_refs,
        )
        self._last_ledger_iteration = snapshot.iteration
        for ref in promoted:
            self.open_target_ivs[ref] = self._below_floor_ivs.pop(ref)
        self._cycle_target_lineage = frozenset(self._cycle_target_lineage | promoted)
        if promoted and self.phase is Phase.VERIFY_CLEAN:
            self.phase = Phase.VERIFY_DIRTY
        self._record_decision_closures(exact_decision_closures)
        self._record_card_closures(exact_card_closures)
        # An observed historical adjudication IV is cycle target lineage from the
        # moment it is target-open, so a stop before its replan still hands it over.
        self._cycle_target_lineage = frozenset(
            self._cycle_target_lineage | self._open_historical_ivs()
        )
        # An open historical IV keeps a verified chain dirty until a replan
        # cards it; an operator decision that removes it restores the clean
        # chain the last accepted verification measured.
        if self.phase is Phase.VERIFY_CLEAN and self._open_historical_ivs():
            self.phase = Phase.VERIFY_DIRTY
        elif (
            self.phase is Phase.VERIFY_DIRTY
            and self.pointers.verification_chain_head
            == self._accepted_verification_report
            and not self.open_target_ivs
            and not self._open_historical_ivs()
            and self._cards_settled()
        ):
            self.phase = Phase.VERIFY_CLEAN
        entered_legacy = (
            snapshot.entered - snapshot.target_subset - exact_outside_refs - below_floor
        )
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
        self,
        *,
        changed_declared_scope: frozenset[str] = frozenset(),
        parked_cards: tuple[ParkedDecisionCard, ...] = (),
    ) -> frozenset[str]:
        """Return the exact card set the next implementation attempt must cover.

        An initial attempt (no measured outcomes yet) still covers every
        target card by default, so guide size alone never lets a caller drop
        a planned card *silently*. A caller that explicitly names
        ``changed_declared_scope`` is not silent — it has declared exactly
        which cards this attempt covers — so that declared subset is honoured
        instead of the whole guide, letting one guide's cards be attempted
        across sequential initial attempts without a second lifecycle phase.
        A card ``parked_cards`` binds to its decision entry leaves the repair
        selection only; it stays a target and dirty, so it still blocks SUCCESS.
        """
        changed_declared_scope = _normalise_ref_set(
            changed_declared_scope,
            boundary="required_implementation_cards",
            label="changed declared scope",
            prefix="IMPL-",
        )
        active_recovery = self._global_gate_recovery_cards - frozenset(
            self._card_closures
        )
        if active_recovery:
            if parked_cards or (
                changed_declared_scope and changed_declared_scope != active_recovery
            ):
                raise ScopeViolation(
                    "global-gate resumption must re-evidence every unverified card"
                )
            return active_recovery
        parked = frozenset(row.card for row in _normalise_parked_cards(parked_cards))
        if parked - self.target_cards:
            raise ScopeViolation(
                "parked cards contain non-target cards: "
                + ", ".join(sorted(parked - self.target_cards))
            )
        if self._target_iv_replan_due():
            raise TransitionViolation(
                "an open target IV requires its replanned guide before repair "
                "selection, once no target card is dirty"
            )
        if not self.latest_measured_outcomes:
            outsiders = changed_declared_scope - self.target_cards
            if outsiders:
                raise ScopeViolation(
                    "declared-scope changes contain non-target cards: "
                    + ", ".join(sorted(outsiders))
                )
            return changed_declared_scope or self.target_cards
        return (
            select_repair_cards(
                target_cards=self.target_cards,
                latest_measured_outcomes=self.latest_measured_outcomes,
                changed_declared_scope=changed_declared_scope,
            )
            - parked
            - frozenset(self._card_closures)
        )

    def finish_not_read_recovery(self, *, evidence: NotReadRecoveryEvidence) -> None:
        """Consume one committed protected reading without spending a delivery round."""

        if (
            self.phase is not Phase.EFFECT_PLAN
            or self.outcomes.root_pending
            or self.outcomes.current_source is not None
            or not self.outcomes.effect_pending
            or self.pending_scoped_outcomes
        ):
            raise TransitionViolation(
                "not-read recovery requires the idle first effect batch after all roots"
            )
        if type(evidence) is not NotReadRecoveryEvidence:
            raise EvidenceViolation(
                "not-read recovery requires exact NotReadRecoveryEvidence"
            )
        evidence = replace(evidence)
        batch = self.outcomes.effect_pending[0]
        if (
            evidence.source_report != batch.source_report
            or evidence.exact_refs != frozenset(batch.refs)
        ):
            raise ScopeViolation(
                "not-read recovery must cover exactly the first queued batch"
            )
        if not evidence.exact_refs <= self.pointers.target_open_refs:
            raise EvidenceViolation("not-read recovery batch must still be open")
        self._require_fresh_artifact_path(
            evidence.report, kind="not-read recovery report"
        )
        if any(
            prior.owner == evidence.owner
            or prior.evidence_digest == evidence.evidence_digest
            for prior in self._not_read_recoveries.values()
        ):
            raise EvidenceViolation(
                "not-read recovery owner and evidence must be fresh"
            )
        remaining = tuple(
            ref for ref in batch.refs if ref not in evidence.achieved_refs
        )
        pending = list(self.outcomes.effect_pending[1:])
        if remaining:
            pending.insert(
                0, EffectBatch(batch.branch_origin, batch.source_report, remaining)
            )
        target_open = self.pointers.target_open_refs - evidence.achieved_refs
        changes: dict[str, Any] = {
            "effect_queue": tuple(pending),
            "target_open_refs": target_open,
            "global_open_set": self.pointers.global_open_set - evidence.achieved_refs,
            "global_left": evidence.achieved_refs,
            "global_entered": frozenset(),
            "target_subset": target_open,
            "entering_ref_accounting": (),
            "current_effect_source": pending[0].source_report if pending else None,
        }
        if pending:
            changes.update(
                work_source=pending[0].source_report,
                effect_source=pending[0].source_report,
            )
        next_pointers = replace(self.pointers, **changes)
        self._pointers = next_pointers
        self.outcomes.effect_pending = pending
        self._not_read_recoveries[evidence.report] = evidence
        self._remember_report_path(evidence.report)
        self.phase = Phase.EFFECT_PLAN if pending else Phase.OUTCOME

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
            card_sources=card_sources,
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
        decision_closures: tuple[TargetIVDecisionClosure, ...] = (),
    ) -> None:
        """Admit a replan; ``decision_closures`` releases held IVs it leaves uncarded.

        A committed operator decision that closed a held IV before this guide was
        written is why the guide does not card it; any other uncarded IV refuses.
        """

        exact_closures = _normalise_target_iv_decision_closures(
            decision_closures,
            boundary="accept_target_iv_guide decision closures",
        )
        if not exact_closures:
            return self._accept_target_iv_guide(
                evidence=evidence,
                target_cards=target_cards,
                invocation_interface_cards=invocation_interface_cards,
            )
        evidence = _normalise_target_iv_replan_evidence(
            evidence,
            boundary="accept_target_iv_guide",
        )
        carded = self._check_decision_closures(exact_closures) & frozenset().union(
            *evidence.card_sources.values()
        )
        if carded:
            raise EvidenceViolation(
                "a decision closure applies only to a held IV the replan leaves "
                "uncarded; carded: " + ", ".join(sorted(carded))
            )
        return self._released_before(
            exact_closures,
            lambda: self._accept_target_iv_guide(
                evidence=evidence,
                target_cards=target_cards,
                invocation_interface_cards=invocation_interface_cards,
            ),
        )

    def _accept_target_iv_guide(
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
        open_historical = self._open_historical_ivs()
        if self.phase is not Phase.VERIFY_DIRTY or not (
            self.open_target_ivs or open_historical
        ):
            raise TransitionViolation(
                "target IV guide requires a dirty verification with emitted target IVs"
            )
        dirty_cards = self._dirty_target_cards()
        if dirty_cards:
            # The replan moves the machine's single cursor to the new guide and
            # nothing returns it, so admitting one here would abandon these card
            # identities and their outcome history silently.  Ordering is the fix:
            # repair them on the current guide first, then replan.
            raise TransitionViolation(
                "repair the dirty cards on the current guide before this target IV "
                "replan; still dirty: " + ", ".join(sorted(dirty_cards))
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
        historical_rows = evidence.historical_target_ivs
        historical_ivs = frozenset(row.adjudication_iv for row in historical_rows)
        typed = (
            direct_origin is not None or carried is not None or recarried is not None
        )
        if typed and historical_ivs:
            raise ScopeViolation(
                "an open historical adjudication IV is carded only by the "
                "direct-only target-IV replan, never a typed provenance route"
            )
        # A typed route reads its exact shape without an open historical IV and
        # carries that IV forward uncarded; a later direct-only replan cards it.
        typed_open_refs = self.pointers.target_open_refs - open_historical
        if direct_origin is None and carried is None and recarried is None:
            # Preserve the original direct-only route exactly.  A current dirty
            # head remains its sole guide source and its IVs remain the sole
            # card sources and next target findings.  An open historical
            # adjudication IV joins them only through its typed provenance,
            # in its own card, and then closes like any other target finding.
            if historical_ivs != open_historical:
                raise ScopeViolation(
                    "a target-IV replan must card exactly the open historical "
                    "adjudication IVs through typed historical provenance; "
                    f"expected {sorted(open_historical)}, got {sorted(historical_ivs)}"
                )
            for row in historical_rows:
                if (
                    row.source.rpartition("#")[0] not in self.pointers.root_sources
                    or row.source in self.target_findings
                    or row.original_card in self.target_cards
                ):
                    raise ScopeViolation(
                        "historical target IV must preserve original Goal acceptance "
                        "outside the current cards and sources"
                    )
            if any(
                sources & historical_ivs and len(sources) != 1
                for sources in card_sources.values()
            ):
                raise EvidenceViolation(
                    "a card sourcing a historical adjudication IV must name only that IV"
                )
            retained = target_ivs | historical_ivs
            if evidence.source_reports != frozenset({chain_head}):
                raise EvidenceViolation(
                    "target IV guide sources must equal the exact dirty verification report"
                )
            carried_targets = frozenset(
                ref for ref in target_ivs if ref.rpartition("#")[0] != chain_head
            )
            # The head's carry table may predate a decision that closed one of
            # its refs; a decision closure has already released that IV.
            if (
                evidence.carried_target_ivs
                - frozenset(self._decision_closures)
                - frozenset(self._below_floor_ivs)  # a carried row held below the floor
                != carried_targets
            ):
                raise EvidenceViolation(
                    "target IV carry projection must equal the accepted original open IV refs"
                )
            pending_effect_refs = frozenset(
                ref for batch in self.outcomes.effect_pending for ref in batch.refs
            )
            direct_open_refs = self.pointers.target_open_refs - pending_effect_refs
            if direct_open_refs != retained:
                raise ScopeViolation(
                    "a direct-only target-IV replan requires its IVs to be the "
                    "only remaining target-open refs; retain prior refs through "
                    "typed direct-origin or carried provenance"
                )
            next_target_open_refs = retained | (
                self.pointers.target_open_refs & pending_effect_refs
            )
            if any(sources - retained for sources in card_sources.values()):
                raise EvidenceViolation(
                    "target IV replan card sources may name only current emitted target IV refs"
                )
            target_iv_sources = frozenset().union(
                *(card_sources[card] for card in target_cards)
            )
            if target_iv_sources != retained:
                raise EvidenceViolation(
                    "target IV replan target-card sources must cover every emitted target IV"
                )
            # The head's validated carry table projects the still-open original
            # identities. A repair round does not mint replacement IV sources.
            next_target_findings = retained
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
            if direct_origin.origin_op not in typed_open_refs:
                raise EvidenceViolation(
                    "direct-origin OP is not open in the current target subset"
                )
            exact_direct_origin_refs = frozenset(
                {direct_origin.direct_current_iv, direct_origin.origin_op}
            )
            if typed_open_refs != exact_direct_origin_refs:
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
            next_target_open_refs = exact_direct_origin_refs | open_historical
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
            if carried.carried_predecessor_iv not in typed_open_refs:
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
            if typed_open_refs not in {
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
            next_target_open_refs = exact_five_refs | open_historical
        if not target_ivs <= self.pointers.target_open_refs:
            raise EvidenceViolation(
                "target IV guide requires the fresh ledger target subset to contain every IV"
            )
        self._reset_for_replanned_guide(
            guide=guide,
            target_cards=target_cards,
            target_findings=next_target_findings,
            card_sources=card_sources,
            invocation_interface_cards=invocation_interface_cards,
            work_source=chain_head,
            target_open_refs=next_target_open_refs,
            global_open_set=self.pointers.global_open_set,
            effect_source=self.pointers.effect_source,
            current_effect_source=self.pointers.current_effect_source,
        )

    def _dirty_target_cards(self) -> frozenset[str]:
        """Target cards the optimistic union still counts as open work.

        Keyed on ``cumulative_outcomes`` rather than the latest measurement: the
        union is what decides whether a card is still open, and a card that was
        ever ``verified`` carries a later downgrade through its mandatory
        ``IV-nn`` row instead of through this set. A card a discharged-card
        closure closed is no longer open work either, whatever its outcome.
        """

        return frozenset(
            card
            for card in self.target_cards
            if (
                self.cumulative_outcomes.get(card) in REPAIRABLE_OUTCOMES
                or card in self._global_gate_recovery_cards
            )
            and card not in self._card_closures
        )

    def _open_historical_ivs(self) -> frozenset[str]:
        """Target-open IVs no verification emitted and no current card plans.

        An independently adjudicated historical reader IV enters the target
        subset through a ledger observation.  It names a card of an earlier
        guide, so it is carded by the next direct-only target-IV replan.  An IV
        of a verification report stays on its emitted and carried routes.
        """

        return frozenset(
            ref
            for ref in self.pointers.target_open_refs
            if ref.rpartition("#")[2].startswith("IV-")
            and "-verify-report-" not in PurePosixPath(ref.rpartition("#")[0]).name
            and ref not in self.open_target_ivs
            and ref not in self.target_findings
        )

    def _target_iv_replan_due(self) -> bool:
        """Whether only a target-IV replan may follow on the current guide.

        Dirty cards come first.  An emitted target IV requires its replan once
        no card is dirty; an open historical IV once every card is verified or
        discharge-closed. A global-gate act's recovery set is dirty work too: its
        cards carry no imported verdict, so the union cannot count them.
        """

        if self.open_target_ivs and not self._dirty_target_cards():
            return True
        return bool(self._open_historical_ivs()) and self._cards_settled()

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
        if self._target_iv_replan_due():
            raise TransitionViolation(
                "an open target IV requires its replanned guide before implementation "
                "evidence, once no target card is dirty"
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
        self._active_measurement_corrections = admission.measurement_corrections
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
        self._remember_report_path(evidence.report)

    def resume_global_gate(
        self, evidence: GlobalGateResumption
    ) -> DeliveryPhaseMachine:
        """Create a new repair driver while preserving this terminal object.

        One act continues one blocked report, never one guide, and spends the
        next existing delivery round under the bound. It imports no verdict,
        except that a ``kept_verdicts`` act (a quality gate declared after the
        stop) accepts the blocked report as an ordinary dirty verification.
        """
        if type(evidence) is not GlobalGateResumption:
            raise EvidenceViolation(
                "global-gate resumption requires exact GlobalGateResumption"
            )
        evidence = GlobalGateResumption(**vars(evidence))
        blocked = self._blocked_global_verification
        handover = self.blocked_handover
        implementation = self._latest_implementation
        if (
            self.phase is not Phase.BLOCKED
            or self.terminal_reason is not StopReason.GLOBAL_GATE
            or handover is None
            or blocked is None
            or implementation is None
        ):
            raise TransitionViolation(
                "global-gate resumption requires a post-admission GLOBAL_GATE stop"
            )
        if self._spent_delivery_round >= self._round_bound:
            raise EvidenceViolation(
                "global-gate resumption: the round bound is exhausted"
            )
        if (
            evidence.guide != self.pointers.current_guide
            or evidence.report != blocked.report
            or evidence.implementation_report != implementation.report
            or evidence.implementation_order != implementation.order
            or evidence.round_bound != self._round_bound
            or evidence.failed_global_checks != handover.failed_global_checks
            or blocked.report in self._global_gate_resumptions
            or any(
                evidence.decision == prior.decision
                for prior in self._global_gate_resumptions.values()
            )
        ):
            raise EvidenceViolation(
                "global-gate resumption is stale or differs from the exact blocked attempt"
            )
        resumed = copy.copy(self)
        for name, value in vars(self).items():
            if isinstance(value, (dict, list, set)):
                setattr(resumed, name, value.copy())
        resumed.outcomes = replace(
            self.outcomes,
            root_pending=list(self.outcomes.root_pending),
            effect_pending=list(self.outcomes.effect_pending),
        )
        resumed.phase = Phase.VERIFY_DIRTY
        resumed.terminal_reason = None
        resumed.blocked_handover = None
        resumed._terminal_owner = None
        resumed._sealed_terminal_attestation = None
        resumed._last_global_checks = None
        resumed._global_gate_resumptions[blocked.report] = evidence
        if evidence.kept_verdicts:
            # Every other check is reused; a fresh verification still runs all three.
            resumed.phase = Phase.VERIFY
            resumed._accept_verification(blocked, kept_blocked=True)
            if resumed.phase is not Phase.VERIFY_DIRTY:
                raise EvidenceViolation(
                    "kept verdicts need dirty work, so a fresh verification follows"
                )
            return resumed
        # The stop came before `_accept_verification`'s floor split, so the
        # blocked report's IV rows are classified here as it classifies them: below
        # the floor held, the rest target work. No verdict is imported, so no card
        # counts as downgraded (pragmatic v165 CR-01).
        blocked_ivs = {
            ref: cards
            for ref, cards in _normalise_iv_cards(
                blocked.target_open_ivs, blocked.holistic_ivs
            ).items()
            if ref not in resumed._decision_closures
        }
        below_floor = resumed._below_floor_iv_refs(
            blocked,
            blocked_ivs,
            set(),
            frozenset(resumed._below_floor_ivs),
            frozenset(resumed.open_target_ivs),
        )
        target_ivs = {
            ref: cards for ref, cards in blocked_ivs.items() if ref not in below_floor
        }
        resumed._below_floor_ivs.update({ref: blocked_ivs[ref] for ref in below_floor})
        resumed.open_target_ivs.update(target_ivs)
        resumed._cycle_target_lineage = frozenset(
            resumed._cycle_target_lineage | frozenset(target_ivs)
        )
        resumed._global_gate_recovery_cards = frozenset(
            card
            for card in resumed.target_cards
            if resumed.cumulative_outcomes.get(card) is not CardOutcome.VERIFIED
            and card not in resumed._card_closures
        )
        resumed._replace_pointers(
            verification_chain_head=blocked.report,
            repair_cards=resumed._global_gate_recovery_cards,
        )
        return resumed

    def recover_pre_admission_block(
        self, evidence: PreAdmissionBlockedEvidence
    ) -> None:
        """Route a verifier admission block into an exact same-guide repair.

        A verifier that cannot establish protected admission has no semantic
        verification result to accept.  Its immutable blocked report is still
        the exact feedback head for the repair mandated by ``start-impl``.

        The route serves a repair round exactly as it serves a guide's first
        verification.  What may never be re-classified is the report being
        routed, not the chain head that report would land on: a report that
        **is** the accepted verification-chain head is refused here, while a
        blocked report of the current latest implementation is already proven
        a new attempt by the guide, implementation, order, card-set and
        freshness checks below.  A repeat of a report this route already
        carried is refused as a stale artifact path, so it can never spend a
        second delivery round.
        """

        evidence = _normalise_pre_admission_blocked_evidence(
            evidence,
            boundary="recover_pre_admission_block",
        )
        if self.phase is not Phase.VERIFY or self._latest_implementation is None:
            raise TransitionViolation(
                "pre-admission recovery requires the current implementation VERIFY phase"
            )
        chain_head = self.pointers.verification_chain_head
        head_routed_by_this_recovery = chain_head in self._pre_admission_blocked_heads
        if evidence.report == chain_head and not head_routed_by_this_recovery:
            raise TransitionViolation(
                "pre-admission recovery cannot re-classify the accepted verification head"
            )
        implementation = self._latest_implementation
        if evidence.guide != self.pointers.current_guide:
            raise EvidenceViolation(
                "pre-admission blocked report belongs to another guide"
            )
        if (
            evidence.implementation_report != implementation.report
            or evidence.implementation_order != implementation.order
        ):
            raise EvidenceViolation(
                "pre-admission blocked report must name the exact latest implementation report"
            )
        if evidence.attempted_cards != implementation.attempted_cards:
            raise ScopeViolation(
                "pre-admission blocked repair must retain the exact attempted-card selection"
            )
        self._require_fresh_artifact_path(
            evidence.report,
            kind="pre-admission blocked evidence",
        )
        self.latest_measured_outcomes = dict.fromkeys(
            evidence.attempted_cards, CardOutcome.BLOCKED
        )
        self.open_target_ivs = {}
        self._replace_pointers(
            verification_chain_head=evidence.report,
            repair_cards=evidence.attempted_cards,
        )
        self._pre_admission_blocked_heads.add(evidence.report)
        self.phase = Phase.VERIFY_DIRTY
        self._remember_report_path(evidence.report)

    def accept_verification(
        self,
        evidence: VerificationEvidence,
        *,
        decision_closures: tuple[TargetIVDecisionClosure, ...] = (),
        unchanged_scope: tuple[UnchangedScopeEvidence, ...] = (),
        remeasurement: bool = False,
    ) -> BlockedHandover | None:
        """Accept a fresh verification; ``decision_closures`` covers its omissions.

        ``remeasurement`` re-measures the dirty chain head's own implementation
        report: no new attempt and no delivery round, the same checks otherwise.

        A held IV this verification does not carry is admissible only when a
        committed operator decision closed it before the verification ran.
        ``unchanged_scope`` names the cards it marks `not checked` that a scoped
        outcome may still measure while it is the current report.
        """

        exact_closures = _normalise_target_iv_decision_closures(
            decision_closures,
            boundary="accept_verification decision closures",
        )
        exact_unchanged = _normalise_unchanged_scope(
            unchanged_scope, boundary="accept_verification unchanged scope"
        )
        if not exact_closures:
            return self._accept_verification(evidence, exact_unchanged, remeasurement)
        evidence = _normalise_verification_evidence(
            evidence,
            boundary="accept_verification",
        )
        carried = self._check_decision_closures(exact_closures) & frozenset(
            evidence.target_open_ivs
        )
        if carried:
            raise EvidenceViolation(
                "a decision closure applies only to a held IV the verification "
                "omits; carried: " + ", ".join(sorted(carried))
            )
        return self._released_before(
            exact_closures,
            lambda: self._accept_verification(evidence, exact_unchanged, remeasurement),
        )

    def _accept_verification(
        self,
        evidence: VerificationEvidence,
        unchanged_scope: tuple[UnchangedScopeEvidence, ...] = (),
        remeasurement: bool = False,
        kept_blocked: bool = False,
    ) -> BlockedHandover | None:
        evidence = _normalise_verification_evidence(
            evidence,
            boundary="accept_verification",
        )
        expected = Phase.VERIFY_DIRTY if remeasurement else Phase.VERIFY
        if self.phase is not expected or self._latest_implementation is None:
            raise TransitionViolation(
                "verification requires a new accepted implementation report"
            )
        if self._target_iv_replan_due():
            raise TransitionViolation(
                "an open target IV requires its replanned guide before another "
                "verification, once no target card is dirty"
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
        if (
            evidence.implementation_order != self._last_verified_implementation_order
            if remeasurement
            else evidence.implementation_order
            <= self._last_verified_implementation_order
        ):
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
        if not kept_blocked:
            self._require_fresh_artifact_path(
                evidence.report, kind="verification evidence"
            )
        if evidence.global_checks.missing and not kept_blocked:
            self._blocked_global_verification = evidence
            handover = self.stop(
                StopReason.GLOBAL_GATE,
                triggering_evidence=(
                    "verification global checks incomplete: "
                    + ", ".join(evidence.global_checks.missing)
                ),
                failed_global_checks=evidence.global_checks.missing,
                next_action=(
                    "fix the failed global gates; continue only under a committed "
                    "operator Global-gate resumption act (round_close.py "
                    "observe/resume --global-gate-resumption)"
                ),
                route=HandoverRoute.GLOBAL_GATE_RESUMPTION,
            )
            self._remember_report_path(evidence.report)
            return handover
        outcomes = _normalise_outcomes(evidence.outcomes)
        check_violation = measurement_check_violation(
            self._active_measurement_corrections,
            outcomes,
            evidence.measurement_corrections_checked,
            evidence.measurement_dependencies_checked,
        )
        if check_violation is not None:
            raise EvidenceViolation(check_violation)
        target_open_ivs = _normalise_iv_cards(
            evidence.target_open_ivs, evidence.holistic_ivs
        )
        # A carry table written before an operator decision closed one of its
        # IVs still names it. The committed decision is the closure, so that
        # row neither reopens the IV nor accounts for a downgrade.
        decision_closed = frozenset(self._decision_closures)
        target_open_ivs = MappingProxyType(
            {
                ref: cards
                for ref, cards in target_open_ivs.items()
                if ref not in decision_closed
            }
        )
        if set(outcomes) != set(self.target_cards):
            raise ScopeViolation(
                "verification rows must cover every target card, using not checked to abstain"
            )
        selected = implementation.attempted_cards
        # A previously verified card whose declared scope this attempt changed
        # is re-measured beside the attempted set and keeps its real outcome;
        # dirty cards reach measurement only through the repair selection.
        remeasured = evidence.remeasured_cards
        invalid_remeasured = {
            card
            for card in remeasured
            if card in selected
            or card not in self.target_cards
            or self.cumulative_outcomes.get(card) is not CardOutcome.VERIFIED
        }
        if invalid_remeasured:
            raise ScopeViolation(
                "re-measured cards must be cumulatively verified target cards "
                f"outside the attempted selection; got {sorted(invalid_remeasured)}"
            )
        measured_scope = selected | remeasured
        selected_abstentions = {
            card for card in measured_scope if outcomes[card] is CardOutcome.NOT_CHECKED
        }
        measured_outside_selection = {
            card
            for card in self.target_cards - measured_scope
            if outcomes[card] is not CardOutcome.NOT_CHECKED
        }
        if selected_abstentions or measured_outside_selection:
            raise ScopeViolation(
                "selective verification must measure exactly the latest attempted "
                "cards plus the declared re-measured cards; "
                f"attempted={sorted(selected)}, re-measured={sorted(remeasured)}, "
                f"abstained selected={sorted(selected_abstentions)}, "
                f"measured unselected={sorted(measured_outside_selection)}"
            )
        # A carried IV keeps the classification of its original row, so one
        # held below the floor is checked where it was emitted, not again here.
        held_below_floor = frozenset(self._below_floor_ivs)
        for finding, cards in target_open_ivs.items():
            outsiders = cards - self.target_cards
            if outsiders and finding not in held_below_floor:
                raise ScopeViolation(
                    f"target IV {finding} names non-target cards: {sorted(outsiders)}"
                )
        entry_target_ivs = frozenset(self.open_target_ivs)
        if any(
            ref.rpartition("#")[0] != evidence.report
            for ref in evidence.holistic_ivs
            - entry_target_ivs
            - decision_closed
            - held_below_floor
        ):
            raise ScopeViolation(
                "new holistic IVs must belong to the exact verification report"
            )
        if entry_target_ivs:
            # The repair round admitted while cards are dirty must not empty the
            # IV set on its way out; that would lose the mandated replan, the
            # mirror image of the loss the replan-ordering refusal closes.  A
            # still-open IV is retained by its exact original ref. Historical
            # explicitly declared copies are reconciled by the artifact reader.
            dropped_target_ivs = entry_target_ivs - target_open_ivs.keys()
            if dropped_target_ivs:
                raise EvidenceViolation(
                    "a repair verification must carry every target IV open on entry, "
                    "by its exact original ref; "
                    f"missing {sorted(dropped_target_ivs)}"
                )
            if any(
                target_open_ivs[ref] != self.open_target_ivs[ref]
                for ref in entry_target_ivs
            ):
                raise EvidenceViolation(
                    "a carried target IV must retain its exact original card binding"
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
        below_floor = {
            ref: target_open_ivs[ref]
            for ref in self._below_floor_iv_refs(
                evidence,
                target_open_ivs,
                downgraded,
                held_below_floor,
                entry_target_ivs,
            )
        }
        target_open_ivs = MappingProxyType(
            {
                ref: cards
                for ref, cards in target_open_ivs.items()
                if ref not in below_floor
            }
        )
        if any(
            row.verification_report != evidence.report
            or outcomes.get(row.card) is not CardOutcome.NOT_CHECKED
            or self.cumulative_outcomes.get(row.card) is not CardOutcome.VERIFIED
            for row in unchanged_scope
        ):
            raise EvidenceViolation(
                "unchanged-scope evidence must name cumulatively verified cards this "
                "verification marks not checked"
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
        self._below_floor_ivs.update(below_floor)
        for ref in target_open_ivs:  # a downgrade made a held row target work
            self._below_floor_ivs.pop(ref, None)
        self._cycle_target_lineage = frozenset(
            self._cycle_target_lineage | frozenset(target_open_ivs)
        )
        self._last_verified_implementation_order = evidence.implementation_order
        self._last_global_checks = evidence.global_checks
        self._accepted_verification_report = evidence.report
        self._global_gate_recovery_cards = frozenset()
        self._current_verification_rows = tuple(sorted(outcomes.items()))
        self._unchanged_scope = unchanged_scope
        self._replace_pointers(verification_chain_head=evidence.report)
        self.phase = (
            Phase.VERIFY_CLEAN
            if self._cards_settled()
            and not self.open_target_ivs
            and not self._open_historical_ivs()
            else Phase.VERIFY_DIRTY
        )
        self._remember_report_path(evidence.report)
        return None

    def _below_floor_iv_refs(
        self,
        evidence: VerificationEvidence,
        iv_cards: Mapping[str, frozenset[str]],
        downgraded: set[str],
        held_below_floor: frozenset[str],
        entry_target_ivs: frozenset[str],
    ) -> frozenset[str]:
        """The verification's IVs below the stored floor, as fresh CRs are filtered.

        The oracle, never the caller, derives the target subset: every IV at or
        above ``PhasePointers.severity_floor`` plus every IV naming a card this
        verification downgrades, whose regression only that IV carries. A carried
        IV keeps its original classification. With no stored floor, or with no
        typed severity rows, every IV stays target work.
        """

        floor = self.pointers.severity_floor
        if floor is None:
            return frozenset()
        severities = {row.ref: row.severity for row in evidence.iv_severities}
        return frozenset(
            ref
            for ref, cards in iv_cards.items()
            if not cards & downgraded
            and (
                ref in held_below_floor
                or (
                    ref not in entry_target_ivs
                    and ref in severities
                    and SEVERITY_RANK[severities[ref]] > SEVERITY_FLOOR_RANK[floor]
                )
            )
        )

    @property
    def below_floor_ivs(self) -> frozenset[str]:
        """IVs held below the severity floor: globally open, never target work."""

        return frozenset(self._below_floor_ivs)

    def _admitted_iv_cards(self, ref: str) -> frozenset[str]:
        """The cards an IV of the admitted chain names, target work or held below the floor.

        The floor decides what owes a replan or a carry, never which adjudication
        may correct a dirty card's reader: `measurement-repair` admits a
        below-floor `Probe defect`, so the repair it prescribes is admitted here
        too, and the IV stays held below the floor (pragmatic v162 CR-01).
        """

        return self.open_target_ivs.get(ref) or self._below_floor_ivs.get(
            ref, frozenset()
        )

    @property
    def unchanged_scope_cards(self) -> frozenset[str]:
        """`not checked` cards of the current report a scoped outcome may measure."""

        return frozenset(row.card for row in self._unchanged_scope)

    @property
    def pending_scoped_outcomes(self) -> tuple[ScopedOutcomeAdmission, ...]:
        return tuple(
            _normalise_scoped_admission(row)
            for report, row in self._scoped_admissions.items()
            if report not in self._scoped_results
        )

    @property
    def scoped_outcomes(self) -> tuple[ScopedOutcomeEvidence, ...]:
        return tuple(
            replace(self._scoped_results[report])
            for report in self._scoped_admissions
            if report in self._scoped_results
        )

    @property
    def current_closing_scope(self) -> ClosingOutcomeScope | None:
        scope = self._current_closing_scope
        return (
            replace(scope, reused=tuple(replace(row) for row in scope.reused))
            if scope is not None
            else None
        )

    def begin_scoped_outcome(
        self,
        *,
        source_report: str,
        verification_report: str,
        measurement_commit: str,
        outcome_report: str,
        finding_refs: frozenset[str],
        card_sources: Mapping[str, frozenset[str]],
    ) -> ScopedOutcomeAdmission:
        if self.phase in {Phase.BLOCKED, Phase.SUCCESS, Phase.OUTCOME}:
            raise TransitionViolation(f"cannot begin scoped outcome from {self.phase}")
        _exact_markdown_path(
            verification_report, kind="scoped verification", marker="-verify-report-"
        )
        if (
            self._accepted_verification_report is None
            or verification_report != self._accepted_verification_report
            or verification_report != self.pointers.verification_chain_head
        ):
            raise EvidenceViolation(
                "scoped outcome requires the current accepted verification report"
            )
        sources = _normalise_card_source_mapping(
            card_sources, boundary="scoped outcome"
        )
        if set(sources) != set(self.target_cards):
            missing = sorted(self.target_cards - set(sources))
            raise EvidenceViolation(
                f"scoped mapping must cover every target card; missing {missing}"
            )
        # Typed replans admit complete provenance, which can exceed selectable targets.
        # Freeze their target-card rows independently of later caller-owned evidence.
        if self._admitted_card_sources is not None:
            if tuple(sorted(sources.items())) != self._admitted_card_sources:
                raise EvidenceViolation(
                    "scoped card provenance contradicts the admitted guide mapping"
                )
        elif (
            frozenset(ref for refs in sources.values() for ref in refs)
            != self.target_findings
        ):
            raise ScopeViolation(
                "scoped mapping must cover exactly the current target findings"
            )
        if any(
            row.card_sources != tuple(sorted(sources.items()))
            for row in self._scoped_admissions.values()
            if {card for card, _ in row.card_sources} == set(self.target_cards)
        ):
            raise EvidenceViolation(
                "scoped card provenance contradicts the admitted guide mapping"
            )
        admission = ScopedOutcomeAdmission(
            source_report=source_report,
            verification_report=verification_report,
            measurement_commit=measurement_commit,
            outcome_report=outcome_report,
            finding_refs=finding_refs,
            card_sources=tuple(sources.items()),
            verification_rows=self._current_verification_rows,
            unchanged_scope=self._unchanged_scope,
        )
        if not admission.finding_refs <= self.target_findings:
            raise ScopeViolation(
                "scoped selections must belong to current target findings"
            )
        self._require_fresh_artifact_path(outcome_report, kind="scoped outcome report")
        self._scoped_admissions[outcome_report] = admission
        self._remember_artifact_path(outcome_report)
        return _normalise_scoped_admission(admission)

    def finish_scoped_outcome(
        self,
        *,
        admission: ScopedOutcomeAdmission,
        measured_refs: frozenset[str],
        achieved_refs: frozenset[str],
        emitted_effect_refs: tuple[str, ...] = (),
        entering_ref_accounting: tuple[EnteringRefAccounting, ...] = (),
    ) -> ScopedOutcomeEvidence:
        if self.phase in {Phase.BLOCKED, Phase.SUCCESS}:
            raise TransitionViolation(f"delivery is already terminal: {self.phase}")
        admission = _normalise_scoped_admission(admission)
        report = admission.outcome_report
        if (
            self._scoped_admissions.get(report) != admission
            or report in self._scoped_results
        ):
            raise EvidenceViolation(
                "scoped finish requires its exact pending admission"
            )
        result = ScopedOutcomeEvidence(admission, measured_refs, achieved_refs)
        if type(emitted_effect_refs) is not tuple:
            raise EvidenceViolation("emitted effect refs must be an exact tuple")
        refs = tuple(_exact_ref(ref, prefix="EFF-") for ref in emitted_effect_refs)
        if len(set(refs)) != len(refs):
            raise EvidenceViolation("emitted effect refs must be duplicate-free")
        if any(ref.rpartition("#")[0] != report for ref in refs):
            raise EvidenceViolation(
                "every emitted EFF ref must belong to its exact outcome report"
            )
        accounting = _normalise_entering_ref_accounting(
            entering_ref_accounting, boundary="scoped finish entering-ref accounting"
        )
        new_refs = frozenset(refs)
        next_pointers = replace(
            self.pointers,
            global_open_set=self.pointers.global_open_set | new_refs,
            global_left=frozenset(),
            global_entered=new_refs,
            entering_ref_accounting=accounting,
        )
        self._pointers = next_pointers
        self._scoped_results[report] = result
        self._remember_report_path(report)
        return replace(result)

    def _closing_scope(
        self, source: str, changes: tuple[ScopedScopeChange, ...]
    ) -> ClosingOutcomeScope:
        if type(changes) is not tuple or any(
            type(row) is not ScopedScopeChange for row in changes
        ):
            raise EvidenceViolation(
                "closing scope changes require exact ScopedScopeChange rows"
            )
        exact_changes = tuple(replace(row) for row in changes)
        facts = {row.outcome_report: row for row in exact_changes}
        if len(facts) != len(changes):
            raise EvidenceViolation("closing scope changes contain duplicate reports")
        roots = frozenset(
            ref
            for ref in self._cycle_target_lineage
            if ref.rpartition("#")[0] == source
        )
        latest = {
            ref: result
            for result in self.scoped_outcomes
            for ref in result.measured_refs & roots
        }
        achieved = {ref: row for ref, row in latest.items() if ref in row.achieved_refs}
        required_reports = {row.admission.outcome_report for row in achieved.values()}
        if set(facts) != required_reports:
            raise EvidenceViolation(
                "closing requires exact scope-change baseline facts for scoped achievements; "
                f"expected {sorted(required_reports)}"
            )
        reused = []
        for ref, result in sorted(achieved.items()):
            admission = result.admission
            fact = facts[admission.outcome_report]
            if (
                fact.measurement_commit != admission.measurement_commit
                or fact.closing_verification_report
                != self.pointers.verification_chain_head
            ):
                raise EvidenceViolation(
                    "closing scope changes must bind the named measurement commit and current verification"
                )
            cards = frozenset(card for card, _ in admission.card_sources)
            changed = select_repair_cards(
                target_cards=cards,
                latest_measured_outcomes=dict(admission.verification_rows),
                changed_declared_scope=fact.changed_declared_scope,
            )
            own_cards = frozenset(
                card for card, refs in admission.card_sources if ref in refs
            )
            if not own_cards & changed:
                reused.append(
                    ScopedAchievement(
                        ref,
                        own_cards,
                        admission.outcome_report,
                        admission.verification_report,
                        admission.measurement_commit,
                    )
                )
        return ClosingOutcomeScope(
            source,
            cast(str, self.pointers.verification_chain_head),
            roots - {row.finding_ref for row in reused},
            tuple(reused),
        )

    def enter_outcome(self) -> None:
        if self.pending_scoped_outcomes:
            raise TransitionViolation(
                "join pending scoped measurements before closing outcome"
            )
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
        if not self._cards_settled():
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

    def begin_next_outcome(
        self,
        closing_verification_chain_head: str,
        *,
        scope_changes: tuple[ScopedScopeChange, ...] = (),
    ) -> str:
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
        if (
            self._outcome_closing_head is not None
            and closing_verification_chain_head != self._outcome_closing_head
        ):
            raise EvidenceViolation(
                "all original root outcomes must share one closing chain head"
            )
        scope = None
        if self._scoped_admissions or scope_changes:
            if self.outcomes.current_source is not None or self.outcomes.empty:
                raise TransitionViolation(
                    "closing requires the next idle outcome source"
                )
            next_source = (
                self.outcomes.root_pending[0]
                if self.outcomes.root_pending
                else self.outcomes.effect_pending[0].source_report
            )
            scope = self._closing_scope(next_source, scope_changes)
        source = self.outcomes.begin_next()
        self._outcome_closing_head = closing_verification_chain_head
        self._current_closing_scope = scope
        self._sync_outcome_pointers()
        return source

    def finish_outcome(
        self,
        *,
        outcome_report: str,
        emitted_effect_refs: tuple[str, ...],
        entering_ref_accounting: tuple[EnteringRefAccounting, ...] = (),
        measured_refs: frozenset[str] | None = None,
    ) -> None:
        if self.phase in {Phase.BLOCKED, Phase.SUCCESS}:
            raise TransitionViolation(f"delivery is already terminal: {self.phase}")
        if self.outcomes.current_source is None:
            raise TransitionViolation("no outcome is currently running")
        scope = self._current_closing_scope
        if scope is not None:
            measured = _normalise_ref_set(
                measured_refs, boundary="closing outcome", label="measured findings"
            )
            if measured != scope.fresh_refs:
                raise ScopeViolation(
                    "closing must measure exactly the fresh findings and retain reused achievements"
                )
        covered = frozenset(
            ref
            for ref in self._cycle_target_lineage
            if ref.rpartition("#")[0] == self.outcomes.current_source
        )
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
        self._cycle_target_lineage = frozenset(
            self._cycle_target_lineage | new_effect_refs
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
        self._remember_report_path(exact_outcome_report)
        self._closing_covered_refs |= covered
        self._current_closing_scope = None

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
                self._cycle_target_lineage = frozenset(
                    self._cycle_target_lineage | exact_targets
                )
                handover = self.stop(
                    StopReason.SCOPE_GATE,
                    triggering_evidence=(
                        f"entered({snapshot.iteration}) outside the exact full "
                        "re-audit report: " + ", ".join(sorted(unexpected))
                    ),
                    next_action="operator must explicitly approve a new scoped run",
                )
                self._remember_report_path(exact_report)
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
            self._cycle_target_lineage = frozenset(
                self._cycle_target_lineage | exact_targets
            )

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
            self._remember_report_path(exact_report)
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
            self._remember_report_path(exact_report)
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
            self._remember_report_path(exact_report)
            return handover
        commit_snapshot()

        if not exact_targets:
            self._current_audit_report = exact_report
            self._current_audit_version = report_version
            self.closing_reaudit_report = exact_report
            self.declare_success()
            self._remember_report_path(exact_report)
            return None

        assert exact_guide is not None

        self.target_cards = exact_cards
        self.target_findings = exact_targets
        self._admitted_card_sources = tuple(sorted(normalised_sources.items()))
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
        self._remember_report_path(exact_report)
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
        route: HandoverRoute | None = None,
    ) -> BlockedHandover:
        if self.phase in {Phase.BLOCKED, Phase.SUCCESS}:
            raise TransitionViolation(f"delivery is already terminal: {self.phase}")
        self._replace_pointers()
        # Validate the handover before any terminal mutation, so a refused
        # handover never leaves a half-terminal machine.
        handover = BlockedHandover(
            stop_reason=reason,
            phase_at_stop=self.phase,
            snapshot=self.pointers,
            triggering_evidence=triggering_evidence,
            failed_global_checks=failed_global_checks,
            cycle_target_refs=self.terminal_target_lineage,
            unresolved_target_refs=self.pointers.target_open_refs,
            next_action=next_action,
            route=route,
        )
        self.terminal_reason = reason
        self.phase = Phase.BLOCKED
        self.blocked_handover = handover
        return self.blocked_handover

    def declare_success(self) -> None:
        if self.pending_scoped_outcomes:
            raise TransitionViolation(
                "success requires joining pending scoped measurements"
            )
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
        if self._scoped_admissions:
            required = frozenset(
                ref
                for ref in self._cycle_target_lineage
                if ref.rpartition("#")[0] in self.pointers.root_sources
            )
            if not required <= self._closing_covered_refs:
                raise TransitionViolation(
                    "success requires closing coverage of every original-root finding"
                )
        if self._last_global_checks is None:
            raise EvidenceViolation("success requires completed global checks")
        self._last_global_checks.require_complete()
        self.phase = Phase.SUCCESS

    def admit_terminal_owner(self, owner: ProtectedPhaseOwner) -> None:
        """Admit the one protected verdict owner after the machine is terminal."""

        if self.phase not in {Phase.SUCCESS, Phase.BLOCKED}:
            raise TransitionViolation(
                "terminal owner admission requires a SUCCESS or BLOCKED phase"
            )
        if self._terminal_owner is not None:
            raise TransitionViolation(
                "terminal owner admission is one-shot for this phase machine"
            )
        exact_owner = _normalise_protected_phase_owner(owner)
        if (
            exact_owner.goal_doc != self._terminal_context.goal_doc
            or exact_owner.start_profile != self._terminal_context.start_profile
        ):
            raise EvidenceViolation(
                "terminal owner must equal the package Goal and start profile"
            )
        self._terminal_owner = exact_owner

    def mint_terminal_attestation(
        self,
        evidence: TerminalAttestationEvidence,
    ) -> TerminalAttestation:
        """Mint frozen v1 evidence only from this machine's terminal truth."""

        if self.phase not in {Phase.SUCCESS, Phase.BLOCKED}:
            raise TransitionViolation(
                "terminal attestation requires a SUCCESS or BLOCKED phase"
            )
        if self._terminal_owner is None:
            raise EvidenceViolation(
                "terminal attestation requires one admitted protected phase owner"
            )
        exact = _normalise_terminal_attestation_evidence(evidence)
        if exact.owner != self._terminal_owner:
            raise EvidenceViolation(
                "terminal attestation owner must equal the admitted protected phase owner"
            )
        if exact.package_context != self._terminal_context:
            raise EvidenceViolation(
                "terminal attestation package context must equal the phase-machine package truth"
            )
        if self._sealed_terminal_attestation is not None:
            if exact == self._sealed_terminal_attestation.evidence:
                return self._sealed_terminal_attestation
            raise EvidenceViolation(
                "terminal attestation is already sealed with different evidence"
            )
        if exact.target_refs != self._cycle_target_lineage:
            raise ScopeViolation(
                "terminal cycle-wide target proof must equal the phase-machine lineage"
            )
        if exact.target_open_refs != self.pointers.target_open_refs:
            raise ScopeViolation(
                "terminal open-target proof must equal the phase machine snapshot"
            )

        known_reports = set(self._terminal_report_paths)
        supplied_reports = {report.path for report in exact.reports}
        if supplied_reports != known_reports:
            raise EvidenceViolation(
                "terminal report digests must equal the exact phase-machine report set; "
                f"missing={sorted(known_reports - supplied_reports)}, "
                f"extra={sorted(supplied_reports - known_reports)}"
            )

        gate_results = {result.name: result.passed for result in exact.global_gates}
        if self.phase is Phase.SUCCESS:
            if exact.target_open_refs:
                raise ScopeViolation(
                    "a SUCCESS terminal attestation cannot contain open target refs"
                )
            failed_criteria = tuple(
                result.identifier
                for result in exact.business_criteria
                if not result.passed
            )
            if failed_criteria:
                raise EvidenceViolation(
                    "a SUCCESS terminal attestation requires every BC to pass: "
                    + ", ".join(failed_criteria)
                )
            if not all(gate_results.values()):
                raise EvidenceViolation(
                    "a SUCCESS terminal attestation requires every global gate to pass"
                )
            if self._last_global_checks is None:
                raise EvidenceViolation(
                    "a SUCCESS terminal attestation requires machine global checks"
                )
            machine_gates = {
                "full regression": self._last_global_checks.full_regression,
                "quality gates": self._last_global_checks.quality_gates,
                "holistic audit": self._last_global_checks.holistic_audit,
            }
            if gate_results != machine_gates:
                raise EvidenceViolation(
                    "terminal global-gate results disagree with the phase machine"
                )
            stop_reason = None
        else:
            if self.terminal_reason is None or self.blocked_handover is None:
                raise TransitionViolation(
                    "a BLOCKED terminal attestation requires the exact blocked handover"
                )
            if exact.target_refs != self.blocked_handover.cycle_target_refs:
                raise ScopeViolation(
                    "BLOCKED terminal target proof must equal the handover cycle lineage"
                )
            if exact.target_open_refs != self.blocked_handover.unresolved_target_refs:
                raise ScopeViolation(
                    "BLOCKED terminal target proof must equal the handover unresolved refs"
                )
            failed_names = frozenset(self.blocked_handover.failed_global_checks)
            if not failed_names <= frozenset(TERMINAL_GLOBAL_GATE_NAMES):
                raise EvidenceViolation(
                    "blocked handover names a non-canonical failed global gate"
                )
            if any(gate_results[name] for name in failed_names):
                raise EvidenceViolation(
                    "BLOCKED terminal gate results contradict the handover failures"
                )
            if self._last_global_checks is not None:
                machine_gates = {
                    "full regression": self._last_global_checks.full_regression,
                    "quality gates": self._last_global_checks.quality_gates,
                    "holistic audit": self._last_global_checks.holistic_audit,
                }
                if gate_results != machine_gates:
                    raise EvidenceViolation(
                        "terminal global-gate results disagree with the phase machine"
                    )
            stop_reason = self.terminal_reason

        attestation = TerminalAttestation._mint(
            state=self.phase,
            stop_reason=stop_reason,
            evidence=exact,
            mint_authority=_TERMINAL_ATTESTATION_MINT_SEAL,
        )
        self._sealed_terminal_attestation = attestation
        return attestation


class PlannedStepKind(StrEnum):
    """The four transitions one plan spanning several admissions can declare."""

    BEGIN_IMPLEMENTATION_ATTEMPT = "begin_implementation_attempt"
    ACCEPT_IMPLEMENTATION = "accept_implementation"
    ACCEPT_VERIFICATION = "accept_verification"
    ACCEPT_TARGET_IV_GUIDE = "accept_target_iv_guide"


_PLANNED_STEP_EVIDENCE: Mapping[PlannedStepKind, type[object]] = MappingProxyType(
    {
        PlannedStepKind.ACCEPT_IMPLEMENTATION: ImplementationEvidence,
        PlannedStepKind.ACCEPT_VERIFICATION: VerificationEvidence,
        PlannedStepKind.ACCEPT_TARGET_IV_GUIDE: TargetIVReplanEvidence,
    }
)


@dataclass(frozen=True)
class PlannedStep:
    """One declared command of a proposed sequence, with that command's arguments.

    The payload is the transition's own evidence class — an
    ``ImplementationEvidence``, a ``VerificationEvidence``, or a
    ``TargetIVReplanEvidence`` — so a declared sequence introduces no second
    schema and nothing reads it after the replay returns.  Only
    ``begin_implementation_attempt``, which has no evidence class, carries the
    loose ``guide``/``attempted_cards``/``changed_declared_scope`` fields, and
    only ``accept_target_iv_guide`` carries the two card sets that transition
    takes beside its evidence.
    """

    kind: PlannedStepKind
    guide: str | None = None
    attempted_cards: frozenset[str] | set[str] | tuple[str, ...] = frozenset()
    changed_declared_scope: frozenset[str] | set[str] | tuple[str, ...] = frozenset()
    evidence: (
        ImplementationEvidence | VerificationEvidence | TargetIVReplanEvidence | None
    ) = None
    target_cards: frozenset[str] | set[str] | tuple[str, ...] = frozenset()
    invocation_interface_cards: frozenset[str] | set[str] | tuple[str, ...] = (
        frozenset()
    )

    def __post_init__(self) -> None:
        if type(self.kind) is not PlannedStepKind:
            raise EvidenceViolation(
                "planned step kind must be an exact PlannedStepKind"
            )
        if self.kind is PlannedStepKind.BEGIN_IMPLEMENTATION_ATTEMPT:
            if self.evidence is not None:
                raise EvidenceViolation(
                    "a begin_implementation_attempt step carries no evidence class"
                )
            if type(self.guide) is not str:
                raise EvidenceViolation(
                    "a begin_implementation_attempt step must name its exact guide"
                )
            self._require_no_replan_cards()
            return
        if self.guide is not None:
            raise EvidenceViolation(
                f"a {self.kind} step takes its guide from its evidence payload"
            )
        if self.attempted_cards or self.changed_declared_scope:
            raise EvidenceViolation(f"a {self.kind} step takes no loose attempt fields")
        expected = _PLANNED_STEP_EVIDENCE[self.kind]
        if type(self.evidence) is not expected:
            raise EvidenceViolation(
                f"a {self.kind} step requires exact {expected.__name__}"
            )
        if self.kind is not PlannedStepKind.ACCEPT_TARGET_IV_GUIDE:
            self._require_no_replan_cards()

    def _require_no_replan_cards(self) -> None:
        if self.target_cards or self.invocation_interface_cards:
            raise EvidenceViolation(
                f"a {self.kind} step takes no target-IV replan card sets"
            )


@dataclass(frozen=True)
class PlanDryRunRefusal:
    """Why one declared step would be refused, and which step it is.

    ``message`` is carried verbatim: ``str(error)`` for a contract violation, and
    the ``BlockedHandover``'s own ``triggering_evidence`` for the round-bound
    stop, which is a legal terminal transition rather than an exception.
    """

    step_index: int
    kind: PlannedStepKind
    message: str
    violation: str | None = None
    stop_reason: StopReason | None = None

    def __post_init__(self) -> None:
        if type(self.step_index) is not int or self.step_index < 0:
            raise EvidenceViolation(
                "plan dry-run refusal needs a zero-based step index"
            )
        if type(self.kind) is not PlannedStepKind:
            raise EvidenceViolation("plan dry-run refusal needs an exact step kind")
        if type(self.message) is not str or not self.message.strip():
            raise EvidenceViolation("plan dry-run refusal needs the refusal text")
        if (self.violation is None) == (self.stop_reason is None):
            raise EvidenceViolation(
                "plan dry-run refusal names either one contract violation class "
                "or one stop reason, never both and never neither"
            )

    @property
    def triggering_evidence(self) -> str | None:
        """The handover's own evidence text, or ``None`` for a violation."""

        return self.message if self.stop_reason is not None else None

    def render(self) -> str:
        cause = self.violation if self.violation is not None else str(self.stop_reason)
        return f"step {self.step_index} {self.kind} refused by {cause}: {self.message}"


def _apply_planned_step(
    machine: DeliveryPhaseMachine, step: PlannedStep
) -> BlockedHandover | None:
    """Route one declared step onto the transition it names."""

    if step.kind is PlannedStepKind.BEGIN_IMPLEMENTATION_ATTEMPT:
        return machine.begin_implementation_attempt(
            guide=cast(str, step.guide),
            attempted_cards=cast("frozenset[str]", step.attempted_cards),
            changed_declared_scope=cast("frozenset[str]", step.changed_declared_scope),
        )
    if step.kind is PlannedStepKind.ACCEPT_IMPLEMENTATION:
        machine.accept_implementation(cast(ImplementationEvidence, step.evidence))
        return None
    if step.kind is PlannedStepKind.ACCEPT_VERIFICATION:
        return machine.accept_verification(cast(VerificationEvidence, step.evidence))
    machine.accept_target_iv_guide(
        evidence=cast(TargetIVReplanEvidence, step.evidence),
        target_cards=cast("frozenset[str]", step.target_cards),
        invocation_interface_cards=cast(
            "frozenset[str]", step.invocation_interface_cards
        ),
    )
    return None


def dry_run_planned_sequence(
    *,
    machine: DeliveryPhaseMachine,
    steps: tuple[PlannedStep, ...],
) -> PlanDryRunRefusal | None:
    """Replay one proposed multi-admission sequence before its artifacts exist.

    The replay is in memory and touches nothing: this module opens no path, so a
    prospective report path that names no file on disk replays exactly like a
    committed one.

    Ownership: the function mutates ``machine`` exactly as a real run would and
    takes ownership of it, so the caller must hand it a throwaway built for this
    replay.  Cloning is not the escape: a declared step's evidence normalises its
    mappings to ``MappingProxyType``, and ``copy.deepcopy`` of one raises
    ``TypeError: cannot pickle 'mappingproxy' object``, so the plan cannot be
    duplicated per replay either.  Ownership is stated, not enforced.

    There is no parameter for a verification-chain head, a spent delivery round,
    a prior outcome, or an open IV: every starting state still arrives through
    ``DeliveryPhaseMachine.__init__`` and its ``PhasePointers``, so whatever
    those refuse a dry run refuses identically.

    Returns ``None`` for an admissible sequence, and the first step's exact
    refusal otherwise.  Replay stops at that step and applies no later one; a
    ``ContractViolation`` is never propagated to the caller, because the value
    here is the exact refusal text and a caller forced to catch exceptions will
    eventually catch them too broadly.  An admissible replay proves the sequence
    is admissible, not that the planned work is right.
    """

    if type(machine) is not DeliveryPhaseMachine:
        raise TypeError("dry_run_planned_sequence needs one exact DeliveryPhaseMachine")
    if type(steps) is not tuple:
        raise TypeError("dry_run_planned_sequence steps must be an exact tuple")
    for index, step in enumerate(steps):
        if type(step) is not PlannedStep:
            raise TypeError(
                f"dry_run_planned_sequence step {index} must be an exact PlannedStep"
            )
    for index, step in enumerate(steps):
        try:
            handover = _apply_planned_step(machine, step)
        except ContractViolation as error:
            return PlanDryRunRefusal(
                step_index=index,
                kind=step.kind,
                message=str(error),
                violation=type(error).__name__,
            )
        if handover is not None:
            return PlanDryRunRefusal(
                step_index=index,
                kind=step.kind,
                message=handover.triggering_evidence,
                stop_reason=handover.stop_reason,
            )
    return None
