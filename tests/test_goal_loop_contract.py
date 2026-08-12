"""Contract test for the `/goal` condition-string length bound — IMPL-7.

`docs/audits/operator-findings-20260806-1540.md#OP-01`: this toolkit correctly
inherits `/goal`'s 4,000-character condition bound — `references/goal-loop.md` states
it twice (`:11`, `:88`) and `review-cycle/SKILL.md` cites that reference seven times —
but nothing measured it. `grep -rn "4000" tests/` returned zero matches, so an overrun
was discovered by the operator, at their terminal, after the planning round that
produced it had already finished (the measured case: `Goal condition is limited to
4000 characters (got 8306)`, `docs/impl-guides/review-cycle-delivery-20260806-1542.md:15`).

This file is that measurement. It is also this guide's new pattern (`…-impl-guide-
20260806-2039.md`, "New Patterns This Guide Introduces"): **a published template is
measured against the ceiling it must fit, at authoring time**, not against a future
emission nobody can see before `/goal` refuses it.

**The bound is the harness's, not this repository's, and it can change without any
commit here.** `GOAL_CONDITION_CHAR_BOUND` below is not invented — it is the same
figure `references/goal-loop.md` already states at `:11` and `:88`.
`test_goal_loop_reference_states_the_bound_the_constant_carries` ties the two together
so a harness change that updates the reference but not this constant (or vice versa)
fails loudly instead of drifting apart. A reader who learns `/goal`'s own limit moved
updates both lines in that file and this one constant, together.

**Characters, not bytes.** The condition string is Polish operator-facing output
(`references/polish-output-profile.md`), and `/goal` counts the string it is handed,
not its UTF-8 encoding — a diacritic such as `ą` or `ł` costs one *character* and two
*bytes*. Every length in this file is `len()` on a Python `str`, which counts code
points (== characters here, since this repository's Markdown ships NFC), never
`len(x.encode())`.
"""

from __future__ import annotations

import re
import unittest

from markdown_it import MarkdownIt

from tests.contract_support import (
    ROOT,
    active_instruction_markdown,
    tracked_markdown_records,
)
from tests.support import load_guard

GUARD = load_guard("finding_guard_goal_loop_contract")

GOAL_LOOP_REFERENCE = ROOT / "references" / "goal-loop.md"
REVIEW_CYCLE_SKILL = ROOT / "review-cycle" / "SKILL.md"

# Provenance: `/goal <condition>` itself enforces this ceiling; it is a property of the
# harness, not of this repository. `references/goal-loop.md` is where the toolkit
# states it — twice, matched by BOUND_WORDING below rather than restated as a second
# magic number here with no link back to the first.
GOAL_CONDITION_CHAR_BOUND = 4000

# Anchored on "char", not on the bare digits: `design-prototype/SKILL.md` legitimately
# says "a 4000px-tall prototype page" about viewport height, a different subject that a
# bare `"4000" in text` sweep would misread as a second home for this bound.
BOUND_WORDING = re.compile(r"4,?000\s*char", re.IGNORECASE)

GOAL_DOC_PATTERN = re.compile(r"docs/impl-guides/[^/]+-goal\.md$")
BC_ID = re.compile(r"BC-(\d+)")


def _fenced_block_after_heading(markdown: str, heading_text: str) -> str:
    """The first fenced block's raw content following the named `##` heading.

    Located through the CommonMark parser `references/finding_guard.py` already
    trusts (`GUARD.PRESET`), never a hardcoded line range: this repository owns no
    rule about what a fence is, and a line range breaks the moment prose above the
    heading changes.
    """
    tokens = MarkdownIt(GUARD.PRESET).parse(markdown)
    after_heading = False
    for index, token in enumerate(tokens):
        if (
            token.type == "heading_open"
            and token.tag == "h2"
            and tokens[index + 1].content == heading_text
        ):
            after_heading = True
            continue
        if not after_heading:
            continue
        if token.type == "heading_open" and token.tag == "h2":
            break
        if token.type == "fence":
            return token.content
    raise AssertionError(f"no fenced block follows the {heading_text!r} heading")


