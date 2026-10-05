"""The public terminal over a target-IV replan history, split off `tests.test_terminal_owner`.

`IMPL-9` of the merged-review v8 package: `tests.test_terminal_owner` ran 53
tests in one process, so one module's wall clock carried every class. The two
replan classes below are independent of the rest and move here unchanged; their
shared helpers stay on `tests.test_terminal_owner.TerminalOwnerTests`, reached
through the module (`base`), never by importing the class itself — a TestCase
imported by name would be collected, and run, a second time in this module.
"""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tests import test_round_close as round_tests
from tests import test_terminal_owner as base
from tests.test_launch_preconditions import launch_fixture
from tests.test_round_close import git
from tests.test_terminal_owner import BOUND_NEXT
from tools import round_close, terminal_owner as subject


class TerminalOwnerReplanTests(unittest.TestCase):
    """The public terminal over the Asystent 17 → 18 shape: a target-IV replan history."""

    admission_record = base.TerminalOwnerTests.admission_record
    bind_context = base.TerminalOwnerTests.bind_context
    dispatch = base.TerminalOwnerTests.dispatch
    codex_fixture = base.TerminalOwnerTests.codex_fixture
    claude_fixture = base.TerminalOwnerTests.claude_fixture
    fixture_gate = base.TerminalOwnerTests.fixture_gate
    assert_projected = base.TerminalOwnerTests.assert_projected

    def setUp(self) -> None:
        helper = round_tests.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.fixture, self.root = helper, helper.root
        self.paths = round_tests.build_replan_history(helper)
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.records = Path(scratch.name)
        self.binary, self.context = launch_fixture(self.records)
        self.base = git(self.root, "rev-parse", "HEAD")
        self.bind_context(
            helper,
            self.admission_record(),
            guide=self.paths["g1"],
            verification=self.paths["v6"],
            reports=(self.paths["v4"], self.paths["v5"], self.paths["v6"]),
            output="docs/impl-guides/first-guide-ledger-20260101-1700.md",
            evidence=self.paths["v6"] + "#IMPL-4 partial",
        )

    def resumed(self) -> dict:
        return round_close.resume(
            root=self.root,
            guide=self.paths["g1"],
            verification=self.paths["v6"],
            ledger=self.fixture.ledger,
        )

    def assert_bound_terminal(self, result: dict) -> None:
        self.assertFalse(result["product_success"])
        self.assertEqual((6, 6), (result["spent_rounds"], result["round_bound"]))
        self.assertEqual(
            ["review-cycle-terminal-goal-handoff/v1", "blocked"],
            result["goal_handoff"].split(":")[:2],
        )
        self.assertTrue(self.output.exists())
        self.assertEqual("", git(self.root, "status", "--porcelain"))
        calls = json.loads((self.records / "calls.json").read_text())
        self.assertEqual(1, len(calls), "one independent owner launch, never two")
        self.assert_projected(
            result, gate_state="blocked (round bound)", next_action=BOUND_NEXT
        )
        sources = json.loads(self.context.read_text())["protected_dispatch"][
            "source_paths"
        ]
        for path in (self.paths["g0"], self.paths["g1"], self.paths["v5"]):
            self.assertIn(path, sources)
        after = self.resumed()
        self.assertEqual(
            (6, 6, None, False, [self.paths["g1"] + "#IMPL-4"]),
            (
                after["spent_rounds"],
                after["round_bound"],
                after["next_attempt"],
                after["launch_admitted"],
                after["dirty"],
            ),
        )

    def test_public_codex_terminal_attests_bound_and_hands_off_after_a_replan(self):
        head = git(self.root, "rev-parse", "HEAD")
        result, _ = self.dispatch()
        self.assert_bound_terminal(result)
        committed = git(self.root, "rev-parse", "HEAD")
        self.assertNotEqual(head, committed)
        # A repeated collect re-derives the same verdict: no second commit, launch or cost.
        self.assertEqual(result, subject.collect(self.context))
        output = io.StringIO()
        with redirect_stdout(output):
            status = round_close.main(
                ["terminal", "--collect", "--context", str(self.context)]
            )
        lines = output.getvalue().splitlines()
        self.assertEqual(0, status)
        self.assertEqual(result, json.loads(lines[0]))
        self.assertEqual([result["goal_handoff"]], lines[1:])
        self.assertEqual(committed, git(self.root, "rev-parse", "HEAD"))
        self.assertEqual(1, len(json.loads((self.records / "calls.json").read_text())))

    def test_real_staged_role_gate_accepts_the_replan_terminal_ledger(self):
        with patch.object(round_close, "run_step", side_effect=self.codex_fixture()):
            result = subject.launch(self.context, timeout=30)
        self.assert_bound_terminal(result)
        self.assertEqual(result, subject.collect(self.context))

    def test_public_claude_cli_terminal_attests_bound_after_a_replan(self):
        self.claude_fixture()
        self.real_step = round_close.run_step
        output = io.StringIO()
        with (
            patch.object(round_close, "run_step", side_effect=self.fixture_gate),
            redirect_stdout(output),
        ):
            status = round_close.main(["terminal", "--context", str(self.context)])
        self.assertEqual(0, status)
        lines = output.getvalue().splitlines()
        result = json.loads(lines[0])
        self.assertEqual(result["goal_handoff"], lines[1])
        self.assert_bound_terminal(result)
        self.assertEqual(result, subject.collect(self.context))


