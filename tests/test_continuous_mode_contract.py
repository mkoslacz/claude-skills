"""Contract for continuous mode — `references/continuous-mode.md` and its pointer.

`IMPL-3` of `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md`. The source
finding's own reading is a substring count over `review-cycle/SKILL.md`'s vocabulary, and
the card says so in as many words: three words in a heading satisfy it while no contract
exists. This module is the independent evidence that reading cannot be.

Every check is a pure function over text, exercised twice: once against the live artifact
and once against a mutated copy that must fail, and the mutation half names the clause it
removed. A guard that only iterates a constant stays green when the constant is emptied,
so each requirement's presence is asserted through a set equality against a key set the
module states once: `ASKED_FOR_REQUIREMENT_IDS`, the fourteen items of the
specification's `## Asked for` list (`docs/specs/continuous-mode-and-tier-honouring-20260904-0811.md`,
copied here so no test reads that committed document).
"""

from __future__ import annotations

import hashlib
import re
import tempfile
import unittest
from types import SimpleNamespace
from pathlib import Path
from unittest.mock import patch
from markdown_it import MarkdownIt
from tests.gate_scope import (
    PROSE_CONTRACT_SUBJECT,
    WHOLE_TREE_SCOPE,
    assertion_subject,
    gate_scope,
)
from tools.refusal_route import next_step

ROOT = Path(__file__).resolve().parents[1]
REFERENCE_PATH = ROOT / "references" / "continuous-mode.md"
SKILL_PATH = ROOT / "review-cycle" / "SKILL.md"
PROGRESS_STATUS_PATH = ROOT / "progress-status" / "SKILL.md"

REQUIREMENT_HEADING = re.compile(r"^### R(\d{1,2}) — (.+)$")
SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")
# The three lifecycle stages the end state closes through, as the code spans the
# reference writes them, in the order it has to state.
STAGE_CHAIN = ("`impl`", "`impl-verify`", "`outcome-review`")
BOLD_SPAN = re.compile(r"\*\*(.+?)\*\*", re.DOTALL)

# `PIPE` builds the table delimiter without a literal bar in this module's own source,
# matching `docs/audits/pragmatic-review-report-v2.md#CR-05`'s own reading.
PIPE = chr(124)


def parse_pipe_table(text: str) -> tuple[list[str], list[list[str]]]:
    """Split a Markdown pipe table into its header and data-row cells.

    Mirrors `docs/audits/pragmatic-review-report-v2.md#CR-05`'s own reading exactly: only
    lines starting with `"| "` count, which is what excludes the `|---|` alignment row
    without a second pass.
    """
    lines = [line for line in text.splitlines() if line.startswith(PIPE + " ")]
    rows = [
        [cell.strip() for cell in line.strip().strip(PIPE).split(" " + PIPE + " ")]
        for line in lines
    ]
    header, body = rows[0], rows[1:]
    return header, body


# The specification's `## Asked for` items R1..R14, stated here rather than read from
# the committed specification (operator decision D1-A: tests do not read lifecycle
# documents). `REQUIREMENT_NEEDLES` must carry exactly these keys.
ASKED_FOR_REQUIREMENT_IDS: tuple[str, ...] = tuple(
    f"R{number}" for number in range(1, 15)
)

# Per requirement, wording that has to survive for the clause to still say what it was
# asked to say. Never the whole sentence — the prose stays free to change — and never a
# single word that any neighbouring clause would also carry.
REQUIREMENT_NEEDLES: dict[str, tuple[str, ...]] = {
    "R1": ("tools/tier_honouring.py", "launch value", "stops the wave"),
    "R2": ("written down here and checkable", "not part of the contract"),
    "R3": (
        "impl-verify",
        "outcome-review",
        "illegal",
        "opens its next delivery round",
        "the next row carries `none`",
    ),
    "R4": ("adds no fifth", "redefines none of them"),
    "R5": ("never blocks on an unanswered question", "continues"),
    "R6": ("exact card ref", "re-test command", "never a silent omission"),
    "R7": ("Everything else is finished", "unanswered operator question"),
    "R8": ("at each round boundary", "never assumed still blocking"),
    "R9": ("guide-me", "walkthrough", "one row per option"),
    "R10": (
        "impl-verify",
        "outcome-review",
        "have only been implemented",
        'not "until nothing is open."',
    ),
    "R11": ("does not block on the reply", "next round boundary"),
    "R12": ("resumes", "round bound", "stall window"),
    "R13": (
        "add-to-cycle",
        "tools/lifecycle_gate_dispatch.py",
        "no second state store",
    ),
    "R14": ("P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"),
}

# The three durable records the card requires at minimum, by the name each row uses.
# Asserted with `assertIn`, never against a count: the failure-register guide
# (`docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md`)
# adds a fourth row to this same table, and a count here would refuse it.
REQUIRED_RECORDS = ("iteration ledger", "decision register", "stage table")

# `operator-findings-20260904-1408-failure-register#OP-01` / `IMPL-1`: the fourth record
# the table above says is open to. Checked separately from `REQUIRED_RECORDS` because that
# tuple is deliberately the three the dependency card fixed; this one is the row this card
# owns, with the exact four fields step 2 of the card requires the row to name.
FAILURE_REGISTER_ENTRY_FIELDS = (
    "the guard by name",
    "the property it was meant to hold",
    "the reading that showed it silent",
    "the artifact or commit it was observed against",
)

# The rules every record in that table inherits, stated once for all of them rather than
# once per record — which is what lets a fourth record be one new row.
SHARED_RECORD_RULES = (
    "Append-only",
    "Written as the loop runs",
    "Complete or not written",
    "Empty is a normal outcome",
    "data only",
)

DURABLE_STATE_HEADING = "## Durable run state"
GATES_HEADING = "## Operator gates in continuous mode"
REQUIREMENTS_HEADING = "## The requirements"

# The six gates `review-cycle/SKILL.md` `## Operator gates` enumerates, in the words the
# composition table uses for them.
OPERATOR_GATES = (
    "proposed decision row",
    "version bump",
    "scope change",
    "decision-needed card",
    "non-converging subject",
    "paperwork spinning",
)
GATE_DISPOSITIONS = frozenset({"defers", "stops"})

# `### delivery`'s bytes at this card's base commit `94310f2`, re-derivable with:
#   python3 -c "import hashlib,pathlib;l=pathlib.Path('review-cycle/SKILL.md')\
#   .read_text(encoding='utf-8').splitlines();s=next(i for i,x in enumerate(l) \
#   if x.startswith('### ') and '\\`delivery\\`' in x);e=next(i for i in \
#   range(s+1,len(l)) if l[i].startswith('##'));\
#   print(hashlib.sha256('\\n'.join(l[s:e]).encode()).hexdigest())"
# The section is pinned rather than merely read because `mandated_delivery_chain()` in
# `tests/test_skill_behaviour.py` derives a recorded figure from its arrow sentences: a
# new arrow sentence naming another skill changes that figure silently. A later round
# that legitimately edits the section re-records this digest with its own commit, the way
# every other recorded measurement in this repository is re-recorded.
DELIVERY_SECTION_DIGESTS = {
    "94310f2": "3bc2d70b998ec741a02a28b55be29e7fa020dedba13abd0ed696aeee6e726818",
    # The asystent-2 repair aligns prose with the existing dirty-card-first oracle;
    # the delivery arrow chain and every unrelated clause remain unchanged.
    "ceac0e4": "9b24238e700ae1b6b87b9d7e19c94f6edde18399f8a60a35d7f349ae08e27c42",
    # IMPL-17 adds one sentence: a `Reach: pipeline` IV opens no repair attempt.
    "8806d94": "48bdaae4af23fef19f05ead4d6f04b49b4aa355721f4b7548fa75bb059768cc8",
    # The launch's admission checks the same entry before the existing delivery chain.
    "8d962501": "bcc28075b34ca9ab3988b356fbade481484d6a1f76f92f3c8ebc2ff43a86baec",
}


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def collapse(text: str) -> str:
    return " ".join(text.split())


def section_body(text: str, heading: str) -> str:
    """The body under `heading`, ending at the next `## ` heading."""
    lines = text.splitlines()
    starts = [index for index, line in enumerate(lines) if line == heading]
    if len(starts) != 1:
        return ""
    start = starts[0]
    end = next(
        (
            index
            for index in range(start + 1, len(lines))
            if lines[index].startswith("## ")
        ),
        len(lines),
    )
    return "\n".join(lines[start + 1 : end])


