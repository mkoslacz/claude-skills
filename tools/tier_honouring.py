#!/usr/bin/env python3
"""Compare the tier a guide's execution plan assigned against the tier launched.

Both halves of that comparison already existed and could not see each other.
The plan states ``reasoning: <tier>`` per agent; every launch record states the
model and the effort the agent actually ran at, and
``tools/protected_runtime_record.py`` already parses exactly those two for
admission.  Nothing read them together, so a round could -- and once did --
launch every agent at one pair against a plan naming three distinct tiers.

**There is no tier-to-coordinate table here, and there must never be one.**
``references/runtime-execution.md`` ``## Step 2`` resolves a tier against the
options the chosen launch call offers *in this session* and says outright:
"Enumerate the accepted values at run time; do not carry a list in this file."
A module that knew which model a tier maps to would be the duplicated matrix the
repository's root instructions forbid, and it would go stale the first time the
adapter's options changed.  So the comparison is made twice, never against a
table:

1. **Against a declared resolution.**  Before launching, the orchestrator
   records the pair it resolved each agent's assigned tier to.  The record is
   compared against what the launch record then carried.  The tool never has to
   know which pair is right for a tier -- only that the pair launched is the
   pair resolved. New declarations also retain the requested selectors, validated before launch
   under Delegated routing authority. Historical native records alone cannot
   establish explicit pinning; the actual launch arguments supply that evidence.
2. **Against the plan's own distinctions.**  A plan naming *k* distinct tiers
   across a set of agents whose launch records collapse to fewer than *k*
   distinct pairs cannot be honouring them all, and any two agents carrying
   different assigned tiers and one identical pair require a runtime adapter's
   independent proof that both tiers resolve to that pair. There are two such
   proofs, and each re-resolves rather than trusts. A native binding is
   re-resolved under the running toolkit's contract. An app-server launch is
   re-resolved under the toolkit contract its launched prompt binds, or, when
   the prompt binds none, under every toolkit contract carrying that launch's
   worker-protocol digest, which must all agree; either way only toolkit commits
   no later than the launch's first runtime event count. Without that proof they
   contradict each other. No calibration matrix is kept here; a typed
   declaration alone is never that proof.

Absent evidence never reads as agreement. Workflow runtime records can expose
only half the pair: a model and no effort. This is the named ``half-pair``
outcome and fails the gate (exit 1), even when the model agrees; the tier is a
pair and R1's mandatory comparison cannot establish it from one coordinate.
No effort is inferred or substituted. Neither coordinate, unreadable input,
or a missing declaration remains a refusal (exit 2).

The reading is stateless: it writes no cache, no registry and no receipt, and it
changes no lifecycle state.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

# The shipped CLI is invoked both as ``python -m tools.tier_honouring`` and by
# its file path.  In the latter form Python puts ``tools/`` (not the repository
# root) on ``sys.path``; add the resolved root before importing the sibling
# production module, without relying on the caller's cwd.
if __package__ in {None, ""}:  # pragma: no cover - exercised by the CLI route
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.protected_runtime_record import (  # noqa: E402
    LaunchCalibrationRequest,
    ProtectedAdmissionError,
    native_runtimes,
    operator_pair_route,
    read_launch_coordinates,
    read_launch_calibration,
    verify_launch_calibration,
)


#: The pre-launch resolution record.  IMPL-2 of the merged-review-v7 guide is
#: what writes it; this is the only definition of its shape, and
#: :func:`read_declaration` is the only reader.  Written beside the round's
#: launch records, ``<records>/tier-resolution.json``::
#:
#:     {
#:       "schema": "tier-resolution-v1",
#:       "guide": "docs/impl-guides/….md",
#:       "declared_at": "<RFC3339, strictly before every launch it describes>",
#:       "runtime": "<native format of the records no entry below names>",
#:       "agents": [
#:         {
#:           "agent": "<exactly as the execution plan names it>",
#:           "record": "<basename of that agent's launch record>",
#:           "runtime": "<optional; overrides the top-level one>",
#:           "assigned_tier": "<one of TIER_WORDS>",
#:           "start_profile": "<one of PROFILE_WORDS>",
#:           "declared_model": "<what the launcher resolved, before launching>",
#:           "declared_effort": "<what the launcher resolved, before launching>",
#:           "model_evidence": {"schema": "<runtime model evidence>", "payload": "<enumeration/probes>", "sha256": "<digest>", "resolved_at": "<epoch milliseconds>"},
#:           "requested_model": "<explicit launch model>",
#:           "requested_effort": "<explicit launch effort; null only for an effortless model>",
#:           "task_class": "<card role; default implementation>",
#:           "routing_override": {"reference": "<path#decision-id>", "sha256": "<decision row digest>"},
#:           "routing_retry": {"record": "<failed starting-rung launch>", "reason": "<failure>"},
#:           "resolution_reason": "<optional; why an uplift was resolved>"
#:         }
#:       ]
#:     }
#:
#: Override/retry fields occur only when used; requested coordinates are emitted
#: by every new declaration (historical records remain readable). A cardless agent
#: is deliberately unrepresentable here: it has no assigned tier to resolve.
RESOLUTION_SCHEMA = "tier-resolution-v1"
RESOLUTION_FILENAME = "tier-resolution.json"

#: The plan's own vocabulary, copied from the notation
#: ``tests/test_runtime_execution_contract.py`` already documents.  These are
#: tier words a plan writes, not coordinates: nothing here maps one to the
#: other.
TIER_WORDS = ("economy", "standard", "high")
PROFILE_WORDS = ("default", "promoted")

PLAN_SECTION = re.compile(
    r"^## Execution plan\b.*?(?=^## |\Z)", re.MULTILINE | re.DOTALL
)
WAVE_HEADING = re.compile(r"^### Guide execution wave\s+(\d+)\b")
AGENT_ENTRY = re.compile(r"^- \*\*Agent\b")
AGENT_NAME = re.compile(r"^- \*\*(Agent\s+[0-9A-Za-z.]+)")
AGENT_CARD_LIST = re.compile(r"\*\*\s+—\s*(IMPL-\d+(?:\s*,\s*IMPL-\d+)*)\s+—")
PARENTHETICAL = re.compile(r"\([^()]*\)")
#: G-228 in docs/audits/operator-decisions-20261113-2216-v83-scope-and-v81-v82-outcomes.md#G-228 and CR-01 in
#: docs/audits/pragmatic-review-report-v83.md#CR-01 bind one exact entry:
#: spacz_web_corp ff85a2605f, the operator-findings-20261113-1553-mr1-review-fixes
#: guide, Agent 3. The key is the digest alone; add an entry only by a new
#: operator decision.
BOUND_AGENT_LINES = {
    "b0f53c66d7ef87a76cac4c9570d81f71118766cc7e40131fc72dbcb005424880": (
        "IMPL-4",
        "IMPL-5",
        "IMPL-3",
        "IMPL-6",
    )
}
REASONING_FIELD = re.compile(r"reasoning:\s*(.*)$", re.IGNORECASE)
STARTING_PROFILE_FIELD = re.compile(r"starting profile:\s*(.*)$", re.IGNORECASE)
GUIDE_START_PROFILE_FIELD = re.compile(
    r"^\*\*Start profile:\*\*\s*(.*?)\s*$", re.MULTILINE
)
CARD_REFERENCE = re.compile(r"\bIMPL-0*(\d+)\b")
RFC3339 = re.compile(
    r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})\Z"
)

AGREE = "agree"
MISMATCH = "mismatch"
UNASSIGNED = "unassigned"
UNMATCHED = "unmatched"
REFUSED = "refused"
HALF_PAIR = "half-pair"
#: The resolution reason `wave_driver.py prepare --operator-pair` declares.  The
#: text alone grants nothing: :func:`_operator_directive` binds it to the launch
#: call that carried it.
OPERATOR_PAIR_REASON = "operator pair: "
#: The launch calls a declaring launcher writes beside its declaration.
LAUNCH_CALLS_FILENAME = "calls.json"
#: The launch input `wave_driver.py prepare` writes beside its declaration. Its
#: top-level `session_effort_override` records the session effort override that
#: replaced every requested effort of the launch's Workflow agents.
LAUNCH_INPUT_FILENAME = "launch-input.json"

EXIT_OK = 0
EXIT_MISMATCH = 1
EXIT_REFUSED = 2


class TierHonouringError(ValueError):
    """One input cannot be read at all, so no comparison can be attempted."""


@dataclass(frozen=True)
class PlanAgent:
    """One ``- **Agent …`` bullet, read exactly as the plan notation writes it."""

    name: str
    wave: int
    cards: tuple[str, ...]
    assigned_tier: str | None
    start_profile: str
    stated_tier: str


@dataclass(frozen=True)
class LaunchRecord:
    """One agent's own transcript, reduced to what this comparison reads."""

    path: Path
    runtime: str
    cards: tuple[str, ...]
    description: str | None
    model: str | None
    effort: str | None
    issued_at: str | None
    native_calibration: tuple[str, str] | None = None
    card_statuses: Mapping[str, str] | None = None

    @property
    def label(self) -> str:
        return self.description or self.path.name

    @property
    def missing(self) -> tuple[str, ...]:
        absent = []
        if not self.model:
            absent.append("model")
        if not self.effort and not (self.model and _effortless(self.model)):
            absent.append("effort")
        return tuple(absent)


