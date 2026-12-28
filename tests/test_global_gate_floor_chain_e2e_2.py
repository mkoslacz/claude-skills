"""The consumer's global-gate floor shape, new layout, through terminal.

The legacy cell and the chain it drives are `tests.test_global_gate_floor_chain_e2e`.
"""

from __future__ import annotations

from tests import test_delivery_flow_e2e as base
from tests.artifact_layout import identity
from tests.test_global_gate_floor_chain_e2e import GlobalGateFloorChainCell
from tools import global_gate_resumption

CR_02 = identity("docs/audits/pragmatic-review-report-v165.md#CR-02")


class NewGlobalGateFloorChainTests(GlobalGateFloorChainCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_global_gate_floor(self) -> None:
        cell = self.cell("new")
        self.assertEqual(
            ("resume-cycle-complete", CR_02), (cell.steps[-1], cell.provenance[-1])
        )
        self.exercise_floor("new_global_gate_floor_chain")
        # The act the chain resumed under is a no-kept act at the new-layout root.
        act = global_gate_resumption.read(self.root, str(self.act))
        self.assertEqual(
            (global_gate_resumption.KIND, False),
            (act["kind"], bool(act["kept_verdicts"])),
        )


if __name__ == "__main__":
    import unittest

    unittest.main()
