"""The below-floor probe cells of `tests.test_admission_parity_e2e_4`, split off by TestCase.

`docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-03`: the
retained module's `BelowFloorProbeCell` fixture is reached by attribute, never imported
by name, so each test is collected here and nowhere else.
"""

from __future__ import annotations

import unittest

from tests import test_admission_parity_e2e_4 as parity
from tests import test_delivery_flow_e2e as base


class LegacyBelowFloorProbeTests(parity.BelowFloorProbeCell):
    def test_a_below_floor_probe_defect_admits_its_measurement_repair(self) -> None:
        self.exercise_below_floor_probe("legacy_below_floor_probe")


class NewBelowFloorProbeTests(parity.BelowFloorProbeCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_a_below_floor_probe_defect_admits_its_measurement_repair(self) -> None:
        self.exercise_below_floor_probe("new_below_floor_probe")


if __name__ == "__main__":
    unittest.main()