@dataclass
class Row:
    """One launched agent's comparison, whatever its verdict."""

    record: str
    agent: str | None
    wave: int | None
    cards: tuple[str, ...]
    assigned_tier: str | None
    start_profile: str | None
    declared_model: str | None
    declared_effort: str | None
    model: str | None
    effort: str | None
    verdict: str
    notes: tuple[str, ...] = ()

    def as_json(self) -> dict[str, Any]:
        return {
            "record": self.record,
            "agent": self.agent,
            "wave": self.wave,
            "cards": list(self.cards),
            "assigned_tier": self.assigned_tier,
            "start_profile": self.start_profile,
            "declared_model": self.declared_model,
            "declared_effort": self.declared_effort,
            "resolved_model": self.model,
            "resolved_effort": self.effort,
            "verdict": self.verdict,
            "notes": list(self.notes),
        }


@dataclass
class Comparison:
    """Every row of one round, its mismatch findings, and its refusals.

    The two lists are kept apart because they mean different things: a finding
    is a disagreement the evidence establishes, a refusal is evidence that was
    never there to disagree with.  Both are non-zero exits, and the operator
    repairs them differently.
    """

    rows: list[Row]
    findings: list[str]
    refusals: list[str]

    @property
    def counts(self) -> dict[str, int]:
        tally = dict.fromkeys(
            (AGREE, MISMATCH, UNASSIGNED, UNMATCHED, REFUSED, HALF_PAIR), 0
        )
        for row in self.rows:
            tally[row.verdict] = tally.get(row.verdict, 0) + 1
        tally["agents"] = len(self.rows)
        return tally

    @property
    def exit_code(self) -> int:
        if any(row.verdict == HALF_PAIR for row in self.rows):
            return EXIT_MISMATCH
        if self.refusals:
            return EXIT_REFUSED
        if self.findings or any(row.verdict == MISMATCH for row in self.rows):
            return EXIT_MISMATCH
        return EXIT_OK


# ----------------------------------------------------------------------
# the plan half
# ----------------------------------------------------------------------


def _single_named_value(value: str, vocabulary: tuple[str, ...]) -> str | None:
    """Return the sole vocabulary token in a field, never a guessed default."""

    named = [word for word in vocabulary if re.search(rf"\b{word}\b", value)]
    return named[0] if len(named) == 1 else None


def normalise_card(identifier: str) -> str:
    """Return one card id in the plan's own spelling.

    A launch record's description writes ``IMPL-07`` where the plan writes
    ``IMPL-7``; both name the same card and the zero padding is not identity.
    """

    match = CARD_REFERENCE.search(identifier)
    if match is None:
        return identifier
    return f"IMPL-{int(match.group(1))}"


def cards_named(text: str) -> tuple[str, ...]:
    """Every card a free-text label names, de-duplicated in reading order."""

    found: list[str] = []
    for number in CARD_REFERENCE.findall(text):
        identifier = f"IMPL-{int(number)}"
        if identifier not in found:
            found.append(identifier)
    return tuple(found)


def plan_section(guide: str) -> str:
    """Slice the execution plan, refusing a guide that carries none."""

    section = PLAN_SECTION.search(guide)
    if section is None:
        raise TierHonouringError("guide carries no `## Execution plan` section")
    return section.group(0)


def guide_start_profile(guide: str) -> str:
    """Return the guide's mandatory start profile, refusing an absent one."""

    fields = GUIDE_START_PROFILE_FIELD.findall(guide)
    profile = (
        _single_named_value(fields[0], PROFILE_WORDS) if len(fields) == 1 else None
    )
    if profile is None:
        raise TierHonouringError("guide states no single mandatory Start profile")
    return profile


def _agent_entries_by_wave(plan: str) -> list[tuple[int, str]]:
    """Agent bullets with the numbered wave containing them, in plan order."""

    entries: list[tuple[int, str]] = []
    current_wave: int | None = None
    current_entry: str | None = None

    def flush() -> None:
        nonlocal current_entry
        if current_wave is not None and current_entry is not None:
            entries.append((current_wave, current_entry))
        current_entry = None

    for line in plan.splitlines():
        heading = WAVE_HEADING.match(line)
        if heading:
            flush()
            current_wave = int(heading.group(1))
        elif AGENT_ENTRY.match(line):
            flush()
            current_entry = line.strip()
        elif current_entry is not None and line.startswith(" ") and line.strip():
            current_entry += " " + line.strip()
        else:
            flush()
    flush()
    return entries


