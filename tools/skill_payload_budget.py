#!/usr/bin/env python3
"""Measure the instruction bytes paid when a SKILL.md is invoked."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from dataclasses import asdict, dataclass
from decimal import Decimal
from pathlib import Path
from typing import TypedDict

# Raise decision: IMPL-28, docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md; 30,000 -> 33,000 on 2026-08-19.
# Raise decision: docs/audits/operator-findings-20260903-0825-payload-target-saturated.md#OP-01; 33,000 -> 37,000 on 2026-09-03.
# IV-19 re-record, IMPL-30 of merged-review-v6. Both cited inputs above were typed at decision
# time and NEITHER reproduces on the delivered tree; the conclusion does, so only the inputs are
# refreshed and TARGET_BYTES itself is untouched. Both readings below were measured at
# 8eed36e498fa3e57509d629dd5764fccde46fe18, and the commit that records them changes no SKILL.md
# and no references/*.md, so they hold on it too.
#   (a) `python3 tools/skill_payload_budget.py | grep '^start-impl'` -> `start-impl 36298 B ok`.
#       It is the largest non-exempt skill, 702 B under the target. 33,596 B was a projection of
#       a tree that never existed: waves 1-4 of merged-review-v6 grew start-impl past it. The
#       same formula would ask for 36,298 * 1.10 = 39,927.8 -> 40,000 today, and it is
#       deliberately NOT re-applied -- see "Why not a refactor this time" below.
#   (b) delivery-family headroom:
#       85,931 B (ceiling 255,000, live maximum 169,069 B). The cited 9,224 B predates commit
#       3d8e8bf, which raised the delivery ceiling 170,000 -> 255,000 on an operator decision.
# Why not a refactor this time. The paragraph above already reserved that option -- "a refactor of
# the delivery family remains available as its own finding and its own round" -- and it remains
# the right answer for a THIRD raise. It was not taken here because the round was open with four
# implemented cards waiting, and a refactor is its own finding and its own round by that same
# paragraph's terms. Applying this formula a third time would turn an escape hatch into the
# routine; the next occurrence should split the delivery family instead.
# What did not move. HARD_CAP_BYTES stays 50,000, still with no waivers. TARGET_EXEMPTIONS keeps
# its single entry: design-prototype is 43,942 B, which stays ABOVE 37,000, so the exemption does
# not go stale -- checked rather than assumed, because `stale_exemptions` fails the run on an
# entry whose skill has dropped back under the target.
#
# Raised 37,000 -> 43,900 on 2026-09-04 by IMPL-1 of
# docs/impl-guides/operator-findings-20260904-1619-payload-target-impl-guide-20260904-1624.md,
# sourced to docs/audits/operator-findings-20260904-1619-payload-target-blocks-work.md#OP-01.
#
# THIS NUMBER IS AN OPERATOR DECISION TAKEN AGAINST THE MEASUREMENT, in the same sense the
# 30,000 -> 33,000 entry above uses those words. Both inputs of the formula reproduce today and
# BOTH GIVE 41,000, not 43,900:
#   (a) the live largest non-exempt skill:
#       python3 tools/skill_payload_budget.py --json -> start-impl 36,985 B
#       36,985 * 1.10 = 40,683.5 -> 41,000
#   (b) affordability, the binding context family:
#       start-impl 172,876 B; headroom 82,124 B under 255,000 B
# 41,000 was rejected for a measured reason, not a preference: it buys start-impl 4,015 B, and the
# 3,989 B the previous raise bought was consumed in 31.0 hours (32,996 B at 18ede85 to 36,985 B at
# f81958a, 128.6 B/h). 43,900 buys 6,915 B, about 54 hours at that rate.
#
# THE STANDING OBJECTION ABOVE IS ANSWERED, NOT DELETED. That line -- "the next occurrence should
# split the delivery family instead" -- is left exactly as written, because it records what was
# believed then. What was measured against it, by four independent lenses each re-run by an
# adversarial refuter: splitting the delivery family addresses the per-FAMILY context ceiling, the
# summed bytes of a skill's whole mandatory invocation set, while this constraint is the byte length
# of ONE FILE. `delivery` sits at 172,876 B against a 255,000 B ceiling, 67.8%, the loosest of the
# five families; splitting it relieves no bytes of a per-file target. IV-11 already recorded
# that conflation. The warning against a third raise stands.
#
# WHY 43,900 AND NOT MORE. `design-prototype` is 43,942 B and is the single TARGET_EXEMPTIONS entry.
# `stale_exemptions` fails the run on `item.bytes <= TARGET_BYTES`, so any target at or above 43,942
# makes that entry stale, forces its deletion, and makes design-prototype the binding non-exempt
# skill -- the one file recorded here as unable to shrink, whose historical maximum is 44,021 B.
# Simulated over tests.test_skill_payload_budget, tests.test_version_consistency and
# tests.test_tests_review_contract (124 tests, 2 pre-existing failures): 41,000 and 43,900 each give
# 5, while 44,400 gives 11 and 44,400 with the exemption emptied gives 15.
#   KNOWN FRAGILITY, recorded rather than left to be discovered: 43,900 leaves design-prototype only
#   42 B above the target. If that file ever loses 43 bytes the exemption goes stale and the run
#   fails naming it. That is the mechanism working, not a false alarm -- below the target the
#   exemption is genuinely unnecessary -- but the fix is then to delete the entry, and the 15-test
#   cascade above is what that costs.
#
# What did not move. HARD_CAP_BYTES stays 50,000, still with no waivers. TARGET_EXEMPTIONS keeps its
# single entry: design-prototype at 43,942 B stays ABOVE 43,900, checked rather than assumed.
#
# What this raise does NOT discharge. It is a stopgap and is recorded as one. OP-02 of the same
# source books the extraction that would make it unnecessary -- 3,647 B of explicitly conditional
# level-3 sections in impl-guide/SKILL.md and 0 B in start-impl/SKILL.md, re-measured after a
# fence-blind heading slicer had inflated the same quantity to 17,271 B -- deferred to its own
# round. Nor does it discharge docs/audits/operator-decisions-20260903-0839.md's committed `landed`
# row, which names the delivery-family refactor as the answer to this trigger.
#
# Raised 43,900 -> 48,000 on 2026-09-07 by IMPL-3 of
# docs/impl-guides/operator-findings-20260907-1003-round-13-package-impl-guide-20260907-1127.md,
# sourced to docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-04.
#
# WHY THE ENTRY BELOW GOES. `design-prototype` was the single `TARGET_EXEMPTIONS` entry, and its
# skill left this repository in the same round (`OP-01`): `stale_exemptions` fails the run on an
# entry whose skill has dropped back under the target, and an entry whose skill no longer exists
# on disk fails it the same way -- there is no state in which a departed skill's entry stays live.
# The entry is deleted outright, not shrunk or reworded.
#
# WHAT THE RE-DERIVATION USES. With the exemption gone the largest surviving skill is
# start-impl/SKILL.md at 43,350 B, which left only 550 B of headroom under the old 43,900 B
# target -- and two findings of this same round (`OP-08`, `OP-18`) add text to that exact file, so
# holding 43,900 would block them and push a writer to trim its own deliverable to fit, rather
# than the target moving to fit real work. This module's own headroom rule, already used by the
# two raises above, is largest surviving skill x 1.10, rounded up to the next 1,000 B:
#   43,350 * 1.10 = 47,685 -> 48,000.
#
# THE ALTERNATIVE WEIGHED AND REJECTED: holding 43,900. It is not a neutral no-op -- it leaves the
# binding skill exactly 550 B of headroom against two findings of this same round that grow it,
# which is the trigger this rule exists to answer, not a reason to sit still. Waiting for a future
# round to raise it only after start-impl breaches would repeat the reactive pattern the
# 30,000 -> 33,000 and 33,000 -> 37,000 raises above already recorded, timed by whichever card
# happens to trip the target rather than by the headroom the formula itself defines.
#
# What did not move. HARD_CAP_BYTES stays 50,000, still with no waivers. There is no longer a live
# exemption to check for staleness; a future skill that cannot shrink below the target earns a new,
# reviewed TARGET_EXEMPTIONS entry rather than a reuse of this one.
# Largest non-exempt skill x 1.10, rounded up to 1,000 B (derivation above).
TARGET_BYTES = 48_000
# Absolute cap; no waivers.
HARD_CAP_BYTES = 50_000
# The census measured 4,322,056 B at 01853a6d. Mateusz authorized this allowance
# on 2026-12-13 to leave room for the review concurrency and cycle replay fixes.
ORCHESTRATION_CODE_CAP_BYTES = 4_420_000

# The rule every raise above states in prose, now executable (OP-04): the largest
# surviving non-exempt skill x 1.10, rounded up to the next 1,000 B. `derived_target`
# applies it on every run so the number justifying `TARGET_BYTES` stops being a
# comment nothing re-derives.
HEADROOM_RULE_MULTIPLIER = 1.10

# The trigger `D-42` of this cycle's decision register states verbatim — "a value
# under 500 B means this decision is due". It is cited, not chosen here: below this
# much headroom the target is saturated and the decision it names is owed.
HEADROOM_FLOOR_BYTES = 500

# The one format a `TARGET_EXEMPTIONS` reason is allowed to record its figure in:
# a thousands-separated integer immediately followed by " B" at the very start of
# the string (e.g. "39,579 B measured 2026-08-03 ..."). `recorded_bytes` accepts
# only this shape and nothing looser, so the rule lives in one place instead of
# being re-guessed at every call site.
_FIGURE_RE = re.compile(r"^([\d,]+) B\b")

# Reviewed exceptions may exceed TARGET_BYTES, never HARD_CAP_BYTES, only while size and necessity remain valid.
TARGET_EXEMPTIONS: dict[str, str] = {}


WORD = re.compile(r"\w+", re.UNICODE)
REFERENCE = re.compile(r"references/([A-Za-z0-9_.-]+\.md)")
EMPHASIS = re.compile(r"\*{1,3}|__")
IMPERATIVE_READ = re.compile(r"^(?:[-*]\s+|\d+\.\s+)?Read\b")
LIST_ITEM = re.compile(r"^([-*]|\d+\.)\s")
CONDITION_MARKERS = frozenset(
    {
        "if",
        "unless",
        "only",
        "optional",
        "optionally",
        "when",
        "whenever",
        "skip",
        "needed",
        "demand",
        "may",
    }
)


@dataclass(frozen=True)
class Measurement:
    skill: str
    bytes: int
    status: str


def discover(root: Path) -> list[Path]:
    """Each skill's `SKILL.md`: one per folder, or the repository's own at its root."""
    own = root / "SKILL.md"
    return sorted(
        path
        for path in (*root.glob("*/SKILL.md"), *([own] if own.is_file() else ()))
        if path.parent.name not in {"node_modules", ".git"}
    )


def all_words(text: str) -> set[str]:
    """Every word, length included: the condition markers contain `if`."""
    return set(WORD.findall(text.lower()))


def blocks(text: str) -> list[tuple[str, str, str]]:
    """(nearest heading, list lead-in, joined block) for every block of the body."""
    body = text.split("---\n", 2)[2] if text.startswith("---\n") else text
    collected: list[tuple[str, str, str]] = []
    heading = ""
    lead_in = ""
    current: list[str] = []

    def flush() -> None:
        nonlocal current
        if current:
            collected.append((heading, lead_in, " ".join(current)))
            current = []

    for raw in body.splitlines():
        line = raw.strip()
        if not line:
            flush()
            continue
        if line.startswith("#"):
            flush()
            heading, lead_in = line, ""
            continue
        if LIST_ITEM.match(line):
            if current and not LIST_ITEM.match(current[0]):
                joined = " ".join(current)
                if joined.endswith(":"):
                    lead_in = joined
            flush()
            current = [line]
            continue
        current.append(line)
    flush()
    return collected


def mandatory_references(text: str) -> set[str]:
    """Reference file names read on the non-conditional path.

    Emphasis is stripped per block, after the block/list segmentation above, so
    stripping can join sentences only inside one block and never merges list items.
    An imperative "Read X" sentence is judged on its own words alone — an
    instruction to read is mandatory regardless of heading context, unless the
    sentence itself is conditioned.
    """
    unconditional: set[str] = set()
    for heading, lead_in, block in blocks(text):
        for sentence in re.split(r"(?<=[.!?])\s+", EMPHASIS.sub("", block)):
            names = set(REFERENCE.findall(sentence))
            if not names:
                continue
            if IMPERATIVE_READ.match(sentence.strip()) and not (
                all_words(sentence) & CONDITION_MARKERS
            ):
                unconditional |= names
                continue
            context = all_words(f"{heading} {lead_in} {sentence}")
            if not context & CONDITION_MARKERS:
                unconditional |= names
    return unconditional


def invocation_files(skill_path: Path) -> list[Path]:
    references = skill_path.parent.parent / "references"
    return [skill_path] + [
        references / name
        for name in sorted(mandatory_references(skill_path.read_text(encoding="utf-8")))
        if (references / name).is_file()
    ]


def invocation_bytes(skill_path: Path) -> int:
    return sum(path.stat().st_size for path in invocation_files(skill_path))


class FamilyContextCost(TypedDict):
    ceiling_bytes: int
    measured_max_bytes: int
    measured_max_skill: str
    headroom_bytes: int


def family_context_costs(root: Path) -> dict[str, FamilyContextCost]:
    fixture = root / "tests/fixtures/skill-behaviour/families.json"
    if not fixture.is_file():
        return {}
    families = json.loads(fixture.read_text(encoding="utf-8"))["families"]
    costs: dict[str, FamilyContextCost] = {}
    for family, spec in families.items():
        ceiling = spec.get("ceiling_bytes")
        if ceiling is None:
            continue
        measured, skill = max(
            (invocation_bytes(root / skill / "SKILL.md"), skill)
            for skill in spec["skills"]
        )
        costs[family] = {
            "ceiling_bytes": ceiling,
            "measured_max_bytes": measured,
            "measured_max_skill": skill,
            "headroom_bytes": ceiling - measured,
        }
    return costs


def measure_orchestration_code(root: Path) -> int:
    """Total UTF-8 bytes of orchestration Python under `tools/` and `references/`."""
    total = 0
    for folder in ("tools", "references"):
        directory = root / folder
        if not directory.is_dir():
            continue
        for path in directory.rglob("*.py"):
            if path.is_file():
                total += len(path.read_bytes())
    return total


def measure(path: Path) -> Measurement:
    size = len(path.read_bytes())
    status = (
        "over-cap"
        if size > HARD_CAP_BYTES
        else "ok"
        if size <= TARGET_BYTES
        else "exempt-over-target"
        if path.parent.name in TARGET_EXEMPTIONS
        else "over-target"
    )
    return Measurement(path.parent.name, size, status)


def binding_measurement(measurements: list[Measurement]) -> Measurement | None:
    """The largest measurement the target actually binds.

    Exempt skills are excluded because the target does not bind them: an
    exemption lifts it for exactly that skill, so leaving one in would let a
    waived file drive the re-derivation of the number it is waived from.
    """
    candidates = [item for item in measurements if item.skill not in TARGET_EXEMPTIONS]
    if not candidates:
        return None
    return max(candidates, key=lambda item: item.bytes)


def derived_target(measurements: list[Measurement]) -> int:
    """Re-apply this module's own recorded headroom rule to the live tree.

    Largest non-exempt measurement x `HEADROOM_RULE_MULTIPLIER`, rounded up to
    the next 1,000 B — the arithmetic all four raises above state in prose and
    no run re-derived. An empty list returns 0 rather than raising: a root with
    no skill in it is not a defect of this rule.
    """
    binding = binding_measurement(measurements)
    if binding is None:
        return 0
    # Decimal, not binary float: 90_000 * 1.10 evaluates to 99000.00000000001 in
    # float, which rounds the rule's answer up by a whole 1,000 B on any input
    # whose product lands exactly on a boundary.
    scaled = Decimal(binding.bytes) * Decimal(str(HEADROOM_RULE_MULTIPLIER))
    return math.ceil(scaled / 1000) * 1000


def headroom_shortfall(measurements: list[Measurement]) -> int:
    """How far under `HEADROOM_FLOOR_BYTES` the live headroom sits, or 0.

    The headroom is `TARGET_BYTES` minus the largest non-exempt measurement, and
    the floor is D-42's own trigger. A positive result means that decision is
    due; it never changes an exit status, because D-42 reserves a non-zero exit
    for "overdue" rather than "due".
    """
    binding = binding_measurement(measurements)
    if binding is None:
        return 0
    return max(0, HEADROOM_FLOOR_BYTES - (TARGET_BYTES - binding.bytes))


def recorded_bytes(reason: str) -> int:
    """Parse the byte figure a `TARGET_EXEMPTIONS` reason records.

    The only accepted shape is a thousands-separated integer immediately
    followed by " B" at the very start of the string (e.g. "39,579 B measured
    2026-08-03 ..."). A reason that does not open this way carries no
    parseable figure, and that is a defect of the entry, not a case to skip
    past silently — this raises rather than returning a sentinel a caller
    could accidentally treat as a real measurement.
    """
    match = _FIGURE_RE.match(reason)
    if not match:
        raise ValueError(f"exemption reason has no parseable byte figure: {reason!r}")
    return int(match.group(1).replace(",", ""))


def stale_exemptions(measurements: list[Measurement]) -> list[str]:
    """Exemption entries the current measurements no longer justify.

    An entry goes stale two ways, checked independently per skill: the skill
    dropped back under the target (or has no measurement at all), or it is
    still over target but its recorded figure no longer matches the live
    measurement. The second condition is what keeps the waiver's own number
    honest — without it a reviewed exemption could drift by any amount and
    this function would still report it as justified.
    """
    by_skill = {item.skill: item for item in measurements}
    stale: set[str] = set()
    for skill, reason in TARGET_EXEMPTIONS.items():
        item = by_skill.get(skill)
        if item is None or item.bytes <= TARGET_BYTES:
            stale.add(skill)
            continue
        if recorded_bytes(reason) != item.bytes:
            stale.add(skill)
    return sorted(stale)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    root = args.root.resolve()
    measurements = [measure(path) for path in discover(root)]
    orchestration_bytes = measure_orchestration_code(root)
    if args.json:
        print(json.dumps([asdict(item) for item in measurements], indent=2))
    else:
        for item in measurements:
            print(f"{item.skill:24} {item.bytes:7} B  {item.status}")
        total = sum(item.bytes for item in measurements)
        largest = max(measurements, key=lambda item: item.bytes, default=None)
        if not measurements:
            print("no SKILL.md in this folder or directly under it: nothing measured")
        print(f"total: {total} B")
        if largest:
            print(f"largest: {largest.skill} ({largest.bytes} B)")
        print(f"target: {TARGET_BYTES} B | hard cap: {HARD_CAP_BYTES} B")
        if orchestration_bytes:
            print(
                f"orchestration code: {orchestration_bytes} B | "
                f"cap: {ORCHESTRATION_CODE_CAP_BYTES} B"
            )
        binding = binding_measurement(measurements)
        if binding is not None and headroom_shortfall(measurements):
            rule_target = derived_target(measurements)
            unavailable = (
                f", over the {HARD_CAP_BYTES} B hard cap, which has no waivers — "
                "re-deriving the target is unavailable"
                if rule_target > HARD_CAP_BYTES
                else ""
            )
            print(
                f"headroom: {binding.skill} leaves {TARGET_BYTES - binding.bytes} B under "
                f"the {TARGET_BYTES} B target, under the {HEADROOM_FLOOR_BYTES} B floor; "
                f"the recorded rule re-derives {rule_target} B{unavailable}"
            )
        for family, cost in family_context_costs(root).items():
            ceiling = cost["ceiling_bytes"]
            headroom = cost["headroom_bytes"]
            if headroom * 10 < ceiling:
                print(
                    f"context: {family} leaves {headroom:,} B of its {ceiling:,} B limit"
                )
        for skill in sorted(TARGET_EXEMPTIONS):
            print(f"exempt over target: {skill} — {TARGET_EXEMPTIONS[skill]}")

    stale = stale_exemptions(measurements)
    over_target = [item for item in measurements if item.status == "over-target"]
    for item in over_target:
        print(
            f"target breach: {item.skill} measures {item.bytes} B; shrink it to "
            f"{TARGET_BYTES} B or add a reviewed TARGET_EXEMPTIONS entry",
            file=sys.stderr,
        )
    for skill in stale:
        print(
            f"stale exemption: {skill} no longer measures over the target, or its "
            "recorded figure no longer matches the live measurement; update or "
            "remove its TARGET_EXEMPTIONS entry",
            file=sys.stderr,
        )
    over_cap = any(item.status == "over-cap" for item in measurements)
    code_over_cap = orchestration_bytes > ORCHESTRATION_CODE_CAP_BYTES
    if code_over_cap:
        print(
            f"orchestration cap breach: tools/*.py + references/*.py measures "
            f"{orchestration_bytes} B, over the {ORCHESTRATION_CODE_CAP_BYTES} B cap; "
            "subtract obsolete code before adding more",
            file=sys.stderr,
        )
    return 1 if over_target or over_cap or stale or code_over_cap else 0


if __name__ == "__main__":
    raise SystemExit(main())
