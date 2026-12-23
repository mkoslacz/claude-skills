"""Drive the delivery chain consumers run, cell by cell, through the real CLIs.

`CHAIN_MATRIX` is the committed coverage map: each cell names one layout, one
chain shape, the chain steps it drives, the test that drives them and the
consumer reports behind it. Every declared cell runs under its own step log, and
the fixture refuses it at its end when a declared step was never logged.

The fixture is reached through `tests.test_delivery_flow_e2e` by attribute.
"""

from __future__ import annotations

import hashlib
import importlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any, NamedTuple
from unittest.mock import patch

from references import finding_guard
from tests import test_admission_parity_e2e as cells
from tests import test_delivery_flow_e2e as base
from tests.artifact_layout import identity
from tests.test_round_close import drive
from tools import (
    evidence_retention,
    global_gate_resumption,
    inner_redispatch,
    round_close,
)

CHAIN_STEPS = (
    "package",
    "prepare",
    "close-round",
    "report",
    "launch-verify",
    "verify-publication",
    "observe",
    "resume",
    "replan-prepare",
    "launch-outcome",
    "outcome-publication",
    "observe-outcome",
    "resume-cycle-complete",
    "terminal",
)


class ChainCell(NamedTuple):
    layout: str
    shape: str
    steps: tuple[str, ...]
    module: str
    test: str
    provenance: tuple[str, ...]


NO_CHAIN_SHAPE: dict[str, str] = {
    identity("docs/audits/pragmatic-review-report-v151.md"): (
        "a close-round wave-structure defect, not a lifecycle chain shape: the consumer's"
        " exact record-only final-wave shape runs end to end in both layouts in"
        " tests/test_delivery_flow_e2e_5.py"
    ),
    identity("docs/audits/pragmatic-review-report-v152.md"): (
        "the landed shape on a blocked card of an effect branch; its resume path to"
        " cycle_complete is pinned in tests/test_resume_closures.py"
        " (DecisionCardResumeTests, both words, three layout spellings); a terminal"
        " matrix cell for it is a queued follow-up (G-411)"
    ),
    identity("docs/audits/pragmatic-review-report-v153.md"): (
        "an admission-parity defect: the replan shapes it covers are refused before"
        " their round, so they stop at a refusal and never reach terminal; both layouts"
        " run in tests/test_replan_admission_e2e.py and tests/test_replan_admission_e2e_2.py"
    ),
    identity("docs/audits/pragmatic-review-report-v154.md"): (
        "an admission-parity class sweep: its repair and EFF replan shapes are"
        " refused before their round, so they stop at a refusal and never"
        " reach terminal; both layouts run in tests/test_admission_parity_e2e*.py"
    ),
    identity("docs/audits/pragmatic-review-report-v155.md"): (
        "a resume-side round-numbering defect: a same-guide repair whose reports carry"
        " the previous round's Delivery round label now resumes as the next round; both"
        " layouts run through observe and resume in tests/test_repair_round_label_e2e.py"
        " and tests/test_repair_round_label_e2e_2.py, and the terminal step is unchanged"
    ),
    identity("docs/audits/pragmatic-review-report-v156.md"): (
        "a protected-launch shape defect, not a lifecycle chain shape: launch-verify now"
        " dispatches on-demand original reads and a draft path; both layouts run the"
        " launch and its read-source call in tests/test_protected_on_demand_e2e.py and"
        " tests/test_protected_on_demand_e2e_2.py, and every chain cell still runs"
        " launch-verify"
    ),
    identity("docs/audits/pragmatic-review-report-v159.md"): (
        "an admission and correction defect of one report field, not a chain shape: a"
        " target-IV replan's verification naming `Source reports` resume refuses is"
        " refused before commit (tests/test_source_reports_admission_e2e.py and its shard"
        " tests/test_source_reports_admission_e2e_2.py) and a"
        " committed one is corrected, then observed and resumed"
        " (tests/test_source_reports_correction_e2e.py), both layouts each"
    ),
    identity("docs/audits/pragmatic-review-report-v161.md"): (
        "a measurement-repair scope defect, not a chain shape: a reader inside the"
        " guide is named and projected to no writer, and the repair round closes"
        " through resume in both layouts in tests/test_in_artifact_reader_e2e.py;"
        " the decision-supplement cell carries a file reader to terminal"
    ),
    identity("docs/audits/pragmatic-review-report-v162.md"): (
        "an admission-parity class: each repair-round point reads its later point's"
        " predicate; the landed and below-floor repair rounds close through resume"
        " and the other shapes stop at their earliest refusal, both layouts each in"
        " tests/test_admission_parity_e2e_4.py and tests/test_admission_parity_e2e_5.py and"
        " their shards tests/test_admission_parity_e2e_4_2.py,"
        " tests/test_admission_parity_e2e_5_2.py and tests/test_admission_parity_e2e_5_3.py;"
        " the operator-continued repair round closes through resume in"
        " tests/test_admission_parity_e2e_6.py"
    ),
    identity("docs/audits/pragmatic-review-report-v163.md"): (
        "an attempt-context identity defect, not a chain shape: one repair attempt's"
        " two waves name one repair-preflight result at two paths; report-kit and"
        " launch-verify admit it and a context with other content still refuses, both"
        " layouts in tests/test_attempt_context_identity_e2e.py"
    ),
    identity("docs/audits/pragmatic-review-report-v170.md"): (
        "a cycle-membership attribution defect, not a chain shape (operator decision,"
        " guardian session 2026-12-12): a guide naming a sibling cycle's EFF in prose"
        " no longer makes it a cycle source; resume reports it outside the cycle in"
        " tests/test_round_close_outcome_resume.py and the consumer's own EFF replan"
        " resumes on its copy, while a cycle-own entering EFF still refuses"
    ),
}


THROUGH_TERMINAL = (
    "package",
    "prepare",
    "close-round",
    "report",
    "launch-verify",
    "verify-publication",
    "observe",
    "resume",
    "launch-outcome",
    "outcome-publication",
    "observe-outcome",
    "resume-cycle-complete",
    "terminal",
)
REPLAN_THROUGH_TERMINAL = (
    *THROUGH_TERMINAL[:8],
    "replan-prepare",
    "launch-outcome",
    *THROUGH_TERMINAL[9:],
)
EFFECT_ATTEMPT_CONTEXT_STEPS = (
    "package",
    "prepare",
    "close-round",
    "report",
    "launch-verify",
    "verify-publication",
    "observe",
    "resume",
    "launch-outcome",
    "outcome-publication",
    "replan-prepare",
    "observe-outcome",
    "resume-cycle-complete",
    "terminal",
)
#: The combined B-13 replay: every replay of the chain, `launch-outcome` and the
#: terminal owner included, takes the cell's own committed budget approval.
PRE_VERIFY_RESUMPTION_STEPS = THROUGH_TERMINAL
B13_SOURCE = "docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md"
PRE_VERIFY_PROVENANCE = (
    identity(f"{B13_SOURCE}#OP-01"),
    identity(f"{B13_SOURCE}#OP-02"),
)