def requirement_sections(text: str) -> dict[str, str]:
    """Every `### R{n} — …` clause body under `## The requirements`."""
    lines = section_body(text, REQUIREMENTS_HEADING).splitlines()
    sections: dict[str, str] = {}
    current: str | None = None
    body: list[str] = []
    for line in lines:
        match = REQUIREMENT_HEADING.match(line)
        if match is None:
            if current is not None:
                body.append(line)
            continue
        if current is not None:
            sections[current] = "\n".join(body)
        current = f"R{int(match.group(1))}"
        body = []
    if current is not None:
        sections[current] = "\n".join(body)
    return sections


def requirement_defects(text: str, expected: list[str]) -> list[str]:
    """One defect per requirement that is missing, empty, or hollowed out.

    Every defect starts with its own requirement ID, so removing one clause names that
    clause instead of moving a count.
    """
    sections = requirement_sections(text)
    defects: list[str] = []
    for requirement in expected:
        body = sections.get(requirement)
        if body is None:
            defects.append(f"{requirement}: no `### {requirement} — …` clause")
            continue
        collapsed = collapse(body)
        if not collapsed:
            defects.append(f"{requirement}: the clause is empty")
            continue
        if not BOLD_SPAN.search(body):
            defects.append(
                f"{requirement}: the clause states no bold normative sentence"
            )
        defects.extend(
            f"{requirement}: the clause no longer says {needle!r}"
            for needle in REQUIREMENT_NEEDLES[requirement]
            if needle not in collapsed
        )
    defects.extend(
        f"{extra}: a clause the specification does not number"
        for extra in sorted(set(sections) - set(expected))
    )
    return defects


def durable_state_defects(text: str) -> list[str]:
    """The three required records, the fields each fixes, and the open-table rules."""
    body = section_body(text, DURABLE_STATE_HEADING)
    if not body:
        return [f"{DURABLE_STATE_HEADING} is missing or not unique"]
    rows = [line for line in body.splitlines() if line.startswith("|")]
    if len(rows) < 3:
        return ["the durable-state table states no records at all"]
    header = [cell.strip() for cell in rows[0].strip("|").split("|")]
    defects: list[str] = []
    if "Read back by the loop" not in header:
        defects.append(
            "the durable-state table has no `Read back by the loop` column, so a record "
            "that is data only cannot say so in its own row"
        )
    entries = {
        cell.strip().lower(): [inner.strip() for inner in line.strip("|").split("|")]
        for line in rows[2:]
        for cell in [line.strip("|").split("|")[0]]
    }
    for record in REQUIRED_RECORDS:
        row = entries.get(record)
        if row is None:
            defects.append(f"the durable run state names no {record}")
            continue
        if len(row) != len(header) or any(not cell for cell in row):
            defects.append(f"{record}: the row leaves one of its own cells empty")
    collapsed = collapse(body)
    if "at minimum" not in collapsed:
        defects.append(
            "the record list is not stated as a minimum, so a fourth record would "
            "contradict it rather than extend it"
        )
    if "takes one row and inherits every rule below unchanged" not in collapsed:
        defects.append(
            "the table is not stated to be open, so a later record has no stated way in"
        )
    rules = [line for line in body.splitlines() if re.match(r"^\d+\. \*\*", line)]
    if len(rules) < 5:
        defects.append(
            f"the records share {len(rules)} stated rule(s); the mode states five"
        )
    defects.extend(
        f"the shared record rules no longer state {claim!r}"
        for claim in SHARED_RECORD_RULES
        if claim not in collapsed
    )
    return defects


def failure_register_defects(text: str) -> list[str]:
    """The fourth record `IMPL-1` adds: its own row, with all four fields step 2 of the
    card fixes, present by name in the row's own `What the entry fixes` cell."""
    body = section_body(text, DURABLE_STATE_HEADING)
    if not body:
        return [f"{DURABLE_STATE_HEADING} is missing or not unique"]
    rows = [
        line for line in body.splitlines() if line.startswith("| failure register |")
    ]
    if not rows:
        return ["the durable run state names no failure register"]
    cells = [cell.strip() for cell in rows[0].strip("|").split("|")]
    if len(cells) != 5 or any(not cell for cell in cells):
        return ["failure register: the row leaves one of its own cells empty"]
    fixes_cell = cells[3]
    defects = [
        f"failure register: the entry-fixes cell no longer names {field!r}"
        for field in FAILURE_REGISTER_ENTRY_FIELDS
        if field not in fixes_cell
    ]
    read_back_cell = cells[4].strip().lower()
    if not read_back_cell.startswith("no"):
        defects.append(
            "failure register: `Read back by the loop` no longer says `no`, so "
            "rule 5's `data only` inheritance no longer applies to this row"
        )
    return defects


def gate_composition_defects(text: str) -> list[str]:
    """Every one of the six gates carries a disposition and a stated reason."""
    body = section_body(text, GATES_HEADING)
    if not body:
        return [f"{GATES_HEADING} is missing or not unique"]
    rows = [
        [cell.strip() for cell in line.strip("|").split("|")]
        for line in body.splitlines()
        if line.startswith("|") and not line.startswith("|---")
    ]
    if not rows:
        return ["the gate composition states no table"]
    data = rows[1:]
    defects: list[str] = []
    seen: dict[str, list[str]] = {}
    for row in data:
        if len(row) != 4:
            defects.append(f"a gate row carries {len(row)} cells, not four: {row[:1]}")
            continue
        seen[row[0]] = row
    for gate in OPERATOR_GATES:
        row = seen.get(gate)
        if row is None:
            defects.append(f"{gate}: the composition names no such gate")
            continue
        disposition = row[1].strip("* ")
        if disposition not in GATE_DISPOSITIONS:
            defects.append(
                f"{gate}: {disposition!r} is neither a deferral nor a stop; the "
                "composition must decide it"
            )
        if not row[3]:
            defects.append(f"{gate}: the decision carries no reason")
        if disposition == "defers" and not row[2]:
            defects.append(f"{gate}: defers without naming the default it holds")
    defects.extend(
        f"{extra}: a gate the skill does not enumerate"
        for extra in sorted(set(seen) - set(OPERATOR_GATES))
    )
    collapsed = collapse(body)
    if (
        "conservative default the run can hold without touching the tree"
        not in collapsed
    ):
        defects.append("the composition states no rule for which gates may defer")
    if "still fires when an operator gate fires" not in collapsed:
        defects.append(
            "the composition does not say the `gate` terminator itself is unchanged"
        )
    return defects


def ordered_stage_chain(sentence: str) -> bool:
    """Does one sentence walk `impl` -> `impl-verify` -> `outcome-review` in order?

    The stage names are matched as code spans, because `impl-verify` contains `impl`
    and a bare substring walk would accept a sentence naming only the middle stage.
    """
    position = 0
    for token in STAGE_CHAIN:
        found = sentence.find(token, position)
        if found < 0:
            return False
        position = found + len(token)
    return True


def end_state_defects(text: str) -> list[str]:
    body = requirement_sections(text).get("R10", "")
    collapsed = collapse(body)
    defects: list[str] = []
    defects.extend(
        f"the end state does not name the {stage} stage"
        for stage in ("impl-verify", "outcome-review")
        if stage not in collapsed
    )
    if not re.search(r"`impl`", collapsed):
        defects.append("the end state does not name the `impl` stage")
    # Presence anywhere in R10 is not the requirement: the *definition* of the end
    # state has to close through all three stages. Measured — dropping
    # `outcome-review` from the defining clause alone left every presence check
    # green, because the following paragraph still named the stage in passing.
    if not any(ordered_stage_chain(part) for part in SENTENCE_SPLIT.split(collapsed)):
        defects.append(
            "no single clause of the end state closes through `impl`, `impl-verify` "
            "and `outcome-review` in that order"
        )
    if "with the implementation finished" not in collapsed:
        defects.append(
            "the end state does not say the floor is met with the implementation finished"
        )
    if 'not "until nothing is open."' not in collapsed:
        defects.append('the end state does not refuse "until nothing is open"')
    return defects


