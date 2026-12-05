"""The staged guide gate refuses an unmarked DoD and closes a marked chain."""

from __future__ import annotations

import subprocess
import sys

from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tests.artifact_layout import identity
from tools.lifecycle_paths import physical_path

PROVENANCE = identity("docs/audits/pragmatic-review-report-v166.md#CR-08")
UNMARKED = "- [ ] one unmarked result"
MARKED = (
    "- [ ] reading: `python3 -c \"print('fixture')\"`\n"
    "- [ ] judgment: the delivery chain reaches terminal"
)


class DodReadingChainCell(base.DeliveryFlowFixture):
    def _guide_with_dod(self, bullets: str) -> str:
        guide_path = self.root / self.guide
        guide = guide_path.read_text(encoding="utf-8")
        marker = "#### Reading at guide time\n"
        self.assertIn(marker, guide)
        return guide.replace(
            marker,
            f"#### Definition of Done\n{bullets}\n\n{marker}",
            1,
        )

    def exercise_dod_reading(self, path: str) -> None:
        guide_path = self.root / self.guide
        guide_path.write_text(self._guide_with_dod(UNMARKED), encoding="utf-8")
        physical_guide = str(physical_path(self.root, self.guide))
        self.assertEqual(self.guide, physical_guide)
        base.git(self.root, "add", "--", self.guide)
        head = base.git(self.root, "rev-parse", "HEAD")
        refused = subprocess.run(
            [
                sys.executable,
                str(base.ROOT / "tools/lifecycle_gate_dispatch.py"),
                "--root",
                str(self.root),
                "--path",
                physical_guide,
                "--execute",
            ],
            cwd=self.root,
            env=base.child_environment(None),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(1, refused.returncode, refused.stdout + refused.stderr)
        self.assertIn(
            "IMPL-1: Definition of Done bullet 1 (one unmarked result)",
            refused.stderr,
        )
        self.assertEqual(head, base.git(self.root, "rev-parse", "HEAD"))

        guide_path.write_text(
            guide_path.read_text(encoding="utf-8").replace(UNMARKED, MARKED),
            encoding="utf-8",
        )
        base.git(self.root, "add", "--", self.guide)
        self.dispatcher_commit(self.guide, "docs: mark fixture DoD readings [IMPL-1]")
        _implementation, verification, collections, observed, _resumed = (
            self.first_chain_round(path)
        )
        if observed is None:
            raise AssertionError("first_chain_round must observe the verification")
        launched = self.launch_outcome(
            path,
            verification,
            collections=(
                *collections,
                self.records / f"verify-{path}" / "collect-final.json",
            ),
            include_ledger=False,
        )
        self.assertEqual(
            ("ok", "launch-outcome"), (launched["status"], launched["command"])
        )
        completed = self.finish_closing_outcome(
            path, verification, collections, observed
        )
        self.assertIs(completed.get("cycle_complete"), True)
        records = base._step_records(self.class_step_log) + base._step_records(
            self.test_step_log
        )
        self.assertEqual(
            list(chain.THROUGH_TERMINAL), chain.logged_chain_steps(records)
        )
        self.assertEqual("terminal", self.cell().steps[-1])

    def cell(self) -> chain.ChainCell:
        found = next(
            cell
            for cell in chain.CHAIN_MATRIX
            if (cell.layout, cell.shape)
            == (
                "new" if self.artifact_root == base.LAYOUT_NEW_ROOT else "legacy",
                "dod-reading",
            )
        )
        self.assertEqual((PROVENANCE,), found.provenance)
        return found


class LegacyDodReadingChainTests(DodReadingChainCell):
    artifact_root = base.LEGACY_ROOT

    def test_dod_reading(self) -> None:
        self.exercise_dod_reading("legacy_dod_reading_chain")


if __name__ == "__main__":
    import unittest

    unittest.main()
