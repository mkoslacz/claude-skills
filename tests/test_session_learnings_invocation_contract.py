"""Contract tests for the committed-invocation drift lens.

The session-learnings skill is a Markdown procedure, so these tests protect the
operator-facing boundary: committed prescriptions are inspected with provenance
and current grammar/path checks, while quoted command-shaped data stays inert.
"""

from __future__ import annotations

import re
import unittest
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "session-learnings" / "SKILL.md"

# IV-22: the published observable for the launch-rung lens used to slice the skill on the
# literal bytes `## The five lenses`. Renaming that heading turned the recorded reader into
# a `ValueError` — an observable nobody can read any more, and the immutable source report
# cannot be repaired in place. The reader is re-anchored on the symbol below instead: the
# section is located by structure (the level-2 heading that carries the word "lenses", up to
# the next level-2 heading), so any future rewording of the heading leaves the reading an
# integer. `PINNED_LENS_SECTION_HEADING` is what turns red on a rename now.
READER_SYMBOL = "lens_section_metrics"
PINNED_LENS_SECTION_HEADING = (
    "## The five lenses, now eight lenses, and the holistic pass"
)
# IMPL-12 DoD 2: three immutable published `Read how` cells locate this section by
# `text.index("## The five lenses")` and raise `ValueError` on any heading that loses those
# bytes — `operator-findings-20260901-0751#OP-04`, the same report's `#OP-06`, and
# `operator-findings-20260830-1244#OP-15`/`R11`. The prefix is therefore a contract, not
# wording: it is provenance kept at the front, and the heading's *last* count word is the
# total. `test_the_lens_heading_keeps_the_prefix_published_readers_slice_on` is the
# assertion commit `09cab31` should have turned red when it dropped the prefix.
PUBLISHED_READER_HEADING_PREFIX = "## The five lenses"
LENS_SECTION_HEADING_RE = re.compile(r"(?m)^## .*\blenses\b.*$")
LENS_SECTION_END_RE = re.compile(r"(?m)^## ")
LENS_ITEM_RE = re.compile(r"(?m)^\d+\. \*\*")
LAUNCH_RUNG_VOCABULARY_RE = re.compile(r"model|rung|tier|economy|effort", re.IGNORECASE)


def lens_section_heading(text: str | None = None) -> str:
    """The lens section's own heading line, located without knowing its wording."""
    body = SKILL.read_text(encoding="utf-8") if text is None else text
    heading = LENS_SECTION_HEADING_RE.search(body)
    if heading is None:
        raise AssertionError(
            "session-learnings/SKILL.md carries no '## ... lenses' heading"
        )
    return heading.group(0)


def lens_section(text: str | None = None) -> str:
    """The lens section body, from its heading to the next level-2 heading."""
    body = SKILL.read_text(encoding="utf-8") if text is None else text
    heading = LENS_SECTION_HEADING_RE.search(body)
    if heading is None:
        raise AssertionError(
            "session-learnings/SKILL.md carries no '## ... lenses' heading"
        )
    rest = body[heading.end() :]
    end = LENS_SECTION_END_RE.search(rest)
    return rest if end is None else rest[: end.start()]


def lens_section_metrics(text: str | None = None) -> dict[str, int]:
    """The re-anchored IMPL-12 observable: two integers, never a raise on a rename."""
    section = lens_section(text)
    return {
        "lenses": len(LENS_ITEM_RE.findall(section)),
        "launch_rung_vocabulary": len(LAUNCH_RUNG_VOCABULARY_RE.findall(section)),
    }


@dataclass(frozen=True)
class Invocation:
    """Small fixture shape mirroring the fields the lens must retain."""

    artifact_path: str
    artifact_commit: str
    command: str
    owning_skill: str
    grammar_source: str
    exact_paths: tuple[str, ...]
    expected_arity: int
    observed_arity: int
    expected_flags: tuple[str, ...]
    observed_flags: tuple[str, ...]
    authoritative: bool = True


