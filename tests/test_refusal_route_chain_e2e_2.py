"""The new-layout refusal-route chain of `tests.test_refusal_route_chain_e2e`, split off by TestCase.

`docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-03`: the
retained module's `RefusalRouteChainCell` is reached by attribute, never imported by name.
"""

from __future__ import annotations

import unittest

from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tests import test_refusal_route_chain_e2e as refusal


class NewRefusalRouteChainTests(refusal.RefusalRouteChainCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    @classmethod
    def setUpClass(cls) -> None:
        if refusal.new_layout_selected():
            # The import hook already moves every legacy spelling under the new
            # root, so a second, explicit new root would be moved twice.
            raise unittest.SkipTest("the new cell names its root; the hook moves none")
        super().setUpClass()

    def test_refusal_route(self) -> None:
        cell = next(
            cell
            for cell in chain.CHAIN_MATRIX
            if (cell.layout, cell.shape) == ("new", "refusal-route")
        )
        self.assertEqual(refusal.PROVENANCE, cell.provenance)
        self.assertEqual(chain.THROUGH_COMPLETION, cell.steps)
        self.exercise_attempt("new_refusal_route_chain")


if __name__ == "__main__":
    unittest.main()
