"""Third shard of `tests.test_terminal_owner`, split off by whole TestCase.

`docs/audits/pragmatic-review-report-v73.md#CR-02`: the module ran 1,038 s at `4becae3`
and 1,455–1,794 s in the three throttled runs at `740408f`, against the 1,800 s module
bound. The four classes below move here unchanged; `TerminalOwnerTests` (421 s alone)
stays. They borrow the shared helpers of `tests.test_terminal_owner.TerminalOwnerTests`
through the module (`base`), never by importing the class itself — a TestCase imported
by name would be collected, and run, a second time in this module.
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import shlex
import subprocess
import sys
import tempfile
import unittest

from contextlib import (
    redirect_stderr,
    redirect_stdout,
)
from pathlib import Path
from tests import test_round_close as round_tests
from tests.test_round_close import git
from tests.test_launch_preconditions import launch_fixture
from tools import (
    context_packet,
    round_close,
    round_evidence,
    terminal_owner as subject,
)
from unittest.mock import patch

from tests import test_round_close_2 as replan_tests
from tests import test_terminal_bootstrap_sandbox as sandbox
from tests import test_terminal_owner as base
from tests.test_terminal_owner import BOUND_NEXT
from tools.refusal_route import next_step


class TerminalOwnerStallTests(unittest.TestCase):
    """The public terminal over the Asystent round-20 shape: a stall the replay returns.

    The owner transport is the account-free fixture of ``TerminalOwnerTests``; these
    tests prove the driver's reconstruction and publication, never a live owner.
    """

    admission_record = base.TerminalOwnerTests.admission_record
    bind_context = base.TerminalOwnerTests.bind_context
    dispatch = base.TerminalOwnerTests.dispatch
    codex_fixture = base.TerminalOwnerTests.codex_fixture
    claude_fixture = base.TerminalOwnerTests.claude_fixture
    fixture_gate = base.TerminalOwnerTests.fixture_gate
    refresh_head = base.TerminalOwnerTests.refresh_head
    assert_projected = base.TerminalOwnerTests.assert_projected

    def setUp(self) -> None:
        # Round 4 of bound 4, verified with IMPL-2 partial; O(1) left OP-01.
        base.TerminalOwnerTests.setUp(self)
        self.result["assessment"] = (
            "Fixture only: global left(n) stayed empty, the stall ended the cycle "
            "with IMPL-2 partial; no product success."
        )

    def observe(
        self, *numbers: int, bound: int | None = None, snapshots: bool = False
    ) -> None:
        """Append observations of round 4 whose global left(n) is empty.

        ``snapshots`` also retains each row's `round-close-open-refs-v1` snapshot
        in the row's own commit, as `observe` does for a live cycle.
        """
        still_open = {
            f"{self.fixture.fixture.SOURCE}#OP-02",
            f"{self.fixture.verification}#IV-01",
        }
        rows = "".join(
            "\n"
            + round_tests._ledger_row(
                number,
                4,
                "verify-complete",
                still_open,
                set(),
                set(),
                self.fixture.guide,
            )
            for number in numbers
        )
        ledger = self.fixture.ledger
        ledger.write_text(
            ledger.read_text().replace(
                "\n\n## A prose section", rows + "\n\n## A prose section"
            )
        )
        for number in numbers if snapshots else ():
            self.retain_snapshot(number, 4, sorted(still_open))
        if bound is not None:
            goal = self.root / "docs/impl-guides/first-guide-goal.md"
            goal.write_text(
                goal.read_text().replace(
                    "**Round bound:** 4", f"**Round bound:** {bound}"
                )
            )
        # One history: a cycle may not rewrite what it committed (R11, R12).
        self.fixture.commit(first=True)
        self.refresh_head()

    def retain_snapshot(self, iteration: int, delivery: int, refs: list[str]) -> None:
        retained = (
            self.root
            / round_close.EVIDENCE_ROOT
            / f"round-{delivery}"
            / f"{self.fixture.ledger.stem}-open-refs-{iteration}.json"
        )
        retained.parent.mkdir(parents=True, exist_ok=True)
        retained.write_text(
            round_close.canonical_json(
                {
                    "schema": "round-close-open-refs-v1",
                    "iteration": iteration,
                    "delivery_round": delivery,
                    "digest": round_close.open_set_digest(refs),
                    "cardinality": len(refs),
                    "refs": refs,
                }
            )
        )

    def public_claude_terminal(self) -> tuple[int, list[str], str]:
        self.claude_fixture()
        self.real_step = round_close.run_step
        output, errors = io.StringIO(), io.StringIO()
        with (
            patch.object(round_close, "run_step", side_effect=self.fixture_gate),
            redirect_stdout(output),
            redirect_stderr(errors),
        ):
            status = round_close.main(["terminal", "--context", str(self.context)])
        return status, output.getvalue().splitlines(), errors.getvalue()

    def assert_stall_terminal(self, result: dict, *, bound: int, budget: str) -> None:
        self.assertEqual(
            ("blocked", "stall", False, 4, bound),
            (
                result["state"],
                result["stop_reason"],
                result["product_success"],
                result["spent_rounds"],
                result["round_bound"],
            ),
        )
        self.assertEqual(
            ["review-cycle-terminal-goal-handoff/v1", "blocked"],
            result["goal_handoff"].split(":")[:2],
        )
        ledger = self.output.read_text()
        self.assertIn("state: BLOCKED\nstop_reason: stall\n", ledger)
        self.assertIn("next_action: operator must re-scope or end the work", ledger)
        self.assertEqual(
            ledger,
            round_close._committed_text(self.root.resolve(), result["ledger"])[1],
        )
        self.assertEqual("", git(self.root, "status", "--porcelain"))
        self.assertEqual(1, len(json.loads((self.records / "calls.json").read_text())))
        self.assert_projected(
            result,
            gate_state="blocked (stall)",
            next_action="operator must re-scope or end the work",
        )
        machine, after = round_close.resume_machine(
            root=self.root,
            guide=self.fixture.guide,
            verification=self.fixture.verification,
            ledger=self.fixture.ledger,
        )
        self.assertEqual(
            ("blocked", "stall", 4, bound, budget, None, False),
            (
                after["phase"],
                after["stop_reason"],
                after["spent_rounds"],
                after["round_bound"],
                after["budget_state"],
                after["next_attempt"],
                after["launch_admitted"],
            ),
        )
        self.assertEqual([self.fixture.guide + "#IMPL-2"], after["dirty"])
        self.assertEqual(
            "STALL: operator must re-scope or end the work; no further attempt is admitted",
            after["next_action"],
        )
        contract = round_close._phase_contract()
        with self.assertRaises(contract.TransitionViolation):
            machine.begin_implementation_attempt(
                guide=self.fixture.guide, attempted_cards=frozenset(after["dirty"])
            )

    def test_public_claude_terminal_attests_a_stall_with_budget_left(self) -> None:
        self.observe(2, 3, bound=5)
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual(0, status, errors)
        result = json.loads(lines[0])
        self.assertEqual([result["goal_handoff"]], lines[1:])
        self.assert_stall_terminal(result, bound=5, budget="available")
        self.assertEqual(result, subject.collect(self.context))

    def test_public_codex_terminal_keeps_stall_when_the_budget_is_also_spent(
        self,
    ) -> None:
        # The Asystent case: the stall fires at the observation of the last round.
        self.observe(2, 3)
        result, _ = self.dispatch()
        self.assert_stall_terminal(result, bound=4, budget="exhausted")

    def test_plain_bound_is_still_derived_when_the_replay_does_not_stop(self) -> None:
        self.observe(2)
        result, _ = self.dispatch()
        self.assertEqual(
            ("blocked", "round bound", False, 4, 4),
            (
                result["state"],
                result["stop_reason"],
                result["product_success"],
                result["spent_rounds"],
                result["round_bound"],
            ),
        )
        (reason,) = [
            line
            for line in self.output.read_text().splitlines()
            if line.startswith("stop_reason:")
        ]
        self.assertEqual("stop_reason: round bound", reason)

    def test_repair_preflight_names_the_stall_and_admits_no_attempt(self) -> None:
        self.observe(2, 3, bound=5)
        self.assert_repair_preflight_refuses_stall("available")

    def test_repair_preflight_names_the_stall_at_the_bound(self) -> None:
        self.observe(2, 3)
        self.assert_repair_preflight_refuses_stall("exhausted")

    def assert_repair_preflight_refuses_stall(self, budget: str) -> None:
        output = io.StringIO()
        with redirect_stdout(output):
            status = round_evidence.main(
                [
                    "repair-preflight",
                    "--root",
                    str(self.root),
                    "--guide",
                    self.fixture.guide,
                    "--verification",
                    self.fixture.verification,
                    "--ledger",
                    str(self.fixture.ledger),
                    "--cards",
                    "IMPL-2",
                ]
            )
        refused = json.loads(output.getvalue())
        self.assertEqual(
            (1, False, "STALL", budget, None),
            (
                status,
                refused["launch_admitted"],
                refused["reason"],
                refused["state"]["budget_state"],
                refused["state"]["next_attempt"],
            ),
        )

    def test_a_stall_cannot_consume_closing_outcomes(self) -> None:
        self.observe(2, 3, bound=5)
        data = json.loads(self.context.read_text())
        machine, _ = subject._subject(data)
        self.assertEqual(
            (machine.phase.value, machine.terminal_reason.value), ("blocked", "stall")
        )
        data["terminal_owner"]["outcomes"] = [self.fixture.fixture.SOURCE]
        self.context.write_text(json.dumps(data))
        # This legacy fixture retains no snapshot. Outcome replay reads the
        # original one first, so that refusal precedes the stop.
        with self.assertRaisesRegex(
            ValueError, r"resume: \S+-open-refs-0\.json is absent at "
        ):
            subject.launch(self.context, socket="nonexistent")
        self.assertFalse((self.records / "calls.json").exists())
        self.assertFalse(self.output.exists())

    def test_a_closing_report_after_a_stall_names_an_executable_resume(self) -> None:
        source = self.fixture.fixture.SOURCE
        verification = self.fixture.verification
        for iteration, refs in enumerate(
            (
                [f"{source}#OP-01", f"{source}#OP-02"],
                [f"{source}#OP-02", f"{verification}#IV-01"],
            )
        ):
            self.retain_snapshot(iteration, 3 + iteration, refs)
        self.observe(2, 3, bound=5, snapshots=True)
        outcome = "docs/audits/outcome-review-after-stall-20260101-1200.md"
        (self.root / outcome).write_text(
            f"# Outcome review\n\n**Mode:** closing\n**Source report:** `{source}`\n"
            f"**Closing report:** `{verification}`\n"
        )
        self.fixture.commit()
        with self.assertRaisesRegex(
            ValueError, "a stall stop cannot consume closing outcomes"
        ) as refused:
            round_close.resume_machine(
                root=self.root,
                guide=self.fixture.guide,
                verification=verification,
                ledger=self.fixture.ledger.resolve(),
                outcomes=(outcome,),
            )
        command = str(refused.exception).split("Next: ", 1)[1]
        self.assertEqual(self.resume_command() + f" --outcome {outcome}", command)
        code, out, err = round_tests.drive(*shlex.split(command)[2:])
        state = json.loads(out)
        self.assertEqual(int(bool(state["contradictions"])), code, err)
        self.assertEqual(("stall", None), (state["stop_reason"], state["next_attempt"]))

    def test_history_after_the_stall_refuses_before_any_owner_launch(self) -> None:
        self.observe(2, 3, 4, bound=5)
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual((1, []), (status, lines))
        self.assertEqual(
            "round close blocked: resume: O(4) follows the terminal stall stop; "
            "history after a stop is contradictory; "
            + next_step(self.resume_command())
            + "\n",
            errors,
        )
        self.assertFalse((self.records / "calls.json").exists())
        self.assertFalse(self.output.exists())
        command = shlex.split(errors.split("Next: ", 1)[1].strip())
        code, out, err = round_tests.drive(*command[2:])
        self.assertEqual(0, code, err)
        result = json.loads(out)
        self.assertEqual(
            ("stall", None), (result["stop_reason"], result["next_attempt"])
        )

    def resume_command(self) -> str:
        return shlex.join(
            [
                "python3",
                str(Path(round_close.__file__).resolve()),
                "resume",
                "--root",
                str(self.root.resolve()),
                "--guide",
                self.fixture.guide,
                "--verification",
                self.fixture.verification,
                "--ledger",
                str(self.fixture.ledger.resolve()),
            ]
        )

    def commit_later_attempt(self, example: str = "", wrap: str = "{}") -> str:
        """Commit round 5 fed by the stopped head, `example` above its `wrap`ped Source."""
        # Asystent's layout: the attempt under docs/plumbrule, naming its guide
        # and feedback head by their alias paths.
        alias = lambda path: path.replace("docs/", "docs/plumbrule/", 1)  # noqa: E731
        later = "docs/plumbrule/impl-guides/first-guide-impl-report-20260101-1200.md"
        (self.root / later).parent.mkdir(parents=True, exist_ok=True)
        (self.root / later).write_text(
            (self.root / self.fixture.impl)
            .read_text()
            .replace("**Delivery round:** 4 of 4", "**Delivery round:** 5 of 5")
            .replace(
                f"**Source:** `{self.fixture.guide}`, `none`",
                example
                + wrap.format(
                    f"**Source:** `{alias(self.fixture.guide)}`, "
                    f"`{alias(self.fixture.verification)}`"
                ),
            )
        )
        self.fixture.commit()
        self.refresh_head()
        return later

    def assert_refused_before_the_owner(self, later: str) -> None:
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual((1, []), (status, lines))
        self.assertEqual(
            f"round close blocked: resume: implementation report {later} follows the "
            "terminal stall stop; history after a stop is contradictory; "
            + next_step(self.resume_command())
            + "\n",
            errors,
        )
        self.assertFalse((self.records / "calls.json").exists())
        self.assertFalse(self.output.exists())

    def test_an_attempt_committed_after_the_stall_refuses(self) -> None:
        self.observe(2, 3, bound=5)
        self.assert_refused_before_the_owner(self.commit_later_attempt())

    def assert_an_example_cannot_hide_the_attempt(self, wrap: str) -> None:
        # LCR-01: the scan read the first raw Source, so an archived example of the
        # round-4 tuple above the visible one skipped the attempt and the stall
        # was attested with the attempt missing from the protected sources.
        self.observe(2, 3, bound=5)
        example = wrap.format(f"**Source:** `{self.fixture.guide}`, `none`\n")
        self.assert_refused_before_the_owner(self.commit_later_attempt(example))

    def test_a_commented_source_above_the_attempt_cannot_hide_it(self) -> None:
        self.assert_an_example_cannot_hide_the_attempt("<!-- archived example\n{}-->\n")

    def test_a_quoted_source_above_the_attempt_cannot_hide_it(self) -> None:
        self.assert_an_example_cannot_hide_the_attempt("```markdown\n{}```\n\n")

    def test_an_attempt_whose_only_source_is_not_visible_refuses(self) -> None:
        # Hiding the attempt's own Source in an HTML block leaves no Source to
        # read, never a report that is no attempt: it still names the stopped
        # guide's cards, so the terminal refuses before the owner is called.
        self.observe(2, 3, bound=5)
        later = self.commit_later_attempt(wrap="<details>\n{}\n</details>\n")
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual((1, []), (status, lines))
        self.assertEqual(
            f"round close blocked: resume: implementation report {later} records "
            "cards of the stopped guide under no reader-visible Source; after the "
            f"terminal stall stop its place in the history cannot be read; {next_step()}\n",
            errors,
        )
        self.assertFalse((self.records / "calls.json").exists())
        self.assertFalse(self.output.exists())

    def test_an_example_of_the_stopped_feedback_is_no_attempt(self) -> None:
        # The converse: a commented, quoted, struck or listed tuple is not the
        # Source the report contract binds, so an unrelated report that only
        # cites the stopped feedback leaves the legal stall to the terminal.
        self.observe(2, 3, bound=5)
        feedback = (
            f"**Source:** `{self.fixture.guide}`, `{self.fixture.verification}`\n"
        )
        other = "docs/impl-guides/other-guide-impl-report-20260101-1200.md"
        (self.root / other).write_text(
            "# Implementation Report — another guide\n\n"
            f"<!-- {feedback}-->\n```markdown\n{feedback}```\n\n"
            "**Source:** `docs/impl-guides/other-guide.md`, `none`\n\n"
            f"~~{feedback.rstrip()}~~\n\n## Inputs read\n- {feedback}"
        )
        self.fixture.commit()
        self.refresh_head()
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual(0, status, errors)
        self.assert_stall_terminal(json.loads(lines[0]), bound=5, budget="available")

    def test_a_corrupted_stall_observation_still_refuses(self) -> None:
        self.observe(2, 3, bound=5)
        ledger = self.fixture.ledger
        rows = ledger.read_text().split("\n| 3 | 4 | verify-complete | `", 1)
        ledger.write_text(
            rows[0] + "\n| 3 | 4 | verify-complete | `" + "0" * 64 + rows[1][64:]
        )
        self.fixture.commit()
        self.refresh_head()
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual((1, []), (status, lines))
        self.assertEqual(
            "round close blocked: resume: O(3) cardinality/digest does not bind the "
            "reconstructed canonical set; the open set changed "
            "since O(3); write O(4) with round_close.py observe first; "
            + next_step(round_close.NEXT_OBSERVE.replace("<n>", "4"))
            + "\n",
            errors,
        )
        self.assertFalse((self.records / "calls.json").exists())
        self.assertFalse(self.output.exists())

    DECISION = "docs/audits/operator-decisions-20260101-1300.md"

    def decide(self, ref: str) -> None:
        """Commit one `rejected` decision row for ``ref``."""
        (self.root / self.DECISION).write_text(
            round_tests.decision_report(
                ref, git(self.root, "rev-parse", "HEAD"), word="rejected"
            )
        )
        self.fixture.commit()
        self.refresh_head()

    def assert_terminal_refuses(self, message: str) -> None:
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual(
            (1, [], f"round close blocked: {message}\n"), (status, lines, errors)
        )
        self.assertFalse((self.records / "calls.json").exists())
        self.assertFalse(self.output.exists())

    def test_observe_writes_no_row_after_a_stall_and_terminal_attests_it(self) -> None:
        # A row there would end the attestation for good: no committed row is undone.
        self.observe(2, 3, bound=5, snapshots=True)
        stem, ledger = self.fixture.ledger.stem, self.fixture.ledger
        previous = (
            self.root / round_close.EVIDENCE_ROOT / f"round-4/{stem}-open-refs-3.json"
        )
        before = ledger.read_bytes()
        for terminator in ("none", "stall", "success"):
            with self.subTest(terminator=terminator):
                code, out, err = round_tests.drive(
                    "observe",
                    *("--root", str(self.root), "--ledger", str(ledger)),
                    *("--guide", self.fixture.guide, "--iter", "4"),
                    *("--delivery-round", "4", "--phase", "verify dirty"),
                    *("--round-cost", "1", "--progress", "measured", "--gate", "none"),
                    *("--terminator", terminator, "--previous", str(previous)),
                )
                self.assertEqual(
                    (
                        1,
                        "",
                        "round close blocked: observe: the cycle stalled at O(3) and no "
                        "row may follow; the operator decides how the work goes on; "
                        + next_step(
                            round_close._own_command(
                                "resume",
                                "--root",
                                self.root.resolve(),
                                "--guide",
                                self.fixture.guide,
                                "--verification",
                                self.fixture.verification,
                                "--ledger",
                                ledger.resolve(),
                            )
                        )
                        + "\n",
                        before,
                    ),
                    (code, out, err, ledger.read_bytes()),
                )
        machine, _ = subject._subject(json.loads(self.context.read_text()))
        self.assertEqual(
            ("blocked", "stall"), (machine.phase.value, machine.terminal_reason.value)
        )

    def test_a_decision_after_the_stall_keeps_the_stall_attestable(self) -> None:
        # cr-v4-cycle on 16.12.34 (pragmatic v122 CR-01): the operator rejects the
        # only held target IV after the stall. No O(4) may follow the stop, so
        # resume reads the decision against the stopping O(3) and keeps the stall.
        self.observe(2, 3, bound=5)
        iv = f"{self.fixture.verification}#IV-01"
        op = f"{self.fixture.fixture.SOURCE}#OP-02"
        self.decide(iv)
        code, out, err = round_tests.drive(
            "resume",
            "--root",
            str(self.root),
            "--guide",
            self.fixture.guide,
            "--verification",
            self.fixture.verification,
            "--ledger",
            str(self.fixture.ledger),
        )
        self.assertEqual((0, ""), (code, err))
        result = json.loads(out)
        self.assertEqual(
            ("blocked", "stall", None, [], {iv: self.DECISION}),
            (
                result["phase"],
                result["stop_reason"],
                result["next_attempt"],
                result["open_target_ivs"],
                result["closed_after_stop"],
            ),
        )
        previous = self.records / "open-refs-3.json"
        previous.write_text(json.dumps({"refs": sorted({op, iv})}))
        # An IV the operator closed does not reopen the ledger: OP-02 is still owed.
        code, out, err = round_tests.drive(
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(self.fixture.ledger),
            "--iter",
            "4",
            "--delivery-round",
            "4",
            "--phase",
            "operator decision after the stall",
            "--guide",
            self.fixture.guide,
            "--target-subset",
            op,
            "--round-cost",
            "no attempt: an operator decision row",
            "--progress",
            "fixture",
            "--gate",
            "none",
            "--terminator",
            "stall",
            "--previous",
            str(previous),
        )
        self.assertEqual((1, ""), (code, out))
        self.assertEqual(
            "round close blocked: observe: the cycle stalled at O(3) and no row may "
            "follow; the operator decides how the work goes on; "
            + next_step(
                round_close._own_command(
                    "resume",
                    "--root",
                    self.root.resolve(),
                    "--guide",
                    self.fixture.guide,
                    "--verification",
                    self.fixture.verification,
                    "--ledger",
                    self.fixture.ledger.resolve(),
                )
            )
            + "\n",
            err,
        )
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual(0, status, errors)
        self.assert_stall_terminal(json.loads(lines[0]), bound=5, budget="available")

    def moved_after_stop(self, *refs: str) -> str:
        """The refusal after a stop: no `observe` hint, since observe refuses there."""
        return (
            "resume: this cycle's open set moved after the terminal stall stop at "
            f"O(3): {', '.join(sorted(refs))}; only a held target ref closed by a "
            "decision first written after O(3) may leave, and no observation may "
            f"follow a stop; {next_step()}"
        )

    UNRELATED = "docs/audits/code-review-report-v5.md"

    def commit_unrelated_review(self) -> frozenset[str]:
        """A whole-tree review outside this cycle, committed after the stop."""
        findings = "".join(
            f"| CR-0{n} | 3 | ⚠️ med. | `src/m{n}.py` | defect {n} | fix {n} |\n"
            for n in (1, 2, 3)
        )
        (self.root / self.UNRELATED).write_text(
            "# Code Review — v5\n\n## Findings\n\n"
            "| ID | Area | Severity | Location | Problem | Recommendation |\n"
            "|---|---|---|---|---|---|\n" + findings + "\n## Handoff\n"
            "- Source: `operator request`\n- Scope: `CR-01`, `CR-02`, `CR-03`\n"
            "- State: `reviewed`\n- Evidence: `fixture`\n- Next: `none`\n"
        )
        self.fixture.commit()
        self.refresh_head()
        return frozenset(f"{self.UNRELATED}#CR-0{n}" for n in (1, 2, 3))

    def resume_after_stop(self) -> dict:
        code, out, err = round_tests.drive(
            "resume",
            "--root",
            str(self.root),
            "--guide",
            self.fixture.guide,
            "--verification",
            self.fixture.verification,
            "--ledger",
            str(self.fixture.ledger),
        )
        self.assertEqual((0, ""), (code, err))
        return json.loads(out)

    def test_a_decided_target_that_is_no_held_iv_still_refuses(self) -> None:
        self.observe(2, 3, bound=5)
        op = f"{self.fixture.fixture.SOURCE}#OP-02"
        self.decide(op)
        self.assert_terminal_refuses(self.moved_after_stop(op))

    def test_an_unrelated_review_after_the_decision_keeps_the_stall_attestable(
        self,
    ) -> None:
        # cr-v4-cycle on 16.12.35 (pragmatic v123 CR-01): after the stall the
        # operator rejects the held IV, then an unrelated whole-tree review lands.
        self.observe(2, 3, bound=5, snapshots=True)
        iv = f"{self.fixture.verification}#IV-01"
        self.decide(iv)
        outside = self.commit_unrelated_review()
        result = self.resume_after_stop()
        self.assertEqual(
            ("blocked", "stall", None, {iv: self.DECISION}, sorted(outside)),
            (
                result["phase"],
                result["stop_reason"],
                result["next_attempt"],
                result["closed_after_stop"],
                result["open_outside_cycle"],
            ),
        )
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual(0, status, errors)
        self.assert_stall_terminal(json.loads(lines[0]), bound=5, budget="available")

    def test_an_unrelated_review_alone_keeps_the_stall_attestable(self) -> None:
        self.observe(2, 3, bound=5, snapshots=True)
        outside = self.commit_unrelated_review()
        result = self.resume_after_stop()
        self.assertEqual(
            ("blocked", "stall", None, {}, sorted(outside)),
            (
                result["phase"],
                result["stop_reason"],
                result["next_attempt"],
                result["closed_after_stop"],
                result["open_outside_cycle"],
            ),
        )
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual(0, status, errors)
        self.assert_stall_terminal(json.loads(lines[0]), bound=5, budget="available")

    def test_an_own_ref_leaving_beside_an_unrelated_review_still_refuses(
        self,
    ) -> None:
        self.observe(2, 3, bound=5, snapshots=True)
        self.commit_unrelated_review()
        op = f"{self.fixture.fixture.SOURCE}#OP-02"
        self.decide(op)
        self.assert_terminal_refuses(self.moved_after_stop(op))

    def test_a_ref_entering_after_the_stall_still_refuses(self) -> None:
        # An IV of this cycle entering refuses; an unrelated review beside it
        # neither refuses nor masks it (pragmatic v123 CR-01).
        self.observe(2, 3, bound=5, snapshots=True)
        iv = f"{self.fixture.verification}#IV-01"
        self.decide(iv)
        outside = self.commit_unrelated_review()
        adjudication = "docs/audits/reader-adjudication-fixture-20260101-1400.md"
        (self.root / adjudication).write_text(
            "# Reader Adjudication — fixture\n\n"
            "**Parent cycle:** `none — standalone goal`\n"
            "**Goal doc:** `docs/impl-guides/first-guide-goal.md`\n\n"
            "## Findings\n\n| ID | Card | Severity | Problem |\n|---|---|---|---|\n"
            "| IV-01 | IMPL-2 | medium | reader polls too briefly |\n\n"
            "## Handoff\n- Source: `operator request`\n- Scope: IV-01\n"
            "- State: `reviewed`\n- Evidence: `fixture`\n- Next: `none`\n"
        )
        self.fixture.commit()
        self.refresh_head()
        self.assertEqual(
            tuple(
                sorted(
                    {f"{adjudication}#IV-01", f"{self.fixture.fixture.SOURCE}#OP-02"}
                    | outside
                )
            ),
            round_close.open_refs(self.root.resolve()),
        )
        self.assert_terminal_refuses(self.moved_after_stop(f"{adjudication}#IV-01", iv))

    def test_a_decision_the_stalling_row_still_holds_refuses(self) -> None:
        # Committed before O(2) and O(3), which still hold IV-01: the decision
        # does not follow the stop, so it rewrites the history before it.
        iv = f"{self.fixture.verification}#IV-01"
        self.decide(iv)
        self.observe(2, 3, bound=5)
        stop = git(self.root, "rev-parse", "HEAD")
        self.assert_terminal_refuses(
            "resume: the open set after the terminal stall stop omits held target "
            f"ref {iv}, but its decision ({self.DECISION}) was not first written "
            f"after {stop}, the commit that first wrote O(3), which still holds it; "
            f"{next_step()}"
        )


class TerminalOwnerLandedDecisionTests(unittest.TestCase):
    """A target IV a committed decision closed before the terminal, attested at HEAD.

    Asystent's owner ran the public terminal in a worktree at the pre-decision
    commit `e8f52f7` and cherry-picked its ledger onto main, because the replay
    refused every state after the decision. The same public terminal now runs on
    the current checkout, over the account-free owner transport.
    """

    admission_record = base.TerminalOwnerTests.admission_record
    bind_context = base.TerminalOwnerTests.bind_context
    codex_fixture = base.TerminalOwnerTests.codex_fixture
    claude_fixture = base.TerminalOwnerTests.claude_fixture
    fixture_gate = base.TerminalOwnerTests.fixture_gate
    refresh_head = base.TerminalOwnerTests.refresh_head
    assert_projected = base.TerminalOwnerTests.assert_projected
    public_claude_terminal = TerminalOwnerStallTests.public_claude_terminal

    DECISION = "docs/audits/operator-decisions-20260101-1200.md"

    def setUp(self) -> None:
        # Round 4 of bound 4, IMPL-2 partial and IV-01 carried open at O(1).
        base.TerminalOwnerTests.setUp(self)
        self.result["assessment"] = (
            "Fixture only: IV-01 closed by the operator's landed decision before "
            "the terminal; IMPL-2 is partial at the bound; no product success."
        )
        self.iv = f"{self.fixture.verification}#IV-01"
        self.op = f"{self.fixture.fixture.SOURCE}#OP-02"

    def observe_closure(self, *, decided: bool = True) -> str:
        """Commit the decision, then O(2) recording IV-01 leaving; return HEAD."""
        if decided:
            (self.root / self.DECISION).write_text(
                round_tests.decision_report(
                    self.iv, git(self.root, "rev-parse", "HEAD")
                )
            )
            self.fixture.commit()
        row = round_tests._ledger_row(
            2, 4, "operator decision", {self.op}, {self.iv}, set(), self.fixture.guide
        )
        ledger = self.fixture.ledger
        ledger.write_text(
            ledger.read_text().replace(
                "\n\n## A prose section", "\n" + row + "\n\n## A prose section"
            )
        )
        self.fixture.commit()
        self.refresh_head()
        return git(self.root, "rev-parse", "HEAD")

    def test_the_public_terminal_attests_the_decision_at_head(self) -> None:
        head = self.observe_closure()
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual((0, ""), (status, errors))
        result = json.loads(lines[0])
        self.assertEqual(
            ("blocked", "round bound", False, 4, 4, head),
            (
                result["state"],
                result["stop_reason"],
                result["product_success"],
                result["spent_rounds"],
                result["round_bound"],
                git(self.root, "rev-parse", f"{result['ledger_commit']}^"),
            ),
        )
        targets = self.assert_projected(
            result, gate_state="blocked (round bound)", next_action=BOUND_NEXT
        )["target_refs_and_counts"]
        self.assertEqual(
            ([self.op], True), (targets["open_refs"], self.iv in targets["refs"])
        )
        spec = json.loads(self.context.read_text())
        machine, summary = subject._subject(spec)
        self.assertIn(
            self.DECISION,
            subject._source_paths(
                self.root.resolve(), machine, summary, spec["terminal_owner"]
            ),
        )

    def test_an_omission_without_its_decision_refuses_before_any_owner(self) -> None:
        self.observe_closure(decided=False)
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual((1, []), (status, lines))
        self.assertEqual(
            "round close blocked: resume: O(2) cardinality/digest does not bind the "
            "reconstructed canonical set; the open set changed "
            "since O(2); write O(3) with round_close.py observe first; "
            + next_step(round_close.NEXT_OBSERVE.replace("<n>", "3"))
            + "\n",
            errors,
        )
        self.assertFalse((self.records / "calls.json").exists())
        self.assertFalse(self.output.exists())


class TerminalOwnerOperatorDecisionTests(unittest.TestCase):
    admission_record = base.TerminalOwnerTests.admission_record
    bind_context = base.TerminalOwnerTests.bind_context
    claude_fixture = base.TerminalOwnerTests.claude_fixture
    fixture_gate = base.TerminalOwnerTests.fixture_gate
    public_claude_terminal = TerminalOwnerStallTests.public_claude_terminal
    refresh_head = base.TerminalOwnerTests.refresh_head

    DECISION = "docs/cycle-state/first-guide-decisions-20260101-1200.md"
    DESTINATION = "docs/audits/follow-up-source.md"

    def setUp(self) -> None:
        base.TerminalOwnerTests.setUp(self)
        self._add_second_dirty_card()
        self.fixture.commit()
        self._write_decision_register()
        self.fixture.commit()
        self.row_commit = git(self.root, "rev-parse", "HEAD")
        (self.root / "docs/cycle-state/admission-capture.md").write_text(
            "# Admission capture\n\nCommitted after the transfer row.\n"
        )
        self.fixture.commit()
        self.refresh_head()
        self._set_gate()

    def _add_second_dirty_card(self) -> None:
        source = self.fixture.fixture.SOURCE
        source_path = self.root / source
        source_path.write_text(
            source_path.read_text()
            .replace(
                "| OP-02 | medium | remaining requirement |\n",
                "| OP-02 | medium | remaining requirement |\n"
                "| OP-03 | medium | another remaining requirement |\n",
            )
            .replace(
                "- Scope: OP-01, OP-02\n",
                "- Scope: OP-01, OP-02, OP-03\n",
            )
        )
        guide_path = self.root / self.fixture.guide
        guide_path.write_text(
            guide_path.read_text()
            .replace(
                "\n## Handoff\n",
                f"\n### IMPL-3: Another dirty card\n\n**Source:** `{source}#OP-03`\n\n"
                "#### Scope\n- Files: `src/another.py`\n\n## Handoff\n",
                1,
            )
            .replace(
                f"- Scope: `{source}#OP-01`, `{source}#OP-02`\n",
                f"- Scope: `{source}#OP-01`, `{source}#OP-02`, `{source}#OP-03`\n",
                1,
            )
        )
        card = f"`{self.fixture.guide}#IMPL-3`"
        for report in (
            self.fixture.impl,
            self.fixture.impl.replace("1000", "0950"),
        ):
            path = self.root / report
            path.write_text(
                path.read_text()
                .replace(
                    f"| `{self.fixture.guide}#IMPL-2` | implemented | remaining product gap |\n",
                    f"| `{self.fixture.guide}#IMPL-2` | implemented | remaining product gap |\n"
                    f"| {card} | implemented | another remaining product gap |\n",
                )
                .replace(
                    f"- Scope: `{self.fixture.guide}#IMPL-1`, `{self.fixture.guide}#IMPL-2`\n",
                    f"- Scope: `{self.fixture.guide}#IMPL-1`, `{self.fixture.guide}#IMPL-2`, {card}\n",
                )
            )
        verification = self.root / self.fixture.verification
        verification.write_text(
            verification.read_text()
            .replace(
                f"| `{self.fixture.guide}#IMPL-2` | partial | independent remaining product gap |\n",
                f"| `{self.fixture.guide}#IMPL-2` | partial | independent remaining product gap |\n"
                f"| {card} | partial | another independently observed gap |\n",
            )
            .replace(
                f"- Scope: `{self.fixture.guide}#IMPL-1`, `{self.fixture.guide}#IMPL-2`, IV-01\n",
                f"- Scope: `{self.fixture.guide}#IMPL-1`, `{self.fixture.guide}#IMPL-2`, {card}, IV-01\n",
            )
        )
        dirty_refs = [
            f"{source}#OP-02",
            f"{source}#OP-03",
            f"{self.fixture.verification}#IV-01",
        ]
        initial_refs = [f"{source}#OP-01", f"{source}#OP-02", f"{source}#OP-03"]

        def cell(refs: list[str]) -> str:
            return ", ".join(f"`{ref}`" for ref in sorted(refs))

        ledger = self.fixture.ledger.read_text().splitlines()
        for index, line in enumerate(ledger):
            if line.startswith("| 0 |"):
                ledger[index] = (
                    f"| 0 | 3 | intake | `{round_close.open_set_digest(initial_refs)}` · 3 | "
                    f"none | none | {cell(initial_refs)} | `{self.fixture.guide}` | 3 | baseline | none | none |"
                )
            elif line.startswith("| 1 |"):
                ledger[index] = (
                    f"| 1 | 4 | verify-complete | `{round_close.open_set_digest(dirty_refs)}` · 3 | "
                    f"`{source}#OP-01` | `{self.fixture.verification}#IV-01` | {cell(dirty_refs)} | "
                    f"`{self.fixture.guide}` | 1 | verified | none | none |"
                )
        self.fixture.ledger.write_text("\n".join(ledger) + "\n")
        self.dirty_cards = [
            f"{self.fixture.guide}#IMPL-2",
            f"{self.fixture.guide}#IMPL-3",
        ]
        self.target_open_refs = dirty_refs

    def _write_decision_register(
        self,
        *,
        cards: list[str] | None = None,
        refs: list[str] | None = None,
        destination: str = DESTINATION,
        status: str = "answered 2026-10-09",
    ) -> None:
        cards = self.dirty_cards if cards is None else cards
        refs = self.target_open_refs if refs is None else refs
        goal = Path(self.fixture.guide).with_name(
            f"{Path(self.fixture.guide).stem}-goal.md"
        )
        card_cell = ", ".join(f"`{value}`" for value in cards)
        ref_cell = ", ".join(f"`{value}`" for value in refs)
        text = (
            "# Decision register\n\n"
            f"**Goal doc:** `{goal.as_posix()}`\n"
            f"**First guide:** `{self.fixture.guide}`\n"
            "**Parent cycle:** `none — standalone goal`\n\n"
            "| # | Gate / card ref | The exact question | Conservative default held while unanswered | Re-test command | Transfer cards | Target-open refs | Destination | Status |\n"
            "|---|---|---|---|---|---|---|---|---|\n"
            f"| D-01 | transfer of dirty work | Move the replayed dirty work to the follow-up cycle? | Leave it in this cycle | `none` | {card_cell} | {ref_cell} | `{destination}` | {status} |\n"
        )
        path = self.root / self.DECISION
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def _set_gate(self, entry: str = "D-01") -> None:
        path = self.root / self.DECISION
        data = json.loads(self.context.read_text())
        data["terminal_owner"]["operator_gate"] = {
            "schema": "committed-operator-decision-v1",
            "decision": {
                "path": self.DECISION,
                "entry": entry,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            },
        }
        self.context.write_text(json.dumps(data))

    def _commit_decision_before_base(self, capture_name: str) -> None:
        self.fixture.commit()
        (self.root / "docs/cycle-state" / capture_name).write_text(
            "# Admission capture\n\nCommitted after the transfer row.\n"
        )
        self.fixture.commit()
        self.refresh_head()
        self._set_gate()

    def _set_owner_adjudication(self) -> None:
        metadata = json.loads(self.context.read_text())
        _, summary = subject._subject(metadata)
        proof = summary["operator_gate_evidence"]
        self.result["assessment"] = (
            "Fixture only: the committed transfer decision names both dirty cards "
            "and every open target ref; the cycle remains blocked."
        )
        self.result["operator_gate"] = {
            "dirty_cards_match": True,
            "target_open_refs_match": True,
            "destination_is_explicit": True,
            "material_decision_blocks": True,
            "evidence_sha256": subject._digest(round_close.canonical_json(proof)),
            "reason": "The bound answered row transfers the exact replayed sets to its named destination.",
        }

    def test_a_committed_transfer_decision_attests_blocked_material_decision(
        self,
    ) -> None:
        self._set_owner_adjudication()
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual((0, ""), (status, errors))
        result = json.loads(lines[0])
        self.assertEqual(
            ("blocked", "material decision", False),
            (result["state"], result["stop_reason"], result["product_success"]),
        )
        metadata = json.loads(self.context.read_text())
        proof = metadata["protected_dispatch"]["envelope"]["operator_gate_evidence"]
        self.assertIn(self.DECISION, metadata["protected_dispatch"]["source_paths"])
        register = (self.root / self.DECISION).read_text().splitlines(keepends=True)
        self.assertEqual(
            [line for line in register if line.startswith("| D-01 |")],
            [proof["decision_row"]],
        )
        evidence = round_close.canonical_json(proof)
        self.assertEqual(
            1, metadata["protected_dispatch"]["instruction"].count(evidence)
        )
        self.assertEqual(
            1,
            self.output.read_text().count(
                "\n\n## Operator gate evidence\n\n```json\n" + evidence + "```\n"
            ),
        )

    def test_a_transfer_decision_must_name_exactly_the_replayed_dirty_cards(
        self,
    ) -> None:
        self._write_decision_register(cards=self.dirty_cards[:-1])
        self._commit_decision_before_base("card-set-capture.md")
        metadata = json.loads(self.context.read_text())
        with self.assertRaisesRegex(
            ValueError,
            f"exactly replayed dirty cards; missing {self.dirty_cards[-1]}",
        ):
            subject._subject(metadata)

    def test_a_transfer_decision_must_name_exactly_replayed_open_target_refs(
        self,
    ) -> None:
        self._write_decision_register(refs=self.target_open_refs[:-1])
        self._commit_decision_before_base("target-ref-capture.md")
        metadata = json.loads(self.context.read_text())
        with self.assertRaisesRegex(
            ValueError,
            f"exactly replayed open target refs; missing {self.target_open_refs[-1]}",
        ):
            subject._subject(metadata)

    def test_an_uncommitted_transfer_decision_is_refused_by_name(self) -> None:
        self._write_decision_register(destination="docs/audits/edited-after-base.md")
        self._set_gate()
        metadata = json.loads(self.context.read_text())
        with self.assertRaisesRegex(
            ValueError, "transfer decision .* has uncommitted changes"
        ):
            subject._subject(metadata)

    def test_a_transfer_decision_committed_after_expected_base_is_refused_by_name(
        self,
    ) -> None:
        self._write_decision_register(destination="docs/audits/committed-after-base.md")
        self.fixture.commit()
        self._set_gate()
        metadata = json.loads(self.context.read_text())
        with self.assertRaisesRegex(
            ValueError, "transfer decision .* was committed after expected_base"
        ):
            subject._subject(metadata)

    def test_a_transfer_decision_committed_at_expected_base_is_admitted(
        self,
    ) -> None:
        metadata = json.loads(self.context.read_text())
        metadata["terminal_owner"]["expected_base"] = self.row_commit
        machine, summary = subject._subject(metadata)
        self.assertEqual(
            ("blocked", "material decision", self.row_commit),
            (
                machine.phase.value,
                str(machine.terminal_reason),
                summary["operator_gate_evidence"]["expected_base"],
            ),
        )

    def test_a_transfer_row_added_after_expected_base_is_refused_by_name(
        self,
    ) -> None:
        path = self.root / self.DECISION
        text = path.read_text()
        row = next(
            line
            for line in text.splitlines(keepends=True)
            if line.startswith("| D-01 |")
        )
        path.write_text(text + row.replace("| D-01 |", "| D-02 |", 1))
        self.fixture.commit()
        self._set_gate("D-02")
        metadata = json.loads(self.context.read_text())
        with self.assertRaisesRegex(
            ValueError, "transfer decision .*#D-02 was committed after expected_base"
        ):
            subject._subject(metadata)

    def test_the_bound_row_is_the_checked_row_never_a_fenced_copy(self) -> None:
        path = self.root / self.DECISION
        lines = [
            f"> {line}" if line.startswith("|") else line
            for line in path.read_text().splitlines(keepends=True)
        ]
        path.write_text(
            "".join(lines)
            + "\n```text\n| D-01 | quoted copy: keep every card in this cycle | declined |\n```\n"
        )
        self._commit_decision_before_base("fenced-copy-capture.md")
        _, summary = subject._subject(json.loads(self.context.read_text()))
        self.assertEqual(
            [line for line in lines if line.startswith("> | D-01 |")],
            [summary["operator_gate_evidence"]["decision_row"]],
        )

    def test_an_unanswered_transfer_decision_is_refused_by_name(self) -> None:
        self._write_decision_register(status="open")
        self._commit_decision_before_base("unanswered-capture.md")
        with self.assertRaisesRegex(
            ValueError, "transfer decision .* is not an answered row"
        ):
            subject._subject(json.loads(self.context.read_text()))

    def test_a_transfer_decision_of_another_goal_package_is_refused_by_name(
        self,
    ) -> None:
        path = self.root / self.DECISION
        original = path.read_text().splitlines(keepends=True)
        for index, (field, value) in enumerate(
            (
                ("Goal doc", "docs/impl-guides/another-guide-goal.md"),
                ("First guide", "docs/impl-guides/another-guide.md"),
                ("Parent cycle", "docs/impl-guides/another-cycle.md"),
            )
        ):
            with self.subTest(field=field):
                path.write_text(
                    "".join(
                        f"**{field}:** `{value}`\n"
                        if line.startswith(f"**{field}:**")
                        else line
                        for line in original
                    )
                )
                self._commit_decision_before_base(f"package-{index}-capture.md")
                with self.assertRaisesRegex(
                    ValueError, "transfer decision .* is not in this Goal package"
                ):
                    subject._subject(json.loads(self.context.read_text()))

    def test_a_transfer_destination_must_be_another_cycles_markdown_path(
        self,
    ) -> None:
        own = "must move the work to another cycle; .* is this cycle's own artifact"
        for index, (destination, refusal) in enumerate(
            (
                (self.fixture.fixture.SOURCE, own),
                (self.fixture.verification, own),
                ("/tmp/elsewhere.md", "needs one repository-relative destination"),
            )
        ):
            with self.subTest(destination=destination):
                self._write_decision_register(destination=destination)
                self._commit_decision_before_base(f"destination-{index}-capture.md")
                with self.assertRaisesRegex(ValueError, refusal):
                    subject._subject(json.loads(self.context.read_text()))

    def test_a_contradictory_transfer_adjudication_cannot_publish(self) -> None:
        self._set_owner_adjudication()
        self.result["operator_gate"]["dirty_cards_match"] = False
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual(
            (
                1,
                [],
                "round close blocked: terminal owner: missing or contradictory "
                "independent operator gate adjudication\n",
            ),
            (status, lines, errors),
        )
        self.assertFalse(self.output.exists())

    def test_a_transfer_decision_below_the_round_bound_attests_material_decision(
        self,
    ) -> None:
        goal = self.root / "docs/impl-guides/first-guide-goal.md"
        goal.write_text(
            goal.read_text().replace("**Round bound:** 4", "**Round bound:** 10")
        )
        self.fixture.commit()
        self.refresh_head()
        self._set_gate()
        self._set_owner_adjudication()
        status, lines, errors = self.public_claude_terminal()
        self.assertEqual((0, ""), (status, errors))
        result = json.loads(lines[0])
        self.assertEqual(
            ("blocked", "material decision", False, 4, 10),
            (
                result["state"],
                result["stop_reason"],
                result["product_success"],
                result["spent_rounds"],
                result["round_bound"],
            ),
        )


class TerminalOnDemandDispatchTests(unittest.TestCase):
    """OP-01: the Claude terminal owner reads its bound originals on demand.

    A long cycle's originals overflow one native session, so the owner fetches each
    through ``context_packet.py read-source``. The transport is the account-free
    fixture of ``TerminalOwnerTests``, never a live owner.
    """

    admission_record = base.TerminalOwnerTests.admission_record
    bind_context = base.TerminalOwnerTests.bind_context
    dispatch = base.TerminalOwnerTests.dispatch
    codex_fixture = base.TerminalOwnerTests.codex_fixture
    claude_fixture = base.TerminalOwnerTests.claude_fixture
    fixture_gate = base.TerminalOwnerTests.fixture_gate
    setUp = base.TerminalOwnerTests.setUp

    SOURCE = "docs/audits/source.md"

    def launch_claude(self, *, reads=()):
        self.claude_fixture(reads=reads)
        self.real_step = round_close.run_step
        with patch.object(round_close, "run_step", side_effect=self.fixture_gate):
            return subject.launch(self.context)

    def launched(self):
        """The retained context, its one recorded call and the native rows."""
        metadata = json.loads(self.context.read_text())
        call = json.loads((self.records / "calls.json").read_text())[0]
        native = Path(call["launcher"]["native_path"]).read_text().splitlines()
        return metadata, call, [json.loads(line) for line in native]

    @staticmethod
    def bash_rules(call):
        argv = call["launcher"]["argv"]
        rules = argv[argv.index("--allowedTools") + 1 : argv.index("--settings")]
        return [rule.removeprefix("Bash(").removesuffix(")") for rule in rules]

    @staticmethod
    def with_read(rows, command, **flags):
        """The native rows with one more Bash call before the final answer."""
        read = {
            "type": "assistant",
            "message": {
                "role": "assistant",
                "stop_reason": "tool_use",
                "content": [
                    {
                        "type": "tool_use",
                        "name": "Bash",
                        "id": "read-0",
                        "input": {"command": command, **flags},
                    }
                ],
            },
        }
        return [*rows[:-1], read, rows[-1]]

    def test_the_terminal_dispatch_is_the_on_demand_request(self):
        # The launch binds its payload while HEAD is still the admitted base; the
        # collected output then advances HEAD, so the real recomputation is recorded.
        recomputed = []
        real = context_packet.validate_protected_payload

        def recording(request, payload, binding):
            bound = real(request, payload, binding)
            recomputed.append((request["schema"], payload, bound))
            return bound

        with patch.object(
            context_packet, "validate_protected_payload", side_effect=recording
        ):
            self.launch_claude()
        request = json.loads(self.context.read_text())["protected_dispatch"]
        on_demand = context_packet.PROTECTED_ON_DEMAND_REQUEST_SCHEMA
        self.assertEqual(on_demand, request["schema"])
        binding = json.loads(self.context.with_suffix(".binding.json").read_text())
        payload = self.context.with_suffix(".prompt.txt").read_bytes()
        self.assertEqual([(on_demand, payload, binding)], recomputed)
        self.assertEqual(
            request["source_paths"], [row["path"] for row in binding["source_tuple"]]
        )
        self.assertNotEqual(
            subject.BOOTSTRAP_GUIDANCE, subject.ON_DEMAND_BOOTSTRAP_GUIDANCE
        )
        self.assertEqual(
            subject.ON_DEMAND_BOOTSTRAP_GUIDANCE,
            request["envelope"]["bootstrap_guidance"],
        )

    def test_the_claude_owner_may_run_read_source_for_its_bound_originals(self):
        self.launch_claude()
        metadata, call, _ = self.launched()
        request = metadata["protected_dispatch"]
        grants = [rule for rule in self.bash_rules(call) if "read-source" in rule]
        self.assertEqual(2 * len(request["source_paths"]), len(grants))
        command = request["envelope"]["read_source_command"]
        binding = self.context.with_suffix(".binding.json")
        self.assertEqual(
            [
                "--context",
                str(self.context.resolve()),
                "--payload-binding",
                str(binding.resolve()),
            ],
            shlex.split(command)[-4:],
        )
        self.assertEqual(
            [
                rule
                for path in request["source_paths"]
                for rule in (
                    f"{command} --source {path}",
                    f"{command} --source {path} --selector *",
                )
            ],
            grants,
        )

    def test_a_read_source_naming_another_context_binding_or_source_is_refused(self):
        self.launch_claude()
        metadata, call, rows = self.launched()
        binding = call["dispatch_payload_binding"]
        command = metadata["protected_dispatch"]["envelope"]["read_source_command"]
        context = str(self.context.resolve())
        bound = str(self.context.with_suffix(".binding.json").resolve())
        other = str(self.records / "other")
        for name, tail in (
            ("whole original", f" --source {self.SOURCE}"),
            ("ID selector", f" --source {self.SOURCE} --selector OP-01"),
            ("heading selector", f" --source {self.SOURCE} --selector '## Findings'"),
            ("quoted apostrophe", f' --source {self.SOURCE} --selector "## Owner\'s"'),
        ):
            with self.subTest(admitted=name):
                subject._validate_bootstrap(
                    self.with_read(rows, command + tail), metadata, binding
                )
        for name, refused in (
            (
                "another launch context",
                command.replace(context, other + "/context.json")
                + f" --source {self.SOURCE}",
            ),
            (
                "another payload binding",
                command.replace(bound, other + "/binding.json")
                + f" --source {self.SOURCE}",
            ),
            ("an unbound source", f"{command} --source docs/audits/not-bound.md"),
            ("a path outside the root", f"{command} --source ../{self.SOURCE}"),
            ("no source", command),
            ("a second context", f"{command} --source {self.SOURCE} --context {other}"),
            (
                "a command after the selector",
                f"{command} --source {self.SOURCE} --selector 'OP-01'; touch forbidden",
            ),
            (
                "a substitution in the selector",
                f'{command} --source {self.SOURCE} --selector "$(touch forbidden)"',
            ),
            (
                "a chained command",
                f"{command} --source {self.SOURCE} && touch forbidden",
            ),
        ):
            with (
                self.subTest(refused=name),
                self.assertRaisesRegex(ValueError, "exceeded the read-only bootstrap"),
            ):
                subject._validate_bootstrap(
                    self.with_read(rows, refused), metadata, binding
                )
        for flag in ("dangerouslyDisableSandbox", "run_in_background"):
            with (
                self.subTest(refused=flag),
                self.assertRaisesRegex(ValueError, "exceeded the read-only bootstrap"),
            ):
                subject._validate_bootstrap(
                    self.with_read(
                        rows, f"{command} --source {self.SOURCE}", **{flag: True}
                    ),
                    metadata,
                    binding,
                )

    def test_a_bound_read_source_cannot_stand_in_for_the_bootstrap_checks(self):
        self.launch_claude()
        metadata, call, rows = self.launched()
        command = metadata["protected_dispatch"]["envelope"]["read_source_command"]
        only_reads = self.with_read(
            [rows[0], rows[-1]], f"{command} --source {self.SOURCE}"
        )
        with self.assertRaisesRegex(
            ValueError, "lacks successful protocol/source hash"
        ):
            subject._validate_bootstrap(
                only_reads, metadata, call["dispatch_payload_binding"]
            )

    def test_a_native_return_with_bound_read_source_calls_passes_collection(self):
        reads = (
            "{prefix} --source " + self.SOURCE + " --selector '## Findings'",
            "{prefix} --source docs/impl-guides/first-guide-goal.md",
            "{prefix} --source " + self.SOURCE + ' --selector "## Handoff"',
        )
        result = self.launch_claude(reads=reads)
        self.assertEqual(result, subject.collect(self.context))
        self.assertTrue(self.output.exists())
        metadata, call, rows = self.launched()
        command = metadata["protected_dispatch"]["envelope"]["read_source_command"]
        rules = self.bash_rules(call)
        for template in reads:
            run = template.replace("{prefix}", command)
            self.assertTrue(
                run in rules
                or any(
                    rule.endswith(" --selector *") and run.startswith(rule[:-1])
                    for rule in rules
                ),
                run,
            )
        returned = {
            block["tool_use_id"]: block
            for row in rows
            if isinstance(row["message"]["content"], list)
            for block in row["message"]["content"]
            if block["type"] == "tool_result"
        }
        readings = [
            (
                returned[f"read-{number}"]["is_error"],
                json.loads(returned[f"read-{number}"]["content"].splitlines()[0])[
                    "decision"
                ],
            )
            for number in range(len(reads))
        ]
        self.assertEqual(
            [
                (False, "selected-original"),
                (False, "full-read"),
                (False, "selected-original"),
            ],
            readings,
        )

    @unittest.skipUnless(
        sys.platform == "darwin", "native Seatbelt probe requires macOS"
    )
    def test_the_recorded_read_source_starts_inside_its_projected_sandbox(self):
        """v134 CR-01: the fake CLI runs reads unsandboxed, so this runs the recorded
        read under the launch's own `--settings`, projected onto Seatbelt."""
        readings = []
        real = subject.collect

        def read_then_collect(context):
            request = json.loads(context.read_text())["protected_dispatch"]
            argv = json.loads((self.records / "calls.json").read_text())[0]["launcher"][
                "argv"
            ]
            profile = sandbox.TerminalBootstrapSandboxTests._profile(
                json.loads(argv[argv.index("--settings") + 1]),
                Path(self.root).resolve(),
                Path(request["toolkit_root"]),
            )
            command = request["envelope"]["read_source_command"]
            read = subprocess.run(
                ["/usr/bin/sandbox-exec", "-p", profile, "/bin/bash", "--noprofile"]
                + ["--norc", "-c", f"{command} --source {self.SOURCE}"],
                cwd=self.root,
                capture_output=True,
                text=True,
                timeout=60,
                env={**os.environ, "TMPDIR": request["envelope"]["runtime_scratch"]},
            )
            header = read.stdout.splitlines()[:1] if read.returncode == 0 else []
            decisions = [json.loads(line)["decision"] for line in header]
            readings.append((read.returncode, read.stderr, decisions))
            return real(context)

        with patch.object(subject, "collect", side_effect=read_then_collect):
            self.launch_claude()
        self.assertEqual([(0, "", ["full-read"])], readings)

    def test_an_unbound_read_source_call_in_the_native_return_cannot_publish(self):
        with self.assertRaisesRegex(ValueError, "exceeded the read-only bootstrap"):
            self.launch_claude(reads=("{prefix} --source docs/audits/not-bound.md",))
        self.assertFalse(self.output.exists())
        self.assertEqual(self.head, git(self.root, "rev-parse", "HEAD"))

    def test_a_dispatch_without_its_read_source_grant_is_refused_at_collection(self):
        self.launch_claude()
        metadata = json.loads(self.context.read_text())
        del metadata["protected_dispatch"]["envelope"]["read_source_command"]
        self.context.write_text(json.dumps(metadata))
        with self.assertRaisesRegex(ValueError, "read-source grant"):
            subject.collect(self.context)

    def test_a_retained_complete_reads_claude_context_stays_valid(self):
        self.launch_claude()
        metadata, call, rows = self.launched()
        command = metadata["protected_dispatch"]["envelope"]["read_source_command"]
        legacy = json.loads(json.dumps(metadata))
        request = legacy["protected_dispatch"]
        machine, summary = subject._subject(legacy)
        request["schema"] = context_packet.PROTECTED_REQUEST_SCHEMA
        request["instruction"] = subject.instruction(
            machine,
            summary.get("operator_gate_evidence"),
            summary.get("outcome_accounting"),
        )
        del request["envelope"]["read_source_command"]
        request["envelope"]["bootstrap_guidance"] = subject.BOOTSTRAP_GUIDANCE
        subject.validate_context(legacy)
        binding = call["dispatch_payload_binding"]
        subject._validate_bootstrap(rows, legacy, binding)
        with self.assertRaisesRegex(ValueError, "exceeded the read-only bootstrap"):
            subject._validate_bootstrap(
                self.with_read(rows, f"{command} --source {self.SOURCE}"),
                legacy,
                binding,
            )

    def test_the_codex_terminal_keeps_the_complete_reads_dispatch(self):
        self.dispatch()
        request = json.loads(self.context.read_text())["protected_dispatch"]
        self.assertEqual(context_packet.PROTECTED_REQUEST_SCHEMA, request["schema"])
        self.assertIsNone(request["envelope"].get("read_source_command"))