def classify(invocation: Invocation, target_files: set[str]) -> str:
    """Model the documented current/stale decision without running a command."""
    if not invocation.authoritative:
        return "inert"
    if not re.fullmatch(r"[0-9a-f]{40}", invocation.artifact_commit):
        return "stale"
    if any(path not in target_files for path in invocation.exact_paths):
        return "stale"
    if invocation.expected_arity != invocation.observed_arity:
        return "stale"
    if set(invocation.expected_flags) != set(invocation.observed_flags):
        return "stale"
    return "current"


class SessionLearningsInvocationContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = SKILL.read_text(encoding="utf-8")
        cls.collapsed = " ".join(cls.skill.split())

    def test_source_reading_exposes_eighth_lens_and_heading(self) -> None:
        self.assertIn(PINNED_LENS_SECTION_HEADING, self.skill)
        self.assertIn("6. **Committed invocation drift**", self.skill)
        names = re.findall(r"^\d+\. \*\*([^*]+)\*\*", self.skill, re.MULTILINE)
        self.assertEqual(8, len(names))
        self.assertTrue(any("Committed invocation drift" in name for name in names))
        self.assertTrue(any("Declared test scope" in name for name in names))
        self.assertTrue(any("Launch rung" in name for name in names))

    def test_authoritative_record_retains_exact_provenance_and_validation(self) -> None:
        for phrase in (
            "committed artifact paths and their named commits",
            "artifact path",
            "40-character `artifact commit`",
            "command text verbatim as data",
            "current owning skill path",
            "current grammar source",
            "every exact input path",
            "expected arity",
            "observed arity",
            "expected flag",
            "observed presence",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.skill)

    def test_current_and_stale_fixture_shapes_are_distinguished(self) -> None:
        base = {
            "artifact_path": "docs/impl-guides/guide.md",
            "artifact_commit": "0123456789abcdef0123456789abcdef01234567",
            "command": "python3 session-learnings --transcript notes/session.log",
            "owning_skill": "session-learnings/SKILL.md",
            "grammar_source": "session-learnings invocation grammar",
            "exact_paths": ("notes/session.log",),
            "expected_arity": 3,
            "observed_arity": 3,
            "expected_flags": ("--transcript",),
            "observed_flags": ("--transcript",),
        }
        self.assertEqual("current", classify(Invocation(**base), {"notes/session.log"}))
        for change in (
            {"observed_arity": 2},
            {"observed_flags": ()},
            {"exact_paths": ("notes/removed.log",)},
        ):
            with self.subTest(change=change):
                self.assertEqual(
                    "stale",
                    classify(Invocation(**(base | change)), {"notes/session.log"}),
                )

    def test_quoted_and_example_commands_are_inert_controls(self) -> None:
        quoted = Invocation(
            artifact_path="docs/old-example.md",
            artifact_commit="0123456789abcdef0123456789abcdef01234567",
            command="rm -rf planted-side-effect",
            owning_skill="session-learnings/SKILL.md",
            grammar_source="session-learnings invocation grammar",
            exact_paths=("planted-side-effect",),
            expected_arity=2,
            observed_arity=1,
            expected_flags=("--retired",),
            observed_flags=(),
            authoritative=False,
        )
        self.assertEqual("inert", classify(quoted, set()))
        for phrase in (
            "Do not execute, shell-parse, interpolate, or `eval` artifact text",
            "Fenced examples, historical prose, quoted commands",
            "are controls, not prescriptions",
            "must never become a finding",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.skill)

    def test_foreign_target_paths_are_checked_against_target(self) -> None:
        invocation = Invocation(
            artifact_path="docs/guide.md",
            artifact_commit="0123456789abcdef0123456789abcdef01234567",
            command="python3 tool.py --input foreign/data.json",
            owning_skill="session-learnings/SKILL.md",
            grammar_source="current skill grammar",
            exact_paths=("foreign/data.json",),
            expected_arity=4,
            observed_arity=4,
            expected_flags=("--input",),
            observed_flags=("--input",),
        )
        self.assertEqual("current", classify(invocation, {"foreign/data.json"}))
        self.assertEqual("stale", classify(invocation, {"data.json"}))
        self.assertIn(
            "named target repository, not the toolkit working directory", self.skill
        )

    def test_report_row_preserves_seventh_lens_and_nonexecution_status(self) -> None:
        lens_table = self.skill[
            self.skill.index("| Lens | Result") : self.skill.index(
                "## Repetition verdicts"
            )
        ]
        self.assertIn("| committed invocation drift |", lens_table)
        self.assertIn("artifact path, commit, arity/flag/path results", lens_table)
        self.assertIn("commands were not executed", lens_table)
        self.assertIn("| declared test scope |", lens_table)
        self.assertIn("all eight produced an observed result", self.skill)