def delivery_section(text: str) -> str:
    lines = text.splitlines()
    start = next(
        index
        for index, line in enumerate(lines)
        if line.startswith("### ") and "`delivery`" in line
    )
    end = next(
        index for index in range(start + 1, len(lines)) if lines[index].startswith("##")
    )
    return "\n".join(lines[start:end])


class ContinuousModeRequirementTests(unittest.TestCase):
    """All fourteen requirements, each separately citable and each named when dropped."""

    def setUp(self) -> None:
        self.text = read(REFERENCE_PATH)
        self.expected = list(ASKED_FOR_REQUIREMENT_IDS)
        self.assertEqual(set(REQUIREMENT_NEEDLES), set(self.expected))

    def test_every_requirement_is_present_as_its_own_clause(self) -> None:
        self.assertEqual(requirement_defects(self.text, self.expected), [])

    def test_removing_any_one_requirement_names_that_requirement(self) -> None:
        sections = requirement_sections(self.text)
        for requirement in self.expected:
            with self.subTest(requirement=requirement):
                heading = next(
                    line
                    for line in self.text.splitlines()
                    if REQUIREMENT_HEADING.match(line)
                    and f"R{int(REQUIREMENT_HEADING.match(line).group(1))}"  # type: ignore[union-attr]
                    == requirement
                )
                removed = self.text.replace(
                    f"{heading}\n{sections[requirement]}", "", 1
                )
                self.assertNotEqual(removed, self.text)
                defects = requirement_defects(removed, self.expected)
                named = {defect.split(":", 1)[0] for defect in defects}
                self.assertEqual(named, {requirement}, defects)

    def test_hollowing_a_clause_out_names_it_rather_than_counting(self) -> None:
        """A clause kept as a heading with its normative wording gone is the shape the
        source finding's substring reading cannot see, so it is the one asserted here."""
        sections = requirement_sections(self.text)
        for requirement, needles in REQUIREMENT_NEEDLES.items():
            for needle in needles:
                with self.subTest(requirement=requirement, needle=needle):
                    # Mutate inside the clause's own body: the same wording occurs in
                    # neighbouring clauses and in the durable-state table, and a
                    # whole-file replace would silently edit one of those instead.
                    # Every occurrence goes, because a clause that still says it once
                    # still says it.
                    section = sections[requirement]
                    # Whitespace-flexible, because the reference is hard-wrapped and
                    # `requirement_defects` reads a collapsed body: a needle the wrap
                    # splits across two lines is present to the reader and absent to a
                    # literal `str.replace`, which would leave the artifact unmutated
                    # and the assertion below proving nothing.
                    wrapped = re.compile(
                        r"\s+".join(re.escape(part) for part in needle.split())
                    )
                    mutated = self.text.replace(section, wrapped.sub("…", section), 1)
                    self.assertNotEqual(mutated, self.text)
                    defects = requirement_defects(mutated, self.expected)
                    self.assertIn(
                        f"{requirement}: the clause no longer says {needle!r}",
                        defects,
                    )

    def test_the_eight_accepted_proposals_are_each_stated(self) -> None:
        body = requirement_sections(self.text)["R14"]
        openers = re.findall(r"^- \*\*P(\d) — ", body, re.MULTILINE)
        self.assertEqual(openers, [str(number) for number in range(1, 9)])

    def test_no_fifth_terminator_is_introduced(self) -> None:
        collapsed = collapse(read(REFERENCE_PATH))
        self.assertIn("adds no fifth", collapsed)
        self.assertIn("redefines none of them", collapsed)
        for terminator in ("floor met", "stall", "round bound", "operator gate"):
            with self.subTest(terminator=terminator):
                self.assertIn(terminator, collapsed)


class DurableRunStateTests(unittest.TestCase):
    """The state that survives a context reset, shaped so a fourth record drops in."""

    def setUp(self) -> None:
        self.text = read(REFERENCE_PATH)

    def test_the_durable_state_carries_the_three_required_records(self) -> None:
        self.assertEqual(durable_state_defects(self.text), [])

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_completion_requires_every_named_record(self) -> None:
        body = section_body(self.text, DURABLE_STATE_HEADING)
        self.assertIn(
            "a continuous run refuses to report completion while any named record is absent.",
            body,
        )

    def test_removing_a_record_names_it(self) -> None:
        body = section_body(self.text, DURABLE_STATE_HEADING)
        for record in REQUIRED_RECORDS:
            with self.subTest(record=record):
                row = next(
                    line
                    for line in body.splitlines()
                    if line.startswith(f"| {record} |")
                )
                mutated = self.text.replace(f"{row}\n", "", 1)
                self.assertNotEqual(mutated, self.text)
                self.assertIn(
                    f"the durable run state names no {record}",
                    durable_state_defects(mutated),
                )

    def test_dropping_the_read_back_column_reddens(self) -> None:
        mutated = self.text.replace("Read back by the loop", "Notes", 1)
        defects = durable_state_defects(mutated)
        self.assertTrue(
            any("Read back by the loop" in defect for defect in defects), defects
        )

    def test_closing_the_record_list_reddens(self) -> None:
        """A fourth record is planned by a separate committed guide; wording that fixes
        the list at three would foreclose it, so both openness claims are asserted."""
        for claim in (
            "at minimum",
            "takes one row and inherits every rule below unchanged",
        ):
            with self.subTest(claim=claim):
                mutated = self.text.replace(claim, "exactly", 1)
                self.assertNotEqual(mutated, self.text)
                self.assertNotEqual(durable_state_defects(mutated), [])

    def test_a_shared_rule_removed_reddens(self) -> None:
        for claim in (
            "Append-only",
            "Written as the loop runs",
            "Complete or not written",
            "Empty is a normal outcome",
            "data only",
        ):
            with self.subTest(claim=claim):
                mutated = self.text.replace(claim, "Something else", 1)
                # Without this the subTest passes for a claim that was already gone:
                # the defect it looks for is present, but this mutation did not cause
                # it. A no-op mutation proves nothing about the guard.
                self.assertNotEqual(mutated, self.text, f"{claim!r} is already absent")
                defects = durable_state_defects(mutated)
                self.assertTrue(
                    any(claim in defect for defect in defects), (claim, defects)
                )


class FailureRegisterRecordTests(unittest.TestCase):
    """`IMPL-1`: the fourth record the durable-state table was left open for — an
    append-only record of guard failures observed reaching the loop, sibling to the
    iteration ledger, with all four entry fields step 2 of the card fixes present by
    name and `Read back by the loop` set to `no` so rule 5's `data only` inheritance
    applies without any new per-record prose.
    """

    def setUp(self) -> None:
        self.text = read(REFERENCE_PATH)

    def test_the_failure_register_row_is_complete(self) -> None:
        self.assertEqual([], failure_register_defects(self.text))

    def test_it_sits_beside_the_iteration_ledger_in_the_same_table(self) -> None:
        body = section_body(self.text, DURABLE_STATE_HEADING)
        rows = [line for line in body.splitlines() if line.startswith("|")]
        names = [row.strip("|").split("|")[0].strip() for row in rows[2:]]
        self.assertIn("iteration ledger", names)
        self.assertIn("failure register", names)
        self.assertLess(
            names.index("iteration ledger"), names.index("failure register")
        )

    def test_removing_the_failure_register_row_names_it(self) -> None:
        body = section_body(self.text, DURABLE_STATE_HEADING)
        row = next(
            line
            for line in body.splitlines()
            if line.startswith("| failure register |")
        )
        mutated = self.text.replace(f"{row}\n", "", 1)
        self.assertNotEqual(mutated, self.text)
        self.assertIn(
            "the durable run state names no failure register",
            failure_register_defects(mutated),
        )

    def test_removing_one_of_the_four_fixed_fields_is_caught_by_name(self) -> None:
        for field in FAILURE_REGISTER_ENTRY_FIELDS:
            with self.subTest(field=field):
                mutated = self.text.replace(field, "something else entirely", 1)
                self.assertNotEqual(mutated, self.text, f"{field!r} is already absent")
                defects = failure_register_defects(mutated)
                self.assertTrue(any(field in defect for defect in defects), defects)

    def test_flipping_read_back_to_yes_is_caught(self) -> None:
        row = next(
            line
            for line in section_body(self.text, DURABLE_STATE_HEADING).splitlines()
            if line.startswith("| failure register |")
        )
        mutated_row = row.replace(
            "no — read only by",
            "yes — read only by",
            1,
        )
        self.assertNotEqual(mutated_row, row)
        mutated = self.text.replace(row, mutated_row, 1)
        self.assertNotEqual(mutated, self.text)
        defects = failure_register_defects(mutated)
        self.assertTrue(
            any(
                "`Read back by the loop` no longer says `no`" in defect
                for defect in defects
            ),
            defects,
        )

    def test_the_row_is_never_counted_toward_the_three_required_records(self) -> None:
        """`failure register` is additive, never a substitute for one of the three the
        dependency card fixed — this guards against a future edit collapsing the two
        checks into one and silently dropping either."""
        self.assertNotIn("failure register", REQUIRED_RECORDS)
        self.assertEqual([], durable_state_defects(self.text))
        self.assertEqual([], failure_register_defects(self.text))


