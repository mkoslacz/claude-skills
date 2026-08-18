#!/usr/bin/env python3
"""Measure the instruction bytes paid when a SKILL.md is invoked."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

TARGET_BYTES = 30_000
HARD_CAP_BYTES = 50_000

# The one format a `TARGET_EXEMPTIONS` reason is allowed to record its figure in:
# a thousands-separated integer immediately followed by " B" at the very start of
# the string (e.g. "39,579 B measured 2026-08-03 ..."). `recorded_bytes` accepts
# only this shape and nothing looser, so the rule lives in one place instead of
# being re-guessed at every call site.
_FIGURE_RE = re.compile(r"^([\d,]+) B\b")

# The target's one waiver mechanism (OP-03). A skill named here may sit over the
# 30,000 B target, never over the hard cap, and only while its recorded
# measurement still holds: `stale_exemptions` fails the run once the skill drops
# back under the target, *or* once its recorded figure stops matching the live
# measurement (IV-06/IMPL-4) — a reviewed exemption whose number nobody checks
# is a guard that cannot fail. The hard cap has no waivers. An entry states the
# measurement and the reason the mandatory path cannot shrink; add one only with
# a review, mirroring the npm-audit policy.
TARGET_EXEMPTIONS: dict[str, str] = {
    "design-prototype": (
        "43,714 B measured 2026-08-07 (docs/audits/operator-findings-20260806-2119.md"
        "#OP-01/#OP-03/#OP-05 and docs/audits/operator-findings-20260807-1423-"
        "design-prototype-comment-controls.md#OP-01/#OP-02): the toolkit's one "
        "build skill carries its whole "
        "build spine in SKILL.md, and two contract-test suites "
        "(tests/test_design_prototype_scaffold_contract.py, "
        "tests/test_design_prototype_stakeholder_loop.py) slice and pin named "
        "phase sections of that file — PHASE 0, 6, 9, 11 and 12 — so the "
        "material cannot move to on-demand references; "
        "the unpinned remainder is the other phases, the gotchas and the "
        "workshop rules, which cannot reach the target alone. PHASE 11 keeps "
        "the binding anchor-first, exact-owner, and deletion rules; its "
        "expandable rollout, field bounds, Rules boundary, and restoration "
        "detail are conditionally loaded from "
        "references/design-prototype-review-pages.md"
    ),
    "vault-review": (
        "30,264 B measured 2026-08-18 (docs/audits/code-review-report-v11.md#CR-33, IMPL-08 of "
        "docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md): a conditional citation "
        "of references/runtime-execution.md, +98 B, so the agent-launching skill resolves a tier "
        "without pulling that 19.7 KB file onto the mandatory path. Was 30,166 B measured "
        "2026-08-05 (docs/audits/code-review-report-v12.md#CR-05): "
        "the five-field `## Handoff` block this skill's documented report template was "
        "missing is what made a report written verbatim from it an INACTIVE artifact — "
        "its findings never entered the graph and `check` exited 0. A report template "
        "cannot move to an on-demand reference, because the skill emits the template it "
        "documents; that is the same constraint design-prototype's entry records. This "
        "skill already took the shrink rather than an exemption once (29,979 -> 29,554 B, "
        "cutting `## TIPS FOR THE REVIEWER` as a third restatement of rules that survive "
        "at their canonical homes), and what remains is procedure and citations with no "
        "equivalent restatement left to cut — so the second option is the honest one here. "
        "166 B over; the hard cap is untouched and unwaivable"
    ),
}


@dataclass(frozen=True)
class Measurement:
    skill: str
    bytes: int
    status: str


def discover(root: Path) -> list[Path]:
    return sorted(
        path
        for path in root.glob("*/SKILL.md")
        if path.parent.name not in {"node_modules", ".git"}
    )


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

    measurements = [measure(path) for path in discover(args.root.resolve())]
    if args.json:
        print(json.dumps([asdict(item) for item in measurements], indent=2))
    else:
        for item in measurements:
            print(f"{item.skill:24} {item.bytes:7} B  {item.status}")
        total = sum(item.bytes for item in measurements)
        largest = max(measurements, key=lambda item: item.bytes, default=None)
        print(f"total: {total} B")
        if largest:
            print(f"largest: {largest.skill} ({largest.bytes} B)")
        print(f"target: {TARGET_BYTES} B | hard cap: {HARD_CAP_BYTES} B")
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
    return 1 if over_target or over_cap or stale else 0


if __name__ == "__main__":
    raise SystemExit(main())
