"""Exercise the new-layout `--with-run` chain through its terminal outcome."""

from __future__ import annotations

import argparse

from tests import test_delivery_flow_e2e as base
from tests.test_with_run_chain_e2e import PROVENANCE, WithRunChainCell
from tests.artifact_layout import identity
from tools import wave_driver


class NewWithRunChainTests(WithRunChainCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_with_run(self) -> None:
        findings = tuple(
            identity(f"docs/audits/pragmatic-review-report-v165.md#{finding}")
            for finding in ("CR-03", "CR-05", "CR-06")
        ) + tuple(
            identity(f"docs/audits/pragmatic-review-report-v164.md#{finding}")
            for finding in ("CR-05", "CR-06")
        )
        self.assertEqual(findings, PROVENANCE)
        subcommands = next(
            action.choices
            for action in wave_driver._parser()._actions
            if isinstance(action, argparse._SubParsersAction)
        )
        close_round = subcommands["close-round"]
        self.assertEqual(True, "--with-run" in close_round._option_string_actions)
        self.exercise_with_run("new_with_run_chain")


if __name__ == "__main__":
    import unittest

    unittest.main()