class ReadSourceInterpreterTests(unittest.TestCase):
    """v134 CR-01: the read-source grant names an interpreter its own reads contain.

    A venv's `bin/python3` links to a base interpreter outside the venv, and the
    owner's sandbox denies every read outside `allowRead`, so a linked name never
    starts there (`env: <venv>/bin/python3: Operation not permitted`, exit 126).
    """

    def test_a_linked_interpreter_is_named_by_its_resolved_path(self):
        with tempfile.TemporaryDirectory() as temporary:
            area = Path(temporary).resolve()
            base_python = area / "base/bin/python3.99"
            base_python.parent.mkdir(parents=True)
            base_python.write_bytes(b"")
            venv_python = area / "venv/bin/python3"
            venv_python.parent.mkdir(parents=True)
            venv_python.symlink_to(base_python)
            request = {"toolkit_root": str(area / "toolkit"), "envelope": {}}
            with patch.object(round_close, "_python", return_value=str(venv_python)):
                command = subject._read_source_command(request, area / "context.json")
            request["envelope"]["read_source_command"] = command
            reads = subject._read_source_grant(request)[1]
            self.assertEqual(
                (str(base_python), [str(area / "base")]),
                (
                    shlex.split(command)[7],
                    [read for read in reads if base_python.is_relative_to(read)],
                ),
            )


