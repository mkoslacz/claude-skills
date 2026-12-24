"""Public protected terminal reconstruction of a committed ordinary EFF branch."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tests import test_terminal_owner as native_tests
from tests.artifact_layout import identity
from tests.test_launch_preconditions import launch_fixture
from tests.test_round_close_effect_branch import EffectBranchFixture
from tools import round_close, terminal_owner
from tools.refusal_route import next_step


class OneFindingUnmeasuredFixture(EffectBranchFixture):
    """The fifth root's outcome leaves its last finding out."""

    def outcome_text(self, source, path, closing, refs, **options) -> str:
        if path == self.root_outcomes[4]:
            refs = refs[:-1]
        return super().outcome_text(source, path, closing, refs, **options)


class TerminalEffectBranchTests(unittest.TestCase):
    def setUp(self) -> None:
        repository = tempfile.TemporaryDirectory()
        records = tempfile.TemporaryDirectory()
        self.addCleanup(repository.cleanup)
        self.addCleanup(records.cleanup)
        self.fixture = EffectBranchFixture(Path(repository.name))
        self.native = native_tests.TerminalOwnerTests()
        self.addCleanup(self.native.doCleanups)
        self.native.root = self.fixture.root
        self.native.records = Path(records.name)
        self.native.binary, self.native.context = launch_fixture(self.native.records)
        self.context = self.native.context
        self.reconstructions: list[dict] = []

    def bind(self, *, outcomes=None, original_guide=False) -> None:
        fixture = self.fixture
        # The shared native helper commits the context's evidence admission.
        fixture.write("fixture-terminal.txt", "Account-free EFF terminal fixture.\n")
        self.native.bind_context(
            fixture,
            {},
            guide=fixture.guide if original_guide else fixture.effect_guide,
            verification=(
                fixture.verification if original_guide else fixture.effect_verification
            ),
            reports=(),
            output="docs/impl-guides/first-guide-ledger-20260101-2300.md",
            evidence=fixture.effect_outcome,
        )
        metadata = json.loads(self.context.read_text())
        metadata["terminal_owner"].update(
            outcomes=list(fixture.all_outcomes if outcomes is None else outcomes),
            outcome_accounting=fixture.accounting,
        )
        self.context.write_text(json.dumps(metadata))
        self.native.result.update(
            state="success",
            assessment=(
                "Fictional fixture only: all seven original sources and the fresh "
                "effect outcome were independently measured; both attempts are spent."
            ),
        )
        self.native.result["business_criteria"][0]["passed"] = True

    def public(self) -> tuple[int, list[str], str]:
        native_dispatch = self.native.codex_fixture()
        resume = round_close.resume_machine

        def reconstruct(**arguments):
            machine, summary = resume(**arguments)
            self.reconstructions.append(
                {
                    "phase": machine.phase.value,
                    "spent_rounds": summary["spent_rounds"],
                    "round_bound": summary["round_bound"],
                    "open_refs": sorted(machine.pointers.target_open_refs),
                }
            )
            return machine, summary

        def dispatch(step, argv, *, cwd=None):
            if step == "terminal/gate":
                return "fixture classification gate; separately tested"
            return native_dispatch(step, argv, cwd=cwd)

        output, errors = io.StringIO(), io.StringIO()
        with (
            patch.object(round_close, "resume_machine", side_effect=reconstruct),
            patch.object(round_close, "run_step", side_effect=dispatch),
            redirect_stdout(output),
            redirect_stderr(errors),
        ):
            status = round_close.main(["terminal", "--context", str(self.context)])
        return status, output.getvalue().splitlines(), errors.getvalue()

    def assert_refused(self, expected: str, *, owner_launched: bool = False) -> None:
        status, lines, error = self.public()
        self.assertEqual(status, 1)
        if not owner_launched:
            self.assertEqual(lines, [])
        self.assertEqual((self.native.records / "calls.json").exists(), owner_launched)
        self.assertFalse(
            any(
                line.startswith("review-cycle-terminal-goal-handoff/") for line in lines
            )
        )
        self.assertEqual(error, f"round close blocked: {expected}\n")
        self.assertFalse(self.native.output.exists())

    def assert_terminal_stop_with_replayed_outcomes(self, reason: str) -> None:
        self.native.result.update(
            state="blocked",
            assessment=f"Fixture only: replay derived {reason}; no product success.",
            business_criteria=[
                {
                    "id": "BC-1",
                    "passed": False,
                    "evidence": self.fixture.effect_outcome,
                }
            ],
        )
        status, lines, error = self.public()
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
            ("blocked", reason, False),
            (result["state"], result["stop_reason"], result["product_success"]),
        )
        metadata = json.loads(self.context.read_text())
        _machine, summary = terminal_owner._subject(metadata)
        self.assertEqual(
            summary["replayed_outcomes"], metadata["terminal_owner"]["outcomes"]
        )
        self.assertEqual(summary["replayed_outcomes"], self.fixture.all_outcomes)
        self.assertEqual(
            metadata["protected_dispatch"]["envelope"]["outcome_accounting"],
            summary["outcome_accounting"],
        )
        self.assertLessEqual(
            set(summary["replayed_outcomes"]),
            set(metadata["protected_dispatch"]["source_paths"]),
        )

    def stalled_branch(self) -> None:
        """A dirty effect branch whose two newest rows leave its target open."""
        fixture = self.fixture
        fixture.add_effect_guide()
        fixture.add_effect_attempt()
        fixture.add_effect_verification(clean=False)
        held = {fixture.effect}
        fixture.record_observation(5, 2, held, set(), held, guide=fixture.effect_guide)
        fixture.commit("a second quiet observation")
        self.bind()

    def resumed_branch(self):
        fixture = self.fixture
        return round_close.resume_machine(
            root=fixture.root,
            guide=fixture.effect_guide,
            verification=fixture.effect_verification,
            ledger=fixture.ledger,
            outcomes=fixture.all_outcomes,
            outcome_accounting=fixture.accounting,
        )

    def test_public_terminal_replays_effect_branch_before_independent_success(self):
        fixture = self.fixture
        fixture.complete_effect_branch()
        self.bind()
        originals = {
            path: path.read_bytes()
            for path in [fixture.ledger, *fixture.root.glob("docs/**/*.md")]
        }
        status, lines, error = self.public()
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
            (
                result["state"],
                result["product_success"],
                result["spent_rounds"],
                result["round_bound"],
            ),
            ("success", True, 2, 2),
        )
        self.assertEqual(result["goal_handoff"], lines[-1])
        self.assertEqual(result["owner"], "thread-fixture")
        # Reconstruction stops at the real completed outcome. Only the terminal
        # owner may assess it and mint success; resume never pre-issues a verdict.
        self.assertGreater(len(self.reconstructions), 0)
        self.assertEqual(
            self.reconstructions,
            [
                {
                    "phase": "outcome",
                    "spent_rounds": 2,
                    "round_bound": 2,
                    "open_refs": [],
                }
                for _ in self.reconstructions
            ],
        )
        metadata = json.loads(self.context.read_text())
        captured = set(metadata["protected_dispatch"]["source_paths"])
        self.assertLessEqual(
            {
                *fixture.sources,
                *fixture.root_outcomes,
                fixture.guide,
                fixture.goal,
                fixture.verification,
                fixture.effect_guide,
                fixture.effect_impl,
                fixture.effect_verification,
                fixture.effect_outcome,
            },
            captured,
        )
        retained = metadata["protected_dispatch"]["envelope"]["outcome_accounting"]
        self.assertEqual(retained["schema"], fixture.accounting["schema"])
        self.assertEqual(len(retained["rows"]), len(fixture.accounting["rows"]))
        for actual, expected in zip(
            retained["rows"], fixture.accounting["rows"], strict=True
        ):
            self.assertEqual(
                {key: value for key, value in actual.items() if key != "provenance"},
                {key: value for key, value in expected.items() if key != "provenance"},
            )
            self.assertCountEqual(actual["provenance"], expected["provenance"])
        projection = self.native.assert_projected(
            result, gate_state="success", next_action="none"
        )
        self.assertEqual(
            projection["target_refs_and_counts"],
            {
                "count": len(fixture.refs) + 1,
                "open": 0,
                "closed": len(fixture.refs) + 1,
                "refs": sorted((*fixture.refs, fixture.effect)),
                "open_refs": [],
            },
        )
        self.assertEqual(terminal_owner.collect(self.context), result)
        for path, original in originals.items():
            self.assertEqual(path.read_bytes(), original, path)
        metadata["protected_dispatch"]["source_paths"].remove(fixture.root_outcomes[6])
        self.context.write_text(json.dumps(metadata))
        output, errors = io.StringIO(), io.StringIO()
        with redirect_stdout(output), redirect_stderr(errors):
            status = round_close.main(
                ["terminal", "--context", str(self.context), "--collect"]
            )
        self.assertEqual((status, output.getvalue()), (1, ""))
        self.assertEqual(
            errors.getvalue(),
            "round close blocked: terminal owner: protected source inventory differs from replay\n",
        )

    def test_pending_effect_cannot_become_success(self):
        self.bind(original_guide=True)
        self.assert_refused(
            "success requires completed outcomes after a cumulative clean chain"
        )

    def test_clean_effect_verification_still_needs_its_fresh_outcome(self):
        self.fixture.add_effect_guide()
        self.fixture.add_effect_attempt()
        self.fixture.add_effect_verification()
        self.bind()
        self.assert_refused(
            "success requires completed outcomes after a cumulative clean chain"
        )

    def test_missing_seventh_original_outcome_cannot_become_success(self):
        self.fixture.complete_effect_branch()
        self.bind(
            outcomes=[
                outcome
                for outcome in self.fixture.all_outcomes
                if outcome != self.fixture.root_outcomes[6]
            ]
        )
        # The unnamed root stays queued, so the effect guide cannot replay.
        self.assert_refused(
            f"resume: effect replan {self.fixture.effect_guide}: effect guide "
            f"requires the next queued branch; {next_step()}"
        )

    def test_a_finding_no_outcome_measures_cannot_become_success(self):
        repository = tempfile.TemporaryDirectory()
        self.addCleanup(repository.cleanup)
        fixture = OneFindingUnmeasuredFixture(Path(repository.name))
        self.fixture, self.native.root = fixture, fixture.root
        fixture.complete_effect_branch()
        self.bind()
        source = identity(fixture.sources[4])
        self.assert_refused(
            f"resume/outcome: {identity(fixture.ref(4, 5))}: no closing outcome of "
            f"{source} measures it; give it an `achieved` row, or name it in an EFF "
            f"of one; {next_step(round_close.NEXT_RESUME_OUTCOME)}"
        )

    def test_dirty_effect_verification_cannot_become_success(self):
        self.stalled_branch()
        machine, summary = self.resumed_branch()
        self.assertEqual((summary["spent_rounds"], summary["round_bound"]), (2, 2))
        self.assertEqual(summary["dirty"], [self.fixture.effect_guide + "#IMPL-8"])
        self.assertEqual(machine.pointers.target_open_refs, {self.fixture.effect})
        self.assertEqual(machine.phase.value, "blocked")
        self.assertEqual(machine.terminal_reason.value, "stall")
        self.assert_terminal_stop_with_replayed_outcomes("stall")

    def test_unavailable_effect_outcome_cannot_become_success(self):
        self.fixture.add_effect_guide()
        self.fixture.add_effect_attempt()
        self.fixture.add_effect_verification()
        self.fixture.add_effect_outcome(classification="not read")
        self.bind()
        machine, summary = self.resumed_branch()
        self.assertEqual((summary["spent_rounds"], summary["round_bound"]), (2, 2))
        self.assertEqual(summary["dirty"], [])
        self.assertEqual(machine.phase.value, "effect plan")
        self.assertEqual(
            machine.pointers.target_open_refs,
            {self.fixture.effect_outcome + "#EFF-01"},
        )
        self.assert_terminal_stop_with_replayed_outcomes("round bound")

    def test_operator_gate_on_a_derived_stall_is_still_refused(self):
        self.stalled_branch()
        metadata = json.loads(self.context.read_text())
        metadata["terminal_owner"]["operator_gate"] = {
            "schema": "consumed-measurement-authorization-v1"
        }
        self.context.write_text(json.dumps(metadata))
        self.assert_refused(
            "terminal owner: a stall stop cannot consume operator gate evidence"
        )

    def test_complete_effect_branch_still_requires_the_goal_criterion(self):
        self.fixture.complete_effect_branch()
        self.bind()
        self.native.result["business_criteria"][0]["passed"] = False
        self.assert_refused(
            "terminal owner: SUCCESS needs all business criteria and no open targets",
            owner_launched=True,
        )

    def test_complete_effect_branch_still_requires_an_independent_verdict_owner(self):
        self.fixture.complete_effect_branch()
        self.bind()
        metadata = json.loads(self.context.read_text())
        metadata["terminal_owner"]["orchestrator_owner"] = "thread-fixture"
        self.context.write_text(json.dumps(metadata))
        self.assert_refused(
            "terminal owner: self-issued or contradictory verdict", owner_launched=True
        )


if __name__ == "__main__":
    unittest.main()
