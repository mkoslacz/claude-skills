"""Census of the lifecycle admission entry points and how each meets the oracle.

`docs/audits/pragmatic-review-report-v154.md#CR-01`. The entry points are
derived from the CLI tools' own argparse trees: every literal
`add_parser("...")` subcommand of an `ADMISSION_TOOLS` module, plus each
module's bare invocation. Each is classified once, here, in code; a
subcommand added to one of these tools fails this census until it is
classified, and a `parity` entry names test cases that drive the point and the
oracle on one input. The classes:

- ``oracle``: the point is the phase oracle, or calls `resume_machine`, a
  phase-contract transition, or a predicate the oracle also reads;
- ``parity``: the point decides whether a round starts and is pinned by
  parity cells against the oracle's own admission of that step;
- ``inherits``: the point consumes a dispatch's run records (`launch-input.json`,
  `collect.json`) or reports of an attempt such a dispatch admitted;
- ``exception``: an admission the oracle cannot read at that point, kept with
  its reason;
- ``none``: the point admits no lifecycle step and commits no artifact.
"""

from __future__ import annotations

import ast
import importlib
import unittest

from tests import test_delivery_flow_e2e as base

ADMISSION_TOOLS = (
    "tools/codex_wave.py",
    "tools/inner_redispatch.py",
    "tools/lifecycle_gate_dispatch.py",
    "tools/outcome_measurement_recovery.py",
    "tools/protected_runtime_record.py",
    "tools/round_close.py",
    "tools/round_evidence.py",
    "tools/wave_driver.py",
)

SELECTIVE = (
    "tests.test_admission_parity_e2e.LegacySelectiveRepairTests",
    "tests.test_admission_parity_e2e.NewSelectiveRepairTests",
)
EFFECT = (
    "tests.test_admission_parity_e2e_2.LegacyEffectReplanTests",
    "tests.test_admission_parity_e2e_2.NewEffectReplanTests",
)
REPLAN = (
    "tests.test_replan_admission_e2e.LegacyRecardReplanTests",
    "tests.test_replan_admission_e2e.NewRecardReplanTests",
)
VERIFIED = (
    "tests.test_admission_parity_e2e_3.LegacyVerifiedCardRepairTests",
    "tests.test_admission_parity_e2e_3.NewVerifiedCardRepairTests",
)

