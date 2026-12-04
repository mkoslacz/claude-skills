"""Drive the new-layout EFF replan and repair through terminal."""

from __future__ import annotations

import argparse

from tests import test_delivery_flow_e2e as base
from tests import test_consumer_chain_e2e as chain
from tests.test_effect_attempt_context_chain_e2e import EffectAttemptContextCell
from tests.artifact_layout import identity
from tools import wave_driver


class NewEffectAttemptContextChainTests(EffectAttemptContextCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_effect_attempt_context(self) -> None:
        provenance = identity("docs/audits/pragmatic-review-report-v165.md#CR-04")
        cell = next(
            cell
            for cell in chain.CHAIN_MATRIX
            if (cell.layout, cell.shape) == ("new", "effect-attempt-context")
        )
        self.assertEqual((provenance,), cell.provenance)
        self.assertEqual(chain.EFFECT_ATTEMPT_CONTEXT_STEPS, cell.steps)
        subcommands = next(
            action.choices
            for action in wave_driver._parser()._actions
            if isinstance(action, argparse._SubParsersAction)
        )
        close_round = subcommands["close-round"]
        self.assertEqual(
            False, "--attempt-context" in close_round._option_string_actions
        )
        self.exercise_effect_attempt_context("new_effect_attempt_context", "new")


if __name__ == "__main__":
    import unittest

    unittest.main()