class TerminalOwnerHeadCorrectionTests(unittest.TestCase):
    """F-01 on the public terminal: a replan's first-pass report corrected in place.

    Round 6's report named its replan source (`v5`) as its previous head, as
    Asystent's `0608` did; a same-attempt successor corrects only that head. The
    terminal attests the same BOUND as the never-wrong history, with no round
    added, and lists the successor as the attempt's report.
    """

    admission_record = base.TerminalOwnerTests.admission_record
    bind_context = base.TerminalOwnerTests.bind_context
    dispatch = base.TerminalOwnerTests.dispatch
    codex_fixture = base.TerminalOwnerTests.codex_fixture
    claude_fixture = base.TerminalOwnerTests.claude_fixture
    fixture_gate = base.TerminalOwnerTests.fixture_gate
    assert_projected = base.TerminalOwnerTests.assert_projected
    resumed = TerminalOwnerReplanTests.resumed
    assert_bound_terminal = TerminalOwnerReplanTests.assert_bound_terminal

    def setUp(self) -> None:
        helper = round_tests.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.fixture, self.root = helper, helper.root
        self.paths = round_tests.build_replan_history(helper, first_pass_head="v5")
        self.successor = self.paths["i6"].replace("-1500.md", "-1510.md")
        round_close.correct_head(
            root=self.root,
            report=self.paths["i6"],
            output=self.root / self.successor,
        )
        helper.commit()
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.records = Path(scratch.name)
        self.binary, self.context = launch_fixture(self.records)
        self.base = git(self.root, "rev-parse", "HEAD")
        self.bind_context(
            helper,
            self.admission_record(),
            guide=self.paths["g1"],
            verification=self.paths["v6"],
            reports=(self.paths["v4"], self.paths["v5"], self.paths["v6"]),
            output="docs/impl-guides/first-guide-ledger-20260101-1700.md",
            evidence=self.paths["v6"] + "#IMPL-4 partial",
        )

    def test_public_terminal_attests_bound_over_the_corrected_report(self) -> None:
        result, _ = self.dispatch()
        self.assert_bound_terminal(result)
        section = self.output.read_text().partition("## Report inventory")[2]
        reports = {
            line.split("`")[1]
            for line in section.partition("\n## ")[0].splitlines()
            if line.startswith("| `")
        }
        self.assertEqual(
            (self.successor in reports, self.paths["i6"] in reports), (True, False)
        )


if __name__ == "__main__":
    unittest.main()