class OperatorGateCompositionTests(unittest.TestCase):
    """The composition problem the card names: six gates, each decided with a reason."""

    def setUp(self) -> None:
        self.text = read(REFERENCE_PATH)

    def test_every_gate_carries_a_decision_and_a_reason(self) -> None:
        self.assertEqual(gate_composition_defects(self.text), [])

    def test_the_gates_the_composition_names_are_the_skills_own_six(self) -> None:
        skill = read(SKILL_PATH)
        start = skill.index("## Operator gates — ")
        end = skill.index("\n## ", start + 1)
        items = [
            line
            for line in skill[start:end].splitlines()
            if re.match(r"^\d+\.\s+\*\*", line)
        ]
        self.assertEqual(len(items), len(OPERATOR_GATES))

    def test_removing_a_gate_row_names_that_gate(self) -> None:
        body = section_body(self.text, GATES_HEADING)
        for gate in OPERATOR_GATES:
            with self.subTest(gate=gate):
                row = next(
                    line for line in body.splitlines() if line.startswith(f"| {gate} |")
                )
                mutated = self.text.replace(f"{row}\n", "", 1)
                self.assertIn(
                    f"{gate}: the composition names no such gate",
                    gate_composition_defects(mutated),
                )

    def test_a_gate_that_loses_its_reason_is_named(self) -> None:
        body = section_body(self.text, GATES_HEADING)
        for gate in OPERATOR_GATES:
            with self.subTest(gate=gate):
                row = next(
                    line for line in body.splitlines() if line.startswith(f"| {gate} |")
                )
                cells = row.strip("|").split("|")
                blanked = "|" + "|".join(cells[:3] + [" "]) + "|"
                mutated = self.text.replace(row, blanked, 1)
                self.assertIn(
                    f"{gate}: the decision carries no reason",
                    gate_composition_defects(mutated),
                )

    def test_exactly_one_gate_stops_and_the_rest_defer(self) -> None:
        body = section_body(self.text, GATES_HEADING)
        rows = [
            [cell.strip() for cell in line.strip("|").split("|")]
            for line in body.splitlines()
            if line.startswith("|") and not line.startswith("|---")
        ][1:]
        dispositions = {row[0]: row[1].strip("* ") for row in rows}
        self.assertEqual(
            sorted(gate for gate, value in dispositions.items() if value == "stops"),
            ["non-converging subject"],
        )
        self.assertEqual(
            sum(1 for value in dispositions.values() if value == "defers"), 5
        )
        by_gate = {row[0]: row for row in rows}
        self.assertEqual(
            by_gate["paperwork spinning"][2],
            "no further guide, card or report is written for this subject; every "
            "other subject in the run proceeds",
        )
        self.assertIn(
            "`floor met` is unreachable", by_gate["non-converging subject"][3]
        )

    def test_an_undecided_gate_is_refused(self) -> None:
        body = section_body(self.text, GATES_HEADING)
        row = next(
            line
            for line in body.splitlines()
            if line.startswith("| proposed decision row |")
        )
        cells = row.strip("|").split("|")
        for undecided in ("it depends", "defers and stops"):
            with self.subTest(undecided=undecided):
                mutated = self.text.replace(
                    row,
                    "|" + "|".join([cells[0], f" {undecided} "] + cells[2:]) + "|",
                    1,
                )
                defects = gate_composition_defects(mutated)
                self.assertTrue(
                    any(
                        "neither a deferral nor a stop" in defect for defect in defects
                    ),
                    defects,
                )


class EndStateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.text = read(REFERENCE_PATH)

    def test_the_end_state_names_all_three_stages_and_refuses_zero(self) -> None:
        self.assertEqual(end_state_defects(self.text), [])

    def test_an_end_state_stating_only_two_stages_fails(self) -> None:
        """The exact shape the card forbids: a floor met with work only implemented."""
        section = requirement_sections(self.text)["R10"]
        mutated = self.text.replace(section, section.replace("outcome-review", ""), 1)
        self.assertNotEqual(mutated, self.text)
        self.assertIn(
            "the end state does not name the outcome-review stage",
            end_state_defects(mutated),
        )

    def test_dropping_outcome_review_from_the_defining_clause_alone_reddens(
        self,
    ) -> None:
        """Presence anywhere in R10 is not the requirement, and was not enough.

        Measured while this card was implemented: rewriting the defining clause to
        "both stages — `impl`, then `impl-verify`." reddened *nothing*, because the
        paragraph under it still said `outcome-review` in passing. That is the exact
        shape the card forbids — an end state met by work only implemented and
        verified — so it is pinned here rather than left to the presence checks.
        """
        section = requirement_sections(self.text)["R10"]
        mutated = self.text.replace(
            section,
            section.replace(
                "all three stages — `impl`, then `impl-verify`, then `outcome-review`.",
                "both stages — `impl`, then `impl-verify`.",
                1,
            ),
            1,
        )
        self.assertNotEqual(mutated, self.text)
        self.assertIn("outcome-review", mutated, "the passing mention must survive")
        self.assertIn(
            "no single clause of the end state closes through `impl`, `impl-verify` "
            "and `outcome-review` in that order",
            end_state_defects(mutated),
        )

    def test_dropping_the_implementation_finished_clause_reddens(self) -> None:
        section = requirement_sections(self.text)["R10"]
        mutated = self.text.replace(
            section,
            re.sub(r"with\s+the\s+implementation\s+finished", "on its own", section),
            1,
        )
        self.assertNotEqual(mutated, self.text)
        self.assertIn(
            "the end state does not say the floor is met with the implementation "
            "finished",
            end_state_defects(mutated),
        )

    def test_dropping_the_refusal_of_zero_reddens(self) -> None:
        mutated = self.text.replace('not "until nothing is open."', "the goal.", 1)
        self.assertIn(
            'the end state does not refuse "until nothing is open"',
            end_state_defects(mutated),
        )