class ReplanSourceDecisionTerminalTests(unittest.TestCase):
    """v135 CR-01: the owner is shown and bound what `resume` closed after the stop.

    szallas-cr-v5-cycle on 16.12.40: O(7) of a target-IV replan stalled holding its
    Source IV-03, and D-21 then rejected it, which `resume` reads in
    `closed_after_stop` (v126 CR-01). The owner's task still listed IV-03 open beside
    `left(n): []`, said nothing of the decision, and bound no decision report, so
    the protected owner refused. The stop stays the terminal truth; no O(8) is owed.
    """

    admission_record = base.TerminalOwnerTests.admission_record
    bind_context = base.TerminalOwnerTests.bind_context
    claude_fixture = base.TerminalOwnerTests.claude_fixture
    fixture_gate = base.TerminalOwnerTests.fixture_gate
    assert_projected = base.TerminalOwnerTests.assert_projected
    stall = replan_tests.ReplanSourceDecisionAfterStallTests.stall
    decide = replan_tests.ReplanSourceDecisionAfterStallTests.decide
    FRESH = replan_tests.ReplanSourceDecisionAfterStallTests.FRESH
    OUTPUT = "docs/impl-guides/first-guide-ledger-20260923-1200.md"

    def setUp(self) -> None:
        helper = round_tests.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        self.helper = self.fixture = helper
        self.root = helper.root
        self.paths = round_tests.build_replan_history(
            helper,
            bound=8,
            replan_guide=replan_tests.RoundCloseReplanResumeTests.TARGET_IV_REPLAN,
        )
        self.iv = f"{self.paths['v4']}#IV-01"
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.records = Path(scratch.name)
        self.binary, self.context = launch_fixture(self.records)

    def terminal(self, *, decided: bool) -> tuple[dict, dict, list[str]]:
        """Stall at O(7), optionally decide, then launch the fake-CLI Claude owner."""
        self.stall()
        if decided:
            self.decide()
        self.base = git(self.root, "rev-parse", "HEAD")
        self.bind_context(
            self.helper,
            self.admission_record(),
            guide=self.paths["g1"],
            verification=self.paths["v6"],
            reports=sorted(
                path.relative_to(self.root).as_posix()
                for path in self.root.glob("docs/impl-guides/*verify-report*.md")
            ),
            output=self.OUTPUT,
            evidence=self.paths["v6"] + "#IMPL-4 partial",
        )
        self.result["assessment"] = "Fixture only: the stall ended the cycle."
        self.claude_fixture(
            reads=["{prefix} --source " + self.FRESH] if decided else []
        )
        self.real_step = round_close.run_step
        with patch.object(round_close, "run_step", side_effect=self.fixture_gate):
            result = subject.launch(self.context)
        request = json.loads(self.context.read_text())["protected_dispatch"]
        decisions = [
            path
            for path in request["source_paths"]
            if path.startswith("docs/audits/operator-decisions-")
        ]
        return result, request, decisions

    def committed_paths(self, result: dict) -> list[str]:
        return git(
            self.root, "diff-tree", "--no-commit-id", "--name-only", "-r",
            result["ledger_commit"],
        ).split()  # fmt: skip

    def test_the_owner_is_shown_and_bound_the_decision_after_the_stall(self) -> None:
        result, request, decisions = self.terminal(decided=True)
        closures = round_close.canonical_json({self.iv: self.FRESH})
        self.assertEqual(
            ("blocked", "stall", [self.FRESH], 1, [self.OUTPUT]),
            (
                result["state"],
                result["stop_reason"],
                decisions,
                request["instruction"].count(closures),
                self.committed_paths(result),
            ),
        )
        call = json.loads((self.records / "calls.json").read_text())[0]
        native = Path(call["launcher"]["native_path"]).read_text().splitlines()
        read = [
            item
            for row in map(json.loads, native)
            if isinstance(row.get("message", {}).get("content"), list)
            for item in row["message"]["content"]
            if item.get("tool_use_id") == "read-0"
        ]
        self.assertEqual(
            [(False, "full-read")],
            [
                (
                    item["is_error"],
                    json.loads(item["content"].partition("\n")[0])["decision"],
                )
                for item in read
            ],
        )
        ledger = self.output.read_text()
        self.assertEqual(
            closures,
            ledger.partition("\n## Closed after the stop\n\n```json\n")[2].partition(
                "```\n"
            )[0],
        )
        # The target proof stays the handover's at the stop, IV included.
        projection = self.assert_projected(
            result,
            gate_state="blocked (stall)",
            next_action="operator must re-scope or end the work",
        )
        self.assertEqual([self.iv], projection["target_refs_and_counts"]["open_refs"])

    def test_without_a_decision_after_the_stall_the_owner_task_is_unchanged(
        self,
    ) -> None:
        result, request, decisions = self.terminal(decided=False)
        machine, summary = subject._subject(json.loads(self.context.read_text()))
        self.assertEqual(
            ("blocked", "stall", {}, [], [self.OUTPUT], -1),
            (
                result["state"],
                result["stop_reason"],
                summary["closed_after_stop"],
                decisions,
                self.committed_paths(result),
                self.output.read_text().find("\n## Closed after the stop\n"),
            ),
        )
        self.assertEqual(
            subject.instruction(machine, on_demand=True), request["instruction"]
        )