CHAIN_MATRIX = (
    ChainCell(
        "legacy",
        "base",
        THROUGH_TERMINAL,
        "tests.test_delivery_flow_e2e_2",
        "DeliveryFlowSlowE2ETests.test_full_flow",
        (
            "docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-01",
        ),
    ),
    ChainCell(
        "new",
        "base",
        THROUGH_TERMINAL,
        "tests.test_consumer_chain_e2e_2",
        "NewBaseChainTests.test_base",
        ("docs/audits/pragmatic-review-report-v142.md#CR-01",),
    ),
    ChainCell(
        "new",
        "target-iv-replan",
        REPLAN_THROUGH_TERMINAL,
        "tests.test_consumer_chain_e2e",
        "LayoutNewChainTests.test_target_iv_replan",
        (
            "docs/audits/pragmatic-review-report-v144.md#CR-01",
            "docs/audits/pragmatic-review-report-v149.md#CR-01",
        ),
    ),
    ChainCell(
        "new",
        "discharge-residue",
        THROUGH_TERMINAL,
        "tests.test_consumer_chain_e2e_3",
        "NewDischargeTests.test_discharge_residue",
        ("docs/audits/pragmatic-review-report-v145.md#CR-01",),
    ),
    ChainCell(
        "legacy",
        "target-iv-replan",
        REPLAN_THROUGH_TERMINAL,
        "tests.test_consumer_chain_e2e_7",
        "LegacyTargetIVReplanTests.test_target_iv_replan",
        ("docs/audits/pragmatic-review-report-v149.md#CR-01",),
    ),
    ChainCell(
        "legacy",
        "discharge-residue",
        THROUGH_TERMINAL,
        "tests.test_delivery_flow_e2e_3",
        "DischargedPartialE2ETests.test_discharged_partial",
        ("docs/audits/pragmatic-review-report-v145.md#CR-01",),
    ),
    ChainCell(
        "legacy",
        "landed",
        THROUGH_TERMINAL,
        "tests.test_consumer_chain_e2e_4",
        "LegacyLandedTests.test_landed",
        ("docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md#OP-02",),
    ),
    ChainCell(
        "new",
        "landed",
        THROUGH_TERMINAL,
        "tests.test_consumer_chain_e2e_8",
        "NewLandedTests.test_landed",
        ("docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md#OP-02",),
    ),
    ChainCell(
        "legacy",
        "decision-supplement",
        THROUGH_TERMINAL,
        "tests.test_consumer_chain_e2e_5",
        "LegacyDecisionSupplementTests.test_decision_supplement",
        ("docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md#OP-02",),
    ),
    ChainCell(
        "new",
        "decision-supplement",
        THROUGH_TERMINAL,
        "tests.test_consumer_chain_e2e_9",
        "NewDecisionSupplementTests.test_decision_supplement",
        ("docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md#OP-02",),
    ),
    ChainCell(
        "legacy",
        "agy",
        THROUGH_TERMINAL,
        "tests.test_agy_delivery_e2e",
        "LegacyAgyChainTests.test_agy",
        ("docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-04",),
    ),
    ChainCell(
        "new",
        "agy",
        THROUGH_TERMINAL,
        "tests.test_agy_delivery_e2e_2",
        "NewAgyChainTests.test_agy",
        ("docs/audits/operator-findings-20261202-2109-antigravity-delivery.md#OP-04",),
    ),
    ChainCell(
        "legacy",
        "attempt-context",
        THROUGH_TERMINAL,
        "tests.test_attempt_identity_chain_e2e",
        "LegacyAttemptIdentityChainTests.test_attempt_context",
        (
            identity(
                "docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01"
            ),
        ),
    ),
    ChainCell(
        "new",
        "attempt-context",
        THROUGH_TERMINAL,
        "tests.test_attempt_identity_chain_e2e_2",
        "NewAttemptIdentityChainTests.test_attempt_context",
        (
            identity(
                "docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01"
            ),
        ),
    ),
    ChainCell(
        "legacy",
        "global-gate-floor",
        THROUGH_TERMINAL,
        "tests.test_global_gate_floor_chain_e2e",
        "LegacyGlobalGateFloorChainTests.test_global_gate_floor",
        (
            identity("docs/audits/pragmatic-review-report-v165.md#CR-01"),
            identity("docs/audits/pragmatic-review-report-v166.md#CR-02"),
            identity("docs/audits/pragmatic-review-report-v165.md#CR-02"),
        ),
    ),
    ChainCell(
        "new",
        "global-gate-floor",
        THROUGH_TERMINAL,
        "tests.test_global_gate_floor_chain_e2e_2",
        "NewGlobalGateFloorChainTests.test_global_gate_floor",
        (
            identity("docs/audits/pragmatic-review-report-v165.md#CR-01"),
            identity("docs/audits/pragmatic-review-report-v166.md#CR-02"),
            identity("docs/audits/pragmatic-review-report-v165.md#CR-02"),
        ),
    ),
    ChainCell(
        "legacy",
        "dod-reading",
        THROUGH_TERMINAL,
        "tests.test_dod_reading_chain_e2e",
        "LegacyDodReadingChainTests.test_dod_reading",
        (identity("docs/audits/pragmatic-review-report-v166.md#CR-08"),),
    ),
    ChainCell(
        "new",
        "dod-reading",
        THROUGH_TERMINAL,
        "tests.test_dod_reading_chain_e2e_2",
        "NewDodReadingChainTests.test_dod_reading",
        (identity("docs/audits/pragmatic-review-report-v166.md#CR-08"),),
    ),
    ChainCell(
        "legacy",
        "refusal-route",
        THROUGH_TERMINAL,
        "tests.test_refusal_route_chain_e2e",
        "LegacyRefusalRouteChainTests.test_refusal_route",
        (
            identity(
                "docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03"
            ),
            identity(
                "docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-05"
            ),
            identity(
                "docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md#EFF-01"
            ),
        ),
    ),
    ChainCell(
        "new",
        "refusal-route",
        THROUGH_TERMINAL,
        "tests.test_refusal_route_chain_e2e_2",
        "NewRefusalRouteChainTests.test_refusal_route",
        (
            identity(
                "docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03"
            ),
            identity(
                "docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-05"
            ),
            identity(
                "docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md#EFF-01"
            ),
        ),
    ),
    ChainCell(
        "legacy",
        "with-run",
        THROUGH_TERMINAL,
        "tests.test_with_run_chain_e2e",
        "LegacyWithRunChainTests.test_with_run",
        tuple(
            identity(f"docs/audits/pragmatic-review-report-v165.md#{finding}")
            for finding in ("CR-03", "CR-05", "CR-06")
        )
        + tuple(
            identity(f"docs/audits/pragmatic-review-report-v164.md#{finding}")
            for finding in ("CR-05", "CR-06")
        )
        + (
            identity("docs/audits/pragmatic-review-report-v166.md#CR-04"),
            identity("docs/audits/pragmatic-review-report-v166.md#CR-07"),
            identity(
                "docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-04"
            ),
        ),
    ),
    ChainCell(
        "new",
        "with-run",
        THROUGH_TERMINAL,
        "tests.test_with_run_chain_e2e_2",
        "NewWithRunChainTests.test_with_run",
        tuple(
            identity(f"docs/audits/pragmatic-review-report-v165.md#{finding}")
            for finding in ("CR-03", "CR-05", "CR-06")
        )
        + tuple(
            identity(f"docs/audits/pragmatic-review-report-v164.md#{finding}")
            for finding in ("CR-05", "CR-06")
        )
        + (
            identity("docs/audits/pragmatic-review-report-v166.md#CR-04"),
            identity("docs/audits/pragmatic-review-report-v166.md#CR-07"),
            identity(
                "docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-04"
            ),
        ),
    ),
    ChainCell(
        "legacy",
        "effect-attempt-context",
        EFFECT_ATTEMPT_CONTEXT_STEPS,
        "tests.test_effect_attempt_context_chain_e2e",
        "LegacyEffectAttemptContextChainTests.test_effect_attempt_context",
        (identity("docs/audits/pragmatic-review-report-v165.md#CR-04"),),
    ),
    ChainCell(
        "new",
        "effect-attempt-context",
        EFFECT_ATTEMPT_CONTEXT_STEPS,
        "tests.test_effect_attempt_context_chain_e2e_2",
        "NewEffectAttemptContextChainTests.test_effect_attempt_context",
        (identity("docs/audits/pragmatic-review-report-v165.md#CR-04"),),
    ),
    ChainCell(
        "legacy",
        "wave-close-reach",
        THROUGH_TERMINAL,
        "tests.test_wave_close_reach_chain_e2e",
        "LegacyWaveCloseReachChainTests.test_wave_close_reach",
        (
            identity("docs/audits/pragmatic-review-report-v166.md#CR-03"),
            identity(
                "docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md#OP-03"
            ),
        ),
    ),
    ChainCell(
        "new",
        "wave-close-reach",
        THROUGH_TERMINAL,
        "tests.test_wave_close_reach_chain_e2e_2",
        "NewWaveCloseReachChainTests.test_wave_close_reach",
        (
            identity("docs/audits/pragmatic-review-report-v166.md#CR-03"),
            identity(
                "docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md#OP-03"
            ),
        ),
    ),
    ChainCell(
        "legacy",
        "same-wave-redispatch",
        THROUGH_TERMINAL,
        "tests.test_same_wave_redispatch_chain_e2e",
        "LegacySameWaveRedispatchChainTests.test_same_wave_redispatch",
        (identity("docs/audits/pragmatic-review-report-v166.md#CR-05"),),
    ),
    ChainCell(
        "new",
        "same-wave-redispatch",
        THROUGH_TERMINAL,
        "tests.test_same_wave_redispatch_chain_e2e_2",
        "NewSameWaveRedispatchChainTests.test_same_wave_redispatch",
        (identity("docs/audits/pragmatic-review-report-v166.md#CR-05"),),
    ),
    ChainCell(
        "legacy",
        "pre-verify-resumption",
        PRE_VERIFY_RESUMPTION_STEPS,
        "tests.test_consumer_chain_e2e",
        "LegacyPreVerifyResumptionTests.test_pre_verify_resumption",
        PRE_VERIFY_PROVENANCE,
    ),
    ChainCell(
        "new",
        "pre-verify-resumption",
        PRE_VERIFY_RESUMPTION_STEPS,
        "tests.test_consumer_chain_e2e_2",
        "NewPreVerifyResumptionTests.test_pre_verify_resumption",
        PRE_VERIFY_PROVENANCE,
    ),
    ChainCell(
        "legacy",
        "handback-writer",
        THROUGH_TERMINAL,
        "tests.test_handback_chain_e2e",
        "LegacyHandbackChainTests.test_with_run",
        (identity("docs/audits/pragmatic-review-report-v173.md#CR-01"),),
    ),
    ChainCell(
        "new",
        "handback-writer",
        THROUGH_TERMINAL,
        "tests.test_handback_chain_e2e",
        "NewHandbackChainTests.test_with_run",
        (identity("docs/audits/pragmatic-review-report-v173.md#CR-01"),),
    ),
    ChainCell(
        "legacy",
        "interrupted-writer",
        THROUGH_TERMINAL,
        "tests.test_interrupted_writer_chain_e2e",
        "LegacyInterruptedWriterChainTests.test_interrupted_writer",
        (
            identity(
                "docs/audits/operator-findings-20261222-2111-native-writer-resume.md#OP-03"
            ),
        ),
    ),
    ChainCell(
        "new",
        "interrupted-writer",
        THROUGH_TERMINAL,
        "tests.test_interrupted_writer_chain_e2e",
        "NewInterruptedWriterChainTests.test_interrupted_writer",
        (
            identity(
                "docs/audits/operator-findings-20261222-2111-native-writer-resume.md#OP-03"
            ),
        ),
    ),
    ChainCell(
        "legacy",
        "baseline-in-flight-row",
        THROUGH_TERMINAL,
        "tests.test_consumer_chain_e2e",
        "LegacyBaselineInFlightRowTests.test_baseline_in_flight_row",
        (identity("docs/audits/pragmatic-review-report-v181.md#CR-01"),),
    ),
    ChainCell(
        "new",
        "baseline-in-flight-row",
        THROUGH_TERMINAL,
        "tests.test_consumer_chain_e2e",
        "NewBaselineInFlightRowTests.test_baseline_in_flight_row",
        (identity("docs/audits/pragmatic-review-report-v181.md#CR-01"),),
    ),
)


_CHAIN_SHAPE = re.compile(r"\*\*Chain shape:\*\* option [AB](?=[,. ]|$)")
_TABLE_SEPARATOR = re.compile(r":?-+:?")


def self_evidenced_option(report_text: str) -> bool:
    """Every visible `## Findings` data row declares `**Chain shape:** option A/B`."""
    lines = finding_guard._finding_sections(finding_guard._visible_lines(report_text))
    rows = [finding_guard._cells(line) for line in lines]
    separator = [bool(c) and all(map(_TABLE_SEPARATOR.fullmatch, c)) for c in rows]
    # A data row is a table row that is neither a separator nor a header above one.
    data = [
        cells
        for cells, is_separator, heads in zip(
            rows, separator, (separator + [False])[1:], strict=True
        )
        if cells and not is_separator and not heads
    ]
    return bool(data) and all(
        any(_CHAIN_SHAPE.search(cell) for cell in cells) for cells in data
    )


_CHANGELOG_REPORT = re.compile(
    r"\[[^\]]+\]\((docs/(?:plumbrule/)?audits/[^)#]+\.md)(?:#[^)]*)?\)"
)
_CONSUMER_LABEL = re.compile(r"^\s*-\s+\*\*(?:Scope|Subject|Trigger)\b[^*]*\*\*")