def entry_cards(entry: str) -> tuple[str, ...]:
    """Return the one reading of an entry's cards, in plan order."""

    card_list = AGENT_CARD_LIST.search(entry)
    if card_list is not None:
        try:
            return tuple(
                normalise_card(part)
                for part in card_list.group(1).replace(" ", "").split(",")
            )
        except ValueError:
            return ()
    try:
        digest = hashlib.sha256(entry.encode()).hexdigest()
    except UnicodeEncodeError:
        return ()
    return BOUND_AGENT_LINES.get(digest, ())


def read_plan(guide: str) -> list[PlanAgent]:
    """Read every agent one guide's execution plan launches.

    The notation is the one ``tests/test_runtime_execution_contract.py`` already
    documents: a ``- **Agent …`` bullet plus its wrapped continuation lines,
    whose ``reasoning:`` field names exactly one tier outside parentheses.  A
    parenthetical is where a knowingly-kept bundle states what it resolved from,
    so ``high (resolved from standard)`` is an assignment of ``high`` and not a
    range.
    """

    plan = plan_section(guide)
    default_profile = guide_start_profile(guide)
    agents: list[PlanAgent] = []
    seen: set[str] = set()
    for wave, entry in _agent_entries_by_wave(plan):
        name_match = AGENT_NAME.match(entry)
        if name_match is None:
            raise TierHonouringError(
                f"wave {wave} agent bullet names no agent: {entry}"
            )
        name = " ".join(name_match.group(1).split())
        if name in seen:
            raise TierHonouringError(f"execution plan names {name} more than once")
        seen.add(name)

        cards = entry_cards(entry)

        reasoning = REASONING_FIELD.search(entry)
        stated = reasoning.group(1).strip() if reasoning is not None else ""
        tier = (
            _single_named_value(PARENTHETICAL.sub(" ", stated), TIER_WORDS)
            if stated
            else None
        )

        profile_field = STARTING_PROFILE_FIELD.search(entry)
        profile = (
            _single_named_value(profile_field.group(1), PROFILE_WORDS)
            if profile_field is not None
            else None
        )
        if profile is None:
            profile = default_profile if tier == "standard" else PROFILE_WORDS[0]

        agents.append(
            PlanAgent(
                name=name,
                wave=wave,
                cards=cards,
                assigned_tier=tier,
                start_profile=profile,
                stated_tier=stated,
            )
        )
    if not agents:
        raise TierHonouringError("execution plan lists no agents")
    return agents


# ----------------------------------------------------------------------
# the launch-record half
# ----------------------------------------------------------------------


def _sidecar_description(path: Path) -> str | None:
    """Read the record's own sidecar label, when the runtime writes one."""

    payload = _sidecar_payload(path)
    if payload is None:
        return None
    label = payload.get("description")
    return label.strip() if isinstance(label, str) and label.strip() else None


def _sidecar_payload(path: Path) -> Mapping[str, Any] | None:
    sidecar = path.with_suffix(".meta.json")
    if not sidecar.is_file():
        return None
    try:
        payload = json.loads(sidecar.read_text(encoding="utf-8"))
    except (OSError, RecursionError, ValueError) as error:
        raise TierHonouringError(f"cannot read record label: {sidecar}") from error
    if not isinstance(payload, Mapping):
        raise TierHonouringError(f"record label is not an object: {sidecar}")
    return payload


def read_record(path: Path, runtime: str) -> LaunchRecord:
    """Read one launch record through the runtime's own adapter."""

    try:
        launch = read_launch_coordinates(runtime, path)
        native_calibration = read_launch_calibration(runtime, path)
    except (ProtectedAdmissionError, UnicodeDecodeError) as error:
        # A record or rollout that is not UTF-8 is unreadable input, as a
        # malformed one is: a refusal, never a traceback.
        raise TierHonouringError(
            f"cannot read launch record {path.name}: {error}; retry with explicit --record <path> arguments to select readable records"
        ) from error
    sidecar = _sidecar_payload(path)
    description = _sidecar_description(path)
    from tools.delegated_routing import terminal_card_statuses

    cards = cards_named(str((sidecar or {}).get("description", "")))
    statuses = terminal_card_statuses(path, runtime, sidecar, cards)
    return LaunchRecord(
        path=path,
        runtime=runtime,
        cards=cards_named(description) if description else (),
        description=description,
        model=launch.get("accepted_model"),
        effort=launch.get("accepted_effort"),
        issued_at=launch.get("issued_at"),
        native_calibration=native_calibration,
        card_statuses=statuses,
    )


def collect_record_paths(
    *,
    directory: Path | None,
    explicit: Sequence[Path],
    kept: frozenset[str] = frozenset(),
) -> list[Path]:
    """Return the record files named, from explicit paths or one directory.

    Directory discovery keeps generic runtime ``.jsonl`` records while
    excluding the launcher's sibling ``-events.jsonl`` stream and the *kept*
    stage records a declared agent keeps beside its own (:func:`kept_records`).
    Nothing is discovered beyond the directory the caller named: there is no
    search for which round a record belongs to.
    """

    paths: list[Path] = []
    for path in explicit:
        if not path.is_file():
            raise TierHonouringError(f"launch record is not a file: {path}")
        paths.append(path)
    if directory is not None:
        if not directory.is_dir():
            raise TierHonouringError(f"records directory does not exist: {directory}")
        paths.extend(
            sorted(
                path
                for path in directory.iterdir()
                if path.name.endswith(".jsonl")
                and not path.name.endswith("-events.jsonl")
                and path.name not in kept
                # A kept stage record's retained resume history (`retain`'s
                # `<stem>.<role>.attempt-N.jsonl`) belongs to that stage too.
                and re.sub(r"\.attempt-\d+(\.jsonl)$", r"\1", path.name) not in kept
            )
        )
    unique: list[Path] = []
    seen: set[Path] = set()
    for path in paths:
        resolved = path.resolve()
        if resolved not in seen:
            seen.add(resolved)
            unique.append(path)
    if not unique:
        raise TierHonouringError("no launch records were named")
    return unique


# ----------------------------------------------------------------------
# the declared resolution
# ----------------------------------------------------------------------


@dataclass(frozen=True)
class DeclaredResolution:
    """One agent's pair, as the orchestrator resolved it before launching."""

    agent: str
    record: str
    runtime: str | None
    assigned_tier: str
    start_profile: str
    model: str
    effort: str | None
    reason: str | None
    entry: Mapping[str, Any] = field(
        default_factory=dict, compare=False, hash=False, repr=False
    )
    """The entry exactly as written, for a runtime adapter's launch evidence."""


@dataclass(frozen=True)
class Declaration:
    """The whole pre-launch resolution record for one round."""

    guide: str | None
    declared_at: datetime
    agents: tuple[DeclaredResolution, ...]
    runtime: str | None = None
    """The format of the records no agent entry names.

    A cardless agent has no assigned tier, so it can never appear in
    :attr:`agents` -- and eleven of the twenty-three measured agents were that
    shape.  Without this field every real round would have to be read with an
    explicit ``--runtime`` on the command line.  It is stated by the launcher,
    never inferred: a round with neither this nor ``--runtime`` still refuses
    and names the record.
    """

    def by_record(self, name: str) -> DeclaredResolution | None:
        for entry in self.agents:
            if Path(entry.record).name == name:
                return entry
        return None

    path: Path | None = None
    """Where the declaration was read from; its launch calls sit beside it."""


