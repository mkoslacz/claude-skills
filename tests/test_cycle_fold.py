"""Cycle rules and public readings over committed histories."""

from __future__ import annotations

import hashlib
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Callable, Iterator
from contextlib import nullcontext, redirect_stderr
from dataclasses import fields, replace
from functools import partial
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import patch

from tests import test_global_gate_resumption as gates
from tests import test_resume_closures as closures
from tests import test_round_close as base
from tests import test_round_close_effect_branch as effects
from tests.artifact_layout import identity
from tools import cycle_fold, pre_admission_report, round_evidence, wave_driver
from tools import round_close as subject

A, B, C = closures.CARD_A, closures.CARD_B, f"{closures.GUIDE}#IMPL-3"
OP_1, OP_2, OP_3 = closures.OP_1, closures.OP_2, f"{closures.SOURCE}#OP-03"
GUIDE, GOAL, SOURCE = closures.GUIDE, closures.GOAL, closures.SOURCE
OUTCOME, DECISION = closures.SCOPED, closures.DECISION
EFFECT_GUIDE = closures.EFFECT_GUIDE
IV_HEADER = (
    "| ID | Type | Severity | Source | Location | Problem | Recommendation |\n"
    "|---|---|---|---|---|---|---|\n"
)
git = closures.git


class Package(closures.Cycle):
    """`Cycle` with documents a test words differently, read as one state."""

    def __init__(
        self,
        case: unittest.TestCase,
        sources: dict[str, tuple[str, ...]] | None = None,
        edit: Callable[[str, str], str] | None = None,
    ) -> None:
        scratch = tempfile.TemporaryDirectory()
        case.addCleanup(scratch.cleanup)
        self.edit = edit or (lambda path, text: text)
        super().__init__(
            Path(scratch.name).resolve(), sources or {A: (OP_1,), B: (OP_2,)}
        )

    def write(self, path: str, text: str) -> None:
        super().write(path, self.edit(path, text))

    def put(self, path: str, text: str, message: str = "a document") -> str:
        """Commit one document as written; return the commit."""
        super().write(path, text)
        return self.commit(message)

    def text(self, path: str) -> str:
        return (self.root / path).read_text()

    def squash(self, path: str, text: str | None) -> Package:
        """The history as one commit in which ``path`` holds ``text``, or is absent."""
        if text is None:
            (self.root / path).unlink()
        else:
            super().write(path, text)
        git(self.root, "update-ref", "-d", "HEAD")
        self.commit("one squash commit")
        return self

    def move(self, path: str, there: str) -> Package:
        (self.root / there).parent.mkdir(parents=True, exist_ok=True)
        (self.root / path).rename(self.root / there)
        self.commit("move a document")
        return self

    def rework(self, path: str, old: str, new: str) -> str:
        text = self.text(path)
        if old not in text:
            raise AssertionError(f"{path} does not hold {old}")
        return self.put(path, text.replace(old, new, 1), "rework")

    def verify(self, *outcomes_: str, ivs: str = "", guide: str = GUIDE) -> str:
        """One round over every card, with ``ivs`` as rows of its findings table."""
        number = len([row for row in self.rows if "verify-complete" in row]) + 1
        cards = dict(zip(self.sources, outcomes_, strict=True))
        kept, names = self.edit, [row.split("|")[1].strip() for row in ivs.splitlines()]

        def edit(path: str, text: str) -> str:
            if "-verify-report-" in path and ivs:
                text = text.replace(
                    "\n## Card verification\n",
                    f"\n## Findings\n\n{IV_HEADER}{ivs}\n## Card verification\n",
                ).replace("- Scope: ", f"- Scope: {', '.join(names)}, ")
            return kept(path, text)

        self.edit = edit
        report = self.delivery(number, cards, touch=("src/1.py",), guide=guide)
        self.edit = kept
        return report

    def row(
        self,
        *opened: str,
        guide: str = GUIDE,
        terminator: str = "none",
        targets: tuple[str, ...] | None = None,
    ) -> None:
        """Commit the next O(n) of the newest round."""
        rounds = [row for row in self.rows if "verify-complete" in row]
        spent = len(list((self.root / "docs/impl-guides").glob("*-impl-report-*")))
        self.observe(len(self.rows), max(spent, len(rounds) and 1), set(opened), guide)
        if targets is not None:
            row = self.rows[-1]
            cells = row.split(" | ")
            cells[6] = subject._ref_cell(targets)
            self.rows[-1] = " | ".join(cells)
            self.ledger.write_text(self.ledger.read_text().replace(row, self.rows[-1]))
        if terminator != "none":
            self.rows[-1] = self.rows[-1].replace(
                "| none | none |", f"| none | {terminator} |"
            )
            self.ledger.write_text(
                self.ledger.read_text().replace(
                    self.rows[-1].replace(
                        f"| none | {terminator} |", "| none | none |"
                    ),
                    self.rows[-1],
                )
            )
        self.commit(f"O({len(self.rows) - 1})")

    def measure(
        self,
        *achieved: str,
        source: str = SOURCE,
        path: str = OUTCOME,
        owner: str = "closing-outcome",
        mode: str = "closing",
        effect: str = "",
        classification: str = "achieved",
        closing: str | None = None,
    ) -> str:
        """Commit an outcome over ``achieved``; ``effect`` adds an EFF-01 that names it."""
        rows = "".join(
            f"| `{ref}` | {classification} | product marker | absent | present | read |\n"
            for ref in achieved
        )
        findings = (
            ""
            if not effect
            else "\n## Findings\n\n| ID | Class | Severity | Closed finding | Card | "
            "Problem | Recommendation |\n|---|---|---|---|---|---|---|\n"
            f"| EFF-01 | not read | medium | `{effect}` | `{A}` | unread | read it |\n"
        )
        head = git(self.root, "rev-parse", "HEAD")
        scope = "`EFF-01`" if effect else "none"
        self.write(
            path,
            f"# Outcome review\n\n**Source report:** `{source}`\n**Closing report:** "
            f"`{closing or self.head}`\n**Mode:** {mode}\n\n## Measurements\n\n"
            "| Finding | Class | Observable | Value at emission | Value now | Read how |\n"
            f"|---|---|---|---|---|---|\n{rows}{findings}"
            + self.admission(owner, head)
            + closures.handoff(source, "open" if effect else "achieved", scope),
        )
        self.commit("publish an outcome")
        return path

    def reorder(self, *numbers: int) -> None:
        """Commit the ledger with its rows in this order."""
        rows = "\n".join(self.rows)
        self.rework("ledger.md", rows, "\n".join(self.rows[n] for n in numbers))

    def replan(self, source: str, *refs: str, guide: str = EFFECT_GUIDE) -> str:
        """Commit a guide whose one card takes ``refs`` of the report ``source``."""
        cited = ", ".join(f"`{ref}`" for ref in refs)
        self.write(
            guide,
            f"# Implementation guide\n\n{self.package}**Source:** `{source}`\n\n## Cards\n\n"
            f"### IMPL-1: Card 1\n\n**Source:** {cited}\n\n#### Scope\n- Files: "
            "`src/1.py`\n\n" + closures.handoff(source, "planned", cited),
        )
        self.commit("a replan guide")
        return guide

    def rejects(self, ref: str) -> None:
        self.decide(ref, "rejected")
        self.commit(f"reject {ref}")

    def closed_elsewhere(self, outcome: str) -> None:
        """Another cycle's package verifies the card this one left at ``outcome``."""
        for path in (GOAL, GUIDE, closures.IMPL_1, closures.VERIFY_1):
            text = self.text(path).replace("guide", "other")
            text = text.replace(f"| {outcome} |", "| verified |")
            self.write(
                path.replace("guide", "other").replace("impl-others", "impl-guides"),
                text.replace("impl-others", "impl-guides").replace("verifier-1", "o"),
            )
        self.commit("another cycle closes OP-02")

    def finish(self, *, row: bool = True) -> Package:
        """Verify both cards, observe the empty set and measure every finding."""
        self.verify(*("verified" for _ in self.sources))
        if row:
            self.row()
        self.measure(*sorted({ref for refs in self.sources.values() for ref in refs}))
        return self

    def state(self, **options: Any) -> cycle_fold.State:
        return cycle_fold.fold(
            cycle_fold.read(self.root, ledger=self.ledger), GOAL, **options
        )

    def argv(self, command: str = "resume", *extra: str) -> list[str]:
        """The command line a running cycle uses, with the state's own names."""
        state = self.state()
        source = state.head or state.chain.segments[-1].source
        return [
            command,
            *("--root", str(self.root), "--guide", state.guide.path),
            *("--verification", source.path if source else "none"),
            *("--ledger", str(self.ledger), *extra),
        ]

    def resume_(self, *extra: str) -> tuple[int, dict[str, Any], str]:
        status, out, err = base.drive(*self.argv("resume", *extra))
        return status, json.loads(out), err

    def observe_args(self, ledger: Path, number: int, *flags: str) -> tuple[str, ...]:
        name = f"ledger-open-refs-{number - 1}.json"
        (previous,) = (self.root / subject.EVIDENCE_ROOT).glob(f"*/{name}")
        return (
            *("observe", "--root", str(self.root), "--ledger", str(ledger)),
            *("--iter", str(number), "--delivery-round", "1", "--guide", GUIDE),
            *("--phase", "verify-complete", "--round-cost", "1", "--gate", "none"),
            *("--progress", "measured", "--previous", str(previous), *flags),
        )


def named(entries: Any) -> list[str]:
    """The document, ref or check each printed entry starts with."""
    return sorted({folded(entry.partition(": ")[0]) for entry in entries})


def owing(*refs: str) -> tuple[bool, list[str], int]:
    """The verdict of a history without a contradiction that still owes ``refs``."""
    return False, sorted(map(identity, refs)), 0


def folded(text: str) -> str:
    """A text whose paths name the shared root, whichever root holds them."""
    return text.replace("docs/plumbrule/", "docs/")


def verdict(state: cycle_fold.State) -> tuple[bool, list[str], int]:
    """What a rule test asks: complete, what is owed, how many contradictions."""
    return state.complete, named(state.owed), len(state.contradictions)


COMPLETE: tuple[bool, list[str], int] = (True, [], 0)


class CompletionRuleTests(unittest.TestCase):
    """R1 to R6, R14 and R15: what "complete" asks for, one fact at a time."""

    def test_only_an_achieved_row_or_its_effect_measures_a_finding(self) -> None:
        # R1, R1a
        cycle = Package(self, {A: (OP_1,)}).finish()
        self.assertEqual(COMPLETE, verdict(cycle.state()))
        unread = Package(self, {A: (OP_1,)})
        unread.verify("verified")
        unread.row()
        unread.measure(OP_1, classification="not read")
        self.assertEqual(owing(OP_1), verdict(unread.state()))

    def test_a_card_may_cite_a_finding_no_outcome_of_this_cycle_measures(self) -> None:
        # R2 owes the findings of the root sources; the foreign one is closed or not
        # by whoever owns it.
        foreign = "docs/audits/foreign.md"

        def cite(path: str, text: str) -> str:
            if path != GUIDE:
                return text
            text = text.replace(
                f"**Source:** `{OP_1}`", f"**Source:** `{OP_1}`, `{foreign}#OP-01`"
            )
            return text.replace("- Scope: ", f"- Scope: `{foreign}#OP-01`, ")

        cycle = Package(self, {A: (OP_1,)}, cite)
        cycle.put(foreign, base.REPORT.format(name="foreign.md"))
        self.assertEqual(COMPLETE, verdict(cycle.finish().state()))

    def test_an_uncarded_root_finding_is_owed_at_or_above_the_floor(self) -> None:
        # R2, second half
        for severity, expected in (
            ("low", COMPLETE),
            ("medium", owing(OP_3)),
            ("unheard of", owing(OP_3)),
        ):
            with self.subTest(severity=severity):
                state = uncarded(self, severity).state()
                self.assertEqual(expected, verdict(state))
                self.assertEqual(
                    severity == "low", any(identity(OP_3) in n for n in state.notes)
                )

    def test_a_rejection_is_too_late_only_after_the_outcome(self) -> None:
        # R2: the order is one ancestry question about the two first commits.
        early, late = Package(self), Package(self)
        for cycle in (early, late):
            cycle.verify("verified", "blocked")
            cycle.row(OP_2)
        early.rejects(OP_2)
        early.measure(OP_1)
        late.measure(OP_1)
        late.rejects(OP_2)
        self.assertEqual(COMPLETE, verdict(early.state()))
        self.assertEqual(owing(OP_2), verdict(late.state()))

    def test_an_effect_replan_moves_the_head_its_effect_is_measured_at(self) -> None:
        # R3: the root outcome keeps its head, the carded effect asks for the new one.
        cycle = Package(self)
        cycle.verify("verified", "verified")
        cycle.row()
        effect = cycle.measure(effect=OP_1) + "#EFF-01"
        self.assertEqual(owing(OP_2, effect), verdict(cycle.state()))
        first = cycle.head
        cycle.row(effect)
        cycle.replan(OUTCOME, effect)
        cycle.sources = {f"{EFFECT_GUIDE}#IMPL-1": (effect,)}
        cycle.verify("verified", guide=EFFECT_GUIDE)
        cycle.row(guide=EFFECT_GUIDE)
        second = "docs/audits/outcome-review-second-20260101-1700.md"
        # Read at the moved head, OP-02 stays owed; so does the effect nobody read again.
        cycle.measure(OP_2, path=second, owner="second")
        self.assertEqual(owing(OP_2, effect), verdict(cycle.state()))
        third = "docs/audits/outcome-review-third-20260101-1800.md"
        cycle.measure(OP_2, path=third, owner="third", closing=first)
        self.assertEqual(owing(effect), verdict(cycle.state()))
        last = "docs/audits/outcome-review-effect-20260101-1900.md"
        cycle.measure(effect, source=OUTCOME, path=last, owner="effect")
        self.assertEqual(COMPLETE, verdict(cycle.state()))

    def test_every_global_check_of_the_head_must_pass(self) -> None:
        # R4: a check that did not run is owed like one that failed.
        for word, evidence in (
            ("PASS", "exit 0; tests 2/2"),
            ("FAIL", "exit 1; tests 1/2"),
            ("NOT RUN", "exit 1; tests 1/2"),
        ):

            def answer(
                path: str, text: str, word: str = word, evidence: str = evidence
            ) -> str:
                return text.replace(
                    "| full regression | PASS | `python3 -m unittest` exit 0; tests 2/2 |",
                    f"| full regression | {word} | `python3 -m unittest` {evidence} |",
                )

            with self.subTest(word=word):
                cycle = Package(self, {A: (OP_1,)}, answer).finish()
                state = cycle.state()
                owed = [] if word == "PASS" else owing(str(cycle.head), A)[1]
                self.assertEqual((word == "PASS", owed, 0), verdict(state))
                if word != "PASS":
                    resumed = base.succeeds(
                        self,
                        "resume",
                        "--root",
                        str(cycle.root),
                        "--guide",
                        GUIDE,
                        "--verification",
                        str(cycle.head),
                        "--ledger",
                        str(cycle.ledger),
                    )
                    self.assertIn(
                        f"{identity(A)}: its verification did not pass all global checks",
                        resumed["owed"],
                    )
                self.assertEqual(
                    {identity(A)} if word == "PASS" else set(), state.cards.verified
                )

    def test_a_decision_cleans_a_card_and_another_cycles_work_does_not(self) -> None:
        # R5
        cycle = Package(self)
        cycle.verify("verified", "blocked")
        cycle.row(OP_2)
        cycle.measure(OP_1)
        self.assertEqual({identity(B)}, cycle.state().cards.dirty)
        cycle.closed_elsewhere("blocked")
        state = cycle.state()
        self.assertNotIn(OP_2, state.cycle.opened)
        self.assertEqual({identity(B)}, state.cards.dirty)

    def test_a_card_that_fails_again_waits_for_every_iv_that_names_it(self) -> None:
        # R6: the severity floor does not hide a downgrade.
        row = f"| IV-01 | Gap | low | `{A}` | src/1.py | broken again | repair |\n"
        for ivs in ("", row):
            with self.subTest(ivs=ivs):
                cycle = Package(self, {A: (OP_1,)}).finish()
                cycle.verify("failed", ivs=ivs)
                cycle.row(*([f"{cycle.head}#IV-01"] if ivs else []))
                state = cycle.state()
                self.assertFalse(state.complete)
                self.assertEqual({identity(A)}, state.cards.dirty | state.cards.failing)
                if ivs:
                    cycle.rejects(f"{cycle.head}#IV-01")
                    cycle.row()
                    self.assertEqual(frozenset(), cycle.state().cards.dirty)

    def test_a_low_iv_of_a_downgrade_holds_the_cycle(self) -> None:
        # R6: everything is measured again at the new head, so only the IV is left.
        low = f"| IV-01 | Gap | low | `{A}` | src/1.py | broken again | repair |\n"
        cycle = turned(finished(self), ivs=low)
        cycle.measure(OP_1, OP_2, path=SECOND, owner="second")
        state = cycle.state()
        self.assertEqual((False, [], 0), verdict(state))
        self.assertEqual(
            {identity(f"{closures.VERIFY_2}#IV-01")}, {*state.open_targets}
        )

    def test_an_effect_of_any_outcome_kind_stays_open(self) -> None:
        # R15: the retired kind measures nothing, and its effect still counts.
        cycle = Package(self, {A: (OP_1,)}).finish()
        path = "docs/audits/outcome-review-retired-20260101-1700.md"
        cycle.measure(OP_1, path=path, owner="retired", mode="scoped", effect=OP_1)
        self.assertEqual(owing(f"{path}#EFF-01"), verdict(cycle.state()))
        cycle.rejects(f"{path}#EFF-01")
        self.assertEqual(COMPLETE, verdict(cycle.state()))

    def test_an_effect_of_an_outcome_that_closes_nothing_stays_open(self) -> None:
        # R15: a scoped outcome says "none" and names its verification beside it.
        cycle = Package(self, {A: (OP_1,)}).finish()
        path = "docs/audits/outcome-review-scoped-20260101-1700.md"
        closing = f"**Closing report:** `{cycle.head}`"
        cycle.edit = lambda _, text: text.replace(
            closing,
            f"**Verification report:** `{cycle.head}`\n**Closing report:** none — scoped",
        )
        cycle.measure(OP_1, path=path, owner="scoped", mode="scoped", effect=OP_1)
        self.assertEqual(owing(f"{path}#EFF-01"), verdict(cycle.state()))

    def test_a_stop_ends_with_the_next_live_row(self) -> None:
        # R14: an answered gate, a raised bound and a lifted stall, each followed by
        # a row that reads complete.
        for stop in ("operator gate", "round bound", "stall"):
            with self.subTest(stop=stop):
                cycle = Package(self, {A: (OP_1,)})
                cycle.verify("verified")
                cycle.row(terminator=stop)
                cycle.measure(OP_1)
                state = cycle.state()
                self.assertEqual((False, stop), (state.complete, state.stop))
                self.assertEqual(
                    (None, f"settled after a stop: {stop}; nothing is owed"),
                    state.next_step(),
                )
                cycle.row()
                self.assertEqual(COMPLETE, verdict(cycle.state()))

    def test_only_quiet_rows_with_targets_amount_to_a_stall(self) -> None:
        stalled, finished = Package(self), Package(self, {A: (OP_1,)}).finish()
        stalled.verify("verified", "partial")
        stalled.row(OP_2)
        finished.row()
        for _ in range(2):
            stalled.verify("not checked", "partial")
            stalled.row(OP_2)
            finished.row()
        state = stalled.state()
        self.assertEqual(("stall", "blocked"), (state.stop, state.phase))
        self.assertIsNone(state.next_step()[0])
        self.assertEqual(COMPLETE, verdict(finished.state()))

    def test_a_cycle_without_a_later_row_has_no_stop(self) -> None:
        state = Package(self).state()
        self.assertEqual((None, "implement"), (state.stop, state.phase))
        self.assertEqual(owing(GUIDE, A, B, OP_1, OP_2), verdict(state))


def reworded(part: str, old: str, new: str) -> Callable[[str, str], str]:
    """An edit of every document whose path holds ``part``, from its first version."""
    return lambda path, text: text.replace(old, new) if part in path else text


class ConditionTests(unittest.TestCase):
    """One condition of one rule each: without it the history below reads complete, or a
    document nobody can read passes in silence."""

    LOW = f"| IV-01 | Gap | low | `{A}` | src/1.py | broken again | repair |\n"
    OTHER, FOREIGN = "docs/impl-guides/other-guide.md", "docs/audits/foreign.md"
    UNREAD = ("- Next:", "- Then:")

    def reads(self, cycle: Package, **said: Any) -> None:
        """Exactly these facts hold the cycle: a name for each, nothing beside them."""
        state = cycle.state()
        held = {
            "stop": state.stop,
            "owed": named(state.owed),
            "contradictions": named(state.contradictions),
            "ivs": sorted(state.target_ivs),
            "dirty": sorted(state.cards.dirty),
        }
        self.assertFalse(state.complete)
        self.assertEqual(
            {"stop": None, "owed": [], "contradictions": [], "ivs": [], "dirty": []}
            | said,
            held,
        )

    def test_a_check_nobody_can_read_is_owed(self) -> None:
        cycle = finished(self, reworded("-verify-", "full regression", "full tests"))
        self.reads(cycle, owed=owing(closures.VERIFY_1, A, B)[1])

    def test_a_low_iv_the_ledger_took_as_a_target_holds_the_cycle(self) -> None:
        cycle = Package(self)
        cycle.verify("verified", "verified", ivs=self.LOW)
        cycle.row(f"{closures.VERIFY_1}#IV-01")
        cycle.measure(OP_1, OP_2)
        self.reads(cycle, ivs=[identity(f"{closures.VERIFY_1}#IV-01")])

    def test_an_outcome_with_the_run_id_of_its_verification_does_not_count(
        self,
    ) -> None:
        cycle = Package(self)
        cycle.verify("verified", "verified")
        cycle.row()
        cycle.measure(OP_1, OP_2, owner="verifier-1")
        self.reads(cycle, contradictions=[identity(OUTCOME)], owed=owing(OP_1, OP_2)[1])

    def test_a_report_whose_links_name_another_guide_is_a_contradiction(self) -> None:
        cycle = Package(self)
        text = cycle.text(GUIDE).replace("guide-goal.md", "other-goal.md")
        cycle.put(self.OTHER, text.replace(GUIDE, self.OTHER))
        cycle.edit = lambda path, text: (
            text.replace(f"`{GUIDE}`", f"`{self.OTHER}`").replace(
                f"guide:** `{self.OTHER}`", f"guide:** `{GUIDE}`"
            )
            if "-report-" in path
            else text
        )
        reports = [identity(closures.IMPL_1), identity(closures.VERIFY_1)]
        self.reads(cycle.finish(), contradictions=reports)

    def test_the_newest_row_names_a_guide_of_this_package(self) -> None:
        # Nobody but the row says that this readable guide of another Goal was current.
        cycle = Package(self)
        text = cycle.text(GUIDE).replace("guide-goal.md", "other-goal.md")
        cycle.put(self.OTHER, text.replace(GUIDE, self.OTHER))
        cycle.verify("verified", "verified")
        cycle.row(guide=self.OTHER)
        cycle.measure(OP_1, OP_2)
        self.reads(cycle, contradictions=[identity(self.OTHER)])

    def test_a_previous_head_that_is_no_verification_is_a_contradiction(self) -> None:
        cycle = Package(self, edit=reworded("-verify-", "`none`", f"`{self.FOREIGN}`"))
        cycle.put(self.FOREIGN, base.REPORT.format(name="foreign.md"))
        self.reads(cycle.finish(), contradictions=[identity(closures.VERIFY_1)])

    def test_the_row_with_the_highest_number_is_the_newest(self) -> None:
        cycle = finished(self)
        cycle.row(terminator="operator gate")
        cycle.reorder(0, 2, 1)
        self.reads(cycle, stop="operator gate")

    def test_a_dirty_card_holds_the_cycle_whoever_closed_its_finding(self) -> None:
        cycle = Package(self)
        cycle.verify("failed", "verified")
        cycle.row(OP_1)
        cycle.closed_elsewhere("failed")
        cycle.measure(OP_1, OP_2)
        self.reads(cycle, dirty=[identity(A)])

    def test_a_root_source_nobody_can_read_is_named(self) -> None:
        # The ledger still names the findings such a report no longer emits.
        self.reads(
            finished(self, reworded(SOURCE, *self.UNREAD)),
            contradictions=sorted(map(identity, (SOURCE, OP_1, OP_2, A, B))),
        )

    def test_a_goal_without_sources_is_named(self) -> None:
        cycle = finished(self, reworded(GOAL, "**Source reports:**", "**Sources:**"))
        self.reads(cycle, contradictions=[identity(GOAL)])

    def test_an_outcome_nobody_can_read_is_named(self) -> None:
        cycle = finished(self)
        cycle.edit = reworded(SECOND, *self.UNREAD)
        cycle.measure(OP_1, path=SECOND, owner="second", effect=OP_1)
        self.reads(cycle, contradictions=[identity(SECOND)])

    def test_a_guide_nobody_can_read_is_named(self) -> None:
        cycle = finished(self, reworded(GUIDE, *self.UNREAD))
        # No reader finds its cards, so the rows of its reports name nothing either.
        lost = sorted(map(identity, (closures.IMPL_1, closures.VERIFY_1, GUIDE)))
        self.reads(cycle, contradictions=lost, owed=owing(OP_1, OP_2)[1])


class ChainRuleTests(unittest.TestCase):
    """R7 to R10 and R13: what counts, what belongs here, how many rounds it cost."""

    def test_two_contradictions_are_listed_in_one_run_with_the_state(self) -> None:
        cycle = Package(self).finish()
        cycle.put(
            closures.VERIFY_2,
            cycle.text(closures.VERIFY_1).replace(GOAL, "docs/impl-guides/x-goal.md"),
        )
        status, state, _ = cycle.resume_()
        self.assertEqual(
            (1, False, [identity(A), identity(B)]),
            (status, state["cycle_complete"], state["verified"]),
        )
        said = "\n".join(state["contradictions"])
        # The copy names another package (R8) and reuses the run id (R7).
        self.assertLessEqual(2, len(state["contradictions"]))
        self.assertEqual(
            (True, True), (closures.VERIFY_2 in said, "run id" in said or "end" in said)
        )

    def test_an_unread_report_matters_when_its_rows_or_path_name_this_guide(
        self,
    ) -> None:
        # R9: "no rows" is not "unread".
        cycle = Package(self).finish()
        broken = base.REPORT.format(name="old.md").replace(
            "- Scope: `OP-01`", "- Scope: `OP-02`"
        )
        cycle.put("docs/audits/old.md", broken)
        self.assertEqual(COMPLETE, verdict(cycle.state()))
        row = f"\n## Card verification\n| Card | Outcome | Evidence |\n|---|---|---|\n| `{A}` | failed | read |\n"
        cycle.put("docs/audits/old.md", broken + row)
        state = cycle.state()
        self.assertEqual(
            (False, [identity("docs/audits/old.md")]),
            (state.complete, named(state.contradictions)),
        )

    def test_a_terminal_ledger_that_repeats_card_outcomes_is_no_report(self) -> None:
        cycle = Package(self).finish()
        rows = (
            f"## Card outcomes\n\n| Card | Outcome |\n|---|---|\n| `{A}` | verified |\n"
        )
        path = "docs/impl-guides/cycle-ledger-20260101-1800.md"
        cycle.put(
            path, f"# Terminal ledger\n\n**Live register:** `ledger.md`\n\n{rows}"
        )
        self.assertEqual(COMPLETE, verdict(cycle.state()))
        # The same rows in a document that is no register stay a report nobody can read.
        cycle.put(path.replace("ledger", "notes"), f"# Notes\n\n{rows}")
        self.assertEqual(1, len(cycle.state().contradictions))

    def test_an_unstarted_replan_gives_way_only_to_started_work(self) -> None:
        cycle = Package(self)
        cycle.verify("verified", "verified")
        cycle.row()
        effect = cycle.measure(effect=OP_1) + "#EFF-01"
        cycle.row(effect)
        first = cycle.replan(OUTCOME, effect)
        second = cycle.replan(
            OUTCOME, effect, guide=EFFECT_GUIDE.replace(".md", "-again.md")
        )

        def ends() -> int:
            return sum(
                "more than one end" in fault for fault in cycle.state().contradictions
            )

        # Nobody says which of two unstarted guides stands; work on one does, and
        # work on both is two ends again.
        self.assertEqual(1, ends())
        for number, (guide, expected) in enumerate(((second, 0), (first, 1)), 2):
            cycle.sources = {f"{guide}#IMPL-1": (effect,)}
            cycle.head = closures.VERIFY_1
            cycle.delivery(
                number,
                {f"{guide}#IMPL-1": "verified"},
                touch=("src/1.py",),
                guide=guide,
            )
            self.assertEqual(expected, ends())

    def test_a_guide_no_launch_admits_gives_way_to_its_correction(self) -> None:
        # A replan guide names one Source; one that names two can never start.
        cycle = Package(self)
        cycle.verify("verified", "verified")
        cycle.row()
        effect = cycle.measure(effect=OP_1) + "#EFF-01"
        cycle.row(effect)
        cycle.replan(f"{OUTCOME}`, `{GUIDE}", effect)
        alone = cycle.state()
        again = EFFECT_GUIDE.replace(".md", "-again.md")
        cycle.replan(OUTCOME, effect, guide=again)
        corrected = cycle.state()
        self.assertEqual(((), ()), (alone.contradictions, corrected.contradictions))
        self.assertEqual(
            (EFFECT_GUIDE, again),
            tuple(state.chain.segments[-1].guide.path for state in (alone, corrected)),
        )

    def test_reports_of_one_guide_and_feedback_are_one_round(self) -> None:
        # R13, with the figure the first ledger row carries from a predecessor.
        cycle = Package(self).finish()
        self.assertEqual(1, cycle.state().spent)
        cycle.put(closures.IMPL_1.replace("1100", "1105"), cycle.text(closures.IMPL_1))
        cycle.put(
            closures.VERIFY_1.replace("1130", "1140"),
            cycle.text(closures.VERIFY_1)
            .replace("verifier-1", "again")
            .replace(
                "**Previous verification-chain head:** `none`",
                f"**Previous verification-chain head:** `{closures.VERIFY_1}`",
            )
            .replace(
                f"`{closures.IMPL_1}`, `none`",
                f"`{closures.IMPL_1}`, `{closures.VERIFY_1}`",
            ),
        )
        state = cycle.state()
        self.assertEqual((1, 2), (state.spent, len(state.chain.checks)))

    def test_a_reader_adjudication_has_a_finding_and_no_place_in_the_chain(
        self,
    ) -> None:
        # R8 judges card rows, and it has none; its open finding holds the cycle.
        own = "docs/audits/reader-adjudication-20260101-1700.md"
        cycle = Package(self).finish()
        cycle.put(own, adjudication(GUIDE, own))
        helper = base.RoundCloseResumeTests()
        helper.setUp()
        self.addCleanup(helper.doCleanups)
        paths = base.build_replan_history(helper, decision=False)
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            for root, ledger, goal, report, end in (
                (cycle.root, cycle.ledger, GOAL, own, cycle.head),
                (
                    helper.root,
                    helper.ledger,
                    "docs/impl-guides/first-guide-goal.md",
                    paths["adjudication"],
                    paths["v6"],
                ),
            ):
                with self.subTest(report=report):
                    facts = cycle_fold.read(root, ledger=ledger)
                    state = cycle_fold.fold(facts, goal)
                    found = base.identity(f"{report}#IV-01")
                    self.assertEqual((), state.contradictions)
                    self.assertEqual(base.identity(str(end)), state.head.ref)  # type: ignore[union-attr]
                    self.assertIn(found, state.cycle.opened)
                    self.assertEqual({found}, state.historical)


def adjudication(guide: str, path: str) -> str:
    """A reader adjudication: a verification moment and a finding, no card rows."""
    return (
        f"# Reader adjudication\n\n**Source:** `{guide}`, `{closures.VERIFY_1}`\n\n"
        f"## Verification moment\n- **Impl guide:** `{guide}`\n\n## Findings\n\n"
        f"{IV_HEADER}| IV-01 | Probe defect | medium | `{A}` | src/1.py | reader polls "
        "too briefly | poll longer |\n" + closures.handoff(guide, "reviewed", "IV-01")
    )


class History:
    """One committed history and the names a caller would give for it."""

    def __init__(
        self,
        root: Path,
        ledger: Path,
        goal: str,
        *,
        isolated: bool = False,
    ) -> None:
        self.root, self.ledger, self.goal = root, ledger, goal
        self.isolated = isolated

    def patched(self) -> Any:
        """Fixtures without a real admission isolate its reader, as their modules do."""
        if self.isolated:
            return patch.object(subject, "validate_record_bytes", return_value=[])
        return nullcontext()

    def state(self) -> cycle_fold.State:
        return cycle_fold.fold(
            cycle_fold.read(self.root, ledger=self.ledger), self.goal
        )


WRITER_COMMITS = (
    "all present",
    "head does not exist",
    "base does not exist",
    "head does not match",
)


def finished(owner: Any, edit: Callable[[str, str], str] | None = None) -> Package:
    return Package(owner, edit=edit).finish()


def uncarded(owner: Any, severity: str) -> Package:
    """A finished cycle whose source report holds OP-03, which no card cites."""

    def add(path: str, text: str) -> str:
        if path != SOURCE:
            return text
        return text.replace(
            "\n## Handoff", f"| OP-03 | {severity} | uncarded |\n\n## Handoff"
        ).replace("- Scope: OP-01", "- Scope: OP-01, OP-03")

    return Package(owner, {A: (OP_1,)}, add).finish()


def written(owner: Any, case: str) -> Package:
    """A finished cycle whose verification names its writer's commits as ``case`` says."""

    def record(path: str, text: str) -> str:
        if path != closures.VERIFY_1:
            return text

        def commit(tree: str, parent: str) -> str:
            argv = ("commit-tree", f"{tree}^{{tree}}", "-p", parent, "-m", "writer")
            return str(git(cycle.root, *argv))

        top = git(cycle.root, "rev-parse", "HEAD")
        start = git(cycle.root, "rev-parse", "HEAD~1")
        if case == "base does not exist":
            start = lost = commit(start, start)
        head = commit(start if case == "head does not match" else top, start)
        if case == "head does not exist":
            lost = head
        paths = git(cycle.root, "diff", "--name-only", start, top).splitlines()
        if case.endswith("does not exist"):
            (cycle.root / ".git/objects" / lost[:2] / lost[2:]).unlink()
        old = subject.report_preflight.admission_payload(text)[0]
        payload = json.loads(old)
        payload["direct_launch_receipt"]["expected_base"] = top
        payload["admitted_writer_rows"][0] |= {
            "final_head": head,
            "terminal_receipt": {
                "actual_changed_paths": paths,
                "cards": [],
                "collector_status": "normal",
                "expected_base": start,
                "final_head": head,
                "owner": "fixture-writer",
                "schema": "worker-terminal-receipt-v1",
                "terminal_state": "complete",
                "workspace_closeout": "clean",
            },
        }
        return text.replace(old, subject.canonical_json(payload))

    cycle = Package(owner, {A: (OP_1,)})
    cycle.edit = record
    return cycle.finish()


def turned(cycle: Package, *, second: str = "", ivs: str = "", **words: str) -> Package:
    """A second verification of the finished cycle, its text changed by ``words``."""
    kept = cycle.edit

    def edit(path: str, text: str) -> str:
        if path == closures.VERIFY_2:
            for old, new in words.values():  # type: ignore[misc]
                text = text.replace(old, new)
        return kept(path, text)

    cycle.edit = edit
    cycle.verify("failed", second or "verified", ivs=ivs)
    cycle.edit = kept
    return cycle


