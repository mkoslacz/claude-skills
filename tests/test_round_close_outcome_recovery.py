"""One committed missing-reading recovery across the real public consumers."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from tests.outcome_recovery_fixture import RecoveryFixture
from tools import report_preflight, round_close
from tools.refusal_route import next_step


class OutcomeRecoverySupport:
    """Shared fixture, publishing and replay helpers for every
    `OutcomeRecoveryConsumersTests` shard.

    Extracted so the second shard (`tests.test_round_close_outcome_recovery_2`)
    never subclasses `OutcomeRecoveryConsumersTests` itself, which would inherit
    its whole suite and run it again under a second module.
    """

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        root = self.directory / "repository"
        root.mkdir()
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.fixture = RecoveryFixture(root, self.directory / "records")
        fixture = self.fixture
        self.originals = {
            path: path.read_bytes()
            for path in (
                fixture.ledger,
                *(root / name for name in fixture.root_outcomes),
                *fixture.historical_snapshots,
            )
        }
        self.accounting = self.directory / "accounting.json"
        self.accounting.write_text(json.dumps(fixture.accounting))

    def publish(self, **options) -> dict:
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return self.fixture.publish_recovery(**options)

    def resume(self, *, include_recovery: bool = True, accounting: Path | None = None):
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
            str(accounting or self.accounting),
        ]
        for path in [
            *fixture.root_outcomes,
            *([fixture.recovered_report] if include_recovery else []),
        ]:
            argv.extend(("--outcome", path))
        output, errors = io.StringIO(), io.StringIO()
        with redirect_stdout(output), redirect_stderr(errors):
            status = round_close.main(argv)
        return status, output.getvalue(), errors.getvalue()

    def assert_history(self) -> None:
        for path, data in self.originals.items():
            self.assertEqual(path.read_bytes(), data, path)


class OutcomeRecoveryConsumersTests(OutcomeRecoverySupport, unittest.TestCase):
    def test_achieved_closes_original_ref_at_one_of_two_without_terminal_verdict(self):
        fixture = self.fixture
        self.publish()
        status, output, error = self.resume()
        self.assertEqual((status, error), (0, ""))
        summary = json.loads(output)
        self.assertEqual(
            (
                summary["phase"],
                summary["spent_rounds"],
                summary["round_bound"],
                summary["raw_ledger_iteration"],
                summary["ledger_iteration"],
            ),
            ("outcome", 1, 2, 4, 3),
        )
        self.assertEqual(summary["effect_pending"], [])
        self.assertEqual(
            summary["replayed_outcomes"],
            [*fixture.root_outcomes, fixture.recovered_report],
        )
        self.assertEqual(
            summary["outcome_accounting"]["rows"][0]["current_cycle_cost"], 1
        )
        self.assertEqual(
            summary["outcome_recoveries"][0]["measurement_cost_seconds"], 0.25
        )
        self.assertIn(
            fixture.failed_record,
            summary["outcome_recoveries"][0]["evidence_paths"],
        )
        self.assertNotIn(fixture.failed_record, summary["outcome_evidence_paths"])
        self.assertIn(fixture.recovered_report, summary["outcome_evidence_paths"])
        guard = report_preflight._guard()
        analysis = guard.analyze(fixture.root)
        self.assertEqual(analysis.errors, [])
        self.assertEqual(guard.open_findings(analysis), [])
        recovered = [
            row for row in guard.closed_findings(analysis) if row[1] == fixture.effect
        ]
        self.assertEqual(
            recovered, [("2026-01-02", fixture.effect, fixture.recovered_report)]
        )
        self.assert_history()

    def test_off_target_keeps_same_effect_and_cannot_be_omitted(self):
        fixture = self.fixture
        self.publish(classification="off-target", positive=False)
        status, output, error = self.resume()
        self.assertEqual((status, error), (0, ""))
        summary = json.loads(output)
        self.assertEqual(
            (summary["phase"], summary["spent_rounds"]), ("effect plan", 1)
        )
        self.assertEqual(summary["effect_pending"][0]["refs"], [fixture.effect])
        self.assertEqual(summary["outcome_recoveries"][0]["achieved_refs"], [])
        status, output, error = self.resume(include_recovery=False)
        self.assertEqual((status, output), (1, ""))
        self.assertEqual(
            error,
            "round close blocked: resume/outcome: committed recovery omitted from explicit replay: "
            + fixture.recovered_report
            + "; "
            + next_step(round_close.NEXT_RESUME_OUTCOME)
            + "\n",
        )
        self.assert_history()

    def test_invalid_measurement_remains_unavailable_at_original_cost(self):
        fixture = self.fixture
        self.publish(classification="unavailable", valid=False)
        status, output, error = self.resume()
        self.assertEqual((status, error), (0, ""))
        summary = json.loads(output)
        self.assertEqual(
            (summary["phase"], summary["spent_rounds"], summary["round_bound"]),
            ("effect plan", 1, 2),
        )
        self.assertEqual(summary["effect_pending"][0]["refs"], [fixture.effect])
        self.assertEqual(summary["outcome_recoveries"][0]["achieved_refs"], [])
        self.assert_history()

    def test_forged_original_emission_cost_still_refuses_after_recovery(self):
        self.publish()
        forged = json.loads(self.accounting.read_text())
        forged["rows"][0]["current_cycle_cost"] = 0
        self.accounting.write_text(json.dumps(forged))
        status, output, error = self.resume()
        self.assertEqual((status, output), (1, ""))
        self.assertEqual(
            error,
            "round close blocked: resume/outcome: invalid subject/cycle/cost accounting; "
            + next_step(round_close.NEXT_RESUME_OUTCOME)
            + "\n",
        )

    def test_later_genuine_observation_retains_stall_instead_of_erasing_history(self):
        fixture = self.fixture
        self.publish()
        fixture.record_observation(5, 1, set(), set(), set())
        fixture.commit("record a genuine later unchanged observation")
        status, output, error = self.resume()
        self.assertEqual((status, error), (0, ""))
        summary = json.loads(output)
        self.assertEqual(
            (
                summary["phase"],
                summary["stop_reason"],
                summary["spent_rounds"],
                summary["raw_ledger_iteration"],
                summary["ledger_iteration"],
            ),
            ("blocked", "stall", 1, 5, 4),
        )
        self.assertEqual(
            summary["outcome_recoveries"][0]["achieved_refs"], [fixture.effect]
        )
        self.assertEqual(tuple(fixture.rows[:5]), fixture.historical_rows)
        for path, data in fixture.historical_snapshots.items():
            self.assertEqual(path.read_bytes(), data, path)


if __name__ == "__main__":
    unittest.main()
