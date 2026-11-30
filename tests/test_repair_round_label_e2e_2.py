"""Layout-`new` repair-round label cell; see `tests.test_repair_round_label_e2e`."""

from __future__ import annotations

from tests import test_delivery_flow_e2e as base
from tests import test_repair_round_label_e2e as label


class NewRepairRoundLabelTests(label.RepairRoundLabelCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_a_repair_carrying_round_ones_label_resumes_as_round_two(self) -> None:
        self.exercise_copied_label("new_copied_label")
