"""The one composer of a refusal's `Next:` tail.

`docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03`: a chain
refusal's message ends with the lawful next step, `Next: <exact command>`, or,
when the toolkit has none, `Next: none at <version> — report it (toolkit-repair)`.
Only that "none" form sends the consumer to report it. This module imports
nothing from the lifecycle files that raise, so each of them can import it;
`tests.test_refusal_route_census` reads every raise site of those files for it.
A wrapper that embeds another refusal's text reads it through `untail`, so its
message still carries one tail, at its end.
"""

from __future__ import annotations

import re
from enum import StrEnum
from pathlib import Path
from typing import Any

TOOLKIT_ROOT = Path(__file__).resolve().parents[1]
REPAIR_SKILL = "toolkit-repair"
NONE_ROUTE_PREFIX = "none at "
#: A message's own `Next:` tail: the last one not inside a word, ending the message.
TAIL = re.compile(r"(?:; )?(?<!\w)Next: (?P<route>(?:(?!Next: )[^\n])+)\Z")


class HardInvariant(StrEnum):
    """The five closed categories that may stop a consumer run with a hard refusal.

    Any check outside these five categories is procedural or formatting-only and
    emits a non-blocking advisory warning via ``advisory_warning`` instead of
    halting the consumer run.
    """

    PRODUCT_GATE_RED = "product-gate-red"
    MISSING_INDEPENDENT_VERIFY = "missing-independent-verify"
    LIFECYCLE_LOSS_OR_MUTATION = "lifecycle-loss-or-mutation"
    OPERATOR_GATE_REQUIRED = "operator-gate-required"
    RUNTIME_UNAVAILABLE = "runtime-unavailable"


HARD_REFUSAL_INVARIANTS: frozenset[HardInvariant] = frozenset(HardInvariant)


def require_hard_invariant(invariant: HardInvariant | str) -> HardInvariant:
    """Validate that a hard refusal declares one of the five closed invariants."""

    if isinstance(invariant, HardInvariant):
        return invariant
    try:
        return HardInvariant(invariant)
    except ValueError as error:
        allowed = ", ".join(item.value for item in HardInvariant)
        raise ValueError(
            f"unknown hard-refusal invariant {invariant!r}; expected one of: {allowed}"
        ) from error


def advisory_warning(
    code: str, detail: str, *, route: str | None = None
) -> dict[str, Any]:
    """Build a structured non-blocking warning for non-invariant procedural notices."""

    clean_code = code.strip()
    clean_detail = detail.strip()
    if not clean_code or not clean_detail:
        raise ValueError("advisory warning requires non-empty code and detail")
    record: dict[str, Any] = {
        "severity": "warn",
        "blocking": False,
        "code": clean_code,
        "detail": clean_detail,
    }
    clean_route = route.strip() if route is not None else ""
    if clean_route:
        record["suggested_route"] = clean_route
    return record


def format_advisory_warning(code: str, detail: str, *, route: str | None = None) -> str:
    """Render one non-blocking advisory warning line without halting execution."""

    record = advisory_warning(code, detail, route=route)
    line = f"WARNING [{record['code']}]: {record['detail']}"
    if "suggested_route" in record:
        line = f"{line} (Suggested: {record['suggested_route']})"
    return line


def next_step(command: str | None = None, *, root: Path = TOOLKIT_ROOT) -> str:
    """The tail a refusal's message ends with: its command, or none at this version."""

    if command is not None:
        return f"Next: {command}"
    version = (root / "version.txt").read_text(encoding="utf-8").strip()
    return f"Next: none at {version} — report it ({REPAIR_SKILL})"


def handover_step(
    handover: object, command: str | None, *, root: Path = TOOLKIT_ROOT
) -> str:
    """The tail of a refusal that renders a BLOCKED handover: the route it names.

    ``command`` is the caller's exact rendering of ``handover.route``. Only a
    handover naming no route ends with the "none" form; one naming a route its
    caller left unrendered is a toolkit defect, refused here.
    """

    route = getattr(handover, "route", None)
    if route is None:
        return next_step(root=root)
    if command is None:
        raise ValueError(f"the handover names its {route} route; no command renders it")
    return next_step(command, root=root)


def untail(message: object, command: str | None = None) -> tuple[str, str | None]:
    """``message`` without its `Next:` tails, and the route its wrapper's tail names.

    A wrapper embedding another refusal ends with one tail: its own ``command``
    wins when it names one; otherwise the embedded refusal's own command is kept;
    with neither, the route is ``None`` and `next_step` writes the "none" form.
    A list or tuple of refusals is read part by part and joined with ``"; "``,
    keeping the first command any part names.
    """

    parts = message if isinstance(message, (list, tuple)) else [message]
    details, inner = [], None
    for part in parts:
        detail = str(part)
        while (match := TAIL.search(detail)) is not None:
            route = match["route"]
            if inner is None and not route.startswith(NONE_ROUTE_PREFIX):
                inner = route
            detail = detail[: match.start()]
        details.append(detail)
    return "; ".join(details), inner if command is None else command