class SkillPointerTests(unittest.TestCase):
    """`review-cycle/SKILL.md` names the mode and the register and cites the reference."""

    def setUp(self) -> None:
        self.text = read(SKILL_PATH)

    def test_the_skill_names_the_mode_the_register_and_the_reference(self) -> None:
        collapsed = collapse(self.text)
        self.assertIn("## Continuous mode", self.text)
        self.assertIn("decision register", collapsed)
        self.assertIn("references/continuous-mode.md", collapsed)
        self.assertTrue(REFERENCE_PATH.is_file())

    def test_the_citation_stays_off_the_mandatory_path(self) -> None:
        """The contract is 15 kB and `review-cycle` has 2.4 kB of payload headroom; the
        reference is conditionally cited so the invocation cost does not move."""
        from tests.test_skill_behaviour import invocation_files, mandatory_references

        self.assertNotIn("continuous-mode.md", mandatory_references(self.text))
        self.assertNotIn(REFERENCE_PATH, list(invocation_files("review-cycle")))

    def test_the_mode_is_entered_explicitly_and_never_inferred(self) -> None:
        collapsed = collapse(self.text)
        self.assertIn("entered explicitly", collapsed)
        self.assertIn("never inferred", collapsed)
        self.assertIn("may gate on wall clock", collapsed)

    def test_the_skill_resolves_the_gate_composition_it_used_to_leave_open(
        self,
    ) -> None:
        collapsed = collapse(self.text)
        self.assertIn(
            "five of the six gates above defer instead of ending the run", collapsed
        )
        self.assertIn("The mode adds no terminator", collapsed)

    def test_b11_verify_dispatch_binds_a_same_head_host_gate_before_launch(
        self,
    ) -> None:
        collapsed = collapse(self.text)
        self.assertIn("to every verification dispatch.", collapsed)
        self.assertIn("same-head-gate-before-verify", collapsed)
        self.assertIn(
            "After the implementation report and staged-role commits", collapsed
        )
        self.assertIn("protected_gate_evidence.py snapshot", collapsed)
        self.assertIn("round_evidence.py gate-run", collapsed)
        self.assertIn("protected_gate_evidence.py bind", collapsed)
        self.assertIn(
            "For any consumer repository, apply it when the gate exercises the sandbox, "
            "needs browser/Chrome/Playwright, SwiftPM/Xcode or an external volume, "
            "or previously reported sandbox `NOT RUN`.",
            collapsed,
        )
        self.assertIn(
            "A changed HEAD or failed binding requires a fresh snapshot", collapsed
        )

    def test_the_delivery_section_matches_the_resume_revision(self) -> None:
        digest = hashlib.sha256(delivery_section(self.text).encode("utf-8")).hexdigest()
        self.assertEqual(
            digest,
            DELIVERY_SECTION_DIGESTS["8d962501"],
            "review-cycle/SKILL.md's `### delivery` section changed; "
            "mandated_delivery_chain() in tests/test_skill_behaviour.py derives a "
            "recorded figure from its arrow sentences",
        )

    def test_the_digest_is_a_pin_and_not_a_tautology(self) -> None:
        # Mutate inside the section itself: the same arrow sentence opens `### full`
        # too, and a whole-file replace would edit that one and leave the digest of
        # `### delivery` untouched — a green run proving nothing.
        section = delivery_section(self.text)
        mutated = self.text.replace(
            section,
            section.replace(
                "`/impl-guide` → `/start-impl`",
                "`/impl-guide` → `/toolkit-help` → `/start-impl`",
                1,
            ),
            1,
        )
        self.assertNotEqual(mutated, self.text)
        self.assertNotEqual(
            hashlib.sha256(delivery_section(mutated).encode("utf-8")).hexdigest(),
            DELIVERY_SECTION_DIGESTS["8d962501"],
        )


# `docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-01`: the source
# finding's own reading counts how many of the shipped tools `review-cycle/SKILL.md`
# mentions, which a list of nineteen filenames in a comment would satisfy while no step
# was owned by anything. These constants read the step table as a table instead: every
# performer cell is a named tool that exists, an operator act carrying its reason, or a
# step explicitly still unowned and naming the finding that will take it.
STEP_TABLE_HEADING = "## Which tool performs each step of a round"
OPERATOR_ACTS_HEADING = "## What stays with the operator, and why"
STEP_TABLE_HEADER = ["Step of a round", "Performed by"]
TOOLS_DIRECTORY = ROOT / "tools"
TOOL_REFERENCE = re.compile(
    r"`(?:<resolved-toolkit>/)?(tools|references)/([a-z0-9_]+\.py)"
)
OPERATOR_ACT_CELL = re.compile(r"^operator act — (.+)$")
UNOWNED_CELL = re.compile(r"^unowned — `(docs/[^`#]+\.md)#([A-Z]{2,4}-\d{1,3})`$")
OPERATOR_ACT_BULLET = re.compile(r"^- \*\*(.+?)\*\* — (.+)$")
# A reason is prose, not a word: both figures are below the shortest reason the live
# artifacts carry, so shortening any of them to a label reddens rather than passing.
MINIMUM_ACT_REASON_WORDS = 6
MINIMUM_REFERENCE_REASON_WORDS = 12


def shipped_tool_names() -> set[str]:
    """Every shipped tool eligible to own a step in live delivery."""
    return {
        path.name
        for path in TOOLS_DIRECTORY.glob("*.py")
        # Both still serve retained terminal launches; W2 step 7 removes them with this line.
        if path.name not in {"__init__.py", "terminal_owner.py", "terminal_recovery.py"}
    }


def step_ownership_table(text: str) -> tuple[list[str], list[list[str]]]:
    body = section_body(text, STEP_TABLE_HEADING)
    if not body.strip():
        return [], []
    return parse_pipe_table(body)


def bullet_reasons(body: str) -> dict[str, str]:
    """`- **key** — reason` bullets, with hard-wrapped continuation lines rejoined."""
    entries: dict[str, str] = {}
    key: str | None = None
    parts: list[str] = []
    for line in body.splitlines():
        match = OPERATOR_ACT_BULLET.match(line)
        if match is not None:
            if key is not None:
                entries[key] = " ".join(parts)
            key, parts = match.group(1), [match.group(2)]
            continue
        if key is None:
            continue
        if line.startswith("  ") and line.strip():
            parts.append(line.strip())
            continue
        entries[key] = " ".join(parts)
        key, parts = None, []
    if key is not None:
        entries[key] = " ".join(parts)
    return entries


def step_ownership_defects(text: str) -> list[str]:
    """One defect per step whose performer is not a tool, an act, or a named gap.

    Every defect starts with the step it belongs to, so a row losing its performer names
    that row rather than moving a count; the trailing sweep names a shipped tool no step
    claims, which is the direction a new tool arrives from.
    """
    header, rows = step_ownership_table(text)
    if not rows:
        return [f"{STEP_TABLE_HEADING}: the step table is missing or empty"]
    defects: list[str] = []
    if header != STEP_TABLE_HEADER:
        defects.append(f"header: {header!r} is not {STEP_TABLE_HEADER!r}")
    claimed: set[str] = set()
    for row in rows:
        step = row[0]
        if len(row) != 2:
            defects.append(
                f"{step!r}: the row does not carry exactly one performer cell"
            )
            continue
        performer = row[1]
        named = TOOL_REFERENCE.findall(performer)
        if named:
            missing = sorted(
                f"{directory}/{name}"
                for directory, name in named
                if not (ROOT / directory / name).is_file()
            )
            if missing:
                defects.append(
                    f"{step!r}: names a module that does not exist: {missing}"
                )
            claimed |= {name for directory, name in named if directory == "tools"}
            continue
        act = OPERATOR_ACT_CELL.match(performer)
        if act is not None:
            if len(act.group(1).split()) < MINIMUM_ACT_REASON_WORDS:
                defects.append(f"{step!r}: the operator act carries no reason")
            continue
        unowned = UNOWNED_CELL.match(performer)
        if unowned is not None:
            if not (ROOT / unowned.group(1)).is_file():
                defects.append(
                    f"{step!r}: the unowned step cites a report that does not exist"
                )
            continue
        defects.append(
            f"{step!r}: the performer is neither a named tool invocation, an operator "
            "act with its reason, nor an unowned step naming its finding"
        )
    defects.extend(
        f"tools/{tool}: no step of a round names it"
        for tool in sorted(shipped_tool_names() - claimed)
    )
    return defects


def operator_act_defects(skill_text: str, reference_text: str) -> list[str]:
    """The acts the table keeps for the operator, against the reference's reasons.

    A bijection in both directions: an act with no recorded reason, and a recorded reason
    for an act the table no longer carries, are both named.
    """
    _header, rows = step_ownership_table(skill_text)
    acts = [
        row[0]
        for row in rows
        if len(row) == 2 and OPERATOR_ACT_CELL.match(row[1]) is not None
    ]
    body = section_body(reference_text, OPERATOR_ACTS_HEADING)
    if not body.strip():
        return [f"{OPERATOR_ACTS_HEADING}: the section is missing or empty"]
    recorded = bullet_reasons(body)
    defects: list[str] = []
    for act in acts:
        if act not in recorded:
            defects.append(f"{act!r}: the reference records no reason for keeping it")
        elif len(recorded[act].split()) < MINIMUM_REFERENCE_REASON_WORDS:
            defects.append(f"{act!r}: the reference's reason is a label, not a reason")
    defects.extend(
        f"{act!r}: a reason for a step the table no longer carries"
        for act in sorted(set(recorded) - set(acts))
    )
    return defects


class ProgressStatusFieldError(Exception):
    """Raised when a needle names zero or more than one header field."""