def unshaped_consumer_reports(
    root: Path, version: str, cells: tuple[ChainCell, ...]
) -> list[str]:
    """Find consumer reports linked by one release without a cell, reason or option A/B."""
    repository = root.resolve()
    changelog = (repository / "CHANGELOG.md").read_text(encoding="utf-8")
    section = re.search(
        rf"(?ms)^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[[^\]]+\][^\n]*$|\Z)",
        changelog,
    )
    if section is None:
        return []

    cited: dict[str, set[str]] = {}
    for cell in cells:
        if not cell.steps or cell.steps[-1] != "terminal":
            continue
        for provenance in cell.provenance:
            path = identity(provenance.partition("#")[0])
            if path:
                cited.setdefault(path, set()).add(cell.layout)
    unshaped: list[str] = []
    for report in sorted(set(_CHANGELOG_REPORT.findall(section.group(1)))):
        report_path = (repository / report).resolve()
        if not report_path.is_relative_to(repository) or not report_path.is_file():
            continue
        report_text = report_path.read_text(encoding="utf-8")
        summary = re.search(r"(?m)^## Summary\b.*$", report_text)
        review_moment = report_text[: summary.start()] if summary else report_text
        consumer_report = any(
            _CONSUMER_LABEL.match(line)
            and any(
                re.search(r"\b(?:no|not)\s+$", line[: match.start()], re.IGNORECASE)
                is None
                for match in re.finditer(r"\bconsumer\b", line, re.IGNORECASE)
            )
            for line in review_moment.splitlines()
        )
        report_identity = identity(report)
        reason = NO_CHAIN_SHAPE.get(report_identity)
        has_terminal_layout_pair = {"legacy", "new"} <= cited.get(
            report_identity, set()
        )
        if (
            consumer_report
            and not has_terminal_layout_pair
            and not (reason and reason.strip())
            and not self_evidenced_option(report_text)
        ):
            unshaped.append(report)
    return unshaped


# A `round_close.py report` call is named by the role it publishes.
REPORT_STEPS = {
    "implementation": "report",
    "verification": "verify-publication",
    "outcome": "outcome-publication",
}
WAVE_DRIVER_STEPS = frozenset({"close-round", "launch-verify", "launch-outcome"})


def logged_chain_steps(records: list[dict[str, Any]]) -> list[str]:
    """Map step-log records, as `run_toolkit_step` writes them, to `CHAIN_STEPS`.

    `package` needs both `ledger-init` and `package-preflight`. A prepare of any
    guide other than the first one prepared is the replan's first pass.
    """
    steps: list[str] = []
    package: set[str] = set()
    first_guide: str | None = None
    for record in records:
        script, command, *rest = [Path(record["argv"][1]).name, *record["argv"][2:]]
        step: str | None = None
        if script == "round_close.py":
            if command in {"ledger-init", "package-preflight"}:
                package.add(command)
                step = "package" if len(package) == 2 else None
            elif command == "report":
                step = REPORT_STEPS.get(record.get("role") or "")
            elif command in {"observe", "resume"}:
                outcome = "--outcome" in rest
                step = {
                    "observe": "observe-outcome" if outcome else "observe",
                    "resume": "resume-cycle-complete" if outcome else "resume",
                }[command]
            elif command == "terminal":
                step = "terminal"
        elif script == "wave_driver.py":
            if command == "prepare":
                first_guide = first_guide or rest[0]
                step = "prepare" if rest[0] == first_guide else "replan-prepare"
            elif command in WAVE_DRIVER_STEPS:
                step = command
        if step is not None and step not in steps:
            steps.append(step)
    return steps


def chain_step_census(cell: ChainCell, logged: list[str]) -> list[str]:
    """The cell's declared steps absent from ``logged``."""
    return [step for step in cell.steps if step not in set(logged)]


def _resolved_test(cell: ChainCell) -> type | None:
    try:
        module = importlib.import_module(cell.module)
    except ImportError:
        return None
    class_name, _, method = cell.test.partition(".")
    owner = getattr(module, class_name, None)
    if not isinstance(owner, type) or not callable(getattr(owner, method, None)):
        return None
    return owner


def chain_matrix_defects(cells: tuple[ChainCell, ...]) -> list[str]:
    """Unresolved tests, unknown steps, repeated cells and unchecked classes."""
    defects: list[str] = []
    seen: set[tuple[str, str]] = set()
    fixture = base.DeliveryFlowFixture
    for cell in cells:
        name = f"{cell.layout}/{cell.shape}"
        owner = _resolved_test(cell)
        if owner is None:
            defects.append(f"{name}: {cell.module}.{cell.test} does not resolve")
        else:
            if owner.__module__ != cell.module:
                class_name = cell.test.partition(".")[0]
                defects.append(
                    f"{name}: {cell.module}.{class_name} resolves to a class "
                    f"defined in {owner.__module__}"
                )
            if not issubclass(owner, fixture) or (
                owner._chain_self_check is not fixture._chain_self_check
            ):
                defects.append(f"{name}: {cell.test} does not run the step self-check")
        unknown = [step for step in cell.steps if step not in CHAIN_STEPS]
        if unknown:
            defects.append(f"{name}: steps outside CHAIN_STEPS {unknown}")
        if (cell.layout, cell.shape) in seen:
            defects.append(f"{name}: repeated cell")
        seen.add((cell.layout, cell.shape))
    return defects


def declared_cell(test_id: str) -> ChainCell | None:
    """The cell whose `module.test` is ``test_id``, a `TestCase.id()`."""
    return next(
        (cell for cell in CHAIN_MATRIX if f"{cell.module}.{cell.test}" == test_id),
        None,
    )


def census_failure(test_id: str, records: list[dict[str, Any]]) -> str | None:
    """Why a declared cell's logged steps refuse it; None when they do not."""
    cell = declared_cell(test_id)
    if cell is None:
        return None
    missing = chain_step_census(cell, logged_chain_steps(records))
    if not missing:
        return None
    return (
        f"chain cell {cell.layout}/{cell.shape} ({test_id}) never logged its "
        f"declared steps {missing}"
    )


GUIDE_PATH = "docs/plumbrule/impl-guides/g.md"
REPLAN_PATH = "docs/plumbrule/impl-guides/g-verify-report-r-impl-guide-s.md"
# One step-log record per chain step, as `run_toolkit_step` would write it.
STEP_RECORDS: dict[str, list[tuple[str, tuple[str, ...], str | None]]] = {
    "package": [
        ("round_close.py", ("package-preflight",), None),
        ("round_close.py", ("ledger-init",), None),
    ],
    "prepare": [("wave_driver.py", ("prepare", GUIDE_PATH, "1"), None)],
    "close-round": [("wave_driver.py", ("close-round", "1", "run"), None)],
    "report": [("round_close.py", ("report",), "implementation")],
    "launch-verify": [("wave_driver.py", ("launch-verify",), None)],
    "verify-publication": [("round_close.py", ("report",), "verification")],
    "observe": [("round_close.py", ("observe",), None)],
    "resume": [("round_close.py", ("resume",), None)],
    "replan-prepare": [("wave_driver.py", ("prepare", REPLAN_PATH, "1"), None)],
    "launch-outcome": [("wave_driver.py", ("launch-outcome",), None)],
    "outcome-publication": [("round_close.py", ("report",), "outcome")],
    "observe-outcome": [("round_close.py", ("observe", "--outcome", "o.md"), None)],
    "resume-cycle-complete": [
        ("round_close.py", ("resume", "--outcome", "o.md"), None)
    ],
    "terminal": [("round_close.py", ("terminal",), None)],
}


def _records(steps: tuple[str, ...] | list[str]) -> list[dict[str, Any]]:
    return [
        {"argv": ["python3", f"tools/{script}", *arguments], "role": role}
        for step in steps
        for script, arguments, role in STEP_RECORDS[step]
    ]


class _SelfCheckProbe:
    """The attributes the fixture's self-check reads, with two real step logs."""

    def __init__(self, test_id: str, directory: Path) -> None:
        self.test_id = test_id
        self.class_step_log = directory / "class-steps.jsonl"
        self.test_step_log = directory / "chain-steps.jsonl"

    def write(self, log: Path, steps: tuple[str, ...] | list[str]) -> None:
        log.write_text(
            "".join(json.dumps(record) + "\n" for record in _records(steps)),
            encoding="utf-8",
        )

    def id(self) -> str:
        return self.test_id

    def fail(self, message: str) -> None:
        raise AssertionError(message)