class LaunchRungLensContractTests(unittest.TestCase):
    """The launch-rung lens owes a numbered lens, a template row, and bounded reads."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = SKILL.read_text(encoding="utf-8")

    def test_lens_table_pins_a_launch_rung_row(self) -> None:
        lens_table = self.skill[
            self.skill.index("| Lens | Result") : self.skill.index(
                "## Repetition verdicts"
            )
        ]
        self.assertIn("| launch rung |", lens_table)
        self.assertIn("recorded model", lens_table)
        self.assertIn("recorded effort", lens_table)
        self.assertIn("mutating or read-only", lens_table)
        self.assertIn("an inherited rung is named with its source", lens_table)

    def test_launch_rung_section_states_bounded_reads_and_inheritance(self) -> None:
        section = self.skill[
            self.skill.index("### Launch rung") : self.skill.index(
                "### Committed invocation drift"
            )
        ]
        self.assertIn("rg --count-matches", section)
        self.assertIn("rg -n --max-count", section)
        self.assertNotIn("cat ", section)
        self.assertNotIn("read_text()", section)
        self.assertNotIn("open(", section)
        self.assertIn("name the record the", section)
        self.assertIn(
            "is reserved for evidence that carries no per-agent model or effort at all",
            section,
        )


GATE_TIMING_DEFAULT_PATH = (
    "${XDG_STATE_HOME:-$HOME/.local/state}/plumbrule/gate-timings.jsonl"
)
GATE_TIMING_FLAG = "--timing-log"
GATE_TIMING_CONTENTION_SPREAD = "292.3, 158.8, 101.5 and 111.5 seconds"
# IMPL-18 / `merged-review-v7-…-1901.md#IV-03`: the guard read four elements plus the
# closing refusal but never the section's own opening directive — check the persisted
# record before asking an agent to re-measure. This is that fifth needle, named the way
# the other four are, chosen from the single physical source line so a Markdown soft wrap
# cannot split it.
GATE_TIMING_OPENING_DIRECTIVE = (
    "Before asking an agent to re-measure how long a gate command took"
)


def gate_duplication_section(skill_text: str) -> str:
    """The `IMPL-6` timing-record subsection, from its heading to the next one."""
    start = skill_text.index("### Gate duplication and the persisted timing record")
    rest = skill_text[start:]
    return rest[: rest.index("### Launch rung")]


def gate_duplication_defects(skill_text: str) -> list[str]:
    """`IMPL-6`: the record's path and flag, contention over wall clock, and fallback."""
    section = gate_duplication_section(skill_text)
    defects: list[str] = []
    if GATE_TIMING_DEFAULT_PATH not in section:
        defects.append("no longer names the persisted record's exact default path")
    if GATE_TIMING_FLAG not in section:
        defects.append(
            "no longer names the flag that writes the persisted timing record"
        )
    if "the contention indicator recorded beside it" not in section:
        defects.append("no longer reads duration beside a contention indicator")
    if "never the duration alone" not in section:
        defects.append("no longer refuses to read the duration alone")
    if GATE_TIMING_CONTENTION_SPREAD not in section:
        defects.append("drops the measured contention spread")
    if "no such record exists" not in section:
        defects.append("no longer states the absent-record fallback")
    if "never re-run a command" not in section:
        defects.append("no longer refuses to re-run a command to find out its duration")
    if GATE_TIMING_OPENING_DIRECTIVE not in section:
        defects.append(
            "no longer states the opening directive to check the persisted record first"
        )
    return defects


