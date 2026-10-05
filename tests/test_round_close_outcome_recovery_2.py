"""Fresh independent terminal verdicts over a recovered effect, split off `tests.test_round_close_outcome_recovery`.

`IMPL-9` of the merged-review v8 package: the module's eight tests ran in one
process (1,022 s alone on a quiet host), so one module's wall clock carried every
test. The three terminal tests below, with the `terminal` helper only they use,
move here unchanged under the same class name. The fixture, publishing and replay
helpers stay in `tests.test_round_close_outcome_recovery.OutcomeRecoverySupport`,
a plain mixin imported by name: a TestCase imported by name would be collected,
and run, a second time in this module.
"""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tests import test_terminal_owner as native_tests
from tests.outcome_recovery_fixture import PartialSourceFixture
from tests.test_launch_preconditions import launch_fixture
from tests.test_round_close import git
from tests.test_round_close_outcome_recovery import OutcomeRecoverySupport
from tools import round_close, terminal_owner


class OutcomeRecoveryConsumersTests(OutcomeRecoverySupport, unittest.TestCase):
    def terminal(self, *, goal_passed: bool = True, reused_owner: bool = False):
        fixture = self.fixture
        native = native_tests.TerminalOwnerTests()
        self.addCleanup(native.doCleanups)
        native.root = fixture.root
        native.records = self.directory / "terminal"
        native.records.mkdir()
        native.binary, native.context = launch_fixture(native.records)
        helper = SimpleNamespace(
            ledger=fixture.ledger, commit=lambda: git(fixture.root, "rev-parse", "HEAD")
        )
        native.bind_context(
            helper,
            {},
            guide=fixture.guide,
            verification=fixture.verification,
            reports=(),
            output="docs/impl-guides/first-guide-ledger-20260102-1400.md",
            evidence=fixture.recovered_report,
        )
        metadata = json.loads(native.context.read_text())
        metadata["terminal_owner"].update(
            outcomes=[*fixture.root_outcomes, fixture.recovered_report],
            outcome_accounting=fixture.accounting,
        )
        if reused_owner:
            metadata["terminal_owner"]["orchestrator_owner"] = "thread-fixture"
        native.context.write_text(json.dumps(metadata))
        native.result.update(
            state="success",
            assessment="Synthetic independent terminal reading of the unchanged Goal after a valid fresh outcome recovery.",
        )
        native.result["business_criteria"][0]["passed"] = goal_passed
        dispatch_native = native.codex_fixture()

        def dispatch(step, argv, *, cwd=None):
            if step == "terminal/gate":
                return "fixture publication gate; separately exercised"
            return dispatch_native(step, argv, cwd=cwd)

        output, errors = io.StringIO(), io.StringIO()
        with (
            patch.object(round_close, "run_step", side_effect=dispatch),
            redirect_stdout(output),
            redirect_stderr(errors),
        ):
            status = round_close.main(["terminal", "--context", str(native.context)])
        return status, output.getvalue().splitlines(), errors.getvalue(), native

    def test_terminal_requires_fresh_independent_goal_assessment(self):
        self.publish()
        status, lines, error, native = self.terminal()
        self.assertEqual((status, error), (0, ""))
        results = [
            json.loads(line)
            for line in lines
            if line.startswith("{")
            and json.loads(line).get("schema") == "round-close-terminal-v1"
        ]
        self.assertEqual(len(results), 1)
        result = results[0]
        self.assertEqual(
            (result["state"], result["spent_rounds"], result["round_bound"]),
            ("success", 1, 2),
        )
        projection = native.assert_projected(
            result, gate_state="success", next_action="none"
        )
        self.assertEqual(projection["target_refs_and_counts"]["count"], 17)
        captured = json.loads(native.context.read_text())["protected_dispatch"][
            "source_paths"
        ]
        self.assertIn(self.fixture.recovered_report, captured)
        self.assertNotIn(self.fixture.failed_record, captured)
        self.assertEqual(terminal_owner.collect(native.context), result)
        self.assert_history()

    def test_recovered_effect_does_not_override_a_failed_goal_criterion(self):
        self.publish()
        status, _, error, native = self.terminal(goal_passed=False)
        self.assertEqual(status, 1)
        self.assertEqual(
            error,
            "round close blocked: terminal owner: SUCCESS needs all business criteria and no open targets\n",
        )
        self.assertFalse(native.output.exists())

    def test_recovered_effect_does_not_allow_self_issued_terminal_verdict(self):
        self.publish()
        status, _, error, native = self.terminal(reused_owner=True)
        self.assertEqual(status, 1)
        self.assertEqual(
            error,
            "round close blocked: terminal owner: self-issued or contradictory verdict\n",
        )
        self.assertFalse(native.output.exists())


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