def shapes(owner: Any) -> dict[str, History]:
    """Every history the two readers are compared on, and every damaged one."""
    found: dict[str, History] = {}

    def add(name: str, cycle: Any, **options: Any) -> None:
        goal = getattr(cycle, "goal", GOAL)
        found[name] = History(cycle.root, cycle.ledger, goal, **options)

    low = f"| IV-01 | Gap | low | `{A}` | src/1.py | broken again | repair |\n"
    add("nothing missing", finished(owner))
    cycle = finished(owner)
    git(cycle.root, "update-ref", "-d", "HEAD")
    cycle.commit("one squash commit")
    add("one squash commit", cycle)
    add(
        "attempt names a wrong feedback report",
        finished(
            owner,
            lambda path, text: (
                text.replace(f"`{GUIDE}`, `none`", f"`{GUIDE}`, `{SOURCE}`")
                if path == closures.IMPL_1
                else text
            ),
        ),
    )
    cycle = finished(owner)
    cycle.put(
        "docs/audits/old.md",
        base.REPORT.format(name="old.md").replace(
            "- Scope: `OP-01`", "- Scope: `OP-02`"
        ),
    )
    cycle.put("docs/audits/idle.md", "# No Handoff\n\nProse only.\n")
    blob = git(cycle.root, "rev-parse", f"HEAD:{SOURCE}")
    subprocess.run(
        [
            "git",
            "-C",
            str(cycle.root),
            "update-index",
            "--add",
            "--cacheinfo",
            f"100644,{blob},".encode() + b"docs/audits/\xff.md",
        ],
        check=True,
    )
    git(cycle.root, "commit", "--quiet", "--message", "an unreadable name")
    add("malformed, inactive and unreadable documents", cycle)
    cycle = finished(owner)
    cycle.row()
    cycle.row()
    add("two more rows after everything closed", cycle)
    for name, rows in (
        ("stop in the newest row", 0),
        ("stop answered by a later row", 1),
    ):
        cycle = Package(owner)
        cycle.verify("verified", "verified")
        cycle.row(terminator="operator gate")
        cycle.measure(OP_1, OP_2)
        for _ in range(rows):
            cycle.row()
        add(name, cycle)
    cycle = Package(owner)
    cycle.verify("verified", "verified")
    cycle.row()
    cycle.measure(OP_1, OP_2, classification="not read")
    add("outcome read nothing", cycle)
    cycle = Package(owner)
    cycle.verify("verified", "partial")
    cycle.row(OP_2)
    add("dirty card", cycle)
    cycle = Package(owner)
    cycle.verify("verified", "partial")
    cycle.row(OP_2)
    cycle.closed_elsewhere("partial")
    add("dirty card, another cycle closed its finding", cycle)
    add("finding below the floor, no card", uncarded(owner, "low"))
    add("finding at the floor, no card", uncarded(owner, "medium"))
    for case in WRITER_COMMITS:
        add(f"writer commits: {case}", written(owner, case))
    cycle = Package(owner)
    cycle.verify("verified", "partial")
    cycle.row(OP_2)
    cycle.verify("not checked", "verified")
    cycle.row()
    cycle.measure(OP_1, OP_2)
    add("repair", cycle)
    cycle = Package(owner)
    cycle.verify("verified", "partial")
    cycle.row(OP_2)
    text = cycle.text(closures.VERIFY_1).replace("| partial |", "| verified |")
    text = text.replace("verifier-1", "again")
    text = text.replace("head:** `none`", f"head:** `{closures.VERIFY_1}`")
    cycle.head = closures.VERIFY_2
    cycle.put(
        closures.VERIFY_2,
        text.replace(
            f"`{closures.IMPL_1}`, `none`",
            f"`{closures.IMPL_1}`, `{closures.VERIFY_1}`",
        ),
    )
    cycle.row()
    cycle.measure(OP_1, OP_2)
    add("re-measurement", cycle)
    add("raised budget", raised(owner, approval=True))
    add("waiting card", waiting(owner, row=True))
    add("verified card fails again, low IV", turned(finished(owner), ivs=low))
    add("verified card fails again, no IV", turned(finished(owner)))
    add(
        "failing report without link fields",
        turned(
            finished(owner),
            source=("**Source:**", "Source"),
            goal=("**Goal doc:**", "Goal"),
            head=("**Previous", "Previous"),
        ),
    )  # type: ignore[arg-type]
    add(
        "failing report nobody can read",
        turned(finished(owner), state=("- State: `verified`\n", "")),
    )  # type: ignore[arg-type]
    add(
        "report with foreign links",
        turned(finished(owner), goal=(GOAL, "docs/impl-guides/x-goal.md")),
    )  # type: ignore[arg-type]
    add(
        "two chain ends",
        turned(
            finished(owner), head=(f"head:** `{closures.VERIFY_1}`", "head:** `none`")
        ),
    )  # type: ignore[arg-type]
    cycle = finished(
        owner,
        lambda path, text: text.replace(
            "full regression | PASS", "full regression | FAIL"
        ).replace("exit 0; tests 2/2", "exit 1; tests 1/2"),
    )
    add("head has a failed global check", cycle)
    own = "docs/audits/reader-adjudication-20260101-1700.md"
    cycle = finished(owner)
    cycle.put(own, adjudication(GUIDE, own))
    # The machine learns of it from the row that observes it.
    cycle.row(f"{own}#IV-01")
    add("reader adjudication of this package", cycle)

    for name, options in (
        ("target-IV replan", {}),
        (
            "reader adjudication of another package",
            {"decision": False, "with_replan_guide": False},
        ),
    ):
        helper = base.RoundCloseResumeTests()
        helper.setUp()
        owner.addCleanup(helper.doCleanups)
        base.build_replan_history(helper, **options)  # type: ignore[arg-type]
        found[name] = History(
            helper.root,
            helper.ledger,
            "docs/impl-guides/first-guide-goal.md",
            isolated=True,
        )
    scratch = tempfile.TemporaryDirectory()
    owner.addCleanup(scratch.cleanup)
    branch = effects.EffectBranchFixture(Path(scratch.name).resolve())
    branch.complete_effect_branch()
    add("EFF replan", branch)
    gate = gates.Chain(owner)
    gate.dix(ivs={})
    act = gate.act("1200", 1)
    gate.observe(act, targets=gate.ops[:-1])
    gate.commit()
    gate.round(2, failed=(), outcomes=dict.fromkeys(gate.cards, "verified"), act=act)
    opened = set(subject.open_refs(gate.root))
    row = base._ledger_row(
        2, 2, "verify", opened, {*gate.ops[:-1]} - opened, set(), gates.GUIDE
    )
    gate.ledger.write_text(
        gate.ledger.read_text().replace("\n\n## A prose", f"\n{row}\n\n## A prose")
    )
    gate.commit()
    found["resumption act"] = History(gate.root, gate.ledger, gates.GOAL, isolated=True)
    return found


def approve(cycle: Package, bound: int) -> str:
    """Commit the operator's approval of one round bound; return its path."""
    path = f"docs/audits/operator-decisions-20260101-180{bound}-bound.md"
    text = base.budget_decision(bound)
    text = text.replace("docs/impl-guides/first-guide-goal.md", GOAL)
    cycle.put(path, text.replace("docs/impl-guides/first-guide.md", GUIDE))
    return path


def raised(owner: Any, *, approval: bool = False, plan: bool = False) -> Package:
    """A finished cycle whose Goal raises its round bound, lawfully or alone."""
    parent = "docs/cycle-state/plan.md"

    def name_plan(path: str, text: str) -> str:
        return text.replace("`none — standalone goal`", f"`{parent}`")

    cycle = Package(owner, edit=name_plan if plan else None)
    if plan:
        package = name_plan(parent, cycle.package)
        cycle.put(parent, f"# Cycle plan\n\n{package}**Round bound:** 3\n")
    cycle.finish()
    if plan:
        cycle.put("ledger.md", name_plan("ledger.md", cycle.text("ledger.md")))
    if approval:
        approve(cycle, 5)
    if plan:
        closures.Cycle.write(
            cycle, parent, cycle.text(parent).replace("bound:** 3", "bound:** 5")
        )
    cycle.rework(GOAL, "**Round bound:** 3", "**Round bound:** 5")
    return cycle


def waiting(owner: Any, *, row: bool, card: bool = True) -> Package:
    """One card verified, one partial and, with ``card``, one that waits for the operator."""
    sources = {A: (OP_1,), B: (OP_2,), C: (OP_3,)}
    if not card:
        del sources[C]
    cycle = Package(
        owner,
        sources,
        lambda path, text: text.replace(
            "### IMPL-3: Card 3\n",
            "### IMPL-3: Card 3\n\n**Decision needed:** which one?\n",
        ),
    )
    cycle.verify("verified", "partial", *(["not checked"] if card else []))
    if row:
        cycle.row(OP_2, *([OP_3] if card else []))
    return cycle


SAME = (
    "verified",
    "dirty",
    "open_target_ivs",
    "open_historical_ivs",
    "open_below_floor_ivs",
    "spent_rounds",
    "round_bound",
    "verification_head",
    "guide_chain",
)


class SameStateTests(unittest.TestCase):
    """The reader and progress over the same committed histories."""

    @classmethod
    def setUpClass(cls) -> None:
        owner = type("Owner", (), {"addCleanup": staticmethod(cls.addClassCleanup)})
        cls.histories = shapes(owner)

    def test_committed_histories_keep_their_recorded_state(self) -> None:
        fixture = Path(__file__).with_name("fixtures") / "cycle-fold-parity.json"
        expected = json.loads(fixture.read_text(encoding="utf-8"))
        for name, values in expected.items():
            history = self.histories[name]
            with self.subTest(history=name), history.patched():
                summary = history.state().summary()
                self.assertEqual(values, [summary[key] for key in SAME])

    def test_decisions_release_only_cards_whose_every_source_is_decided(self) -> None:
        for word in ("discharged", "landed", "rejected"):
            with self.subTest(word=word):
                cycle = Package(self, {A: (OP_1,), B: (OP_2, OP_3)})
                cycle.verify(
                    "verified", "partial" if word == "discharged" else "blocked"
                )
                cycle.row(OP_2, OP_3)
                for decided, ref in enumerate((OP_2, OP_3), 1):
                    if word == "discharged":
                        cycle.discharge(ref, B)
                    else:
                        cycle.decide(ref, word)
                    path = cycle.root / DECISION
                    path.rename(path.with_name(f"operator-decisions-{decided}.md"))
                    cycle.commit(f"decide {ref}")
                    cycle.row(*((OP_3,) if decided == 1 else ()))
                    status, new, err = cycle.resume_()
                    self.assertEqual(0, status, err)
                    remaining = [identity(B)] if decided == 1 else []
                    self.assertEqual(
                        (
                            remaining,
                            [identity(A)],
                            remaining,
                            "verify dirty" if remaining else "verify clean",
                            1,
                        ),
                        (
                            new["dirty"],
                            new["verified"],
                            new["repair_selection"],
                            new["phase"],
                            new["spent_rounds"],
                        ),
                    )

    def test_discharge_leaves_an_unnamed_downgraded_card_in_the_repair(self) -> None:
        fourth = f"{GUIDE}#IMPL-4"
        cycle = Package(
            self, {A: (OP_1, OP_2), B: (OP_2,), C: (OP_2,), fourth: (OP_3,)}
        )
        cycle.verify("verified", "partial", "verified", "partial")
        cycle.row(OP_2, OP_3)

        def remeasure(path: str, text: str) -> str:
            if path != closures.IMPL_2:
                return text
            row = f"| `{C}` | implemented | product change |\n"
            return text.replace(row, "").replace(f", `{C}`", "")

        cycle.edit = remeasure
        row = f"| IV-01 | Gap | low | `{C}` | src/3.py | broken again | repair |\n"
        cycle.verify("not checked", "partial", "failed", "partial", ivs=row)
        iv = f"{cycle.head}#IV-01"
        cycle.row(OP_2, OP_3, iv)
        cycle.discharge(OP_2, A, B)
        cycle.commit("discharge only the named residue")
        cycle.row(OP_3, iv)

        status, new, err = cycle.resume_()
        self.assertEqual(0, status, err)
        self.assertEqual([identity(fourth)], new["dirty"])
        self.assertEqual([identity(C), identity(fourth)], new["repair_selection"])

    def test_a_low_historical_iv_needs_a_target_and_a_decision_closes_it(self) -> None:
        cycle = Package(self)
        cycle.verify("verified", "verified")
        path = "docs/audits/reader-adjudication-20260101-1700.md"
        ref = f"{path}#IV-01"
        cycle.put(path, adjudication(GUIDE, path).replace("| medium |", "| low |"))
        for opened, targets in (((ref,), ()), ((ref,), (ref,)), ((), ())):
            if not opened:
                cycle.rejects(ref)
                status, decided, err = cycle.resume_()
                self.assertEqual(0, status, err)
                self.assertEqual("verify clean", decided["phase"])
            cycle.row(*opened, targets=targets)
            status, new, err = cycle.resume_()
            self.assertEqual(0, status, err)
            self.assertEqual(
                "verify dirty" if targets else "verify clean", new["phase"]
            )
            self.assertEqual(
                [identity(ref)] if targets else [], new["open_historical_ivs"]
            )

    def test_a_carried_low_iv_keeps_its_class_without_a_downgrade(self) -> None:
        cycle = Package(self)
        row = f"| IV-01 | Probe defect | low | `{A}` | src/1.py | reader drift | repair |\n"
        cycle.verify("partial", "verified", ivs=row)
        iv = f"{cycle.head}#IV-01"
        cycle.row(OP_1, iv, targets=(OP_1,))
        cycle.put(
            closures.VERIFY_2,
            second_report(cycle).replace("| partial |", "| verified |"),
        )
        cycle.head = closures.VERIFY_2
        cycle.row(iv, targets=())
        status, new, err = cycle.resume_()
        self.assertEqual(0, status, err)
        self.assertEqual(
            ("verify clean", [identity(iv)], [], 1),
            (
                new["phase"],
                new["open_below_floor_ivs"],
                new["open_target_ivs"],
                new["spent_rounds"],
            ),
        )

    def test_an_iv_a_later_verification_never_names_stays_open(self) -> None:
        for card, severity, shown in (
            ("holistic", "medium", "open_target_ivs"),
            (f"`{A}`", "medium", "open_target_ivs"),
            ("holistic", "low", "open_below_floor_ivs"),
        ):
            with self.subTest(card=card, severity=severity):
                cycle = Package(self)
                plain = cycle.edit
                row = f"| IV-01 | Gap | {severity} | {card} | src/1.py | x | repair |\n"
                cycle.verify("verified", "partial", ivs=row)
                iv = f"{cycle.head}#IV-01"
                due = (iv,) if severity == "medium" else ()
                cycle.row(OP_2, iv, targets=(OP_2, *due))
                cycle.edit = plain
                cycle.verify("verified", "verified")
                self.assertNotIn("IV-01", cycle.text(cycle.head))
                cycle.row(iv, targets=due)
                state = cycle.state()
                self.assertEqual([identity(iv)], cycle.resume_()[1][shown])
                self.assertEqual(shown == "open_target_ivs", bool(state.open_targets))
                self.assertEqual(
                    None if state.open_targets else "outcome", state.next_step()[0]
                )

    def test_visible_parent_plan_owns_only_its_iv_and_effect_findings(self) -> None:
        parent = "docs/cycle-state/plan.md"
        other = "docs/cycle-state/another-plan.md"

        def bind(path: str, text: str) -> str:
            return text.replace("`none — standalone goal`", f"`{parent}`")

        cycle = finished(self, bind)
        cycle.put(
            parent, f"# Cycle plan\n\n{bind(parent, cycle.package)}**Round bound:** 3\n"
        )
        cycle.rework("ledger.md", "`none — standalone goal`", f"`{parent}`")
        owns, outside = set(), set()
        for prefix, field, expected in (
            ("IV", f"**Parent cycle:** `{parent}`", True),
            ("EFF", f"**Parent cycle:** `{parent}`", True),
            ("IV", "\n\n".join([f"**Parent cycle:** `{parent}`"] * 2), True),
            ("OP", f"**Parent cycle:** `{parent}`", False),
            ("IV", f"**Parent cycle:** `{other}`\n**Goal doc:** `{GOAL}`", False),
            ("EFF", f"```md\n**Parent cycle:** `{parent}`\n```", False),
        ):
            path = f"docs/audits/standalone-{len(owns) + len(outside)}.md"
            ref = f"{path}#{prefix}-01"
            cycle.put(
                path,
                f"# Finding\n\n{field}\n\n## Findings\n\n{IV_HEADER}| {prefix}-01 | Gap | medium | holistic | x | y | z |\n\n"
                + closures.handoff("operator", "reviewed", f"{prefix}-01"),
            )
            (owns if expected else outside).add(identity(ref))
        status, resumed, err = cycle.resume_()
        self.assertEqual(0, status, err)
        self.assertEqual(outside, set(resumed["open_outside_cycle"]))
        self.assertEqual(
            owns, set(resumed["open_historical_ivs"]) | set(named(resumed["owed"]))
        )
        self.assertEqual([identity(OUTCOME)], resumed["replayed_outcomes"])

    def test_budget_and_fold_share_the_module_stall_window(self) -> None:
        cycle = Package(self)
        cycle.verify("verified", "verified")
        cycle.row()
        with patch.object(
            subject._phase_contract(), "GLOBAL_STALL_WINDOW", 3, create=True
        ):
            status, new, err = cycle.resume_()
        self.assertEqual(0, status, err)
        self.assertEqual(3, new["stall_window"])

    def observed(self, history: History, guide: str) -> tuple[int, list[str], str]:
        """The next O(n) on a copy: its exit status, its row and its stderr."""
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        root = Path(scratch.name).resolve() / "copy"
        shutil.copytree(history.root, root, symlinks=True)
        ledger = root / history.ledger.resolve().relative_to(history.root.resolve())

        def rows() -> list[list[str]]:
            lines = ledger.read_text().splitlines()
            held = subject._register_rows(lines, subject.LEDGER_HEADER, step="t")[2]
            return [cells for _, cells in held]

        number, last = len(rows()), rows()[-1]
        previous = next(
            (
                path
                for path in (root / subject.EVIDENCE_ROOT).rglob("*.json")
                if "open-refs" in path.name
                and (kept := json.loads(path.read_text()))
                and f"`{kept['digest']}` · {kept['cardinality']}" == last[3]
            ),
            # A hand-written ledger kept no snapshot; its rows list the open set.
            Path(scratch.name) / "previous-open-refs.json",
        )
        if not previous.exists():
            previous.write_text(json.dumps({"refs": re.findall(r"`([^`]+)`", last[6])}))
        status, _, err = base.drive(
            *("observe", "--root", str(root), "--ledger", str(ledger)),
            *("--iter", str(number), "--delivery-round", "0", "--phase", "none"),
            *("--guide", guide, "--round-cost", "1", "--progress", "measured"),
            *("--gate", "none", "--terminator", "success"),
            *("--previous", str(previous)),
        )
        return status, rows()[-1], err

    def test_the_three_commands_agree(self) -> None:
        written_rows = set()
        for name, history in self.histories.items():
            with self.subTest(history=name), history.patched():
                state = history.state()
                source = state.head or state.chain.segments[-1].source
                shared = ("--root", str(history.root), "--guide", state.guide.path)
                ledger = ("--ledger", str(history.ledger))
                _, out, _ = base.drive(
                    "resume",
                    *shared,
                    "--verification",
                    source.path if source else "none",
                    *ledger,
                )
                resumed = json.loads(out)
                shown, printed, _ = base.drive("progress", *shared, "--json")
                progress = json.loads(printed)
                self.assertEqual(
                    (
                        0,
                        len(resumed["verified"]),
                        resumed["spent_rounds"],
                        resumed["round_bound"],
                        resumed["contradictions"],
                    ),
                    (
                        shown,
                        progress["verified"],
                        progress["spent_rounds"],
                        progress["round_bound"],
                        progress["contradictions"],
                    ),
                )
                lines = progress["display"].splitlines()
                (line,) = [x for x in lines if x.startswith("**State:** ")]
                self.assertEqual(
                    [],
                    [
                        entry
                        for entry in resumed["contradictions"]
                        if entry.replace("|", "\\|") not in line
                    ],
                )
                if not state.chain.head_unavailable:
                    self.assertEqual(
                        [f"**Chain head:** `{resumed['verification_head']}`"],
                        [x for x in lines if x.startswith("**Chain head:** ")],
                    )
                status, row, said = self.observed(history, state.guide.path)
                if status:
                    # It writes nothing over contradictions, behind a stall, or over
                    # a tree that differs from HEAD (an unreadable name is one).
                    self.assertTrue(
                        resumed["contradictions"]
                        or resumed["stop_reason"]
                        or git(history.root, "status", "--porcelain", "--", "docs"),
                        said,
                    )
                    continue
                written_rows.add(name)
                targets = set(re.findall(r"`([^`]+)`", row[6]))
                ivs = resumed["open_target_ivs"] + resumed["open_historical_ivs"]
                settled = not (resumed["owed"] or resumed["dirty"] or ivs)
                self.assertEqual(
                    (
                        resumed["historical_rounds"]
                        + resumed["completed_current_rounds"]
                        + state.running,
                        settled,
                        [] if settled else resumed["owed"] or [state.line],
                        set(),
                    ),
                    (
                        int(row[1]),
                        row[11] == "success",
                        [
                            line.partition("success is not written: ")[2]
                            for line in said.splitlines()
                            if "success is not written: " in line
                        ],
                        set(ivs) - targets,
                    ),
                )
                if not state.running:
                    # A row that answers a stop records the phase behind it.
                    self.assertEqual(replace(state, stop=None).phase, row[2])
        self.assertLessEqual(
            {
                "nothing missing",
                "dirty card",
                "repair",
                "writer commits: head does not exist",
            },
            written_rows,
        )

    def test_no_committed_document_makes_the_reading_raise(self) -> None:
        verdicts = {}
        for name, history in self.histories.items():
            with self.subTest(history=name), history.patched():
                state = history.state()
                verdicts[name] = state.complete
                # A state that is not complete always names something.
                self.assertTrue(
                    state.complete
                    or state.stop
                    or state.owed
                    or state.contradictions
                    or state.cards.dirty
                    or state.open_targets
                )
        self.assertEqual(
            {
                "nothing missing",
                "one squash commit",
                "attempt names a wrong feedback report",
                "malformed, inactive and unreadable documents",
                "two more rows after everything closed",
                "stop answered by a later row",
                "finding below the floor, no card",
                "writer commits: all present",
                "writer commits: head does not exist",
                "repair",
                "re-measurement",
                "raised budget",
                "EFF replan",
            },
            {name for name, complete in verdicts.items() if complete},
        )


class LostContentTests(unittest.TestCase):
    """R11 and R12: a changed fact, row or budget line, and every lawful edit."""

    def lawful(self, cycle: Package) -> None:
        self.assertEqual(COMPLETE, verdict(cycle.state()))

    def contradicted(self, cycle: Package, *words: str) -> None:
        status, state, _ = cycle.resume_()
        said = folded("\n".join(state["contradictions"]))
        self.assertEqual(
            (1, []), (status, [word for word in words if folded(word) not in said])
        )

    def test_an_edit_of_what_no_rule_reads_is_lawful(self) -> None:
        cycle = finished(self)
        cycle.rework(
            closures.VERIFY_1,
            "| verified | independently read |",
            "| verified | read once more |",
        )
        cycle.rework(SOURCE, "requirement 01", "requirement one")
        self.lawful(cycle)

    def test_a_changed_fact_is_named_with_its_first_version(self) -> None:
        cycle = finished(self)
        first = git(cycle.root, "log", "--format=%h", "--", closures.VERIFY_1)
        cycle.rework(closures.VERIFY_1, f"| `{B}` | verified |", f"| `{B}` | partial |")
        self.contradicted(cycle, closures.VERIFY_1, first)
        cycle.rework(closures.VERIFY_1, f"| `{B}` | partial |", f"| `{B}` | verified |")
        self.lawful(cycle)

    def test_a_row_changed_and_restored_or_renumbered_by_a_merge_is_lawful(
        self,
    ) -> None:
        cycle = finished(self)
        row = cycle.rows[1]
        cycle.rework("ledger.md", row, row.replace("| measured |", "| reworded |"))
        self.contradicted(cycle, "ledger.md: the row first written as")
        cycle.rework("ledger.md", row.replace("| measured |", "| reworded |"), row)
        self.lawful(cycle)
        git(cycle.root, "checkout", "--quiet", "-b", "side")
        cycle.row()
        side = cycle.rows.pop().replace("| measured |", "| from the side |")
        cycle.rework(
            "ledger.md",
            "| measured | none | none |\n"
            if False
            else cycle.text("ledger.md").splitlines()[-1],
            side,
        )
        side_commit = git(cycle.root, "rev-parse", "HEAD")
        git(cycle.root, "checkout", "--quiet", "-")
        git(cycle.root, "checkout", "--quiet", side_commit + "~2")
        cycle.row()
        text = cycle.text("ledger.md") + side.replace("| 2 |", "| 3 |", 1) + "\n"
        git(
            cycle.root,
            "merge",
            "--quiet",
            "--no-commit",
            "--strategy=ours",
            side_commit,
        )
        cycle.put("ledger.md", text, "a merge renumbers the row")
        self.lawful(cycle)
        # After the merge the new number stands; an ordinary commit moves no row.
        cycle.put("ledger.md", text.replace("| 3 |", "| 4 |", 1), "another number")
        self.contradicted(cycle, "ledger.md: the row first written as | 3 |")

    def test_no_ordinary_commit_renumbers_a_row_or_drops_one_of_two_alike(
        self,
    ) -> None:
        def swapped(first: str, second: str) -> tuple[str, str]:
            return second.replace("| 3 |", "| 2 |", 1), first.replace(
                "| 2 |", "| 3 |", 1
            )

        cycle = finished(self)
        cycle.row()
        cycle.row(terminator="operator gate")
        self.assertEqual("operator gate", cycle.state().stop)
        held, (first, second) = cycle.text("ledger.md"), cycle.rows[-2:]
        text = held.replace(first, "X").replace(second, "Y")
        one, two = swapped(first, second)
        cycle.put("ledger.md", text.replace("X", one).replace("Y", two), "swap them")
        self.contradicted(
            cycle,
            "ledger.md: the row first written as | 2 |",
            "ledger.md: the row first written as | 3 |",
        )
        # O(2) and O(3) differ in nothing but their number.
        cycle = Package(self)
        cycle.verify("verified", "partial")
        cycle.row(OP_2)
        cycle.verify("not checked", "partial")
        cycle.row(OP_2)
        cycle.row(OP_2)
        cycle.delivery(3, {A: "not checked", B: "partial"}, touch=("src/2.py",))
        cycle.row(OP_2)
        self.assertEqual("stall", cycle.state().stop)
        cycle.rework("ledger.md", cycle.rows[2] + "\n", "")
        self.contradicted(cycle, "ledger.md: the row first written as | 2 |")

    def test_a_stage_row_may_go_forward_in_place_and_never_back(self) -> None:
        cycle = finished(self)
        text = cycle.ledger.read_text()
        cycle.ledger.unlink()
        cycle.ledger = cycle.root / "docs/cycle-state/a-ledger-1.md"
        cycle.ledger.parent.mkdir(exist_ok=True)
        cycle.ledger.write_text(text)
        stages = "docs/cycle-state/a-stages-1.md"
        header = subject.STAGE_HEADER + " impl | impl-verify | outcome-review |"
        owed = f"| `{GUIDE}` | **owed** | **owed** | **owed** |"
        done = f"| `{GUIDE}` | done — `one` | **in flight** | **owed** |"
        cycle.put(stages, f"{header}\n|---|---|---|---|\n{owed}\n")
        cycle.rework(stages, owed, done)
        self.lawful(cycle)
        cycle.rework(stages, "done — `one`", "done — `another`")
        self.lawful(cycle)
        cycle.put(stages, f"{header}\n|---|---|---|---|\n{owed}\n{done}\n")
        cycle.rework(stages, "done — `one`", "done — `another`")
        self.contradicted(cycle, f"{stages}: the row first written as")

    def test_a_register_row_answered_in_place_is_lawful(self) -> None:
        cycle = finished(self)
        register = "docs/cycle-state/fixture-decisions-20260101-1100.md"
        cycle.put(
            register,
            "# Register\n\n| ID | Question | Answer |\n|---|---|---|\n| D-1 | which? | open |\n",
        )
        cycle.rework(register, "| open |", "| the first |")
        self.lawful(cycle)

    def test_a_move_between_the_two_roots_is_lawful(self) -> None:
        cycle = finished(self)
        here, there = "docs", "docs/plumbrule"
        if (cycle.root / there).exists():
            here, there = there, here
        (cycle.root / there).mkdir(exist_ok=True)
        for role in ("audits", "impl-guides"):
            git(cycle.root, "mv", f"{here}/{role}", f"{there}/{role}")
        cycle.commit("move the lifecycle roots")
        self.lawful(cycle)

    def test_a_stub_completed_later_is_lawful(self) -> None:
        cycle = Package(self)
        cycle.put(closures.VERIFY_1, f"# Verification\n\nTo be written for {GUIDE}.\n")
        self.lawful(cycle.finish())

    def test_a_deleted_report_added_again_with_its_facts_is_not_lost(self) -> None:
        cycle = finished(self)
        text = cycle.text(closures.VERIFY_1)
        (cycle.root / closures.VERIFY_1).unlink()
        cycle.commit("delete the verification")
        self.contradicted(cycle, closures.VERIFY_1)
        cycle.put(closures.VERIFY_1, text)
        self.lawful(cycle)

    def test_a_bound_is_raised_by_an_approval_or_with_its_plan(self) -> None:
        for options in ({"approval": True}, {"plan": True}):
            with self.subTest(**options):
                cycle = raised(self, **options)
                self.lawful(cycle)
                self.assertEqual(5, cycle.state().bound)
        self.contradicted(raised(self), f"{GOAL}: Round bound became 5")

    def test_a_merge_that_drops_a_failing_report_is_named(self) -> None:
        # Without the full history Git leaves the dropped branch out.
        cycle = finished(self)
        main = git(cycle.root, "rev-parse", "HEAD")
        turned(cycle)
        side = git(cycle.root, "rev-parse", "HEAD")
        git(cycle.root, "checkout", "--quiet", main)
        git(
            cycle.root, "merge", "--quiet", "--strategy=ours", "--message", "ours", side
        )
        cycle.head = closures.VERIFY_1
        self.contradicted(cycle, closures.VERIFY_2, closures.IMPL_2)

    def test_two_branches_that_add_one_path_with_other_facts_disagree(self) -> None:
        cycle = finished(self)
        main = git(cycle.root, "rev-parse", "HEAD")
        turned(cycle)
        side = git(cycle.root, "rev-parse", "HEAD")
        git(cycle.root, "checkout", "--quiet", main)
        cycle.head = closures.VERIFY_1
        cycle.rows = cycle.rows[:2]
        cycle.verify("verified", "verified")
        git(
            cycle.root, "merge", "--quiet", "--strategy=ours", "--message", "ours", side
        )
        self.contradicted(cycle, f"{closures.VERIFY_2}: ")

    def test_a_renamed_ledger_keeps_its_rows_and_an_edited_one_does_not(self) -> None:
        for under_toolkit_root in (False, True):
            with self.subTest(under_toolkit_root=under_toolkit_root):
                cycle = finished(self)
                if under_toolkit_root:
                    self.move_under_toolkit_root(cycle)
                text = cycle.ledger.read_text()
                for name, words in (("first", "measured"), ("second", "edited")):
                    cycle.ledger.unlink()
                    cycle.ledger = cycle.root / f"docs/cycle-state/{name}-ledger.md"
                    cycle.ledger.parent.mkdir(exist_ok=True)
                    cycle.ledger.write_text(
                        text.replace("| measured |", f"| {words} |")
                    )
                    cycle.commit(f"the {name} name of the ledger")
                    if name == "first":
                        self.lawful(cycle)
                self.contradicted(cycle, "docs/cycle-state/first-ledger.md")

    def test_a_ledger_copied_before_its_old_name_goes_is_lawful(self) -> None:
        first, second = (f"docs/cycle-state/{name}-ledger.md" for name in "ab")
        cycle = finished(self).move("ledger.md", first)
        cycle.put(second, cycle.text(first))
        (cycle.root / first).unlink()
        cycle.commit("drop the old name")
        cycle.ledger = cycle.root / second
        self.lawful(cycle)

    @staticmethod
    def move_under_toolkit_root(cycle: Package) -> None:
        """The same history as one commit whose documents live and are named there."""
        for path in cycle.root.rglob("*.md"):
            text = path.read_text()
            path.unlink()
            name = path.relative_to(cycle.root).as_posix()
            for root in ("docs/audits/", "docs/impl-guides/"):
                moved = f"docs/plumbrule/{root.split('/')[-2]}/"
                name, text = name.replace(root, moved), text.replace(root, moved)
            closures.Cycle.write(cycle, name, text)
        git(cycle.root, "update-ref", "-d", "HEAD")
        cycle.commit("one squash commit under the toolkit root")

    def test_the_row_rule_reads_first_writes_only(self) -> None:
        one, two, other = ("1", ("a",)), ("2", ("b",)), ("1", ("x",))
        late, moved = ("2", ("c",)), ("3", ("b",))
        for name, versions, expected in (
            (
                "append",
                [([[]], [one], False), ([[one]], [one, two], False)],
                [one, two],
            ),
            ("rewrite", [([[]], [one], False), ([[one]], [other], False)], [one]),
            (
                "restore",
                [
                    ([[]], [one], False),
                    ([[one]], [other], False),
                    ([[other]], [one], False),
                ],
                [one],
            ),
            (
                "renumbering merge",
                [
                    ([[]], [one], False),
                    ([[one]], [one, two], False),
                    ([[one, two], [one, late]], [one, late, moved], True),
                ],
                [one, moved],
            ),
            (
                "renumbering merge, then the old number again",
                [
                    ([[]], [two], False),
                    ([[two], [late]], [late, moved], True),
                    ([[late, moved]], [two, late], False),
                ],
                [moved],
            ),
            (
                "the same change without a merge",
                [([[]], [one, two], False), ([[one, two]], [one, late, moved], False)],
                [one, two, moved],
            ),
            (
                "equal cells under two numbers",
                [([[]], [one, ("2", ("a",))], False), ([[one]], [one], False)],
                [one, ("2", ("a",))],
            ),
        ):
            with self.subTest(name):
                self.assertEqual(expected, cycle_fold.first_written(versions))

    def test_one_read_starts_one_log_and_one_history_batch(self) -> None:
        counts = []
        for extra in (0, 4):
            cycle = finished(self)
            for number in range(extra):
                cycle.rework(SOURCE, "# Source", f"# Source {number}")
            with patch.object(subprocess, "run", wraps=subprocess.run) as run:
                cycle_fold.read(cycle.root, ledger=cycle.ledger)
            calls = [
                [str(part) for part in call.args[0]] for call in run.call_args_list
            ]
            counts.append(
                (
                    sum("log" in argv for argv in calls),
                    sum("cat-file" in argv for argv in calls),
                )
            )
        self.assertEqual([(1, 1), (1, 1)], counts)

    def test_a_shallow_clone_is_refused_and_the_guard_still_reads_it(self) -> None:
        cycle = finished(self)
        shallow = cycle.root.parent / f"{cycle.root.name}-shallow"
        self.addCleanup(subprocess.run, ["rm", "-rf", str(shallow)], check=True)
        subprocess.run(
            [
                "git",
                "clone",
                "--quiet",
                "--depth",
                "1",
                f"file://{cycle.root}",
                str(shallow),
            ],
            check=True,
        )
        with self.assertRaisesRegex(subject.RoundCloseError, "shallow"):
            cycle_fold.read(shallow, ledger=shallow / "ledger.md")
        self.assertEqual(frozenset(), frozenset(subject.open_refs(shallow)))


