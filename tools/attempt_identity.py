"""The one owner of a delivery attempt's identity (`operator-findings-20261203-1439` OP-01).

An attempt is one typed value with five components: its guide, its execution
feedback, its reader supplement, its attempt-context digest and its attempted
cards. Every derivation the lifecycle tools make of "the same attempt" reads it
from here: the delivery round, the budget cycle and the dispatch. A Workflow
launch number, a run id and a report minute stamp name records, never attempts,
so no function here reads one.

This module imports none of the tools that call it (`round_close`,
`wave_driver`, `inner_redispatch`, `round_evidence`); they pass in what they
parsed.
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.lifecycle_paths import canonical_ref
from tools.refusal_route import next_step
from tools.worker_terminal_record import canonical_json


@dataclass(frozen=True)
class AttemptIdentity:
    """One delivery attempt, compared component by component in `compare`."""

    guide: str | None
    #: A launch's verification, or the members of a report's Source after its guide.
    feedback: object
    #: The reader supplement (`measurement_repairs`, `Measurement repair supplement`).
    supplement: object
    #: `attempt_context_digest` of the context, or the unreadable value itself.
    context: object
    cards: tuple[str, ...]


def compare(
    left: AttemptIdentity, right: AttemptIdentity
) -> dict[str, tuple[Any, Any]]:
    """Each component on which two identities differ, with both values; empty when equal."""
    return {
        field.name: (getattr(left, field.name), getattr(right, field.name))
        for field in fields(AttemptIdentity)
        if getattr(left, field.name) != getattr(right, field.name)
    }


def context_binding(context: Mapping[str, Any]) -> dict[str, Any]:
    """The coordinates both current and older preflights bind."""
    inputs = context.get("inputs", {})
    state = context.get("state") or {}
    return {
        "inputs": {
            key: canonical_ref(value) if isinstance(value, str) else value
            for key in ("guide", "verification", "ledger", "supplement")
            if (value := inputs.get(key)) is not None
        },
        "cards": sorted(map(canonical_ref, context["attempted_cards"])),
        "corrections": context.get("measurement_corrections", []),
        "round": context.get("delivery_round", state.get("next_attempt")),
        "base": context.get("base"),
        "reservation": context.get("reservation"),
    }


def attempt_context_digest(context: object, *, binding: bool = False) -> str | None:
    """One attempt context's identity: the SHA-256 of its canonical JSON.

    Every reader reads the parsed `repair-preflight` result, never its path, and
    that command prints exactly this form, so the digest is its file's SHA-256.
    Dispatch compares the binding instead, since the resume display can change.
    Two paths holding one result are one context
    (`pragmatic-review-report-v163.md#CR-01`). None when absent or unreadable.
    """
    if not isinstance(context, (str, Path)) or not str(context):
        return None
    try:
        value = json.loads(Path(context).read_text(encoding="utf-8"))
        if (
            binding
            and isinstance(value, dict)
            and {
                "attempted_cards",
                "inputs",
            }
            <= value.keys()
        ):
            value = context_binding(value)
    except (OSError, ValueError, TypeError, AttributeError):
        return None
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def record_value(record: Mapping[str, Any], key: str) -> Any:
    """Read a field from a launch, collection or reservation record."""
    return record.get(key)


def dispatch_identity(launch: Mapping[str, Any]) -> AttemptIdentity:
    """The attempt one launch input declares: guide, verification, supplement, context.

    The context is its content, never its path; an unreadable one keeps its value.
    A launch input names no attempted cards, so a dispatch identity carries none.
    A round a pre-verify act resumes is fed by that act (`resumes`), not the
    stopped attempt's verification.
    """
    value = record_value(launch, "attempt_context")
    return AttemptIdentity(
        guide=launch.get("guide"),
        feedback=launch.get("resumes") or launch.get("verification"),
        supplement=launch.get("measurement_repairs"),
        context=attempt_context_digest(value, binding=True) or value,
        cards=(),
    )


def same_dispatch(other: Mapping[str, Any], declared: Mapping[str, Any]) -> bool:
    """Whether two launch inputs dispatch one attempt."""
    return not compare(dispatch_identity(other), dispatch_identity(declared))


def same_dispatch_label(left: Mapping[str, Any], right: Mapping[str, Any]) -> bool:
    """Whether two records carry the same dispatch label."""
    return bool(record_value(left, "dispatch") == record_value(right, "dispatch"))


def attempt_runs(
    current_run: str,
    declared: Mapping[str, Any],
    runs: Iterable[tuple[str, dict[str, Any], Path]],
) -> list[tuple[str, dict[str, Any], Path]]:
    """Return this attempt's runs through the current wave, excluding itself."""
    current_wave = record_value(declared, "wave")
    if type(current_wave) is not int:
        return []
    selected: list[tuple[str, dict[str, Any], Path]] = []
    for run_id, launch, collection in runs:
        wave = record_value(launch, "wave")
        if (
            run_id != current_run
            and type(wave) is int
            and wave <= current_wave
            and same_dispatch(launch, declared)
        ):
            selected.append((run_id, launch, collection))
    return selected