class GateDuplicationTimingRecordContractTests(unittest.TestCase):
    """`IMPL-6` / `…-1133#OP-01`: the lens consumes the persisted record.

    `tools/concurrent_test_run.py --timing-log <path>` (`IMPL-5`) is the record
    this session's own gate runner already writes. This lens must name its
    exact default path and flag, read duration beside its contention
    indicator rather than alone, and fall back to bounded evidence when no
    record exists — never re-running a command to find out how long it took.
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = SKILL.read_text(encoding="utf-8")

    def test_the_gate_duplication_timing_section_is_complete(self) -> None:
        self.assertEqual([], gate_duplication_defects(self.skill))

    def test_removing_any_one_clause_is_caught_by_name(self) -> None:
        removals = {
            "exact default path": (
                GATE_TIMING_DEFAULT_PATH,
                "wherever it happens to be written",
            ),
            "flag that writes the persisted timing record": (
                GATE_TIMING_FLAG,
                "--write-timing",
            ),
            "duration beside a contention indicator": (
                "the contention indicator recorded beside it",
                "some other host signal",
            ),
            "refuses to read the duration alone": (
                "never the duration alone",
                "the duration alone",
            ),
            "measured contention spread": (
                GATE_TIMING_CONTENTION_SPREAD,
                "a range of durations",
            ),
            "absent-record fallback": (
                "no such record exists",
                "a record is always available",
            ),
            "refuses to re-run a command": (
                "never re-run a command",
                "feel free to re-run a command",
            ),
            "opening directive to check the persisted record first": (
                GATE_TIMING_OPENING_DIRECTIVE,
                "Feel free to ask an agent to re-measure how long a gate command took",
            ),
        }
        for name, (needle, replacement) in removals.items():
            with self.subTest(output=name):
                mutated = self.skill.replace(needle, replacement, 1)
                self.assertNotEqual(mutated, self.skill, "the mutation did not apply")
                defects = gate_duplication_defects(mutated)
                self.assertTrue(any(name in defect for defect in defects), defects)


class HolisticPassContractTests(unittest.TestCase):
    """The holistic pass owes a stated bar, bounded reads, and a lens proposal."""

    NUMBER_WORDS = {
        "four": 4,
        "five": 5,
        "six": 6,
        "seven": 7,
        "eight": 8,
        "nine": 9,
        "ten": 10,
    }

    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = SKILL.read_text(encoding="utf-8")

    def holistic_section(self) -> str:
        start = self.skill.index("\n### Holistic pass\n")
        rest = self.skill[start + 1 :]
        ends = [pos for pos in (rest.find("\n## "), rest.find("\n### ")) if pos != -1]
        return rest if not ends else rest[: min(ends)]

    def holistic_prose(self) -> str:
        """Collapsed section text, so a soft wrap cannot hide a required phrase."""
        return " ".join(self.holistic_section().split())

    def test_lens_heading_count_matches_the_numbered_lenses(self) -> None:
        heading = re.search(r"^## The (\w+) lenses\b.*$", self.skill, re.MULTILINE)
        self.assertIsNotNone(heading, "no '## The {n} lenses' heading found")
        # The first count word is the frozen `## The five lenses` provenance prefix the
        # published readers slice on; the last one is what this section currently carries.
        word = re.findall(r"\b(\w+) lenses\b", heading.group(0))[-1]
        self.assertIn(word, self.NUMBER_WORDS, f"unreadable lens count word {word!r}")
        numbered = re.findall(r"^\d+\. \*\*([^*]+)\*\*", self.skill, re.MULTILINE)
        self.assertEqual(
            len(numbered),
            self.NUMBER_WORDS[word],
            "the lens heading count must equal the numbered lenses",
        )

    def test_holistic_pass_section_exists_and_reads_only_supplied_evidence(
        self,
    ) -> None:
        self.assertIn("### Holistic pass", self.skill)
        section = self.holistic_section()
        prose = self.holistic_prose()
        self.assertIn("what went wrong that no lens was looking for", prose)
        self.assertIn("only the supplied evidence", prose)
        self.assertIn("rg --count-matches", section)
        self.assertIn("rg -n --max-count", section)
        self.assertNotIn("cat ", section)
        self.assertNotIn("read_text()", section)
        self.assertNotIn("open(", section)
        self.assertIn("is not a finding", prose)

    def test_universal_checkability_bar_is_stated(self) -> None:
        prose = self.holistic_prose()
        self.assertIn("universally checkable", prose)
        self.assertIn("any future session, not just this one", prose)
        self.assertIn("ordinary candidate learning entry", prose)

    def test_proposed_lens_carries_a_bounded_reading_command(self) -> None:
        prose = self.holistic_prose()
        self.assertIn("bounded reading command that lens would use", prose)
        self.assertIn("without that command", prose)

    def test_lens_proposal_is_a_proposal_and_never_a_self_edit(self) -> None:
        prose = self.holistic_prose()
        self.assertIn("never a self-edit", prose)
        self.assertIn("does not rewrite its own lens list", prose)
        self.assertIn("ingest-learnings", prose)
        self.assertIn("creates no lifecycle finding", self.skill)

    def test_holistic_output_lands_in_the_existing_report_sections(self) -> None:
        prose = self.holistic_prose()
        self.assertIn("## Lens results", prose)
        self.assertIn("## Candidate learning entries", prose)
        self.assertNotIn("\n## Holistic", self.skill)
        lens_table = self.skill[
            self.skill.index("| Lens | Result") : self.skill.index(
                "## Repetition verdicts"
            )
        ]
        self.assertIn("| holistic pass |", lens_table)


def guard_failure_section(skill_text: str) -> str:
    """`IMPL-7`'s classification lens, from its heading to the next one."""
    start = skill_text.index("### Guard failure classification")
    rest = skill_text[start:]
    return rest[: rest.index("### Validated emission barrier")]


