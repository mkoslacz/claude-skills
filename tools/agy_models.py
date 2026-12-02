"""Antigravity (`agy`) model mapping and the protected-step boundary.

The mapping is Mateusz's operator decision of 2026-12-02 (source report
`operator-findings-20261202-1549-antigravity-runtime.md`, OP-01): "wszystko na
opus na neon, fable na carbon, haiku na hydrogen, sonnet na neon, zachowujemy
takie same efforty (chyba ze nie mapuje sie 1:1 to dobierz)", amended the same
day: Sonnet takes Neon one effort level below the level Opus would take, with a
floor of `low`, and under agy only Google models are resolved, never the
`claude-*` IDs agy also lists. It is code-owned
data, never prose in `references/runtime-execution.md`, so a tier resolved for
a Claude family reaches agy through exactly one reader.

An effort keeps its name where the agy line offers it; otherwise it takes the
strongest offered level at or below it. A family's step-down then lowers that
level within the line's offered levels, never below the lowest. agy carries the effort inside the model
ID (`gemini-4-neon-high`), so the resolved ID is the whole launch value. A live
`agy models` listing (`<id>\\t<label>` rows) is the availability check: an ID it
does not list is refused by line and effort, never replaced by a neighbour.

Protected delivery steps need Claude Code's Workflow transcripts or Codex's
native records; no agy launch and record adapter exists yet. `protected_step_refusal`
is the one message every protected entry point returns for the `antigravity`
runtime value, before any dispatch.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

ANTIGRAVITY_RUNTIME = "antigravity"
ID_PREFIX = "gemini-4"
EFFORT_ORDER = ("low", "medium", "high", "xhigh", "max")
FAMILY_LINES = {
    "opus": "neon",
    "sonnet": "neon",
    "fable": "carbon",
    "haiku": "hydrogen",
}
#: Levels a family steps down from the 1:1 level, within its line (amendment 1).
FAMILY_STEP_DOWN = {"sonnet": 1}
LINE_EFFORTS = {
    "neon": ("low", "medium", "high", "xhigh"),
    "carbon": ("low", "medium", "high"),
    "hydrogen": ("low", "medium", "high", "xhigh"),
}
PROTECTED_STEPS = {
    "writer-wave": "/start-impl writer waves",
    "report-signing": "report-kit/report-author signing",
    "launch-verify": "launch-verify and the protected verifier",
    "outcome-owner": "the protected outcome owner",
    "terminal-owner": "the terminal owner",
}


class AgyModelRefusal(ValueError):
    """A named refusal at the Antigravity model boundary."""


def family(model: str) -> str:
    """The Claude family a model ID or bare family token names."""

    from tools.launch_preconditions import claude_model

    token = model.strip().lower()
    identity = claude_model(token)
    name = identity.family if identity is not None else token
    if name not in FAMILY_LINES:
        raise AgyModelRefusal(
            f"AGY_FAMILY_UNMAPPED: {model!r} names no mapped Claude family; "
            f"mapped: {', '.join(FAMILY_LINES)}"
        )
    return name


def line_effort(line: str, effort: str) -> str:
    """The effort *line* offers for *effort*: the same, else the strongest below."""

    if effort not in EFFORT_ORDER:
        raise AgyModelRefusal(
            f"AGY_EFFORT_UNKNOWN: {effort!r} is not a Claude effort; "
            f"known: {', '.join(EFFORT_ORDER)}"
        )
    offered = LINE_EFFORTS[line]
    rank = EFFORT_ORDER.index(effort)
    below = [level for level in offered if EFFORT_ORDER.index(level) <= rank]
    if not below:
        raise AgyModelRefusal(
            f"AGY_EFFORT_UNOFFERED: agy line {line!r} offers no effort at or "
            f"below {effort!r}"
        )
    return below[-1]


def live_ids(listing: str) -> frozenset[str]:
    """Model IDs of an `agy models` listing: the first field of each tab row."""

    return frozenset(
        row.split("\t", 1)[0].strip()
        for row in listing.splitlines()
        if "\t" in row and row.split("\t", 1)[0].strip()
    )


def resolve(model: str, effort: str, listing: str | None = None) -> str:
    """The agy model ID a Claude model (or family) and effort launch as."""

    name = family(model)
    line = FAMILY_LINES[name]
    level = line_effort(line, effort)
    offered = LINE_EFFORTS[line]
    level = offered[max(0, offered.index(level) - FAMILY_STEP_DOWN.get(name, 0))]
    agy_id = f"{ID_PREFIX}-{line}-{level}"
    if listing is not None and agy_id not in live_ids(listing):
        raise AgyModelRefusal(
            f"AGY_MODEL_ABSENT: line {line!r} at effort {level!r} ({agy_id}) is "
            "not in the live `agy models` listing"
        )
    return agy_id


def table() -> list[tuple[str, str, str]]:
    """Every (family, Claude effort, agy ID) row of the operator mapping."""

    return [
        (name, effort, resolve(name, effort))
        for name in FAMILY_LINES
        for effort in EFFORT_ORDER
    ]


def protected_step_refusal(step: str, *runtimes: object) -> str | None:
    """The refusal for a protected *step* when any of *runtimes* is agy, else None."""

    if ANTIGRAVITY_RUNTIME not in runtimes:
        return None
    return (
        f"ANTIGRAVITY_PROTECTED_STEP: {PROTECTED_STEPS[step]} are not yet "
        "supported under Antigravity (planned: an agy launch and record adapter); "
        "run this step from a Claude Code or Codex session on the same repository "
        "(references/antigravity-runtime.md)"
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    resolving = commands.add_parser("resolve", help="print one agy model ID")
    resolving.add_argument("--model", required=True, help="Claude model ID or family")
    resolving.add_argument("--effort", required=True)
    resolving.add_argument(
        "--models-file", type=Path, help="saved `agy models` output to check against"
    )
    commands.add_parser("table", help="print the full operator mapping")
    args = parser.parse_args(argv)
    try:
        if args.command == "table":
            print("family\teffort\tagy model")
            for name, effort, agy_id in table():
                print(f"{name}\t{effort}\t{agy_id}")
            return 0
        listing = (
            args.models_file.read_text(encoding="utf-8")
            if args.models_file is not None
            else None
        )
        print(resolve(args.model, args.effort, listing))
        return 0
    except (AgyModelRefusal, OSError) as error:
        print(f"agy models: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
