"""The staged guide gate refuses an unmarked DoD and closes a marked chain."""

from __future__ import annotations

import re
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from unittest.mock import patch

from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tests.artifact_layout import identity
from tools import report_preflight
from tools.lifecycle_paths import physical_path

PROVENANCE = identity("docs/audits/pragmatic-review-report-v166.md#CR-08")
UNMARKED = "- [ ] one unmarked result"
MARKED = (
    "- [ ] reading: `python3 -c \"print('fixture')\"`\n"
    "- [ ] judgment: the delivery chain reaches terminal"
)
MARKER = "#### Reading at guide time\n"
SIBLING = "docs/impl-guides/fixture-e2e-dod-impl-guide-20261024-0001.md"
REFUSAL = "IMPL-1: Definition of Done bullet 1 (one unmarked result)"


def with_dod(guide: str, bullets: str) -> str:
    """Give every fixture card a `#### Definition of Done` block of ``bullets``."""
    if guide.count(MARKER) == 0:
        raise AssertionError("the fixture guide has no card to carry a DoD")
    return guide.replace(MARKER, f"#### Definition of Done\n{bullets}\n\n{MARKER}")


class DodReadingChainCell(base.DeliveryFlowFixture):
    """A consumer package whose committed guide carries marked DoD bullets."""

    @classmethod
    def setUpClass(cls) -> None:
        original: Callable[..., None] = base._fixture_package

        def marked_package(root: Path, artifact_root: str, cards: tuple) -> None:
            original(root, artifact_root, cards)
            guide = root / base.rooted(artifact_root, base.GUIDE)
            guide.write_text(
                with_dod(guide.read_text(encoding="utf-8"), MARKED), encoding="utf-8"
            )

        with patch.object(base, "_fixture_package", marked_package):
            super().setUpClass()

    def stage_sibling_guide(self, bullets: str) -> str:
        """Stage a new guide, never a rewrite of the committed one, carrying ``bullets``."""
        committed = (self.root / self.guide).read_text(encoding="utf-8")
        relative = base.rooted(self.artifact_root, SIBLING)
        sibling = committed.replace(MARKED, bullets).replace(
            "### IMPL-1:", "## Cards\n\n### IMPL-1:", 1
        )
        # A package's own first guide: a replan guide would need its one Source.
        sibling = re.sub(
            r"(\*\*First guide:\*\*) `[^`]+`", rf"\1 `{identity(relative)}`", sibling
        )
        (self.root / relative).write_text(sibling, encoding="utf-8")
        base.git(self.root, "add", "--", relative)
        return relative

    def stage_gate(self, relative: str) -> subprocess.CompletedProcess[str]:
        """The staged-role gate on one staged guide, without committing it."""
        return subprocess.run(
            [
                sys.executable,
                str(base.ROOT / "tools/lifecycle_gate_dispatch.py"),
                "--root",
                str(self.root),
                "--path",
                relative,
                "--execute",
            ],
            cwd=self.root,
            env=base.child_environment(None),
            capture_output=True,
            text=True,
            check=False,
        )

    def unstage(self, relative: str) -> None:
        base.git(self.root, "reset", "--quiet", "--", relative)
        (self.root / relative).unlink()
        self.assertEqual("", base.git(self.root, "status", "--porcelain"))

    def exercise_dod_reading(self, path: str) -> None:
        self.assertEqual(self.guide, str(physical_path(self.root, self.guide)))
        committed = (self.root / self.guide).read_text(encoding="utf-8")
        self.assertIn(MARKED, committed)
        head = base.git(self.root, "rev-parse", "HEAD")

        # Negative control: one unmarked bullet is refused, naming card and bullet.
        relative = self.stage_sibling_guide(UNMARKED)
        refused = self.stage_gate(relative)
        self.assertEqual(1, refused.returncode, refused.stdout + refused.stderr)
        self.assertIn(REFUSAL, refused.stderr)
        self.assertEqual(head, base.git(self.root, "rev-parse", "HEAD"))
        self.unstage(relative)

        # The same guide with its bullets marked draws no DoD refusal: the gate
        # still stops at the fixture guide's missing execution-plan template, a
        # reader after the DoD reader, and the DoD reader itself finds nothing.
        relative = self.stage_sibling_guide(MARKED)
        admitted = self.stage_gate(relative)
        self.assertNotIn("Definition of Done bullet", admitted.stderr + admitted.stdout)
        self.assertEqual(
            [],
            report_preflight.dod_reading_errors(
                (self.root / relative).read_text(encoding="utf-8")
            ),
        )
        self.assertEqual(
            [
                ("IMPL-1", "python3 -c \"print('fixture')\""),
                ("IMPL-2", "python3 -c \"print('fixture')\""),
            ],
            report_preflight.dod_readings(
                (self.root / relative).read_text(encoding="utf-8")
            ),
        )
        self.assertEqual(head, base.git(self.root, "rev-parse", "HEAD"))
        self.unstage(relative)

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
