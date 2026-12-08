"""The planned-after-repair cells of `tests.test_admission_parity_e2e_5`, split off by TestCase.

`docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-03`: the
retained module's `PlannedAfterRepairCell` is reached by attribute, never imported by name.
"""

from __future__ import annotations

import unittest

from tests import test_admission_parity_e2e_5 as parity
from tests import test_delivery_flow_e2e as base


class LegacyPlannedAfterRepairTests(parity.PlannedAfterRepairCell):
    def test_a_planned_dispatch_after_its_repair_is_refused_as_a_repair(self) -> None:
        self.exercise_planned_after_repair("legacy_planned_after_repair")


class NewPlannedAfterRepairTests(parity.PlannedAfterRepairCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_a_planned_dispatch_after_its_repair_is_refused_as_a_repair(self) -> None:
        self.exercise_planned_after_repair("new_planned_after_repair")


if __name__ == "__main__":
    unittest.main()
