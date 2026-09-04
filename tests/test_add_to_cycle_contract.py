"""Admission contract for the `add-to-cycle` skill.

`IMPL-4` of `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md` lands
the thirty-first skill. Its whole reason to exist is that new scope reaches a
running cycle only by writing files into the working tree, and
`tools/lifecycle_gate_dispatch.py` refuses its **whole plan** on any untracked
path anywhere — so the moment a card file appears decides whether an unrelated
stage survives. A skill that answered "is it safe to add this?" by looking at the
tree and forming an opinion would be the same coin flip wearing a procedure's
name. The contract is therefore that **each outcome is selected by a written
condition**, and that is what this module reads.

Every check is a pure function over text and is exercised **twice**: once against
the shipped file, and once against a copy mutated to remove exactly one thing,
which must produce a defect naming it. The published gate measures whether a line
executed, never whether anything would notice if it stopped working, so the
mutation half is the assertion that has teeth and the live half alone would not
be a gate.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_PATH = ROOT / "add-to-cycle" / "SKILL.md"

# The three outcomes are the contract, not a sample of it: the card's own words
# are "Exactly three outcomes, each selected by a stated condition", and "a fourth
# outcome ... is a defect". So both directions are read — a missing one and an
# extra one are each named.
OUTCOMES = ("refuse", "queue", "admit")

# What `references/review-lifecycle.md` forbids a skill to add. Read as a
# vocabulary rather than as one sentence, because the failure it guards against is
# a second state store arriving under whichever of these words its author reached
# for.
STATE_STORE_VOCABULARY = ("registry", "event log", "sidecar", "generated manifest")

NEVER_SECTION = "What this skill never does"
# Queue and refusal both have to point at the state that already exists rather
# than at one this skill invents; that reference is where it is defined.
DURABLE_STATE_REFERENCE = "references/continuous-mode.md"
# The phase vocabulary a condition may name. The file is Python, not Markdown, so
# a skill citing it is citing a contract with an enumerated type behind it.
PHASE_CONTRACT_REFERENCE = "references/review-cycle-phase-contract.py"

OUTCOME_TABLE_HEADER = re.compile(r"^\|\s*Outcome\s*\|", re.MULTILINE)
TABLE_ROW = re.compile(r"^\|(?P<cells>.*)\|\s*$")
BOLD_NAME = re.compile(r"^\*\*(?P<name>[a-z-]+)\*\*$")
CONDITION_LINE = re.compile(r"^\*\*Condition:\*\*\s*(?P<condition>.+)$", re.MULTILINE)
SECTION_HEADING = re.compile(r"^(?P<hashes>#{2,3})\s+(?P<title>.*)$", re.MULTILINE)


def read_skill() -> str:
    return SKILL_PATH.read_text(encoding="utf-8")


def section_body(text: str, title_prefix: str) -> str:
    """The body under the first heading whose title starts with `title_prefix`.

    Matched on a prefix because every outcome section carries an em-dash gloss
    after its own name (`### refuse — a staged-role gate is mid-flight`), and
    pinning the gloss would make this reader fail on a reworded subtitle rather
    than on a dropped condition — the opposite of what it is for.
    """

    headings = list(SECTION_HEADING.finditer(text))
    for index, heading in enumerate(headings):
        if not heading.group("title").startswith(title_prefix):
            continue
        level = len(heading.group("hashes"))
        end = len(text)
        for later in headings[index + 1 :]:
            if len(later.group("hashes")) <= level:
                end = later.start()
                break
        return text[heading.end() : end]
    return ""


def outcome_table_conditions(text: str) -> dict[str, str]:
    """Each outcome named in the outcome table, mapped to its condition cell.

    The table is read by its `| Outcome |` header rather than by position, and an
    outcome name is read from a **bolded** first cell, so a row of prose in the
    same table cannot be mistaken for an outcome.
    """

    header = OUTCOME_TABLE_HEADER.search(text)
    if header is None:
        return {}
    conditions: dict[str, str] = {}
    for line in text[header.start() :].splitlines()[1:]:
        row = TABLE_ROW.match(line)
        if row is None:
            break
        cells = [cell.strip() for cell in row.group("cells").split("|")]
        if len(cells) < 2:
            continue
        name = BOLD_NAME.match(cells[0])
        if name is not None:
            conditions[name.group("name")] = cells[1]
    return conditions


def outcome_section_conditions(text: str) -> dict[str, str]:
    """Each outcome's own section, mapped to the `**Condition:**` it states."""

    conditions: dict[str, str] = {}
    for outcome in OUTCOMES:
        body = section_body(text, outcome)
        if not body:
            continue
        stated = CONDITION_LINE.search(body)
        conditions[outcome] = stated.group("condition").strip() if stated else ""
    return conditions


def admission_rule_defects(text: str) -> list[str]:
    """Every way the written admission rule stops selecting outcomes by condition.

    Each defect names the outcome or the term it is about, so a removed condition
    reddens under the name of the thing that lost it rather than under a count.
    """

    defects: list[str] = []
    table = outcome_table_conditions(text)
    sections = outcome_section_conditions(text)
    if not table:
        defects.append("the skill states no outcome table at all")
    for outcome in OUTCOMES:
        if outcome not in table:
            defects.append(f"{outcome}: the outcome table names no row for it")
        elif not table[outcome]:
            defects.append(f"{outcome}: its outcome-table row states no condition")
        if outcome not in sections:
            defects.append(f"{outcome}: the skill carries no section of its own")
        elif not sections[outcome]:
            defects.append(f"{outcome}: its section states no `**Condition:**` line")
    defects.extend(
        f"{extra}: a fourth outcome; the rule admits exactly {', '.join(OUTCOMES)}"
        for extra in sorted(set(table) - set(OUTCOMES))
    )
    return defects