# `IMPL-4`: the header-field line shape `progress-status/SKILL.md`'s own output
# template uses, e.g. `**Delegated implementer:** {...}`.
PROGRESS_STATUS_FIELD = re.compile(r"^\*\*([^*]+):\*\*", re.MULTILINE)
PROGRESS_TEMPLATE_FENCE_START = "```markdown\n# Progress"


def progress_status_template(skill_text: str) -> str:
    """The fenced ```markdown``` output-template block `progress-status/SKILL.md` ships."""
    start = skill_text.index(PROGRESS_TEMPLATE_FENCE_START)
    end = skill_text.index("\n```", start + len(PROGRESS_TEMPLATE_FENCE_START))
    return skill_text[start:end]


def published_progress_status_field(skill_text: str, needle: str) -> str:
    """The one template header-field label containing `needle`, read from the shipped
    file rather than typed here — the shape `published_wave_gate_field` uses in
    `tests/test_worker_terminal_record.py` — so renaming the field in the skill moves
    the reader's subject with it instead of disarming the reader.
    """
    template = progress_status_template(skill_text)
    labels = [
        match.group(1)
        for match in PROGRESS_STATUS_FIELD.finditer(template)
        if needle.lower() in match.group(1).lower()
    ]
    if len(labels) != 1:
        raise ProgressStatusFieldError(
            f"progress-status/SKILL.md's template publishes {len(labels)} header "
            f"fields matching {needle!r}; the reader's subject is the one field the "
            "template names"
        )
    return labels[0]


class ProgressStatusEmissionError(Exception):
    """Raised when the cycle has no mechanically observable status emission."""


EMISSION_FIELD = re.compile(
    r"^\*\*Emission (sink|command|read-back):\*\* (.+)$", re.MULTILINE
)


def progress_status_emission_contract(
    review_cycle_text: str,
    progress_status_text: str,
    ledger_path: Path,
) -> dict[str, str]:
    """Read the declared emission contract, then bind it to the live round-record sink.

    The old reading looked for a phrase in `review-cycle/SKILL.md`, so its heading was
    enough to report an emission that never happened. This reader follows the round
    record's existing `Progress` column and the executable that writes it, while the
    template supplies the full three-part display whose `**ELI5:**` line is stored in
    that cell, read from the ledger at ``ledger_path``.
    """
    from tools import round_close

    fields = dict(EMISSION_FIELD.findall(review_cycle_text))
    if set(fields) != {"sink", "command", "read-back"}:
        raise ProgressStatusEmissionError(
            "review-cycle/SKILL.md must publish one Emission sink, command and read-back"
        )
    if "Progress" not in fields["sink"] or "iteration ledger" not in fields["sink"]:
        raise ProgressStatusEmissionError(
            "the emission sink must be the iteration ledger's Progress cell"
        )
    command = fields["command"]
    for needle in ("tools/round_close.py", "observe", "--progress"):
        if needle not in command:
            raise ProgressStatusEmissionError(
                f"the emission command does not name {needle!r}"
            )
    read_back = fields["read-back"]
    for needle in ("tools/round_close.py", "read_progress_cell", "Progress"):
        if needle not in read_back:
            raise ProgressStatusEmissionError(
                f"the emission read-back does not name {needle!r}"
            )
    template = progress_status_template(progress_status_text)
    for part in (
        "# Progress — ",
        "**ELI5:** ",
        "| Level | Position | Done | Of | % | Read from | Unavailable — reason |",
    ):
        if part not in template:
            raise ProgressStatusEmissionError(
                f"the rendered display has no required {part!r} part"
            )
    ledger_header = next(
        (
            line
            for line in review_cycle_text.splitlines()
            if line.startswith(PIPE + " Iter ") and "Progress" in line
        ),
        None,
    )
    if ledger_header is None:
        raise ProgressStatusEmissionError(
            "the round record no longer publishes a Progress column"
        )
    try:
        round_close.read_progress_cell(ledger_path)
    except (OSError, round_close.RoundCloseError) as error:
        raise ProgressStatusEmissionError(
            f"the iteration ledger has no rendered status emission: {error}"
        ) from error
    return fields


def iteration_ledger_row(iteration: int | str, progress: str) -> str:
    """One ledger-shaped row for tests that place observations in separate blocks."""
    return (
        f"| {iteration} | 1 | implementation | digest · {iteration} | — | — | — | "
        f"guide | 0 | {progress} | none | none |"
    )


def rendered_ledger(progress: str) -> str:
    """One real iteration-ledger row whose Progress cell carries the display receipt."""
    return (
        "# Iteration ledger\n\n"
        "| Iter | Delivery round | Phase | O(n) digest + cardinality | exact left(n) | "
        "exact entered(n) | exact target subset | Current guide | Round cost | "
        "Progress | Gate | Terminator |\n"
        "|---|---|---|---|---|---|---|---|---|---|---|---|\n"
        f"{iteration_ledger_row(0, progress)}\n"
    )


CRITICAL_PATH_REQUIREMENTS = (
    "Each round's summary and each terminator report",
    "using existing timestamps and receipts",
    "planner's launch and return",
    "each wave's slowest agent from its close's collected receipts",
    "full gate from the runner's own `Ran … in X s` line",
    "print `unavailable`",
    "never a gate or threshold",
    "never enters a DoD",
)
PERFORMANCE_FLOOR_REQUIREMENTS = (
    "verified performance",
    "complexity-simplification finding",
    "at or above the floor",
    "enters delivery cards on equal footing with a defect finding",
    "never deferred as nice to have",
)


def critical_path_contract(text: str) -> bool:
    termination = text.partition("\n## Termination")[2].split("\n## ")[0]
    line = next(
        (line for line in termination.splitlines() if "`Critical path`" in line),
        "",
    )
    spans = {
        child.content
        for token in MarkdownIt().parse(termination)
        if token.type == "inline" and token.children
        for child in token.children
        if child.type == "code_inline"
    }
    return "Critical path" in spans and all(
        requirement in line for requirement in CRITICAL_PATH_REQUIREMENTS
    )


def performance_floor_contract(text: str) -> bool:
    floor = text.partition("### 4. Severity floor")[2].split("\n### ")[0]
    return all(requirement in floor for requirement in PERFORMANCE_FLOOR_REQUIREMENTS)


