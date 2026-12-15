"""Refusal routes of `tools/wave_driver.py`, read by name.

`tests.test_refusal_route_census` reads this table; its keys are functions or
(function, message prefix), never line numbers. Every census site of the driver
ends with the `tools/refusal_route.py` tail, so none needs a class to leave the
census. The rows below classify the sites that refuse committed lifecycle bytes
or the uncommitted corpus, as `IMPL-16` of
`docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447.md`
requires: a committed guide is immutable, so its plan or card defect is corrected
by a successor guide, which the tail names.
"""

from __future__ import annotations

COMPLETE = True

_SUCCESSOR_GUIDE = (
    "refuses the committed guide's plan or cards; the guide is immutable, and its "
    "Next: names the successor guide `/impl-guide` writes, whose plan-admission "
    "runs before that guide is committed"
)

ROUTES: dict[str | tuple[str, str], tuple[str, str]] = {
    (
        "read_wave_agents",
        "WAVE_DRIVER_AGENT: {normalized} has no tier or cards",
    ): (
        "mirrored",
        "impl-guide Step 5 runs round_evidence.py plan-admission before the guide "
        "is committed, and plan_admission refuses the same plan line, "
        "`not agent.cards or agent.assigned_tier is None` (v81 CR-01)",
    ),
    (
        "read_wave_agents",
        "WAVE_DRIVER_AGENT: wave {wave} has an unnamed agent",
    ): ("correctable", _SUCCESSOR_GUIDE),
    "plan_section": ("correctable", _SUCCESSOR_GUIDE),
    "_card_key": ("correctable", _SUCCESSOR_GUIDE),
    "_gate_overlay_git": (
        "live",
        "repairs local Git access to the index or required nested commit before retrying",
    ),
    "_integrate_with_gate_gitlinks": (
        "live",
        "finishes staged or unrelated primary checkout changes before retrying",
    ),
    "_integrate_in_detached_checkout": (
        "live",
        "restores the recorded pin or repairs the integration delegate and primary checkout before retrying",
    ),
    "_gate_overlay_pin": (
        "live",
        "chooses an ignored path or restores the exact local stage-zero gitlink",
    ),
    "_require_gitlink_source": (
        "live",
        "restores a readable local nested worktree containing the recorded commit",
    ),
    ("_require_writer_report", "WAVE_DRIVER_WRITER_REPORT:"): (
        "live",
        "refuses a writer transcript before any record is retained; its Next: re-runs close-round once the writer returned its workstream report",
    ),
    ("require_plain_gate_command", "WAVE_DRIVER_GATE_COMMAND:"): (
        "live",
        "refuses a gate argv before any run directory exists; its Next: re-runs close-round with the chain wrapped as sh -c",
    ),
    "validate_gate_overlays": (
        "live",
        "supplies a valid existing path or restores the source index pin",
    ),
    "apply_gate_overlays": (
        "live",
        "rebuilds the final clone at the pinned entry or removes a conflicting overlay",
    ),
    ("render_brief", "WAVE_DRIVER_CARDS:"): ("correctable", _SUCCESSOR_GUIDE),
    ("prepare", "WAVE_DRIVER_HEADINGS:"): ("correctable", _SUCCESSOR_GUIDE),
    ("prepare", "WAVE_DRIVER_TIER: {agent.label} has no tier"): (
        "correctable",
        _SUCCESSOR_GUIDE,
    ),
    ("prepare", "WAVE_DRIVER_WORKTREE: duplicate workstream"): (
        "correctable",
        _SUCCESSOR_GUIDE,
    ),
    (
        "judgment_tier_fields",
        "WAVE_DRIVER_JUDGMENT: {card} needs exactly one reasoning tier",
    ): ("correctable", _SUCCESSOR_GUIDE),
    "final_readings": (
        "correctable",
        "refuses a committed guide card with no reading; its Next: is the final "
        "close's own --skip readings=REASON, the operator's recorded reason, and a "
        "successor guide carries the reading",
    ),
    "_require_later_observation": (
        "correctable",
        "refuses a closing outcome while the committed O(n) still holds a "
        "decision-closed ref; its Next: is round_close.py observe, which commits "
        "the successor observation",
    ),
    ("_validate_outcome_observation", "WAVE_DRIVER_OUTCOME: {detail}"): (
        "live",
        "refuses a lifecycle corpus with uncommitted bytes; its Next: commits them "
        "through the lifecycle gate dispatcher",
    ),
    "_gap_commits_admitted": (
        "live",
        "refuses a lifecycle corpus with uncommitted bytes; its Next: commits them "
        "through the lifecycle gate dispatcher",
    ),
}
