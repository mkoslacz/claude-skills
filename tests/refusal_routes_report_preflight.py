"""Refusal routes of `tools/report_preflight.py`, read by name.

`tests.test_refusal_route_census` reads this table; its keys are functions, or a
function and a message prefix, never line numbers. Every raise of the file ends
with the `Next:` tail `tools/refusal_route.py` composes; the entries below class
the ones that refuse committed lifecycle bytes.
"""

from __future__ import annotations

COMPLETE = True

ROUTES: dict[str | tuple[str, str], tuple[str, str]] = {
    "_tuple": (
        "mirrored",
        "a committed report's Source tuple passed source_errors, which runs this "
        "reader in draft preflight and in the staged-role gate before it commits",
    ),
    "verification_global_checks.refuse": (
        "mirrored",
        "a committed verification's Global checks passed this reader in draft "
        "preflight and in the staged-role gate before it committed",
    ),
    "decode_probe_payload": (
        "mirrored",
        "probe_payload_errors runs this decoder in draft preflight, and the "
        "staged-role gate imports the same function, before a report commits",
    ),
    "decode_probe_payload.unique_object": (
        "mirrored",
        "it is decode_probe_payload's JSON hook, run with it in draft preflight "
        "and the staged-role gate before a report commits",
    ),
    (
        "verifier_readiness_errors",
        "implementation needs one two-member Source tuple",
    ): (
        "mirrored",
        "the committed implementation report's Source passed source_errors' "
        "two-member check in draft preflight and the staged-role gate",
    ),
    "attempt_base_commit": (
        "mirrored",
        "it reads the committed implementation report's Source pair, which "
        "source_errors checked in draft preflight and the staged-role gate; an "
        "unreadable base is a Git read the report's own commit made",
    ),
}
