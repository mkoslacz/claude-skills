"""Refusal routes of `references/review-cycle-phase-contract.py`, read by name.

`tests.test_refusal_route_census` reads this table; its keys are functions, never
line numbers. The phase contract refuses lifecycle steps through
`ContractViolation`, outside the census's `…Error`/`…Refusal`/`…Blocked` calls,
so its three census sites are the argument guards below.
"""

from __future__ import annotations

COMPLETE = True

ROUTES: dict[str | tuple[str, str], tuple[str, str]] = {
    "dry_run_planned_sequence": (
        "unreachable",
        "three TypeErrors guard the argument types of a planning dry run that no "
        "tools/ module or reference calls, so no chain step reaches them; a caller "
        "passing a wrong type is a programming error, never a consumer's next step",
    ),
}
