"""Refusal routes of `tools/inner_redispatch.py`, read by name.

`tests.test_refusal_route_census` reads this table; its keys are functions, or a
function and a message prefix, never line numbers. Every other raise of the file
ends with the `Next:` tail `tools/refusal_route.py` composes.
"""

from __future__ import annotations

COMPLETE = True

_LEDGER_MIRROR = (
    "it refuses the committed execution ledger's code-owned cost, abandonment and "
    "amendment sections; the only step that commits them, admit's reservation or "
    "amend's grant, runs this reader on the bytes it commits first"
)

ROUTES: dict[str | tuple[str, str], tuple[str, str]] = {
    "_rows": ("mirrored", _LEDGER_MIRROR),
    "_abandonments": ("mirrored", _LEDGER_MIRROR),
    "_validate_abandonments": ("mirrored", _LEDGER_MIRROR),
    "_cost_tail": ("mirrored", _LEDGER_MIRROR),
    "_append_abandonment": (
        "mirrored",
        "it runs inside admit's reservation, after _abandonments read the same "
        "committed table header, and admit reads its result again before committing",
    ),
    "_amendments": ("mirrored", _LEDGER_MIRROR),
    "_effective_limit_as_of": ("mirrored", _LEDGER_MIRROR),
    (
        "_attempt_feedback",
        "INNER_REDISPATCH: feedback lacks valid card verification evidence",
    ): (
        "mirrored",
        "it refuses a committed verification report the staged-role gate admitted; "
        "that gate runs the same finding_guard artifact reader before the report "
        "commits",
    ),
    ("_attempt_feedback", "{str(error)}"): (
        "correctable",
        "it carries round_close._refuse_verification_successor's refusal verbatim: "
        "the supplied feedback has a committed verification successor, which that "
        "message names as the feedback to pass; its tail is IMPL-14's",
    ),
    ("admit", "INNER_REDISPATCH: attempt limit changed"): (
        "correctable",
        "the committed guide's limit differs from this attempt's committed rows; its "
        "Next: names the operator budget amendment (--amend-request), the one "
        "lawful raise of a recorded limit",
    ),
    ("admit", "INNER_REDISPATCH: {error}"): (
        "correctable",
        "it carries round_close.cost_predecessor's refusal of the ledger's committed "
        "Cost predecessor verbatim; that message and its tail are IMPL-14's",
    ),
    ("admit", "INNER_REDISPATCH: the phase oracle refuses this target-IV replan:"): (
        "live",
        "it refuses a replan dispatch not yet reserved, carrying resume's own "
        "refusal verbatim; that message and its tail are IMPL-14's",
    ),
    ("admit", "{identity_error}"): (
        "live",
        "it refuses a reservation not yet committed; cycle_identity_error names the "
        "requested, used and lawful cycles and ends with the reservation command at "
        "the lawful cycle, or with the BLOCKED refusal's own Next:",
    ),
    ("amend", "{stopped}"): (
        "live",
        "it refuses a grant not yet recorded; _pending_attempt's refusal ends with "
        "observe for the initial attempt or /impl-verify for a reported one",
    ),
}