class CompactOrchestratorStdoutTests(unittest.TestCase):
    @gate_scope(WHOLE_TREE_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_skill_cites_the_rule_in_one_line_and_the_reference_owns_it(
        self,
    ) -> None:
        # OP-06: verbose gate output goes to a scratch file; the reference owns the rule.
        reference = (ROOT / "references" / "execution-cost-controls.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("\n## Compact orchestrator stdout\n", reference)
        self.assertIn("`compact-orchestrator-stdout`", reference)
        citing = [
            line
            for line in SKILL_PATH.read_text(encoding="utf-8").splitlines()
            if "## Compact orchestrator stdout" in line
        ]
        self.assertEqual(1, len(citing))


class CriticalPathContractTests(unittest.TestCase):
    @gate_scope(WHOLE_TREE_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_round_and_terminator_critical_path_is_measured_and_non_gating(
        self,
    ) -> None:
        skill = SKILL_PATH.read_text(encoding="utf-8")
        self.assertTrue(critical_path_contract(skill))
        for requirement in ("`Critical path`", *CRITICAL_PATH_REQUIREMENTS):
            with self.subTest(requirement=requirement):
                mutated = skill.replace(requirement, "", 1)
                self.assertFalse(critical_path_contract(mutated))

    @gate_scope(WHOLE_TREE_SCOPE)
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_verified_performance_and_simplification_findings_meet_the_floor(
        self,
    ) -> None:
        skill = SKILL_PATH.read_text(encoding="utf-8")
        self.assertTrue(performance_floor_contract(skill))
        floor = skill.partition("### 4. Severity floor")[2].split("\n### ")[0]
        sentence = next(
            line
            for line in floor.splitlines()
            if line.startswith("A verified performance")
        )
        for requirement in PERFORMANCE_FLOOR_REQUIREMENTS:
            with self.subTest(requirement=requirement):
                mutated = skill.replace(requirement, "", 1)
                self.assertFalse(performance_floor_contract(mutated))
        self.assertIn(sentence, floor)
        self.assertFalse(performance_floor_contract(skill.replace(sentence, "", 1)))


class StepOwnershipTests(unittest.TestCase):
    """`OP-01`: every step of a round is a named tool or a documented operator act.

    The finding's own reading is a membership test of nineteen filenames against the
    skill's bytes, and it is satisfied by a sentence listing them. This class reads the
    table those filenames sit in, so a tool that names no step, a step that names no
    performer, and an operator act with no recorded reason each redden by name.
    """

    def setUp(self) -> None:
        self.skill = read(SKILL_PATH)
        self.reference = read(REFERENCE_PATH)

    def test_every_step_names_a_tool_an_operator_act_or_its_open_finding(self) -> None:
        self.assertEqual(step_ownership_defects(self.skill), [])

    def test_every_shipped_tool_is_claimed_by_a_step(self) -> None:
        _header, rows = step_ownership_table(self.skill)
        claimed = {
            name
            for row in rows
            for directory, name in TOOL_REFERENCE.findall(row[1])
            if directory == "tools"
        }
        self.assertEqual(claimed, shipped_tool_names())

    def test_a_tool_whose_step_is_removed_is_named(self) -> None:
        _header, rows = step_ownership_table(self.skill)
        row = next(row for row in rows if "probe_runner.py`" in row[1])
        line = f"{PIPE} {row[0]} {PIPE} {row[1]} {PIPE}\n"
        mutated = self.skill.replace(line, "", 1)
        self.assertNotEqual(mutated, self.skill)
        self.assertIn(
            "tools/probe_runner.py: no step of a round names it",
            step_ownership_defects(mutated),
        )

    def test_a_step_naming_a_module_that_does_not_exist_is_named(self) -> None:
        _header, rows = step_ownership_table(self.skill)
        cell = next(row[1] for row in rows if "probe_runner.py`" in row[1])
        live = cell[
            cell.index("`") : cell.index("probe_runner.py`") + len("probe_runner.py`")
        ]
        mutated = self.skill.replace(
            live, live.replace("probe_runner.py", "probe_runner_v2.py"), 1
        )
        self.assertNotEqual(mutated, self.skill)
        defects = step_ownership_defects(mutated)
        self.assertTrue(
            any("tools/probe_runner_v2.py" in defect for defect in defects), defects
        )
        self.assertIn("tools/probe_runner.py: no step of a round names it", defects)

    def test_a_performer_cell_that_is_prose_is_named(self) -> None:
        _header, rows = step_ownership_table(self.skill)
        row = next(row for row in rows if "durable_projection.py`" in row[1])
        mutated = self.skill.replace(
            f"{PIPE} {row[0]} {PIPE} {row[1]} {PIPE}",
            f"{PIPE} {row[0]} {PIPE} whoever is running the round {PIPE}",
            1,
        )
        self.assertNotEqual(mutated, self.skill)
        self.assertIn(
            f"{row[0]!r}: the performer is neither a named tool invocation, an operator "
            "act with its reason, nor an unowned step naming its finding",
            step_ownership_defects(mutated),
        )

    def test_an_operator_act_stripped_of_its_reason_is_named(self) -> None:
        _header, rows = step_ownership_table(self.skill)
        row = next(row for row in rows if OPERATOR_ACT_CELL.match(row[1]) is not None)
        mutated = self.skill.replace(
            f"{PIPE} {row[0]} {PIPE} {row[1]} {PIPE}",
            f"{PIPE} {row[0]} {PIPE} operator act — always {PIPE}",
            1,
        )
        self.assertNotEqual(mutated, self.skill)
        self.assertIn(
            f"{row[0]!r}: the operator act carries no reason",
            step_ownership_defects(mutated),
        )

    def test_an_unowned_step_citing_no_live_report_is_named(self) -> None:
        _header, rows = step_ownership_table(self.skill)
        row = next(row for row in rows if UNOWNED_CELL.match(row[1]) is not None)
        replacement = (
            f"{PIPE} {row[0]} {PIPE} unowned — "
            f"`docs/audits/no-such-report.md#OP-01` {PIPE}"
        )
        mutated = self.skill.replace(
            f"{PIPE} {row[0]} {PIPE} {row[1]} {PIPE}", replacement, 1
        )
        self.assertNotEqual(mutated, self.skill)
        self.assertIn(
            f"{row[0]!r}: the unowned step cites a report that does not exist",
            step_ownership_defects(mutated),
        )

    def test_every_operator_act_carries_its_reason_in_the_reference(self) -> None:
        self.assertEqual(operator_act_defects(self.skill, self.reference), [])

    def test_dropping_a_reason_from_the_reference_names_that_act(self) -> None:
        body = section_body(self.reference, OPERATOR_ACTS_HEADING)
        for act in bullet_reasons(body):
            with self.subTest(act=act):
                bullet = next(
                    part
                    for part in body.split("\n- ")
                    if part.lstrip("- ").startswith(f"**{act}**")
                )
                mutated = self.reference.replace(f"\n- {bullet}", "", 1)
                self.assertNotEqual(mutated, self.reference)
                self.assertIn(
                    f"{act!r}: the reference records no reason for keeping it",
                    operator_act_defects(self.skill, mutated),
                )

    def test_a_reason_for_a_step_the_table_dropped_is_named(self) -> None:
        _header, rows = step_ownership_table(self.skill)
        row = next(row for row in rows if OPERATOR_ACT_CELL.match(row[1]) is not None)
        mutated = self.skill.replace(f"{PIPE} {row[0]} {PIPE} {row[1]} {PIPE}\n", "", 1)
        self.assertNotEqual(mutated, self.skill)
        self.assertIn(
            f"{row[0]!r}: a reason for a step the table no longer carries",
            operator_act_defects(mutated, self.reference),
        )


class ProgressStatusDisplayTests(unittest.TestCase):
    """`IMPL-4`: the display is emitted into a real round-record field.

    `progress-status/SKILL.md` extends its one existing reader rather than growing a
    second one. The emission reader follows the iteration ledger's `Progress` cell and
    the existing `round_close.py observe --progress` writer, so a heading or a sentence
    in `review-cycle/SKILL.md` cannot satisfy it by itself.
    """

    def setUp(self) -> None:
        self.progress_status = read(PROGRESS_STATUS_PATH)
        self.review_cycle = read(SKILL_PATH)

    def test_the_template_names_the_delegated_implementer_and_agent_stats(self) -> None:
        self.assertEqual(
            published_progress_status_field(self.progress_status, "implementer"),
            "Delegated implementer",
        )
        self.assertEqual(
            published_progress_status_field(
                self.progress_status, "implementation-agent"
            ),
            "Implementation-agent stats",
        )
        self.assertEqual(
            published_progress_status_field(self.progress_status, "other-agent"),
            "Other-agent stats",
        )

    def test_dropping_a_mandated_field_from_the_template_disarms_the_reader(
        self,
    ) -> None:
        mutated = self.progress_status.replace(
            "**Delegated implementer:**", "**Delegated runtime:**", 1
        )
        self.assertNotEqual(mutated, self.progress_status)
        with self.assertRaises(ProgressStatusFieldError):
            published_progress_status_field(mutated, "implementer")

    def test_renaming_a_field_moves_the_readers_subject(self) -> None:
        original = published_progress_status_field(self.progress_status, "implementer")
        renamed = self.progress_status.replace(
            "**Delegated implementer:**", "**Delegated implementer identity:**", 1
        )
        self.assertNotEqual(renamed, self.progress_status)
        moved = published_progress_status_field(renamed, "implementer")
        self.assertNotEqual(moved, original)
        self.assertEqual(moved, "Delegated implementer identity")

    def _read_emitted_contract(
        self, review_cycle: str | None = None, progress_status: str | None = None
    ) -> dict[str, str]:
        with tempfile.TemporaryDirectory() as directory:
            ledger_path = Path(directory) / "ledger.md"
            ledger_path.write_text(
                rendered_ledger("**ELI5:** wave 1 of 1, 0 of 0 cards done"),
                encoding="utf-8",
            )
            return progress_status_emission_contract(
                self.review_cycle if review_cycle is None else review_cycle,
                self.progress_status if progress_status is None else progress_status,
                ledger_path,
            )

    def test_the_reading_at_guide_time_follows_the_round_record_emission(self) -> None:
        fields = self._read_emitted_contract()
        self.assertIn("Progress", fields["sink"])
        self.assertIn("round_close.py", fields["command"])

    def test_the_reader_rejects_narrative_and_accepts_a_rendered_status(self) -> None:
        from tools import round_close

        narrative = "wave 1 of 1, 0 of 0 cards done; no display was emitted"
        rendered = "**ELI5:** wave 1 of 1, 0 of 0 cards done"
        with tempfile.TemporaryDirectory() as directory:
            narrative_path = Path(directory) / "narrative.md"
            rendered_path = Path(directory) / "rendered.md"
            narrative_path.write_text(rendered_ledger(narrative), encoding="utf-8")
            rendered_path.write_text(rendered_ledger(rendered), encoding="utf-8")

            with self.assertRaisesRegex(
                ProgressStatusEmissionError,
                r"read-progress: the last Progress cell is not the rendered `\*\*ELI5:\*\*` status line"
                + re.escape(f"; {next_step()}")
                + "$",
            ):
                progress_status_emission_contract(
                    self.review_cycle, self.progress_status, narrative_path
                )
            fields = progress_status_emission_contract(
                self.review_cycle, self.progress_status, rendered_path
            )
            self.assertEqual(round_close.read_progress_cell(rendered_path), rendered)
            self.assertIn("read_progress_cell", fields["read-back"])

    def test_the_reader_selects_the_newest_row_across_split_table_blocks(self) -> None:
        from tools import round_close

        older = "**ELI5:** the first table emitted this status"
        newest = "**ELI5:** the later block emitted this status"
        ledger = (
            rendered_ledger(older)
            + "\nA prose section separates the later observations.\n\n"
            + iteration_ledger_row(20, newest)
            + "\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            ledger_path = Path(directory) / "ledger.md"
            ledger_path.write_text(ledger, encoding="utf-8")
            self.assertEqual(round_close.read_progress_cell(ledger_path), newest)

    def test_the_reader_refuses_a_malformed_last_row_in_a_single_table(self) -> None:
        from tools import round_close

        ledger = rendered_ledger("**ELI5:** the only valid observation") + (
            "| 1 | malformed |\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            ledger_path = Path(directory) / "ledger.md"
            ledger_path.write_text(ledger, encoding="utf-8")
            with self.assertRaisesRegex(
                round_close.RoundCloseError,
                "read-progress: the ledger: line 6 is no row of its table; "
                + ".*"
                + re.escape(f"; {next_step()}")
                + "$",
            ):
                round_close.read_progress_cell(ledger_path)

    def test_the_reader_refuses_a_malformed_newest_row_after_a_split(self) -> None:
        from tools import round_close

        older = "**ELI5:** the older valid observation"
        malformed = iteration_ledger_row(
            20, "**ELI5:** the malformed newest observation"
        ).replace(" | none | none |", " | none |", 1)
        ledger = (
            rendered_ledger(older)
            + "\nA prose section separates the later observations.\n\n"
            + malformed
            + "\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            ledger_path = Path(directory) / "ledger.md"
            ledger_path.write_text(ledger, encoding="utf-8")
            with self.assertRaisesRegex(
                round_close.RoundCloseError,
                "read-progress: the ledger: line 9 is no row of its table; "
                + ".*"
                + re.escape(f"; {next_step()}")
                + "$",
            ):
                round_close.read_progress_cell(ledger_path)

    def test_the_reader_names_a_row_without_a_number_and_reads_the_others(self) -> None:
        from tools import round_close

        newest = "**ELI5:** the newest numeric observation"
        noise = "**ELI5:** this summary is not an iteration"
        ledger = (
            rendered_ledger("**ELI5:** an older observation")
            + "\nA prose section separates the later observations.\n\n"
            + iteration_ledger_row(20, newest)
            + "\n"
        )
        summary = iteration_ledger_row("Summary", noise)
        with tempfile.TemporaryDirectory() as directory:
            ledger_path = Path(directory) / "ledger.md"
            ledger_path.write_text(f"{ledger}\n<!-- {summary} -->\n", encoding="utf-8")
            self.assertEqual(round_close.read_progress_cell(ledger_path), newest)
            ledger_path.write_text(f"{ledger}{summary}\n", encoding="utf-8")
            with self.assertRaisesRegex(
                round_close.RoundCloseError, "line 10 is no row of its table"
            ):
                round_close.read_progress_cell(ledger_path)

    def test_removing_the_emission_mechanism_reddens(self) -> None:
        mutated = self.review_cycle.replace(
            "**Emission command:** the existing `python3 <resolved-toolkit>/tools/round_close.py observe` invocation uses its `--progress {ELI5 status line}` argument to record the rendered status line in that cell.\n",
            "",
            1,
        )
        self.assertNotEqual(mutated, self.review_cycle)
        with self.assertRaises(ProgressStatusEmissionError):
            self._read_emitted_contract(review_cycle=mutated)

    def test_removing_only_the_after_each_stage_sentence_does_not_fake_an_emission(
        self,
    ) -> None:
        mutated = self.review_cycle.replace(
            "After round preparation, `/impl-guide`, implementation, `/impl-verify`, repair, and\n",
            "When the cycle reaches a stage,\n",
            1,
        )
        self.assertNotEqual(mutated, self.review_cycle)
        self._read_emitted_contract(review_cycle=mutated)

    def test_a_heading_without_the_emission_command_is_not_observable(self) -> None:
        mutated = self.review_cycle.replace(
            "**Emission command:** the existing `python3 <resolved-toolkit>/tools/round_close.py observe` invocation uses its `--progress {ELI5 status line}` argument to record the rendered status line in that cell.\n",
            "",
            1,
        )
        self.assertIn("## Status after each stage", mutated)
        with self.assertRaises(ProgressStatusEmissionError):
            self._read_emitted_contract(review_cycle=mutated)

    def test_round_close_observe_writes_the_rendered_status_to_the_progress_cell(
        self,
    ) -> None:
        from tools import round_close

        progress_line = "**ELI5:** wave 1 of 1, 0 of 0 cards done"
        ledger = (
            "# Iteration ledger\n\n"
            "| Iter | Delivery round | Phase | O(n) digest + cardinality | exact left(n) | "
            "exact entered(n) | exact target subset | Current guide | Round cost | "
            "Progress | Gate | Terminator |\n"
            "|---|---|---|---|---|---|---|---|---|---|---|---|\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            ledger_path = root / "ledger.md"
            ledger_path.write_text(ledger, encoding="utf-8")
            # This fixture owns the emitted progress cell. Real guide/corpus
            # admission is exercised by test_observation_targets and _zero.
            guide = "docs/impl-guides/example.md"
            opened = frozenset({"docs/audits/source.md#OP-01"})
            state = SimpleNamespace(
                cycle=SimpleNamespace(opened=opened),
                contradictions=(),
                running=False,
                ledger=SimpleNamespace(spent=lambda index: 1),
                completed=0,
                window=2,
                bound=1,
                phase="implement",
                stop=None,
                guide=SimpleNamespace(ref=guide, path=guide),
                open_targets=frozenset(),
                settled=True,
                owed=(),
                line="complete",
            )
            with (
                patch.object(round_close, "cycle_state", return_value=state),
                patch.object(
                    round_close,
                    "open_refs",
                    return_value=tuple(opened),
                ),
                patch.object(round_close, "_check_first_observation"),
                patch.object(round_close, "_require_committed_lifecycle_corpus"),
            ):
                first = round_close.observe(
                    root=root,
                    ledger=ledger_path,
                    iteration=0,
                    delivery_round=1,
                    phase="implementation",
                    guide="docs/impl-guides/example.md",
                    target_subset=(),
                    round_cost="0",
                    progress=progress_line,
                    gate="none",
                    terminator="none",
                    previous=None,
                )
                repeated_line = "**ELI5:** the same stage emitted the display again"
                round_close.observe(
                    root=root,
                    ledger=ledger_path,
                    iteration=1,
                    delivery_round=1,
                    phase="implementation",
                    guide="docs/impl-guides/example.md",
                    target_subset=(),
                    round_cost="0",
                    progress=repeated_line,
                    gate="none",
                    terminator="none",
                    previous=Path(first["snapshot"]),
                )
            self.assertEqual(round_close.read_progress_cell(ledger_path), repeated_line)
            fields = progress_status_emission_contract(
                self.review_cycle, self.progress_status, ledger_path
            )
            self.assertIn("read_progress_cell", fields["read-back"])


if __name__ == "__main__":
    unittest.main()
