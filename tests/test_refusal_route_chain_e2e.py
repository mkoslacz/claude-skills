"""Exercise the refusal route in the legacy-layout chain through terminal."""

from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path
from typing import Any

from tests import test_attempt_identity_chain_e2e as attempt
from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tests.artifact_layout import LayoutFinder, identity
from tools import inner_redispatch

OP_03 = identity("docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03")
OP_05 = identity("docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-05")
PROVENANCE = (OP_03, OP_05)
EXPECTED_CYCLE_REFUSAL = (
    "INNER_REDISPATCH: extra passes must retain consecutive cycle identities: "
    "cycle 3 requested, cycle 1 used; the lawful cycle is cycle 1 for another wave "
    "of this attempt, or cycle 2 for the next attempt of this (guide, feedback) pair; "
    "Next: python3 <resolved-toolkit>/tools/wave_driver.py prepare "
    "<guide> <wave> <base> "
    "--execution-budget <request with cycle 1 or 2>"
)


def new_layout_selected() -> bool:
    return any(isinstance(finder, LayoutFinder) for finder in sys.meta_path)


class RefusalRouteChainCell(attempt.AttemptIdentityChainCell):
    def refuse_other_context(
        self,
        _path: str,
        _verification: str,
        _first_context: Path,
        _other_context: Path,
    ) -> None:
        return None

    def refuse_skipped_cycle(
        self,
        run_id: str,
        *,
        wave: int,
        cards: str | None,
        guide: str | None,
        verification: str,
        attempt_context: Path,
    ) -> int:
        if cards is None:
            raise AssertionError("the refused wave must name its cards")

        first_wave_id = run_id.removesuffix("-wave-2") + "-wave-1"
        first_wave_rows = [
            row
            for row in inner_redispatch._rows(
                (self.root / self.ledger).read_text(encoding="utf-8")
            )
            if row[7] == first_wave_id
        ]
        self.assertEqual(1, len(first_wave_rows))
        self.assertEqual(
            ("repair", "1"), (first_wave_rows[0][4], first_wave_rows[0][3])
        )

        refused = self.dispatch(
            f"{run_id}-cycle-3",
            guide or self.guide,
            {"feedback": verification, "kind": "repair", "cycle": 3},
            "--cards",
            cards,
            "--verification",
            verification,
            "--attempt-context",
            str(attempt_context),
            wave=str(wave),
        )
        self.assertEqual(2, refused.returncode)
        message = self.reason(refused, "wave driver: ")
        self.assertEqual(EXPECTED_CYCLE_REFUSAL, message)
        lawful_cycles = re.search(r"<request with cycle (\d+) or (\d+)>$", message)
        self.assertIsNotNone(lawful_cycles)
        assert lawful_cycles is not None
        self.assertEqual(("1", "2"), lawful_cycles.groups())
        return int(lawful_cycles.group(1))

    def prepare(
        self,
        path: str,
        run_id: str,
        *,
        wave: int = 1,
        cards: str | None = None,
        guide: str | None = None,
        verification: str | None = None,
        measurement_repairs: str | None = None,
        environment: dict[str, str] | None = None,
        attempt_context: Path | None = None,
    ) -> dict[str, Any]:
        lawful_cycle = None
        if wave == 2 and verification is not None:
            if attempt_context is None:
                raise AssertionError("the refused wave must use repair-preflight")
            lawful_cycle = self.refuse_skipped_cycle(
                run_id,
                wave=wave,
                cards=cards,
                guide=guide,
                verification=verification,
                attempt_context=attempt_context,
            )

        prepared = super().prepare(
            path,
            run_id,
            wave=wave,
            cards=cards,
            guide=guide,
            verification=verification,
            measurement_repairs=measurement_repairs,
            environment=environment,
            attempt_context=attempt_context,
        )
        if lawful_cycle is not None:
            budget = json.loads(
                (self.directory / f"{run_id}-execution-budget.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual(lawful_cycle, budget["cycle"])
        return prepared


class LegacyRefusalRouteChainTests(RefusalRouteChainCell):
    artifact_root = base.LEGACY_ROOT

    def test_refusal_route(self) -> None:
        cell = next(
            cell
            for cell in chain.CHAIN_MATRIX
            if (cell.layout, cell.shape) == ("legacy", "refusal-route")
        )
        self.assertEqual(PROVENANCE, cell.provenance)
        self.assertEqual(chain.THROUGH_TERMINAL, cell.steps)
        self.exercise_attempt("legacy_refusal_route_chain")


class NewRefusalRouteChainTests(RefusalRouteChainCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    @classmethod
    def setUpClass(cls) -> None:
        if new_layout_selected():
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
        self.assertEqual(PROVENANCE, cell.provenance)
        self.assertEqual(chain.THROUGH_TERMINAL, cell.steps)
        self.exercise_attempt("new_refusal_route_chain")
