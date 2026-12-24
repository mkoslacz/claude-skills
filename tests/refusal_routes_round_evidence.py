"""Refusal routes of `tools/round_evidence.py`, read by name.

`tests.test_refusal_route_census` reads this table; its keys are functions, or
(function, message prefix), never line numbers. Every other census site of the
file ends with the `Next:` tail `tools/refusal_route.py` composes. The sites
classified here are of three kinds:

- a refusal of committed lifecycle bytes, ``mirrored`` or ``correctable``;
- an inner raise its own function always catches, whose wrapper carries the
  tail, or whose message becomes an entry of a list its caller raises or
  reports; these are ``live``, naming where the tail is;
- the host-gate refusals, whose first argument is their label: the message, its
  third argument, ends with the tail in `HostGateRefusal.__init__`.
"""

from __future__ import annotations

COMPLETE = True

_PLAN_ADMISSION_MIRROR = (
    "the guide's own plan: impl-guide Step 5 runs `round_evidence.py "
    "plan-admission` over every agent wave before the guide is committed, and "
    "`round_close.py` package runs `plan_admission` again; its tail names "
    "plan-admission while the guide is editable"
)
_MEASUREMENT_CORRECTIONS_MIRROR = (
    "the guide's committed `## Measurement corrections` table: plan-admission "
    "runs `measurement_correction_errors` over a guide holding that section "
    "before it is committed (impl-guide Step 5), and `round_close.py` package "
    "again; each message becomes one `Measurement correction N:` entry, which "
    "plan-admission, declare and package raise with their own tail"
)
_REPAIR_SUPPLEMENT = (
    "a committed reader-repair supplement or the verification it cites; its "
    "`Next:` names measurement-repair over a new supplement, a successor artifact "
    "(`references/measurement-corrections.md`)"
)
_UNADMITTED_ACT = (
    "a committed operator-decisions act or the writer commits it names; its "
    "`Next:` names capture --unadmitted with a new decision row, the decision row "
    "with its authority"
)
_RANGE_WRAPPER = (
    "caught in `_capture_unadmitted` by its `UNADMITTED_WRITER_RANGE` wrapper, "
    "whose message ends with the capture --unadmitted tail"
)
_ATTEMPT_CONTEXT_WRAPPER = (
    "caught in `repair_dispatch_context` by its `invalid attempt context` "
    "wrapper, whose message ends with the repair-preflight tail"
)