def dispatch_holders(
    runs: Iterable[tuple[Path, Any]], dispatch: object, *, record: object = None
) -> Iterator[Path]:
    """The runs whose parsed Workflow calls already carry *dispatch*, lazily, in order.

    A run's calls hold a dispatch through their `execution_budget`. Calls that
    could not be read (``None``) or are malformed hold every dispatch, so such a
    run is never taken to be free. With a *record*, a call whose own record is a
    different non-empty string belongs to another cycle and holds nothing; a
    missing or malformed record still holds.
    """
    for run, calls in runs:
        try:
            budgets = [call.get("execution_budget") or {} for call in calls]
            labels = {
                budget.get("dispatch")
                for budget in budgets
                if record is None
                or not (
                    isinstance(other := budget.get("record"), str)
                    and other
                    and other != record
                )
            }
        except (AttributeError, TypeError):
            labels = {dispatch}
        if dispatch in labels:
            yield run


def combined_cards(declared: Sequence[Iterable[str] | None]) -> tuple[str, ...]:
    """One attempt's attempted cards over its runs' declarations, in first-declared order.

    Empty when any run declares none, because that run's cards are then unknown.
    Unlike `report_identity`, the order is kept: the records written from it keep it.
    """
    if any(not cards for cards in declared):
        return ()
    return tuple(dict.fromkeys(card for cards in declared for card in cards or ()))


def combined_record_cards(records: Iterable[Mapping[str, Any]]) -> tuple[str, ...]:
    """Return a record set's cards using the same completeness rule as combined_cards."""
    return combined_cards([record_value(record, "cards") for record in records])


def report_identity(
    sources: Sequence[str], supplement: object, cards: Iterable[str]
) -> AttemptIdentity:
    """The attempt an implementation report states: its Source, supplement and cards.

    The Source's first member is the guide; the rest, one previous verification-chain
    head when well formed, is its execution feedback.
    """
    return AttemptIdentity(
        guide=sources[0] if sources else None,
        feedback=tuple(sources[1:]),
        supplement=supplement,
        context=None,
        cards=tuple(sorted(set(cards))),
    )


def same_report_revision(
    old: AttemptIdentity,
    new: AttemptIdentity,
    *,
    results: tuple[str | None, str | None],
    rounds: tuple[tuple[str, ...] | None, tuple[str, ...] | None],
    head_corrected: Callable[[], bool],
    supplement_corrected: Callable[[], bool],
    continued: Callable[[], bool] | None,
) -> bool:
    """Whether ``new`` restates ``old`` as the same attempt, never new cost.

    It keeps the attempted cards (never none), the delivery round and the Source,
    unless ``head_corrected`` (only the previous head changed), and the reader
    supplement, unless ``supplement_corrected``. A report with no result commit
    needs both rounds. A changed result needs equal Sources, both rounds and the
    ``continued`` proof of one initial attempt. The callables run only when reached.
    """
    differs = compare(old, new)
    old_round, new_round = rounds
    if (
        "cards" in differs
        or not old.cards
        or (not results[0] and (old_round is None or new_round is None))
        or (("guide" in differs or "feedback" in differs) and not head_corrected())
        or ("supplement" in differs and not supplement_corrected())
        or (old_round is not None and new_round is not None and old_round != new_round)
    ):
        return False
    return results[0] == results[1] or (
        continued is not None
        and old_round is not None
        and new_round is not None
        and "guide" not in differs
        and "feedback" not in differs
        and continued()
    )