SECOND = "docs/audits/outcome-review-second-20260101-1700.md"
ADJUDICATION = "docs/audits/reader-adjudication-20260101-1700.md"
ROOT_2 = "docs/audits/second-source.md"
#: Lines a later commit may add; together with the lines a document holds they reach
#: every field of `Record`.
ADDED = (
    "**Mode:** scoped",
    f"**Closing report:** `{closures.VERIFY_2}`",
    f"**Previous verification-chain head:** `{SOURCE}`",
    f"**Implementation report:** `{closures.IMPL_2}`",
    "**Severity floor:** low",
    "**Global-gate resumption:** `docs/audits/operator-decisions-1.md#RESUME-01`",
    f"## Superseded report\n\nThis report supersedes `{closures.IMPL_1}` for the same "
    "delivery round and attempted card subset.",
    f"## Carried target IVs\n\n| Finding | Card |\n|---|---|\n| `{ADJUDICATION}#IV-01` | `{A}` |",
    "## Resolved prior IVs\n\n| Finding | Cards | Evidence |\n|---|---|---|\n"
    f"| `{ADJUDICATION}#IV-01` | `{A}` | read |",
    f"**Measurement repair supplement:** `{SOURCE}`",
    "## Repair measurement verification\n\n| Adjudication | Outcome | Evidence |\n"
    f"|---|---|---|\n| `{ADJUDICATION}#IV-01` | checked | read |",
    "**Global-gate resumption:** `docs/audits/operator-decisions-1.md#RESUME-01`\n\n"
    "**Delivery round:** 2 of 3",
    "## Finding decisions\n\n| Finding | Decision | Confirmed by | Reason | Revisit "
    f"when |\n|---|---|---|---|---|\n| `{OP_1}` | rejected | operator | none | never |",
    f"## Measurements\n\n| Finding | Class |\n|---|---|\n| `{OP_1}` | achieved |",
)


def two_roots(owner: Any) -> Package:
    """A cycle whose Goal names two roots, the second with an uncarded finding."""

    def name_both(path: str, text: str) -> str:
        return text.replace(
            f"**Source reports:** `{SOURCE}`",
            f"**Source reports:** `{SOURCE}`, `{ROOT_2}`",
        )

    cycle = Package(owner, {A: (OP_1,)}, name_both)
    cycle.put(ROOT_2, base.REPORT.format(name="second-source.md"))
    return cycle.finish()


def unread_effect(owner: Any) -> Package:
    """An effect replan whose verified effect no outcome has read again."""
    cycle = Package(owner)
    cycle.verify("verified", "verified")
    cycle.row()
    effect = cycle.measure(OP_2, effect=OP_1) + "#EFF-01"
    cycle.row(effect)
    cycle.replan(OUTCOME, effect)
    cycle.sources = {f"{EFFECT_GUIDE}#IMPL-1": (effect,)}
    cycle.verify("verified", guide=EFFECT_GUIDE)
    cycle.row(guide=EFFECT_GUIDE)
    return cycle


class PlacingTests(unittest.TestCase):
    """R11: the first active version of a document says where it belongs, so no later
    rewrite of a field the fold reads takes open work out of its cycle."""

    def rewritten(self, cycle: Package, path: str, text: str) -> cycle_fold.State:
        """The state after one later commit of ``text``, which is then taken back."""
        cycle.put(path, text)
        try:
            return cycle_fold.fold(cycle_fold.read(cycle.root), GOAL)
        finally:
            git(cycle.root, "reset", "--quiet", "--hard", "HEAD~1")

    def held(self, before: cycle_fold.State, after: cycle_fold.State) -> None:
        """The rewrite is named, or it changed nothing; it never completes a cycle."""
        self.assertFalse(after.complete)
        if not after.contradictions:
            self.assertEqual(before.summary(), after.summary())

    @staticmethod
    def edits(text: str) -> Iterator[str]:
        lines = text.splitlines()
        for number, line in enumerate(lines):
            others = (
                [],
                [re.sub(r"`[^`]+`", "none", line)],
                [line.replace(".md", "-x.md")],
                [re.sub("verified|failed|open|achieved|not read", "partial", line)],
                [line.replace("| low |", "| medium |").replace("PASS", "FAIL")],
                [re.sub(r"(\| low \|) `[^`]+`", r"\1 holistic", line)],
            )
            for other in others:
                yield "\n".join([*lines[:number], *other, *lines[number + 1 :], ""])
        for line in ADDED:
            yield text.replace("\n\n", f"\n\n{line}\n\n", 1)

    def test_a_rewritten_field_never_completes_an_open_cycle(self) -> None:
        low = f"| IV-01 | Gap | low | `{A}` | src/1.py | broken again | repair |\n"
        effect = finished(self)
        effect.measure(OP_1, path=SECOND, owner="second", effect=OP_1)
        judged = finished(self)
        judged.put(ADJUDICATION, adjudication(GUIDE, ADJUDICATION))
        failing = turned(finished(self), ivs=low)
        replan = unread_effect(self)
        reached = set()
        for cycle, path in (
            (effect, SECOND),
            (judged, ADJUDICATION),
            (failing, closures.VERIFY_2),
            (failing, closures.IMPL_2),
            (replan, GUIDE),
            (replan, EFFECT_GUIDE),
        ):
            text, seen = cycle.text(path), set()
            before = cycle_fold.fold(cycle_fold.read(cycle.root), GOAL)
            self.assertFalse(before.complete)
            first = cycle_fold._record(path, text)
            for other in self.edits(text):
                record = cycle_fold._record(path, other)
                moved = {
                    item.name
                    for item in fields(cycle_fold.Record)
                    if getattr(first, item.name) != getattr(record, item.name)
                }
                if moved <= seen:
                    continue
                seen |= moved
                with self.subTest(path=path, fields=sorted(moved)):
                    self.held(before, self.rewritten(cycle, path, other))
            for name, other in (
                ("no Handoff", text.replace("## Handoff", "## Notes")),
                ("a note", "# A note\n"),
            ):
                with self.subTest(path=path, rewrite=name):
                    self.held(before, self.rewritten(cycle, path, other))
            reached |= seen
        self.assertLessEqual({"corrections", "holistic", "round_after_act"}, reached)
        # A field added to the record needs a rewrite here that reaches it.
        self.assertEqual({item.name for item in fields(cycle_fold.Record)}, reached)

    def test_a_rewritten_goal_field_never_completes_an_open_cycle(self) -> None:
        cycle = two_roots(self)
        text, asked = cycle.text(GOAL), set()

        def recorded(name: str) -> Any:
            read = getattr(subject, name)

            def reader(said: str, label: str = "Source") -> Any:
                if said.startswith("# Goal"):
                    asked.add(label)
                return read(said, label)

            return patch.object(subject, name, reader)

        with (
            recorded("_visible_fields"),
            recorded("_metadata_field"),
            recorded("source_field"),
        ):
            before = cycle_fold.fold(cycle_fold.read(cycle.root), GOAL)
        self.assertEqual(owing(f"{ROOT_2}#OP-01"), verdict(before))
        self.assertIn("Source reports", asked)
        for label in sorted(asked):
            line = next(
                (x for x in text.splitlines() if x.startswith(f"**{label}:**")), ""
            )
            for name, other in (
                ("no line", text.replace(f"{line}\n", "", 1) if line else text + "x"),
                (
                    "another value",
                    text.replace(line, f"**{label}:** `{SOURCE}`")
                    if line
                    else text.replace("# Goal\n", f"# Goal\n\n**{label}:** 9\n"),
                ),
                ("a doubled line", text.replace(line, f"{line}\n{line}")),
            ):
                if other == text:
                    continue
                with self.subTest(label=label, rewrite=name):
                    self.held(before, self.rewritten(cycle, GOAL, other))

    def test_a_root_added_later_only_adds_work(self) -> None:
        cycle = finished(self)
        cycle.put(ROOT_2, base.REPORT.format(name="second-source.md"))
        named_ = f"**Source reports:** `{SOURCE}`"
        cycle.rework(GOAL, named_, f"{named_}, `{ROOT_2}`")
        self.assertEqual(owing(f"{ROOT_2}#OP-01"), verdict(cycle.state()))
        cycle.rework(GOAL, f"{named_}, `{ROOT_2}`", named_)
        state = cycle.state()
        self.assertEqual((1, True), (len(state.contradictions), bool(state.owed)))

    def test_a_ledger_nobody_names_is_the_one_its_first_version_was(self) -> None:
        cycle = Package(self, {A: (OP_1,)})
        cycle.verify("verified")
        cycle.measure(OP_1)
        cycle.row(terminator="operator gate")
        before = cycle_fold.fold(cycle_fold.read(cycle.root), GOAL)
        self.assertEqual(
            (True, "operator gate", ()),
            (before.settled, before.stop, before.contradictions),
        )
        text = cycle.text("ledger.md")
        plan = "**Cycle plan:** `none — standalone goal`"
        for name, other in (
            ("another plan", text.replace("none — standalone goal", GOAL)),
            ("no plan", text.replace(plan, "")),
            ("no heading", text.replace("# Iteration ledger", "")),
            ("another column", text.replace("Terminator", "Ending")),
        ):
            with self.subTest(name):
                self.held(before, self.rewritten(cycle, "ledger.md", other))
        (cycle.root / "ledger.md").unlink()
        cycle.commit("lose the ledger")
        lost = cycle_fold.fold(cycle_fold.read(cycle.root), GOAL)
        self.assertEqual(["ledger.md"], named(lost.contradictions))

    def test_another_cycles_rewritten_report_closes_nothing_here(self) -> None:
        cycle = uncarded(self, "medium")
        other = GUIDE.replace("guide.md", "other.md")
        cycle.closed_elsewhere("verified")
        cycle.put(
            other.replace(".md", "-late.md"),
            cycle.text(other).replace(OP_1, OP_3),
        )
        report = closures.VERIFY_1.replace("guide-verify", "late-verify")
        text = cycle.text(closures.VERIFY_1).replace(
            GUIDE, other.replace(".md", "-late.md")
        )
        cycle.put(report, text.replace("| verified |", "| partial |"))
        self.assertIn(identity(OP_3), cycle.state().cycle.opened)
        cycle.put(report, text)
        state = cycle.state()
        self.assertEqual(
            (False, [identity(OP_3)]), (state.complete, named(state.contradictions))
        )

    def test_a_rewritten_resumption_act_is_named(self) -> None:
        chain = gates.Chain(self)
        chain.dix(ivs={})
        act = chain.act("1200", 1)
        chain.observe(act, targets=chain.ops[:-1])
        chain.commit()
        chain.round(
            2, failed=(), outcomes=dict.fromkeys(chain.cards, "verified"), act=act
        )
        path = chain.root / act.partition("#")[0]
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            facts = cycle_fold.read(chain.root, ledger=chain.ledger)
            self.assertEqual((), cycle_fold.fold(facts, gates.GOAL).contradictions)
            path.write_text(path.read_text().replace("## RESUME-01", "## Resume"))
            chain.commit()
            facts = cycle_fold.read(chain.root, ledger=chain.ledger)
            state = cycle_fold.fold(facts, gates.GOAL)
        self.assertIn(folded(act), named(state.contradictions))
        self.assertEqual(
            [folded(act)],
            [folded(found.decision) for found in state.cycle.acts.values()],
        )


def downgraded(owner: Any) -> Package:
    """A finished cycle whose later verification fails a card and emits an open IV."""
    iv = f"| IV-01 | Gap | medium | `{A}` | src/1.py | broken again | repair |\n"
    return turned(finished(owner), ivs=iv)


def effected(owner: Any) -> Package:
    """A finished cycle whose second outcome emits an open effect."""
    cycle = Package(owner, {A: (OP_1,)}).finish()
    cycle.measure(OP_1, path=SECOND, owner="second", effect=OP_1)
    return cycle


def adjudicated(owner: Any) -> Package:
    cycle = finished(owner)
    cycle.put(ADJUDICATION, adjudication(GUIDE, ADJUDICATION))
    return cycle


class LostReferenceTests(unittest.TestCase):
    """Nothing lost, nothing misplaced: what the newest row, its snapshot and the
    documents of a cycle name stands at HEAD where a reader opens it."""

    def lost(self, cycle: Package, *names: str) -> None:
        status, state, _ = cycle.resume_()
        self.assertEqual((1, False), (status, state["cycle_complete"]))
        self.assertLessEqual({*map(identity, names)}, {*named(state["contradictions"])})

    def test_a_finding_the_ledger_names_is_emitted_at_head(self) -> None:
        # One squash commit: no history shows that the report was ever there.
        for build, report, finding in (
            (downgraded, closures.VERIFY_2, f"{closures.VERIFY_2}#IV-01"),
            (effected, SECOND, f"{SECOND}#EFF-01"),
            (adjudicated, ADJUDICATION, f"{ADJUDICATION}#IV-01"),
        ):
            for kept in ("the row and its snapshot", "the row", "the snapshot"):
                with self.subTest(finding=finding, names=kept):
                    cycle = build(self)
                    cycle.row(finding)
                    if kept == "the row":
                        self.snapshot(cycle).unlink()
                    if kept == "the snapshot":
                        row = cycle.rows[-1]
                        cycle.ledger.write_text(
                            cycle.text("ledger.md").replace(
                                row, row.replace(f"`{finding}`", "**empty**")
                            )
                        )
                    cycle.squash(report, None)
                    self.lost(cycle, finding)

    @staticmethod
    def snapshot(cycle: Package) -> Path:
        name = f"ledger-open-refs-{len(cycle.rows) - 1}.json"
        (path,) = (cycle.root / subject.EVIDENCE_ROOT).glob(f"*/{name}")
        return path

    def test_a_document_a_finished_stage_names_stands_at_head(self) -> None:
        cycle = finished(self)
        ledger = cycle.move("ledger.md", "docs/cycle-state/a-ledger-1.md")
        cycle.ledger = cycle.root / "docs/cycle-state/a-ledger-1.md"
        cells = [f"done — `{path}`" for path in (closures.IMPL_1, closures.VERIFY_1)]
        row = f"| `{GUIDE}` | {' | '.join(cells)} | done — `{SECOND}` | none |"
        ledger.measure(OP_1, path=SECOND, owner="second", effect=OP_1)
        cycle.put(
            "docs/cycle-state/a-stages-1.md",
            "# Stage table\n\n**Cycle plan:** `none — standalone goal`\n\n"
            f"{subject.STAGE_TABLE}\n{row}\n",
        )
        self.assertEqual((), cycle.state().contradictions)
        self.lost(cycle.squash(SECOND, None), SECOND)

    def test_a_lost_closing_report_is_named_as_what_to_restore(self) -> None:
        # The common outcome: no effect, and its Goal is not named.
        cycle = finished(self).squash(closures.VERIFY_1, None)
        cycle.head = None
        self.lost(cycle, closures.VERIFY_1)
        self.assertNotIn("independent verification", cycle.state().next_step()[1])

    def test_a_snapshot_keeps_the_name_its_ledger_had(self) -> None:
        cycle = finished(self)
        cycle.move("ledger.md", "docs/cycle-state/ledger.md")
        path = self.snapshot(cycle).relative_to(cycle.root).as_posix()
        cycle.move("docs/cycle-state/ledger.md", "docs/cycle-state/renamed-ledger.md")
        cycle.ledger = cycle.root / "docs/cycle-state/renamed-ledger.md"
        state = cycle.state()
        self.assertEqual((COMPLETE, ()), (verdict(state), state.gaps))
        (cycle.root / path).unlink()
        cycle.commit("drop the snapshot")
        self.assertIn(identity(path), named(cycle.state().contradictions))

    def said(self, cycle: Package, path: str) -> list[str]:
        """The gap lines that start with ``path``, as `resume` and `progress` print them."""
        status, state, _ = cycle.resume_()
        self.assertEqual(0, status)
        lines = [gap for gap in state["gaps"] if gap.startswith(f"{path}: ")]
        shown = subject.render_progress(cycle.root, GUIDE)
        for gap in lines:
            self.assertIn(gap, json.dumps(shown, ensure_ascii=False))
        return lines

    def test_another_packages_lost_report_is_named_as_what_to_restore(self) -> None:
        """A snapshot holds the open findings of the whole repository."""
        other = "docs/audits/other-report.md"
        cycle = Package(self)
        cycle.put(other, cycle.text(SOURCE).replace(SOURCE, other))
        cycle.verify("verified", "verified")
        cycle.row(f"{other}#OP-01", f"{other}#OP-02")
        cycle.measure(OP_1, OP_2)
        # Nobody of this cycle takes them as targets, and the next row is quiet.
        cycle.rework("ledger.md", cycle.rows[-1], cycle.rows[-1].replace(other, SOURCE))
        self.assertIn(identity(f"{other}#OP-01"), cycle.state().cycle.opened)
        (cycle.root / other).unlink()
        git(cycle.root, "update-ref", "-d", "HEAD")
        cycle.commit("one squash commit")
        lost = [f"{other}#OP-01", f"{other}#OP-02"]
        said = [x for x in cycle.state().contradictions if "open-refs-1" in x]
        self.assertEqual(sorted(map(identity, lost)), named(said))
        self.assertTrue(all("restore the report that does" in entry for entry in said))

    def test_a_retained_snapshot_head_lost_is_named(self) -> None:
        cycle = finished(self)
        there = self.snapshot(cycle).relative_to(cycle.root).as_posix()
        # The other shared root holds it too: nothing is lost.
        moved = there.replace("docs/", "docs/plumbrule/", 1)
        cycle.move(there, moved)
        self.assertEqual(COMPLETE, verdict(cycle.state()))
        (cycle.root / moved).unlink()
        cycle.commit("drop the snapshot")
        status, state, _ = cycle.resume_()
        self.assertEqual(
            (1, False, [moved]),
            (
                status,
                state["cycle_complete"],
                [entry.partition(": ")[0] for entry in state["contradictions"]],
            ),
        )

    def test_a_snapshot_no_commit_held_is_said_beside_complete(self) -> None:
        # One squash commit: the newest row never had a snapshot in this history.
        cycle = finished(self)
        path = self.snapshot(cycle).relative_to(cycle.root).as_posix()
        self.assertEqual([], self.said(cycle, path))
        cycle.squash(path, None)
        self.assertEqual(COMPLETE, verdict(cycle.state()))
        self.assertEqual(1, len(self.said(cycle, path)))

    def test_a_snapshot_no_commit_held_changes_no_route(self) -> None:
        cycle = Package(self)
        cycle.verify("verified", "partial")
        cycle.row(OP_2)
        path = self.snapshot(cycle).relative_to(cycle.root).as_posix()
        routed = ("cycle_complete", "next_action", "next_attempt", "owed")
        before = cycle.resume_()[1]
        git(cycle.root, "reset", "--quiet", "--soft", "HEAD~1")
        (cycle.root / path).unlink()
        cycle.commit("the row without its snapshot")
        after = cycle.resume_()[1]
        self.assertEqual(
            [before[key] for key in routed], [after[key] for key in routed]
        )
        self.assertEqual(1, len(self.said(cycle, path)))

    def test_a_row_its_snapshot_outlived_is_named(self) -> None:
        # The newest row holds a stop; without it the cycle would read complete.
        for name, edit in (
            ("cut", lambda row: ""),
            ("commented", lambda row: f"<!-- {row} -->"),
            ("quoted", lambda row: f"> {row}"),
            ("indented", lambda row: f"    {row}"),
        ):
            with self.subTest(name):
                cycle = finished(self)
                cycle.row(terminator="operator gate")
                row = cycle.rows[-1]
                text = cycle.text("ledger.md").replace(row, edit(row))
                self.lost(cycle.squash("ledger.md", text), "ledger.md")

    def test_the_current_guide_of_the_newest_row_belongs_to_the_chain(self) -> None:
        cycle = unread_effect(self)
        goal = f"**Goal doc:** `{GOAL}`\n"
        cycle.squash(EFFECT_GUIDE, cycle.text(EFFECT_GUIDE).replace(goal, ""))
        cycle.head = closures.VERIFY_1
        self.lost(cycle, EFFECT_GUIDE)

    def test_a_document_that_another_one_names_stands_where_a_reader_opens_it(
        self,
    ) -> None:
        def repaired() -> Package:
            cycle = Package(self)
            cycle.verify("failed", "verified")
            cycle.row(OP_1)
            cycle.verify("verified", "verified")
            cycle.row()
            cycle.measure(OP_1, OP_2)
            return cycle

        def successor() -> Package:
            """A finished cycle whose report restates an earlier one of its attempt."""
            cycle, later = finished(self), closures.IMPL_1.replace("1100", "1105")
            said = f"## Superseded report\n\nThis report supersedes `{closures.IMPL_1}`"
            text = cycle.text(closures.IMPL_1).replace(
                "\n## Card results",
                f"\n{said} for the same delivery round and attempted card subset.\n\n"
                "## Card results",
            )
            closures.Cycle.write(cycle, later, text)
            check = cycle.text(closures.VERIFY_1).replace(closures.IMPL_1, later)
            return cycle.squash(closures.VERIFY_1, check)

        self.assertEqual(COMPLETE, verdict(repaired().state()))
        self.assertEqual(COMPLETE, verdict(successor().state()))
        for build, path in (
            (repaired, closures.IMPL_2),  # the implementation report of a verification
            (repaired, closures.VERIFY_1),  # a previous head
            (lambda: effected(self), closures.VERIFY_1),  # a closing report
            (lambda: finished(self), SOURCE),  # a source report
            (successor, closures.IMPL_1),  # a superseded report
        ):
            stem = Path(path).stem
            for name, lose in (
                ("a squash drops it", lambda c, path=path: c.squash(path, None)),
                (
                    "a move beside the ledgers",
                    lambda c, path=path, stem=stem: c.move(
                        path, f"docs/cycle-state/{stem}.md"
                    ),
                ),
                (
                    "a move to another extension",
                    lambda c, path=path: c.move(path, path.replace(".md", ".txt")),
                ),
            ):
                with self.subTest(path=path, lost=name):
                    self.lost(lose(build()), path)

    def test_every_field_that_names_a_document_is_asked(self) -> None:
        cycle, gone = finished(self), "docs/audits/gone.md"
        many = {"links", "sources", "reports"}
        for name in cycle_fold.REFERENCES:
            value: Any = f"{gone}#OP-01"
            if name in many:
                value = (gone,)
            elif name == "cards":
                value = {f"{GUIDE}#IMPL-9": (value,)}
            elif name in {"carried", "resolved"}:
                value = {value: frozenset()}
            with self.subTest(name):
                facts = cycle_fold.read(cycle.root, ledger=cycle.ledger)
                state = cycle_fold.fold(facts, GOAL)
                item = facts.documents[identity(OUTCOME)]
                item.__dict__["record"] = replace(item.record, **{name: value})
                self.assertEqual(
                    [identity(gone)],
                    named(cycle_fold.lost_content(state.cycle, state.ledger, [item])),
                )

    def test_a_move_to_where_no_reader_opens_it_is_a_loss(self) -> None:
        # Nothing names these reports, and each holds open work.
        for build, path in (
            (downgraded, closures.VERIFY_2),
            (effected, SECOND),
            (adjudicated, ADJUDICATION),
        ):
            for there in (
                f"docs/cycle-state/{Path(path).name}",
                path.replace(".md", ".txt"),
                f"docs/notes/{Path(path).name}",
            ):
                with self.subTest(path=path, there=there):
                    cycle = build(self).move(path, there)
                    cycle.head = closures.VERIFY_1
                    self.lost(cycle, path)
                    # Back in its place it is no loss.
                    self.assertEqual((), cycle.move(there, path).state().contradictions)

    def test_a_reference_that_is_no_path_of_a_document_is_passed_over(self) -> None:
        # Two paths in one code span, an attempt named by a commit in one of two fields.
        cycle = finished(self)
        text = cycle.text(OUTCOME).replace(
            f"**Source report:** `{SOURCE}`", f"**Source report:** `{SOURCE}, {SOURCE}`"
        )
        cycle.put(SECOND, text.replace("closing-outcome", "second"))
        self.assertEqual(COMPLETE, verdict(cycle.state()))
        cycle = finished(
            self,
            reworded(
                "-verify-", f"`{GUIDE}`, `{closures.IMPL_1}`", f"`{GUIDE}`, `ab12cd3`"
            ),
        )
        self.assertEqual((), cycle.state().contradictions)
        moment = "## Verification moment\n"
        attempt = f"{moment}- **Implementation report:** `{closures.IMPL_1}`\n"
        cycle.squash(
            closures.VERIFY_1, cycle.text(closures.VERIFY_1).replace(moment, attempt)
        )
        self.assertEqual((), cycle.state().contradictions)
        self.lost(cycle.squash(closures.IMPL_1, None), closures.IMPL_1)


class LedgerReaderTests(unittest.TestCase):
    """The one reader of a ledger's rows: what it takes, names and passes over."""

    @staticmethod
    def text(*rows: str) -> str:
        return "\n".join(["# Ledger", "", closures.Cycle.LEDGER_HEADER, *rows, ""])

    @staticmethod
    def line(number: int, stop: str = "none") -> str:
        cells = (number, number, "p", "d", "l", "e", "t", "g", 1, "said", "none", stop)
        return f"| {' | '.join(map(str, cells))} |"

    def test_it_takes_rows_by_number_and_names_what_it_did_not_take(self) -> None:
        zero, one, two = map(self.line, range(3))
        stop = self.line(2, "operator gate")
        quoted = "> " + f"{closures.Cycle.LEDGER_HEADER}\n{one}".replace("\n", "\n> ")
        other = "| Count | Note |\n|---|---|\n| 7 | another table |"
        for name, rows, taken, faults in (
            ("as observe writes them", (zero, one, two), "012", 0),
            ("a gap", (zero, two), "02", 0),
            ("another order", (two, zero, one), "012", 0),
            ("a block after a blank line", (zero, "", "## Later", "", one), "01", 0),
            ("a second header", (zero, "", self.text(one)), "01", 0),
            ("another table", (zero, "", other), "0", 0),
            ("a comment", (zero, f"<!-- {one} -->"), "0", 0),
            ("a comment of three lines", (zero, "<!--", one, "-->"), "0", 0),
            (
                "a struck row",
                (zero, one.replace(" |", "~~ |").replace("| ", "| ~~")),
                "0",
                0,
            ),
            ("a quoted row", (zero, f"> {one}", two), "02", 0),
            ("a quoted table", (zero, "", quoted, "> "), "0", 0),
            ("more spaces", (zero, one.replace("| said", "|  said ")), "01", 0),
            ("a number twice", (zero, one, two, stop), "0122", 1),
            ("a number twice, apart", (two, zero, one, "", stop), "0122", 1),
            ("a space before it", (zero, f" {one}"), "0", 1),
            ("no first bar", (zero, one[2:]), "0", 1),
            ("no-break spaces", (zero, one.replace(" ", "\u00a0")), "0", 1),
            ("one no-break space", (zero, stop.replace("r g", "r\u00a0g")), "0", 1),
            ("words below the table", (zero, "stop: operator gate"), "0", 1),
            ("one cell more", (zero, f"{one} x |"), "0", 1),
            ("one cell less", (zero, "", "| 1 | 1 |"), "0", 1),
            ("no number", (zero, one.replace("| 1", "| one", 1)), "0", 1),
            ("no count of rounds", (zero, one.replace("| 1 | 1", "| 1 | one")), "0", 1),
            (
                "an indented second table",
                (zero, "", f" {self.text(one)[10:]}".replace("\n", "\n ")),
                "0",
                1,
            ),
        ):
            with self.subTest(name):
                ledger = cycle_fold.read_ledger(self.text(*rows), "x.md")
                self.assertEqual(
                    (taken, faults),
                    ("".join(row["Iter"] for row in ledger.rows), len(ledger.faults)),
                    ledger.faults,
                )
                self.assertEqual(["x.md"] if faults else [], named(ledger.faults))

    def test_a_column_that_stands_twice_is_a_fault(self) -> None:
        head, rule = closures.Cycle.LEDGER_HEADER.splitlines()
        for name, cell in (("Terminator", "none"), ("Delivery round", "0")):
            with self.subTest(name):
                rows = [self.line(0), self.line(1, "operator gate")]
                table = [f"{head} {name} |", f"{rule}---|"]
                table += [f"{row} {cell} |" for row in rows]
                (fault,) = cycle_fold.read_ledger("\n".join(table)).faults
                self.assertIn(name, fault)

    def test_a_ledger_that_lacks_what_its_caller_reads_is_a_fault(self) -> None:
        text = self.text(self.line(0)).replace("Progress", "Said")
        self.assertEqual((), cycle_fold.read_ledger(text).faults)
        with self.assertRaisesRegex(subject.RoundCloseError, "no column Progress"):
            subject._checked_ledger(text, "test", "Progress")
        self.assertEqual(1, len(cycle_fold.read_ledger("# None\n").faults))

    def test_a_stop_a_later_line_hides_never_reads_complete(self) -> None:
        for name, edit in (
            (
                "the number again",
                lambda r: f"{r}\n{r.replace('operator gate', 'none')}",
            ),
            ("a space before it", lambda r: f" {r}"),
            ("no first bar", lambda r: r[2:]),
            ("no-break spaces", lambda r: r.replace(" ", "\u00a0")),
        ):
            with self.subTest(name):
                cycle = finished(self)
                kept = git(cycle.root, "rev-parse", "HEAD")
                cycle.row(terminator="operator gate")
                text, row = cycle.text("ledger.md"), cycle.rows[-1]
                # One ordinary commit adds the row in this form.
                git(cycle.root, "reset", "--quiet", "--soft", kept)
                cycle.put("ledger.md", text.replace(row, edit(row)))
                status, state, _ = cycle.resume_()
                self.assertEqual((1, False), (status, state["cycle_complete"]))
                self.assertLessEqual({"ledger.md"}, {*named(state["contradictions"])})

    def test_the_machine_reads_the_same_rows(self) -> None:
        # O(4) lifts a stall; in file order O(3) would be the newest row and stall.
        cycle = Package(
            self,
            {A: (OP_1,), B: (OP_2,), C: (OP_3,)},
            reworded("", "**Round bound:** 3", "**Round bound:** 6"),
        )
        cycle.verify("verified", "partial", "partial")
        cycle.row(OP_2, OP_3)
        for _ in range(2):
            cycle.verify("not checked", "partial", "partial")
            cycle.row(OP_2, OP_3)
        cycle.verify("not checked", "verified", "partial")
        cycle.row(OP_3)
        ascending = cycle.resume_()[1]
        self.assertEqual(
            (4, 4), (ascending["ledger_iteration"], ascending["spent_rounds"])
        )
        for order in ((0, 1, 4, 2, 3), (4, 3, 2, 1, 0)):
            with self.subTest(order=order):
                cycle.reorder(*order)
                self.assertEqual(ascending, cycle.resume_()[1])
                cycle.rework(
                    "ledger.md",
                    "\n".join(cycle.rows[n] for n in order),
                    "\n".join(cycle.rows),
                )
        cycle.rework("ledger.md", cycle.rows[-1], f" {cycle.rows[-1]}")
        status, report, _ = cycle.resume_()
        self.assertEqual(1, status)
        self.assertTrue(report["contradictions"])


class UnreadableLineTests(unittest.TestCase):
    """A committed line or row nobody can read is named; it is no crash and no loss."""

    def damaged(self, cycle: Package, path: str, old: str, new: str) -> dict[str, Any]:
        """What `resume` prints over the damage: exit 1, a state and the document."""
        cycle.rework(path, old, new)
        status, state, _ = cycle.resume_()
        self.assertEqual((1, False), (status, state["cycle_complete"]))
        self.assertIn(folded(path), folded("; ".join(state["contradictions"])))
        git(cycle.root, "reset", "--quiet", "--hard", "HEAD~1")
        return state

    def test_every_unreadable_line_of_a_ledger_or_goal_is_named(self) -> None:
        for squashed in (False, True):
            cycle = Package(self)
            cycle.verify("verified", "partial")
            cycle.row(OP_2)
            text, row = cycle.text("ledger.md"), cycle.rows[-1]
            header = next(x for x in text.splitlines() if x.startswith("| Iter |"))
            plan = "**Cycle plan:** `none — standalone goal`"
            bound = "**Round bound:** 3"
            for name, path, old, new in (
                ("a doubled bound", GOAL, bound, f"{bound}\n{bound}"),
                ("a doubled plan", "ledger.md", plan, f"{plan}\n{plan}"),
                ("no plan", "ledger.md", plan, ""),
                ("a wider header", "ledger.md", header, f"{header} ?? |"),
                ("no header", "ledger.md", header, "| ?? |"),
                ("a wider row", "ledger.md", row, row.replace("| none |", "| a | b |")),
                ("a shorter row", "ledger.md", row, "| 1 | 1 |"),
                ("no row", "ledger.md", "\n".join(cycle.rows), ""),
                ("no number", "ledger.md", row, row.replace("| 1 |", "| x |", 1)),
            ):
                with self.subTest(name, squashed=squashed):
                    if squashed:
                        kept = git(cycle.root, "rev-parse", "HEAD")
                        damaged = cycle.text(path).replace(old, new, 1)
                        closures.Cycle.write(cycle, path, damaged)
                        git(cycle.root, "update-ref", "-d", "HEAD")
                        cycle.commit("one squash commit")
                        status, state, _ = cycle.resume_()
                        self.assertEqual(1, status)
                        self.assertIn(folded(path), " ".join(state["contradictions"]))
                        git(cycle.root, "reset", "--quiet", "--hard", kept)
                    else:
                        self.damaged(cycle, path, old, new)

    def test_a_plan_line_below_a_heading_is_still_the_plan(self) -> None:
        cycle = finished(self)
        plan = "**Cycle plan:** `none — standalone goal`\n"
        text = cycle.text("ledger.md").replace(plan, "")
        cycle.put("ledger.md", f"{text}\n## Package\n\n{plan}")
        self.assertEqual(COMPLETE, verdict(cycle.state()))

    def test_a_stop_in_a_row_nobody_can_read_keeps_the_cycle_open(self) -> None:
        cycle = Package(self, {A: (OP_1,)})
        cycle.verify("verified")
        cycle.measure(OP_1)
        cycle.row()
        self.assertEqual(COMPLETE, verdict(cycle.state()))
        cycle.row(terminator="operator gate")
        row = cycle.rows[-1]
        cycle.rework("ledger.md", row, row.replace("measured", "measured | twice"))
        state = cycle.state()
        # The word inside the row is not guessed.
        self.assertEqual((False, None), (state.complete, state.stop))
        self.assertIn("operator gate", " ".join(state.contradictions))

    def test_a_row_without_its_class_measures_nothing(self) -> None:
        cycle = finished(self)
        text = cycle.text(OUTCOME)
        line = next(x for x in text.splitlines() if x.startswith(f"| `{OP_1}`"))
        (cycle.root / OUTCOME).unlink()
        cycle.commit("take the outcome back")
        cycle.put(SECOND, text.replace(line, f"| `{OP_1}` |"))
        self.assertIn(identity(OP_1), named(cycle.state().owed))

    def test_a_finding_the_scope_names_and_no_row_shows_is_named(self) -> None:
        cycle = finished(self)
        cycle.measure(OP_1, path=SECOND, owner="second", effect=OP_1)
        outcome = cycle.text(SECOND)
        for path, text, row in (
            (SECOND, outcome, "| EFF-01 |"),
            (ADJUDICATION, adjudication(GUIDE, ADJUDICATION), "| IV-01 |"),
        ):
            with self.subTest(path=path):
                cycle = finished(self)
                cycle.put(path, text.replace(row, "| x |"))
                state = cycle.state()
                self.assertFalse(state.complete)
                self.assertIn(folded(path), named(state.contradictions))
        # A package without its first guide is no whole package.
        cycle = unread_effect(self)
        goal = f"**Goal doc:** `{GOAL}`\n"
        closures.Cycle.write(cycle, GUIDE, cycle.text(GUIDE).replace(goal, ""))
        git(cycle.root, "update-ref", "-d", "HEAD")
        cycle.commit("one squash commit")
        self.assertEqual([identity(GUIDE)], named(cycle.state().contradictions))
        # A card a verification measured and the guide has no heading for.
        cycle = finished(self)
        text = cycle.text(GUIDE).replace("### IMPL-2: Card 2", "IMPL-2: Card 2")
        closures.Cycle.write(cycle, GUIDE, text)
        git(cycle.root, "update-ref", "-d", "HEAD")
        cycle.commit("one squash commit")
        self.assertEqual(
            [folded(closures.IMPL_1), folded(closures.VERIFY_1)],
            named(cycle.state().contradictions),
        )
        # An outcome of a root whose Closing report leads nowhere keeps its effect.
        cycle = finished(self)
        cycle.put(SECOND, outcome.replace(f"`{closures.VERIFY_1}`", "nowhere", 1))
        self.assertIn(identity(f"{SECOND}#EFF-01"), named(cycle.state().owed))


