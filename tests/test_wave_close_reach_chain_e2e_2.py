from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tests.test_wave_close_reach_chain_e2e import GITLINK_PROVENANCE, WaveCloseReachCell
from tests.artifact_layout import identity
from tools import wave_driver

PROVENANCE = identity("docs/audits/pragmatic-review-report-v166.md#CR-03")


class NewWaveCloseReachChainTests(WaveCloseReachCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_wave_close_reach(self) -> None:
        cell = next(
            item
            for item in chain.CHAIN_MATRIX
            if (item.layout, item.shape) == ("new", "wave-close-reach")
        )
        self.assertEqual((PROVENANCE, GITLINK_PROVENANCE), cell.provenance)
        self.assertEqual("tools/gate_depth.py", wave_driver.GATE_DEPTH_OWNER)
        self.exercise_wave_close_reach("new_wave_close_reach")
