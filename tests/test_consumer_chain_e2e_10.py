"""New scoped-outcome matrix cell."""

from __future__ import annotations

from tests import test_consumer_chain_e2e_6 as scoped
from tests import test_delivery_flow_e2e as base


class NewScopedOutcomeTests(scoped.ScopedOutcomeChainCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_scoped_outcome(self) -> None:
        self.exercise_scoped_outcome("new_scoped_outcome")