class ResumeOutputTests(unittest.TestCase):
    """What `resume` prints and accepts, and which launch check it asks."""

    def test_goal_exits_with_the_reason_for_each_committed_stop(self) -> None:
        for reason in ("bound", "stall", "gate", "contradiction"):
            with self.subTest(reason=reason):
                edit = {
                    "bound": reworded("", "**Round bound:** 3", "**Round bound:** 1"),
                    "gate": NothingUnsaidTests.failing,
                }.get(reason, lambda _path, text: text)
                cycle = Package(self, edit=edit)
                cycle.verify("verified", "partial")
                cycle.row(OP_2)
                if reason == "stall":
                    for _ in range(2):
                        cycle.verify("not checked", "partial")
                        cycle.row(OP_2)
                elif reason == "contradiction":
                    text = cycle.text(GUIDE)
                    cycle.put(GUIDE, text.replace("### IMPL-2:", "### IMPL-3:"))
                status, state, err = cycle.resume_()
                self.assertEqual(int(reason == "contradiction"), status, err)
                self.assertEqual(
                    (False, None, None),
                    (
                        state["cycle_complete"],
                        state["next_attempt"],
                        state["repair_invocation"],
                    ),
                )
                expected = {
                    "bound": "1/1 rounds spent",
                    "stall": "STALL:",
                    "gate": "full regression is not PASS",
                }.get(reason)
                if expected is None:
                    self.assertTrue(state["contradictions"])
                    expected = state["contradictions"][0]
                self.assertIn(expected, state["next_action"])

    def test_goal_can_finish_the_last_allowed_round(self) -> None:
        cycle = Package(
            self, edit=reworded("", "**Round bound:** 3", "**Round bound:** 1")
        )
        cycle.verify("verified", "verified")
        cycle.row()
        status, state, err = cycle.resume_()
        self.assertEqual(0, status, err)
        self.assertEqual(
            (False, None, 1, 1),
            (
                state["cycle_complete"],
                state["next_attempt"],
                state["spent_rounds"],
                state["round_bound"],
            ),
        )
        self.assertIn("outcome", state["next_action"])
        cycle.measure(OP_1, OP_2)
        _, state, _ = cycle.resume_()
        self.assertEqual(
            (
                True,
                None,
                "cycle complete: clean verification chain and achieved closing outcomes",
            ),
            (state["cycle_complete"], state["next_attempt"], state["next_action"]),
        )

    def test_goal_stays_blocked_when_a_decision_settles_the_last_target(self) -> None:
        cycle = Package(self, {A: (OP_1,)}).finish()
        outcome = "docs/audits/outcome-review-scoped-20260101-1700.md"
        cycle.measure(OP_1, path=outcome, owner="study", mode="scoped", effect=OP_1)
        effect = f"{outcome}#EFF-01"
        cycle.row(effect, terminator="stall")
        cycle.rejects(effect)
        status, state, err = cycle.resume_()
        self.assertEqual(0, status, err)
        self.assertEqual(
            (
                False,
                None,
                {effect: DECISION},
                "settled after a stop: stall; nothing is owed",
            ),
            (
                state["cycle_complete"],
                state["next_attempt"],
                state["closed_after_stop"],
                state["next_action"],
            ),
        )

    def test_a_second_recorded_stall_still_blocks_repair(self) -> None:
        cycle = Package(self)
        cycle.verify("verified", "partial")
        cycle.row(OP_2, terminator="stall")
        cycle.delivery(2, {A: "not checked", B: "partial"}, touch=("src/2.py",))
        cycle.row(OP_2, terminator="stall")
        state = cycle.resume_()[1]
        answer = round_evidence.repair_preflight(
            cycle.root, GUIDE, str(cycle.head), cycle.ledger, None, [B]
        )
        self.assertEqual("stall", state["stop_reason"])
        self.assertEqual(
            (False, "STALL"), (answer["launch_admitted"], answer["reason"])
        )
        self.assertEqual(
            ["ledger.md: work went on after the stall at O(1)"],
            list(cycle.state().gaps),
        )

    def test_a_card_waits_only_for_a_question_its_plan_leaves_open(self) -> None:
        for field, waits in (
            ("none open. The scope is settled.", False),
            ("None.", False),
            ("None of the two layouts was chosen: which one should ship?", True),
            ("already answered, nothing is asked and the card does not wait.", False),
            ("answered — D-07 in `decisions.md`: the smaller scope.", False),
            ("Resolved by D3-A in `decisions.md`. Keep the runner.", False),
            ("already answered in part: which of the two layouts ships?", True),
            ("Two conditions must both hold before the install.", True),
            ("None selected yet. Which output format should we use?", True),
            ("none open. Question: may the code go? Answer: yes. It goes.", False),
            ("none open. Question: may it go? Answer: yes. And its tests?", True),
            ("Answered in part. Ship now? Answer: pending.", True),
            ("Answered in part. Ship now? Answer: `pending`.", True),
        ):
            with self.subTest(field=field):
                cycle = Package(
                    self,
                    edit=lambda _path, text, field=field: text.replace(
                        "### IMPL-2: Card 2\n",
                        f"### IMPL-2: Card 2\n\n**Decision needed:** {field}\n",
                    ),
                )
                cycle.verify("verified", "partial")
                cycle.row(OP_2)
                answer = round_evidence.repair_preflight(
                    cycle.root, GUIDE, str(cycle.head), cycle.ledger, None, [B]
                )
                self.assertEqual(not waits, answer["launch_admitted"])
                self.assertEqual(
                    {B: field} if waits else {}, cycle.state().awaiting_decision
                )

    def test_an_approved_row_answers_only_the_card_it_asks_about(self) -> None:
        for question, answer, scope, answered in (
            (f"`{C}`: which one?", "the first", "that card", True),
            ("which one?", "the first", f"`{C}`", True),
            ("The held question", "the first", f"`{C}`", True),
            (f"`{C}`: which one?", "the first", f"`{B}`, `{C}`", True),
            (f"`{B}`, `{C}`: which one?", "the first", "both", True),
            # A row about another card, or about all of them, answers no question.
            (f"Shall `{B}` do what `{C}` does?", "yes", f"`{B}`", False),
            ("May the writers use a cheaper model?", "yes", f"`{B}`, `{C}`", False),
            (f"`{C}`: which one?", "Defer until a format is chosen", f"`{C}`", False),
            (f"`{C}`: which one?", '"no — not now"; keep it parked', "none", False),
            (f"`{C}`: which one?", '"D1-A": no — defer', "none", False),
            (f"`{C}`: which one?", "Deferred pending an approval", "that card", False),
            (f"`{C}`: which one?", "`DeferredResult`", "that card", True),
            # The plan's own words answer every card they cover; other words only the
            # one card they are about.
            ("which one?", "PDF", f"`{B}`, `{C}`", True),
            (f"May `{C}` run beside `{B}`?", "yes", f"`{B}`, `{C}`", False),
            # A bare ID is a card of the one guide the register names; words alone tie
            # a row of a register that names this guide.
            (f"IMPL-3: which of the two? (`{GUIDE}`)", "B", "the capture", True),
            (f"IMPL-2: which one? (`{GUIDE}`)", "B", "the capture", False),
            ("IMPL-3: which of the two?", "B", "the capture", False),
            ("which one?", "all", "`docs/audits/other.md#OP-03`", False),
        ):
            with self.subTest(question=question, answer=answer, scope=scope):
                cycle = waiting(self, row=True)
                cycle.put(
                    "docs/audits/operator-decisions-20260101-1300.md",
                    "# Decisions\n\n## Decisions\n\n"
                    "| Decision | Question | Answer | Approved scope | Operator | Status |\n"
                    "|---|---|---|---|---|---|\n"
                    f"| G-1 | {question} | {answer} | {scope} | operator | approved |\n",
                )
                state = cycle.state()
                self.assertEqual(
                    ({}, True) if answered else ({C: "which one?"}, False),
                    (state.awaiting_decision, identity(C) in state.repair_selection),
                )

    def test_a_repair_keeps_an_answered_card_an_attempt_already_took(self) -> None:
        cycle = Package(
            self,
            edit=lambda _path, text: text.replace(
                "### IMPL-2: Card 2\n",
                "### IMPL-2: Card 2\n\n**Decision needed:** which one?\n",
            ),
        )
        cycle.verify("partial", "partial")
        cycle.row(OP_1, OP_2)
        cycle.put(
            "docs/audits/operator-decisions-20260101-1300.md",
            "# Decisions\n\n## Decisions\n\n"
            "| Decision | Question | Answer | Approved scope | Operator | Status |\n"
            "|---|---|---|---|---|---|\n"
            f"| G-1 | `{B}`: which one? | the first | that card | operator | approved |\n",
        )
        inputs = (cycle.root, GUIDE, str(cycle.head), cycle.ledger, None)
        # An attempt admitted before the answer keeps the cards it was admitted with.
        self.assertIsNone(
            cycle_fold.attempt_admission(
                cycle.state(),
                GUIDE,
                str(cycle.head),
                frozenset({A}),
                admitted=frozenset({A}),
            ).reason
        )
        self.assertIn(
            "must equal the repair selection",
            str(
                cycle_fold.attempt_admission(
                    cycle.state(),
                    GUIDE,
                    str(cycle.head),
                    frozenset({A}),
                    admitted=frozenset({A, B}),
                ).reason
            ),
        )
        whole = round_evidence.repair_preflight(*inputs, [A, B])
        self.assertTrue(whole["launch_admitted"], whole["reason"])
        with self.assertRaises(subject._phase_contract().ScopeViolation) as refused:
            round_evidence.repair_preflight(*inputs, [A])
        self.assertIn(
            f"expected {sorted(map(identity, (A, B)))}", str(refused.exception)
        )

    def test_a_dirty_card_without_a_writer_stays_in_the_repair_selection(self) -> None:
        from tests.test_round_evidence import guide

        plan = guide(("Agent 1", "IMPL-1", "src/1.py"), ("Agent 2", "IMPL-2", "none"))
        cycle = Package(
            self,
            edit=lambda path, text: (
                text.replace(
                    "## Handoff",
                    f"## Execution plan{plan.partition('## Execution plan')[2]}\n## Handoff",
                )
                if path == GUIDE
                else text
            ),
        )
        cycle.verify("partial", "partial")
        cycle.row(OP_1, OP_2)
        code, state, err = cycle.resume_()
        self.assertEqual(0, code, err)
        self.assertEqual([A, B], state["dirty"])
        self.assertEqual([A, B], state["repair_selection"])
        self.assertEqual(
            f"/start-impl {GUIDE} IMPL-1,IMPL-2 {cycle.head}",
            state["repair_invocation"],
        )
        inputs = (cycle.root, GUIDE, str(cycle.head), cycle.ledger, None)
        for cards in ([A], [A, B]):
            answer = round_evidence.repair_preflight(*inputs, cards)
            self.assertEqual(cards, answer["attempted_cards"])
        cycle.verify("verified", "not checked")
        cycle.row(OP_2)
        self.assertEqual([B], cycle.resume_()[1]["repair_selection"])
        answer = round_evidence.repair_preflight(
            cycle.root, GUIDE, str(cycle.head), cycle.ledger, None, [B]
        )
        self.assertEqual(
            (True, [B]), (answer["launch_admitted"], answer["attempted_cards"])
        )

    def test_one_committed_budget_approval_applies_without_a_flag(self) -> None:
        cycle = Package(self)
        approval = approve(cycle, 4)
        status, implicit, error = cycle.resume_()
        self.assertEqual(0, status, error)
        self.assertEqual(4, implicit["round_bound"])
        self.assertEqual(
            implicit["round_bound"],
            cycle.resume_("--budget-amendment", approval)[1]["round_bound"],
        )

    def test_a_legacy_attempt_context_survives_its_own_report(self) -> None:
        cycle = waiting(self, row=True, card=False)
        head = str(cycle.head)
        cards = [identity(B)]
        old = {"next_attempt": 2, "repair_selection": cards, "verification_head": head}
        arguments = (cycle.root, GUIDE, head, cycle.ledger, None, cards)
        current = round_evidence.repair_preflight(*arguments, recheck_readers=False)
        self.assertEqual(
            (True, cards, head, old["next_attempt"]),
            (
                current["launch_admitted"],
                current["attempted_cards"],
                current["inputs"]["verification"],
                current["state"]["next_attempt"],
            ),
        )
        legacy = {
            "launch_admitted": True,
            "reason": None,
            "state": old,
            "attempted_cards": cards,
            "measurement_corrections": (),
            "inputs": current["inputs"],
        }
        rendered = {
            **legacy,
            "state": {**old, "repair_invocation": "earlier route wording"},
        }
        saved = cycle.root / ".git/attempt-context.json"
        report = f"{GUIDE.removesuffix('.md')}-impl-report-20260101-1200.md"
        for at in ("before", "after"):
            with self.subTest(at=at):
                if at == "after":
                    cycle.delivery(2, {B: "verified"}, touch=("src/2.py",))
                    text = cycle.text(report)
                    git(cycle.root, "reset", "--quiet", "--hard", "HEAD~1")
                    cycle.put(report, text)
                    self.assertFalse(
                        round_evidence.repair_preflight(*arguments)["launch_admitted"]
                    )
                    with patch.object(
                        round_evidence, "_oracle_ledger", return_value=cycle.ledger
                    ):
                        self.assertEqual(
                            [],
                            round_evidence.oracle_attempt_errors(
                                cycle.root, GUIDE, head, None, cards
                            ),
                        )
                for value in (legacy, rendered, current):
                    saved.write_text(json.dumps(value))
                    self.assertEqual(
                        (),
                        round_evidence.repair_dispatch_context(
                            cycle.root,
                            GUIDE,
                            head,
                            None,
                            ["IMPL-2"],
                            saved,
                            recheck_readers=False,
                        ),
                    )
                    with patch.object(
                        round_evidence, "_oracle_ledger", return_value=cycle.ledger
                    ):
                        self.assertEqual(
                            [],
                            round_evidence.oracle_attempt_errors(
                                cycle.root, GUIDE, head, None, cards, context=saved
                            ),
                        )
                        self.assertTrue(
                            round_evidence.oracle_attempt_errors(
                                cycle.root, GUIDE, head, None, [A], context=saved
                            ),
                        )
        saved.write_text(json.dumps({**current, "base": "0" * 40}))
        self.assertEqual(
            (),
            round_evidence.repair_dispatch_context(
                cycle.root, GUIDE, head, None, ["IMPL-2"], saved, recheck_readers=False
            ),
        )

    def test_answered_questions_stay_optional_and_remain_due_when_omitted(self) -> None:
        cycle = waiting(self, row=True)
        head = str(cycle.head)
        launch = (cycle.root, GUIDE, head, cycle.ledger, None)
        refused = round_evidence.repair_preflight(*launch, [B, C])
        self.assertEqual(False, refused["launch_admitted"])
        self.assertIn(f"{C}: waiting for a decision: which one?", refused["reason"])
        self.assertEqual(
            [B], round_evidence.repair_preflight(*launch, [B])["attempted_cards"]
        )

        context = cycle.root / ".git/attempt.json"
        context.write_text(json.dumps(round_evidence.repair_preflight(*launch, [B])))
        cycle.put(
            "docs/audits/operator-decisions-20260101-1300.md",
            "# Decisions\n\n## Decisions\n\n"
            "| Decision | Question | Answer | Approved scope | Operator | Status |\n"
            "|---|---|---|---|---|---|\n"
            f"| G-1 | `{C}`: which one? | first | IMPL-3 | operator | approved |\n",
        )
        resumed = cycle.resume_()[1]
        self.assertEqual(
            ({}, [B, C], False),
            (
                resumed["awaiting_decision"],
                resumed["repair_selection"],
                resumed["cycle_complete"],
            ),
        )
        for cards in ([B], [B, C]):
            with self.subTest(cards=cards):
                self.assertEqual(
                    cards,
                    round_evidence.repair_preflight(*launch, cards)["attempted_cards"],
                )

        self.assertEqual(
            (),
            round_evidence.repair_dispatch_context(
                cycle.root,
                GUIDE,
                head,
                None,
                [C],
                context,
                recheck_readers=False,
            ),
        )

    def test_global_gate_recovery_does_not_offer_an_unanswered_card(self) -> None:
        class QuestionChain(gates.Chain):
            def write(self, files: dict[str, str]) -> None:
                if gates.GUIDE in files:
                    files[gates.GUIDE] = files[gates.GUIDE].replace(
                        "### IMPL-2: Card 2\n",
                        "### IMPL-2: Card 2\n\n**Decision needed:** which one?\n",
                    )
                super().write(files)

        chain = QuestionChain(self, cards=3)
        chain.dix(ivs={})
        act = chain.act("1200", 1)
        chain.observe(act, targets=chain.ops[:-1])
        chain.commit()
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            status, out, error = gates.cli(
                subject,
                f"resume --guide {gates.GUIDE} --verification {gates.VERIFY1}",
                "--root",
                chain.root,
                "--ledger",
                chain.ledger,
            )
            self.assertEqual(0, status, error)
            resumed = json.loads(out)
            first, held, third = chain.cards
            self.assertEqual([first, third], resumed["repair_selection"])
            self.assertEqual({held: "which one?"}, resumed["awaiting_decision"])
            applied = round_evidence.repair_preflight(
                chain.root,
                gates.GUIDE,
                gates.VERIFY1,
                chain.ledger,
                None,
                [first, third],
                global_gate_resumption=act,
            )
            self.assertTrue(applied["launch_admitted"], applied.get("reason"))
            self.assertEqual([first, third], applied["attempted_cards"])

    def test_kept_verdict_act_without_dirty_cards_keeps_global_gate_named(self) -> None:
        chain = gates.Chain(self, cards=2)
        gate = gates.quality_stop(chain, gates.NOT_RUN, all_verified=True)
        act = gates.kept_act(chain, "1200", 1, "check.sh", gate)
        chain.observe(act, targets=chain.ops)
        chain.commit()
        _, out, _ = gates.cli(
            subject,
            f"resume --guide {gates.GUIDE} --verification {gates.VERIFY1}",
            *("--root", chain.root, "--ledger", chain.ledger),
        )
        refused, report, err = gates.cli(
            round_evidence,
            f"repair-preflight --guide {gates.GUIDE} --verification {gates.VERIFY1} --cards IMPL-1",
            *("--root", chain.root, "--ledger", chain.ledger),
        )
        self.assertEqual(1, refused, err)
        reason = json.loads(report)["reason"]
        self.assertEqual(
            "GLOBAL GATE: the act keeps the card verdicts; no dirty cards to repair",
            reason,
        )
        self.assertEqual(reason, json.loads(out)["next_action"])
        self.assertEqual(
            [act],
            [row["decision"] for row in json.loads(out)["global_gate_resumptions"]],
        )

    KEYS = {
        *(
            "schema",
            "guide",
            "phase",
            "stop_reason",
            "verification_head",
            "guide_chain",
        ),
        *("verified", "dirty", "repair_selection", "repair_invocation"),
        *("open_target_ivs", "open_below_floor_ivs", "open_historical_ivs"),
        *("historical_iv_copies", "closed_after_stop", "outcome_pending"),
        *(
            "effect_pending",
            "replayed_outcomes",
            "unadmitted_writer",
            "global_gate_resumptions",
        ),
        *("recovery_feedback_is_semantic_verification", "ledger_iteration"),
        *("raw_ledger_iteration", "next_observation_iteration", "open_set_digest"),
        *("open_set_cardinality", "historical_rounds", "completed_current_rounds"),
        *("ledger_observed_spent_rounds", "spent_rounds", "round_bound"),
        *("stall_window", "budget_amendments", "budget_state", "next_attempt"),
        *("open_counts", "open_outside_cycle", "cycle_complete", "next_action"),
        *("launch_admitted", "owed", "contradictions", "gaps", "known_limitations"),
    }

    def test_resume_prints_the_cycle_state_used_by_goal(self) -> None:
        cycle = finished(self)
        _, state, _ = cycle.resume_()
        self.assertEqual(self.KEYS, state.keys())
        self.assertEqual(
            ("outcome", None, 1, [identity(A), identity(B)], []),
            (
                state["phase"],
                state["stop_reason"],
                state["spent_rounds"],
                state["verified"],
                state["dirty"],
            ),
        )
        # The exact text the Goal evaluator matches.
        _, out, _ = base.drive(*cycle.argv())
        self.assertEqual(1, out.count('"cycle_complete":true'))

    def test_every_command_form_of_a_running_cycle_is_accepted(self) -> None:
        cycle = Package(self)
        approvals = [approve(cycle, bound) for bound in (4, 5)]
        amendment = ("--budget-amendment", approvals[0])
        # One approval follows another; each acts by itself, in its own order.
        status, implicit, _ = cycle.resume_()
        self.assertEqual(
            (0, 5, approvals, []),
            (
                status,
                implicit["round_bound"],
                implicit["budget_amendments"],
                implicit["contradictions"],
            ),
        )
        cycle.verify("verified", "verified")
        cycle.row()
        outcome, accounting = cycle.add_effect_outcome()
        path = cycle.root / ".git/accounting.json"
        path.write_text(json.dumps(accounting))
        named_ = ("--outcome", outcome)
        for extra in (
            (*named_, *amendment),
            (*named_, "--outcome-accounting", str(path), *amendment),
            amendment,
            (*amendment, amendment[0], approvals[1]),
        ):
            with self.subTest(extra=extra):
                status, state, _ = cycle.resume_(*extra)
                self.assertEqual(
                    (0, 3 + extra.count(amendment[0])), (status, state["round_bound"])
                )
        for extra in ((), ("--json",)):
            self.assertEqual(
                0,
                base.drive(
                    "progress", "--root", str(cycle.root), "--guide", GUIDE, *extra
                )[0],
            )

    def test_a_resumption_act_is_accepted_after_a_verification_and_after_none(
        self,
    ) -> None:
        verified = gates.Chain(self)
        verified.dix(ivs={})
        act = verified.act("1200", 1)
        verified.observe(act, targets=verified.ops[:-1])
        verified.commit()
        stopped = gates.Chain(self)
        stopped.write(
            {
                gates.IMPL1: stopped.impl_text(1),
                gates.TERMINAL: gates.TERMINAL_TEXT.format(
                    stop="global gate",
                    phase="verify",
                    failed=gates.PRE_VERIFY_CHECKS,
                    impl=gates.IMPL1,
                    head="none",
                ),
            }
        )
        stopped.commit()
        before = stopped.act(
            "1340", 1, failed=gates.PRE_VERIFY_CHECKS, ledger=gates.TERMINAL
        )
        for chain, head, named_ in (
            (verified, gates.VERIFY1, act),
            (stopped, "none", before),
        ):
            with self.subTest(verification=head):
                status, out, err = gates.cli(
                    subject,
                    f"resume --guide {gates.GUIDE} --verification {head}",
                    *("--root", chain.root, "--ledger", chain.ledger),
                    *("--global-gate-resumption", named_),
                )
                self.assertEqual((0, ""), (status, err))
                acts = json.loads(out)["global_gate_resumptions"]
                self.assertEqual([named_], [row["decision"] for row in acts])

    def test_every_observe_form_of_a_running_cycle_is_accepted(self) -> None:
        cycle = Package(self)
        approval = approve(cycle, 4)
        cycle.verify("verified", "partial")
        first = self.observed(
            cycle,
            1,
            ("--target-subset", OP_2),
            ("--target-subset", OP_2, "--budget-amendment", approval),
        )
        self.assertEqual({(0, 1)}, first)
        clean = Package(self, {A: (OP_1,)})
        clean.verify("verified")
        self.assertEqual({(0, 1)}, self.observed(clean, 1, ()))
        clean.row()
        outcome, accounting = clean.add_effect_outcome()
        path = clean.root / ".git/accounting.json"
        path.write_text(json.dumps(accounting))
        second = self.observed(
            clean,
            2,
            (
                *("--outcome", outcome, "--outcome-accounting", str(path)),
                *("--target-subset", f"{outcome}#EFF-01"),
            ),
        )
        self.assertEqual({(0, 2)}, second)
        chain = gates.Chain(self)
        chain.dix(ivs={})
        act = chain.act("1200", 1)
        status, _, err = gates.cli(
            subject,
            f"observe --iter 1 --delivery-round 1 --phase verify --guide {gates.GUIDE} "
            "--round-cost 1 --progress stopped --gate none --terminator none",
            *("--root", chain.root, "--ledger", chain.ledger),
            *("--previous", chain.snapshot0, "--global-gate-resumption", act),
            *[x for ref in chain.ops[:-1] for x in ("--target-subset", ref)],
        )
        self.assertEqual(
            (
                0,
                "round close: --phase verify is not used; the row records verify "
                "dirty\n",
            ),
            (status, err),
        )

    def observed(
        self, cycle: Package, number: int, *forms: tuple[str, ...]
    ) -> set[tuple[int, int]]:
        """Each form's status and row number, with a typed and with a rendered line."""
        ledger, found = cycle.ledger.read_text(), set()
        name = f"ledger-open-refs-{number - 1}.json"
        (previous,) = (cycle.root / subject.EVIDENCE_ROOT).glob(f"*/{name}")
        for form in forms:
            for shown in (
                ("--progress", "measured"),
                ("--progress-render",),
                ("--progress-render", "--guide-path", GUIDE),
            ):
                with self.subTest(form=form, shown=shown):
                    status, out, err = base.drive(
                        *("observe", "--root", str(cycle.root), "--guide", GUIDE),
                        *("--ledger", str(cycle.ledger), "--iter", str(number)),
                        *("--delivery-round", "1", "--phase", "verify-complete"),
                        *("--round-cost", "1", "--gate", "none"),
                        *("--terminator", "none", "--previous", str(previous)),
                        *shown,
                        *form,
                    )
                    self.assertEqual(0, status, err)
                    found.add((status, json.loads(out)["iteration"]))
                cycle.ledger.write_text(ledger)
                git(cycle.root, "clean", "-dfq")
        return found

    def test_a_launch_refusal_keeps_paths_and_drops_commands(self) -> None:
        path = f"{OUTCOME}#EFF-01"
        for words, kept in (
            (f"resume: needs evidence: {path}", f"resume: needs evidence: {path}"),
            (f"it is open; launch /outcome-review {path}", "it is open"),
            ("`/start-impl guide` is due", ""),
        ):
            with self.subTest(words=words):
                self.assertEqual(
                    kept or "the check that guards this launch refuses it",
                    subject._without_commands(words),
                )

    def test_a_typed_value_that_differs_is_reported_and_not_used(self) -> None:
        cycle = finished(self)
        cycle.verify("verified", "partial")
        argv = cycle.argv()
        argv[argv.index("--verification") + 1] = closures.VERIFY_1
        status, out, err = base.drive(*argv)
        self.assertEqual(
            (
                0,
                cycle.head,
                f"round close: --verification names {closures.VERIFY_1}; the chain ends at {cycle.head}\n",
            ),
            (status, json.loads(out)["verification_head"], err),
        )
        argv[argv.index("--verification") + 1] = "docs/impl-guides/none-such.md"
        status, out, _ = base.drive(*argv)
        self.assertEqual((1, ""), (status, out))

    def test_an_uncommitted_verification_changes_no_state(self) -> None:
        cycle = finished(self)
        before = cycle.state().summary()
        text = cycle.text(closures.VERIFY_1).replace("| verified |", "| failed |")
        closures.Cycle.write(cycle, closures.VERIFY_2, text)
        closures.Cycle.write(cycle, closures.VERIFY_1, text)
        self.assertEqual(before, cycle.state().summary())

    def asked(self, cycle: Package) -> tuple[int, dict[str, Any]]:
        """How many launch checks one `resume` asks, and what it prints."""
        with (
            patch.object(
                round_evidence,
                "repair_preflight",
                wraps=round_evidence.repair_preflight,
            ) as repair,
            patch.object(
                wave_driver,
                "_validate_outcome_observation",
                wraps=wave_driver._validate_outcome_observation,
            ) as outcome,
        ):
            status, state, _ = cycle.resume_()
        self.assertEqual(int(bool(state["contradictions"])), status)
        return repair.call_count + outcome.call_count, state

    def test_the_first_roots_effect_does_not_hold_the_second_roots_outcome(
        self,
    ) -> None:
        def split(path: str, text: str) -> str:
            if path == SOURCE:  # OP-02 is the second root's
                text = "\n".join(
                    line for line in text.split("\n") if not line.startswith("| OP-02")
                )
                text = re.sub(r"- Scope: .*", "- Scope: OP-01", text)
            return text.replace(
                f"**Source reports:** `{SOURCE}`",
                f"**Source reports:** `{SOURCE}`, `{ROOT_2}`",
            )

        cycle = Package(self, {A: (OP_1,), B: (f"{ROOT_2}#OP-02",)}, split)
        report = base.REPORT.format(name="second-source.md")
        cycle.put(ROOT_2, report.replace("OP-01", "OP-02"))
        cycle.verify("verified", "verified")
        cycle.row()
        effect = cycle.measure(OP_1, effect=OP_1, classification="C")
        cycle.row(f"{effect}#EFF-01")
        observed = wave_driver._validate_outcome_observation(
            cycle.root,
            git(cycle.root, "rev-parse", "HEAD"),
            cycle.ledger,
            guide=GUIDE,
            verification=str(cycle.head),
            source=ROOT_2,
        )
        self.assertEqual(2, observed["iteration"])

    def test_a_complete_cycle_may_read_a_measured_source_again(self) -> None:
        cycle = finished(self)
        state = cycle.state()
        self.assertEqual((True, None), (state.complete, state.due_outcome))
        # As an inline repair after the closing outcome owes one.
        ask = partial(wave_driver._require_due_outcome, state)
        ask(SOURCE, str(cycle.head))
        ask(OUTCOME, str(cycle.head))
        for source, head in ((SOURCE, closures.IMPL_1), (ROOT_2, str(cycle.head))):
            with self.assertRaises(wave_driver.WaveDriverError) as refused:
                ask(source, head)
            self.assertEqual(
                "WAVE_DRIVER_OUTCOME: no closing outcome is due",
                str(refused.exception).partition(";")[0],
            )

    def test_a_snapshot_nobody_can_read_is_named_and_hides_nothing(self) -> None:
        for text in ("[]", "{}", "not json"):
            with self.subTest(text=text):
                cycle = finished(self)
                kept = LostReferenceTests.snapshot(cycle).relative_to(cycle.root)
                cycle.squash(str(kept), text)
                status, resumed, _ = cycle.resume_()
                self.assertEqual(
                    (0, [f"{kept.name}: the retained snapshot of O(1) cannot be read"]),
                    (status, resumed["gaps"]),
                )

    def test_the_blocked_marker_alone_hides_no_failed_check(self) -> None:
        def marked(path: str, text: str) -> str:
            text = text.replace(
                "## Verification moment\n",
                f"## Verification moment\n{pre_admission_report.MARKER_LINE}\n",
            )
            return re.sub(r"\| quality gates \| PASS .*\n", gates.FAILED, text)

        cycle = finished(self, marked)
        self.assertEqual(
            (False, "gate"), (cycle.state().complete, cycle.state().next_step()[0])
        )

    def test_a_newest_row_that_differs_from_its_snapshot_is_named(self) -> None:
        cycle = Package(self)
        cycle.verify("verified", "partial")
        cycle.row(OP_2)
        self.assertEqual([], cycle.resume_()[1]["gaps"])
        kept = cycle.rows[-1]
        digest = re.findall(r"`([0-9a-f]{64})` · 1", kept)[0]
        cycle.squash("ledger.md", cycle.text("ledger.md").replace(digest, "0" * 64))
        gaps = cycle.resume_()[1]["gaps"]
        self.assertEqual(
            [
                f"ledger.md: O(1) says `{'0' * 64}` · 1 and its retained snapshot "
                f"`{digest}` · 1; the next observe refuses until they agree"
            ],
            gaps,
        )

    def test_only_a_due_launch_asks_its_check(self) -> None:
        unobserved = waiting(self, row=False, card=False)
        settled = Package(self, {A: (OP_1,)})
        settled.verify("verified")
        settled.row(terminator="round bound")
        settled.measure(OP_1)
        stopped = Package(self)
        stopped.verify("verified", "partial")
        stopped.row(OP_2, terminator="operator gate")
        for name, cycle, count in (
            ("complete", finished(self), 0),
            ("settled", settled, 0),
            ("stopped", stopped, 0),
            ("contradictory", raised(self), 0),
            ("not observed", unobserved, 0),
            ("a due repair", waiting(self, row=True, card=False), 1),
        ):
            with self.subTest(name):
                self.assertEqual(count, self.asked(cycle)[0])

    def test_the_first_attempt_of_a_package_asks_the_launch_check(self) -> None:
        count, state = self.asked(Package(self))
        self.assertEqual(
            (1, 1, "admitted guide: first attempt of the new guide"),
            (count, state["next_attempt"], state["next_action"]),
        )

    def test_a_first_attempt_with_only_a_held_card_names_the_decision(self) -> None:
        cycle = Package(
            self,
            {A: (OP_1,)},
            lambda path, text: text.replace(
                "### IMPL-1: Card 1\n",
                "### IMPL-1: Card 1\n\n**Decision needed:** which one?\n",
            ),
        )
        status, resumed, error = cycle.resume_()
        self.assertEqual(0, status, error)
        answer = round_evidence.repair_preflight(
            cycle.root, GUIDE, "none", cycle.ledger, None, [A]
        )
        self.assertEqual(
            (False, None, None, cycle_fold.WAITING),
            (
                answer["launch_admitted"],
                answer["state"]["next_attempt"],
                resumed["next_attempt"],
                resumed["next_action"],
            ),
        )
        self.assertEqual(f"{A}: waiting for a decision: which one?", answer["reason"])

    def test_a_first_attempt_may_take_a_part_of_its_plan(self) -> None:
        cycle = Package(self)
        # A large plan may start in parts; the card left out stays owed.
        part = round_evidence.repair_preflight(
            cycle.root, GUIDE, "none", cycle.ledger, None, [A]
        )
        self.assertEqual(
            (True, [A]), (part["launch_admitted"], part["attempted_cards"])
        )
        wave = round_evidence.repair_preflight(
            cycle.root,
            GUIDE,
            "none",
            cycle.ledger,
            None,
            [A],
            wave=True,
        )
        self.assertEqual(
            (True, [A]), (wave["launch_admitted"], wave["attempted_cards"])
        )
        self.assertIn(identity(B), named(cycle.state().owed))
        # Once the first part is verified, the next attempt takes the rest.
        cycle.verify("verified", "not checked")
        cycle.row(OP_2)
        state = cycle.resume_()[1]
        self.assertEqual(
            (False, [B], 2),
            (state["cycle_complete"], state["repair_selection"], state["next_attempt"]),
        )
        rest = round_evidence.repair_preflight(
            cycle.root, GUIDE, str(cycle.head), cycle.ledger, None, [B]
        )
        self.assertEqual(
            (True, [B]), (rest["launch_admitted"], rest["attempted_cards"])
        )

    def test_a_dirty_card_is_owed_first_and_a_left_out_one_may_wait(self) -> None:
        cycle = Package(self, {A: (OP_1,), B: (OP_2,)})
        cycle.verify("partial", "not checked")
        cycle.row(OP_1, OP_2)

        def ask(*cards: str) -> bool:
            return round_evidence.repair_preflight(
                cycle.root, GUIDE, str(cycle.head), cycle.ledger, None, cards
            )["launch_admitted"]

        self.assertEqual([A, B], cycle.resume_()[1]["repair_selection"])
        self.assertTrue(ask(A) and ask(A, B))
        with self.assertRaisesRegex(ValueError, "must equal the repair selection"):
            ask(B)

    def test_another_verification_of_one_attempt_lifts_no_stall(self) -> None:
        cycle = Package(self)
        cycle.verify("verified", "partial")
        cycle.row(OP_2)
        cycle.delivery(2, {A: "not checked", B: "partial"}, touch=("src/2.py",))
        cycle.row(OP_2)
        cycle.delivery(3, {A: "not checked", B: "partial"}, touch=("src/2.py",))
        cycle.row(OP_2)
        self.assertEqual("stall", cycle.state().stop)
        head = str(cycle.head)
        text = cycle.text(head)
        cycle.put(
            head.replace("-1330.md", "-1345.md"),
            text.replace("verifier-3", "verifier-9"),
        )
        self.assertEqual("stall", cycle.state().stop)

    def test_a_repeated_approval_changes_nothing_and_a_lower_one_is_named(
        self,
    ) -> None:
        cycle = Package(self)
        first = approve(cycle, 6)
        again = cycle.put(
            first.replace(".md", "-again.md"), cycle.text(first), "approve once more"
        )
        self.assertTrue(again)
        state = cycle.state()
        self.assertEqual((6, ()), (state.bound, state.contradictions))
        approve(cycle, 5)
        state = cycle.state()
        self.assertEqual((6, 1), (state.bound, len(state.contradictions)))

    def test_a_record_only_target_iv_keeps_its_first_pass(self) -> None:
        from tests.test_round_evidence import guide

        cycle = Package(self, {A: (OP_1,)})
        finding = f"| IV-01 | Gap | medium | `{A}` | src/1.py | unread | repair |\n"
        head = cycle.verify("verified", ivs=finding)
        target = f"{head}#IV-01"
        cycle.row(target)
        later = cycle.replan(head, target)
        plan = guide(("Agent 1", "IMPL-1", "none"))
        cycle.rework(
            later,
            "## Handoff",
            f"{plan[plan.index('## Execution plan') :]}\n## Handoff",
        )
        status, resumed, error = cycle.resume_()
        self.assertEqual(0, status, error)
        self.assertEqual(
            "admitted target-IV replan: first attempt of the new guide",
            resumed["next_action"],
        )
        self.assertEqual(
            ["IMPL-1"],
            round_evidence.prepare_attempt_cards(
                cycle.root, later, cycle.text(later), 1, ["IMPL-1"], head, None
            ),
        )

    def test_the_plan_the_repair_and_the_reading_of_an_effect_are_due_launches(
        self,
    ) -> None:
        # Each asks the check of its own launch, also where the budget is spent, with
        # the outcomes and the accounting named or only read from HEAD.
        for bound in (3, 2):
            cycle = Package(
                self,
                {A: (OP_1,)},
                lambda _, text, bound=bound: re.sub(
                    r"(Round bound:\*\* |Delivery round:\*\* \d of )3",
                    rf"\g<1>{bound}",
                    text,
                ),
            )
            cycle.verify("verified")
            cycle.row()
            outcome, accounting = cycle.add_effect_outcome()
            effect, first = f"{outcome}#EFF-01", str(cycle.head)
            kept = cycle.root / ".git/accounting.json"
            kept.write_text(json.dumps(accounting))
            cycle.row(effect)

            given = ["--outcome", outcome, "--outcome-accounting", str(kept)]

            def due(cycle: Package, *head: str, given: Any = given) -> set[str]:
                argv = cycle.argv()
                if head:
                    argv[argv.index("--verification") + 1] = head[0]
                answers = [base.drive(*argv, *more) for more in ([], given)]
                self.assertEqual([0, 0], [status for status, _, _ in answers])
                return {json.loads(out)["next_action"] for _, out, _ in answers}

            plan = "plan the remaining emitted effects; success is not established"
            self.assertEqual({plan}, due(cycle))
            evidence = "docs/cycle-state/evidence/accounting.json"
            cycle.put(evidence, json.dumps(accounting))
            self.assertEqual({plan}, due(cycle))
            cycle.replan(outcome, effect)
            attempt = "admitted EFF replan: first attempt of the new guide"
            self.assertEqual({attempt}, due(cycle, first))
            cycle.sources = {f"{EFFECT_GUIDE}#IMPL-1": (effect,)}
            cycle.verify("verified", guide=EFFECT_GUIDE)
            cycle.row(guide=EFFECT_GUIDE)
            reading = "fresh independent closing outcome required for the verified "
            self.assertEqual({f"{reading}effect branch"}, due(cycle))

    def test_effects_of_effects_replay_in_the_order_of_the_chain(self) -> None:
        # The later outcome's name sorts before the earlier one's.
        def wider(_: str, text: str) -> str:
            return re.sub(r"(Round bound:\*\* |\*\* \d of )3", r"\g<1>6", text)

        cycle = Package(self, {A: (OP_1,)}, wider)
        cycle.verify("verified")
        cycle.row()
        guide, ref, source, rows = GUIDE, OP_1, SOURCE, []
        for turn, name in enumerate(("source", "z", "a"), 1):
            path = f"docs/audits/outcome-review-{name}-20260101-1{turn + 5}00.md"
            cycle.measure(
                ref,
                source=source,
                path=path,
                owner=name,
                effect=ref,
                classification="not read",
            )
            row = next(x for x in cycle.text(path).splitlines() if "| EFF-01 |" in x)
            source, ref = path, f"{path}#EFF-01"
            seen = {
                "path": path,
                "sha256": hashlib.sha256((cycle.root / path).read_bytes()).hexdigest(),
                "supports": ["subject", "prior_cycle_count", "current_cycle_cost"],
                "reason": "fixture",
            }
            rows.append(
                {
                    "ref": ref,
                    "subject": row.strip("| ").partition(" | ")[2],
                    "prior_cycle_count": turn - 1,
                    "current_cycle_cost": turn,
                    "provenance": [seen],
                }
            )
            cycle.put(
                "docs/cycle-state/evidence/accounting.json",
                json.dumps(
                    {"schema": "outcome-entering-ref-accounting-v1", "rows": rows}
                ),
            )
            cycle.row(ref, guide=guide)
            with self.subTest(turn=turn):
                self.assertEqual(
                    "plan the remaining emitted effects; success is not established",
                    json.loads(base.drive(*cycle.argv())[1])["next_action"],
                )
            guide = f"docs/impl-guides/effect-{turn}-guide.md"
            cycle.replan(path, ref, guide=guide)
            cycle.sources = {f"{guide}#IMPL-1": (ref,)}
            cycle.verify("verified", guide=guide)
            cycle.row(guide=guide)

    def test_a_due_repair_prints_the_command_its_check_admits(self) -> None:
        cycle = waiting(self, row=True, card=False)
        _, state = self.asked(cycle)
        self.assertEqual(
            ([identity(B)], 2), (state["repair_selection"], state["next_attempt"])
        )
        self.assertIn(str(cycle.head), json.dumps(state["repair_invocation"]))
        admitted = round_evidence.repair_preflight(
            cycle.root, GUIDE, str(cycle.head), cycle.ledger, None, ["IMPL-2"]
        )
        self.assertIs(admitted["launch_admitted"], True)

    def test_a_legacy_copy_in_the_ledger_describes_the_same_repair(self) -> None:
        cycle = Package(self)
        row = f"| IV-01 | Gap | medium | `{A}` | src/1.py | reader drift | repair |\n"
        origin = f"{cycle.verify('partial', 'verified', ivs=row)}#IV-01"
        cycle.row(OP_1, origin)
        cycle.edit = reworded(
            closures.VERIFY_2,
            "\n**Previous verification",
            "\n- **Previous verification",
        )
        feedback = cycle.verify(
            "partial",
            "not checked",
            ivs=row.replace("reader drift", f"carried from `{origin}`"),
        )
        carried = f"{feedback}#IV-01"
        cycle.row(OP_1, origin, carried, targets=(OP_1, carried))
        cards = [identity(A)]
        admitted = round_evidence.repair_preflight(
            cycle.root, GUIDE, feedback, cycle.ledger, None, cards
        )
        self.assertEqual(
            (True, 3, cards),
            (
                admitted["launch_admitted"],
                admitted.get("delivery_round"),
                admitted.get("attempted_cards"),
            ),
            admitted["reason"],
        )

    def test_a_waiting_card_leaves_the_other_card_due_for_repair(self) -> None:
        count, state = self.asked(waiting(self, row=False))
        self.assertEqual(
            (0, True), (count, state["next_action"].startswith("write O(1): "))
        )
        cycle = waiting(self, row=True)
        count, state = self.asked(cycle)
        self.assertEqual(
            (
                1,
                [identity(B)],
                f"/start-impl {GUIDE} IMPL-2 {cycle.head}",
                2,
                owing(C, OP_1, OP_2, OP_3)[1],
            ),
            (
                count,
                state["dirty"],
                state["repair_invocation"],
                state["next_attempt"],
                named(state["owed"]),
            ),
        )
        self.assertEqual({identity(C): "which one?"}, state["awaiting_decision"])
        cycle.verify("not checked", "verified", "not checked")
        cycle.row(OP_3)
        status, state, error = cycle.resume_()
        self.assertEqual(0, status, error)
        self.assertEqual(cycle_fold.WAITING, state["next_action"])
        self.assertFalse(state["cycle_complete"])
        refused = round_evidence.repair_preflight(
            cycle.root, GUIDE, str(cycle.head), cycle.ledger, None, [C]
        )
        self.assertEqual(
            (False, None, None),
            (
                refused["launch_admitted"],
                refused["state"]["next_attempt"],
                state["next_attempt"],
            ),
        )
        cycle.put(
            "docs/audits/operator-decisions-20260101-1300.md",
            "# Decisions\n\n## Decisions\n\n"
            "| Decision | Question | Answer | Approved scope | Operator | Status |\n"
            "|---|---|---|---|---|---|\n"
            f"| G-1 | `{C}`: which one? | first | IMPL-3 | operator | approved |\n",
        )
        cycle.verify("not checked", "not checked", "verified")
        cycle.row()
        clean = cycle.resume_()[1]
        self.assertEqual(({}, []), (clean["awaiting_decision"], clean["dirty"]))

    def test_a_target_iv_does_not_replan_past_a_held_card(self) -> None:
        cycle = waiting(self, row=True)
        finding = f"| IV-01 | Gap | medium | `{B}` | src/2.py | unread | repair |\n"
        feedback = cycle.verify("not checked", "verified", "not checked", ivs=finding)
        ref = f"{feedback}#IV-01"
        cycle.row(OP_3, ref)
        status, state, err = cycle.resume_()
        self.assertEqual(0, status, err)
        self.assertEqual([ref], state["open_target_ivs"])
        self.assertEqual({C: "which one?"}, state["awaiting_decision"])
        self.assertEqual(cycle_fold.WAITING, state["next_action"])
        self.assertFalse(state["cycle_complete"])


