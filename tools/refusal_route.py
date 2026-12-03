"""The one composer of a refusal's `Next:` tail.

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03`: a chain
refusal's message ends with the lawful next step, `Next: <exact command>`, or,
when the toolkit has none, `Next: none at <version> — report it (toolkit-repair)`.
Only that "none" form sends the consumer to report it. This module imports
nothing from the lifecycle files that raise, so each of them can import it;
`tests.test_refusal_route_census` reads every raise site of those files for it.
"""

from __future__ import annotations

from pathlib import Path

TOOLKIT_ROOT = Path(__file__).resolve().parents[1]
REPAIR_SKILL = "toolkit-repair"


def next_step(command: str | None = None, *, root: Path = TOOLKIT_ROOT) -> str:
    """The tail a refusal's message ends with: its command, or none at this version."""

    if command is not None:
        return f"Next: {command}"
    version = (root / "version.txt").read_text(encoding="utf-8").strip()
    return f"Next: none at {version} — report it ({REPAIR_SKILL})"