def _instant(value: object, field: str) -> datetime:
    if not isinstance(value, str) or RFC3339.fullmatch(value) is None:
        raise TierHonouringError(
            f"declared resolution {field} is not an RFC3339 instant"
        )
    text = f"{value[:-1]}+00:00" if value.endswith("Z") else value
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError as error:
        raise TierHonouringError(
            f"declared resolution {field} is not an RFC3339 instant"
        ) from error
    if parsed.tzinfo is None:
        raise TierHonouringError(f"declared resolution {field} carries no offset")
    return parsed.astimezone(UTC)


def _required_text(entry: Mapping[str, Any], key: str, where: str) -> str:
    value = entry.get(key)
    if not isinstance(value, str) or not value.strip():
        raise TierHonouringError(f"declared resolution {where} states no {key}")
    return value.strip()


def _effortless(model: str) -> bool:
    """The advisory column's own statement that *model* takes no effort."""

    from tools.launch_preconditions import advisory_model_takes_no_effort

    return advisory_model_takes_no_effort(model)


def _model_honoured(declared: DeclaredResolution, record: LaunchRecord) -> bool:
    """The launched model meets the declared one.

    A declared model is its family minimum, read by the advisory column's one
    family/version reader: the same id or a newer release of its family agrees.
    """

    from tools.launch_preconditions import model_at_or_above

    return record.model is not None and (
        record.model == declared.model
        if "model_evidence" in declared.entry
        else model_at_or_above(record.model, declared.model)
    )


def _honours(declared: DeclaredResolution, record: LaunchRecord) -> bool:
    """The launched pair keeps the declared effort and meets the declared model."""

    return record.effort == declared.effort and _model_honoured(declared, record)


def _uplift(
    model: str,
    declared_effort: str | None,
    recorded_effort: str | None,
    evidence: object,
    override: str | None,
) -> bool:
    """A recorded session effort override explains a launch above its declared effort.

    It must equal the recorded effort and sit at or above the declared one on the
    model's own retained effort scale; one below the declaration explains nothing.
    """

    from tools.delegated_routing import effort_at_or_above

    return (
        override is not None
        and recorded_effort == override
        and effort_at_or_above(model, override, declared_effort, evidence)
    )


def _declared_effort(entry: Mapping[str, Any], model: str, where: str) -> str | None:
    """A declared effort, or ``None`` stated for a model that takes none."""

    from tools.launch_preconditions import resolution_takes_no_effort

    if entry.get("declared_effort") is None and (
        _effortless(model) or resolution_takes_no_effort(entry)
    ):
        # Retained per-model evidence was validated before reading this field.
        return None
    return _required_text(entry, "declared_effort", where)


def read_declaration(path: Path) -> Declaration:
    """Read and validate one pre-launch resolution record.

    Every field is required.  A declaration is only worth comparing against if
    it was written before the launch it describes, so it carries the instant it
    was written and :func:`compare` refuses one that is not strictly earlier
    than the record it is compared with -- a declaration derived afterwards from
    the launch record would otherwise compare a value with itself and always
    agree.
    """

    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except OSError as error:
        raise TierHonouringError(f"cannot read declared resolution: {path}") from error
    except (RecursionError, ValueError) as error:
        # Malformed or too deeply nested JSON, or bytes that are not UTF-8.
        raise TierHonouringError(
            f"declared resolution is not valid JSON: {path}"
        ) from error
    if not isinstance(payload, Mapping):
        raise TierHonouringError(f"declared resolution is not an object: {path}")
    if payload.get("schema") != RESOLUTION_SCHEMA:
        raise TierHonouringError(
            f"declared resolution schema is not {RESOLUTION_SCHEMA}"
        )
    entries = payload.get("agents")
    if not isinstance(entries, Sequence) or isinstance(entries, (str, bytes)):
        raise TierHonouringError("declared resolution lists no agents")

    declared_at = _instant(payload.get("declared_at"), "declared_at")
    resolutions: list[DeclaredResolution] = []
    for entry in entries:
        if not isinstance(entry, Mapping):
            raise TierHonouringError("declared resolution agent is not an object")
        agent = _required_text(entry, "agent", "entry")
        tier = _required_text(entry, "assigned_tier", agent)
        if tier not in TIER_WORDS:
            raise TierHonouringError(
                f"declared resolution for {agent} states an unknown tier {tier!r}"
            )
        profile = _required_text(entry, "start_profile", agent)
        if profile not in PROFILE_WORDS:
            raise TierHonouringError(
                f"declared resolution for {agent} states an unknown profile {profile!r}"
            )
        runtime = entry.get("runtime")
        reason = entry.get("resolution_reason")
        from tools.launch_preconditions import validate_resolution_model

        try:
            validate_resolution_model(
                runtime or payload.get("runtime"),
                entry,
                at=declared_at.timestamp() * 1000,
            )
        except ValueError as error:
            raise TierHonouringError(str(error)) from error
        resolutions.append(
            DeclaredResolution(
                agent=agent,
                record=_required_text(entry, "record", agent),
                runtime=runtime.strip() if isinstance(runtime, str) else None,
                assigned_tier=tier,
                start_profile=profile,
                model=(model := _required_text(entry, "declared_model", agent)),
                effort=_declared_effort(entry, model, agent),
                reason=reason.strip() if isinstance(reason, str) else None,
                entry=dict(entry),
            )
        )
    if not resolutions:
        raise TierHonouringError("declared resolution lists no agents")
    names = [entry.agent for entry in resolutions]
    if len(set(names)) != len(names):
        raise TierHonouringError("declared resolution names an agent more than once")
    guide = payload.get("guide")
    default_runtime = payload.get("runtime")
    if default_runtime is not None and (
        not isinstance(default_runtime, str) or not default_runtime.strip()
    ):
        raise TierHonouringError("declared resolution states an empty runtime")
    return Declaration(
        guide=guide if isinstance(guide, str) else None,
        declared_at=declared_at,
        agents=tuple(resolutions),
        runtime=default_runtime.strip() if isinstance(default_runtime, str) else None,
        path=path,
    )


def find_declaration(
    *, directory: Path | None, explicit: Path | None
) -> Declaration | None:
    """Locate the declaration at its exact path, or at its name in the directory."""

    if explicit is not None:
        return read_declaration(explicit)
    if directory is not None:
        candidate = directory / RESOLUTION_FILENAME
        if candidate.is_file():
            return read_declaration(candidate)
    return None


def _stages(declared: DeclaredResolution) -> list[Mapping[str, Any]]:
    """The delegated stages the declaration entry carries, each with its role."""
    from tools.refusal_route import LAUNCHER_REMOVED

    stages = declared.entry.get("workflow_stages")
    result = [
        stage
        for stage in (stages if isinstance(stages, list) else [])
        if isinstance(stage, Mapping) and isinstance(stage.get("role"), str)
    ]
    if any(stage["role"] == "launcher" for stage in result):
        raise TierHonouringError(LAUNCHER_REMOVED)
    return result


