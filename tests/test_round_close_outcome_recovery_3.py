"""Partial-source recovery replay, split from the terminal recovery shard.

The combined shard completed its three terminal tests but exceeded the unchanged
1,800-second module bound before this independent class finished. Keep this
class unchanged in its own process, following CLAUDE.md's TestCase split rule.
"""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from tests.outcome_recovery_fixture import PartialSourceFixture
from tools import round_close


class PartialSourceRecoveryTests(unittest.TestCase):
    """Roots 2, 3 and 7 are only partially selected by the Goal's First guide.

    The recovery producer must derive eligibility from the selected subset, not
    every source finding, for the real public `prepare`/`collect`/`resume`
    pipeline to reach an empty effect queue here.
    """

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        root = self.directory / "repository"
        root.mkdir()
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.fixture = PartialSourceFixture(root, self.directory / "records")
        self.accounting = self.directory / "accounting.json"
        self.accounting.write_text(json.dumps(self.fixture.accounting))

    def resume(self):
        fixture = self.fixture
        argv = [
            "resume",
            "--root",
            str(fixture.root),
            "--guide",
            fixture.guide,
            "--verification",
            fixture.verification,
            "--ledger",
            str(fixture.ledger),
            "--outcome-accounting",
            str(self.accounting),
        ]
        for path in [*fixture.root_outcomes, fixture.recovered_report]:
            argv.extend(("--outcome", path))
        output, errors = io.StringIO(), io.StringIO()
        with redirect_stdout(output), redirect_stderr(errors):
            status = round_close.main(argv)
        return status, output.getvalue(), errors.getvalue()

    def test_partially_selected_roots_prepare_publish_and_replay_clean(self) -> None:
        fixture = self.fixture
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            result = fixture.publish_recovery()
        self.assertEqual(result["achieved_refs"], [fixture.effect])
        status, output, error = self.resume()
        self.assertEqual((status, error), (0, ""))
        summary = json.loads(output)
        self.assertEqual(summary["effect_pending"], [])
        self.assertEqual(
            summary["replayed_outcomes"],
            [*fixture.root_outcomes, fixture.recovered_report],
        )


if __name__ == "__main__":
    unittest.main()
