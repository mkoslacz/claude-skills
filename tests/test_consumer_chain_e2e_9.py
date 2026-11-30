"""New decision-supplement matrix cell."""

from __future__ import annotations

from tests import test_consumer_chain_e2e_5 as decision
from tests import test_delivery_flow_e2e as base


class NewDecisionSupplementTests(decision.DecisionSupplementChainCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_decision_supplement(self) -> None:
        self.exercise_decision_supplement("new_decision_supplement")