def kept_records(declaration: Declaration | None) -> frozenset[str]:
    """Names of the declared stages' records kept beside each executor record."""
    from tools.delegated_routing import stage_record

    return frozenset(
        stage_record(Path(declared.record), str(stage["role"])).name
        for declared in (declaration.agents if declaration is not None else ())
        for stage in _stages(declared)
    )


def _launch_input(declaration: Declaration | None) -> Mapping[str, Any]:
    if declaration is None or declaration.path is None:
        return {}
    for name in (LAUNCH_INPUT_FILENAME, "agent-1-launch-context.json"):
        try:
            payload = json.loads(
                (declaration.path.parent / name).read_text(encoding="utf-8")
            )
        except (OSError, RecursionError, ValueError):
            continue
        if isinstance(payload, Mapping):
            return payload
    return {}


def _session_effort_override(declaration: Declaration | None) -> str | None:
    value = _launch_input(declaration).get("session_effort_override")
    return value if isinstance(value, str) and value else None


def _stage_ran(declared: DeclaredResolution, role: str) -> str | None:
    """The saved stage return or receipt showing that a stage ran or was due."""
    from tools.delegated_routing import stage_due, stage_return

    run = declared.entry.get("workflow_executor")
    saved = stage_return(run, role)
    if saved.is_file():
        return f"its saved return {saved.name} shows the stage ran"
    return stage_due(run, role)


def stage_pair_finding(
    path: Path, stage: Mapping[str, Any], runtime: object, override: str | None
) -> tuple[str, str] | None:
    """Compare one kept stage record with the pair its *stage* declares.

    A stage runs in the orchestrator's Workflow, so its record is read in that
    *runtime*'s format. The declared pair returns ``None``; an effort above the
    declared one agrees only where the launch input's *override* explains it;
    any other pair is a named mismatch, and an unreadable record a refusal.
    """

    try:
        if not isinstance(runtime, str):
            raise TierHonouringError("no orchestrator runtime names its format")
        launched = read_record(path, runtime)
    except TierHonouringError as error:
        return REFUSED, f"STAGE_RECORD_UNREADABLE: {path.name}: {error}"
    model, effort = stage.get("model"), stage.get("effort")
    if (launched.model, launched.effort) == (model, effort):
        return None
    if launched.model == model and _uplift(
        str(model), effort, launched.effort, stage.get("model_evidence"), override
    ):
        return (
            AGREE,
            f"{stage['role']} stage record {path.name}: effort "
            f"{launched.effort} above declared {effort}, explained by the "
            "launch input's session_effort_override",
        )
    return (
        MISMATCH,
        f"STAGE_PAIR_MISMATCH: {stage['role']} stage record {path.name} "
        f"declared model={model} effort={effort}, recorded "
        f"model={launched.model} effort={launched.effort}; the launch input's "
        f"session_effort_override={override or 'none'} does not explain it",
    )


def _stage_findings(
    record: LaunchRecord, declared: DeclaredResolution, override: str | None
) -> list[tuple[str, str]]:
    """Compare each declared stage's kept record with that stage's declared pair.

    A stage whose record was not kept is a refusal when its pipeline's run shows
    it ran or owed it, or cannot be read, and is not compared when the run shows
    it never ran (:func:`_stage_ran`); a kept record is judged by
    :func:`stage_pair_finding`.
    """

    from tools.delegated_routing import stage_record

    choice = declared.entry.get("executor_choice")
    runtime = (
        choice.get("orchestrator_runtime") if isinstance(choice, Mapping) else None
    )
    findings: list[tuple[str, str]] = []
    for stage in _stages(declared):
        path = stage_record(record.path, str(stage["role"]))
        if not path.is_file():
            missing = (
                f"STAGE_RECORD_MISSING: {stage['role']} stage record {path.name} "
                "was not kept; "
            )
            try:
                ran = _stage_ran(declared, str(stage["role"]))
            except ValueError as error:
                findings.append(
                    (REFUSED, f"{missing}nothing shows whether the stage ran: {error}")
                )
                continue
            if ran is not None:
                findings.append((REFUSED, f"{missing}{ran}"))
            continue
        finding = stage_pair_finding(path, stage, runtime, override)
        if finding is not None:
            findings.append(finding)
    return findings


# ----------------------------------------------------------------------
# the comparison
# ----------------------------------------------------------------------


def _bind(
    record: LaunchRecord, plan: Sequence[PlanAgent], declaration: Declaration | None
) -> tuple[PlanAgent | None, DeclaredResolution | None, str | None]:
    """Bind one record to the plan agent it was launched for.

    The declaration binds by exact record name and wins.  Without one, the
    record's own label is the only evidence available, and it binds by the cards
    it names -- the shape every measured record of this repository carries.  A
    record naming no card was launched for no card, and a record naming cards no
    single agent owns is unmatched rather than quietly compared to nothing.
    """

    declared = declaration.by_record(record.path.name) if declaration else None
    if declared is not None:
        for agent in plan:
            if agent.name == declared.agent:
                return agent, declared, None
        return (
            None,
            declared,
            f"declared resolution names {declared.agent}, which the plan does not",
        )
    if not record.cards:
        return None, None, None
    owners = [agent for agent in plan if set(record.cards) & set(agent.cards)]
    if len(owners) == 1:
        return owners[0], None, None
    if not owners:
        return (
            None,
            None,
            f"names {', '.join(record.cards)}, which no agent in the plan owns",
        )
    return (
        None,
        None,
        f"names {', '.join(record.cards)}, which {len(owners)} agents in the plan own",
    )


def _comparable(rows: Sequence[Row]) -> list[tuple[int, Row]]:
    """Rows carrying an assigned tier and a complete launched pair."""

    return [
        (index, row)
        for index, row in enumerate(rows)
        if row.assigned_tier is not None
        and row.model
        and (row.effort or _effortless(row.model) or row.verdict == AGREE)
    ]


def _colliding(rows: Sequence[Row]) -> set[int]:
    """Every row sharing its launched pair with a row of a different tier."""

    comparable = _comparable(rows)
    return {
        index
        for index, row in comparable
        for other_index, other in comparable
        if other_index != index
        and other.assigned_tier != row.assigned_tier
        and (other.model, other.effort) == (row.model, row.effort)
    }


def _launch_call(
    declared: DeclaredResolution, declaration: Declaration
) -> Mapping[str, Any]:
    """The one launch call beside the declaration that names this agent's record."""
    if declaration.path is None:
        raise ValueError("declaration has no path")
    calls = json.loads((declaration.path.parent / LAUNCH_CALLS_FILENAME).read_text())
    named = [
        call
        for call in calls
        if isinstance(call, Mapping)
        and call.get("agent") == declared.agent
        and Path(str(call.get("record"))).name == Path(declared.record).name
    ]
    if len(named) != 1:
        raise ValueError("launch input is not unique")
    return named[0]


