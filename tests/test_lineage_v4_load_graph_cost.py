"""Regression guards for replaying a growing lineage ledger."""

from __future__ import annotations

import unittest
from unittest.mock import patch

import lineage.model as model
from lineage import load_graph

from tests.lineage_test_support import LedgerHarness


class LoadGraphProjectionCostTests(unittest.TestCase):
    def test_linear_replay_does_not_clone_once_per_event(self) -> None:
        """A sole child can consume its parent projection without a branch copy."""

        h = LedgerHarness()
        self.addCleanup(h.close)
        h.open_case("case-linear-one")
        h.open_case("case-linear-two")
        h.open_case("case-linear-three")

        with patch(
            "lineage.model._clone_projection", wraps=model._clone_projection
        ) as clone:
            graph = load_graph(h.root)

        self.assertGreater(len(graph.events), 1)
        self.assertEqual(set(graph.events), set(graph.event_ref_snapshots))
        self.assertLess(clone.call_count, len(graph.events))
        self.assertEqual(0, clone.call_count)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