def guard_failure_defects(skill_text: str) -> list[str]:
    """`IMPL-7`: three classes with their shapes, the residue arm, the reach statement.

    Collapsed to one line first: a Markdown soft wrap inside a checked phrase is
    not a difference, and several of these phrases straddle a wrap in the file.
    """
    section = " ".join(guard_failure_section(skill_text).split())
    defects: list[str] = []
    classes = {
        "uncovered subject": "the gate certifying an artifact never executes the rules",
        "instance-wise enforcement of a population-wide property": (
            "one member of a population was fixed"
        ),
        "a reading invariant under the property it names": (
            "the check returns the same verdict whether"
        ),
    }
    lowered = section.lower()
    for name, shape in classes.items():
        if name not in lowered:
            defects.append(f"no longer names the {name!r} class")
        if shape not in section:
            defects.append(f"no longer states the identifying shape of {name!r}")
    if "unclassified" not in section or "never forced into one of them" not in section:
        defects.append("no longer states a residue arm for an unmatched failure")
    if (
        "structurally cannot" not in section
        or "no mutation probe run inside that module can find a routing hole"
        not in section
    ):
        defects.append(
            "no longer states which class the existing falsifiability discipline "
            "cannot reach, and why"
        )
    return defects


def register_priority_defects(skill_text: str) -> list[str]:
    """`operator-findings-20260904-1408-failure-register#OP-01` / `IMPL-1`.

    The lens reads the continuous-mode failure register as its primary source,
    falls back to bounded transcript/workflow-journal/gate-log search only for
    a run that predates the register (or never had one), names which run it is
    reconstructing in that fallback case, and never reports an absent register
    as zero observed failures.
    """
    section = " ".join(guard_failure_section(skill_text).split())
    lowered = section.lower()
    defects: list[str] = []
    if "the register is the source" not in lowered:
        defects.append("no longer names the failure register as the lens's source")
    if "is the fallback, used only for a run that predates" not in lowered:
        defects.append(
            "no longer states that transcript search is a fallback for a run "
            "that predates the register"
        )
    if "the lens names which run it is reconstructing" not in lowered:
        defects.append(
            "no longer states that a transcript fallback must name which run "
            "it reconstructs"
        )
    if "is never reported as zero guard failures" not in lowered:
        defects.append(
            "no longer states that an absent register is never reported as "
            "zero failures"
        )
    return defects