def state_store_defects(text: str) -> list[str]:
    """Every forbidden state-store word the skill fails to disclaim by name.

    Presence inside the negative section is what counts: that heading carries the
    negation for everything under it, so naming a word there is a declaration that
    the skill adds none of it. A word the skill never mentions is the real risk —
    an unstated boundary is one a later edit crosses without noticing.
    """

    never = section_body(text, NEVER_SECTION).casefold()
    if not never:
        return [f"the skill carries no `## {NEVER_SECTION}` section"]
    return [
        f"{term}: not disclaimed in `## {NEVER_SECTION}`"
        for term in STATE_STORE_VOCABULARY
        if term not in never
    ]


def durable_state_defects(text: str) -> list[str]:
    """Queue and refusal must both resolve to the state that already exists."""

    return [
        f"{outcome}: its section never names {DURABLE_STATE_REFERENCE}, the durable "
        "state it must queue into rather than invent"
        for outcome in ("queue", "refuse")
        if DURABLE_STATE_REFERENCE not in section_body(text, outcome)
    ]


class AdmissionRuleTests(unittest.TestCase):
    """The live file states three outcomes and a condition selecting each."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = read_skill()

    def test_the_shipped_skill_states_a_condition_for_every_outcome(self) -> None:
        self.assertEqual(admission_rule_defects(self.text), [])

    def test_the_three_outcomes_are_exactly_the_ones_named(self) -> None:
        self.assertEqual(sorted(outcome_table_conditions(self.text)), sorted(OUTCOMES))

    def test_each_condition_is_readable_rather_than_a_judgement(self) -> None:
        """A condition has to be something two readers resolve the same way.

        `refuse` is selected by the index, `queue` and `admit` by the phase, so
        each condition names the reading it is taken from: the staged-index
        command, or the phase contract that enumerates the vocabulary.
        """
        sections = outcome_section_conditions(self.text)
        self.assertIn("git diff --cached --name-only", sections["refuse"])
        for outcome in ("queue", "admit"):
            with self.subTest(outcome=outcome):
                self.assertIn("index is empty", sections[outcome])
        self.assertIn(PHASE_CONTRACT_REFERENCE, self.text)

    def test_the_skill_disclaims_every_second_state_store_word(self) -> None:
        self.assertEqual(state_store_defects(self.text), [])

    def test_queue_and_refusal_point_at_the_state_that_already_exists(self) -> None:
        self.assertEqual(durable_state_defects(self.text), [])


class MutationTests(unittest.TestCase):
    """Each reader is shown a copy with one thing removed and must name it."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = read_skill()

    def test_a_dropped_table_condition_reddens_under_its_outcome(self) -> None:
        for outcome in OUTCOMES:
            with self.subTest(outcome=outcome):
                condition = outcome_table_conditions(self.text)[outcome]
                mutated = self.text.replace(f"| {condition} |", "|  |", 1)
                self.assertNotEqual(mutated, self.text)
                self.assertIn(
                    f"{outcome}: its outcome-table row states no condition",
                    admission_rule_defects(mutated),
                )

    def test_a_dropped_section_condition_reddens_under_its_outcome(self) -> None:
        for outcome in OUTCOMES:
            with self.subTest(outcome=outcome):
                body = section_body(self.text, outcome)
                stated = CONDITION_LINE.search(body)
                assert stated is not None
                mutated = self.text.replace(stated.group(0), "", 1)
                self.assertNotEqual(mutated, self.text)
                self.assertIn(
                    f"{outcome}: its section states no `**Condition:**` line",
                    admission_rule_defects(mutated),
                )

    def test_a_fourth_outcome_is_a_defect_named_by_its_own_name(self) -> None:
        header = OUTCOME_TABLE_HEADER.search(self.text)
        assert header is not None
        line_end = self.text.index("\n", header.start())
        separator_end = self.text.index("\n", line_end + 1)
        smuggled = (
            "| **probably-fine** | the tree looks clean enough | it is written |\n"
        )
        mutated = (
            self.text[: separator_end + 1] + smuggled + self.text[separator_end + 1 :]
        )
        self.assertIn(
            "probably-fine: a fourth outcome; the rule admits exactly "
            f"{', '.join(OUTCOMES)}",
            admission_rule_defects(mutated),
        )

    def test_a_dropped_state_store_word_reddens_under_that_word(self) -> None:
        never = section_body(self.text, NEVER_SECTION)
        for term in STATE_STORE_VOCABULARY:
            with self.subTest(term=term):
                mutated = self.text.replace(never, never.replace(term, "", 1), 1)
                self.assertNotEqual(mutated, self.text)
                self.assertIn(
                    f"{term}: not disclaimed in `## {NEVER_SECTION}`",
                    state_store_defects(mutated),
                )

    def test_an_invented_queue_store_reddens(self) -> None:
        queue = section_body(self.text, "queue")
        mutated = self.text.replace(
            queue, queue.replace(DURABLE_STATE_REFERENCE, "docs/add-to-cycle-queue.md")
        )
        self.assertNotEqual(mutated, self.text)
        self.assertEqual(
            durable_state_defects(mutated),
            [
                "queue: its section never names references/continuous-mode.md, the "
                "durable state it must queue into rather than invent"
            ],
        )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