#: (tool, subcommand or "" for the bare invocation) -> (class, parity cells or reason).
ADMISSION_POINTS: dict[tuple[str, str], tuple[str, tuple[str, ...] | str]] = {
    ("tools/codex_wave.py", ""): ("parity", VERIFIED + EFFECT),
    ("tools/codex_wave.py", "close"): ("inherits", "closes a prepared Codex wave"),
    ("tools/inner_redispatch.py", ""): (
        "none",
        "reserves cost only; prepare or codex_wave admits the launch",
    ),
    ("tools/lifecycle_gate_dispatch.py", ""): (
        "exception",
        "an EFF guide's staged gate has no outcome accounting to replay",
    ),
    ("tools/outcome_measurement_recovery.py", ""): ("oracle", "resume_machine"),
    ("tools/outcome_measurement_recovery.py", "prepare"): ("oracle", "resume_machine"),
    ("tools/protected_runtime_record.py", ""): (
        "none",
        "the runtime floor of a protected owner; no lifecycle state",
    ),
    ("tools/round_close.py", ""): ("none", "a subcommand is required"),
    ("tools/round_close.py", "integrate"): ("inherits", "a prepared wave's writers"),
    ("tools/round_close.py", "report-kit"): ("none", "renders an author brief"),
    ("tools/round_close.py", "report-route"): ("none", "resolves an author route"),
    ("tools/round_close.py", "report-author"): ("inherits", "an admitted attempt"),
    ("tools/round_close.py", "report"): ("inherits", "an admitted attempt's report"),
    ("tools/round_close.py", "draft"): ("none", "renders to stdout"),
    ("tools/round_close.py", "cost-receipt"): ("none", "renders to stdout"),
    ("tools/round_close.py", "admission-envelope"): ("none", "renders to stdout"),
    ("tools/round_close.py", "preflight"): ("inherits", "an admitted attempt's draft"),
    ("tools/round_close.py", "package-preflight"): (
        "oracle",
        "begin_implementation_attempt, replay",
    ),
    ("tools/round_close.py", "ledger-init"): ("oracle", "observe, replay"),
    ("tools/round_close.py", "stage-row"): ("none", "a stage-table row"),
    ("tools/round_close.py", "observe"): ("oracle", "resume_machine"),
    ("tools/round_close.py", "correct-observation"): ("oracle", "resume_machine"),
    ("tools/round_close.py", "progress"): ("none", "read-only display"),
    ("tools/round_close.py", "retain"): ("none", "evidence retention"),
    ("tools/round_close.py", "resume"): ("oracle", "resume_machine"),
    ("tools/round_close.py", "correct-head"): ("oracle", "expected_previous_head"),
    ("tools/round_close.py", "correct-supplement"): (
        "oracle",
        "measurement_supplement_correction",
    ),
    ("tools/round_close.py", "correct-source"): ("oracle", "source_report_tuples"),
    ("tools/round_close.py", "terminal"): ("oracle", "resume_machine"),
    ("tools/round_close.py", "replay"): ("oracle", "DeliveryPhaseMachine"),
    ("tools/round_evidence.py", ""): ("none", "a subcommand is required"),
    ("tools/round_evidence.py", "declare"): ("parity", VERIFIED + EFFECT),
    ("tools/round_evidence.py", "bind-native"): ("none", "evidence capture"),
    ("tools/round_evidence.py", "start-native"): ("none", "evidence capture"),
    ("tools/round_evidence.py", "capture"): ("none", "evidence capture"),
    ("tools/round_evidence.py", "gap"): ("none", "evidence capture"),
    ("tools/round_evidence.py", "collect"): ("inherits", "a prepared wave's writers"),
    ("tools/round_evidence.py", "plan-admission"): ("parity", VERIFIED),
    ("tools/round_evidence.py", "historical-adjudication"): (
        "none",
        "prepares a protected adjudication subject",
    ),
    ("tools/round_evidence.py", "measurement-repair"): (
        "oracle",
        "repair_measurement_corrections",
    ),
    ("tools/round_evidence.py", "repair-preflight"): (
        "oracle",
        "begin_implementation_attempt",
    ),
    ("tools/round_evidence.py", "admitted-state"): ("inherits", "collected writers"),
    ("tools/round_evidence.py", "gate-reuse"): ("none", "gate evidence"),
    ("tools/round_evidence.py", "gate-run"): ("none", "gate evidence"),
    ("tools/wave_driver.py", ""): ("none", "a subcommand is required"),
    ("tools/wave_driver.py", "prepare"): ("parity", VERIFIED + EFFECT + REPLAN),
    ("tools/wave_driver.py", "close"): ("inherits", "a prepared wave"),
    ("tools/wave_driver.py", "close-round"): ("parity", SELECTIVE),
    ("tools/wave_driver.py", "launch-verify"): ("inherits", "a prepared round"),
    ("tools/wave_driver.py", "launch-outcome"): (
        "exception",
        "a launch cannot know whether its outcome is closing or scoped",
    ),
    ("tools/wave_driver.py", "retain"): ("none", "evidence retention"),
}


def derived_entry_points() -> set[tuple[str, str]]:
    """Every literal subcommand of each admission tool, plus its bare invocation."""
    points: set[tuple[str, str]] = set()
    for tool in ADMISSION_TOOLS:
        tree = ast.parse((base.ROOT / tool).read_text(encoding="utf-8"))
        points.add((tool, ""))
        points.update(
            (tool, node.args[0].value)
            for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "add_parser"
            and node.args
            and isinstance(node.args[0], ast.Constant)
            and isinstance(node.args[0].value, str)
        )
    return points


class AdmissionParityCensusTests(unittest.TestCase):
    def test_every_admission_entry_point_is_classified_once(self) -> None:
        self.assertEqual(derived_entry_points(), set(ADMISSION_POINTS))

    def test_every_parity_entry_names_existing_parity_cells(self) -> None:
        missing = []
        for point, (kind, cells) in sorted(ADMISSION_POINTS.items()):
            if kind != "parity":
                continue
            for cell in cells:
                module, _, name = cell.rpartition(".")
                if not isinstance(
                    getattr(importlib.import_module(module), name, None), type
                ):
                    missing.append(f"{point}: {cell}")
        self.assertEqual([], missing)

    def test_every_entry_has_a_known_class(self) -> None:
        self.assertEqual(
            set(),
            {kind for kind, _ in ADMISSION_POINTS.values()}
            - {"oracle", "parity", "inherits", "exception", "none"},
        )


if __name__ == "__main__":
    unittest.main()
