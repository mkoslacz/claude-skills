"""Public observation admission retains authoritative cycle target lineage."""

from __future__ import annotations

import json
import unittest
from unittest.mock import patch

from tests import test_round_close as fixture
from tests.artifact_layout import identity
from tools import round_close as subject
from tools.refusal_route import next_step

#: What a typed row's routed refusal says before its `Next:` (pragmatic v165 CR-02).
ADMITS = "the replay admits this --target-subset list"


def observe_route(iteration: int, *refs: str) -> str:
    """The `Next:` tail naming the exact `--target-subset` list the replay admits."""
    listed = "".join(f" --target-subset {ref}" for ref in sorted(map(identity, refs)))
    return next_step(subject.NEXT_OBSERVE.replace("<n>", str(iteration)) + listed)


def routed_targets(refusal: str) -> list[str]:
    """The `--target-subset` refs a refusal's `Next:` route names, in its order."""
    route = refusal.rstrip("\n").rpartition("Next: ")[2].split()
    return [route[i + 1] for i, part in enumerate(route) if part == "--target-subset"]


class ObservationTargetAdmissionTests(unittest.TestCase):
    def setUp(self) -> None:
        helper = fixture.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.helper, self.root = helper, helper.root
        self.op = f"{helper.fixture.SOURCE}#OP-02"
        self.iv = f"{helper.verification}#IV-01"
        self.previous = self.root / "previous.json"
        self.previous.write_text(json.dumps({"refs": sorted({self.op, self.iv})}))
        admission = patch.object(subject, "validate_record_bytes", return_value=[])
        admission.start()
        self.addCleanup(admission.stop)

    def arguments(
        self, *targets: str, delivery_round: int = 4, phase: str = "verify"
    ) -> tuple[str, ...]:
        return (
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(self.helper.ledger),
            "--iter",
            "2",
            "--delivery-round",
            str(delivery_round),
            "--phase",
            phase,
            "--guide",
            self.helper.guide,
            "--round-cost",
            "0",
            "--progress",
            "independent reading",
            "--gate",
            "none",
            "--terminator",
            "none",
            "--previous",
            str(self.previous),
            *sum((("--target-subset", ref) for ref in targets), ()),
        )

    def retained(self) -> dict[str, bytes]:
        return {
            str(path.relative_to(self.root)): path.read_bytes()
            for path in (self.root / subject.EVIDENCE_ROOT).rglob("*")
            if path.is_file()
        }

    def refused_without_mutation(self, *targets: str) -> str:
        ledger, snapshots = self.helper.ledger.read_bytes(), self.retained()
        code, out, err = fixture.drive(*self.arguments(*targets))
        self.assertEqual((1, ""), (code, out))
        self.assertEqual(ledger, self.helper.ledger.read_bytes())
        self.assertEqual(snapshots, self.retained())
        return err

    def test_omitted_or_incomplete_subset_refuses_before_any_write(self) -> None:
        expected = (
            "round close blocked: ledger target subset must retain every still-open "
            f"target ref; required {sorted([self.op, self.iv])}; {ADMITS}; "
            f"{observe_route(2, self.op, self.iv)}\n"
        )
        for targets in ((), (self.op,), (self.iv,)):
            with self.subTest(targets=targets):
                self.assertEqual(expected, self.refused_without_mutation(*targets))

    def test_a_refused_delivery_round_names_the_one_that_replays(self) -> None:
        """Round 4 is verified: an in-flight row runs in round 5, any other may name 4."""
        ledger, snapshots = self.helper.ledger.read_bytes(), self.retained()
        for phase, number, lawful in (
            ("implement", 4, 5),
            ("implement", 3, 5),
            ("verify", 3, 4),
        ):
            with self.subTest(phase=phase, delivery_round=number):
                route = subject.NEXT_OBSERVE.replace("<round>", str(lawful))
                self.assertEqual(
                    (
                        1,
                        "",
                        "round close blocked: observe/lineage: observation must name "
                        "the completed or next delivery round; "
                        f"{next_step(route)}\n",
                    ),
                    fixture.drive(
                        *self.arguments(
                            self.op, self.iv, delivery_round=number, phase=phase
                        )
                    ),
                )
                self.assertEqual(ledger, self.helper.ledger.read_bytes())
                self.assertEqual(snapshots, self.retained())
        observed = fixture.succeeds(
            self,
            *self.arguments(self.op, self.iv, delivery_round=5, phase="implement"),
        )
        self.assertEqual((2, 5), (observed["iteration"], observed["delivery_round"]))

    def test_a_departed_target_is_named_in_the_contradiction_refusal(self) -> None:
        closed = f"{self.helper.fixture.SOURCE}#OP-01"
        self.assertEqual(
            "round close blocked: resume: O(2) target or deltas contradict the "
            f"recorded set; outside the set: ['{closed}']; left but still held: []; "
            f"{ADMITS}; {observe_route(2, self.op, self.iv)}\n",
            self.refused_without_mutation(self.op, self.iv, closed),
        )

    def test_each_routed_subset_is_admitted(self) -> None:
        """B5 and an omitted held IV each name the list the next observe admits."""
        closed = f"{self.helper.fixture.SOURCE}#OP-01"
        for refused in ((self.op, self.iv, closed), (self.op,)):
            with self.subTest(refused=refused):
                route = routed_targets(self.refused_without_mutation(*refused))
                self.assertEqual(sorted(map(identity, [self.op, self.iv])), route)
        result = fixture.succeeds(self, *self.arguments(*route))
        self.assertEqual(
            (2, [], []), (result["iteration"], result["left"], result["entered"])
        )

    def test_the_composer_lists_open_prior_targets_and_held_ivs(self) -> None:
        """One departed OP and one omitted held IV: the route keeps the rest."""
        departed, kept = f"{self.helper.fixture.SOURCE}#OP-01", self.op
        self.assertEqual(
            subject.NEXT_OBSERVE.replace("<n>", "3")
            + f" --target-subset {kept} --target-subset {self.iv}",
            subject.target_subset_route(
                iteration=3,
                typed=frozenset({departed, kept}),
                open_set=frozenset({kept, self.iv}),
                prior_targets=frozenset({departed, kept}),
                held_target_ivs=frozenset({self.iv}),
            ),
        )

    def test_four_kinds_at_once_are_refused_with_one_route(self) -> None:
        """A departed target, an omitted held IV, a below-floor IV, a closed ref."""
        departed, below, closed = (
            f"{self.helper.fixture.SOURCE}#OP-01",
            f"{self.helper.verification}#IV-02",
            f"{self.helper.fixture.SOURCE}#OP-03",
        )
        self.assertEqual(
            subject.NEXT_OBSERVE.replace("<n>", "2")
            + f" --target-subset {self.op} --target-subset {self.iv}",
            subject.target_subset_route(
                iteration=2,
                typed=frozenset({departed, self.op, below, closed}),
                open_set=frozenset({self.op, self.iv, below, closed}),
                prior_targets=frozenset({departed, self.op}),
                held_target_ivs=frozenset({self.iv}),
                decision_closed=frozenset({closed}),
                below_floor=frozenset({below}),
            ),
        )
        self.assertIsNone(
            subject.target_subset_route(
                iteration=2,
                typed=frozenset({self.op}),
                open_set=frozenset({self.op, self.iv}),
                held_target_ivs=frozenset({self.iv}),
                committed=True,
            )
        )
        self.assertIsNone(
            subject.target_subset_route(
                iteration=2,
                typed=frozenset({self.op, self.iv}),
                open_set=frozenset({self.op, self.iv}),
                held_target_ivs=frozenset({self.iv}),
                committed=True,
            )
        )

    def test_recorded_deltas_are_named_in_the_contradiction_refusal(self) -> None:
        ledger = self.helper.ledger
        _, _, rows = subject._register_rows(
            ledger.read_text().splitlines(), subject.LEDGER_HEADER, step="test"
        )
        columns = subject._table_columns(ledger, subject.LEDGER_HEADER, step="test")
        opened = frozenset({self.op, self.iv})
        closed = f"{self.helper.fixture.SOURCE}#OP-01"
        row = list(rows[-1][1])
        for column, value in (
            ("Iter", str(len(rows))),
            ("O(n) digest + cardinality", f"`{subject.open_set_digest(opened)}` · 2"),
            ("exact target subset", f"`{self.iv}`"),
            ("exact left(n)", f"`{self.op}`"),
            ("exact entered(n)", f"`{closed}`"),
        ):
            row[columns.index(column)] = value
        with self.assertRaises(subject.RoundCloseError) as refused:
            subject._resume_observations(ledger, [*rows, (0, row)], opened)
        self.assertEqual(
            f"resume: O({len(rows)}) target or deltas contradict the recorded set; "
            f"outside the set: ['{closed}']; left but still held: ['{self.op}']; "
            f"observe checks this --target-subset before it writes a row; {next_step()}",
            str(refused.exception),
        )

    def test_initial_observation_cannot_bootstrap_already_closed_guide_sources(
        self,
    ) -> None:
        ledger = self.root / "new-ledger.md"
        ledger.write_text(
            "**Cycle plan:** `none — standalone goal`\n\n" + fixture.LEDGER
        )
        argv = list(self.arguments(self.op, self.iv))
        argv[argv.index("--ledger") + 1] = str(ledger)
        argv[argv.index("--iter") + 1] = "0"
        argv[argv.index("--delivery-round") + 1] = "0"
        previous = argv.index("--previous")
        del argv[previous : previous + 2]
        for committed_bad_row in (False, True):
            with self.subTest(committed_bad_row=committed_bad_row):
                if committed_bad_row:
                    # Fixture of the old writer's exact invalid O(0), preserved
                    # as committed history. An idempotent retry must not bless it.
                    with patch.object(subject, "_validate_observation_targets"):
                        fixture.succeeds(self, *argv)
                    self.helper.commit()
                before, retained = ledger.read_bytes(), self.retained()
                self.assertEqual(
                    (
                        1,
                        "",
                        "round close blocked: target subset must be a subset of O(n)\n",
                    ),
                    fixture.drive(*argv),
                )
                self.assertEqual(before, ledger.read_bytes())
                self.assertEqual(retained, self.retained())

    def test_exact_retry_does_not_bless_a_committed_row_with_missing_targets(
        self,
    ) -> None:
        with patch.object(subject, "_validate_observation_targets"):
            fixture.succeeds(self, *self.arguments())
        self.helper.commit()
        # The committed row is never re-typed and has no command route.
        self.assertEqual(
            "round close blocked: ledger target subset must retain every still-open "
            f"target ref; required {sorted([self.op, self.iv])}; observe refuses "
            f"such a row before it writes it; {next_step()}\n",
            self.refused_without_mutation(),
        )

    def launch_refusal(self) -> str:
        """What the machine a launch asks says to this helper's history."""
        return fixture.machine_refusal(
            root=self.root,
            guide=self.helper.guide,
            verification=self.helper.verification,
            ledger=self.helper.ledger,
        )

    def test_a_legacy_observation_correction_block_holds_the_next_launch(
        self,
    ) -> None:
        ledger = self.helper.ledger
        ledger.write_text(
            ledger.read_text()
            + '\n## Observation metadata correction\n\n```json\n{"iteration": 1}\n```\n'
        )
        self.helper.commit()
        before = ledger.read_bytes()
        code, out, error = fixture.drive(
            "resume",
            "--root",
            str(self.root),
            "--guide",
            self.helper.guide,
            "--verification",
            self.helper.verification,
            "--ledger",
            str(ledger),
        )
        self.assertEqual((0, ""), (code, error))
        self.assertIsNone(json.loads(out)["repair_invocation"])
        self.assertEqual(
            f"round close blocked: resume: {ledger} carries a "
            "`## Observation metadata correction` block, which this toolkit no "
            f"longer replays; {next_step()}",
            self.launch_refusal(),
        )
        self.assertEqual(before, ledger.read_bytes())

    def test_malformed_and_duplicate_target_arguments_refuse_before_any_write(
        self,
    ) -> None:
        for targets, expected in (
            ((self.op, self.iv, "bogus"), "'bogus' is not one exact Markdown identity"),
            (
                (self.op, self.iv, self.iv),
                "observe/lineage: target subset must be duplicate-free; "
                + next_step(subject.NEXT_OBSERVE),
            ),
        ):
            with self.subTest(targets=targets):
                self.assertEqual(
                    "round close blocked: " + expected + "\n",
                    self.refused_without_mutation(*targets),
                )

    def test_complete_subset_records_one_observation_and_no_additional_attempt(
        self,
    ) -> None:
        result = fixture.succeeds(self, *self.arguments(self.op, self.iv))
        self.assertEqual(
            (2, 4, [], []),
            (
                result["iteration"],
                result["delivery_round"],
                result["left"],
                result["entered"],
            ),
        )
        self.helper.commit()
        _, resumed = self.helper.resume()
        self.assertEqual(
            (4, 2, [self.iv]),
            (
                resumed["spent_rounds"],
                resumed["ledger_iteration"],
                resumed["open_target_ivs"],
            ),
        )

    def test_unrelated_global_open_findings_do_not_widen_the_target_subset(
        self,
    ) -> None:
        name = "unrelated-report.md"
        legacy = f"docs/audits/{name}#OP-01"
        (self.root / "docs/audits" / name).write_text(fixture.REPORT.format(name=name))
        text = self.helper.ledger.read_text()
        baseline = {f"{self.helper.fixture.SOURCE}#OP-01", self.op}
        for opened in (baseline, {self.op, self.iv}):
            text = text.replace(
                f"`{subject.open_set_digest(opened)}` · 2",
                f"`{subject.open_set_digest(opened | {legacy})}` · 3",
            )
        self.helper.ledger.write_text(text)
        self.previous.write_text(
            json.dumps({"refs": sorted({self.op, self.iv, legacy})})
        )
        self.helper.commit()
        result = fixture.succeeds(self, *self.arguments(self.op, self.iv))
        self.assertEqual(3, result["cardinality"])
        self.helper.commit()
        machine, _ = self.helper.resume()
        self.assertEqual(
            frozenset({self.op, self.iv}), machine.pointers.target_open_refs
        )
        self.assertEqual(
            frozenset({self.op, self.iv, legacy}), machine.pointers.global_open_set
        )

    def test_observation_during_next_implementation_keeps_previous_verified_lineage(
        self,
    ) -> None:
        result = fixture.succeeds(
            self, *self.arguments(self.op, self.iv, delivery_round=5)
        )
        self.assertEqual((2, 5), (result["iteration"], result["delivery_round"]))
        self.helper.commit()
        # A pre-verification observation is legal. `resume` counts the round and
        # holds the next launch until the missing independent verdict is committed.
        code, out, error = fixture.drive(
            "resume",
            "--root",
            str(self.root),
            "--guide",
            self.helper.guide,
            "--verification",
            self.helper.verification,
            "--ledger",
            str(self.helper.ledger),
        )
        state = json.loads(out)
        self.assertEqual(
            (0, "", 5, None, None),
            (
                code,
                error,
                state["spent_rounds"],
                state["next_attempt"],
                state["repair_invocation"],
            ),
        )
        self.assertEqual(
            "round close blocked: resume: linked completed attempts do not cover "
            f"ledger baseline + 1 through current cost; {next_step()}",
            self.launch_refusal(),
        )

    def test_uncommitted_decision_cannot_release_a_held_iv(self) -> None:
        decision = "docs/audits/operator-decisions-20260101-1200.md"
        (self.root / decision).write_text(
            fixture.decision_report(
                self.iv, fixture.git(self.root, "rev-parse", "HEAD")
            )
        )
        self.assertEqual(
            "round close blocked: observe: an observation is read only from a "
            "lifecycle corpus identical to HEAD; uncommitted: "
            + decision
            + "; "
            + next_step(subject.NEXT_COMMIT)
            + "\n",
            self.refused_without_mutation(self.op),
        )

    def test_uncommitted_lifecycle_inputs_cannot_change_the_observed_set(self) -> None:
        for path in (
            self.helper.verification,
            self.helper.guide,
            self.helper.fixture.SOURCE,
        ):
            with self.subTest(path=path):
                file = self.root / path
                before = file.read_bytes()
                file.write_bytes(before + b"\nUncommitted reading change.\n")
                self.assertEqual(
                    "round close blocked: observe: an observation is read only from a "
                    "lifecycle corpus identical to HEAD; uncommitted: "
                    + path
                    + "; "
                    + next_step(subject.NEXT_COMMIT)
                    + "\n",
                    self.refused_without_mutation(self.op, self.iv),
                )
                file.write_bytes(before)

    def test_committed_typed_decision_releases_held_iv_without_refunding_cost(
        self,
    ) -> None:
        decision = "docs/audits/operator-decisions-20260101-1200.md"
        (self.root / decision).write_text(
            fixture.decision_report(
                self.iv, fixture.git(self.root, "rev-parse", "HEAD")
            )
        )
        self.helper.commit()
        result = fixture.succeeds(self, *self.arguments(self.op))
        self.assertEqual(
            ([self.iv], [], 4),
            (result["left"], result["entered"], result["delivery_round"]),
        )
        self.helper.commit()
        machine, resumed = self.helper.resume()
        self.assertEqual(
            (4, [], frozenset({self.op})),
            (
                resumed["spent_rounds"],
                resumed["open_target_ivs"],
                machine.pointers.target_open_refs,
            ),
        )

    def test_a_held_iv_cannot_leave_only_because_it_is_missing_from_the_reading(
        self,
    ) -> None:
        with patch.object(subject, "open_refs", return_value=(self.op,)):
            self.assertEqual(
                "round close blocked: ledger target subset must retain every still-open "
                f"target ref; required {sorted([self.op, self.iv])}; {ADMITS}; "
                f"{observe_route(2, self.op)}\n",
                self.refused_without_mutation(self.op),
            )


if __name__ == "__main__":
    unittest.main()