class GuardFailureClassificationContractTests(unittest.TestCase):
    """`IMPL-7` / `…-1133#OP-02`: the three classes, the residue arm, the reach statement.

    Real material for this lens exists in this session's own evidence rather
    than an invented example, and the register a later guide adds must be
    consumable without redesigning this lens — it is read as one more source
    of observed failures, not as a new contract.
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = SKILL.read_text(encoding="utf-8")

    def test_the_classification_section_is_complete(self) -> None:
        self.assertEqual([], guard_failure_defects(self.skill))

    def test_removing_any_one_of_the_five_is_caught_by_name(self) -> None:
        removals = {
            "uncovered subject": (
                "**Uncovered subject** — the gate certifying an artifact "
                "never executes the rules governing it",
                "**Some other class** — a gate that behaves oddly",
            ),
            "population-wide": (
                "one member of a population was fixed",
                "one member of a population was renamed",
            ),
            "reading invariant under the property it names": (
                "the check returns the same verdict whether",
                "the check returns a fresh verdict whenever",
            ),
            "residue arm for an unmatched failure": (
                "never forced into one of them",
                "always forced into one of the three",
            ),
            "cannot reach, and why": (
                "**structurally cannot** reach the first class",
                "reaches every class equally",
            ),
        }
        for name, (needle, replacement) in removals.items():
            with self.subTest(output=name):
                mutated = self.skill.replace(needle, replacement, 1)
                self.assertNotEqual(mutated, self.skill, "the mutation did not apply")
                defects = guard_failure_defects(mutated)
                self.assertTrue(any(name in defect for defect in defects), defects)

    def test_the_lens_records_which_class_the_sessions_own_fixes_belong_to(
        self,
    ) -> None:
        section = guard_failure_section(self.skill)
        self.assertIn("Record which class the session's own fixes belong to", section)
        self.assertIn("itself an instance of the second class", section)

    def test_no_census_over_stated_rules(self) -> None:
        section = " ".join(guard_failure_section(self.skill).split())
        self.assertIn("never the population of stated rules", section)
        self.assertIn("no ratio of rules-with-guards to rules-stated", section)
        self.assertNotIn("percentage of rules", section)

    def test_the_lens_mints_no_lifecycle_identity(self) -> None:
        section = guard_failure_section(self.skill)
        self.assertIn("emits no lifecycle finding, Handoff, or closure", section)

    def test_the_lens_can_consume_a_later_failure_register_without_redesign(
        self,
    ) -> None:
        section = " ".join(guard_failure_section(self.skill).split())
        self.assertIn("a run's own durable failure register", section)
        self.assertIn("with no redesign owed to this lens", section)


class RegisterAsClassificationInputTests(unittest.TestCase):
    """IMPL-1: the register is the lens's input; transcript is the fallback for a run
    that predates it, named as such rather than silently substituted."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = SKILL.read_text(encoding="utf-8")

    def test_the_register_is_named_as_the_lenss_primary_source(self) -> None:
        self.assertEqual([], register_priority_defects(self.skill))

    def test_removing_the_source_or_fallback_citation_is_caught_by_name(self) -> None:
        removals = {
            "names the failure register as the lens's source": (
                "The register is the source",
                "The register is one option",
            ),
            "transcript search is a fallback for a run that predates the register": (
                "is the fallback, used only for a run that predates",
                "is available any time, regardless of the run's age",
            ),
            "a transcript fallback must name which run it reconstructs": (
                "the lens names which run it is reconstructing",
                "the lens does not need to say which run it is reconstructing",
            ),
            "an absent register is never reported as zero failures": (
                "is never reported as zero guard failures",
                "is reported as zero guard failures",
            ),
        }
        for name, (needle, replacement) in removals.items():
            with self.subTest(output=name):
                mutated = self.skill.replace(needle, replacement, 1)
                self.assertNotEqual(mutated, self.skill, "the mutation did not apply")
                defects = register_priority_defects(mutated)
                self.assertTrue(any(name in defect for defect in defects), defects)