ROUTES: dict[str | tuple[str, str], tuple[str, str]] = {
    "_unique_json_object": (
        "live",
        "a JSON parse hook whose message is a fragment: every caller embeds it in "
        "its own refusal or reason, which carries that caller's route",
    ),
    "_refuse_constant": (
        "live",
        "a JSON parse hook whose message is a fragment: every caller embeds it in "
        "its own refusal or reason, which carries that caller's route",
    ),
    "full_gate_boundary": (
        "live",
        "caught in `full_gate_boundary` into the boundary's `error` field: "
        "gate-reuse reports the tree not reusable, and the verifier runs the gate "
        "itself with gate-run",
    ),
    ("_python_identity", "exited "): (
        "live",
        "caught in `_python_identity` by its identity-probe wrapper, whose "
        "message ends with the gate-run tail",
    ),
    ("_python_identity", "answered no version"): (
        "live",
        "caught in `_python_identity` by its identity-probe wrapper, whose "
        "message ends with the gate-run tail",
    ),
    "_host_gate": (
        "live",
        "the host gate lock refused before any measurement; the first argument "
        "is the HOST_GATE_* label printed before the message, and the message "
        "ends with the `host_gate_lock.py status` tail in `HostGateRefusal`; "
        "the exit statuses 75, 78 and 130 are unchanged",
    ),
    "integration_gate": (
        "live",
        "the one reader of the gate declaration: gate-run wraps its refusal with "
        "the gate-run tail in `_run_declaration`, and the dispatcher prints it as "
        "its own named non-pass",
    ),
    ("full_gate_run", "HOST_GATE_LIMIT"): (
        "live",
        "the gate ran past its declared limit; the first argument is the label "
        "printed before the message, and `HostGateRefusal` ends the message with "
        "the gate-run tail it is given",
    ),
    ("full_gate_run", "{changed}: {error}"): (
        "live",
        "re-raises `_clean_head`'s refusal of this file, whose message already "
        "ends with the gate-run tail",
    ),
    "_full_gate_record": (
        "mirrored",
        "an implementation report's committed `## Full-gate runs` record: draft "
        "preflight runs `report_preflight.full_gate_run_errors`, the same "
        "`full_gate_records` validator, before the report is committed; "
        "gate-reuse lists the error and refuses reuse, so the verifier runs the "
        "gate itself",
    ),
    ("full_gate_reuse", "it is empty"): (
        "live",
        "caught in `full_gate_reuse` into a reason: gate-reuse reports the run "
        "not reusable, and the verifier runs the gate itself",
    ),
    "plan_ownership": ("mirrored", _PLAN_ADMISSION_MIRROR),
    "plan_admission": ("mirrored", _PLAN_ADMISSION_MIRROR),
    ("declare", "agent has no single"): ("mirrored", _PLAN_ADMISSION_MIRROR),
    ("declare", "{message}"): ("mirrored", _PLAN_ADMISSION_MIRROR),
    ("declare", "{corrections}"): ("mirrored", _MEASUREMENT_CORRECTIONS_MIRROR),
    ("main", "{corrections}"): (
        "mirrored",
        _MEASUREMENT_CORRECTIONS_MIRROR,
    ),
    ("generate_round", "ownership overlap:"): (
        "mirrored",
        "plan-admission refuses two agent lines owning one path "
        "(`guide-plan-ownership-overlap-v1`) before the guide is committed; a "
        "committed guide collects each agent as its own --cards run",
    ),
    "measurement_correction_errors": ("mirrored", _MEASUREMENT_CORRECTIONS_MIRROR),
    "measurement_correction_errors.artifact": (
        "mirrored",
        _MEASUREMENT_CORRECTIONS_MIRROR,
    ),
    "measurement_correction_errors.card": ("mirrored", _MEASUREMENT_CORRECTIONS_MIRROR),
    "_unadmitted_writer_act": ("correctable", _UNADMITTED_ACT),
    ("_unadmitted_writer_act", "decision register"): (
        "live",
        "caught in `_unadmitted_writer_act` by its `UNADMITTED_WRITER_ACT` "
        "wrapper, whose message ends with the capture --unadmitted tail",
    ),
    ("_unadmitted_writer_act", "decision row identity differs"): (
        "live",
        "caught in `_unadmitted_writer_act` by its `UNADMITTED_WRITER_ACT` "
        "wrapper, whose message ends with the capture --unadmitted tail",
    ),
    ("_unadmitted_writer_act", "{commit} does not resolve"): (
        "live",
        "caught in `_unadmitted_writer_act` by its `Commits SHA` wrapper, whose "
        "message ends with the capture --unadmitted tail",
    ),
    "_committed_guide": (
        "live",
        "its one caller, `_unadmitted_writer_act`, catches it in its "
        "`UNADMITTED_WRITER_ACT` wrapper, whose message ends with the capture "
        "--unadmitted tail",
    ),
    "_unadmitted_register_blob": (
        "live",
        "its one caller skips a register it cannot read (`except "
        "RoundEvidenceError: continue`), so no consumer meets the refusal",
    ),
    "_capture_unadmitted": ("correctable", _UNADMITTED_ACT),
    ("_capture_unadmitted", "{chain.head_unavailable}"): (
        "live",
        "caught in `_capture_unadmitted` by its round-base wrapper, whose message "
        "ends with the capture --unadmitted tail",
    ),
    ("_capture_unadmitted", "--expected-base"): ("live", _RANGE_WRAPPER),
    ("_capture_unadmitted", "the derived round base"): ("live", _RANGE_WRAPPER),
    ("_capture_unadmitted", "commit {commit}"): ("live", _RANGE_WRAPPER),
    ("_capture_unadmitted", "first parent"): ("live", _RANGE_WRAPPER),
    ("_capture_unadmitted", "the act names no commits"): ("live", _RANGE_WRAPPER),
    "repair_measurement_corrections": ("correctable", _REPAIR_SUPPLEMENT),
    "repair_measurement_corrections.artifact": ("correctable", _REPAIR_SUPPLEMENT),
    "repair_measurement_corrections.independent": ("correctable", _REPAIR_SUPPLEMENT),
    "reader_file": ("correctable", _REPAIR_SUPPLEMENT),
    "effective_repair_guide": ("correctable", _REPAIR_SUPPLEMENT),
    ("repair_feasibility", "repair infeasible"): ("correctable", _REPAIR_SUPPLEMENT),
    ("repair_dispatch_context", "attempt "): ("live", _ATTEMPT_CONTEXT_WRAPPER),
}