def delivery_rounds(implementations: Sequence[str], *, first: int) -> list[int]:
    """Each chain link's delivery round, by attempt order alone.

    A link whose implementation report differs from its predecessor's opens the
    next round; one reusing it is a re-measurement and keeps the round. A
    report's own `**Delivery round:**` ordinal is an author's label and is never
    read here (pragmatic v155 CR-01).
    """
    rounds: list[int] = []
    previous: str | None = None
    for implementation in implementations:
        identity = canonical_ref(implementation)
        if not rounds:
            rounds.append(first)
        else:
            rounds.append(rounds[-1] + (identity != previous))
        previous = identity
    return rounds


def prepare_command(request: str = "<request>") -> str:
    """`wave_driver.py prepare`, the route that reserves a writer batch, for *request*."""
    return (
        "python3 <resolved-toolkit>/tools/wave_driver.py prepare "
        f"<guide> <wave> <base> --execution-budget {request}"
    )


def cycle_identity_error(
    kind: str, cycle: int, used: int, effective: int
) -> str | None:
    """The per-row cycle identity rules shared by admission and replay, or a refusal.

    A refusal names the requested cycle, the used one and the lawful ones, and
    ends with the reservation command at the lawful cycle; the BLOCKED refusal
    keeps the `Next:` `_cycle_rule` gives it.
    """
    error = _cycle_rule(kind, cycle, used, effective)
    if error is None or "Next: " in error:
        return error
    if kind == "planned":
        lawful, cycles = "cycle 0", "0"
    elif kind == "integration":
        lawful, cycles = f"cycle {used}, the current one", str(used)
    elif used:
        lawful = (
            f"cycle {used} for another wave of this attempt, or cycle {used + 1} "
            "for the next attempt of this (guide, feedback) pair"
        )
        cycles = f"{used} or {used + 1}"
    else:
        lawful, cycles = "cycle 1, this pair's first", "1"
    spent = f"cycle {used} used" if used else "no cycle used yet"
    return (
        f"{error}: cycle {cycle} requested, {spent}; the lawful cycle is {lawful}"
        f"; {next_step(prepare_command(f'<request with cycle {cycles}>'))}"
    )


def _cycle_rule(kind: str, cycle: int, used: int, effective: int) -> str | None:
    """The budget cycle one reservation row may read, or its bare refusal.

    A `planned` row reads cycle 0, an `integration` row the current cycle, and a
    `hunt` or `repair` row a cycle in {used, used + 1} and at least 1, never above
    the effective limit. Replay of committed rows reads this bare form.
    """
    if kind == "planned" and cycle != 0:
        return (
            "INNER_REDISPATCH: repeated planned work must be an explicit repair cycle"
        )
    if kind == "integration" and cycle != used:
        return "INNER_REDISPATCH: integration must retain the current cycle"
    if kind in {"hunt", "repair"}:
        if cycle < 1 or cycle not in {used, used + 1}:
            return "INNER_REDISPATCH: extra passes must retain consecutive cycle identities"
        if cycle > effective:
            return (
                "INNER_REDISPATCH BLOCKED: extra cycle "
                f"{cycle} exceeds {used}/{effective} spent; extra launch denied. "
                "Formal-verifier readiness is not established by this launch input. "
                "Next: existing draft report preflight and before-verifier readiness; "
                "only a passing result admits formal impl-verify"
            )
    return None


def replay_cycle_identities(
    rows: Sequence[tuple[str, ...]],
    guide: str,
    feedback: str,
    bound: int,
    effective_at: Callable[[int], int],
) -> str | None:
    """Check one attempt's reservation rows in ledger order at each row's grant limit.

    A row is ``(guide, feedback, bound, cycle, kind, …)``; ``effective_at(index)``
    is the effective limit as of row ``index``.
    """
    used = 0
    for index, row in enumerate(rows):
        if row[:2] != (guide, feedback):
            continue
        if int(row[2]) != bound:
            return "INNER_REDISPATCH: attempt limit changed; budget cannot be raised mid-attempt"
        error = _cycle_rule(row[4], int(row[3]), used, effective_at(index))
        if error is not None:
            return error
        used = max(used, int(row[3]))
    return None
