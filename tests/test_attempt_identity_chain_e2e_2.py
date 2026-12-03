"""The new-layout attempt-context identity cell through terminal."""

from __future__ import annotations

from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tests.artifact_layout import identity
from tests.test_attempt_identity_chain_e2e import AttemptIdentityChainCell
from tools import attempt_identity

OP_01 = identity("docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01")


class NewAttemptIdentityChainTests(AttemptIdentityChainCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_attempt_context(self) -> None:
        cell = next(
            cell
            for cell in chain.CHAIN_MATRIX
            if (cell.layout, cell.shape) == ("new", "attempt-context")
        )
        self.assertEqual((OP_01,), cell.provenance)
        first, second = self.exercise_attempt("new_attempt_identity_chain")
        self.assertEqual(
            attempt_identity.attempt_context_digest(first),
            attempt_identity.attempt_context_digest(second),
        )


if __name__ == "__main__":
    import unittest

    unittest.main()
