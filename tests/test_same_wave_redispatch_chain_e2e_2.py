from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tests.test_same_wave_redispatch_chain_e2e import SameWaveRedispatchCell
from tests.artifact_layout import identity
from tools import inner_redispatch

PROVENANCE = identity("docs/audits/pragmatic-review-report-v166.md#CR-05")


class NewSameWaveRedispatchChainTests(SameWaveRedispatchCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_same_wave_redispatch(self) -> None:
        cell = next(
            item
            for item in chain.CHAIN_MATRIX
            if (item.layout, item.shape) == ("new", "same-wave-redispatch")
        )
        self.assertEqual((PROVENANCE,), cell.provenance)
        self.assertEqual(
            2,
            inner_redispatch.limit_from_plan(
                (self.root / self.guide).read_text(encoding="utf-8")
            ),
        )
        self.exercise_same_wave_redispatch("new_same_wave_redispatch")
