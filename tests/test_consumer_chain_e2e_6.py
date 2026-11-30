"""The scoped-outcome fixture and legacy matrix cell."""

from __future__ import annotations

import importlib
import sys
import unittest

from tests import test_delivery_flow_e2e as base


class ScopedOutcomeChainCell(base.DeliveryFlowFixture):
    package_cards = base.TWO_CARD_PACKAGE

    def exercise_scoped_outcome(self, path: str) -> None:
        (
            initial_implementation,
            verification,
            initial_collections,
            observed_one,
            resumed_one,
        ) = self.first_chain_round(
            path,
            card_outcomes={"IMPL-1": "verified", "IMPL-2": "partial"},
        )
        assert observed_one is not None
        assert resumed_one is not None
        self.assertEqual("verify dirty", resumed_one["phase"])
        self.assertEqual(
            [base.alias(self.artifact_root, f"{self.guide}#IMPL-2")],
            resumed_one["dirty"],
        )

        first_launch = self.launch_outcome(
            path,
            verification,
            (
                *initial_collections,
                self.records / f"verify-{path}" / "collect-final.json",
            ),
            include_ledger=False,
        )
        self.assertEqual(
            ("ok", "launch-outcome"), (first_launch["status"], first_launch["command"])
        )
        first_finding = f"{base.alias(self.artifact_root, self.source)}#OP-01"
        second_finding = f"{base.alias(self.artifact_root, self.source)}#OP-02"
        scoped_measure_commit = base.git(self.root, "rev-parse", "HEAD")
        scoped = self.publish_outcome(
            path,
            verification,
            finding_refs=(first_finding,),
            mode="scoped",
            measured_commit=scoped_measure_commit,
            scoped_card="IMPL-1",
        )
        observed_two = self.observe_outcomes(
            path,
            (scoped,),
            observed_one["snapshot"],
            iteration=2,
            delivery_round=1,
            targets=(second_finding,),
            cost="0",
        )
        partial_resume = self.resume_outcomes(path, verification, (scoped,))
        self.assertEqual("verify dirty", partial_resume["phase"])
        self.assertEqual(
            [base.alias(self.artifact_root, f"{self.guide}#IMPL-2")],
            partial_resume["dirty"],
        )

        _repair_implementation, repair_verification, repair_collections = (
            self.repair_chain_card(
                path,
                "IMPL-2",
                initial_implementation,
                verification,
            )
        )
        observed_three = self.observe_outcomes(
            path,
            (scoped,),
            observed_two["snapshot"],
            iteration=3,
            delivery_round=2,
        )
        repaired_resume = self.resume_outcomes(path, repair_verification, (scoped,))
        self.assertEqual("verify clean", repaired_resume["phase"])
        self.assertEqual([], repaired_resume["dirty"])

        # The repair round's own collections: its writer is the initial round's too,
        # and admission merges disjoint writer sets only.
        second_launch = self.launch_outcome(
            path,
            repair_verification,
            (
                *repair_collections,
                self.records / f"verify-{path}-repair" / "collect-final.json",
            ),
            include_ledger=False,
            suffix="-closing",
        )
        self.assertEqual(
            ("ok", "launch-outcome"),
            (second_launch["status"], second_launch["command"]),
        )
        closing = self.publish_outcome(
            path,
            repair_verification,
            finding_refs=(second_finding,),
            scoped_outcome=scoped,
            scoped_card="IMPL-1",
            scoped_measured_commit=scoped_measure_commit,
            stamp="1300",
        )
        observed_four = self.observe_outcomes(
            path,
            (scoped, closing),
            observed_three["snapshot"],
            iteration=4,
            delivery_round=2,
            cost="0",
        )
        final_resume = self.resume_outcomes(
            path, repair_verification, (scoped, closing)
        )
        self.assertIs(final_resume.get("cycle_complete"), True)
        self.assertEqual([scoped, closing], final_resume["replayed_outcomes"])
        self.assertTrue(observed_four["snapshot"])
        self.terminal_cell(
            path,
            repair_verification,
            (scoped, closing),
            (
                *repair_collections,
                self.records / f"verify-{path}-repair" / "collect-final.json",
            ),
            accounting=final_resume.get("outcome_accounting"),
        )


class LegacyScopedOutcomeTests(ScopedOutcomeChainCell):
    def test_scoped_outcome(self) -> None:
        self.exercise_scoped_outcome("legacy_scoped_outcome")


def load_tests(
    loader: unittest.TestLoader,
    standard_tests: unittest.TestSuite,
    pattern: str | None,
) -> unittest.TestSuite:
    """Run only the tests this module defines."""

    native = unittest.TestSuite()
    pending = [standard_tests]
    while pending:
        item = pending.pop(0)
        if isinstance(item, unittest.TestSuite):
            pending[:0] = list(item)
        elif type(item).__module__ == __name__:
            native.addTest(item)
    return native


# Re-export by attribute. If the new shard is the entry point, it is still
# importing here and this public attribute reads as None.
_shard = sys.modules.get("tests.test_consumer_chain_e2e_10")
if _shard is None:
    _shard = importlib.import_module("tests.test_consumer_chain_e2e_10")
NewScopedOutcomeTests = getattr(_shard, "NewScopedOutcomeTests", None)