def _executor_directive(
    declared: DeclaredResolution,
    declaration: Declaration,
    guide: Path | None,
    record: Path | None = None,
) -> str | None:
    """Recheck a recorded executor act against its launch input, record and row."""
    from tools.delegated_routing import executor_choice_proof

    try:
        call = _launch_call(declared, declaration)
        if guide is None and declaration.guide is None:
            raise ValueError("declaration has no guide")
        proof = executor_choice_proof(
            guide=guide or Path(str(declaration.guide)),
            tier=declared.assigned_tier,
            call=call,
            record=record,
        )
        if proof != declared.entry["executor_choice"]:
            raise ValueError("decision binding changed or missing")
    except (OSError, ValueError, KeyError, TypeError) as error:
        return f"EXECUTOR_CHOICE_INVALID: {error}"
    return None


def _retry_directive(
    declared: DeclaredResolution,
    declaration: Declaration,
    guide: Path | None,
    cards: Sequence[str],
) -> str | None:
    """Re-read a recorded failure-ladder retry, or say why it no longer holds."""
    from tools.delegated_routing import recheck_retry
    from tools.launch_preconditions import read_runtime_contract

    try:
        call = _launch_call(declared, declaration)
        if call.get("routing_retry") != declared.entry["routing_retry"]:
            raise ValueError("retry binding changed or missing")
        recheck_retry(
            guide=guide or Path(str(declaration.guide)),
            cards=cards,
            tier=declared.assigned_tier,
            profile=declared.start_profile,
            model=declared.model,
            effort=declared.effort,
            call=call,
            contract=read_runtime_contract(),
        )
    except (OSError, ValueError, KeyError, TypeError) as error:
        return f"routing retry not honoured: {error}"
    return None


def _operator_directive(
    record: LaunchRecord,
    declared: DeclaredResolution,
    declaration: Declaration,
    guide: Path | None = None,
    cards: tuple[str, ...] | None = None,
) -> str | None:
    """Why a declared operator pair is not honoured, or ``None`` when it is.

    The directive is bound to the launch: the runtime's launcher must be one that
    carries an operator pair, and the launch call the declaration's record names
    must bind the approved structured decision at that requested pair.
    A reason present only in the declaration is text, and text grants nothing.
    """

    prefix = "operator pair not honoured: "
    structured = declared.entry.get("routing_override") is not None
    if not operator_pair_route(record.runtime) and not structured:
        return (
            prefix + f"runtime {record.runtime} has no operator-pair launch route, "
            "so the declared reason grants nothing"
        )
    if declaration.path is None:
        return prefix + "the declaration was not read from a file"
    calls_path = declaration.path.parent / LAUNCH_CALLS_FILENAME
    try:
        calls = json.loads(calls_path.read_text(encoding="utf-8"))
    except (OSError, RecursionError, ValueError):
        return prefix + f"no readable {LAUNCH_CALLS_FILENAME} beside the declaration"
    named = [
        call
        for call in (calls if isinstance(calls, list) else [])
        if isinstance(call, Mapping)
        and call.get("agent") == declared.agent
        and Path(str(call.get("record"))).name == Path(declared.record).name
    ]
    if len(named) != 1:
        return prefix + (
            f"{LAUNCH_CALLS_FILENAME} names {declared.agent}'s record "
            f"{len(named)} times, not once"
        )
    call = named[0]
    stated = call.get("resolution_reason")
    if not structured and stated != declared.reason:
        return prefix + "the launch call does not carry the declared reason"
    arguments = call.get("arguments")
    launched = (
        (arguments.get("model"), arguments.get("effort"))
        if isinstance(arguments, Mapping)
        else None
    )
    if structured:
        from tools.round_evidence import RoundEvidenceError, writer_launch_pair

        try:
            launched = writer_launch_pair(call)
        except (RoundEvidenceError, ValueError) as error:
            return prefix + str(error)
    if launched != (declared.model, declared.effort):
        return prefix + "the launch call's pair is not the declared pair"
    from tools.delegated_routing import RoutingRefusal, override_proof, validate_request
    from tools.launch_preconditions import read_runtime_contract

    try:
        if not operator_pair_route(record.runtime):
            proof = {
                "routing_override": override_proof(
                    guide=guide or Path(str(declaration.guide)),
                    cards=record.cards if cards is None else cards,
                    role="implementation",
                    model=declared.model,
                    effort=declared.effort,
                    reference=call.get("routing_override"),
                )
            }
        else:
            proof = validate_request(
                guide=guide or Path(str(declaration.guide)),
                cards=record.cards if cards is None else cards,
                tier=declared.assigned_tier,
                profile=declared.start_profile,
                model=declared.model,
                effort=declared.effort,
                call=call,
                contract=read_runtime_contract(),
            )
        if not proof.get("routing_override") or proof[
            "routing_override"
        ] != declared.entry.get("routing_override"):
            return (
                prefix + "ROUTING_OVERRIDE_INVALID: decision binding changed or missing"
            )
    except (RoutingRefusal, OSError) as error:
        return prefix + str(error)
    return None


def _collapse_mismatches(
    rows: Sequence[Row],
    calibrated: frozenset[int] = frozenset(),
    directed: frozenset[int] = frozenset(),
) -> tuple[set[int], list[str]]:
    """Apply the plan's own distinctions, with no table of any kind.

    Equal pairs across different tiers require independent runtime calibration
    for both rows, or an operator directive both declarations stated before
    launch. Absent either, retain the conservative collapse refusal. A model
    that takes no effort compares on its model with ``None`` as the effort.
    """

    comparable = _comparable(rows)
    tiers = {row.assigned_tier for _, row in comparable}
    if len(tiers) < 2:
        return set(), []

    flagged: set[int] = set()
    findings: list[str] = []
    for position, (index, row) in enumerate(comparable):
        for other_index, other in comparable[position + 1 :]:
            if row.assigned_tier == other.assigned_tier:
                continue
            if (row.model, row.effort) != (other.model, other.effort):
                continue
            if index in calibrated and other_index in calibrated:
                # The live resolver can intentionally map economy and
                # standard/default to one pair. Both launches must prove that
                # resolution through their runtime adapter; equal typed
                # declarations, and any reason text, do not do so.
                continue
            if index in directed and other_index in directed:
                # An operator directive collapses tiers on purpose, and both
                # launch calls carried it before launch.
                continue
            flagged.update({index, other_index})
            findings.append(
                f"ROUTING_TIER_COLLAPSE: {row.agent} ({row.assigned_tier}) and {other.agent} "
                f"({other.assigned_tier}) both launched at "
                f"model={row.model} effort={row.effort}"
            )
    pairs = {(row.model, row.effort) for _, row in comparable}
    if len(pairs) < len(tiers) and flagged:
        noun = "pair" if len(pairs) == 1 else "pairs"
        findings.append(
            f"the plan names {len(tiers)} distinct tiers across these agents and "
            f"their launch records carry {len(pairs)} distinct model/effort {noun}"
        )
    return flagged, findings


