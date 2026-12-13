"""The new-layout base cell, split from the matrix reader module."""

from __future__ import annotations

from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base


class NewBaseChainTests(base.DeliveryFlowFixture):
    artifact_root = base.LAYOUT_NEW_ROOT
    package_cards = chain.THREE_CARD_PACKAGE

    def test_base(self) -> None:
        _implementation, verification, collections, observed, resumed = (
            self.first_chain_round("new_base")
        )
        self.assertIsNotNone(observed)
        self.assertIsNotNone(resumed)
        assert observed is not None
        assert resumed is not None
        self.assertEqual(("verify clean", []), (resumed["phase"], resumed["dirty"]))
        launched = self.launch_outcome(
            "new_base",
            verification,
            (
                *collections,
                self.records / "verify-new_base" / "collect-final.json",
            ),
            include_ledger=False,
        )
        self.assertEqual(
            ("ok", "launch-outcome"), (launched["status"], launched["command"])
        )
        self.finish_closing_outcome("new_base", verification, collections, observed)


class NewPreVerifyResumptionTests(chain.PreVerifyResumptionCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_pre_verify_resumption(self) -> None:
        self.exercise_pre_verify_resumption("new_pre_verify_resumption")