class ChainCensusTests(unittest.TestCase):
    def test_matrix_has_every_layout_shape_pair_and_ends_at_terminal(
        self,
    ) -> None:
        expected = {
            (layout, shape)
            for layout in ("legacy", "new")
            for shape in (
                "base",
                "target-iv-replan",
                "discharge-residue",
                "landed",
                "decision-supplement",
                "agy",
                "attempt-context",
                "refusal-route",
                "global-gate-floor",
                "dod-reading",
                "with-run",
                "effect-attempt-context",
                "wave-close-reach",
                "same-wave-redispatch",
                "pre-verify-resumption",
                "handback-writer",
                "interrupted-writer",
                "baseline-in-flight-row",
            )
        }
        self.assertEqual(expected, {(cell.layout, cell.shape) for cell in CHAIN_MATRIX})
        self.assertEqual(
            [], [cell.shape for cell in CHAIN_MATRIX if cell.steps[-1] != "terminal"]
        )
        self.assertTrue(
            all(
                "replan-prepare" in cell.steps
                for cell in CHAIN_MATRIX
                if cell.shape == "target-iv-replan"
            )
        )

    def test_the_committed_matrix_has_no_defect(self) -> None:
        self.assertEqual([], chain_matrix_defects(CHAIN_MATRIX))

    def test_a_reexported_cell_is_a_defect(self) -> None:
        cell = next(
            cell
            for cell in CHAIN_MATRIX
            if (cell.layout, cell.shape) == ("new", "decision-supplement")
        )
        declared_in_old_shard = cell._replace(module="tests.test_consumer_chain_e2e_5")
        self.assertEqual(
            [
                "new/decision-supplement: "
                "tests.test_consumer_chain_e2e_5.NewDecisionSupplementTests "
                "resolves to a class defined in tests.test_consumer_chain_e2e_9"
            ],
            chain_matrix_defects((declared_in_old_shard,)),
        )

    def test_a_repeated_cell_is_a_defect(self) -> None:
        self.assertEqual(
            ["legacy/base: repeated cell"],
            chain_matrix_defects(CHAIN_MATRIX + CHAIN_MATRIX[:1]),
        )

    def test_an_unresolved_test_or_unknown_step_is_a_defect(self) -> None:
        cell = CHAIN_MATRIX[0]._replace(
            shape="probe",
            test="DeliveryFlowSlowE2ETests.test_absent",
            steps=("retain",),
        )
        self.assertEqual(
            [
                "legacy/probe: tests.test_delivery_flow_e2e_2."
                "DeliveryFlowSlowE2ETests.test_absent does not resolve",
                "legacy/probe: steps outside CHAIN_STEPS ['retain']",
            ],
            chain_matrix_defects((cell,)),
        )

    def test_a_class_without_the_self_check_is_a_defect(self) -> None:
        cell = CHAIN_MATRIX[0]._replace(
            shape="probe",
            module=__name__,
            test="ChainCensusTests.test_a_repeated_cell_is_a_defect",
        )
        self.assertEqual(
            [
                "legacy/probe: ChainCensusTests.test_a_repeated_cell_is_a_defect "
                "does not run the step self-check"
            ],
            chain_matrix_defects((cell,)),
        )

    def test_a_log_missing_one_declared_step_names_that_step(self) -> None:
        cell = CHAIN_MATRIX[1]
        logged = logged_chain_steps(
            _records([step for step in cell.steps if step != "observe"])
        )
        self.assertEqual(["observe"], chain_step_census(cell, logged))

    def test_package_is_logged_only_with_both_of_its_commands(self) -> None:
        preflight, ledger = _records(("package",))
        self.assertEqual(
            ([], [], ["package"]),
            (
                logged_chain_steps([ledger]),
                logged_chain_steps([preflight]),
                logged_chain_steps([preflight, ledger]),
            ),
        )

    def test_records_map_by_script_subcommand_and_published_role(self) -> None:
        records = _records(CHAIN_STEPS)
        records.insert(2, {"argv": ["python3", "tools/round_close.py", "report-kit"]})
        self.assertEqual(list(CHAIN_STEPS), logged_chain_steps(records))

    def _self_check(
        self, test_id: str, class_steps: tuple[str, ...], test_steps: tuple[str, ...]
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            probe = _SelfCheckProbe(test_id, Path(directory))
            probe.write(probe.class_step_log, class_steps)
            probe.write(probe.test_step_log, test_steps)
            base.DeliveryFlowFixture._chain_self_check(probe)  # type: ignore[arg-type]

    def test_a_declared_cell_missing_a_step_is_refused_naming_cell_and_step(
        self,
    ) -> None:
        cell = CHAIN_MATRIX[1]
        test_id = f"{cell.module}.{cell.test}"
        with self.assertRaises(AssertionError) as raised:
            self._self_check(test_id, ("package",), cell.steps[1:-1])
        self.assertEqual(
            f"chain cell new/base ({test_id}) never logged its declared steps "
            "['terminal']",
            str(raised.exception),
        )

    def test_a_class_step_counts_for_every_cell_of_its_class(self) -> None:
        for cell in CHAIN_MATRIX:
            with self.subTest(cell=cell.test):
                self._self_check(
                    f"{cell.module}.{cell.test}", ("package",), cell.steps[1:]
                )

    def test_a_test_outside_the_matrix_runs_no_census(self) -> None:
        cell = CHAIN_MATRIX[1]
        self._self_check(f"{cell.module}.LayoutNewChainTests.test_undeclared", (), ())


class ChildEnvironmentTests(unittest.TestCase):
    """`run_toolkit_step` starts every child without the toolkit root on `PYTHONPATH`."""

    KEEP = "/plan/keep"

    def child(self, environment: dict[str, str] | None) -> dict[str, str]:
        seen: list[dict[str, str]] = []

        def run(argv: list[str], **options: Any) -> subprocess.CompletedProcess[str]:
            seen.append(options["env"])
            return subprocess.CompletedProcess(argv, 0, "{}", "")

        with patch.object(base.subprocess, "run", run):
            base.run_toolkit_step(
                None,
                "probe",
                "environment",
                "round_close.py",
                ["--help"],
                cwd=Path("."),
                environment=environment,
            )
        return seen[0]

    def test_an_inherited_pythonpath_loses_only_the_toolkit_root(self) -> None:
        inherited = os.pathsep.join([str(base.ROOT), self.KEEP])
        with patch.dict(os.environ, {"PYTHONPATH": inherited}):
            child = self.child(None)
        self.assertEqual(self.KEEP, child["PYTHONPATH"])

    def test_an_explicit_environment_keeps_every_other_entry_and_variable(
        self,
    ) -> None:
        # A symlinked spelling of the root, as `/var` is of `/private/var`.
        with tempfile.TemporaryDirectory() as directory:
            link = Path(directory) / "toolkit"
            link.symlink_to(base.ROOT, target_is_directory=True)
            child = self.child(
                {"PYTHONPATH": os.pathsep.join([str(link), self.KEEP]), "LEAD": "1"}
            )
        self.assertEqual({"PYTHONPATH": self.KEEP, "LEAD": "1"}, child)

    def test_a_pythonpath_holding_only_the_root_is_dropped(self) -> None:
        child = self.child({"PYTHONPATH": str(base.ROOT), "LEAD": "1"})
        self.assertEqual({"LEAD": "1"}, child)

    def test_tmux_variables_are_removed_from_every_child_environment(self) -> None:
        child = self.child(
            {"TMUX": "/tmp/tmux.sock,1,0", "TMUX_PANE": "%1", "LEAD": "1"}
        )
        self.assertEqual({"LEAD": "1"}, child)


# One code-review finding planned by three cards, all in the first wave: its row
# carries a `Class:` clause (v149), and three cards give v145's residue form.
THREE_CARD_PACKAGE = (
    base.FixtureCard("IMPL-1", "CR-01", 1, "src/a.py"),
    base.FixtureCard("IMPL-2", "CR-01", 1, "src/b.py"),
    base.FixtureCard("IMPL-3", "CR-01", 1, "src/c.py"),
)
THREE_CARDS = tuple(card.card for card in THREE_CARD_PACKAGE)


class LayoutNewChainTests(base.DeliveryFlowFixture):
    """The chain in layout `new`: artifacts under `docs/plumbrule/`."""

    artifact_root = base.LAYOUT_NEW_ROOT
    package_cards = THREE_CARD_PACKAGE

    def first_round(self, path: str, run_id: str) -> tuple[str, tuple[Path, ...]]:
        """Round 1 through launch-verify; returns its report and collections."""
        self.prepare(path, run_id, wave=1)
        self.writer_commits(run_id)
        closed = self.close_round(path, run_id, 1, final=True)
        self.assertEqual("ok", closed["status"])
        self.retain_final_writer_captures(run_id)
        implementation = self.stub_implementation_report(
            path,
            (run_id,),
            cards=THREE_CARDS,
            wave_status="wave 1: 0 (marker present, log 13B)",
        )
        collections = (self.records / run_id / "collect.json",)
        verified = self.launch_verify(
            path, implementation, collections=collections, cards=THREE_CARDS, wave=1
        )
        self.assertEqual(
            ("ok", "launch-verify"), (verified["status"], verified["command"])
        )
        return implementation, collections

    def observe_resume_outcome(
        self, path: str, verification: str, collections: tuple[Path, ...]
    ) -> dict[str, Any]:
        observed = self.observe_verify(path)
        self.commit_observation(observed)
        resumed = self.resume(path, verification)
        self.assertEqual(("verify clean", []), (resumed["phase"], resumed["dirty"]))
        outcome = self.launch_outcome(
            path,
            verification,
            collections=(
                *collections,
                self.records / f"verify-{path}" / "collect-final.json",
            ),
            include_ledger=False,
        )
        self.assertEqual(
            ("ok", "launch-outcome"), (outcome["status"], outcome["command"])
        )
        return self.finish_closing_outcome(path, verification, collections, observed)

    def iv_finding(self, head: str, card: str) -> dict[str, Any]:
        """A target `IV-01` on ``card``, its row carrying its `Class:` clause."""
        return {
            "Findings": {
                "columns": [
                    "ID",
                    "Type",
                    "Severity",
                    "Source",
                    "Location",
                    "Problem",
                    "Recommendation",
                ],
                "rows": [
                    [
                        "IV-01",
                        "Fixture drift",
                        "⚠️ med.",
                        card,
                        "`src/a.py`",
                        "The first fixture product file is stale. First found by: review — verifier. "
                        "Class: singular — "
                        "one named fixture file; Reach: pipeline; trigger: fixture "
                        "reading; evidence: fixture",
                        "Refresh the first fixture product file.",
                    ]
                ],
            },
            "Expected effects": {
                "columns": ["Finding", "Observable", "Read how", "Value at emission"],
                "rows": [
                    [
                        f"`{head}#IV-01`",
                        "first fixture output",
                        "`python3 -c \"print('fixture')\"`",
                        "stale",
                    ]
                ],
            },
        }

    def observe_round(
        self,
        path: str,
        guide: str,
        iteration: int,
        previous: str,
        *targets: str,
        delivery_round: int | None = None,
        cost: str = "1",
    ) -> dict[str, Any]:
        """The committed post-verification observation of delivery round ``iteration``."""
        observed = self.step(
            path,
            "observe",
            "round_close.py",
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(self.root / self.ledger),
            "--guide",
            guide,
            "--iter",
            str(iteration),
            "--delivery-round",
            str(iteration if delivery_round is None else delivery_round),
            "--phase",
            "verify",
            "--round-cost",
            cost,
            "--progress-render",
            "--gate",
            "none",
            "--terminator",
            "none",
            "--previous",
            previous,
            *(argument for ref in targets for argument in ("--target-subset", ref)),
        )
        self.commit_observation(observed)
        return observed

    def replan_guide(self, head: str, cards: dict[str, str]) -> str:
        """Commit a target-IV replan guide as `impl-guide` writes one in layout `new`.

        Its `**Source:**` names the head bare, in the canonical alias
        `finding_guard open` prints; its cards cite the IV physically and all sit
        in wave 1. The dispatcher commits it through its staged-role gate.
        """
        replan = head.removesuffix(".md") + "-impl-guide-20261024-0400.md"
        alias = base.alias(self.artifact_root, head)
        sections = "".join(
            f"""### {card}: Refresh fixture product file `{file}`

**Source:** `{head}#IV-01`
**Severity/Priority:** medium
**Wave:** 1
**Reasoning tier:** standard

#### What to do

Refresh the stale fixture product file.

#### Scope
- Files: `{file}`
- New files: none
- Dependencies: none

#### Reading at guide time

`{head}#IV-01` — From the repository root: `python3 -c "print('fixture')"`

Value at emission: stale

#### Definition of Done
- [ ] The fixture reading prints `fixture`.
  reading: `python3 -c "print('fixture')"`

"""
            for card, file in cards.items()
        )
        agents = "".join(
            f"- **Agent {index + 1} — Workstream {chr(ord('A') + index)}: fixture "
            f"refresh {index + 1}** — {card} — files: `{file}` — complexity: S "
            "— reasoning: standard\n"
            for index, (card, file) in enumerate(cards.items())
        )
        version = (base.ROOT / "version.txt").read_text(encoding="utf-8").strip()
        base._write(
            self.root / replan,
            f"""# Implementation guide — fixture target-IV replan

**Toolkit version:** {version}
**Source:** {alias}
**Generated:** 2026-10-24 04:00 CET
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `{self.goal}`
**First guide:** `{self.guide}`
**Parent cycle:** `{self.plan}`
**Acceptance sweep:** none

{sections}## Execution plan

### Guide execution wave 1 (parallel)
{agents}
| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | {len(cards)} | {len(cards)} | S | standard | default | none | `fixture repository` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 -c "print('fixture gate')"` |

## Handoff
- Source: `{head}`
- Scope: `{head}#IV-01`
- State: `planned`
- Evidence: `fixture replan`
- Next: `/start-impl {replan}`
""",
        )
        plan = self.dispatcher_commit(replan, "fixture target-IV replan guide")
        self.assertEqual(
            [(replan, "guide-goal-plan")],
            [(entry["path"], entry["role"]) for entry in plan["paths"]],
        )
        return replan

    def test_target_iv_replan(self) -> None:
        path = "new_target_iv_replan"
        implementation, collections = self.first_round(path, "new-replan-run-1")
        head = base.rooted(self.artifact_root, base.VERIFICATION_REPORT)
        alias = base.alias(self.artifact_root, head)
        verification = self._verification_report(
            implementation,
            card_outcomes=dict.fromkeys(THREE_CARDS, "verified"),
            log_path=path,
            findings=self.iv_finding(head, "IMPL-1"),
        )
        observed = self.observe_round(
            path, self.guide, 1, str(self.initial_snapshot_path), f"{alias}#IV-01"
        )
        resumed = self.resume(path, verification)
        self.assertEqual(
            ("verify dirty", [f"{alias}#IV-01"], True),
            (
                resumed["phase"],
                resumed["open_target_ivs"],
                resumed["next_action"].startswith("target-IV replan required"),
            ),
        )

        # The auto first pass: budget feedback `initial`, no --verification/--cards.
        # A fixture writer writes its agent's name, so each replan agent takes a
        # file another agent wrote in round 1, and its commit changes bytes.
        replan_cards = {"IMPL-1": "src/b.py", "IMPL-2": "src/c.py"}
        replan = self.replan_guide(head, replan_cards)
        replan_path, run_id = f"{path}-replan", "new-replan-run-2"
        self.prepare(replan_path, run_id, guide=replan)
        launch = json.loads(
            (self.records / run_id / "launch-input.json").read_text(encoding="utf-8")
        )
        rows = inner_redispatch._rows((self.root / self.ledger).read_text("utf-8"))
        self.assertEqual(
            ([(replan, head, "planned", "Agent 1,Agent 2")], list(replan_cards)),
            (
                [(row[0], row[1], row[4], row[6]) for row in rows if row[7] == run_id],
                sorted(card for agent in launch["agents"] for card in agent["cards"]),
            ),
        )

        self.writer_commits(run_id)
        closed = self.close_round(replan_path, run_id, 1, final=True)
        self.assertEqual("ok", closed["status"])
        self.retain_final_writer_captures(run_id)
        stem = replan.removesuffix(".md")
        replan_implementation = self.stub_implementation_report(
            replan_path,
            (run_id,),
            cards=tuple(replan_cards),
            wave_status="wave 1: 0 (marker present, log 13B)",
            guide=replan,
            report=f"{stem}-impl-report-20261024-0500.md",
            delivery_round="2 of 2",
            summary={"Verification feedback": f"`{head}`"},
            step="replan-report-publish",
        )
        replan_collections = (self.records / run_id / "collect.json",)
        verified = self.launch_verify(
            replan_path,
            replan_implementation,
            collections=replan_collections,
            cards=tuple(replan_cards),
            wave=1,
            guide=replan,
        )
        self.assertEqual("ok", verified["status"])
        replan_verification = self._verification_report(
            replan_implementation,
            card_outcomes=dict.fromkeys(replan_cards, "verified"),
            path=f"{stem}-verify-report-20261024-0600.md",
            log_path=replan_path,
            guide=replan,
            delivery_round="2 of 2",
        )
        replan_observation = self.observe_round(
            replan_path, replan, 2, observed["snapshot"]
        )
        resumed = self.resume(replan_path, replan_verification, guide=replan)
        self.assertEqual(
            ("verify clean", [], []),
            (resumed["phase"], resumed["dirty"], resumed["open_target_ivs"]),
        )
        outcome = self.launch_outcome(
            replan_path,
            replan_verification,
            collections=(
                *replan_collections,
                self.records / f"verify-{replan_path}" / "collect-final.json",
            ),
            include_ledger=False,
            guide=replan,
        )
        self.assertEqual(
            ("ok", "launch-outcome"), (outcome["status"], outcome["command"])
        )
        self.finish_closing_outcome(
            replan_path,
            replan_verification,
            (
                *replan_collections,
                self.records / f"verify-{replan_path}" / "collect-final.json",
            ),
            replan_observation,
            guide=replan,
            iteration=3,
            delivery_round=2,
        )


class BaselineInFlightRowCell(base.DeliveryFlowFixture):
    """A committed in-flight row that names the starting round still closes its cycle.

    The consumer of pragmatic v181: O(1) `implement` was written with round 0, and
    the closing outcome keeps a controls table beside its measurements.
    """

    package_cards = THREE_CARD_PACKAGE

    def in_flight_row(self, delivery_round: int) -> tuple[str, ...]:
        source = base.alias(self.artifact_root, self.source)
        findings = dict.fromkeys(card.finding for card in self.package_cards)
        return (
            *("observe", "--root", str(self.root)),
            *("--ledger", str(self.root / self.ledger), "--guide", self.guide),
            *("--iter", "1", "--delivery-round", str(delivery_round)),
            *("--phase", "implement", "--round-cost", "0", "--progress-render"),
            *("--gate", "none", "--terminator", "none"),
            *("--previous", str(self.initial_snapshot_path)),
            *(
                argument
                for finding in findings
                for argument in ("--target-subset", f"{source}#{finding}")
            ),
        )

    def rewrite_row(self, written: str, replacement: str) -> None:
        ledger = self.root / self.ledger
        text = ledger.read_text(encoding="utf-8")
        self.assertEqual(1, text.count(written))
        ledger.write_text(text.replace(written, replacement), encoding="utf-8")
        base.git(self.root, "commit", "--quiet", "-am", "rewrite one ledger cell")

    def _report_publish(
        self, path: str, report: str, facts: dict[str, Any], **options: Any
    ) -> dict[str, Any]:
        """An outcome's `## Measurements` also holds a controls table."""
        table = facts["sections"].get("Measurements")
        if table is not None:
            rows = [table["columns"], ["---"] * len(table["columns"]), *table["rows"]]
            controls = [
                ["Finding", "Why an empty reading could mislead", "Control run now"],
                ["---"] * 3,
                [table["rows"][0][0], "a missing file", "the planted marker is found"],
            ]
            facts["sections"]["Measurements"] = "\n\n".join(
                "\n".join(f"| {' | '.join(row)} |" for row in block)
                if isinstance(block, list)
                else block
                for block in (rows, "### Controls", controls)
            )
        return super()._report_publish(path, report, facts, **options)

    def exercise_baseline_in_flight_row(self, path: str) -> None:
        self.step(
            path,
            "observe-in-flight",
            "round_close.py",
            *self.in_flight_row(0),
            refusal=(1, "round close blocked: observe: use round 1; Next: "),
        )
        # The row as an earlier toolkit wrote and committed it.
        with patch.object(round_close, "_validate_observation_targets"):
            code, out, err = drive(*self.in_flight_row(0))
        self.assertEqual((0, ""), (code, err))
        in_flight = json.loads(out)
        self.commit_observation(in_flight)
        _, verification, collections, _, _ = self.first_chain_round(path, observe=False)
        observed = self.step(
            path,
            "observe",
            "round_close.py",
            *("observe", "--root", str(self.root)),
            *("--ledger", str(self.root / self.ledger), "--guide", self.guide),
            *("--iter", "2", "--delivery-round", "1", "--phase", "verification"),
            *("--round-cost", "1", "--progress-render", "--gate", "none"),
            *("--terminator", "none", "--previous", in_flight["snapshot"]),
        )
        self.commit_observation(observed)
        resumed = self.resume(path, verification)
        self.assertEqual(("verify clean", []), (resumed["phase"], resumed["dirty"]))
        launched = self.launch_outcome(
            path,
            verification,
            (*collections, self.records / f"verify-{path}" / "collect-final.json"),
            include_ledger=False,
        )
        self.assertEqual("ok", launched["status"])
        outcome = self.publish_outcome(path, verification)
        # A rewritten row is a contradiction, whatever the reason for the rewrite.
        self.rewrite_row("\n| 1 | 0 | implement |", "\n| 1 | 1 | implement |")
        rewritten = subprocess.run(
            [
                *(sys.executable, str(base.ROOT / "tools/round_close.py"), "resume"),
                *("--root", str(self.root), "--guide", self.guide),
                *("--verification", verification, "--outcome", outcome),
                *("--ledger", str(self.root / self.ledger)),
            ],
            env=base.child_environment(None),
            capture_output=True,
            text=True,
            check=False,
        )
        state = json.loads(rewritten.stdout)
        self.assertEqual(
            (1, False, [f"{self.ledger}: the row first written as"]),
            (
                rewritten.returncode,
                state["cycle_complete"],
                [entry.partition(" | ")[0] for entry in state["contradictions"]],
            ),
        )
        self.rewrite_row("\n| 1 | 1 | implement |", "\n| 1 | 0 | implement |")
        self.observe_outcomes(path, (outcome,), observed["snapshot"], iteration=3)
        closed = self.resume_outcomes(path, verification, (outcome,))
        self.assertIs(closed["cycle_complete"], True)
        self.terminal_cell(
            path,
            verification,
            (outcome,),
            collections,
            accounting=closed.get("outcome_accounting"),
        )


class LegacyBaselineInFlightRowTests(BaselineInFlightRowCell):
    def test_baseline_in_flight_row(self) -> None:
        self.exercise_baseline_in_flight_row("legacy_baseline_in_flight_row")


class NewBaselineInFlightRowTests(BaselineInFlightRowCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_baseline_in_flight_row(self) -> None:
        self.exercise_baseline_in_flight_row("new_baseline_in_flight_row")


class PreVerifyResumptionCell(cells.AdmissionParityFixture):
    """The anonymized consumer replay of the B-13 source's `OP-01` and `OP-02`.

    Round 1 leaves one card dirty beside an IV held below the floor; round 2 is
    implemented and the host gate stops it before any verification; a pre-verify
    act and a budget approval admit round 3, whose verification resolves that IV.
    """

    act: str | None = None
    #: A resumed round's `prepare` budget fields and the refusal it expects.
    resumed: tuple[dict[str, Any], tuple[int, str] | None] | None = None
    FAILED = "quality gates, holistic audit"

    def step(self, path: str, step: str, script: str, *arguments: str, **options: Any):
        if step == "prepare" and self.resumed is not None:
            fields, options["refusal"] = self.resumed
            budget = Path(arguments[arguments.index("--execution-budget") + 1])
            request = json.loads(budget.read_text(encoding="utf-8"))
            budget.write_text(json.dumps({**request, **fields}))
        return super().step(path, step, script, *arguments, **options)

    def _report_facts(self, report: str, **kwargs: Any) -> dict[str, Any]:
        facts = super()._report_facts(report, **kwargs)
        if self.act is not None:
            facts["global_gate_resumption"] = self.act
        return facts

    def committed(self, legacy: str, text: str) -> str:
        """Commit one fixture document under this cell's artifact root."""
        path = base.rooted(self.artifact_root, legacy)
        base._write(self.root / path, text)
        base.git(self.root, "add", "--", path)
        base.git(self.root, "commit", "--quiet", "--message", "docs: fixture record")
        return path

    def bound(self, label: str, artifact: str) -> str:
        commit = base.git(self.root, "log", "-1", "--format=%H", "--", artifact)
        digest = hashlib.sha256((self.root / artifact).read_bytes()).hexdigest()
        return (
            f"**{label}:** `{artifact}`\n**{label} commit:** {commit}\n"
            f"**{label} SHA256:** {digest}\n"
        )

    def write_act(
        self, name: str, implementation: str, ledger: str | None, bound: int = 3
    ) -> str:
        """The operator's act; ``ledger`` None leaves the stop unbound."""
        blocked = (
            ""
            if ledger is None
            else self.bound(global_gate_resumption.LEDGER_LABEL, ledger)
        )
        act = self.committed(
            f"docs/audits/operator-decisions-{name}-resume.md",
            "# Global-gate resumption\n\n## RESUME-01\n\n**Status:** approved\n"
            f"**Kind:** {global_gate_resumption.KIND}\n**Guide:** `{self.guide}`\n"
            + blocked
            + self.bound("Latest implementation", implementation)
            + f"**Failed global checks:** `{self.FAILED}`\n"
            "**Operator message:** msg_0123-abcd — 2026-12-04T12:00:00Z — continue\n"
            f"**Scope:** {global_gate_resumption.SCOPE}\n**Round bound:** {bound}\n",
        )
        return f"{act}#RESUME-01"

    def observation(
        self, iteration: int, previous: str, *extra: str, phase: str = "verify"
    ) -> list[str]:
        return [
            "observe",
            *("--root", str(self.root), "--ledger", str(self.root / self.ledger)),
            *("--iter", str(iteration), "--delivery-round", str(min(iteration, 3))),
            *("--phase", phase, "--guide", self.guide, "--round-cost", "1"),
            *("--progress-render", "--gate", "none", "--terminator", "none"),
            *("--previous", previous, *extra),
        ]

    def resumption(self, verification: str, *extra: str) -> list[str]:
        return [
            "resume",
            *("--root", str(self.root), "--guide", self.guide),
            *("--verification", verification),
            *("--ledger", str(self.root / self.ledger), *extra),
        ]

    def attempt_report(
        self,
        path: str,
        name: str,
        stamp: str,
        delivery_round: str,
        feedback: str,
        previous_implementation: str,
        run: str | None = None,
    ) -> str:
        """An implementation report of `IMPL-1` over its round's one run."""
        return self.stub_implementation_report(
            f"{path}_{name}",
            (run or f"{path}-stopped-run",),
            cards=("IMPL-1",),
            wave_status="wave 1: 0 (marker present, log 13B); wave 2: blocked — "
            "the fixture repair selects only this card's wave",
            report=base.rooted(
                self.artifact_root,
                f"docs/impl-guides/{path}-{name}-impl-report-20261204-{stamp}.md",
            ),
            delivery_round=delivery_round,
            summary={
                "Invocation mode": "same-guide selective repair",
                "Verification feedback": f"`{feedback}`",
                "Previous verification-chain head": f"`{feedback}`",
                "Newest prior implementation evidence": f"`{previous_implementation}`",
            },
        )

    def exercise_pre_verify_resumption(self, path: str) -> None:
        verification = base.rooted(self.artifact_root, base.VERIFICATION_REPORT)
        low = {
            "Findings": {
                "columns": [
                    "ID",
                    "Type",
                    "Severity",
                    "Source",
                    "Location",
                    "Problem",
                    "Recommendation",
                ],
                "rows": [
                    [
                        "IV-01",
                        "Regression",
                        "💡 low",
                        "IMPL-1",
                        "`src/a.py`",
                        "A cosmetic message reads oddly. First found by: review —"
                        " verifier. Class: singular — one named line; Reach:"
                        " pipeline; trigger: fixture reading; evidence: fixture",
                        "Reword the message; no acceptance reading changes.",
                    ]
                ],
            },
            "Expected effects": {
                "columns": ["Finding", "Observable", "Read how", "Value at emission"],
                "rows": [
                    [
                        f"{verification}#IV-01",
                        "fixture message",
                        '`python3 -c "print(1)"`',
                        "reads oddly",
                    ]
                ],
            },
        }
        first, verification, _collections, observed, resumed = self.first_chain_round(
            path,
            card_outcomes={"IMPL-1": "partial", "IMPL-2": "verified"},
            findings=low,
        )
        assert observed is not None and resumed is not None
        op_01 = f"{base.alias(self.artifact_root, self.source)}#OP-01"
        iv = identity(base.alias(self.artifact_root, f"{verification}#IV-01"))
        self.assertEqual([iv], resumed["open_below_floor_ivs"])

        run_id = f"{path}-stopped-run"
        self.prepare(path, run_id, cards="IMPL-1", verification=verification)
        self.writer_commits(run_id, suffix="-repair")
        closed = self.close_round(path, run_id, 1, final=True)
        self.assertEqual("ok", closed["status"])
        self.retain_final_writer_captures(run_id)
        stopped = self.attempt_report(
            path, "stopped", "1300", "2 of 2", verification, first
        )
        ledger = self.committed(
            f"docs/impl-guides/{path}-ledger-20261204-1310.md",
            "# Terminal ledger — BLOCKED\n\n## Blocked handover\n\n```text\n"
            "state: BLOCKED\nstop_reason: global gate\nphase_at_stop: verify\n"
            f"failed_global_checks: {self.FAILED}\n"
            f"latest_impl_report: {base.alias(self.artifact_root, stopped)}\n"
            "verification_chain_head: "
            f"{base.alias(self.artifact_root, verification)}\n```\n",
        )
        approval = self.committed(
            f"docs/audits/operator-decisions-{path}-budget.md",
            f"**Status:** approved\n**Goal doc:** `{self.goal}`\n"
            f"**First guide:** `{self.guide}`\n**Cycle plan:** `{self.plan}`\n"
            "**New round bound:** 3\n",
        )
        budget = ("--budget-amendment", approval)
        unbound = self.write_act(f"{path}-unbound", stopped, None)
        act = self.write_act(path, stopped, ledger)
        second = self.observation(2, observed["snapshot"], "--target-subset", op_01)

        # Without its ledger binding the act stops the replay at its first step.
        before = (self.root / self.ledger).read_bytes()
        refused = self.tool(
            "round_close.py", *second, *budget, "--global-gate-resumption", unbound
        )
        self.assertEqual(1, refused.returncode, refused.stdout)
        self.assertIn(global_gate_resumption.LEDGER_LABEL, refused.stderr)
        self.assertEqual(before, (self.root / self.ledger).read_bytes())

        under = (*budget, "--global-gate-resumption", act)
        observed = self.step(path, "observe", "round_close.py", *second, *under)
        self.commit_observation(observed)
        continued = self.step(
            path, "resume", "round_close.py", *self.resumption(verification, *under)
        )
        self.assertEqual(
            ("verify dirty", 2, 3, 3, [iv]),
            (
                continued["phase"],
                continued["spent_rounds"],
                continued["next_attempt"],
                continued["round_bound"],
                continued["open_below_floor_ivs"],
            ),
        )
        self.assertEqual(
            [identity(f"{base.alias(self.artifact_root, self.guide)}#IMPL-2")],
            continued["verified"],
        )
        preflight = self.oracle(self.guide, verification, "IMPL-1", *under)
        self.assertEqual(0, preflight.returncode, preflight.stderr)
        self.assertEqual(1, self.oracle(self.guide, verification, "IMPL-1").returncode)
        context = self.directory / f"{path}-resumed-context.json"
        context.write_text(preflight.stdout, encoding="utf-8")

        # The stopped attempt's feedback has spent its one repair cycle; the
        # resumed round is a fresh attempt keyed by the act, under the same limit.
        run_id = f"{path}-resumed-run"
        options = {"cards": "IMPL-1", "verification": verification}
        refusal = (2, "INNER_REDISPATCH BLOCKED: extra cycle 2 exceeds 1/1 spent")
        self.resumed = ({"cycle": 2}, refusal)
        self.prepare(path, f"{run_id}-refused", **options, attempt_context=context)
        self.resumed = ({"feedback": act}, None)
        self.prepare(path, run_id, **options, attempt_context=context)
        self.resumed = None
        self.writer_commits(run_id, suffix="-resumed")
        closed = self.close_round(path, run_id, 1, final=True)
        self.assertEqual("ok", closed["status"])
        self.retain_final_writer_captures(run_id)
        self.act = act
        repair = self.attempt_report(
            path, "resumed", "1400", "3 of 3", verification, stopped, run_id
        )
        launched = self.launch_verify(
            path,
            repair,
            collections=(self.records / run_id / "collect.json",),
            cards=("IMPL-1",),
            wave=1,
            suffix="-resumed",
            verification=verification,
            attempt_context=context,
        )
        self.assertEqual(
            ("ok", "launch-verify"), (launched["status"], launched["command"])
        )
        repaired = self._verification_report(
            repair,
            card_outcomes={"IMPL-1": "verified", "IMPL-2": "not checked"},
            path=base.rooted(
                self.artifact_root,
                f"docs/impl-guides/{path}-resumed-verify-report-20261204-1410.md",
            ),
            log_path=path,
            delivery_round="3 of 3",
            previous_verification=verification,
            findings={
                "Global-gate resumption": f"**Global-gate resumption:** `{act}`",
                "Resolved prior IVs": {
                    "columns": ["Finding", "Cards", "Evidence"],
                    "rows": [
                        [
                            f"`{verification}#IV-01`",
                            f"`{self.guide}#IMPL-1`",
                            "the repaired card is freshly verified in this report",
                        ]
                    ],
                },
            },
        )
        third = self.step(
            path,
            "observe",
            "round_close.py",
            *self.observation(3, observed["snapshot"], *budget),
        )
        self.commit_observation(third)
        clean = self.step(
            path, "resume", "round_close.py", *self.resumption(repaired, *budget)
        )
        self.assertEqual(
            ("verify clean", [], [], 3),
            (
                clean["phase"],
                clean["dirty"],
                clean["open_below_floor_ivs"],
                clean["spent_rounds"],
            ),
        )
        launched_outcome = self.launch_outcome(
            path,
            repaired,
            (
                self.records / run_id / "collect.json",
                self.records / f"verify-{path}-resumed" / "collect-final.json",
            ),
            budget_amendments=(approval,),
        )
        self.assertEqual(
            ("ok", "launch-outcome"),
            (launched_outcome["status"], launched_outcome["command"]),
        )
        outcome = self.publish_outcome(path, repaired)
        closing = ("--outcome", outcome, *budget)
        fourth = self.step(
            path,
            "observe",
            "round_close.py",
            *self.observation(4, third["snapshot"], *closing, phase="verify-complete"),
        )
        self.commit_observation(fourth)
        completed = self.step(
            path, "resume", "round_close.py", *self.resumption(repaired, *closing)
        )
        self.assertEqual(
            (True, 3, []),
            (
                completed["cycle_complete"],
                completed["spent_rounds"],
                completed["open_below_floor_ivs"],
            ),
        )
        self.terminal_cell(
            path,
            repaired,
            (outcome,),
            (
                self.records / run_id / "collect.json",
                self.records / f"verify-{path}-resumed" / "collect-final.json",
            ),
            budget_amendments=(approval,),
        )
        records = base._step_records(self.class_step_log) + base._step_records(
            self.test_step_log
        )
        self.assertEqual(list(PRE_VERIFY_RESUMPTION_STEPS), logged_chain_steps(records))


class LegacyPreVerifyResumptionTests(PreVerifyResumptionCell):
    def test_pre_verify_resumption(self) -> None:
        self.exercise_pre_verify_resumption("legacy_pre_verify_resumption")


class FirstAttemptPreVerifyResumptionTests(PreVerifyResumptionCell):
    def test_a_first_attempts_resumed_round_closes_under_the_default_records_root(
        self,
    ) -> None:
        path = "first_attempt_resumption"
        # Every run of both rounds lands where a `prepare` without --records-root puts it.
        self.records = evidence_retention.provision_kind(self.root, "waves")
        cards = tuple(card.card for card in self.package_cards)
        waves = sorted({card.wave for card in self.package_cards})
        status = (
            "wave 1: blocked — the fixture closes this wave before final integration"
            "; wave 2: 0 (marker present, log 13B)"
        )
        stopped_runs = tuple(f"{path}-run-{wave}" for wave in waves)
        for wave, run_id in zip(waves, stopped_runs, strict=True):
            self.prepare(path, run_id, wave=wave)
            self.writer_commits(run_id)
            closed = self.close_round(path, run_id, wave, final=wave == waves[-1])
            self.assertEqual("ok", closed["status"])
        self.retain_final_writer_captures(stopped_runs[-1])
        stopped = self.stub_implementation_report(
            path, stopped_runs, cards=cards, wave_status=status
        )
        ledger = self.committed(
            f"docs/impl-guides/{path}-ledger-20261204-1310.md",
            "# Terminal ledger — BLOCKED\n\n## Blocked handover\n\n```text\n"
            "state: BLOCKED\nstop_reason: global gate\nphase_at_stop: verify\n"
            f"failed_global_checks: {self.FAILED}\n"
            f"latest_impl_report: {base.alias(self.artifact_root, stopped)}\n"
            "verification_chain_head: none\n```\n",
        )
        act = self.write_act(path, stopped, ledger, bound=2)
        under = ("--global-gate-resumption", act)
        targets = [
            part
            for card in self.package_cards
            for part in (
                "--target-subset",
                f"{base.alias(self.artifact_root, self.source)}#{card.finding}",
            )
        ]
        observed = self.step(
            path,
            "observe",
            "round_close.py",
            *self.observation(1, str(self.initial_snapshot_path), *targets, *under),
        )
        self.commit_observation(observed)
        resumed = self.step(
            path, "resume", "round_close.py", *self.resumption("none", *under)
        )
        self.assertEqual(
            (1, 2, []),
            (resumed["spent_rounds"], resumed["next_attempt"], resumed["verified"]),
        )

        # The resumed round is keyed by the act; `--verification none` reads as absent.
        self.resumed = ({"feedback": act, "kind": "planned", "cycle": 0}, None)
        resumed_runs = tuple(f"{path}-resumed-{wave}" for wave in waves)
        for wave, run_id in zip(waves, resumed_runs, strict=True):
            options = {"verification": "none"} if wave == waves[0] else {}
            self.prepare(path, run_id, wave=wave, **options)
            self.writer_commits(run_id, suffix="-resumed")
            closed = self.close_round(path, run_id, wave, final=wave == waves[-1])
            self.assertEqual("ok", closed["status"])
        self.resumed = None
        self.retain_final_writer_captures(resumed_runs[-1])
        self.act = act
        repair = self.stub_implementation_report(
            f"{path}_resumed",
            resumed_runs,
            cards=cards,
            wave_status=status,
            report=base.rooted(
                self.artifact_root,
                f"docs/impl-guides/{path}-impl-report-20261204-1400.md",
            ),
            delivery_round="2 of 2",
            summary={"Newest prior implementation evidence": f"`{stopped}`"},
        )
        launched = self.launch_verify(
            path,
            repair,
            collections=tuple(
                self.records / run / "collect.json" for run in resumed_runs
            ),
            cards=cards,
            wave=waves[-1],
            suffix="-resumed",
        )
        self.assertEqual(
            ("ok", "launch-verify"), (launched["status"], launched["command"])
        )
        verified = self._verification_report(
            repair,
            card_outcomes=dict.fromkeys(cards, "verified"),
            path=base.rooted(
                self.artifact_root,
                f"docs/impl-guides/{path}-verify-report-20261204-1410.md",
            ),
            log_path=path,
            delivery_round="2 of 2",
            findings={"Global-gate resumption": f"**Global-gate resumption:** `{act}`"},
        )
        second = self.step(
            path,
            "observe",
            "round_close.py",
            *self.observation(2, observed["snapshot"]),
        )
        self.commit_observation(second)
        clean = self.step(path, "resume", "round_close.py", *self.resumption(verified))
        self.assertEqual(
            ("verify clean", 2, []),
            (clean["phase"], clean["spent_rounds"], clean["dirty"]),
        )
        self.assertEqual(
            sorted(
                identity(f"{base.alias(self.artifact_root, self.guide)}#{card}")
                for card in cards
            ),
            sorted(clean["verified"]),
        )


class UnshapedConsumerReportTests(unittest.TestCase):
    def assert_report_paths(self, expected: list[str], actual: list[str]) -> None:
        self.assertEqual(
            [identity(path) for path in expected],
            [identity(path) for path in actual],
        )

    def citing_cells(
        self, report: str, cell: ChainCell | None = None
    ) -> tuple[ChainCell, ...]:
        selected = CHAIN_MATRIX[0] if cell is None else cell
        partner = next(
            candidate
            for candidate in CHAIN_MATRIX
            if candidate.layout != selected.layout and candidate.steps[-1] == "terminal"
        )
        return tuple(
            candidate._replace(provenance=(f"{report}#CR-01",))
            for candidate in (selected, partner)
        )

    def test_v149_report_requires_a_cell_and_matrix_provenance_cites_it(self) -> None:
        report = "docs/audits/pragmatic-review-report-v149.md"
        self.assert_report_paths(
            [report], unshaped_consumer_reports(base.ROOT, "16.12.51", ())
        )
        self.assertEqual(
            [], unshaped_consumer_reports(base.ROOT, "16.12.51", CHAIN_MATRIX)
        )

    def test_bare_report_path_provenance_cites_it_for_every_matrix_cell(self) -> None:
        report = "docs/audits/pragmatic-review-report-v149.md"
        # Only a cell that reaches `terminal` shapes a consumer report.
        for cell in (cell for cell in CHAIN_MATRIX if cell.steps[-1] == "terminal"):
            with self.subTest(layout=cell.layout, shape=cell.shape):
                partner = next(
                    candidate
                    for candidate in CHAIN_MATRIX
                    if candidate.layout != cell.layout
                    and candidate.steps[-1] == "terminal"
                )
                cells = (
                    cell._replace(provenance=(report,)),
                    partner._replace(provenance=(report,)),
                )
                self.assert_report_paths(
                    [], unshaped_consumer_reports(base.ROOT, "16.12.51", cells)
                )
                self.assert_report_paths(
                    [report],
                    unshaped_consumer_reports(base.ROOT, "16.12.51", (cells[0],)),
                )

    def test_cells_must_reach_terminal_in_both_layouts(self) -> None:
        report = "docs/audits/pragmatic-review-report-v149.md"
        terminal_pair = self.citing_cells(report)
        self.assert_report_paths(
            [], unshaped_consumer_reports(base.ROOT, "16.12.51", terminal_pair)
        )

        short_pair = tuple(
            cell._replace(steps=THROUGH_TERMINAL[:5]) for cell in terminal_pair
        )
        self.assert_report_paths(
            [report], unshaped_consumer_reports(base.ROOT, "16.12.51", short_pair)
        )

        legacy_pair = tuple(
            cell._replace(provenance=(f"{report}#CR-01",))
            for cell in CHAIN_MATRIX
            if cell.layout == "legacy" and cell.steps[-1] == "terminal"
        )[:2]
        self.assert_report_paths(
            [report], unshaped_consumer_reports(base.ROOT, "16.12.51", legacy_pair)
        )

        short_legacy = terminal_pair[0]._replace(steps=THROUGH_TERMINAL[:5])
        self.assert_report_paths(
            [report],
            unshaped_consumer_reports(base.ROOT, "16.12.51", (short_legacy,)),
        )
        empty_legacy = terminal_pair[0]._replace(steps=())
        self.assert_report_paths(
            [report],
            unshaped_consumer_reports(base.ROOT, "16.12.51", (empty_legacy,)),
        )
        empty_path_legacy = terminal_pair[0]._replace(provenance=("",))
        self.assert_report_paths(
            [report],
            unshaped_consumer_reports(
                base.ROOT, "16.12.51", (empty_path_legacy, terminal_pair[1])
            ),
        )

    def test_v145_v142_and_v139_report_shapes_are_exact(self) -> None:
        v145 = "docs/audits/pragmatic-review-report-v145.md"
        v142 = "docs/audits/pragmatic-review-report-v142.md"
        v139 = "docs/audits/pragmatic-review-report-v139.md"
        self.assert_report_paths(
            [v145], unshaped_consumer_reports(base.ROOT, "16.12.49", ())
        )
        self.assert_report_paths(
            [], unshaped_consumer_reports(base.ROOT, "16.12.49", CHAIN_MATRIX)
        )
        self.assert_report_paths(
            [v142], unshaped_consumer_reports(base.ROOT, "16.12.47", ())
        )
        self.assert_report_paths(
            [v142], unshaped_consumer_reports(base.ROOT, "16.12.47", CHAIN_MATRIX)
        )
        self.assert_report_paths(
            [v139], unshaped_consumer_reports(base.ROOT, "16.12.45", ())
        )

    def test_release_16_12_50_has_no_consumer_shaped_report(self) -> None:
        self.assertEqual([], unshaped_consumer_reports(base.ROOT, "16.12.50", ()))

    def synthetic_repository(
        self, report_text: str, report: str = "docs/audits/fixture.md"
    ) -> tuple[Path, str]:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        report_path = root / report
        report_path.parent.mkdir(parents=True)
        report_path.write_text(report_text, encoding="utf-8")
        (root / "CHANGELOG.md").write_text(
            f"## [1.0.0] - fixture\n\nEvidence: [fixture]({report})\n",
            encoding="utf-8",
        )
        return root, report

    def test_subject_label_names_consumer_and_requires_a_cell(self) -> None:
        root, report = self.synthetic_repository(
            "## Review moment\n- **Subject.** A consumer reported a chain defect.\n"
            "\n## Summary\n"
        )
        self.assert_report_paths([report], unshaped_consumer_reports(root, "1.0.0", ()))
        self.assertEqual(
            [], unshaped_consumer_reports(root, "1.0.0", self.citing_cells(report))
        )

    def test_consumer_words_outside_labels_or_after_summary_do_not_trigger(
        self,
    ) -> None:
        for report_text in (
            "## Review moment\n- **Scope:** no consumer repository was read.\n"
            "\n## Summary\n",
            "## Review moment\n- **Evidence:** a consumer reported a defect.\n"
            "\n## Summary\n",
            "## Review moment\n\n## Summary\n- **Trigger:** a consumer reported a defect.\n",
        ):
            with self.subTest(report=report_text):
                root, report = self.synthetic_repository(report_text)
                self.assertEqual([], unshaped_consumer_reports(root, "1.0.0", ()))

    def test_no_chain_shape_holds_exactly_the_eleven_legacy_reasons(self) -> None:
        # Frozen: a new Option A/B report self-evidences from its Findings table,
        # so a twelfth hand-written reason reddens here instead of growing the table.
        self.assertEqual(
            sorted(NO_CHAIN_SHAPE),
            sorted(
                identity(f"docs/audits/pragmatic-review-report-v{version}.md")
                for version in (151, 152, 153, 154, 155, 156, 159, 161, 162, 163, 170)
            ),
        )
        self.assertTrue(all(reason.strip() for reason in NO_CHAIN_SHAPE.values()))
        report = "docs/audits/pragmatic-review-report-v151.md"
        root, report = self.synthetic_repository(
            "## Review moment\n- **Scope:** a consumer reported a chain defect.\n"
            "\n## Summary\n",
            report,
        )
        self.assertEqual([], unshaped_consumer_reports(root, "1.0.0", ()))
        with patch.dict(NO_CHAIN_SHAPE, {identity(report): "  "}):
            self.assert_report_paths(
                [report], unshaped_consumer_reports(root, "1.0.0", ())
            )

    def option_report(self, findings: str, rest: str = "") -> str:
        return (
            "## Review moment\n- **Scope:** consumer defect\n\n## Summary\n"
            "- Deleted false refusal.\n\n## Findings\n"
            "| ID | Severity | Proposed subtraction |\n|----|----|----|\n"
            + findings
            + rest
        )

    def test_every_findings_row_declaring_option_a_or_b_self_evidences(self) -> None:
        a_row = (
            "| CR-01 | med | **Chain shape:** option A, so a unit test suffices. |\n"
        )
        b_row = "| CR-02 | low | Delete it. **Chain shape:** option B |\n"
        bare = "| CR-03 | low | Delete the duplicate reader. |\n"
        for name, admitted, neighbour in (
            ("one row, comma", a_row, a_row.replace("option A", "option C")),
            ("rows mixing A and B", a_row + b_row, a_row + b_row + bare),
            (
                "full stop",
                "| CR-01 | med | **Chain shape:** option B. Fast test. |\n",
                "| CR-01 | med | **Chain shape:** option BA. Fast test. |\n",
            ),
            (
                "space",
                "| CR-01 | med | **Chain shape:** option A so fast. |\n",
                "| CR-01 | med | Chain shape: option A so fast. |\n",
            ),
        ):
            with self.subTest(name):
                root, report = self.synthetic_repository(self.option_report(admitted))
                self.assertEqual([], unshaped_consumer_reports(root, "1.0.0", ()))
                root, report = self.synthetic_repository(self.option_report(neighbour))
                self.assert_report_paths(
                    [report], unshaped_consumer_reports(root, "1.0.0", ())
                )

    def test_every_other_declaration_shape_stays_unshaped_without_a_cell(self) -> None:
        declared = "**Chain shape:** option A, so a unit test suffices."
        a_row = f"| CR-01 | med | {declared} |\n"
        moment = "## Review moment\n- **Scope:** consumer defect\n\n## Summary\n"
        for name, report_text in (
            ("no Findings table", moment + "- Deleted false refusal.\n\n## Findings\n"),
            ("one row lacks it", self.option_report(a_row + "| CR-02 | low | x |\n")),
            ("option C", self.option_report(a_row.replace("option A", "option C"))),
            (
                "options A/B",
                self.option_report(a_row.replace("option A", "options A/B")),
            ),
            ("option AB", self.option_report(a_row.replace("option A", "option AB"))),
            ("unbolded", self.option_report(a_row.replace("**Chain shape:**", ""))),
            (
                "Summary only",
                moment + f"- {declared}\n\n## Findings\n| x |\n|---|\n| y |\n",
            ),
            (
                "Expected effects table only",
                moment
                + "- x\n\n## Findings\n- CR-01, see below.\n\n## Expected effects\n"
                + f"| ID | Effect |\n|----|----|\n| CR-01 | {declared} |\n",
            ),
            (
                "another section's table only",
                moment + f"| ID | Note |\n|----|----|\n{a_row}\n## Findings\n- CR-01\n",
            ),
            (
                "HTML comment",
                self.option_report(f"| CR-01 | med | <!-- {declared} --> |\n"),
            ),
            (
                "strikethrough",
                self.option_report(f"| CR-01 | med | ~~{declared}~~ |\n"),
            ),
        ):
            with self.subTest(name):
                root, report = self.synthetic_repository(report_text)
                self.assert_report_paths(
                    [report], unshaped_consumer_reports(root, "1.0.0", ())
                )
                self.assertEqual(
                    [],
                    unshaped_consumer_reports(root, "1.0.0", self.citing_cells(report)),
                )

    def test_option_declaration_never_flags_a_non_consumer_or_double_counts(
        self,
    ) -> None:
        a_row = (
            "| CR-01 | med | **Chain shape:** option A, so a unit test suffices. |\n"
        )
        text = self.option_report(a_row).replace("consumer defect", "toolkit defect")
        for report_text in (text, text.replace("**Chain shape:** option A", "")):
            with self.subTest(report=report_text):
                root, _ = self.synthetic_repository(report_text)
                self.assertEqual([], unshaped_consumer_reports(root, "1.0.0", ()))
        root, report = self.synthetic_repository(self.option_report(a_row))
        self.assertEqual(
            [], unshaped_consumer_reports(root, "1.0.0", self.citing_cells(report))
        )
        bare = self.option_report("| CR-01 | med | Delete it. |\n")
        root, report = self.synthetic_repository(bare)
        changelog = root / "CHANGELOG.md"
        changelog.write_text(
            changelog.read_text(encoding="utf-8") + f"Again: [twice]({report})\n",
            encoding="utf-8",
        )
        self.assert_report_paths([report], unshaped_consumer_reports(root, "1.0.0", ()))

    def test_released_option_a_reports_pass_through_the_rule(self) -> None:
        for version in ("16.12.95", "16.12.94"):
            with self.subTest(version=version):
                self.assertEqual(
                    [], unshaped_consumer_reports(base.ROOT, version, CHAIN_MATRIX)
                )
                self.assertEqual([], unshaped_consumer_reports(base.ROOT, version, ()))

    def test_a_link_to_a_missing_report_is_ignored(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        (root / "CHANGELOG.md").write_text(
            "## [1.0.0] - fixture\n\nEvidence: [missing](docs/audits/missing.md)\n",
            encoding="utf-8",
        )
        self.assertEqual([], unshaped_consumer_reports(root, "1.0.0", ()))

    def test_newest_release_section_is_shaped(self) -> None:
        changelog = (base.ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        newest = re.search(r"(?m)^## \[([^\]]+)\]", changelog)
        self.assertIsNotNone(newest)
        assert newest is not None
        self.assertEqual(
            [], unshaped_consumer_reports(base.ROOT, newest.group(1), CHAIN_MATRIX)
        )