def _tracked_goal_docs() -> list[str] | None:
    """Tracked `docs/impl-guides/*-goal.md` paths, or None with no Git work tree.

    The subject set a worst-case substitution is derived from — never a list of
    filenames someone remembers to update. A goal-doc committed next month with a
    longer path or a wider `BC-n` becomes the new worst case the moment it exists,
    with no edit owed here (this repository's most-recorded guard defect is exactly
    the opposite: a sweep that only ever names the files that happen to be short
    today).
    """
    records = tracked_markdown_records()
    if records is None:
        return None
    return [record for record in records if GOAL_DOC_PATTERN.fullmatch(record)]


def _worst_case_substitutions(goal_docs: list[str]) -> dict[str, str]:
    longest_path = max(goal_docs, key=len)

    max_bc = 0
    for record in goal_docs:
        text = (ROOT / record).read_text(encoding="utf-8")
        for match in BC_ID.finditer(text):
            max_bc = max(max_bc, int(match.group(1)))
    if not max_bc:
        raise AssertionError(
            "no BC-n business-acceptance-criterion id in any tracked goal-doc"
        )

    return {
        "{GOAL-DOC PATH}": longest_path,
        "{BC-1..BC-n}": f"BC-1..BC-{max_bc}",
    }


class GoalConditionLengthContractTests(unittest.TestCase):
    """IMPL-7 — the published condition-string template, measured against its ceiling."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.goal_loop_text = GOAL_LOOP_REFERENCE.read_text(encoding="utf-8")
        cls.template = _fenced_block_after_heading(
            cls.goal_loop_text, "Condition-string template"
        )

    def test_the_filled_condition_template_stays_under_the_bound(self) -> None:
        goal_docs = _tracked_goal_docs()
        if not goal_docs:
            self.skipTest("no tracked goal-doc to derive worst-case substitutions from")
        substitutions = _worst_case_substitutions(goal_docs)
        filled = self.template
        for placeholder, value in substitutions.items():
            filled = filled.replace(placeholder, value)
        leftover = re.findall(r"\{[^}]*\}", filled)
        self.assertEqual(
            leftover,
            [],
            f"the template gained a placeholder this test does not fill: {leftover}",
        )
        self.assertLess(
            len(filled),
            GOAL_CONDITION_CHAR_BOUND,
            f"the filled condition string is {len(filled)} chars against a "
            f"{GOAL_CONDITION_CHAR_BOUND}-char bound, substituting {substitutions!r}. "
            "A template this close to (or over) the ceiling is the finding landing, "
            "not a reason to loosen the substitution — record the measured figure.",
        )

    def test_a_bloated_filled_template_is_caught(self) -> None:
        """Control case, entirely in memory: proves the assertion above can fail, so
        it is not this repository's recorded guard-defect shape 2 (a sweep that only
        ever sees already-clean subjects). `references/goal-loop.md` on disk is never
        touched — this pads a copy of the fence content held in a local variable."""
        bloated = self.template + ("padding " * 600)
        for placeholder, value in {
            "{GOAL-DOC PATH}": "x" * 200,
            "{BC-1..BC-n}": "BC-1..BC-99",
            "{N}": "5",
            "{K}": "2",
        }.items():
            bloated = bloated.replace(placeholder, value)
        self.assertGreater(len(bloated), GOAL_CONDITION_CHAR_BOUND)

    def test_the_char_bound_has_exactly_one_home(self) -> None:
        # OP-01: `grep -rn "4000" tests/` returned zero matches, and
        # `review-cycle/SKILL.md` states the number nowhere despite citing the
        # reference seven times — correct, because a second literal is a second thing
        # to drift. This is the sweep that would catch a second one appearing anywhere
        # in the active instructions; same shape, same exclusions (`tests/`, `docs/`,
        # `CHANGELOG.md`) as the uplift, effort and probe-concurrency one-home sweeps
        # in tests/test_runtime_execution_contract.py.
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate tracked instructions")
        paths = active_instruction_markdown(records)
        self.assertGreater(len(paths), 20, "the sweep found suspiciously few files")
        homes = sorted(
            path.relative_to(ROOT).as_posix()
            for path in paths
            if BOUND_WORDING.search(path.read_text(encoding="utf-8"))
        )
        self.assertEqual(homes, ["references/goal-loop.md"])

    def test_goal_loop_reference_states_the_bound_the_constant_carries(self) -> None:
        # Provenance, both ways: this constant is not invented, and a harness change
        # that updates the reference but not this file (or the reverse) fails loudly
        # here instead of drifting apart silently.
        self.assertEqual(
            len(BOUND_WORDING.findall(self.goal_loop_text)),
            2,
            "references/goal-loop.md is expected to state the bound twice (:11, :88); "
            "a different count means either the harness's own limit changed and this "
            f"file's {GOAL_CONDITION_CHAR_BOUND} constant is now stale, or the "
            "reference dropped one of its two statements",
        )

    def test_review_cycle_states_the_reason_without_the_number(self) -> None:
        text = REVIEW_CYCLE_SKILL.read_text(encoding="utf-8")
        self.assertNotRegex(
            text,
            BOUND_WORDING,
            "review-cycle/SKILL.md restates the literal bound; citing "
            "references/goal-loop.md is the correct inheritance and a second literal "
            "is a second thing to drift "
            "(docs/audits/operator-findings-20260806-1540.md#OP-01)",
        )
        collapsed = " ".join(text.split())
        self.assertRegex(
            collapsed,
            re.compile(
                r"(whole pipeline|more content than|carries.{0,40}than).{0,160}"
                r"(ceiling|same bound|bound that reference)",
                re.IGNORECASE,
            ),
            "review-cycle/SKILL.md should say, in its own words, why its condition "
            "string is the sharper case against the same ceiling goal-loop.md "
            "states — a reason, not a number",
        )

    def test_phase_delivery_dispatch_keeps_bootstrap_and_blocked_state_visible(
        self,
    ) -> None:
        collapsed = " ".join(self.goal_loop_text.split())
        self.assertIn(
            "**MUST** read and dispatch to "
            "`references/prototype-delivery-phase-machine.md`",
            collapsed,
        )
        for obligation in (
            "active invocation forms",
            "complete per-phase printout",
            "immutable blocked ledger",
            "never changes the delivery state to success",
        ):
            with self.subTest(obligation=obligation):
                self.assertIn(obligation, collapsed)

    def test_filled_delivery_condition_delegates_every_transition_to_phase_machine(
        self,
    ) -> None:
        goal_docs = _tracked_goal_docs()
        if not goal_docs:
            self.skipTest("no tracked goal-doc to derive substitutions from")
        filled = self.template
        for placeholder, value in _worst_case_substitutions(goal_docs).items():
            filled = filled.replace(placeholder, value)
        collapsed = " ".join(filled.split())

        self.assertNotRegex(filled, re.compile(r"ważon|weighted", re.IGNORECASE))
        self.assertIn("references/review-cycle-phase-contract.py", filled)
        for field in (
            "entry_projection",
            "root_sources",
            "work_source",
            "effect_source",
            "outcome_pending",
            "effect_queue",
            "current_effect_source",
            "closure_guide",
            "current_guide",
            "latest_impl_report",
            "verification_chain_head",
            "repair_cards",
            "invocation_interface_cards",
            "target_open_refs",
            "O(n)",
            "left(n)",
            "entered(n)",
            "target_subset",
            "subject/cycle count/cost",
            "delivery_round",
        ):
            with self.subTest(field=field):
                self.assertIn(field, filled)
        self.assertLess(
            filled.index("clean cumulative verify"),
            filled.index("Każdy\noryginalny root"),
        )
        self.assertLess(filled.index("roots\nzmierzone"), filled.index("state=BLOCKED"))
        self.assertIn("BLOCKED nigdy nie\njest sukcesem", filled)
        self.assertIn("pierwsza próba = /start-impl <guide>", collapsed)
        self.assertIn(
            "/start-impl <guide> <repair-IDs> <exact-verify-report>", collapsed
        )
        self.assertIn("/impl-verify <guide> <exact-impl-report>", collapsed)
        # The gate opened on 2026-08-08, so the condition string names each path as
        # an argument. A returning prelude would put the closed branch back into an
        # operator-facing string nobody can correct mid-loop.
        for retired in (
            "Verification feedback:",
            "Implementation report under test:",
        ):
            with self.subTest(retired=retired):
                self.assertNotIn(retired, collapsed)
