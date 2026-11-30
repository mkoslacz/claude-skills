"""Layout-`new` protected launch cell; see `tests.test_protected_on_demand_e2e`."""

from __future__ import annotations

from tests import test_delivery_flow_e2e as base
from tests import test_protected_on_demand_e2e as launch


class NewProtectedOnDemandLaunchTests(launch.ProtectedOnDemandLaunchCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_a_claude_verifier_reads_on_demand_and_returns_a_draft_path(self) -> None:
        self.exercise_launch("new_on_demand")