def compare(
    plan: Sequence[PlanAgent],
    records: Sequence[LaunchRecord],
    declaration: Declaration | None,
    *,
    wave: int | None = None,
    cards: frozenset[str] | None = None,
    guide: Path | None = None,
    toolkit_root: Path | None = None,
) -> Comparison:
    """Compare one round's plan against its launch records, both ways.

    *cards* restricts the comparison to the agents owning any of them — a dirty
    repair's launch set, named by the same ids its admission used.  *guide* is
    the guide path being checked, which a launch calibration binds the
    declaration's own guide to; *toolkit_root* names a fixture toolkit whose
    history anchors that calibration, and defaults to the running toolkit.
    """

    rows: list[Row] = []
    bound: list[tuple[LaunchRecord, DeclaredResolution | None, PlanAgent | None]] = []
    refusals: list[str] = []
    calibrated: set[int] = set()
    directed: set[int] = set()
    override = _session_effort_override(declaration)

    for record in records:
        agent, declared, binding_error = _bind(record, plan, declaration)
        if wave is not None and agent is not None and agent.wave != wave:
            continue
        if (
            cards is not None
            and agent is not None
            and not cards & {normalise_card(card) for card in agent.cards}
        ):
            continue
        row = Row(
            record=record.path.name,
            agent=agent.name if agent else None,
            wave=agent.wave if agent else None,
            cards=agent.cards if agent else record.cards,
            assigned_tier=agent.assigned_tier if agent else None,
            start_profile=agent.start_profile if agent else None,
            declared_model=declared.model if declared else None,
            declared_effort=declared.effort if declared else None,
            model=record.model,
            effort=record.effort,
            verdict=UNASSIGNED,
        )
        notes: list[str] = []

        if binding_error is not None:
            row.verdict = UNMATCHED
            notes.append(binding_error)
            refusals.append(f"{record.label}: {binding_error}")
            row.notes = tuple(notes)
            rows.append(row)
            bound.append((record, declared, agent))
            continue

        from tools.launch_preconditions import resolution_takes_no_effort

        missing = record.missing
        if (
            missing == ("effort",)
            and declared is not None
            and declared.model == record.model
            and resolution_takes_no_effort(declared.entry)
        ):
            missing = ()
        if missing:
            row.verdict = HALF_PAIR if record.model and not record.effort else REFUSED
            absent = ", ".join(missing)
            notes.append(f"launch record states no {absent}")
            if row.verdict == HALF_PAIR:
                notes.append(
                    f"runtime {record.runtime} exposes only half the pair; tier agreement is unproven, gate fails"
                )
            refusals.append(f"{record.label}: launch record states no {absent}")
            row.notes = tuple(notes)
            rows.append(row)
            bound.append((record, declared, agent))
            continue

        if declared is not None:
            if agent is not None and declared.assigned_tier != agent.assigned_tier:
                row.verdict = MISMATCH
                notes.append(
                    f"declared tier {declared.assigned_tier} is not the plan's "
                    f"{agent.assigned_tier}"
                )
            issued = _record_instant(record)
            if issued is None:
                row.verdict = REFUSED
                notes.append("launch record states no issued_at to order against")
                refusals.append(
                    f"{record.label}: launch record states no issued_at to order against"
                )
            elif declaration is not None and declaration.declared_at >= issued:
                row.verdict = REFUSED
                notes.append(
                    "declared resolution is not earlier than the launch it describes"
                )
                refusals.append(
                    f"{record.label}: declared resolution is not earlier than the "
                    "launch it describes"
                )
            elif _honours(declared, record):
                if row.verdict == UNASSIGNED:
                    row.verdict = AGREE
            elif _model_honoured(declared, record) and _uplift(
                declared.model,
                declared.effort,
                record.effort,
                declared.entry.get("model_evidence"),
                override,
            ):
                notes.append(
                    f"effort {record.effort} above declared {declared.effort}, "
                    "explained by the launch input's session_effort_override"
                )
                if row.verdict == UNASSIGNED:
                    row.verdict = AGREE
            else:
                row.verdict = MISMATCH
                notes.append(
                    f"declared model={declared.model} effort={declared.effort}, "
                    f"launched model={record.model} effort={record.effort}"
                )
                if override is not None and record.effort != declared.effort:
                    notes.append(
                        f"the launch input's session_effort_override={override} "
                        f"does not explain launched effort={record.effort}"
                    )
        elif row.assigned_tier is not None:
            row.verdict = AGREE

        if declared is not None and declared.reason:
            notes.append(f"resolution reason: {declared.reason}")
        row.notes = tuple(notes)
        if (
            row.verdict == AGREE
            and declared is not None
            and record.native_calibration == (row.assigned_tier, row.start_profile)
        ):
            calibrated.add(len(rows))
        if (
            row.verdict == AGREE
            and declared is not None
            and declaration is not None
            and (
                declared.entry.get("routing_override") is not None
                or (declared.reason or "").startswith(OPERATOR_PAIR_REASON)
            )
        ):
            refused = _operator_directive(
                record, declared, declaration, guide, agent.cards if agent else None
            )
            if refused is None:
                directed.add(len(rows))
            else:
                row.notes = (*row.notes, refused)
                row.verdict = REFUSED
                refusals.append(refused)
        if (
            row.verdict == AGREE
            and declared is not None
            and declaration is not None
            and declared.entry.get("routing_retry") is not None
        ):
            refused = _retry_directive(
                declared,
                declaration,
                guide,
                record.cards or (agent.cards if agent is not None else ()),
            )
            if refused is None:
                directed.add(len(rows))
            else:
                row.notes = (*row.notes, refused)
                row.verdict = REFUSED
                refusals.append(refused)
        if (
            row.verdict == AGREE
            and declared is not None
            and declaration is not None
            and declared.entry.get("executor_choice") is not None
        ):
            refused = _executor_directive(declared, declaration, guide, record.path)
            if refused is not None:
                row.notes = (*row.notes, refused)
                row.verdict = REFUSED
                refusals.append(refused)
        for stage_verdict, stage_note in (
            _stage_findings(record, declared, override) if declared is not None else []
        ):
            row.notes = (*row.notes, stage_note)
            if stage_verdict == REFUSED:
                row.verdict = REFUSED
                refusals.append(f"{record.label}: {stage_note}")
            elif stage_verdict == MISMATCH and row.verdict == AGREE:
                row.verdict = MISMATCH
        rows.append(row)
        bound.append((record, declared, agent))

    for index in sorted(_colliding(rows) - calibrated - directed):
        record, declared, agent = bound[index]
        row = rows[index]
        if (
            row.verdict != AGREE
            or declared is None
            or declaration is None
            or agent is None
            or agent.assigned_tier is None
        ):
            continue
        if declaration.path is None:
            row.notes = (
                *row.notes,
                "calibration refused: the declaration was not read from a file",
            )
            continue
        request = LaunchCalibrationRequest(
            record=record.path,
            entry=declared.entry,
            declaration=declaration.path,
            declared_at=declaration.declared_at,
            declared_guide=declaration.guide,
            guide=guide,
            tier=agent.assigned_tier,
            profile=agent.start_profile,
            cards=tuple(
                card
                for card in (normalise_card(card) for card in agent.cards)
                if cards is None or card in cards
            ),
        )
        proven, note = verify_launch_calibration(record.runtime, request, toolkit_root)
        if note is not None:
            row.notes = (*row.notes, note)
        if proven == (row.assigned_tier, row.start_profile):
            calibrated.add(index)

    flagged, findings = _collapse_mismatches(
        rows, frozenset(calibrated), frozenset(directed)
    )
    for index in sorted(flagged):
        flagged_row = rows[index]
        if flagged_row.verdict == AGREE:
            flagged_row.verdict = MISMATCH
        flagged_row.notes = (
            *flagged_row.notes,
            "the plan's tiers collapse to fewer distinct model/effort pairs",
        )
    if declaration is None:
        refusals.append(
            "no declared resolution: nothing states the pair each assigned tier "
            "was resolved to before launch"
        )
    return Comparison(rows=rows, findings=findings, refusals=refusals)