class ReplanAdmissionTests(unittest.TestCase):
    """A replacement guide is judged by what stood when it was committed."""

    IV = "| IV-01 | Gap | medium | holistic | src/1.py | broken | repair |\n"
    REPLAN = "docs/impl-guides/replan-guide.md"
    LATER = "docs/audits/reader-adjudication-20260101-1700.md"

    def open_iv(self) -> tuple[Package, str]:
        cycle = Package(self)
        cycle.verify("verified", "verified", ivs=self.IV)
        ref = f"{cycle.head}#IV-01"
        cycle.row(ref)
        return cycle, ref

    def admitted(self, cycle: Package, guide: str) -> dict[str, Any]:
        answer = round_evidence.repair_preflight(
            cycle.root, guide, str(cycle.head), cycle.ledger, None, None
        )
        self.assertEqual(
            answer["launch_admitted"],
            cycle.state().next_step()[0] == "repair",
            answer["reason"],
        )
        return answer

    def test_an_iv_found_after_the_plan_waits_for_the_next_one(self) -> None:
        cycle, ref = self.open_iv()
        cycle.replan(str(cycle.head), ref, guide=self.REPLAN)
        cycle.put(self.LATER, adjudication(GUIDE, self.LATER))
        cycle.row(ref, f"{self.LATER}#IV-01", guide=self.REPLAN)
        self.assertTrue(self.admitted(cycle, self.REPLAN)["launch_admitted"])

    def test_a_plan_leaves_out_no_iv_that_stood_before_it(self) -> None:
        cycle, ref = self.open_iv()
        cycle.put(self.LATER, adjudication(GUIDE, self.LATER))
        cycle.row(ref, f"{self.LATER}#IV-01")
        text = cycle.text(cycle.replan(str(cycle.head), ref, guide=self.REPLAN))
        answer = self.admitted(cycle, self.REPLAN)
        self.assertFalse(answer["launch_admitted"])
        self.assertIn(f"no card names {self.LATER}#IV-01;", answer["reason"])
        # The draft says so too, however many commits came before it.
        git(cycle.root, "reset", "-q", "--hard", "HEAD~1")
        for number in range(12):
            cycle.put("ledger.md", cycle.text("ledger.md") + f"\nLog {number}\n")
        cycle.write(self.REPLAN, text)
        refused = subject.prospective_replan_errors(
            cycle.root, self.REPLAN, ledger=cycle.ledger, text=text
        )
        self.assertIn(f"no card names {self.LATER}#IV-01;", refused[0])

    def test_the_correction_of_a_plan_with_two_sources_is_admitted(self) -> None:
        cycle, ref = self.open_iv()
        cycle.replan(f"{cycle.head}`, `{GUIDE}", ref, guide=self.REPLAN)
        self.assertFalse(self.admitted(cycle, self.REPLAN)["launch_admitted"])
        second = "docs/impl-guides/second-replan-guide.md"
        cycle.replan(str(cycle.head), ref, guide=second)
        self.assertTrue(self.admitted(cycle, second)["launch_admitted"])

    def test_a_second_version_with_the_same_facts_is_no_lost_document(self) -> None:
        cycle, ref = self.open_iv()
        cycle.replan(str(cycle.head), ref, guide=self.REPLAN)
        title = "# Implementation guide\n"
        cycle.rework(self.REPLAN, title, f"{title}\nOne sentence of prose.\n")
        self.assertTrue(self.admitted(cycle, self.REPLAN)["launch_admitted"])

    def test_an_iv_the_head_dropped_is_named_instead_of_a_plan_for_it(self) -> None:
        cycle = Package(self)
        cycle.verify("verified", "partial", ivs=self.IV)
        ref = f"{cycle.head}#IV-01"
        cycle.row(OP_2, ref)
        cycle.verify("not checked", "verified")
        cycle.row(ref)
        # The Goal ends BLOCKED on this null: only the operator has a next act.
        self.assertIsNone(cycle.resume_()[1]["next_attempt"])
        step, action = cycle.state().next_step()
        self.assertEqual(
            (
                None,
                f"{identity(ref)}: open, and {cycle.head} neither carries nor resolves "
                "it, so no replan of it is admitted; an operator decision row closes it",
            ),
            (step, action),
        )

    def test_an_effect_read_at_the_head_goes_before_a_later_iv(self) -> None:
        cycle = Package(self, {A: (OP_1,)})
        cycle.verify("verified")
        cycle.row()
        outcome = cycle.measure(OP_1, effect=OP_1, classification="C")
        effect, late = f"{outcome}#EFF-01", f"{self.LATER}#IV-01"
        cycle.put(self.LATER, adjudication(GUIDE, self.LATER))
        cycle.row(effect, late)
        self.assertEqual(
            (
                "replan",
                "plan the remaining emitted effects; success is not established",
            ),
            cycle.state().next_step(),
        )
        text = cycle.text(cycle.replan(str(cycle.head), late, guide=self.REPLAN))
        git(cycle.root, "reset", "-q", "--hard", "HEAD~1")
        cycle.write(self.REPLAN, text)
        refused = subject.prospective_replan_errors(
            cycle.root, self.REPLAN, ledger=cycle.ledger, text=text
        )
        self.assertEqual(
            [
                f"{identity(effect)}: this effect was read at {cycle.head} and comes "
                "first; a replan of the IV would move that head"
            ],
            refused,
        )
        (cycle.root / self.REPLAN).unlink()
        cycle.replan(outcome, effect)
        self.assertTrue(self.admitted(cycle, EFFECT_GUIDE)["launch_admitted"])


class ProgressStateTests(unittest.TestCase):
    """The State line, and a guide outside a Goal package."""

    def line(self, root: Path, guide: str = GUIDE) -> str:
        display = subject.render_progress(root, guide)["display"]
        (line,) = [x for x in display.splitlines() if x.startswith("**State:** ")]
        return str(line.removeprefix("**State:** "))

    def test_progress_uses_the_live_ledger_beside_a_legacy_closing_copy(self) -> None:
        cycle = finished(self)
        cycle.row(terminator="operator gate")
        live = cycle.text("ledger.md")
        cycle.move("ledger.md", "docs/cycle-state/live-ledger.md")
        cycle.put(
            "docs/impl-guides/review-cycle-closing-ledger.md",
            "# Review Cycle ledger — presentation verification residuals\n\n"
            "**Final state:** success\n"
            + live.replace("| operator gate |", "| success |"),
        )
        status, out, err = base.drive(
            "progress", "--root", str(cycle.root), "--guide", GUIDE, "--json"
        )
        self.assertEqual(0, status, err)
        self.assertTrue(
            any(
                line.startswith("**State:** settled after a stop: operator gate")
                for line in json.loads(out)["display"].splitlines()
            ),
            out,
        )

    def test_the_state_line_of_four_states(self) -> None:
        self.assertEqual("complete", self.line(finished(self).root))
        owed = Package(self)
        owed.verify("verified", "verified")
        self.assertEqual(
            f"2 owed, first {identity(OP_1)}: no closing outcome of "
            f"{identity(SOURCE)} measures it",
            self.line(owed.root),
        )
        settled = Package(self, {A: (OP_1,)})
        settled.verify("verified")
        settled.row(terminator="stall")
        settled.measure(OP_1)
        self.assertEqual("settled after a stop: stall", self.line(settled.root))
        contradictory = raised(self)
        self.assertEqual(
            "contradictions: " + "; ".join(contradictory.state().contradictions),
            self.line(contradictory.root),
        )

    def test_a_guide_off_the_route_has_no_figures_and_never_a_zero(self) -> None:
        cycle = Package(self)
        cycle.verify("verified", "verified")
        cycle.row()
        effect = cycle.measure(effect=OP_1) + "#EFF-01"
        cycle.row(effect)
        ends = [
            cycle.replan(OUTCOME, effect, guide=path)
            for path in (EFFECT_GUIDE, EFFECT_GUIDE.replace(".md", "-again.md"))
        ]
        cards = ("plan", "taken this round", "closed this cycle")
        (route,) = [
            part.guide.path
            for part in cycle.state().chain.segments
            if part.guide.path in ends
        ]
        for guide in (GUIDE, *ends):
            with self.subTest(guide=guide):
                shown = subject.render_progress(cycle.root, guide)
                rows = {row["level"]: row for row in shown["rows"]}
                on_route = guide in (GUIDE, route)
                self.assertEqual(on_route, shown["verified"] is not None)
                for level in cards:
                    self.assertEqual(
                        (on_route, not on_route),
                        (
                            rows[level]["done"].isdigit(),
                            rows[level]["reason"].startswith("unavailable — "),
                        ),
                    )
        self.assertEqual(2, subject.render_progress(cycle.root, GUIDE)["verified"])

    def test_a_missing_writer_commit_is_printed_beside_complete(self) -> None:
        cycle = written(self, "head does not exist")
        (gap,) = cycle.state().gaps
        self.assertTrue(gap.startswith(f"{closures.VERIFY_1}: "), gap)
        self.assertEqual(f"complete; {gap}", self.line(cycle.root))
        status, resumed, _ = cycle.resume_()
        self.assertEqual(
            (0, True, [gap]), (status, resumed["cycle_complete"], resumed["gaps"])
        )

    def test_an_absent_head_without_a_writer_receipt_stays_refused(self) -> None:
        def absent(path: str, text: str) -> str:
            if path != closures.VERIFY_1:
                return text
            old = subject.report_preflight.admission_payload(text)[0]
            record = json.loads(old)
            record["admitted_writer_rows"][0]["final_head"] = "f" * 40
            return text.replace(old, subject.canonical_json(record))

        cycle = finished(self, absent)
        status, resumed, _ = cycle.resume_()
        self.assertEqual((1, []), (status, resumed["gaps"]))
        self.assertTrue(
            any(
                entry.startswith(f"{closures.VERIFY_1}: ")
                for entry in resumed["contradictions"]
            ),
            resumed["contradictions"],
        )

    def test_a_guide_without_a_goal_doc_renders_every_row(self) -> None:
        cycle = finished(self)
        other = "docs/impl-guides/plain-guide.md"
        cycle.put(other, "# Implementation guide\n\n### IMPL-1: Alone\n")
        status, out, _ = base.drive(
            "progress", "--root", str(cycle.root), "--guide", other, "--json"
        )
        rows = [row["level"] for row in json.loads(out)["rows"]]
        self.assertEqual((0, list(subject.PROGRESS_LEVELS)), (status, rows))

    def test_the_rendered_line_is_a_progress_cell(self) -> None:
        cycle = finished(self)
        line = subject.render_progress(cycle.root, GUIDE)["eli5"]
        row = cycle.rows[-1]
        cycle.rework("ledger.md", row, row.replace("| measured |", f"| {line} |"))
        self.assertEqual(line, subject.read_progress_cell(cycle.ledger))


def second_report(cycle: Package) -> str:
    """A re-measurement of the first round that carries its IV, not yet committed."""
    head = closures.VERIFY_1
    text = cycle.text(head)
    before, _, rest = text.partition("\n## Findings\n")
    after = "\n## Card verification\n" + rest.partition("\n## Card verification\n")[2]
    carried = (
        "\n## Carried target IVs\n| Finding | Card |\n|---|---|\n"
        f"| `{head}#IV-01` | `{A}` |\n"
    )
    return (
        (before + carried + after)
        .replace(
            "verification-chain head:** `none`", f"verification-chain head:** `{head}`"
        )
        .replace("`, `none`\n", f"`, `{head}`\n", 1)
        .replace("**Previous verification", "- **Previous verification")
        .replace("verifier-1", "verifier-2")
        .replace("- Scope: IV-01, ", f"- Scope: `{head}#IV-01`, ")
    )


class VerificationDraftTests(unittest.TestCase):
    """A verification draft answers for its cards, open IVs, downgrades and head."""

    SECOND = closures.VERIFY_1.replace("-1130.md", "-1230.md")

    def dirty(self) -> Package:
        """`A` verified with an open IV, `B` verified, `C` partial."""
        cycle = Package(self, {A: (OP_1,), B: (OP_2,), C: (OP_3,)})
        cycle.verify(
            "verified",
            "verified",
            "partial",
            ivs=f"| IV-01 | Gap | medium | `{A}` | `src/1.py` | broken | repair |\n",
        )
        cycle.row(OP_3, f"{closures.VERIFY_1}#IV-01")
        return cycle

    def asked(self, cycle: Package, text: str) -> list[str]:
        return cycle_fold.draft_refusals(cycle.root, self.SECOND, text)

    def test_a_verified_card_needs_attempt_or_prior_verification(self) -> None:
        def shape(path: str, text: str) -> str:
            if path != closures.IMPL_2:
                return text
            return (
                text.replace(
                    "\n## Card results",
                    (
                        f"\n## Summary\n\n- **Invocation mode:** repair\n"
                        f"- **Attempted card subset:** `{B}`\n\n## Card results"
                    ),
                )
                .replace(f"| `{A}` | implemented | product change |\n", "")
                .replace(f"`{A}`, `{B}`", f"`{B}`")
            )

        cycle = Package(self, edit=shape)
        cycle.verify("partial", "partial")
        cycle.row(OP_1, OP_2)
        head = cycle.verify("verified", "partial")
        draft = cycle.text(head)
        implementation = cycle.text(closures.IMPL_2)
        git(cycle.root, "reset", "--quiet", "--hard", "HEAD~1")
        cycle.put(closures.IMPL_2, implementation)
        reason = f"{identity(A)}: was neither attempted nor previously verified"
        self.assertIn(
            reason,
            subject.report_preflight.draft_errors(
                draft, artifact_path=head, role="verification", root=cycle.root
            ),
        )
        cycle.put(head, draft)
        cycle.row(OP_2)
        status, resumed, err = cycle.resume_()
        self.assertEqual(0, status, err)
        with redirect_stderr(io.StringIO()) as output:
            refused = round_evidence.main(
                cycle.argv("repair-preflight", "--cards", "IMPL-2")
            )
        self.assertEqual(
            ([identity(A), identity(B)], [], 1),
            (resumed["dirty"], resumed["contradictions"], refused),
        )
        self.assertIn(reason, "\n".join(resumed["gaps"]))
        self.assertIn(identity(A), output.getvalue())

        cycle.verify("verified", "verified")
        resumed = cycle.resume_()[1]
        self.assertEqual([identity(A), identity(B)], resumed["verified"])
        self.assertIn(reason, "\n".join(resumed["gaps"]))

    def launch_fixture(self, edit: Callable[[str, str], str] | None = None) -> Package:
        from tests.test_round_evidence import guide

        def with_plan(path: str, text: str) -> str:
            if path == GUIDE:
                plan = guide(
                    ("Agent 1", "IMPL-1", "src/1.py"),
                    ("Agent 2", "IMPL-2", "src/2.py"),
                )
                text += "\n" + plan[plan.index("## Execution plan") :]
            return edit(path, text) if edit else text

        return Package(self, edit=with_plan)

    def launch_until_model(self, cycle: Package, report: str = closures.IMPL_1) -> None:
        class ModelBoundary(Exception):
            pass

        with (
            patch("tools.claude_models.capture", side_effect=ModelBoundary),
            self.assertRaises(ModelBoundary),
        ):
            self.launch(cycle, report)

    def launch(self, cycle: Package, report: str = closures.IMPL_1) -> None:
        wave_driver.launch_verify(
            root=cycle.root,
            inputs=wave_driver.LaunchVerifyInputs(
                guide=GUIDE,
                report=report,
                head=git(cycle.root, "rev-parse", "HEAD"),
                wave=1,
                integration_base=None,
                captures=(),
                collections=(),
                required_readings=cycle.root / "readings.json",
                model="opus",
                effort="xhigh",
                run_nonce="independent-reading",
                out=cycle.root / "launch",
                target=None,
            ),
        )

    def test_same_attempt_verification_cannot_cross_failed_regression_without_act(
        self,
    ) -> None:
        cycle = self.launch_fixture(NothingUnsaidTests.failing)
        cycle.verify("failed", "failed")
        cycle.row(OP_1, OP_2)
        self.assertTrue(cycle.state().gated)
        with self.assertRaisesRegex(wave_driver.WaveDriverError, "GLOBAL GATE"):
            self.launch(cycle)
        draft = cycle.text(closures.VERIFY_1).replace("`none`", f"`{cycle.head}`")
        self.assertTrue(
            any("GLOBAL GATE" in reason for reason in self.asked(cycle, draft))
        )

    def test_open_iv_with_clean_cards_routes_to_replan_before_remeasurement(
        self,
    ) -> None:
        cycle = self.launch_fixture()
        head = cycle.verify(
            "verified",
            "verified",
            ivs=f"| IV-01 | Gap | medium | `{A}` | src/1.py | broken | repair |\n",
        )
        cycle.row(f"{head}#IV-01")
        current = cycle.resume_()[1]
        self.assertEqual([], current["dirty"])
        self.assertEqual([f"{head}#IV-01"], current["open_target_ivs"])
        self.assertIn("replan", cycle.state().next_step()[1])
        with self.assertRaisesRegex(wave_driver.WaveDriverError, "replanned guide"):
            self.launch(cycle)
        self.assertTrue(
            any(
                "replanned guide" in reason
                for reason in self.asked(cycle, second_report(cycle))
            )
        )
        report = cycle.text(closures.IMPL_1).replace("`none`", f"`{head}`", 1)
        cycle.put(
            closures.IMPL_2, report, "write an implementation report without replanning"
        )
        with self.assertRaisesRegex(wave_driver.WaveDriverError, "replanned guide"):
            self.launch(cycle, closures.IMPL_2)

    def test_same_attempt_remeasurement_does_not_spend_a_delivery_round(self) -> None:
        cycle = self.launch_fixture()
        cycle.verify("verified", "partial")
        cycle.row(OP_2)
        state = cycle.state()
        self.assertEqual((1, [identity(B)]), (state.spent, sorted(state.cards.dirty)))
        self.launch_until_model(cycle)
        draft = cycle.text(closures.VERIFY_1).replace("`none`", f"`{cycle.head}`")
        draft = draft.replace("verifier-1", "remeasurement").replace(
            "| partial |", "| verified |"
        )
        self.assertEqual([], self.asked(cycle, draft))
        cycle.put(self.SECOND, draft, "remeasure the same reports")
        self.assertEqual(state.spent, cycle.state().spent)
        self.assertEqual(frozenset(), cycle.state().cards.dirty)

    def test_an_older_attempt_named_beside_the_newest_backs_no_verdict(self) -> None:
        cycle = Package(self)
        cycle.verify("partial", "partial")
        cycle.row(OP_1, OP_2)
        head = cycle.verify("not checked", "verified")
        cycle.put(
            head,
            cycle.text(head)
            .replace("not checked", "verified")
            .replace(
                "**Source:**",
                f"**Implementation report:** `{closures.IMPL_1}`\n**Source:**",
                1,
            ),
        )
        resumed = cycle.resume_()[1]
        self.assertEqual(
            (False, [identity(A)]), (resumed["cycle_complete"], resumed["dirty"])
        )

    def test_a_split_attempt_reads_the_cards_from_both_named_reports(self) -> None:
        cycle = Package(self)
        head = cycle.verify("verified", "verified")
        draft = cycle.text(head)
        implementation = cycle.text(closures.IMPL_1)
        git(cycle.root, "reset", "--quiet", "--hard", "HEAD~1")
        first = closures.IMPL_1.replace("-1100.md", "-1050.md")
        for path, omitted in ((first, B), (closures.IMPL_1, A)):
            cycle.put(
                path,
                implementation.replace(
                    f"| `{omitted}` | implemented | product change |\n", ""
                ).replace(f"`{A}`, " if omitted == A else f", `{B}`", ""),
            )
        cycle.put(
            head,
            draft.replace(
                "**Source:**", f"**Implementation report:** `{first}`\n**Source:**", 1
            ),
        )
        resumed = cycle.resume_()[1]
        self.assertEqual(
            (1, [identity(A), identity(B)], []),
            (resumed["spent_rounds"], resumed["verified"], resumed["gaps"]),
        )

    def test_verifier_cannot_start_with_an_unreadable_measurement_supplement(
        self,
    ) -> None:
        cycle = self.launch_fixture(
            lambda path, text: (
                text
                + "\n**Measurement repair supplement:** `docs/impl-guides/missing.md`\n"
                if path == closures.IMPL_1
                else text
            )
        )
        cycle.verify("verified", "verified")
        implementation = cycle.text(closures.IMPL_1)
        git(cycle.root, "reset", "--quiet", "--hard", "HEAD~1")
        cycle.put(closures.IMPL_1, implementation)
        self.assertIn(
            "measurement repair supplement needs a previous verification",
            "\n".join(cycle.state().contradictions),
        )
        with self.assertRaisesRegex(
            wave_driver.WaveDriverError,
            "measurement repair supplement needs a previous verification",
        ):
            self.launch_until_model(cycle)

    def test_verification_draft_measures_the_latest_attempts_cards(self) -> None:
        cycle = self.launch_fixture(
            lambda _path, text: text.replace(
                "**Round bound:** 3", "**Round bound:** 2"
            ).replace(" of 3\n", " of 2\n")
        )
        cycle.verify("verified", "partial")
        cycle.row(OP_2)
        head = cycle.delivery(2, {A: "not checked", B: "verified"}, touch=("src/2.py",))
        draft = cycle.text(head)
        report = head.replace("-verify-report-", "-impl-report-").replace(
            "-1230.md", "-1200.md"
        )
        implementation = cycle.text(report)
        git(cycle.root, "reset", "--quiet", "--hard", "HEAD~1")
        cycle.put(report, implementation)
        state = cycle.state()
        self.assertEqual((True, 2, 2), (state.running, state.spent, state.bound))
        with self.assertRaisesRegex(
            wave_driver.WaveDriverError, "latest implementation report"
        ):
            self.launch(cycle)
        self.launch_until_model(cycle, report)
        self.assertEqual([], self.asked(cycle, draft))
        remeasured = draft.replace(f"| `{A}` | not checked |", f"| `{A}` | verified |")
        declared_attempt = (
            remeasured + f"\n## Verification chain\n- Attempted set: `{A}`\n"
        )
        published = subject.report_preflight.draft_errors(
            declared_attempt,
            artifact_path=self.SECOND,
            role="verification",
            root=cycle.root,
        )
        self.assertEqual(
            [
                f"a card measured outside the attempted set must be listed by exact ref in `Re-measured set`: {B}"
            ],
            [reason for reason in published if "Re-measured set" in reason],
        )
        remeasured += f"\n## Verification chain\n- Re-measured set: `{A}`\n"
        self.assertEqual([], self.asked(cycle, remeasured))
        foreign_package = draft.replace(
            f"`{GOAL}`", "`docs/impl-guides/foreign-goal.md`"
        )
        self.assertTrue(
            any(
                "another Goal package" in reason
                for reason in self.asked(cycle, foreign_package)
            )
        )
        self.assertTrue(
            any(
                "attempted by this report" in reason
                for reason in self.asked(
                    cycle,
                    draft.replace(f"| `{B}` | verified |", f"| `{B}` | not checked |"),
                )
            )
        )
        foreign = draft.replace(
            f"| `{A}` | not checked | independently read |",
            f"| `{A}` | not checked | independently read |\n"
            "| `docs/impl-guides/foreign.md#IMPL-1` | verified | independently read |",
        )
        self.assertTrue(
            any(
                "neither attempted nor previously verified" in reason
                for reason in self.asked(cycle, foreign)
            )
        )
        cycle.put(head, remeasured)
        resumed = cycle.resume_()[1]
        self.assertEqual(
            ([identity(A), identity(B)], []), (resumed["verified"], resumed["gaps"])
        )

    def test_each_defect_has_one_reason_and_a_committed_copy_leaves_it_open(
        self,
    ) -> None:
        iv = identity(f"{closures.VERIFY_1}#IV-01")
        good = second_report(self.dirty()).replace(
            f"| `{C}` | partial |", f"| `{C}` | verified |"
        )
        row = f"| `{B}` | verified |"
        for name, text, subject_ in (
            ("sound", good, None),
            (
                "an open IV is dropped",
                good.replace(f"| `{closures.VERIFY_1}#IV-01` | `{A}` |\n", "").replace(
                    f"- Scope: `{closures.VERIFY_1}#IV-01`, ", "- Scope: "
                ),
                iv,
            ),
            (
                "a verified card fails without an IV",
                good.replace(row, f"| `{B}` | failed |"),
                identity(B),
            ),
            (
                "another head",
                good.replace(
                    f"chain head:** `{closures.VERIFY_1}`", "chain head:** `none`"
                ),
                self.SECOND,
            ),
        ):
            with self.subTest(name):
                cycle = self.dirty()
                reasons = self.asked(cycle, text)
                self.assertEqual(
                    [] if subject_ is None else [identity(subject_)],
                    [identity(reason.partition(": ")[0]) for reason in reasons],
                )
                cycle.put(self.SECOND, text, "the second verification")
                status, state, _ = cycle.resume_()
                if subject_ == iv:
                    self.assertEqual((0, [iv]), (status, state["open_target_ivs"]))
                elif subject_ == identity(B):
                    self.assertEqual((0, True), (status, identity(B) in state["dirty"]))
                elif subject_ is None:
                    # What the draft check admits, the launch check accepts.
                    cycle.head = self.SECOND
                    cycle.row(f"{closures.VERIFY_1}#IV-01")
                    self.assertEqual(
                        identity(self.SECOND), cycle.resume_()[1]["verification_head"]
                    )

    def test_a_card_without_a_row_is_named_and_reads_not_checked(self) -> None:
        def dropped(path: str, text: str) -> str:
            if "-verify-report-" not in path:
                return text
            return text.replace(f"| `{B}` | verified | independently read |\n", "")

        sound = Package(self)
        sound.verify("verified", "verified")
        draft = dropped(closures.VERIFY_1, sound.text(closures.VERIFY_1))
        git(sound.root, "reset", "--quiet", "--hard", "HEAD~1")
        self.assertEqual(
            [identity(B)],
            [
                identity(reason.partition(": ")[0])
                for reason in cycle_fold.draft_refusals(
                    sound.root, closures.VERIFY_1, draft
                )
            ],
        )
        sound.write(".git/draft.md", draft)
        status, out, _ = base.drive(
            *("preflight", "--root", str(sound.root), "--role", "verification"),
            *("--artifact-path", closures.VERIFY_1),
            *("--draft", str(sound.root / ".git/draft.md")),
        )
        self.assertEqual(1, status)
        self.assertTrue(
            any(identity(B) in identity(error) for error in json.loads(out)["errors"])
        )
        cycle = Package(self, edit=dropped)
        cycle.verify("verified", "verified")
        status, state, _ = cycle.resume_()
        self.assertEqual(
            (1, True),
            (status, any(entry.startswith(identity(B)) for entry in state["owed"])),
        )


