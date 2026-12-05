"""Mid-round delivery-flow observation matrix cell."""

from __future__ import annotations

from tests import test_delivery_flow_e2e as base


class DeliveryFlowObservationE2ETests(base.DeliveryFlowFixture):
    """The original two-card package for the mid-round observation case."""

    package_cards = base.TWO_CARD_PACKAGE

    def test_mid_round_observation(self) -> None:
        self._mid_round_observation("implement")


class NewDeliveryFlowObservationE2ETests(DeliveryFlowObservationE2ETests):
    artifact_root = base.LAYOUT_NEW_ROOT
