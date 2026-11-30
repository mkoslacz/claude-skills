"""New landed matrix cell."""

from __future__ import annotations

from tests import test_consumer_chain_e2e_4 as landed
from tests import test_delivery_flow_e2e as base


class NewLandedTests(landed.LandedChainCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_landed(self) -> None:
        self.exercise_landed("new_landed")
