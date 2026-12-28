"""The staged-guide DoD chain in the new artifact layout."""

from __future__ import annotations

from tests import test_delivery_flow_e2e as base
from tests.artifact_layout import identity
from tests.test_dod_reading_chain_e2e import DodReadingChainCell
from tools.lifecycle_paths import physical_path

PROVENANCE = identity("docs/audits/pragmatic-review-report-v166.md#CR-08")


class NewDodReadingChainTests(DodReadingChainCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_dod_reading(self) -> None:
        cell = self.cell()
        self.assertEqual(
            (PROVENANCE, "resume-cycle-complete"), (cell.provenance[0], cell.steps[-1])
        )
        self.assertEqual(self.guide, str(physical_path(self.root, self.guide)))
        self.exercise_dod_reading("new_dod_reading_chain")


if __name__ == "__main__":
    import unittest

    unittest.main()