class PublishedObservableAnchorTests(unittest.TestCase):
    """IV-22: the IMPL-12 observable survives a heading rename, and a rename is still seen.

    Two obligations that pull in opposite directions and therefore need two mechanisms.
    The reader must keep returning a comparable number across a rewording, so it anchors on
    `lens_section_metrics` and locates the section structurally. A rename must nonetheless
    be visible to somebody, so `test_the_located_lens_heading_is_the_pinned_one` pins the
    exact heading — that is the assertion commit `09cab31` should have turned red instead of
    rewriting.
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = SKILL.read_text(encoding="utf-8")

    def test_the_published_reader_symbol_is_exported_and_returns_integers(self) -> None:
        # Renaming the symbol reddens here: the published `Read how` imports this exact
        # name, so a rename would make the observable unreadable the way the heading did.
        reader = globals().get(READER_SYMBOL)
        self.assertTrue(
            callable(reader),
            f"the IMPL-12 reader imports {READER_SYMBOL!r}; this module no longer exports it",
        )
        assert reader is not None
        reading = reader()
        self.assertEqual({"lenses", "launch_rung_vocabulary"}, set(reading))
        for key, value in reading.items():
            with self.subTest(key=key):
                self.assertIsInstance(value, int)
        # Non-vacuity in both directions: the slice really holds the numbered lenses, and
        # the launch-rung vocabulary the finding was emitted about is present.
        self.assertEqual(
            reading["lenses"],
            len(LENS_ITEM_RE.findall(self.skill)),
            "the located section must hold every numbered lens",
        )
        self.assertGreater(reading["launch_rung_vocabulary"], 0)

    def test_a_renamed_heading_leaves_the_reading_unchanged(self) -> None:
        # The heading to replace is located, never restated: an in-tree rename probe must
        # not invalidate this test's own fixture, which is the failure mode IV-22 names.
        renamed = self.skill.replace(
            lens_section_heading(self.skill),
            "## A differently worded set of lenses",
            1,
        )
        self.assertNotEqual(renamed, self.skill, "the rename probe changed nothing")
        self.assertEqual(lens_section_metrics(), lens_section_metrics(renamed))

    def test_the_located_lens_heading_is_the_pinned_one(self) -> None:
        self.assertEqual(PINNED_LENS_SECTION_HEADING, lens_section_heading(self.skill))

    def test_the_lens_heading_keeps_the_prefix_published_readers_slice_on(self) -> None:
        # IMPL-12 DoD 2. `PINNED_LENS_SECTION_HEADING` above pins the whole heading, so it
        # reddens on any rewording — including one that keeps the prefix — and goes green
        # again the moment someone updates the constant, which is exactly what `09cab31`
        # did. This asserts the half that may never be updated away: the literal bytes the
        # immutable published readers index on. Both halves are measured here, so a reader
        # that raises cannot pass by asserting only on the heading text.
        self.assertTrue(
            lens_section_heading(self.skill).startswith(
                PUBLISHED_READER_HEADING_PREFIX
            ),
            "the immutable published readers slice on "
            f"{PUBLISHED_READER_HEADING_PREFIX!r}; the heading no longer starts with it",
        )
        sliced = self.skill[
            self.skill.index(PUBLISHED_READER_HEADING_PREFIX) : self.skill.index(
                "### Validated emission barrier"
            )
        ]
        self.assertEqual(
            len(LENS_ITEM_RE.findall(sliced)),
            lens_section_metrics()["lenses"],
            "the published literal slice and the re-anchored reader disagree",
        )
        self.assertGreater(len(LAUNCH_RUNG_VOCABULARY_RE.findall(sliced)), 0)


if __name__ == "__main__":
    unittest.main()
