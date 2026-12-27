"""Public observation admission retains authoritative cycle target lineage."""

from __future__ import annotations

import json
import unittest
from unittest.mock import patch

from tests import test_round_close as fixture
from tests.artifact_layout import identity
from tools import cycle_fold
from tools import round_close as subject
from tools.refusal_route import next_step


def unused(option: str, typed: object, real: object) -> str:
    """The stderr line for one typed value the state does not use."""
    return f"round close: {option} {typed} is not used; the row records {real}\n"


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

    def row(self) -> list[str]:
        """The newest ledger row's cells."""
        lines = self.helper.ledger.read_text().splitlines()
        _, _, rows = subject._register_rows(lines, subject.LEDGER_HEADER, step="test")
        return rows[-1][1]

    def observed(self, *argv: str) -> tuple[list[str], str]:
        """The row one observe writes and its stderr; the ledger is restored."""
        ledger, held = self.helper.ledger.read_text(), set(self.retained())
        code, _, err = fixture.drive(*argv)
        self.assertEqual(0, code, err)
        row = self.row()
        self.helper.ledger.write_text(ledger)
        for path in set(self.retained()) - held:
            (self.root / path).unlink()
        return row, err

    def test_no_typed_argument_changes_the_written_row(self) -> None:
        targets = sorted([self.op, self.iv])
        right, _ = self.observed(*self.arguments(*targets, phase="verify dirty"))
        self.assertEqual(
            ("2", "4", "verify dirty", "none"),
            (right[0], right[1], right[2], right[11]),
        )
        self.assertEqual(subject._ref_cell(targets), right[6])
        self.assertEqual(("**empty**", "**empty**"), (right[4], right[5]))
        closed = f"{self.helper.fixture.SOURCE}#OP-01"
        for option, value, notice in (
            ("--delivery-round", "3", unused("--delivery-round", 3, 4)),
            ("--delivery-round", "5", unused("--delivery-round", 5, 4)),
            (
                "--phase",
                "implement",
                unused("--phase", "implement", "verify dirty"),
            ),
            (
                "--terminator",
                "success",
                "round close: success is not written: ",
            ),
        ):
            with self.subTest(option=option, value=value):
                argv = list(self.arguments(*targets, phase="verify dirty"))
                argv[argv.index(option) + 1] = value
                row, err = self.observed(*argv)
                self.assertEqual(right, row)
                self.assertIn(notice, err)
        for typed in ((), (self.op,), (self.iv,), (*targets, closed)):
            with self.subTest(targets=typed):
                row, err = self.observed(*self.arguments(*typed, phase="verify dirty"))
                self.assertEqual(right, row)
                self.assertEqual(
                    unused("--target-subset", sorted(map(identity, typed)), targets)
                    if typed
                    else "",
                    err,
                )

    def test_two_uncommitted_rows_and_a_row_after_a_stop_are_written(self) -> None:
        argv = list(self.arguments(self.op, self.iv, phase="verify dirty"))
        argv[argv.index("--terminator") + 1] = "operator gate"
        fixture.succeeds(self, *argv)
        self.assertEqual("operator gate", self.row()[11])
        second = list(self.arguments(self.op, self.iv, phase="verify dirty"))
        second[second.index("--iter") + 1] = "3"
        second[second.index("--previous") + 1] = str(
            self.root
            / subject.EVIDENCE_ROOT
            / "round-4"
            / f"{self.helper.ledger.stem}-open-refs-2.json"
        )
        result = fixture.succeeds(self, *second)
        # The row answers the typed stop, so its phase is not `blocked`; it is the
        # second quiet row, so it says `stall`.
        self.assertEqual(
            (3, "3", "verify dirty", "stall"),
            (result["iteration"], self.row()[0], self.row()[2], self.row()[11]),
        )
        self.helper.commit()
        self.assertEqual("done", fixture.succeeds(self, *second)["ledger"]["state"])
        third = list(second)
        third[third.index("--iter") + 1] = "4"
        third[third.index("--previous") + 1] = result["snapshot"]
        # O(2) and O(3) left nothing: that stop is a stall, and no row follows it.
        code, out, err = fixture.drive(*third)
        self.assertEqual((1, "", "3"), (code, out, self.row()[0]))
        self.assertEqual(
            "round close blocked: observe: the cycle stalled at O(3) and no row may "
            "follow; the operator decides how the work goes on; "
            + next_step(
                subject._own_command(
                    "resume",
                    "--root",
                    self.root.resolve(),
                    "--guide",
                    self.helper.guide,
                    "--verification",
                    self.helper.verification,
                    "--ledger",
                    self.helper.ledger.resolve(),
                )
            )
            + "\n",
            err,
        )

    def test_a_repeated_observation_is_done_and_writes_nothing(self) -> None:
        argv = self.arguments(self.op, self.iv, phase="verify dirty")
        fixture.succeeds(self, *argv)
        before, retained = self.helper.ledger.read_bytes(), self.retained()
        self.assertEqual("done", fixture.succeeds(self, *argv)["ledger"]["state"])
        self.assertEqual(
            (before, retained), (self.helper.ledger.read_bytes(), self.retained())
        )

    def test_recorded_deltas_are_named_in_the_contradiction_refusal(self) -> None:
        rows = cycle_fold.read_ledger(self.helper.ledger.read_text()).rows
        opened = frozenset({self.op, self.iv})
        closed = f"{self.helper.fixture.SOURCE}#OP-01"
        row = rows[-1] | {
            "Iter": str(len(rows)),
            "O(n) digest + cardinality": f"`{subject.open_set_digest(opened)}` · 2",
            "exact target subset": f"`{self.iv}`",
            "exact left(n)": f"`{self.op}`",
            "exact entered(n)": f"`{closed}`",
        }
        with self.assertRaises(subject.RoundCloseError) as refused:
            subject._resume_observations([*rows, row], opened)
        self.assertEqual(
            f"resume: O({len(rows)}) target or deltas contradict the recorded set; "
            f"outside the set: ['{closed}']; left but still held: ['{self.op}']; "
            f"observe computes this --target-subset from the state; {next_step()}",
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
                    with patch.object(subject, "_check_first_observation"):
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

    def test_a_committed_row_with_missing_targets_holds_the_next_launch(
        self,
    ) -> None:
        fixture.succeeds(self, *self.arguments(self.op, self.iv, phase="verify dirty"))
        row = self.row()
        edited = [*row[:6], "**empty**", *row[7:]]
        ledger = self.helper.ledger
        ledger.write_text(
            ledger.read_text().replace(
                "| " + " | ".join(row) + " |", "| " + " | ".join(edited) + " |"
            )
        )
        self.helper.commit()
        self.assertEqual(
            "round close blocked: ledger target subset must retain every still-open "
            f"target ref; required {sorted([self.op, self.iv])}; {next_step()}",
            self.launch_refusal(),
        )

    def launch_refusal(self) -> str:
        """What the machine a launch asks says to this helper's history."""
        return fixture.machine_refusal(
            root=self.root,
            guide=self.helper.guide,
            verification=self.helper.verification,
            ledger=self.helper.ledger,
        )

    def test_a_legacy_observation_correction_block_changes_nothing(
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
        self.assertTrue(json.loads(out)["repair_invocation"].startswith("/start-impl "))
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
        self.helper.commit(first=True)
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

    def test_an_attempt_without_a_verification_runs_the_next_round(self) -> None:
        impl = "docs/impl-guides/first-guide-impl-report-20260101-1200.md"
        text = (self.root / self.helper.impl).read_text()
        text = text.replace(
            "**Delivery round:** 4 of 50", "**Delivery round:** 5 of 50"
        )
        text = text.replace(
            f"`{self.helper.guide_ref}`, `none`",
            f"`{self.helper.guide_ref}`, `{self.helper.verification_ref}`",
        )
        head, _, tail = text.partition("\n## Superseded report")
        (self.root / impl).write_text(
            head + "\n## Handoff" + tail.partition("## Handoff")[2]
        )
        self.helper.commit()
        argv = self.arguments(self.op, self.iv, delivery_round=4, phase="verify dirty")
        code, out, err = fixture.drive(*argv)
        self.assertEqual(
            (
                0,
                unused("--delivery-round", 4, 5)
                + unused("--phase", "verify dirty", "implement"),
            ),
            (code, err),
        )
        self.assertEqual(
            (5, "implement"), (json.loads(out)["delivery_round"], self.row()[2])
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

    def test_the_row_takes_its_open_set_and_its_targets_from_one_reading(self) -> None:
        # A second reading that lost the held IV cannot make it leave.
        with patch.object(subject, "open_refs", return_value=(self.op,)):
            row, _ = self.observed(*self.arguments(self.op, self.iv))
        refs = sorted(map(identity, (self.op, self.iv)))
        self.assertEqual(subject._ref_cell(refs), row[6])
        self.assertEqual("**empty**", row[4])

    def test_a_typed_number_that_is_not_the_next_is_refused(self) -> None:
        # O(1) stands with its own cost and gate text; O(7) would leave a gap.
        for number, said in (("1", "is already written: | 1 | "), ("7", "O(1)")):
            with self.subTest(number):
                argv = [*self.arguments(self.op, self.iv)]
                argv[argv.index("--iter") + 1] = number
                with patch.object(self, "arguments", return_value=argv):
                    refused = self.refused_without_mutation()
                self.assertIn(said, refused)
                self.assertIn("the next row is O(2)", refused)


if __name__ == "__main__":
    unittest.main()
