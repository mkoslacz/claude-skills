"""Refusal routes of `tools/round_close.py`, read by name.

`tests.test_refusal_route_census` reads this table; its keys are functions, or
(function, message prefix), never line numbers. Every census site of the file
ends with the `Next:` tail `tools/refusal_route.py` composes, so the entries
below only classify the refusals of committed lifecycle bytes that the commit
step mirrors or a correction route repairs (`P17`); a committed-bytes refusal
with neither is named in IMPL-14's report row with the card it owes.
"""

from __future__ import annotations

COMPLETE = True

ROUTES: dict[str | tuple[str, str], tuple[str, str]] = {
    "_measurement_corrections_checked": (
        "mirrored",
        "a verification's Repair measurement verification table is read by "
        "report_preflight.draft_errors through round_close."
        "verification_measurement_errors before the publication commit "
        "(pragmatic v75 CR-01)",
    ),
    ("_guide_links", "{refusal}"): (
        "mirrored",
        "report_preflight.source_reports_errors runs source_reports_refusal in "
        "draft_errors for a verification and in implementation_readiness_errors "
        "for an implementation report before publication (pragmatic v159 CR-01); "
        "a committed verification's tail names correct-source",
    ),
    "expected_previous_head": (
        "mirrored",
        "report_preflight.chain_head_errors runs expected_previous_head in "
        "implementation_readiness_errors before an implementation report's "
        "publication",
    ),
    ("resume_machine", "resume: target-IV replan {segment.physical}"): (
        "mirrored",
        "the staged guide gate runs prospective_replan_errors, which replays "
        "resume_machine over the staged replan guide before its commit "
        "(pragmatic v102 CR-01)",
    ),
    ("_resume_observations", "resume: O({number}) target or deltas contradict"): (
        "mirrored",
        "observe computes a row's targets, left and entered from the state and the "
        "preceding snapshot, so no typed set is written",
    ),
    ("resume_machine.replay_observations", "{error}"): (
        "mirrored",
        "observe takes the target subset from the state, so a committed row that "
        "omits a held target was written past it (pragmatic v165 CR-02)",
    ),
    ("correct_head", "correct-head: needs one implementation report"): (
        "correctable",
        "a committed verification named here is corrected by correct-source, which "
        "its tail names (pragmatic v159 CR-02)",
    ),
}