class ComputedRowTests(unittest.TestCase):
    """`observe` writes what the state gives: the waiting card, and success."""

    def observe(self, cycle: Package, ledger: Path, number: int, *flags: str):
        return base.drive(*cycle.observe_args(ledger, number, *flags))

    def test_removing_a_gate_before_the_first_wave_can_resume(self) -> None:
        cycle = Package(self)
        for number, terminator in ((1, "operator gate"), (2, "none")):
            argv = cycle.observe_args(
                cycle.ledger,
                number,
                *("--delivery-round", "0", "--phase", "implement", "--round-cost", "0"),
                *("--terminator", terminator),
            )
            result = subprocess.run(
                [sys.executable, subject.__file__, *argv],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(0, result.returncode, result.stderr)
            cycle.commit(f"O({number})")
        row = cycle_fold.read_ledger(cycle.text("ledger.md")).rows[-1]
        status, state, err = cycle.resume_()
        self.assertEqual(
            ("0", "implement", "none", 0, None, 1),
            (
                row["Delivery round"],
                row["Phase"],
                row["Terminator"],
                status,
                state["stop_reason"],
                state["next_attempt"],
            ),
            err,
        )

    def test_a_gate_and_its_release_leave_the_quiet_round_count_alone(self) -> None:
        for result, targets, final_stop in (
            ("partial", (OP_1, OP_2), "stall"),
            ("verified", (OP_2,), None),
        ):
            with self.subTest(result=result):
                cycle = Package(self)
                cycle.verify(result, "partial")
                cycle.row(*targets)
                cycle.row(*targets, terminator="operator gate")
                self.assertEqual("operator gate", cycle.state().stop)
                cycle.row(*targets)
                released = cycle.state().stop
                cycle.delivery(2, {A: "not checked", B: "partial"}, touch=("src/2.py",))
                cycle.row(*targets)
                self.assertEqual((None, final_stop), (released, cycle.state().stop))

    def test_two_quiet_rounds_stall_and_crossing_them_names_the_second_round(
        self,
    ) -> None:
        cycle = Package(self)
        cycle.verify("partial", "partial")
        cycle.row(OP_1, OP_2)
        cycle.row(OP_1, OP_2)
        cycle.delivery(2, {A: "partial", B: "partial"}, touch=("src/1.py",))
        cycle.row(OP_1, OP_2)
        self.assertEqual("stall", cycle.state().stop)
        cycle.delivery(3, {A: "verified", B: "partial"}, touch=("src/1.py",))
        state = cycle.state()
        self.assertEqual(
            (None, ["ledger.md: work went on after the stall at O(3)"]),
            (state.stop, [gap for gap in state.gaps if "after the stall" in gap]),
        )

    def test_two_observations_of_one_quiet_round_do_not_stall(self) -> None:
        cycle = Package(self)
        cycle.verify("partial", "partial")
        cycle.row(OP_1, OP_2)
        cycle.row(OP_1, OP_2)
        self.assertIsNone(cycle.state().stop)

    def test_the_waiting_cards_row_is_written_and_the_other_card_can_start(
        self,
    ) -> None:
        cycle = waiting(self, row=False)
        status, out, err = self.observe(cycle, cycle.ledger, 1, "--terminator", "none")
        self.assertEqual((0, 1), (status, json.loads(out)["delivery_round"]), err)
        cycle.commit("O(1)")
        status, state, _ = cycle.resume_()
        self.assertEqual(
            (0, [identity(B)], f"/start-impl {GUIDE} IMPL-2 {cycle.head}"),
            (status, state["dirty"], state["repair_invocation"]),
        )

    def test_a_computed_dirty_row_admits_the_repair_launch(self) -> None:
        cycle = waiting(self, row=False, card=False)
        status, out, err = self.observe(cycle, cycle.ledger, 1, "--terminator", "none")
        self.assertEqual((0, "verify dirty"), (status, cycle_phase(cycle.ledger)), err)
        cycle.commit("O(1)")
        admitted = round_evidence.repair_preflight(
            cycle.root, GUIDE, str(cycle.head), cycle.ledger, None, ["IMPL-2"]
        )
        self.assertIs(admitted["launch_admitted"], True)

    def test_a_running_repair_row_is_placeable_once_it_is_verified(self) -> None:
        cycle = Package(self)
        cycle.verify("verified", "partial")
        cycle.row(OP_2)
        report = cycle.delivery(
            2, {A: "not checked", B: "verified"}, touch=("src/2.py",)
        )
        stem = GUIDE.removesuffix(".md")
        impl = f"{stem}-impl-report-20260101-1200.md"
        texts = {path: cycle.text(path) for path in (impl, report)}
        git(cycle.root, "reset", "--quiet", "--hard", "HEAD~1")
        cycle.put(impl, texts[impl])
        status, out, err = self.observe(cycle, cycle.ledger, 2, "--terminator", "none")
        self.assertEqual(
            (0, 2, "implement"),
            (status, json.loads(out)["delivery_round"], cycle_phase(cycle.ledger)),
            err,
        )
        cycle.commit("O(2) while the repair runs")
        cycle.put(report, texts[report])
        status, _, err = self.observe(cycle, cycle.ledger, 3, "--terminator", "none")
        self.assertEqual(0, status, err)
        cycle.commit("O(3)")
        cycle.head = report
        state = cycle.resume_()[1]
        self.assertEqual(
            (2, identity(report)), (state["spent_rounds"], state["verification_head"])
        )

    def test_success_on_a_complete_cycle_reaches_the_paired_stage_table(self) -> None:
        cycle = finished(self)
        ledger = cycle.root / "cycle-ledger-1.md"
        ledger.write_text(cycle.ledger.read_text())
        stages = "cycle-stages-1.md"
        cycle.write(
            stages,
            "# Stage table\n\n**Cycle plan:** `none — standalone goal`\n\n"
            f"{subject.STAGE_TABLE}\n",
        )
        subject.stage_row(
            stages=cycle.root / stages,
            guide=GUIDE,
            implementation="**owed**",
            verification="**owed**",
            outcome="**owed**",
        )
        cycle.commit("the paired registers")
        status, _, err = self.observe(cycle, ledger, 2, "--terminator", "success")
        self.assertEqual(0, status, err)
        # The closing row says what the committed reports say, not the "owed" cells the
        # newest row still held.
        state = cycle.state()
        done = (
            state.chain.rounds[-1].reports[-1],
            state.chain.rounds[-1].check,
            state.closing[-1],
        )
        self.assertEqual(
            (
                "success",
                f"| `{GUIDE}` | "
                + " | ".join(f"done — `{item.path}`" for item in done)
                + " | success |",
            ),
            (
                ledger.read_text().splitlines()[-1].split("|")[-2].strip(),
                (cycle.root / stages).read_text().splitlines()[-1],
            ),
        )

    def shuffled(self, lifted: bool, *order: int) -> Package:
        """Three cards, two quiet rounds and an optional O(4) that lifts the stall."""
        cycle = Package(
            self,
            {A: (OP_1,), B: (OP_2,), C: (OP_3,)},
            reworded("", "**Round bound:** 3", "**Round bound:** 6"),
        )
        cycle.verify("verified", "partial", "partial")
        cycle.row(OP_2, OP_3)
        for _ in range(2):
            cycle.verify("not checked", "partial", "partial")
            cycle.row(OP_2, OP_3)
        if lifted:
            cycle.delivery(
                4,
                {A: "not checked", B: "verified", C: "partial"},
                touch=("src/2.py",),
            )
            cycle.row(OP_3)
            cycle.delivery(
                5,
                {A: "not checked", B: "not checked", C: "partial"},
                touch=("src/3.py",),
            )
        cycle.reorder(*order)
        return cycle

    def test_a_stall_in_force_stops_observe_in_any_order_of_the_rows(self) -> None:
        cycle = self.shuffled(False, 0, 2, 3, 1)
        ledger = cycle.ledger.read_bytes()
        status, out, _ = self.observe(cycle, cycle.ledger, 4, "--terminator", "none")
        self.assertEqual(
            (1, "", ledger, "stall"),
            (status, out, cycle.ledger.read_bytes(), cycle.resume_()[1]["stop_reason"]),
        )

    def test_observe_records_work_that_crossed_the_stall_of_the_newest_row(
        self,
    ) -> None:
        cycle = Package(
            self, edit=reworded("", "**Round bound:** 3", "**Round bound:** 6")
        )
        cycle.verify("verified", "partial")
        cycle.row(OP_2)
        for _ in range(2):
            cycle.verify("not checked", "partial")
            cycle.row(OP_2)
        status, _, err = self.observe(cycle, cycle.ledger, 4, "--terminator", "none")
        self.assertEqual((1, True), (status, "the cycle stalled at O(3)" in err), err)
        cycle.verify("not checked", "verified")
        self.assertIn("write O(4)", cycle.resume_()[1]["next_action"])
        status, _, err = self.observe(cycle, cycle.ledger, 4, "--terminator", "none")
        self.assertEqual(0, status, err)
        cycle.commit("O(4)")
        self.assertEqual("outcome", cycle.state().next_step()[0])

    def test_a_lifted_stall_holds_observe_back_in_no_order_of_the_rows(self) -> None:
        cycle = self.shuffled(True, 0, 1, 4, 2, 3)
        status, out, err = self.observe(cycle, cycle.ledger, 5, "--terminator", "none")
        self.assertEqual(
            (0, 5), (status, json.loads(out or "{}").get("iteration")), err
        )

    def test_a_row_after_a_gap_takes_the_next_number(self) -> None:
        cycle = finished(self)
        row, old = cycle.rows[-1], LostReferenceTests.snapshot(cycle)
        text = cycle.text("ledger.md").replace(row, row.replace("| 1 |", "| 4 |", 1))
        old.rename(old.with_name("ledger-open-refs-4.json"))
        cycle.squash("ledger.md", text)
        cycle.verify("verified", "partial")
        status, out, err = self.observe(cycle, cycle.ledger, 5, "--terminator", "none")
        self.assertEqual(
            (0, 5), (status, json.loads(out or "{}").get("iteration")), err
        )

    def test_a_row_follows_quiet_rows_that_are_no_stall_in_force(self) -> None:
        roomy = "**Round bound:** 6"
        finished_ = Package(self, {A: (OP_1,)}).finish()
        finished_.row()
        finished_.row()
        # A later live row lifts a stall, and one card is still to repair.
        lifted = Package(
            self,
            {A: (OP_1,), B: (OP_2,), C: (OP_3,)},
            lambda _, text: text.replace("**Round bound:** 3", roomy),
        )
        lifted.verify("verified", "partial", "partial")
        lifted.row(OP_2, OP_3)
        for _ in range(2):
            lifted.verify("not checked", "partial", "partial")
            lifted.row(OP_2, OP_3)
        left = {A: "not checked", B: "verified", C: "partial"}
        lifted.delivery(4, left, touch=("src/2.py",))
        lifted.row(OP_3)
        iv = f"| IV-01 | Gap | medium | `{A}` | src/1.py | broken | fix |\n"
        finished_.verify("failed", ivs=iv)
        lifted.delivery(5, {**left, B: "not checked"}, touch=("src/3.py",))
        for cycle, number, delivery in ((finished_, 4, 2), (lifted, 5, 5)):
            with self.subTest(number=number):
                status, _, err = self.observe(
                    cycle,
                    cycle.ledger,
                    number,
                    *("--delivery-round", str(delivery), "--terminator", "none"),
                )
                self.assertEqual(0, status, err)
                cycle.commit("the computed row")
                status, state, _ = cycle.resume_()
                self.assertEqual((0, None), (status, state["stop_reason"]))
                self.assertNotIn("stall", state["next_action"])
        # The launch check reads the same stall, so it admits the repair.
        self.assertEqual(
            (6, [identity(C)]), (state["next_attempt"], state["repair_selection"])
        )
        self.assertIn("IMPL-3", state["repair_invocation"])

    def test_two_sessions_write_one_row(self) -> None:
        cycle = finished(self)
        cycle.verify("verified", "partial")
        ask = partial(self.observe, cycle, cycle.ledger, 2, "--terminator", "none")
        held, closing = cycle.ledger.read_text(), subject._closing_stage_row

        def other_first(*arguments: Any) -> Any:
            """Another session writes while this one has its row computed."""
            with patch.object(subject, "_closing_stage_row", closing):
                self.assertEqual(0, ask("--round-cost", "9")[0])
            return closing(*arguments)

        with patch.object(subject, "_closing_stage_row", other_first):
            status, _, err = ask()
        self.assertEqual((1, "observe/ledger"), (status, err.split(": ")[1]), err)
        rows = cycle.ledger.read_text().removeprefix(held).splitlines()
        self.assertEqual((1, True), (len(rows), "| 9 |" in rows[0]))
        # The same words again are the retry they were; other words are refused and
        # the refusal shows the row that holds the number.
        self.assertEqual(0, ask("--round-cost", "9")[0])
        status, _, err = ask("--round-cost", "7")
        self.assertEqual((1, True), (status, rows[0] in err), err)
        self.assertEqual(held + rows[0] + "\n", cycle.ledger.read_text())


class GuardedClauseTests(unittest.TestCase):
    """Five conditions, each the only thing between its history and "complete"."""

    LOW = f"| IV-01 | Gap | low | `{A}` | src/1.py | broken again | repair |\n"

    def test_a_second_root_keeps_its_finding(self) -> None:
        # R1a: a report this cycle does not hold closes nothing of a root.
        cycle = two_roots(self)
        other = GUIDE.replace("guide.md", "other.md")
        late = other.replace(".md", "-late.md")
        report = closures.VERIFY_1.replace("guide-verify", "late-verify")
        cycle.closed_elsewhere("verified")
        cycle.put(
            late,
            cycle.text(other).replace(OP_1, f"{ROOT_2}#OP-01").replace(SOURCE, ROOT_2),
        )
        text = cycle.text(closures.VERIFY_1).replace(GUIDE, late)
        cycle.put(report, text.replace("| verified |", "| partial |"))
        cycle.put(report, text)
        state = cycle.state()
        self.assertEqual(
            (False, [identity(f"{ROOT_2}#OP-01")]),
            (state.complete, named(state.contradictions)),
        )

    def test_a_carried_iv_keeps_the_card_it_names_dirty(self) -> None:
        # R6
        cycle = Package(self)
        cycle.verify("verified", "verified", ivs=self.LOW)
        cycle.row()
        kept, iv = cycle.edit, f"{closures.VERIFY_1}#IV-01"
        carried = (
            "\n## Carried target IVs\n\n| Finding | Card |\n|---|---|\n"
            f"| `{iv}` | `{A}` |\n\n## Handoff"
        )
        cycle.edit = lambda path, text: kept(
            path,
            text.replace("\n## Handoff", carried, 1)
            if path == closures.VERIFY_2
            else text,
        )
        cycle.verify("failed", "verified", ivs=self.LOW.replace("IV-01", "IV-02"))
        cycle.edit = kept
        cycle.rejects(f"{closures.VERIFY_2}#IV-02")
        cycle.measure(OP_1, OP_2)
        state = cycle.state()
        self.assertEqual(
            (False, {identity(iv)}), (state.complete, set(state.target_ivs))
        )

    def test_a_guide_of_another_goal_is_no_guide_of_this_package(self) -> None:
        # R8: a replan of this cycle's verification that names another Goal.
        other = "docs/impl-guides/other-goal.md"

        def edit(path: str, text: str) -> str:
            if "effect-guide" in path:
                # The replan guide still names this Goal's file in its text.
                text = text.replace(GOAL, other)
                return text.replace("## Cards", "After guide-goal.md.\n\n## Cards")
            if path == closures.VERIFY_1:
                return text.replace("full regression | PASS", "full regression | FAIL")
            return text

        cycle = Package(self, edit=edit)
        cycle.verify("verified", "verified")
        cycle.row()
        first = str(cycle.head)
        cycle.put(other, cycle.text(GOAL).replace(GOAL, other))
        cycle.replan(first, OP_1)
        cycle.sources = {f"{EFFECT_GUIDE}#IMPL-1": (OP_1,)}
        cycle.verify("verified", guide=EFFECT_GUIDE)
        cycle.measure(OP_1, OP_2)
        state = cycle.state()
        self.assertEqual(
            (False, [folded(GUIDE)]),
            (state.complete, [folded(ref) for ref in state.chain.guides]),
        )

    def test_verifications_that_follow_each_other_in_a_circle_are_named(self) -> None:
        # R10, as one commit: neither of the two later reports is the first.
        cycle = Package(self)
        cycle.verify("verified", "verified")
        cycle.row()
        cycle.verify("failed", "verified")
        cycle.row(OP_1)
        cycle.verify("failed", "verified")
        second, third = closures.VERIFY_2, closures.VERIFY_2.replace("1230", "1330")
        for path, old, new in (
            (second, closures.VERIFY_1, third),
            (third, second, second),
        ):
            implementation = path.replace("verify-report", "impl-report")
            implementation = implementation.replace("30.md", "00.md")
            text = cycle.text(path).replace(old, new)
            (cycle.root / path).write_text(
                text.replace(implementation, closures.IMPL_1)
            )
            (cycle.root / implementation).unlink()
        cycle.commit("a circle")
        cycle.head = closures.VERIFY_1
        cycle.measure(OP_1, OP_2)
        cycle.row()
        git(cycle.root, "update-ref", "-d", "HEAD")
        cycle.commit("one commit")
        self.assertEqual((False, 1), verdict(cycle.state())[::2])

    def test_a_terminal_ledger_is_never_the_live_one(self) -> None:
        # R14: a newer register that says success may not hide the operator gate.
        cycle = finished(self)
        cycle.row(terminator="operator gate")
        cycle.put(
            "docs/cycle-state/x-ledger-20270101-0000.md",
            cycle.text("ledger.md")
            .replace(
                "**Cycle plan:**",
                "**Live register:** `ledger.md`\n**Cycle plan:**",
                1,
            )
            .replace("| none | operator gate |", "| none | success |"),
        )
        state = cycle_fold.fold(cycle_fold.read(cycle.root), GOAL)
        self.assertEqual((False, "operator gate"), (state.complete, state.stop))


class NothingUnsaidTests(unittest.TestCase):
    """What the phase machine refused aloud and the state must not pass over."""

    @staticmethod
    def failing(path: str, text: str) -> str:
        """The first verification's regression failed."""
        if path != closures.VERIFY_1:
            return text
        text = text.replace("full regression | PASS", "full regression | FAIL")
        return text.replace("exit 0; tests 2/2", "exit 1; tests 1/2")

    def test_an_attempt_nobody_verified_keeps_the_cycle_open(self) -> None:
        cycle = finished(self)
        text = cycle.text(closures.IMPL_1).replace("1 of 3", "2 of 3")
        cycle.put(closures.IMPL_2, text.replace("`none`", f"`{closures.VERIFY_1}`", 1))
        state = cycle.state()
        self.assertEqual(owing(closures.IMPL_2), verdict(state))
        self.assertIn("independent verification", state.next_step()[1])

    def test_a_measurement_without_evidence_measures_nothing(self) -> None:
        def bare(path: str, text: str) -> str:
            return text.replace("| product marker | absent | present |", "| | | |")

        self.assertEqual(
            owing(OP_1, OP_2), verdict(Package(self, edit=bare).finish().state())
        )
        cycle = finished(self)
        from tests.test_round_close_outcome_resume import MET_CRITERIA

        draft = cycle.text(OUTCOME) + MET_CRITERIA
        (cycle.root / OUTCOME).unlink()
        cycle.commit("the outcome is a draft again")
        self.assertEqual(
            [], cycle_fold.draft_refusals(cycle.root, OUTCOME, draft), draft
        )
        said = cycle_fold.draft_refusals(cycle.root, OUTCOME, bare(OUTCOME, draft))
        self.assertEqual([identity(OP_1), identity(OP_2)], sorted({*named(said)}))
        self.assertTrue(any("an empty cell" in entry for entry in said))

    def test_a_failed_check_that_was_crossed_is_said_and_changes_no_verdict(
        self,
    ) -> None:
        cycle = Package(self, edit=self.failing)
        cycle.verify("verified", "partial")
        cycle.row(OP_2)
        # At the head it holds the cycle, and the answer is the exact command.
        action = cycle.resume_()[1]["next_action"]
        self.assertIn(" --global-gate-resumption <act>", action)
        self.assertIn(f"--verification {closures.VERIFY_1} ", action)
        cycle.verify("verified", "verified")
        cycle.row()
        cycle.measure(OP_1, OP_2)
        state = cycle.state()
        self.assertEqual(COMPLETE, verdict(state))
        self.assertEqual([identity(closures.VERIFY_1)], named(state.gaps))

    def test_more_rounds_than_approved_are_said_and_change_no_verdict(self) -> None:
        cycle = Package(
            self, edit=reworded("", "**Round bound:** 3", "**Round bound:** 1")
        )
        cycle.verify("verified", "partial")
        cycle.row(OP_2)
        action = cycle.resume_()[1]["next_action"]
        self.assertIn("budget amendment", action)
        self.assertIn(f"--verification {closures.VERIFY_1} ", action)
        cycle.verify("verified", "verified")
        cycle.row()
        cycle.measure(OP_1, OP_2)
        state = cycle.state()
        self.assertEqual(COMPLETE, verdict(state))
        self.assertEqual([identity(GOAL)], named(state.gaps))
        self.assertIn("2 rounds are spent; the Goal and the budget", state.gaps[0])
        # A committed amendment that covers them, given or only read, ends the line.
        path = approve(cycle, 2)
        for given in ((), (path,)):
            with self.subTest(given=given):
                self.assertEqual((), cycle.state(amendments=given).gaps)

    def test_the_command_at_a_spent_bound_keeps_the_operator_act(self) -> None:
        chain = gates.Chain(self, bound=1)
        chain.dix()
        act = chain.act("1200", 1)
        chain.observe(act)
        chain.commit()
        accounting = chain.root / ".git/accounting file.json"
        accounting.write_text(
            json.dumps({"schema": "outcome-entering-ref-accounting-v1", "rows": []})
        )
        given = (
            "--global-gate-resumption",
            act,
            "--outcome-accounting",
            str(accounting),
        )
        argv = [
            *("resume", "--root", str(chain.root), "--guide", gates.GUIDE),
            *("--verification", gates.VERIFY1, "--ledger", str(chain.ledger)),
        ]
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            _, out, _ = base.drive(*argv, *given)
            said = json.loads(out)["next_action"]
            printed = shlex.split(said[said.index("python3 ") :])[2:]
            self.assertEqual(sorted([*argv, *given[:2]]), sorted(printed))
            status, again, err = base.drive(*printed)
        self.assertEqual((0, out), (status, again), err)

    def test_an_amendment_that_is_too_small_leaves_the_line(self) -> None:
        cycle = Package(
            self, edit=reworded("", "**Round bound:** 3", "**Round bound:** 1")
        )
        cycle.verify("verified", "partial")
        cycle.row(OP_2)
        cycle.verify("verified", "partial")
        cycle.row(OP_2)
        cycle.verify("verified", "verified")
        path = approve(cycle, 2)
        for given in ((), (path,)):
            with self.subTest(given=given):
                (said,) = cycle.state(amendments=given).gaps
                self.assertIn("3 rounds are spent", said)
                self.assertIn("reads allow 2;", said)


class NamedAloudTests(unittest.TestCase):
    """What the documents of a cycle say that is not so, or that nobody can place.

    `observe` reads the same state, so a history `resume` names gets no success row.
    """

    REPLAN = "docs/impl-guides/replan-guide.md"

    def asked(self, cycle: Package) -> cycle_fold.State:
        """The state; `observe` refuses its contradictions and writes no success."""
        state = cycle.state()
        self.assertFalse(state.complete)
        before = cycle.ledger.read_bytes()
        newest = int(state.ledger.rows[-1]["Iter"]) if state.ledger else 0
        status, _, err = ComputedRowTests.observe(
            self, cycle, cycle.ledger, newest + 1, "--terminator", "success"
        )
        if state.contradictions:
            self.assertEqual((1, before), (status, cycle.ledger.read_bytes()))
            self.assertIn(state.contradictions[0], err)
        else:
            self.assertEqual(0, status, err)
            row = cycle.ledger.read_text().splitlines()[-1]
            self.assertNotIn("| success |", row)
        cycle.ledger.write_bytes(before)
        git(cycle.root, "clean", "-fdq")
        return state

    def contradicts(self, cycle: Package, *names: str) -> None:
        self.assertEqual(
            sorted({identity(name) for name in names}),
            named(self.asked(cycle).contradictions),
        )

    def second(self, edit: Callable[[str], str]) -> Package:
        """A finished cycle and a second verification that fails both its cards."""
        cycle = finished(self)
        text = (
            cycle.text(closures.VERIFY_1)
            .replace("verifier-1", "verifier-9")
            .replace("| verified |", "| failed |")
            .replace("`none`", f"`{closures.VERIFY_1}`")
        )
        cycle.put(closures.VERIFY_2, edit(text))
        return cycle

    def test_a_report_without_a_place_is_named(self) -> None:
        for name, edit in (
            ("heading", lambda text: text.replace("## Card v", "## Card V")),
            ("fence", lambda text: text.replace("## Card v", "```\n## Card v")),
            (
                "guide nobody holds",
                lambda text: text.replace(f"`{GUIDE}#", "`docs/impl-guides/guid.md#"),
            ),
        ):
            with self.subTest(name):
                self.contradicts(self.second(edit), closures.VERIFY_2)
        cycle = finished(self)
        text = cycle.text(closures.IMPL_1).replace("`none`", f"`{closures.VERIFY_1}`")
        cycle.put(closures.IMPL_2, text.replace("## Card results", "## Cards"))
        self.contradicts(cycle, closures.IMPL_2)

    def test_a_guide_that_follows_belongs_to_this_goal_to_another_or_is_named(
        self,
    ) -> None:
        line = f"**Goal doc:** `{GOAL}`\n"
        for other, expected in (
            ("", [self.REPLAN]),
            (line.replace("guide-", "x-"), []),
        ):
            with self.subTest(other=other):
                cycle = finished(self)
                cycle.edit = reworded(self.REPLAN, line, other)
                cycle.replan(closures.VERIFY_1, OP_1, guide=self.REPLAN)
                state = cycle.state()
                self.assertEqual(
                    (not expected, sorted(map(identity, expected))),
                    (state.complete, named(state.contradictions)),
                )
        # Asked for itself, the guide that lost its line gets the same answer.
        cycle = finished(self)
        cycle.edit = reworded(self.REPLAN, line, "")
        cycle.replan(closures.VERIFY_1, OP_1, guide=self.REPLAN)
        state = subject.cycle_state(cycle.root, self.REPLAN, ledger=cycle.ledger)
        self.assertEqual([identity(self.REPLAN)], named(state.contradictions))

    def test_a_finding_of_any_kind_in_an_own_document_is_open_work(self) -> None:
        for path, kind in (
            (closures.VERIFY_1, "OP-09"),
            (closures.IMPL_1, "EFF-09"),
            (GUIDE, "CR-09"),
            (OUTCOME, "IV-09"),
        ):
            for severity in ("medium", "low"):

                def emit(
                    held: str,
                    text: str,
                    path: str = path,
                    row: str = f"| {kind} | Gap | {severity} | holistic | x | y | z |\n",
                    kind: str = kind,
                ) -> str:
                    if held != path:
                        return text
                    found = f"\n## Findings\n\n{IV_HEADER}{row}\n## Handoff"
                    text = text.replace("\n## Handoff", found, 1)
                    scope = f"- Scope: {kind}, "
                    return text.replace("- Scope: none", f"- Scope: {kind}").replace(
                        "- Scope: `", f"{scope}`"
                    )

                with self.subTest(path=path, severity=severity):
                    cycle = finished(self, emit)
                    if severity == "low":
                        state = cycle.state()
                        self.assertEqual(COMPLETE, verdict(state))
                        self.assertEqual(
                            [identity(f"{path}#{kind}")], named(state.notes)
                        )
                    else:
                        owed = named(self.asked(cycle).owed)
                        self.assertEqual([identity(f"{path}#{kind}")], owed)

    def test_a_supersession_nobody_can_prove_hides_no_attempt(self) -> None:
        cycle = finished(self)
        text = cycle.text(closures.IMPL_1).replace("1 of 3", "2 of 3")
        text = text.replace("`none`\n", f"`{closures.VERIFY_1}`\n", 1)
        claim = (
            f"\n## Superseded report\n\nThis report supersedes `{closures.IMPL_1}` "
            "for the same delivery round and attempted card subset.\n"
        )
        cycle.put(closures.IMPL_2, text + claim)
        state = self.asked(cycle)
        self.assertEqual(
            (2, [identity(closures.IMPL_2)], [identity(closures.IMPL_2)]),
            (state.spent, named(state.gaps), named(state.owed)),
        )
        # The honest form of the same section, a restated report, stays one attempt.
        cycle = finished(self)
        restated = closures.IMPL_1.replace("1100", "1110")
        cycle.put(restated, cycle.text(closures.IMPL_1) + claim)
        self.assertEqual((True, 1), (cycle.state().complete, cycle.state().spent))

    def test_false_supersession_cannot_share_the_original_feedback(self) -> None:
        cycle = finished(self)
        original = closures.IMPL_1
        restated = original.replace("1100", "1110")
        claim = (
            f"\n## Superseded report\n\nThis report supersedes `{original}` "
            "for the same delivery round and attempted card subset.\n"
        )
        text = cycle.text(original)
        row = next(
            line
            for line in text.splitlines()
            if f"{B}`" in line and line.startswith("|")
        )
        cycle.put(
            restated, text.replace(row + "\n", "").replace(f", `{B}`", "") + claim
        )
        status, resumed, _ = cycle.resume_()
        self.assertEqual(
            (0, 2, False), (status, resumed["spent_rounds"], resumed["cycle_complete"])
        )
        self.assertEqual([identity(restated)], named(resumed["gaps"]))
        self.assertEqual([identity(restated)], named(resumed["owed"]))

    def test_a_report_cannot_name_two_guides_or_have_both_card_tables(self) -> None:
        for shape in ("second Source", "second table"):
            with self.subTest(shape=shape):
                cycle = finished(self)
                path = closures.IMPL_1
                text = cycle.text(path)
                if shape == "second Source":
                    other = GUIDE.replace("guide.md", "another-guide.md")
                    text = text.replace(
                        "\n## Card results",
                        f"\n**Source:** `{other}`, `none`\n\n## Card results",
                    )
                else:
                    table = cycle.text(closures.VERIFY_1).split(
                        "## Card verification", 1
                    )[1]
                    table = table.split("\n## ", 1)[0]
                    text = text.replace(
                        "\n## Card results",
                        f"\n## Card verification{table}\n\n## Card results",
                    )
                cycle.squash(path, text)
                status, resumed, _ = cycle.resume_()
                self.assertEqual(1, status)
                self.assertTrue(
                    any(
                        "ambiguous role or guide" in line
                        for line in resumed["contradictions"]
                    ),
                    resumed,
                )

    def test_an_empty_card_results_heading_gives_a_verification_no_second_role(
        self,
    ) -> None:
        cycle = finished(self)
        text = cycle.text(closures.VERIFY_1).replace(
            "\n## Card verification",
            f"\n## Card results\n\nSee `{closures.IMPL_1}`.\n\n## Card verification",
        )
        self.assertEqual(
            COMPLETE, verdict(cycle.squash(closures.VERIFY_1, text).state())
        )

    def test_a_ledger_row_does_not_release_an_own_uncarded_finding(self) -> None:
        def emit(path: str, text: str) -> str:
            if path != closures.VERIFY_1:
                return text
            row = "| OP-09 | Gap | medium | holistic | x | y | z |\n"
            return text.replace(
                "\n## Handoff", f"\n## Findings\n\n{IV_HEADER}{row}\n## Handoff"
            ).replace("- Scope: ", "- Scope: OP-09, ")

        cycle = Package(self, edit=emit)
        cycle.verify("verified", "verified")
        ref = f"{closures.VERIFY_1}#OP-09"
        cycle.row(ref, targets=())
        cycle.measure(OP_1, OP_2)
        status, resumed, _ = cycle.resume_()
        self.assertEqual(
            (0, False, [identity(ref)]),
            (status, resumed["cycle_complete"], named(resumed["owed"])),
        )

    def test_an_outcome_of_this_chain_counts_whatever_parent_it_names(self) -> None:
        def misname(path: str, text: str) -> str:
            if "second" not in path:
                return text
            return text.replace(
                "**Mode:** closing\n",
                "**Mode:** closing\n**Parent cycle:** `docs/cycle-state/other.md`\n",
            )

        cycle = Package(self, {A: (OP_1,)}, misname).finish()
        second = cycle.measure(
            OP_1,
            path="docs/audits/outcome-review-second-20260101-1700.md",
            owner="second",
            effect=OP_1,
            classification="C",
        )
        _, resumed, _ = cycle.resume_()
        self.assertEqual(
            (False, [f"{identity(second)}#EFF-01"]),
            (resumed["cycle_complete"], named(resumed["owed"])),
        )

    def test_a_cycle_closed_by_decisions_alone_claims_no_measured_outcome(self) -> None:
        cycle = Package(self, {A: (OP_1,)})
        cycle.verify("blocked")
        cycle.row(OP_1)
        cycle.rejects(OP_1)
        cycle.row()
        _, resumed, _ = cycle.resume_()
        self.assertEqual(
            (
                True,
                [],
                "cycle complete: clean verification chain and no closing outcome; "
                "nothing measured the product",
            ),
            (
                resumed["cycle_complete"],
                resumed["replayed_outcomes"],
                resumed["next_action"],
            ),
        )

    def test_a_refused_decision_row_concerns_the_cycle_whose_finding_it_names(
        self,
    ) -> None:
        gone = "docs/impl-guides/guide-verify-report-20260101-1300.md#IV-01"
        for name, ref, row in (
            ("unknown word", OP_1, "waived | operator | because | turns |"),
            ("four cells", OP_1, "rejected | operator | because |"),
            ("no reason", OP_1, "rejected | operator | | turns |"),
            ("lost report", gone, "rejected | operator | because | turns |"),
        ):
            with self.subTest(name):
                cycle = finished(self)
                cycle.rejects("docs/audits/source.md#OP-09")
                text = cycle.text(DECISION).splitlines(keepends=True)
                at = next(n for n, line in enumerate(text) if "OP-09" in line)
                text[at] = f"| `{ref}` | {row}\n"
                body = "".join(text).replace(f"`{SOURCE}#OP-09`", f"`{ref}`")
                self.contradicts(cycle.squash(DECISION, body), DECISION)
        # The same fault about a finding of another report is that report's, unless the
        # Scope names something of this cycle; no row borrows the path of another.
        old, foreign = "docs/audits/old.md", "docs/audits/foreign.md#OP-01"

        def cite(path: str, text: str) -> str:
            """Card 1 also takes a finding of a report that is no root."""
            if path != GUIDE:
                return text
            text = text.replace("- Scope: ", f"- Scope: `{foreign}`, ")
            return text.replace(
                f"**Source:** `{OP_1}`", f"**Source:** `{OP_1}`, `{foreign}`"
            )

        for name, word, row, scope, said in (
            ("another report", "waived", "", f"{old}#OP-07", []),
            ("our card", "waived", "", f"{GUIDE}#IMPL-1", [identity(DECISION)]),
            ("our guide", "waived", "", GUIDE, [identity(DECISION)]),
            ("our Goal", "waived", "", GOAL, [identity(DECISION)]),
            ("a finding our card takes", "waived", "", foreign, [identity(DECISION)]),
            ("a short row", "rejected", "#OP-01", "OP-07", [identity(DECISION)]),
        ):
            with self.subTest(name):
                cycle = finished(self, cite)
                other = base.REPORT.format(name="old.md").replace("OP-01", "OP-07")
                cycle.put(old, other)
                cycle.put(
                    foreign.partition("#")[0], base.REPORT.format(name="foreign.md")
                )
                cycle.rejects(f"{old}#OP-07")
                text = cycle.text(DECISION).replace("| rejected |", f"| {word} |")
                line = next(line for line in text.splitlines() if "| `" in line)
                if row:
                    text = text.replace(
                        line, f"{line}\n{line.replace(f'{old}#OP-07', row)}"
                    )
                text = re.sub("(?m)^- Scope: .*$", f"- Scope: `{scope}`", text)
                state = cycle.squash(DECISION, text).state()
                self.assertNotEqual({}, state.cycle.facts.refused)
                lines = state.gaps if row else state.contradictions
                self.assertEqual(said, sorted(set(named(lines))))
                self.assertEqual(not said or bool(row), state.complete)

    def test_a_decision_row_with_a_bare_id_closes_nothing(self) -> None:
        row = "rejected | operator | because | turns |"
        old = "docs/audits/old.md"

        def ruled(
            cycle: Package,
            bare: str,
            *,
            source: str = old,
            scope: str = "",
            beside: str = "",
        ) -> cycle_fold.State:
            cycle.rejects(f"{SOURCE}#OP-09")
            head, _, tail = cycle.text(DECISION).partition(f"| `{SOURCE}#OP-09` |")
            text = f"{head}| `{bare}` | {row}\n{beside}{tail.partition(chr(10))[2]}"
            for name, value in (("Source", source), ("Scope", scope or bare)):
                text = re.sub(rf"(?m)^- {name}: .*$", f"- {name}: `{value}`", text)
            return cycle.squash(DECISION, text).state()

        # Its number is one of this cycle: said. One of another report: not here.
        for bare, said in (("OP-01", [identity(DECISION)]), ("OP-07", [])):
            with self.subTest(bare):
                cycle = finished(self)
                other = base.REPORT.format(name="old.md").replace("OP-01", "OP-07")
                cycle.put(old, other)
                state = ruled(cycle, bare)
                self.assertIn(f"{old}#OP-07", state.cycle.opened)
                self.assertEqual(COMPLETE, verdict(state))
                self.assertEqual(said, sorted(set(named(state.gaps))))
        # Another row, or the Handoff, ties the register to this cycle: whose the bare
        # row is, is known, and the register is missed when it goes.
        ties: dict[str, dict[str, str]] = {
            "a row": {"beside": f"| `{OP_2}` | {row}\n", "scope": OP_2},
            "Scope, a finding": {"scope": OP_1},
            "Scope, a card": {"scope": f"{GUIDE}#IMPL-1"},
            "Scope, the guide": {"scope": GUIDE},
            "Scope, the Goal": {"scope": GOAL},
            "Source, the report": {"source": SOURCE},
            "Source, a verification": {"source": closures.VERIFY_1},
        }
        for tie, fields_ in ties.items():
            with self.subTest(tie):
                cycle = finished(self)
                state = ruled(cycle, "OP-01", **fields_)
                self.assertIn(identity(DECISION), named(state.contradictions))
                (cycle.root / DECISION).unlink()
                cycle.commit("drop the register")
                lost = named(cycle.state().contradictions)
                self.assertIn(identity(DECISION), lost)
        # The finding it meant stays open, and so does the cycle.
        cycle = Package(self)
        cycle.verify("verified", "partial")
        state = ruled(cycle, "OP-02")
        self.assertIn(OP_2, state.cycle.opened)
        self.assertFalse(state.complete)

    def test_a_copy_a_killed_process_left_goes_with_the_next_one(self) -> None:
        cycle = finished(self)
        ended = subprocess.run(
            [sys.executable, "-c", "import os; print(os.getpid())"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        with tempfile.TemporaryDirectory() as scratch:
            folders = [
                Path(scratch) / f"{cycle_fold.COPY}{name}"
                for name in (f"{ended}-a", f"{ended}-b")
                + (f"{os.getpid()}-c", f"{9**40}-d", "2026-12-25", "20261225", "mine")
            ]
            for folder in folders:
                (folder / ".git").mkdir(parents=True)
                (folder / ".git/commondir").touch()
            (folders[1] / ".git/commondir").unlink()  # not a copy this module made
            (cycle.root / "docs/audits/new.md").write_text("not committed\n")
            with patch.object(tempfile, "tempdir", scratch):
                self.assertNotEqual(
                    cycle.root, cycle_fold.read(cycle.root, ledger=cycle.ledger).clean
                )
            self.assertEqual([False] + [True] * 6, [f.exists() for f in folders])

    def test_what_the_guard_refuses_is_read_at_head(self) -> None:
        # Neither a refused row nor its repair counts before its commit.
        cycle = finished(self)
        cycle.rejects(f"{SOURCE}#OP-09")
        said = cycle.state().contradictions
        self.assertEqual([identity(DECISION)], named(said))
        kept = cycle.text(DECISION)
        (cycle.root / DECISION).unlink()
        self.assertEqual(said, cycle.state().contradictions)
        cycle.commit("drop the register")
        cycle.squash(DECISION, kept)
        git(cycle.root, "rm", "--quiet", "--cached", DECISION)
        git(cycle.root, "commit", "--quiet", "--amend", "--no-edit")
        self.assertTrue((cycle.root / DECISION).is_file())
        facts = cycle_fold.read(cycle.root, ledger=cycle.ledger)
        self.assertEqual({}, facts.refused)
        folder = facts.clean
        self.assertNotEqual(cycle.root, folder)
        self.assertEqual(COMPLETE, verdict(cycle_fold.fold(facts, GOAL)))
        del facts
        self.assertFalse(folder.exists())

    def test_a_head_that_measured_no_card_verifies_nothing(self) -> None:
        cycle = self.second(lambda text: text.replace("| failed |", "| not checked |"))
        cycle.head = closures.VERIFY_2
        cycle.row()
        cycle.measure(OP_1, OP_2, path=SECOND, owner="second")
        state = self.asked(cycle)
        self.assertEqual(
            owing(closures.VERIFY_2, OP_1, OP_2), verdict(state), state.contradictions
        )
        step, said = state.next_step()
        self.assertEqual(
            (None, identity(closures.VERIFY_2)),
            (step, identity(said.partition(" ")[0])),
        )

    def test_a_package_field_that_says_otherwise_is_named_and_a_missing_one_is_not(
        self,
    ) -> None:
        def replanned(edit: Callable[[str, str], str]) -> Package:
            cycle = Package(self, edit=edit)
            iv = "| IV-01 | Gap | medium | holistic | src/1.py | broken | repair |\n"
            cycle.verify("verified", "verified", ivs=iv)
            left = f"{cycle.head}#IV-01"
            cycle.row(left)
            cycle.replan(str(cycle.head), left, guide=self.REPLAN)
            cycle.sources = {f"{self.REPLAN}#IMPL-1": (left,)}
            cycle.verify("verified", guide=self.REPLAN)
            cycle.row(guide=self.REPLAN)
            cycle.measure(OP_1, OP_2)
            return cycle

        floor, profile = "**Severity floor:** medium\n", "**Start profile:** default\n"
        for line, other in ((floor, "low"), (profile, "promoted")):
            changed = f"{line.partition(':** ')[0]}:** {other}\n"
            with self.subTest(changed=changed):
                cycle = replanned(reworded(self.REPLAN, line, changed))
                state = cycle.state()
                self.assertFalse(state.complete)
                self.assertIn(identity(self.REPLAN), named(state.contradictions))
        state = replanned(reworded(self.REPLAN, floor, "")).state()
        self.assertEqual(COMPLETE, verdict(state))
        self.assertEqual((), state.gaps)

    def test_a_link_to_another_guides_attempt_is_named(self) -> None:
        cycle, other = finished(self), closures.IMPL_1.replace("/guide", "/other")
        text = cycle.text(closures.IMPL_1).replace(
            f"`{GUIDE}", "`docs/impl-guides/o.md"
        )
        cycle.put(other, text)
        text = cycle.text(closures.VERIFY_1).replace(closures.IMPL_1, other)
        state = self.asked(cycle.squash(closures.VERIFY_1, text))
        self.assertIn(identity(closures.VERIFY_1), named(state.contradictions))

    def test_an_iv_binds_a_card_of_this_cycle_or_says_holistic(self) -> None:
        for name, source, place in (
            ("no card", "src/1.py", "src/1.py"),
            ("both", "holistic", f"`{A}`"),
            ("another guide's card", "`docs/impl-guides/x.md#IMPL-1`", "src/1.py"),
            ("a card its guide lacks", f"`{GUIDE}#IMPL-9`", "src/1.py"),
        ):
            with self.subTest(name):
                cycle = Package(self)
                iv = f"| IV-01 | Gap | low | {source} | {place} | broken | repair |\n"
                cycle.verify("verified", "verified", ivs=iv)
                cycle.row()
                cycle.measure(OP_1, OP_2)
                self.contradicts(cycle, f"{closures.VERIFY_1}#IV-01")

    def test_a_fault_repaired_in_the_committed_report_stays_named(self) -> None:
        # The document says it rightly now; what was committed first still counts.
        iv = "| IV-01 | Gap | low | src/1.py | src/1.py | broken | repair |\n"
        cycle = Package(self)
        cycle.verify("verified", "verified", ivs=iv)
        cycle.row()
        cycle.measure(OP_1, OP_2)
        self.contradicts(cycle, f"{closures.VERIFY_1}#IV-01")
        cycle.rework(closures.VERIFY_1, "low | src/1.py", "low | holistic")
        self.contradicts(cycle, closures.VERIFY_1, f"{closures.VERIFY_1}#IV-01")

    def test_a_dirty_card_no_launch_takes_up_gets_a_step_that_ends_it(self) -> None:
        cycle = Package(self)
        iv = "| IV-01 | Gap | medium | holistic | src/1.py | broken | repair |\n"
        cycle.verify("verified", "partial", ivs=iv)
        left = f"{cycle.head}#IV-01"
        cycle.row(OP_2, left)
        cycle.replan(str(cycle.head), left, guide=self.REPLAN)
        cycle.sources = {f"{self.REPLAN}#IMPL-1": (left,)}
        cycle.verify("verified", guide=self.REPLAN)
        cycle.row(OP_2, guide=self.REPLAN)
        step, said = cycle.state().next_step()
        self.assertIsNone(step)
        for word in (B, GUIDE, OP_2, "`rejected`"):
            self.assertIn(identity(word), said)
        cycle.rejects(OP_2)
        cycle.row(guide=self.REPLAN)
        cycle.measure(OP_1)
        self.assertEqual(COMPLETE, verdict(cycle.state()))


class ResumptionActTests(unittest.TestCase):
    """An act continues the stop it was given for, and nothing else."""

    REGRESSION = "full regression"

    def resumed(
        self,
        *,
        failed: tuple[str, ...] = (REGRESSION,),
        named_by: tuple[str, ...] = ("impl", "verify"),
        left_out: bool = False,
        approved: str = REGRESSION,
        **values: Any,
    ) -> tuple[gates.Chain, str]:
        """Round 1 stops at its regression; an act of these ``values`` lets round 2
        verify both cards, or with ``left_out`` only the second."""
        chain = gates.Chain(self, cards=2)
        chain.round(1, failed=failed, outcomes={})
        act = chain.act("1200", 1, failed=approved, **values)
        first, second = chain.cards
        outcomes = {first: "not checked" if left_out else "verified"}
        chain.round(2, failed=(), outcomes={**outcomes, second: "verified"}, act=act)
        for role, path in (("impl", gates.IMPL2), ("verify", gates.VERIFY2)):
            if role not in named_by:
                text = (chain.root / path).read_text().splitlines(keepends=True)
                kept = [line for line in text if "Global-gate resumption" not in line]
                (chain.root / path).write_text("".join(kept))
        if left_out:
            text = (chain.root / gates.IMPL2).read_text()
            row = next(
                line
                for line in text.splitlines(keepends=True)
                if line.startswith(f"| `{first}` |")
            )
            text = text.replace(row, "").replace(f"`{first}`, ", "")
            (chain.root / gates.IMPL2).write_text(text)
        git(chain.root, "add", "--all")
        git(chain.root, "commit", "--quiet", "--amend", "--no-edit", "--allow-empty")
        return chain, act

    def state(self, chain: gates.Chain) -> cycle_fold.State:
        with patch.object(subject, "validate_record_bytes", return_value=[]):
            facts = cycle_fold.read(chain.root, ledger=chain.ledger)
            return cycle_fold.fold(facts, gates.GOAL)

    def lines(self, state: cycle_fold.State) -> list[str]:
        """What is printed beside the state; the fixture commits no snapshot."""
        return [gap for gap in state.gaps if "-open-refs-" not in gap]

    def test_an_act_that_fits_its_stop_continues_it(self) -> None:
        chain, _ = self.resumed()
        state = self.state(chain)
        self.assertEqual((), state.contradictions)
        self.assertEqual([identity(gates.VERIFY1)], [*state.cycle.acts])
        self.assertEqual([], self.lines(state))

    def test_an_act_that_does_not_fit_continues_nothing(self) -> None:
        both = (self.REGRESSION, "quality gates")
        for name, options in (
            ("not approved", {"status": "proposed"}),
            ("another bound", {"bound": 9}),
            ("another check", {"approved": "quality gates"}),
            ("fewer checks", {"stopped": both}),
            (
                "a kept verdict of a failure",
                {"scope": gates.global_gate_resumption.SCOPE_KEPT},
            ),
        ):
            with self.subTest(name):
                stopped = options.pop("stopped", (self.REGRESSION,))
                chain, act = self.resumed(failed=stopped, **options)
                state = self.state(chain)
                self.assertEqual({}, state.cycle.acts)
                self.assertIn(folded(act), named(state.contradictions))
                self.assertFalse(state.complete)

    def test_a_round_corrected_after_its_commit_stays_named(self) -> None:
        chain, _ = self.resumed()
        path = chain.root / gates.VERIFY2
        good = path.read_text()
        path.write_text(good.replace("**Delivery round:** 2", "**Delivery round:** 1"))
        git(chain.root, "commit", "--quiet", "--all", "--amend", "--no-edit")
        wrong = self.state(chain)
        path.write_text(good)
        git(chain.root, "commit", "--quiet", "--all", "--message", "correct the round")
        for state in (wrong, self.state(chain)):
            self.assertIn(folded(gates.VERIFY2), folded(str(state.contradictions)))

    def test_both_reports_of_an_attempt_name_one_act(self) -> None:
        for role in ("impl", "verify"):
            with self.subTest(role):
                chain, _ = self.resumed(named_by=(role,))
                said = named(self.state(chain).contradictions)
                self.assertIn(identity(gates.VERIFY2), said)

    def test_a_rewritten_history_leaves_an_honest_act_standing(self) -> None:
        for digest in ("kept", "changed"):
            with self.subTest(digest=digest):
                chain, act = self.resumed()
                path = chain.root / act.partition("#")[0]
                text = path.read_text()
                for commit in {*re.findall(r"commit:\*\* ([0-9a-f]{40})", text)}:
                    other = git(
                        chain.root, "commit-tree", f"{commit}^{{tree}}", "-m", "before"
                    )
                    text = text.replace(commit, other)
                if digest == "changed":
                    text = re.sub(
                        r"SHA256:\*\* \w+", f"SHA256:** {'0' * 64}", text, count=1
                    )
                path.write_text(text)
                git(chain.root, "update-ref", "-d", "HEAD")
                chain.commit()
                state = self.state(chain)
                self.assertEqual(
                    ([], [folded(act)])
                    if digest == "kept"
                    # An act that continues nothing leaves its stop crossed.
                    else ([folded(act)], [identity(gates.VERIFY1)]),
                    (named(state.contradictions), named(self.lines(state))),
                )

    def test_a_card_an_attempt_after_an_act_left_out_gets_a_step(self) -> None:
        chain, _ = self.resumed(left_out=True)
        state = self.state(chain)
        self.assertEqual({identity(chain.cards[0])}, state.cards.dirty)
        self.assertEqual(
            [(identity(chain.cards[0]), identity(gates.GUIDE))],
            [(card, guide) for card, guide, _ in state.stranded],
        )

    def test_a_crossed_check_is_said_as_far_as_it_was_read(self) -> None:
        def gaps(chain: gates.Chain) -> list[str]:
            return self.lines(self.state(chain))

        # A failed head holds the cycle and prints no line of a later attempt.
        chain = gates.Chain(self, cards=2)
        chain.round(1, failed=(self.REGRESSION,), outcomes={})
        self.assertEqual([], gaps(chain))
        # A committed act that no report names is in the line; without one it is not.
        lines = []
        for given in (True, False):
            chain = gates.Chain(self, cards=2)
            chain.round(1, failed=(self.REGRESSION,), outcomes={})
            act = chain.act("1200", 1, failed=self.REGRESSION) if given else "RESUME"
            chain.round(2, failed=(), outcomes=dict.fromkeys(chain.cards, "verified"))
            (line,) = gaps(chain)
            self.assertIn("a later attempt went on", line)
            self.assertEqual(given, act in line)
            lines.append(line)
        # A second verification of the same attempt is no later attempt.
        cycle = Package(self, edit=NothingUnsaidTests.failing)
        cycle.verify("verified", "verified")
        text = cycle.text(closures.VERIFY_1).replace("verifier-1", "again")
        text = text.replace("| FAIL |", "| PASS |").replace(
            "exit 1; tests 1/2", "exit 0; tests 2/2"
        )
        text = text.replace("`none`", f"`{closures.VERIFY_1}`")
        cycle.put(closures.VERIFY_1.replace("1130", "1145"), text)
        self.assertEqual((), cycle.state().gaps)


class ReaderCorrectionTests(unittest.TestCase):
    """A corrected reader counts once an independent verification checked it."""

    SUPPLEMENT = "docs/impl-guides/reader-supplement-20260101-1140.md"
    READER = "`src/probe.py::read`"
    KEEP = "source requirement; at_target; all other acceptance conjuncts"

    def row(self, *, source: str = OP_2, card: str = B, keep: str = KEEP) -> str:
        iv = f"{closures.VERIFY_1}#IV-01"
        return f"| `{source}` | `{card}` | `{iv}` | {self.READER} | {keep} |"

    def corrected(
        self,
        *,
        row: str | None = None,
        checked: bool = True,
        card: str = B,
        evidence: str = "read the window",
    ) -> Package:
        """Round 1 adjudicates the reader of ``card``, round 2 repairs with a supplement."""
        iv, finding = f"{closures.VERIFY_1}#IV-01", OP_2 if card == B else OP_1

        def section(text: str, title: str, *lines: str) -> str:
            body = "\n".join(lines)
            return text.replace(
                "\n## Protected", f"\n## {title}\n\n{body}\n\n## Protected", 1
            )

        def edit(path: str, text: str) -> str:
            if path == closures.IMPL_2:
                return text.replace(
                    "**Start profile:** default\n",
                    "**Start profile:** default\n**Measurement repair supplement:** "
                    f"`{self.SUPPLEMENT}`\n",
                )
            if "-verify-report-" not in path:
                return text
            text = text.replace(
                "\n**Previous verification-chain head:**",
                "\n- **Previous verification-chain head:**",
            ).replace(
                "## Verification moment\n",
                f"## Verification moment\n- **Impl guide:** `{GUIDE}`\n"
                f"- **Source reports:** `{SOURCE}`\n",
            )
            if path == closures.VERIFY_1:
                return section(
                    text,
                    "Reader adjudications",
                    "| Finding | Source | Card | Reader scope | Preserved acceptance |",
                    "|---|---|---|---|---|",
                    f"| `{iv}` | `{finding}` | `{card}` | {self.READER} | {self.KEEP} |",
                )
            if checked:
                text = section(
                    text,
                    "Repair measurement verification",
                    "| Adjudication | Outcome | Evidence |",
                    "|---|---|---|",
                    f"| `{iv}` | checked | {evidence} |",
                )
            return text

        cycle = Package(self, edit=edit)
        found = f"| IV-01 | Probe defect | low | `{card}` | {self.READER} | it polls too briefly | poll the whole window |\n"
        cycle.verify("verified", "partial", ivs=found)
        cycle.row(OP_2)
        cycle.put(
            self.SUPPLEMENT,
            "# Reader supplement\n\n## Repair measurement corrections\n\n"
            "| Source | Card | Adjudication | Reader scope | Preserved acceptance |\n"
            f"|---|---|---|---|---|\n{row or self.row(source=finding, card=card)}\n",
        )
        cycle.verify("not checked", "verified")
        cycle.row()
        cycle.measure(OP_1, OP_2)
        return cycle

    def test_a_checked_correction_completes_the_cycle(self) -> None:
        self.assertEqual(COMPLETE, verdict(self.corrected().state()))

    def test_a_correction_nobody_checked_or_that_its_reader_refuses_is_named(
        self,
    ) -> None:
        for name, options, path in (
            ("not checked", {"checked": False}, closures.VERIFY_2),
            ("weaker", {"row": self.row(keep="at_target")}, closures.IMPL_2),
            ("another card", {"row": self.row(card=A)}, closures.IMPL_2),
            ("a clean card", {"card": A}, closures.IMPL_2),
        ):
            with self.subTest(name):
                cycle = self.corrected(**options)
                state = NamedAloudTests.asked(self, cycle)
                self.assertIn(identity(path), named(state.contradictions))

    def test_a_checked_correction_stays_checked_when_its_report_is_read_again(
        self,
    ) -> None:
        cycle = self.corrected()
        text = cycle.text(closures.VERIFY_2)
        start = text.index("\n## Repair measurement verification")
        text = text[:start] + text[text.index("\n## Protected", start) :]
        text = text.replace(closures.VERIFY_1, closures.VERIFY_2)
        text = text.replace("verifier-2", "verifier-3")
        again = closures.VERIFY_2.replace("-1230.md", "-1250.md")
        cycle.put(again, text)
        self.assertEqual((), cycle.state().contradictions)
        # Only that report hands its check on, and only while its content stands.
        state = cycle.state()
        part = state.chain.segments[-1]
        last = part.checks[-1]
        for reports, refused in (
            (last.record.reports, 0),
            ({"docs/impl-guides/another.md"}, 1),
        ):
            with self.subTest(reports=reports):
                turns = {
                    **part.turns,
                    "docs/impl-guides/another.md": max(part.turns.values()),
                }
                record = SimpleNamespace(reports=reports, outcomes=last.record.outcomes)
                check = SimpleNamespace(path=last.path, text=last.text, record=record)
                seen = SimpleNamespace(
                    guide=part.guide,
                    rounds=part.rounds,
                    turns=turns,
                    checks=(*part.checks[:-1], check),
                )
                said = list(cycle_fold.miscorrected(state.cycle, seen))
                self.assertEqual(refused, len(said), said)
        cycle.rework(self.SUPPLEMENT, "probe.py", "other.py")
        self.assertIn(identity(closures.IMPL_2), named(cycle.state().contradictions))

    def test_a_table_added_to_a_committed_verification_checks_nothing(self) -> None:
        cycle = self.corrected(checked=False)
        rows = "| Adjudication | Outcome | Evidence |\n|---|---|---|\n"
        rows += f"| `{closures.VERIFY_1}#IV-01` | checked | read the window |"
        cycle.rework(
            closures.VERIFY_2,
            "\n## Protected",
            f"\n## Repair measurement verification\n\n{rows}\n\n## Protected",
        )
        said = cycle.state().contradictions
        self.assertEqual({identity(closures.VERIFY_2)}, set(named(said)))
        self.assertIn(": corrections changed since its first version", said[0])
        # The reader asks for evidence and would take a dash for it.
        cycle = self.corrected(evidence="")
        cycle.rework(closures.VERIFY_2, "| checked |  |", "| checked | — |")
        said = cycle.state().contradictions
        self.assertIn(": corrections changed since its first version", said[0])

    def test_a_supplement_changed_or_lost_after_the_end_is_named(self) -> None:
        for name in ("changed", "lost"):
            with self.subTest(name):
                cycle = self.corrected()
                if name == "changed":
                    cycle.rework(self.SUPPLEMENT, "probe.py", "other.py")
                else:
                    (cycle.root / self.SUPPLEMENT).unlink()
                    cycle.commit("lose the supplement")
                state = NamedAloudTests.asked(self, cycle)
                self.assertIn(identity(closures.IMPL_2), named(state.contradictions))


def cycle_phase(ledger: Path) -> str:
    """The newest row's phase cell."""
    return ledger.read_text().splitlines()[-1].split("|")[3].strip()


class CardWithoutARoundTests(unittest.TestCase):
    """The operator's "no" to an unstarted card, and the rest of a partial card."""

    LEDGER_ROW = "| {guide} | {fed} | 1 | 0 | {kind} | 1 | {agents} | run-1 | event |"

    def planned(
        self, sources: dict[str, tuple[str, ...]] | None = None, apart: bool = False
    ) -> Package:
        """One writer holds both cards and the file of the first one, or ``apart``
        three writers hold a card and its file each."""
        from tests.test_round_evidence import guide

        def with_plan(path: str, text: str) -> str:
            if path != GUIDE:
                return text
            plan = (
                guide(*((f"Agent {n}", f"IMPL-{n}", f"src/{n}.py") for n in (1, 2, 3)))
                if apart
                else guide(("Agent 1", "IMPL-1, IMPL-2", "src/1.py"))
            )
            return text + "\n" + plan[plan.index("## Execution plan") :]

        return Package(self, sources, with_plan)

    def dispatched(self, cycle: Package, agents: str, fed: str, kind: str) -> None:
        row = self.LEDGER_ROW.format(guide=GUIDE, fed=fed, kind=kind, agents=agents)
        cycle.ledger.write_text(f"{cycle.ledger.read_text()}\n{row}\n")
        cycle.commit("docs: reserve a dispatch")

    YES = 'operator, 2026-12-31: "tak, samo README"'

    def no(
        self, cycle: Package, words: str = 'operator, 2026-12-31: "nie robimy"'
    ) -> list[str]:
        """Commit the answer on `OP-02`; return what the guard refuses in it."""
        cycle.decide(OP_2, "rejected")
        cycle.rework(DECISION, "operator, fixture session", words)
        return list(subject.report_preflight._guard().analyze(cycle.root).errors)

    def test_a_no_closes_a_card_nobody_started_without_a_writer(self) -> None:
        cycle = self.planned()
        self.assertEqual([], self.no(cycle))
        state = cycle.state()
        self.assertEqual({identity(A)}, set(state.attempt_selection))
        self.assertEqual("repair", state.next_step()[0])
        self.assertNotIn(identity(B), named(state.owed))
        cycle.verify("verified", "not checked")
        cycle.row()
        cycle.measure(OP_1)
        self.assertEqual(COMPLETE, verdict(cycle.state()))

    def test_the_ledger_and_the_commits_say_whether_a_card_was_started(self) -> None:
        for name, row, started in (
            ("no dispatch", None, False),
            ("others of its writer", ("Agent 1 [IMPL-1]", "initial", "planned"), False),
            ("its writer", ("Agent 1", "initial", "planned"), True),
            ("the card", ("Agent 1 [IMPL-2]", "initial", "planned"), True),
            ("an old joined repair", ("Agent 9", "report.md", "repair"), True),
        ):
            with self.subTest(name):
                cycle = self.planned()
                if row:
                    self.dispatched(cycle, *row)
                errors = self.no(cycle)
                self.assertEqual(started, bool(errors), errors)
                self.assertEqual(started, identity(OP_2) in cycle.state().cycle.opened)
        for message in ("fix: by hand [IMPL-2]", "fix(impl-2): correct value"):
            with self.subTest(message):
                cycle = self.planned()
                cycle.put("src/2.py", "changed\n", message)
                self.assertEqual(1, len(self.no(cycle)))

    def test_a_commit_of_cycle_documents_alone_starts_no_card(self) -> None:
        cycle = self.planned()
        cycle.write("docs/audits/note.md", "# A note on IMPL-2\n")
        cycle.ledger.write_text(f"{cycle.ledger.read_text()}\nIMPL-2 waits.\n")
        cycle.commit("docs: plan IMPL-2")
        self.assertEqual([], self.no(cycle))

    def test_a_no_needs_the_words_their_date_and_the_whole_card(self) -> None:
        for words in ('operator: "nie"', "operator, 2026-12-31", "operator"):
            with self.subTest(words):
                self.assertEqual(1, len(self.no(self.planned(), words)))
        shared = self.planned({A: (OP_1,), B: (OP_2, OP_3)})
        self.assertEqual(1, len(self.no(shared)))

    def narrowed(self, cycle: Package, words: str = YES) -> list[str]:
        """Commit the agreed smaller repair of `OP-02`; return the guard's refusals."""
        cycle.decide(OP_2, "narrowed")
        cycle.rework(DECISION, "operator, fixture session", words)
        cycle.rework(
            DECISION,
            "every planning card ran and stopped short | the reading turns",
            "name the certificate in the README | the setting stays",
        )
        return list(subject.report_preflight._guard().analyze(cycle.root).errors)

    def guard_rows(self, cycle: Package, command: str) -> list[str]:
        script = Path(__file__).resolve().parents[1] / "references/finding_guard.py"
        run = subprocess.run(
            [sys.executable, str(script), command, "--root", str(cycle.root)],
            capture_output=True,
            text=True,
            check=True,
        )
        return [line for line in run.stdout.splitlines() if f"`{OP_2}`" in line]

    def test_an_agreed_smaller_repair_ends_the_cycle_and_keeps_the_rest_listed(
        self,
    ) -> None:
        cycle = self.planned()
        self.assertEqual([], self.narrowed(cycle))
        # It closes nothing: the card still runs and still needs its verification.
        state = cycle.state()
        self.assertEqual({identity(A), identity(B)}, set(state.attempt_selection))
        self.assertEqual((), state.limitations)
        cycle.verify("verified", "partial")
        self.assertIn(identity(OP_2), named(cycle.state().owed))
        cycle = self.planned()
        self.narrowed(cycle)
        cycle.finish()
        state = cycle.state()
        self.assertEqual(COMPLETE, verdict(state))
        self.assertEqual(
            (
                f"{identity(OP_2)}: known limitation in {DECISION}: the setting stays; "
                "the operator can restore it",
            ),
            tuple(map(folded, state.limitations)),
        )
        (row,) = self.guard_rows(cycle, "open")
        self.assertEqual("known limitation", row.split("|")[1].strip(" `"))
        self.assertEqual(1, len(self.guard_rows(cycle, "closed")))

    def restore(self, cycle: Package) -> None:
        restore = DECISION.replace("1500", "1501")
        cycle.put(
            restore,
            f"## Triage notes\n\n| Finding | Basket |\n|---|---|\n| `{OP_2}` | repair |\n"
            "\n## Handoff\n- Source: operator\n- Scope: none\n- State: approved\n"
            "- Evidence: operator\n- Next: none\n",
        )

    def test_the_operator_restores_what_the_smaller_repair_left(self) -> None:
        cycle = self.planned()
        self.narrowed(cycle)
        cycle.finish()
        self.restore(cycle)
        state = cycle.state()
        self.assertIn(identity(OP_2), named(state.owed))
        self.assertEqual((), state.limitations)
        (row,) = self.guard_rows(cycle, "open")
        self.assertEqual("unplanned", row.split("|")[1].strip(" `"))
        self.assertEqual([], self.guard_rows(cycle, "closed"))

    def test_the_operator_restores_scope_and_a_new_plan_verifies_it(self) -> None:
        cycle = self.planned()
        self.narrowed(cycle)
        cycle.finish()
        self.restore(cycle)
        guide = "docs/impl-guides/full-guide-20260101-1502.md"
        cycle.replan(SOURCE, OP_2, guide=guide)
        cycle.delivery(
            2, {f"{guide}#IMPL-1": "verified"}, touch=("src/1.py",), guide=guide
        )
        state = cycle.state()
        self.assertNotIn(identity(OP_2), state.cycle.opened)
        self.assertEqual((), state.limitations)

    def test_a_second_smaller_repair_needs_work_after_the_operator_restores_scope(
        self,
    ) -> None:
        cycle = self.planned()
        self.narrowed(cycle)
        decision = cycle.text(DECISION)
        cycle.finish()
        self.restore(cycle)
        cycle.put(DECISION.replace("1500", "1502"), decision)
        state = cycle.state()
        self.assertIn(identity(OP_2), named(state.owed))
        self.assertEqual((), state.limitations)
        (row,) = self.guard_rows(cycle, "open")
        self.assertEqual("unplanned", row.split("|")[1].strip(" `"))
        self.assertEqual([], self.guard_rows(cycle, "closed"))

    def test_a_smaller_repair_needs_the_operators_words_and_their_date(self) -> None:
        for words in ('operator: "tak"', "operator, 2026-12-31", "supervising session"):
            with self.subTest(words):
                cycle = self.planned()
                self.assertTrue(self.narrowed(cycle, words))
                cycle.finish()
                self.assertEqual((), cycle.state().limitations)

    def test_a_register_opened_early_hides_no_later_start(self) -> None:
        cycle = self.planned()
        cycle.put(DECISION, "# Operator decisions\n")
        cycle.put("src/2.py", "changed\n", "fix: by hand [IMPL-2]")
        self.assertEqual(1, len(self.no(cycle)))

    def test_only_the_row_that_counts_dates_the_decision(self) -> None:
        # Whatever only looks like the row came before the start; the row came after.
        row = f'| `{OP_2}` | rejected | operator, 2026-12-31: "nie" | why | when |\n'
        table = (
            "## Finding decisions\n\n| Finding | Decision | Confirmed by | Reason | "
        )
        table += "Revisit when |\n|---|---|---|---|---|\n"
        for name, early in (
            ("a comment", f"<!-- {row.strip()} -->\n"),
            ("a quoted block", f"```\n{table}{row}```\n"),
            ("a draft without a Handoff", table + row),
        ):
            with self.subTest(name):
                cycle = self.planned()
                cycle.put(DECISION, f"# Operator decisions\n\n{early}")
                self.dispatched(cycle, "Agent 1", "initial", "planned")
                cycle.put("src/2.py", "changed\n", "fix: by hand [IMPL-2]")
                self.assertEqual(1, len(self.no(cycle)))

    def test_work_beside_the_plan_or_beside_the_decision_is_a_start(self) -> None:
        cycle = self.planned()
        git(cycle.root, "commit", "--quiet", "--amend", "-m", "package + fix [IMPL-2]")
        self.assertEqual(1, len(self.no(cycle)))
        # Work on a branch the decision did not know, merged after it.
        cycle = self.planned()
        main = git(cycle.root, "symbolic-ref", "--short", "HEAD")
        git(cycle.root, "switch", "--quiet", "-c", "work")
        cycle.put("src/2.py", "changed\n", "fix: by hand [IMPL-2]")
        git(cycle.root, "switch", "--quiet", main)
        self.assertEqual([], self.no(cycle))
        git(cycle.root, "merge", "--quiet", "--no-ff", "-m", "join", "work")
        errors = subject.report_preflight._guard().analyze(cycle.root).errors
        self.assertEqual(1, len(errors), errors)

    def test_a_started_card_stays_owed_beside_its_landed_finding(self) -> None:
        cycle = self.planned()
        cycle.edit = partial(self.red, cycle.edit)
        cycle.verify("verified", "partial")
        cycle.decide(OP_2, "landed")
        cycle.commit("the work went in by hand")
        self.assertIn(identity(B), named(cycle.state().owed))

    @staticmethod
    def red(edit: Callable[[str, str], str], path: str, text: str) -> str:
        row = "| full regression | PASS |"
        return edit(path, text).replace(row, "| full regression | FAIL |")

    def test_a_plan_the_operator_declined_whole_owes_nothing(self) -> None:
        cycle = self.planned({B: (OP_2,)})
        self.assertEqual([], self.no(cycle))
        self.assertEqual(COMPLETE, verdict(cycle.state()))
        # A replan has no dispatch row yet; its cycle's ledger still speaks for it.
        cycle = self.planned()
        cycle.verify(
            "verified",
            "verified",
            ivs=f"| IV-01 | Gap | medium | `{A}` | `src/1.py` | broken | repair |\n",
        )
        gap = f"{closures.VERIFY_1}#IV-01"
        cycle.row(gap)
        cycle.replan(closures.VERIFY_1, gap, guide="docs/impl-guides/next-guide.md")
        cycle.decide(gap, "rejected")
        cycle.rework(
            DECISION, "operator, fixture session", 'operator, 2026-12-31: "nie"'
        )
        state = cycle.state()
        self.assertEqual(
            (identity(GUIDE), identity(closures.VERIFY_1), []),
            (state.guide.ref, state.head and state.head.ref, [*state.contradictions]),
        )
        cycle.row()
        cycle.measure(OP_1, OP_2)
        self.assertEqual(COMPLETE, verdict(cycle.state()))

    def test_a_later_start_changes_no_committed_no(self) -> None:
        cycle = self.planned()
        self.no(cycle)
        main = git(cycle.root, "symbolic-ref", "--short", "HEAD")
        git(cycle.root, "switch", "--quiet", "-c", "later")
        cycle.put("src/9.py", "new\n", "feat: another cycle's card [IMPL-2]")
        git(cycle.root, "switch", "--quiet", main)
        cycle.put("src/8.py", "new\n", "feat: beside it")
        git(cycle.root, "merge", "--quiet", "--no-ff", "-m", "join IMPL-2", "later")
        self.assertEqual(
            [], subject.report_preflight._guard().analyze(cycle.root).errors
        )

    # --- the rest of a partial card ---------------------------------------------

    def partial(
        self, *outcomes: str, gate: str = "assert True", beside: str = ""
    ) -> Package:
        """`B` is partial; the repository declares its whole gate. ``beside`` is the
        message of a commit that changes the file of `B` for another card."""
        three = {A: (OP_1,), B: (OP_2,), C: (OP_3,)}
        cycle = self.planned(three if beside else None, apart=bool(beside))
        if beside:
            git(cycle.root, "commit", "--quiet", "--amend", "-m", "package [IMPL-2]")
            cycle.put("src/2.py", "joined\n", beside)
        cycle.put("check.py", f"{gate}\n")
        cycle.put(
            round_evidence.INTEGRATION_GATE,
            json.dumps(
                {
                    "schema": round_evidence.INTEGRATION_GATE_SCHEMA,
                    "argv": [sys.executable, "check.py"],
                    "reason": "the whole gate",
                }
            ),
        )
        cycle.verify(*(outcomes or ("verified", "partial")))
        return cycle

    def repair(
        self,
        cycle: Package,
        *flags: str,
        card: str = B,
        lines: int = 1,
        files: tuple[str, ...] = ("src/1.py", "src/2.py"),
    ) -> subprocess.CompletedProcess[str]:
        """Stage ``lines`` in two files, then ask for the inline commit."""
        head = git(cycle.root, "rev-parse", "HEAD")[:7]
        for name in files:
            text = cycle.text(name)
            added = "".join(f"{head} {number}\n" for number in range(lines))
            Path(cycle.root / name).write_text(text + added)
        git(cycle.root, "add", "--all")
        message = cycle.root / ".git/message"
        message.write_text("fix: the rest of a card\n")
        tool = Path(subject.__file__).with_name("lifecycle_gate_dispatch.py")
        return subprocess.run(
            [
                *(sys.executable, str(tool), "--root", str(cycle.root)),
                *("--commit-index", "--inline-repair", card),
                *("--message-file", str(message), "--allow-project-gate", *flags),
            ],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_one_small_repair_of_a_partial_card_goes_to_its_verifier(self) -> None:
        cycle = self.partial()
        done = self.repair(cycle)
        self.assertEqual(0, done.returncode, done.stderr)
        state = cycle.state()
        (item,) = state.inline_cards
        self.assertEqual(
            (identity(B), git(cycle.root, "rev-parse", "HEAD"), [identity(A)]),
            (item["card"], item["commit"], item["also_check"]),
        )
        # The verifier's work ends at this commit, whatever the list holds.
        self.assertEqual(2, item["scope"].count(f"{item['commit'][:12]}^.."))
        cycle.row(OP_2)
        step, said = cycle.state().next_step()
        self.assertIsNone(step)
        self.assertIn(identity(A), said)
        self.assertIsNone(
            subject.verification_launch_scope(
                cycle.root, GUIDE, cycle.text(GUIDE), closures.IMPL_1, item["commit"]
            )[0]
        )
        again = self.repair(cycle)
        self.assertEqual(1, again.returncode)
        self.assertIn("INLINE_REPAIR_CARD", again.stderr)

    def test_the_whole_gate_reads_the_staged_tree_and_what_it_is_lent(self) -> None:
        # A wave leaves ignored files behind; a consumer's gate would count them.
        there = "import os\nassert os.path.exists('left.txt') is "
        for gate, flags, status in (
            ("False", (), 0),
            ("True", (), 1),
            ("True", ("--gate-overlay", "left.txt"), 0),
        ):
            with self.subTest(gate=gate, flags=flags):
                cycle = self.partial(gate=there + gate)
                with (cycle.root / ".git/info/exclude").open("a") as exclude:
                    exclude.write("/left.txt\n")
                (cycle.root / "left.txt").write_text("of an earlier wave\n")
                done = self.repair(cycle, *flags)
                self.assertEqual(status, done.returncode, done.stderr)

    def test_a_trailer_on_a_commit_outside_the_bound_is_no_repair(self) -> None:
        cycle = self.partial()
        long = "line\n" * 21
        cycle.put("src/2.py", long, f"fix: by hand\n\nInline-repair: {B}\n")
        self.assertEqual((), cycle.state().inline_cards)

    def test_a_red_fix_may_run_again_and_another_may_not_follow(self) -> None:
        there = "import os\nassert os.path.exists('left.txt')"
        cycle = self.partial(gate=there)
        with (cycle.root / ".git/info/exclude").open("a") as exclude:
            exclude.write("/left.txt\n")
        (cycle.root / "left.txt").write_text("lent\n")
        self.assertIn("TARGETED_GATE_FAILED", self.repair(cycle).stderr)
        lent = ("--gate-overlay", "left.txt")
        self.assertIn("INLINE_REPAIR_CARD", self.repair(cycle, *lent, lines=2).stderr)
        git(cycle.root, "reset", "--quiet", "--hard")
        self.assertEqual(0, self.repair(cycle, *lent).returncode)

    def test_a_repair_is_due_for_its_verifier_with_the_last_round_spent(self) -> None:
        cycle = self.partial()
        self.assertEqual(0, self.repair(cycle).returncode)
        cycle.row(OP_2)
        budget = subject._resume_budget
        with patch.object(subject, "_resume_budget") as b:
            b.side_effect = lambda *a, **k: (*budget(*a, **k)[:2], 1, 3)
            state = cycle.state()
        self.assertEqual((1, 1), (state.spent, state.bound))
        self.assertIn("repaired inline", state.next_step()[1])

    def test_a_card_that_changed_the_file_outside_its_plan_is_checked_too(self) -> None:
        for message, near in (
            ("integration: IMPL-1", [A]),
            ("integration\n\nJoins what IMPL-01 left open.", [A]),
            ("integration: IMPL-3", [C]),
            ("fix(impl-3): correct value", [C]),
            ("integration of the wave", [A, C]),
        ):
            with self.subTest(message):
                cycle = self.partial("verified", "partial", "verified", beside=message)
                done = self.repair(cycle, files=("src/2.py",))
                self.assertEqual(0, done.returncode, done.stderr)
                (item,) = cycle.state().inline_cards
                self.assertEqual([*map(identity, near)], item["also_check"])

    def test_a_file_that_moved_after_the_plan_keeps_its_cards(self) -> None:
        # The plan gives `src/1.py` to `A`; the card repaired in place now holds it.
        cycle = self.partial("verified", "partial", "verified", beside="join [IMPL-2]")
        cycle.put("src/1.py", "one\ntwo\nthree\n", "feat: the first card [IMPL-1]")
        git(cycle.root, "rm", "--quiet", "src/2.py")
        cycle.commit("refactor: drop the old settings [IMPL-2]")
        git(cycle.root, "mv", "src/1.py", "src/2.py")
        cycle.commit("refactor: move settings [IMPL-2]")
        done = self.repair(cycle, files=("src/2.py",))
        self.assertEqual(0, done.returncode, done.stderr)
        (item,) = cycle.state().inline_cards
        self.assertIn(identity(A), item["also_check"])
        self.assertEqual(["src/2.py"], item["files"])

    def test_the_verifier_s_own_words_admit_a_file_and_a_refusal_lists_them(
        self,
    ) -> None:
        for said, code in (("`table.py` holds the cause", 0), ("nothing", 1)):
            with self.subTest(said):
                cycle = self.partial("verified", "partial")
                cycle.put("src/table.py", "VALUE = 1\n", "feat: a table [IMPL-2]")
                section = f"\n### IMPL-2 — a card\n\n{said}\n"
                text = cycle.text(closures.VERIFY_1)
                cycle.put(closures.VERIFY_1, f"{text}{section}", "docs: its section")
                done = self.repair(cycle, files=("src/table.py",))
                self.assertEqual(code, done.returncode, done.stderr)
                if code:
                    refusal = done.stderr.partition("INLINE_REPAIR_OUT_OF_BOUND: ")[2]
                    changed, _, allowed = refusal.partition("must be among: ")
                    self.assertIn("src/table.py", changed)
                    self.assertIn("src/2.py", allowed)
                    self.assertNotIn("src/table.py", allowed)

    def test_a_card_of_a_shared_commit_is_read_again_whatever_its_text_says(
        self,
    ) -> None:
        # The plan gives `src/1.py` to `A`; only the shared commit says it changed more.
        cycle = self.partial("verified", "partial", "verified", beside="join [IMPL-2]")
        cycle.put("src/2.py", "together\n", "wave 1 writer [IMPL-1, IMPL-2]")
        self.assertEqual(0, self.repair(cycle, files=("src/2.py",)).returncode)
        (item,) = cycle.state().inline_cards
        self.assertEqual([identity(A)], item["also_check"])

    def test_a_word_of_the_verifier_is_no_file_name(self) -> None:
        # `bin/run` has no extension, so only a code span or its path names it.
        for said, code in (
            ("The checks run locally", 1),
            ("`run` holds the cause", 0),
            ("the cause is ./bin/run", 0),
        ):
            with self.subTest(said):
                cycle = self.partial("verified", "partial")
                cycle.put("bin/run", "first\n", "feat: a command [IMPL-2]")
                section = f"\n### IMPL-2 — a card\n\n{said}\n"
                text = cycle.text(closures.VERIFY_1)
                cycle.put(closures.VERIFY_1, f"{text}{section}", "docs: its section")
                done = self.repair(cycle, files=("bin/run",))
                self.assertEqual(code, done.returncode, done.stderr)

    def test_who_uses_the_change_is_listed_and_its_cards_are_judged(self) -> None:
        # `C` reads what the repair of `B` changed, and no list of files shows it.
        cycle = self.partial("verified", "partial", "verified", beside="join [IMPL-2]")
        self.assertEqual(0, self.repair(cycle, files=("src/2.py",)).returncode)
        (item,) = cycle.state().inline_cards
        self.assertEqual([], item["also_check"])
        commit = item["commit"][:12]
        path = closures.VERIFY_1.replace("-1130.md", "-1230.md")
        lost = f"- **Lost behaviour {commit}:** none, compared both values\n"
        used = f"- **Users of the change {commit}:** "
        one = "`value` in `src/2.py:1`: `src/3.py:4` reads it, IMPL-3"
        template = item["answer"][1].partition(":** ")[2]

        def draft(answer: str, third: str) -> list[str]:
            text = cycle.text(closures.VERIFY_1).replace("verifier-1", "verifier-2")
            text = text.replace(
                f"`{closures.IMPL_1}`, `none`",
                f"`{closures.IMPL_1}`, `{closures.VERIFY_1}`",
            )
            text = text.replace("head:** `none`", f"head:** `{closures.VERIFY_1}`")
            text = text.replace(
                "## Verification moment\n",
                f"## Verification moment\n{answer}- Re-measured set: `{A}`, `{B}`, `{C}`\n",
            )
            text = text.replace(f"| `{A}` | verified |", f"| `{A}` | not checked |")
            text = text.replace(f"| `{B}` | partial |", f"| `{B}` | verified |")
            text = text.replace(f"| `{C}` | verified |", f"| `{C}` | {third} |")
            return cycle_fold.draft_refusals(cycle.root, path, text)

        for name, answer, third, count in (
            ("no list", lost, "verified", 1),
            ("an empty list", f"{lost}{used}none\n", "verified", 1),
            ("the template", f"{lost}{used}{template}\n", "verified", 1),
            (
                "a listed card without a verdict",
                f"{lost}{used}{one}\n",
                "not checked",
                1,
            ),
            ("a listed card", f"{lost}{used}{one}\n", "verified", 0),
            *(
                (f"a card on a later line: {more!r}", f"{lost}{used}{more}\n", third, n)
                for more in (
                    "`b` read by check.py\n`value` read by src/3.py IMPL-3",
                    "`b` read by check.py\n  - `value` read by src/3.py IMPL-3",
                    "\n- `b`: check.py\n\n- `value`: src/3.py, IMPL-3",
                    "\n\n| Value | Card |\n|---|---|\n| `value` | IMPL-3 |\n",
                )
                for third, n in (("not checked", 1), ("verified", 0))
            ),
            (
                "nobody",
                f"{lost}{used}none, `git grep -n value` finds only `src/2.py`\n",
                "not checked",
                0,
            ),
        ):
            with self.subTest(name):
                said = draft(answer, third)
                self.assertEqual(count, len(said), said)

    def of_finding(self, *, beside: str = "join [IMPL-2]") -> tuple[Package, str]:
        """All cards verified, beside a finding of that report about the file of `B`."""
        cycle = self.partial("verified", "partial", "verified", beside=beside)
        gap = f"{closures.VERIFY_1}#IV-01"
        row = f"| IV-01 | Gap | low | `{B}` | `src/2.py` | broken | repair |\n"
        effect = (
            "\n## Expected effects\n\n| Finding | Observable | Read how | Value at emission |\n"
            f"|---|---|---|---|\n| `{gap}` | lines | `wc -l src/2.py` | 1; target: 2 |\n"
        )
        text = cycle.text(closures.VERIFY_1).replace(
            "\n## Card verification\n",
            f"\n## Findings\n\n{IV_HEADER}{row}{effect}\n## Card verification\n",
        )
        text = text.replace("- Scope: ", "- Scope: IV-01, ")
        cycle.put(closures.VERIFY_1, text.replace("| partial |", "| verified |"))
        git(cycle.root, "reset", "--quiet", "--soft", "HEAD~2")
        cycle.commit("docs: the verification with its finding")
        return cycle, gap

    def test_a_repair_of_a_finding_goes_to_a_narrow_verification_too(self) -> None:
        cycle, gap = self.of_finding()
        launch = (cycle.root, GUIDE, cycle.text(GUIDE), closures.IMPL_1)
        due = subject.verification_launch_scope(
            *launch, git(cycle.root, "rev-parse", "HEAD")
        )
        self.assertEqual(("verification is not due for this attempt", ()), due)
        done = self.repair(cycle, card=gap, files=("src/2.py",))
        self.assertEqual(0, done.returncode, done.stderr)
        head = git(cycle.root, "rev-parse", "HEAD")
        reason, (item,) = subject.verification_launch_scope(*launch, head)
        self.assertIsNone(reason)
        # The card its row names, and not every card because the commit names none.
        self.assertEqual(
            (identity(gap), head, ["src/2.py"], [identity(B)], []),
            tuple(
                item[key]
                for key in ("finding", "commit", "files", "also_check", "unfinished")
            ),
        )
        self.assertEqual(2, item["scope"].count(f"{head[:12]}^.."))
        self.assertEqual(2, len(item["answer"]))
        self.assertEqual((), cycle.state().inline_cards)

    def test_a_finding_repaired_twice_lists_no_more_cards(self) -> None:
        cycle, gap = self.of_finding()
        for _ in range(2):
            done = self.repair(cycle, card=gap, files=("src/2.py",))
            self.assertEqual(0, done.returncode, done.stderr)
        self.assertEqual(
            [[identity(B)], [identity(B)]],
            [item["also_check"] for item in cycle.state().inline_repairs],
        )

    def test_a_finding_repaired_before_a_new_attempt_s_check_keeps_it_full(
        self,
    ) -> None:
        cycle, gap = self.of_finding()
        self.assertEqual(
            0, self.repair(cycle, card=gap, files=("src/2.py",)).returncode
        )
        with patch.object(cycle_fold.State, "running", True):
            (item,) = cycle.state().inline_repairs
        self.assertEqual(["src/2.py"], item["files"])
        self.assertEqual(set(), {"scope", "answer"} & item.keys())

    def test_what_takes_the_ordinary_round_instead(self) -> None:
        for name, outcomes, options, gate, code in (
            (
                "too long",
                (),
                {"lines": 11},
                "assert True",
                "INLINE_REPAIR_OUT_OF_BOUND",
            ),
            ("red gate", (), {}, "assert 0", "TARGETED_GATE_FAILED"),
            ("verified", (), {"card": A}, "assert True", "INLINE_REPAIR_CARD"),
            (
                *("failed", ("verified", "failed"), {}),
                *("assert True", "INLINE_REPAIR_CARD"),
            ),
        ):
            with self.subTest(name):
                cycle = self.partial(*outcomes, gate=gate)
                head = git(cycle.root, "rev-parse", "HEAD")
                refused = self.repair(cycle, **options)
                self.assertEqual(1, refused.returncode, refused.stderr)
                self.assertIn(code, refused.stderr)
                self.assertEqual(head, git(cycle.root, "rev-parse", "HEAD"))
        undeclared = self.partial()
        git(undeclared.root, "rm", "--quiet", round_evidence.INTEGRATION_GATE)
        undeclared.commit("drop the declaration")
        self.assertIn("INLINE_REPAIR_NO_WHOLE_GATE", self.repair(undeclared).stderr)

    def test_a_repair_that_breaks_the_card_beside_it_is_stopped(self) -> None:
        # The whole gate is green, so only the verifier can see what `A` lost.
        cycle = self.partial()
        self.assertEqual(0, self.repair(cycle).returncode)
        commit = git(cycle.root, "rev-parse", "HEAD")
        cycle.row(OP_2)
        head = cycle.text(closures.VERIFY_1).replace("verifier-1", "verifier-2")
        path = closures.VERIFY_1.replace("-1130.md", "-1230.md")

        def draft(beside: str, answer: str, iv: str = "") -> str:
            text = head.replace(f"`{closures.IMPL_1}`, `none`", "@")
            text = text.replace("head:** `none`", f"head:** `{closures.VERIFY_1}`")
            text = text.replace("@", f"`{closures.IMPL_1}`, `{closures.VERIFY_1}`")
            text = text.replace(
                "## Verification moment\n",
                f"## Verification moment\n{answer}- Re-measured set: `{A}`, `{B}`\n",
            )
            text = text.replace(f"| `{A}` | verified |", f"| `{A}` | {beside} |")
            text = text.replace(f"| `{B}` | partial |", f"| `{B}` | verified |")
            if iv:
                text = text.replace(
                    "\n## Card verification\n",
                    f"\n## Findings\n\n{IV_HEADER}{iv}\n## Card verification\n",
                ).replace("- Scope: ", "- Scope: IV-01, ")
            return text

        def refused(text: str) -> list[str]:
            return cycle_fold.draft_refusals(cycle.root, path, text)

        lost = f"- **Lost behaviour {commit[:12]}:** the first card's value\n"
        lost += (
            f"- **Users of the change {commit[:12]}:** `value`: `src/1.py:1`, IMPL-1\n"
        )
        iv = f"| IV-01 | Gap | medium | `{A}` | `src/1.py` | broken | repair |\n"
        for text, count in (
            (draft("verified", ""), 2),
            (draft("verified", lost.replace("the first card's value", "TBD")), 1),
            (draft("not checked", lost), 1),
            (draft("failed", lost), 1),
            (draft("verified", lost), 0),
            (draft("failed", lost, iv), 0),
        ):
            with self.subTest(text=text[:1200]):
                self.assertEqual(count, len(refused(text)), refused(text))
        cycle.put(path, draft("verified", lost))
        cycle.row()
        cycle.measure(OP_1, OP_2, closing=path)
        self.assertEqual(COMPLETE, verdict(cycle.state()))
        git(cycle.root, "reset", "--quiet", "--hard", "HEAD~3")
        cycle.put(path, draft("failed", lost, iv))
        state = cycle.state()
        self.assertEqual((False, []), (state.complete, list(state.contradictions)))
        self.assertIn(identity(f"{path}#IV-01"), state.target_ivs)
        self.assertEqual((), state.inline_cards)


class KnownLimitationTests(unittest.TestCase):
    REF = f"{SOURCE}#CR-01"
    TABLE = "| Finding | Basket | Reason | Evidence |\n|---|---|---|---|\n"
    READER = "**Second reading:** second-model; agrees: CR-01; repair: none"
    NOTICE = f"{REF}: known limitation in {GUIDE}; the operator can restore it"

    def package(
        self,
        *,
        ref: str = REF,
        rows: str | None = None,
        sources: tuple[str, ...] = (SOURCE,),
        planned: bool = False,
    ) -> Package:
        name = ref.partition("#")[2]

        def edit(path: str, text: str) -> str:
            if path == SOURCE and not planned:
                return text.replace(
                    "\n## Handoff", f"| {name} | medium | uncarded |\n\n## Handoff"
                ).replace("- Scope: OP-01\n", f"- Scope: OP-01, {name}\n")
            if path == GUIDE:
                source = ", ".join(f"`{report}`" for report in sources)
                return text.replace(
                    "\n## Cards",
                    f"\n**Source:** {source}\n\n{rows or ''}\n## Cards",
                )
            return text

        return Package(self, {A: (OP_1, ref) if planned else (OP_1,)}, edit)

    def triage(self, *rows: tuple[str, str], reader: str = READER) -> str:
        # A separate table for each pass so the second reader can overturn the first.
        return (
            "## Triage notes\n\n"
            + f"\n{reader}\n\n".join(
                f"{self.TABLE}| `{ref}` | {basket} | no loss | trace.log |\n"
                for ref, basket in rows
            )
            + (f"\n{reader}\n" if len(rows) == 1 else "")
        )

    def guard(self, cycle: Package, command: str = "open") -> str:
        script = (
            Path(subject.__file__).resolve().parents[1] / "references/finding_guard.py"
        )
        run = subprocess.run(
            [sys.executable, str(script), command, "--root", str(cycle.root)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, run.returncode, run.stderr)
        return run.stdout

    def opening(self, cycle: Package, ref: str = REF) -> tuple[str, str]:
        (line,) = [
            line for line in self.guard(cycle).splitlines() if f"`{ref}` |" in line
        ]
        _, state, _, _, _, evidence, _ = line.split("|")
        return state.strip(), evidence.strip()

    def readings(self, cycle: Package) -> tuple[dict[str, Any], str, str]:
        code, out, err = base.drive(*cycle.argv())
        self.assertEqual(0, code, err)
        return (
            json.loads(out),
            err,
            subject.render_progress(cycle.root, GUIDE)["display"],
        )

    def test_01_the_final_row_of_the_triage_table_stands(self) -> None:
        for first, last, expected in (
            ("repair", "known limitation", ("known limitation", GUIDE)),
            ("known limitation", "repair", ("unplanned", "no guide")),
        ):
            with self.subTest(first=first, last=last):
                rows = self.triage((self.REF, first), ("CR-01", last))
                # An unrelated table after triage has no verdict.
                rows += (
                    f"\n| Example | Meaning |\n|---|---|\n| `{self.REF}` | {first} |\n"
                )
                self.assertEqual(expected, self.opening(self.package(rows=rows)))

    def test_02_without_a_named_second_reader_the_cycle_stays_owed(self) -> None:
        for line in (
            "",
            "**Second reading:** no second model; agrees: CR-01",
            "**Second reading:** <model>; agrees: CR-01",
            "**Second reading:** second-model; agrees: none; repair: CR-01",
            "**Second reading:** second-model; agrees: CR-02; repair: none",
            "**Second reading:** second-model",
            "**Second reading:** second-model; agrees: none; disputes: CR-01",
            "**Second reading:** second-model; agrees: all but CR-01; repair: none",
            f"{self.READER}\n**Second reading:** no second model; agrees: none; repair: CR-01",
        ):
            with self.subTest(line=line):
                cycle = self.package(
                    rows=self.triage((self.REF, "known limitation"), reader=line)
                )
                cycle.finish()
                result, _, _ = self.readings(cycle)
                self.assertFalse(result["cycle_complete"])
                self.assertTrue(any(row.startswith(self.REF) for row in result["owed"]))
                self.assertEqual(("unplanned", "no guide"), self.opening(cycle))

    def test_02_a_row_the_second_reader_disputed_stands_once_judged_again(self) -> None:
        reader = "**Second reading:** second-model; agrees: none; repair: CR-01"
        for last, expected in (
            ("known limitation", ("known limitation", GUIDE)),
            ("repair", ("unplanned", "no guide")),
        ):
            with self.subTest(last=last):
                rows = self.triage(
                    (self.REF, "known limitation"), (self.REF, last), reader=reader
                )
                self.assertEqual(expected, self.opening(self.package(rows=rows)))

    def test_02_a_second_table_counts_only_for_a_row_the_second_reader_disputed(
        self,
    ) -> None:
        for disputed in ("none", "CR-07"):
            with self.subTest(disputed=disputed):
                rows = self.triage(
                    (self.REF, "known limitation"),
                    (self.REF, "known limitation"),
                    reader=f"**Second reading:** second-model; agrees: none; repair: {disputed}",
                )
                cycle = self.package(rows=rows).finish()
                result, _, _ = self.readings(cycle)
                self.assertFalse(result["cycle_complete"])
                self.assertTrue(any(row.startswith(self.REF) for row in result["owed"]))
                self.assertEqual(("unplanned", "no guide"), self.opening(cycle))

    def test_02_the_second_table_is_final_and_stands_apart(self) -> None:
        reader = "**Second reading:** second-model; agrees: none; repair: CR-01"
        limit = (self.REF, "known limitation")
        thrice = self.triage(limit, (self.REF, "repair"), reader=reader)
        glued = self.triage(limit, reader=reader)
        table = glued[glued.index("| Finding") : glued.index("\n\n**")]
        for name, rows in (
            ("third table", f"{thrice}\n{table}\n"),
            ("glued", glued.replace(table, f"{table}\n{table}")),
        ):
            with self.subTest(name=name):
                self.assertEqual(
                    ("unplanned", "no guide"), self.opening(self.package(rows=rows))
                )

    def test_02_agreement_to_one_finding_never_covers_its_namesake(self) -> None:
        other = "docs/audits/other.md"
        row = f"| `{other}#CR-01` | known limitation | no loss | trace.log |\n"
        for agreed, expected in (
            (self.REF, "known limitation"),
            ("CR-01", "unplanned"),
        ):
            with self.subTest(agreed=agreed):
                rows = self.triage(
                    (self.REF, "known limitation"),
                    reader=self.READER.replace("CR-01", agreed),
                ).replace("\n\n**Second", f"\n{row}\n**Second")
                cycle = self.package(rows=rows, sources=(SOURCE, other))
                cycle.put(other, cycle.text(SOURCE))
                self.assertEqual(expected, self.opening(cycle)[0])
                self.assertEqual("unplanned", self.opening(cycle, f"{other}#CR-01")[0])

    def test_02_a_row_written_twice_in_one_table_is_not_judged_again(self) -> None:
        reader = "**Second reading:** second-model; agrees: none; repair: CR-01"
        rows = self.triage((self.REF, "known limitation"), reader=reader)
        line = next(line for line in rows.splitlines() if self.REF in line)
        cycle = self.package(rows=rows.replace(line, f"{line}\n{line}"))
        self.assertEqual(("unplanned", "no guide"), self.opening(cycle))

    def test_02_a_later_guide_that_asks_for_repair_ends_the_limitation(self) -> None:
        # A triage that rejects nothing writes no line about a second reading.
        for reader in (self.READER, ""):
            with self.subTest(reader=reader):
                cycle = self.package(rows=self.triage((self.REF, "known limitation")))
                cycle.put(
                    "docs/impl-guides/later-guide.md",
                    cycle.text(GUIDE)
                    .replace(GOAL, "docs/impl-guides/later-goal.md")
                    .replace("known limitation", "repair")
                    .replace(self.READER, reader),
                )
                self.assertEqual(("unplanned", "no guide"), self.opening(cycle))

    def test_03_a_bare_id_requires_one_source_but_an_exact_ref_selects_one(
        self,
    ) -> None:
        other = "docs/audits/other.md"
        for cell, expected in (
            ("CR-01", ("unplanned", "no guide")),
            (self.REF, ("known limitation", GUIDE)),
        ):
            with self.subTest(cell=cell):
                cycle = self.package(
                    rows=self.triage(
                        (cell, "known limitation"),
                        reader=self.READER.replace("CR-01", self.REF),
                    ),
                    sources=(SOURCE, other),
                )
                cycle.put(other, cycle.text(SOURCE))
                self.assertEqual(expected, self.opening(cycle))
                self.assertEqual(
                    ("unplanned", "no guide"), self.opening(cycle, f"{other}#CR-01")
                )

    def test_03_a_source_that_is_no_report_leaves_a_bare_id_unique(self) -> None:
        rows = self.triage((self.REF, "known limitation")).replace(self.REF, "CR-01")
        for beside, expected in (
            ("docs/specs/idea.md", "known limitation"),
            ("docs/audits/lost.md", "unplanned"),
        ):
            with self.subTest(beside=beside):
                cycle = self.package(rows=rows, sources=(SOURCE, beside))
                self.assertEqual(expected, self.opening(cycle)[0])

    def test_06_a_root_whose_history_is_not_read_makes_no_limitation(self) -> None:
        cycle = self.package(rows=self.triage((self.REF, "known limitation")))
        nested = cycle.root / "nested"
        nested.mkdir()
        git(cycle.root, "mv", "docs", "nested/docs")
        git(cycle.root, "commit", "-qm", "move the documents into a folder")
        run = subprocess.run(
            [
                sys.executable,
                str(
                    Path(subject.__file__).resolve().parents[1]
                    / "references/finding_guard.py"
                ),
                "open",
                "--root",
                str(nested),
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertNotIn("| known limitation |", run.stdout)
        self.assertIn(f"`{self.REF}`", run.stdout)

    def test_04_reserved_prefixes_cards_and_decisions_keep_their_states(self) -> None:
        for name in ("OP-02", "IV-01", "EFF-01"):
            with self.subTest(name=name):
                ref = f"{SOURCE}#{name}"
                cycle = self.package(
                    ref=ref, rows=self.triage((ref, "known limitation"))
                )
                self.assertEqual(("unplanned", "no guide"), self.opening(cycle, ref))
        rows = self.triage((self.REF, "known limitation"))
        self.assertEqual(
            ("not attempted", A), self.opening(self.package(rows=rows, planned=True))
        )
        cycle = self.package(rows=rows).finish()
        foreign = self.package(planned=True).text(GUIDE)
        cycle.put(
            "docs/impl-guides/foreign-guide.md",
            foreign.replace(GOAL, "docs/impl-guides/foreign-goal.md"),
        )
        result, _, _ = self.readings(cycle)
        self.assertFalse(result["cycle_complete"])
        self.assertTrue(any(row.startswith(self.REF) for row in result["owed"]))

        cycle = self.package(rows=rows)
        cycle.rejects(self.REF)
        self.assertNotIn(f"`{self.REF}` |", self.guard(cycle))

    def test_05_operator_restoration_passes_the_guard_and_survives_a_later_guide(
        self,
    ) -> None:
        rows = self.triage((self.REF, "known limitation"))
        cycle = self.package(rows=rows).finish()
        self.assertEqual(("known limitation", GUIDE), self.opening(cycle))

        def decision(ref: str) -> str:
            return (
                f"## Triage notes\n\n| Finding | Basket |\n|---|---|\n| `{ref}` | repair |\n"
                "\n## Handoff\n- Source: operator\n- Scope: none\n- State: approved\n"
                "- Evidence: operator\n- Next: none\n"
            )

        cycle.put(DECISION, decision("CR-01"))
        self.assertEqual(("known limitation", GUIDE), self.opening(cycle))
        # The approved restoration is a fresh report and Scope names zero closures.
        restore = DECISION.replace("1500", "1501")
        cycle.write(restore, decision(self.REF))
        git(cycle.root, "add", "--", restore)
        self.guard(cycle, "check")
        self.assertEqual(("known limitation", GUIDE), self.opening(cycle))
        cycle.commit("operator restores the exact finding")
        cycle.put(
            "docs/impl-guides/later-guide.md",
            cycle.text(GUIDE).replace(GOAL, "docs/impl-guides/later-goal.md"),
        )
        self.assertEqual(("unplanned", "no guide"), self.opening(cycle))
        result, _, _ = self.readings(cycle)
        self.assertFalse(result["cycle_complete"])
        self.assertTrue(any(row.startswith(self.REF) for row in result["owed"]))
        git(cycle.root, "rm", "--", restore)
        git(cycle.root, "commit", "-qm", "Remove the decision report")
        self.assertEqual(("unplanned", "no guide"), self.opening(cycle))

    def test_06_a_later_addition_or_edit_of_triage_cannot_complete_a_cycle(
        self,
    ) -> None:
        for initial in (
            "",
            self.triage((self.REF, "repair")),
            self.triage((self.REF, "known limitation")),
        ):
            with self.subTest(initial=initial):
                cycle = self.package(rows=initial).finish()
                replacement = self.triage((self.REF, "known limitation")).replace(
                    "trace.log", "revised.log"
                )
                text = cycle.text(GUIDE)
                cycle.put(
                    GUIDE,
                    text.replace(initial, replacement)
                    if initial
                    else text.replace("## Cards", replacement + "\n## Cards"),
                )
                result, _, _ = self.readings(cycle)
                self.assertEqual(("unplanned", "no guide"), self.opening(cycle))
                self.assertFalse(result["cycle_complete"])
                self.assertTrue(any(row.startswith(self.REF) for row in result["owed"]))

        cycle = self.package(rows=self.triage((self.REF, "known limitation")))
        cycle.put(GUIDE, cycle.text(GUIDE) + "\n## Notes\n\nAn unrelated note.\n")
        self.assertEqual(("known limitation", GUIDE), self.opening(cycle))

    def test_07_both_readers_show_the_limit_even_after_completion(self) -> None:
        cycle = self.package(rows=self.triage((self.REF, "known limitation")))
        result, notes, progress = self.readings(cycle)
        self.assertFalse(result["cycle_complete"])
        self.assertIn(f"round close: {self.NOTICE}", notes.splitlines())
        self.assertIn(self.NOTICE, progress.splitlines())
        cycle.verify("verified")
        cycle.row(self.REF)
        cycle.measure(OP_1)
        result, notes, progress = self.readings(cycle)
        self.assertTrue(result["cycle_complete"], result)
        self.assertEqual(1, result["open_set_cardinality"])
        self.assertEqual([self.NOTICE], result["known_limitations"])
        self.assertEqual(
            subject.open_set_digest((self.REF,)), result["open_set_digest"]
        )
        self.assertIn(f"round close: {self.NOTICE}", notes.splitlines())
        self.assertIn(self.NOTICE, progress.splitlines())

    def test_07_a_foreign_guide_does_not_remove_this_cycles_debt(self) -> None:
        cycle = self.package().finish()
        foreign = "docs/impl-guides/foreign-guide.md"
        triage = self.triage((self.REF, "known limitation"))
        cycle.put(
            foreign,
            cycle.text(GUIDE)
            .replace(GOAL, "docs/impl-guides/foreign-goal.md")
            .replace("## Cards", triage + "\n## Cards"),
        )
        self.assertEqual(("known limitation", foreign), self.opening(cycle))
        result, notes, progress = self.readings(cycle)
        self.assertFalse(result["cycle_complete"])
        self.assertTrue(any(row.startswith(self.REF) for row in result["owed"]))
        self.assertNotIn(f"round close: {self.NOTICE}", notes.splitlines())
        self.assertNotIn(self.NOTICE, progress.splitlines())


if __name__ == "__main__":
    unittest.main()
