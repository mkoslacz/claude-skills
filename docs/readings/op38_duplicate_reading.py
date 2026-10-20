"""Whether `guide_readings` emits one row per card (not per reading line), and
whether the real readiness check then refuses the resulting duplicate.

Run from the repository root: python3 -B - tools/wave_driver.py < <this file>

A card whose `#### Reading at guide time` block lists two lines sharing one
exact command -- the shape of the 16.3.1 guide's IMPL-14, which reads both
its own OP-14 reading and IV-01's reading with the same command -- makes
`guide_readings` return the same `(card, command)` pair twice, because it
walks every matched line in the block with no per-card dedup. The real
`close-round` `readings` step (`perform("readings")`) then writes one row per
tuple into `required-readings.json`, and `report_preflight.py`'s
`required_readings_errors` (reused by `verifier_readiness_errors`) refuses
the file for "duplicate required reading" -- the exact text the toolkit
produced and the orchestrator had to deduplicate by hand.

negative control: a card with two DIFFERENT commands in its reading block
produces two distinct, non-duplicate rows and no refusal.
"""

import sys
import unittest
from pathlib import Path

from tools import wave_driver as w
from tests.test_report_preflight import VerifierReadinessTests

assert Path(sys.argv[1]).resolve() == Path("tools/wave_driver.py").resolve()

SAME = "`python3 -B -c 'print(1)'`"
DIFFERENT_B = "`python3 -B -c 'print(2)'`"


def guide_with(second: str) -> str:
    return (
        "**Start profile:** default\n\n"
        "### IMPL-14: Shared card\n\n"
        "#### Reading at guide time\n"
        f"`OP-14` — Read how: {SAME}\n"
        f"`IV-01` — Read how: {second}\n"
    )


def duplicate(rows: list[tuple[str, str]]) -> bool:
    return len(rows) != len(set(rows))


same = w.guide_readings(guide_with(SAME))
different = w.guide_readings(guide_with(DIFFERENT_B))
out = [
    f"same-command rows for IMPL-14: {same} (duplicate={duplicate(same)})",
    f"different-command rows for IMPL-14: {different} (duplicate={duplicate(different)})",
]
case = VerifierReadinessTests()
case.setUp()
try:
    base_row = case.ready["required_readings"][0]
    case.ready["required_readings"] = [dict(base_row) for _ in same]
    refused = "; ".join(case.errors())
    label = "the deduplicated row" if len(same) == 1 else f"the {len(same)} rows"
    out.append(
        f"required_readings_errors on {label}: "
        + (
            "'duplicate required reading' in errors"
            if "duplicate required reading" in refused
            else "no refusal" + (f" ({refused})" if refused else "")
        )
    )
finally:
    case.directory.cleanup()
print("; ".join(out))