def _record_instant(record: LaunchRecord) -> datetime | None:
    if record.issued_at is None or RFC3339.fullmatch(record.issued_at) is None:
        return None
    text = (
        f"{record.issued_at[:-1]}+00:00"
        if record.issued_at.endswith("Z")
        else record.issued_at
    )
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    return parsed.astimezone(UTC) if parsed.tzinfo is not None else None


# ----------------------------------------------------------------------
# rendering
# ----------------------------------------------------------------------


def _cell(value: object) -> str:
    if value is None:
        return "-"
    if isinstance(value, tuple):
        return ",".join(str(part) for part in value) or "-"
    text = str(value)
    return text or "-"


HEADERS = ("AGENT", "WAVE", "CARDS", "TIER", "PROFILE", "MODEL", "EFFORT", "VERDICT")


def render(comparison: Comparison) -> list[str]:
    """Render one row per launched agent, then the summary counts."""

    table = [list(HEADERS)]
    table.extend(
        [
            _cell(row.agent or row.record),
            _cell(row.wave),
            _cell(row.cards),
            _cell(row.assigned_tier),
            _cell(row.start_profile),
            _cell(row.model),
            _cell(row.effort),
            _cell(row.verdict),
        ]
        for row in comparison.rows
    )
    widths = [
        max(len(line[column]) for line in table) for column in range(len(HEADERS))
    ]
    lines = [
        "  ".join(cell.ljust(widths[i]) for i, cell in enumerate(line)).rstrip()
        for line in table
    ]
    for row in comparison.rows:
        lines.extend(f"    {row.agent or row.record}: {note}" for note in row.notes)
    lines.extend(f"    {finding}" for finding in comparison.findings)
    counts = comparison.counts
    lines.append(
        "agents={agents} agree={agree} mismatch={mismatch} unassigned={unassigned} "
        "unmatched={unmatched} refused={refused} half-pair={half-pair}".format(**counts)
    )
    return lines


def _emit(comparison: Comparison, *, as_json: bool, quiet: bool) -> None:
    if as_json:
        payload = {
            "rows": [row.as_json() for row in comparison.rows],
            "findings": list(comparison.findings),
            "refusals": list(comparison.refusals),
            "counts": comparison.counts,
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    elif not quiet or comparison.exit_code != EXIT_OK:
        for line in render(comparison):
            print(line)
    for finding in comparison.findings:
        print(f"tier honouring: {finding}", file=sys.stderr)
    for refusal in comparison.refusals:
        print(f"tier honouring: {refusal}", file=sys.stderr)


# ----------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tier_honouring.py",
        description=(
            "Compare the tier a guide's execution plan assigned to each agent "
            "against the model and effort its launch record carries."
        ),
    )
    parser.add_argument(
        "mode",
        choices=("report", "check"),
        help="report prints every row; check prints only a failing round",
    )
    parser.add_argument("--guide", type=Path, required=True, help="exact guide path")
    parser.add_argument(
        "--records", type=Path, help="one directory holding the round's launch records"
    )
    parser.add_argument(
        "--record",
        type=Path,
        action="append",
        default=[],
        help="one exact launch-record path; repeatable",
    )
    parser.add_argument(
        "--resolution",
        type=Path,
        help=f"the pre-launch resolution record (default: <records>/{RESOLUTION_FILENAME})",
    )
    parser.add_argument(
        "--runtime",
        choices=native_runtimes(),
        help="the native record format, when the declared resolution does not name it",
    )
    parser.add_argument("--wave", type=int, help="restrict the comparison to one wave")
    parser.add_argument(
        "--cards",
        help="comma-separated card ids: restrict the comparison to their agents (a repair)",
    )
    parser.add_argument("--json", action="store_true", help="emit the rows as JSON")
    return parser


def _runtime_for(
    record: Path, declaration: Declaration | None, fallback: str | None
) -> str:
    if declaration is not None:
        entry = declaration.by_record(record.name)
        if entry is not None and entry.runtime:
            return entry.runtime
        if declaration.runtime:
            return declaration.runtime
    if fallback:
        return fallback
    raise TierHonouringError(
        f"no runtime for {record.name}: name it in the declared resolution or pass --runtime"
    )


def main(argv: Sequence[str] | None = None) -> int:
    from tools import round_evidence

    args = _parser().parse_args(list(argv) if argv is not None else sys.argv[1:])
    try:
        guide = args.guide.read_text(encoding="utf-8")
    except OSError as error:
        print(
            f"tier honouring: cannot read guide {args.guide}: {error}", file=sys.stderr
        )
        return EXIT_REFUSED
    try:
        declaration = find_declaration(directory=args.records, explicit=args.resolution)
        launch = _launch_input(declaration)
        if launch.get("verification") and type(launch.get("wave")) is int:
            wave, selected = launch["wave"], launch.get("cards")
            projected = round_evidence.repair_wave_plan(
                guide, wave, selected, launch["verification"]
            )
            if projected != guide and (supplement := launch.get("measurement_repairs")):
                root = (
                    launch.get("root")
                    or round_evidence.git(
                        args.guide.parent, "rev-parse", "--show-toplevel"
                    )
                    .decode()
                    .strip()
                )
                projected = round_evidence.repair_guide_text(
                    Path(root),
                    args.guide,
                    supplement,
                    launch["verification"],
                    wave=wave,
                    cards=selected,
                    recheck_readers=False,
                )
            guide = projected
        plan = read_plan(guide)
        paths = collect_record_paths(
            directory=args.records, explicit=args.record, kept=kept_records(declaration)
        )
        records = [
            read_record(path, _runtime_for(path, declaration, args.runtime))
            for path in paths
        ]
    except ValueError as error:
        print(f"tier honouring: {error}", file=sys.stderr)
        return EXIT_REFUSED
    cards = (
        frozenset(
            normalise_card(card) for card in args.cards.split(",") if card.strip()
        )
        if args.cards
        else None
    )
    comparison = compare(
        plan, records, declaration, wave=args.wave, cards=cards, guide=args.guide
    )
    _emit(comparison, as_json=args.json, quiet=args.mode == "check")
    return comparison.exit_code


if __name__ == "__main__":  # pragma: no cover - CLI entry point
    raise SystemExit(main())
