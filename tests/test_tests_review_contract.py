"""Installation and boundary contract for the `tests-review` skill.

`IMPL-66` lands the skill, its single un-numbered areas reference, and its
registration. `IMPL-67` through `IMPL-71` fill the four stub subjects and add
their own classes here, so this module is the one home for everything asserted
about this skill.

Every check below is written as a pure function over text, and each is exercised
**twice**: once against the live file, and once against a deliberately mutated
copy that must make it fail. A repository whose published gate measures whether a
line executed, never whether anything would notice if it stopped working, earns
nothing from an assertion that cannot fail — so the mutation half is the point,
and the live half alone would not be a gate.
"""

from __future__ import annotations

import glob
import os
import re
import statistics
import unittest
from pathlib import Path

from tools import skill_payload_budget

ROOT = Path(__file__).resolve().parents[1]
SKILL_PATH = ROOT / "tests-review" / "SKILL.md"
AREAS_PATH = ROOT / "references" / "tests-review-areas.md"
SEVERITY_MAPPING = ROOT / "references" / "severity-mapping.md"
CODE_REVIEW_AREAS_PATH = ROOT / "references" / "review-areas.md"
START_IMPL_SKILL_PATH = ROOT / "start-impl" / "SKILL.md"

# The mechanism this skill must stay outside of, copied from the two constants
# `tests/test_skill_behaviour.py` derives its review-area families from. A
# `Defaults to all N areas` frontmatter on a `{family}-review` name is what makes
# a skill a split-file family and imposes contiguous 1..N headings across
# `references/{family}-review-areas-{NN}-{NN}.md`. `pragmatic-review` escapes it
# the same way, and this skill follows that pattern deliberately.
FRONTMATTER_AREA_COUNT = re.compile(r"Defaults to all (\d+) areas")
SPLIT_FILE_GLOB = "references/tests-review-areas-*.md"

OWNERSHIP_SENTENCE = (
    "Code review asks whether the implementation is sound; tests review asks "
    "whether the suite tells the truth and what it costs to hear it; removal "
    "proposals belong to `/pragmatic-review`."
)

REPORT_PATH_TEMPLATE = "docs/audits/tests-review-report-v{N}.md"

# The three severity spellings the Findings template actually emits. The row in
# `references/severity-mapping.md` claims exactly these, and claiming one the
# skill never writes is the defect `SeverityMappingAccuracyTests` sweeps for.
SEVERITY_SPELLINGS = ("critical", "medium", "low")

INVENTORY_DOCUMENTS = {
    "README.md": "## Skills",
    "AGENTS.md": "## Skills",
    "CLAUDE.md": "## Skill map",
}


def collapse(text: str) -> str:
    """One line, single-spaced — a Markdown soft wrap is not a difference."""
    return " ".join(text.split())


def frontmatter(text: str) -> str:
    """The YAML block between the opening and closing `---`, or `""`."""
    if not text.startswith("---\n"):
        return ""
    return text.split("---\n", 2)[1]


def ownership_boundary_defects(skill_text: str) -> list[str]:
    """The scope sentence `IMPL-66` requires, and the skill it defers to."""
    defects: list[str] = []
    body = collapse(skill_text)
    if OWNERSHIP_SENTENCE not in body:
        defects.append(
            "tests-review/SKILL.md no longer states the ownership-boundary "
            "sentence verbatim; it is what settles every scope question this "
            "skill meets and it is asserted, not decorative"
        )
    if "/pragmatic-review" not in body:
        defects.append(
            "the ownership boundary never names /pragmatic-review as the owner "
            "of removal proposals"
        )
    return defects


def area_count_defects(skill_text: str) -> list[str]:
    """This skill must never claim a frontmatter area count.

    Claiming one puts it in `ReviewAreaSplitCompletenessTests.multi_area` — the
    intersection of the `^([a-z]+)-review$` name shape with this phrase — and
    from there it owes `references/tests-review-areas-{NN}-{NN}.md` split files
    it deliberately does not have.
    """
    match = FRONTMATTER_AREA_COUNT.search(frontmatter(skill_text))
    if match is None:
        return []
    return [
        f"tests-review/SKILL.md's frontmatter claims {match.group(0)!r}, which "
        "pulls it into the split-file family mechanism and obliges "
        "references/tests-review-areas-{NN}-{NN}.md files this skill has none of"
    ]


def severity_row_defects(mapping_text: str, skill_text: str) -> list[str]:
    """Every spelling the mapping row claims must be one the skill emits."""
    rows = [
        line for line in mapping_text.splitlines() if line.startswith("| tests-review ")
    ]
    if len(rows) != 1:
        return [
            "references/severity-mapping.md carries "
            f"{len(rows)} tests-review rows; it needs exactly one"
        ]
    row = rows[0]

    # Whole words only. A substring test would read `low` out of `follow` and
    # `below`, so every spelling would look emitted no matter what the Findings
    # template said — the assertion would be dead while staying green.
    def emits(spelling: str, text: str) -> bool:
        return re.search(rf"\b{re.escape(spelling)}\b", text) is not None

    return [
        f"the severity-mapping row claims {spelling!r}, which "
        "tests-review/SKILL.md never emits"
        for spelling in SEVERITY_SPELLINGS
        if emits(spelling, row) and not emits(spelling, skill_text)
    ]


class InstallationTests(unittest.TestCase):
    """The skill is discovered, wired, and outside the family mechanism."""

    def test_the_skill_is_a_discovered_skill_with_its_references_symlink(
        self,
    ) -> None:
        """`#OP-07`'s own reader, plus the symlink `CLAUDE.md` requires.

        The count is deliberately not pinned to 30. The reader printing
        `30 True` is this round's recorded value, but a later skill legitimately
        moves the number while leaving this contract untouched; the membership
        half is the durable claim, and `tests/test_version_consistency.py`
        already sweeps the inventory documents for drift.
        """
        discovered = sorted(
            os.path.dirname(path) for path in glob.glob("*/SKILL.md", root_dir=ROOT)
        )
        self.assertIn("tests-review", discovered)

        link = ROOT / "tests-review" / "references"
        self.assertTrue(link.is_symlink(), f"{link} must be a symlink")
        self.assertEqual("../references", os.readlink(link))
        self.assertEqual((ROOT / "references").resolve(), link.resolve())

    def test_the_areas_file_is_one_unsuffixed_file(self) -> None:
        self.assertTrue(AREAS_PATH.is_file())
        self.assertEqual(
            [],
            sorted(glob.glob(SPLIT_FILE_GLOB, root_dir=ROOT)),
            "tests-review's checklist is one un-numbered file; a "
            "references/tests-review-areas-NN-NN.md name pulls it into "
            "review_area_families() and imposes contiguity and range rules",
        )

    def test_the_skill_is_named_in_every_inventory_document(self) -> None:
        for document, heading in INVENTORY_DOCUMENTS.items():
            with self.subTest(document=document):
                text = (ROOT / document).read_text(encoding="utf-8")
                self.assertIn(heading, text)
                self.assertIn("tests-review", text)

    def test_the_skill_payload_is_under_target_with_no_exemption(self) -> None:
        size = SKILL_PATH.stat().st_size
        self.assertLessEqual(size, skill_payload_budget.TARGET_BYTES, f"{size} B")
        self.assertNotIn("tests-review", skill_payload_budget.TARGET_EXEMPTIONS)


class BoundaryTests(unittest.TestCase):
    """The scope sentence, the area-count trap, and the severity row."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = SKILL_PATH.read_text(encoding="utf-8")
        cls.mapping = SEVERITY_MAPPING.read_text(encoding="utf-8")

    def test_the_ownership_boundary_sentence_is_stated(self) -> None:
        self.assertEqual([], ownership_boundary_defects(self.skill))

    def test_deleting_the_ownership_sentence_is_caught(self) -> None:
        """The assertion above is alive: remove the sentence and it fails."""
        mutated = collapse(self.skill).replace(OWNERSHIP_SENTENCE, "")
        self.assertNotEqual([], ownership_boundary_defects(mutated))

    def test_the_frontmatter_claims_no_area_count(self) -> None:
        self.assertEqual([], area_count_defects(self.skill))

    def test_adding_an_area_count_to_the_frontmatter_is_caught(self) -> None:
        """`Defaults to all 5 areas` is the exact phrase that would trap it."""
        mutated = self.skill.replace(
            "Optional argument: the exact path of the target",
            "Defaults to all 5 areas. Optional argument: the exact path of the target",
            1,
        )
        self.assertNotEqual(mutated, self.skill, "the mutation did not apply")
        defects = area_count_defects(mutated)
        self.assertNotEqual([], defects)
        self.assertIn("split-file family mechanism", defects[0])

    def test_the_severity_row_claims_only_spellings_the_skill_emits(self) -> None:
        self.assertEqual([], severity_row_defects(self.mapping, self.skill))

    def test_a_row_claiming_an_unemitted_spelling_is_caught(self) -> None:
        """Alive in both directions: drop a spelling, and the row is stale."""
        for spelling in SEVERITY_SPELLINGS:
            with self.subTest(spelling=spelling):
                stripped = re.sub(rf"\b{spelling}\b", "unrated", self.skill)
                self.assertNotEqual(stripped, self.skill, "the mutation did not apply")
                defects = severity_row_defects(self.mapping, stripped)
                self.assertNotEqual([], defects)
                self.assertIn(spelling, defects[0])

    def test_the_findings_template_emits_each_claimed_spelling_as_a_cell(
        self,
    ) -> None:
        """Not merely present in prose — written in a `| … |` severity cell."""
        for spelling in SEVERITY_SPELLINGS:
            with self.subTest(spelling=spelling):
                self.assertIn(f"| {spelling} |", self.skill)


class TargetRootingTests(unittest.TestCase):
    """The report belongs to the reviewed repository, never to this toolkit."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = SKILL_PATH.read_text(encoding="utf-8")

    def test_the_report_path_is_the_registered_template(self) -> None:
        self.assertIn(REPORT_PATH_TEMPLATE, self.skill)

    def test_the_skill_roots_its_report_in_the_target_repository(self) -> None:
        body = collapse(self.skill)
        self.assertIn("**inside the target repository**", body)
        self.assertIn("resolved against the target", body)
        self.assertIn(
            "never against this toolkit's own checkout",
            body,
            "the skill must say plainly that the report is not written here",
        )


# The three contract files `#OP-09` and `#OP-10` measure, and the two readers
# copied verbatim from those findings' `Read how` cells. The patterns live here
# so each assertion runs the reader the finding is closed against rather than a
# proxy of it.
CONTRACT_FILES = (
    "references/quality-feedback-loop.md",
    "references/review-areas.md",
    "references/worker-execution-protocol.md",
)
DURATION_READER = re.compile(
    r"(median|mean\b|percentile|p90|p80|per-test (?:duration|time)|distribution)",
    re.I,
)

# `IMPL-6` / `…-1133#OP-01`: the exact default path and flag `IMPL-5` gave
# `tools/concurrent_test_run.py`'s persisted timing record, and the measured
# contention spread that is the reason a duration is never read alone. Copied
# here so the assertion below runs against the same literal the subject must
# name, not a paraphrase of it.
PERSISTED_TIMING_LOG_PATH = (
    "${XDG_STATE_HOME:-$HOME/.local/state}/plumbrule/gate-timings.jsonl"
)
PERSISTED_TIMING_LOG_FLAG = "--timing-log"
CONTENTION_SPREAD = "292.3, 158.8, 101.5 and 111.5 seconds"
REPRODUCIBILITY_READER = re.compile(
    r"(another machine|different (?:machine|host)|across hosts|reproducib\w+"
    r"|toolchain pin|\.nvmrc|packageManager)",
    re.I,
)
FLAKE_READER = re.compile(r"\bflak(?:y|iness|e)\b", re.I)
LANE_READER = re.compile(r"\blane\b", re.I)

# `#OP-02`'s own `Read how`, split into its two halves so the assertion runs the
# reader the finding is closed against rather than a paraphrase of it. The
# subject-heading count is the same `^### \d+\.` the finding counted at `5`.
SUBJECT_HEADING = re.compile(r"(?m)^### \d+\.")
GATE_SCOPE_READER = re.compile(r"gate[- ]scope", re.I)
NARROW_TO_STAGED_READER = re.compile(r"narrow[^.]{0,40}staged", re.I)

# The identifiers this subject may not impose on a repository the toolkit did not
# write. `#OP-02` asks for a reading derived from the target's own declaration; a
# subject naming this repository's own table, environment variables or modules
# would be that derivation replaced by an import.
TOOLKIT_ONLY_IDENTIFIERS = (
    "GATE_COMMANDS",
    "LIFECYCLE_GATE_",
    "GATE_SCOPE",
    "tests.test_",
    "tests/test_",
    "lifecycle_gate_dispatch",
    "gate_scope",
)


def surface_files() -> list[str]:
    """The reference and skill surface both `#OP-08` and `#OP-11` read."""
    return sorted(
        glob.glob("references/*.md", root_dir=ROOT)
        + glob.glob("*/SKILL.md", root_dir=ROOT)
    )


def subject(areas_text: str, heading_prefix: str) -> str:
    """One `### n.` subject of the areas file, collapsed and unemphasised.

    Emphasis markers are stripped so an assertion matches the claim rather than
    the bolding around it: rewording `**flaky**` to `flaky` changes nothing the
    section states, and a matcher that broke on it would be pinned to typography
    instead of to meaning.
    """
    for block in re.split(r"^### ", areas_text, flags=re.M):
        if block.startswith(heading_prefix):
            return collapse(block).replace("**", "").replace("`", "")
    return ""


def flake_lens_defects(areas_text: str) -> list[str]:
    """`#OP-08`: definition, detection scope, verdict, evidence, non-detection."""
    section = subject(areas_text, "2. Flakiness")
    if not section:
        return ["references/tests-review-areas.md has no `### 2. Flakiness` subject"]

    defects: list[str] = [
        f"the flakiness subject has no labelled {part.rstrip('.')!r} part; "
        "the lens must produce all three of a definition, a detection "
        "method and a remedy"
        for part in ("Definition.", "Detection method.", "Remedy.")
        if part not in section
    ]
    if not (
        re.search(r"unchanged\s+tree", section, re.I)
        and re.search(r"no code change", section, re.I)
    ):
        defects.append(
            "the definition drops the unchanged-tree precondition, so two "
            "outcomes measured across a tracked-file change would read as flaky"
        )
    if not (
        "set of tests that went red" in section
        and "re-run exactly that set" in section
        and "nothing else" in section
        and re.search(r"green test is never re-run", section, re.I)
    ):
        defects.append(
            "the detection method no longer restricts the rerun to the red set, "
            "which is the cost boundary this lens may not cross"
        )
    if not re.search(r"flaky,?\s*never reported fixed", section, re.I):
        defects.append(
            "the verdict no longer states that a rerun pass with no code change "
            "in between is flaky rather than fixed"
        )
    if not (
        re.search(r"CI history unreachable", section, re.I)
        and re.search(r"never a precondition", section, re.I)
    ):
        defects.append(
            "unreachable CI history has no named non-measurement outcome, or CI "
            "history has become a precondition of the verdict"
        )
    if "cannot re-run a single test by identity" not in section:
        defects.append(
            "a runner that cannot re-run one test by identity has no named "
            "non-detectability outcome"
        )
    return defects


def duration_lens_defects(areas_text: str) -> list[str]:
    """`#OP-09`: the six outputs, and the refusal to invent a figure."""
    section = subject(areas_text, "3. Per-test economics")
    if not section:
        return [
            "references/tests-review-areas.md has no "
            "`### 3. Per-test economics` subject"
        ]

    defects: list[str] = []
    outputs = {
        "mean": r"\bmean\b",
        "median": r"\bmedian\b",
        "deviants": r"\bdeviants?\b",
        "hangs and waits": r"hang or wait",
        "definitionally slow tests": r"slow by construction",
        "the 80% and 90% wall-clock sets": r"80% of total wall clock.*?90%",
    }
    for name, pattern in outputs.items():
        if re.search(pattern, section, re.I) is None:
            defects.append(
                f"the per-test economics subject no longer names {name!r} as an "
                "output; all six are required"
            )
    if not (
        re.search(r"unmeasurab\w+", section, re.I)
        and re.search(r"never estimates", section, re.I)
        and re.search(r"never extrapolates", section, re.I)
    ):
        defects.append(
            "the non-measurement rule is gone: an absent per-test duration source "
            "must produce a named unmeasurability, never an estimate"
        )
    if re.search(r"division-by-count is refused", section, re.I) is None:
        defects.append(
            "dividing a module total by that module's test count is no longer "
            "refused by name, so a manufactured distribution would pass"
        )
    if PERSISTED_TIMING_LOG_PATH not in section:
        defects.append(
            "the per-test economics subject no longer names the persisted "
            "record's exact default path"
        )
    if PERSISTED_TIMING_LOG_FLAG not in section:
        defects.append(
            "the per-test economics subject no longer names the flag that "
            "writes the persisted timing record"
        )
    if re.search(r"contention indicator", section, re.I) is None:
        defects.append(
            "the per-test economics subject no longer reads cost against a "
            "contention indicator, so a bare duration would pass as a reading"
        )
    if re.search(r"never\s+against wall clock alone", section, re.I) is None:
        defects.append(
            "the per-test economics subject no longer says a duration is read "
            "against the contention indicator rather than against wall clock alone"
        )
    if CONTENTION_SPREAD not in section:
        defects.append(
            "the per-test economics subject drops the measured contention "
            "spread that justifies reading a duration beside an indicator "
            "rather than alone"
        )
    if re.search(r"no such record exists", section, re.I) is None:
        defects.append(
            "the per-test economics subject has no named fallback for an "
            "absent persisted record"
        )
    return defects


def reproducibility_lens_defects(areas_text: str) -> list[str]:
    """`#OP-10`: three checks, named drift sources, and the excluded scope."""
    section = subject(areas_text, "4. Host reproducibility")
    if not section:
        return [
            "references/tests-review-areas.md has no "
            "`### 4. Host reproducibility` subject"
        ]

    defects: list[str] = []
    checks = {
        "pinned rather than floored": r"pinned to an exact version, not floored",
        "the lockfile is actually used": r"honours the lockfile",
        "CI image and local toolchain agree": r"CI definition selects against",
    }
    for name, pattern in checks.items():
        if re.search(pattern, section, re.I) is None:
            defects.append(
                f"the host-reproducibility subject no longer performs the "
                f"{name!r} check"
            )
    if re.search(r"no CI at all.{0,120}?not applicable", section, re.I) is None:
        defects.append(
            "a target repository with no CI has no named not-applicable branch, "
            "so the CI-versus-local check would silently pass"
        )
    if (
        re.search(r"named drift sources", section, re.I) is None
        or re.search(r"with the file and line", section, re.I) is None
    ):
        defects.append(
            "drift sources are no longer required to be named individually with "
            "their location; a summary verdict is not a reading"
        )
    defects.extend(
        f"{excluded!r} is no longer stated as out of scope, so a lens run "
        "could propose a sandboxing remedy this subject refuses"
        for excluded in ("Network denial", "timezone", "locale")
        if re.search(rf"\b{excluded}\b", section, re.I) is None
    )
    return defects


def lane_lens_defects(areas_text: str) -> list[str]:
    """`#OP-11`: the two gaps reported apart, the refusal, and the boundary."""
    section = subject(areas_text, "5. Lane assignment")
    if not section:
        return [
            "references/tests-review-areas.md has no `### 5. Lane assignment` subject"
        ]

    defects: list[str] = []
    if (
        re.search(r"undeclared set", section, re.I) is None
        or re.search(r"every test that no declared lane claims", section, re.I) is None
    ):
        defects.append(
            "the lane subject no longer outputs the undeclared set — every test "
            "that no declared lane claims"
        )
    if (
        re.search(r"Documentation:", section) is None
        or re.search(r"never one collapsed verdict", section, re.I) is None
    ):
        defects.append(
            "the documentation reading is gone or has been collapsed into the "
            "assignment reading; they are two separate gaps"
        )
    if not (
        re.search(r"no lane taxonomy and no runtime threshold of its own", section)
        and re.search(r"never imposes", section, re.I)
    ):
        defects.append(
            "the refusal is gone: this lens ships no lane taxonomy and no "
            "threshold into a repository the toolkit did not write"
        )
    if re.search(r"does not implement this toolkit's own gate depths", section) is None:
        defects.append(
            "the boundary to this repository's own gate depths and to plan-time "
            "lane discovery is no longer stated"
        )
    return defects


def lane_vocabulary_defects(areas_text: str) -> list[str]:
    """`tier` may appear only in the sentence reserving its two meanings.

    Derived from the file's own text rather than from a pinned sentence: the
    reserving sentence is located by what it claims, and every other occurrence
    of the word — in any subject, in any wording — is a third meaning being
    minted, and is reported with its line.
    """
    reserving = re.compile(r"tier[^.]*two existing meanings", re.I)
    defects: list[str] = []
    for number, line in enumerate(areas_text.splitlines(), start=1):
        if re.search(r"tier", line, re.I) is None or reserving.search(line):
            continue
        defects.append(
            f"references/tests-review-areas.md:{number} uses 'tier' outside the "
            f"sentence reserving its two existing meanings: {line.strip()!r}"
        )
    return defects


def gate_scope_lens_defects(areas_text: str) -> list[str]:
    """`#OP-02`: a derived gate set, two readings apart, and the refusal.

    Every check below is a property of the *subject*, never of this repository's
    current gate table: the six sibling cards of this card's own guide move that
    table, and an assertion that counted today's unnarrowed gates would go
    vacuous the moment they landed while still reading green.
    """
    section = subject(areas_text, "6. Gate scope")
    if not section:
        return ["references/tests-review-areas.md has no `### 6. Gate scope` subject"]

    defects: list[str] = []
    if (
        re.search(
            r"Derive the gate set from the target repository's own declaration",
            section,
        )
        is None
    ):
        defects.append(
            "the gate-scope subject no longer states the derivation: the gate set "
            "must come from the target repository's own declaration of what each "
            "gate runs, in that repository's own names"
        )
    if (
        re.search(
            r"hand-written list of module names is the answer this subject "
            r"exists to refuse",
            section,
            re.I,
        )
        is None
    ):
        defects.append(
            "the refusal of a listed reading is gone, so a hand-written list of "
            "module names would pass as the reading — and a listed set is correct "
            "only for the gates that existed when someone typed it"
        )
    if (
        re.search(
            r"unnarrowed set: every declared gate whose module runs whole",
            section,
            re.I,
        )
        is None
        or re.search(
            r"with the number of tests each of those modules runs", section, re.I
        )
        is None
    ):
        defects.append(
            "the unnarrowed set is no longer an output, or no longer carries the "
            "number of tests each of those modules runs"
        )
    if (
        re.search(r"declared on the test itself", section) is None
        or re.search(r"\binferred\b", section, re.I) is None
    ):
        defects.append(
            "the narrowing mechanism is no longer read as declared-per-test "
            "versus inferred, so a membership that silently reclassifies on a "
            "rename would be reported as a mechanism that holds"
        )
    if (
        re.search(r"never collapsed", section, re.I) is None
        or re.search(r"one collapsed verdict answers neither", section, re.I) is None
    ):
        defects.append(
            "the two readings have been collapsed into one verdict; they answer "
            "different questions and are reported separately"
        )
    if (
        re.search(
            r"no narrowing mechanism, no scope vocabulary and no threshold of its own",
            section,
        )
        is None
    ):
        defects.append(
            "the refusal is gone: this lens ships no narrowing mechanism, no "
            "scope vocabulary and no threshold into a repository the toolkit did "
            "not write"
        )
    if (
        re.search(
            r"never proposes deleting a test to make a gate cheaper", section, re.I
        )
        is None
    ):
        defects.append(
            "deleting a test to make a gate cheaper is no longer refused by name, "
            "so this subject could emit /pragmatic-review's remedy as its own"
        )
    if (
        re.search(
            r"declares none yields N/A with the command that found none",
            section,
            re.I,
        )
        is None
    ):
        defects.append(
            "a target repository declaring no gates has no named non-measurement "
            "branch, so an absent declaration would read as an absent defect"
        )
    if (
        re.search(r"unnarrowed set is empty and the reason is stated", section, re.I)
        is None
    ):
        defects.append(
            "a repository whose gates certify the whole tree by design has no "
            "stated empty-set result, so a legitimate shape would read as a finding"
        )
    if (
        re.search(
            r"does not implement a narrowing mechanism for that repository", section
        )
        is None
    ):
        defects.append(
            "the boundary is gone: this subject reviews a target repository's "
            "declared gates and implements nothing for it"
        )
    return defects


class TestsReviewFlakeLensTests(unittest.TestCase):
    """`IMPL-67` / `#OP-08`: flakiness has a definition, a method, a remedy."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.areas = AREAS_PATH.read_text(encoding="utf-8")

    def test_the_flakiness_subject_is_complete(self) -> None:
        self.assertEqual([], flake_lens_defects(self.areas))

    def test_removing_any_of_the_three_parts_is_caught_by_name(self) -> None:
        for part in ("**Definition.**", "**Detection method.**", "**Remedy.**"):
            with self.subTest(part=part):
                mutated = self.areas.replace(part, "**Note.**", 1)
                self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
                defects = flake_lens_defects(mutated)
                self.assertNotEqual([], defects)
                self.assertIn(part.strip("*").rstrip("."), defects[0])

    def test_widening_the_rerun_to_the_whole_suite_is_caught(self) -> None:
        """The cost boundary is the operator's, and is not negotiable here."""
        mutated = re.sub(
            r"Take the \*\*set of tests that went red\*\*.*?readable against it\.",
            "Re-run the suite.",
            self.areas,
            count=1,
            flags=re.S,
        )
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = flake_lens_defects(mutated)
        self.assertTrue(any("red set" in defect for defect in defects), defects)

    def test_a_verdict_that_reads_as_fixed_is_caught(self) -> None:
        mutated = self.areas.replace(
            "is reported **flaky**, never reported fixed", "is reported fixed", 1
        )
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = flake_lens_defects(mutated)
        self.assertTrue(any("flaky rather than fixed" in d for d in defects), defects)

    def test_dropping_the_unchanged_tree_precondition_is_caught(self) -> None:
        mutated = re.sub(r"unchanged\s+tree", "tree", self.areas)
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = flake_lens_defects(mutated)
        self.assertTrue(any("unchanged-tree" in d for d in defects), defects)

    def test_the_reader_this_finding_closes_against_is_above_its_emission(
        self,
    ) -> None:
        """`#OP-08`'s own `Read how`, emitted at `1`, re-run over the tree."""
        count = sum(
            1
            for path in surface_files()
            for line in (ROOT / path).read_text(encoding="utf-8").splitlines()
            if FLAKE_READER.search(line) and "flake8" not in line
        )
        self.assertGreater(count, 1)


class TestsReviewDurationLensTests(unittest.TestCase):
    """`IMPL-68` / `#OP-09`: six outputs, or a named unmeasurability."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.areas = AREAS_PATH.read_text(encoding="utf-8")

    def test_each_named_contract_file_carries_the_distribution_vocabulary(
        self,
    ) -> None:
        for path in CONTRACT_FILES:
            with self.subTest(file=path):
                text = (ROOT / path).read_text(encoding="utf-8")
                self.assertNotEqual(
                    [],
                    DURATION_READER.findall(text),
                    f"{path} carries no per-test duration vocabulary; reverting "
                    "this one file alone empties its half of the #OP-09 reader",
                )

    def test_the_per_test_economics_subject_is_complete(self) -> None:
        self.assertEqual([], duration_lens_defects(self.areas))

    def test_removing_any_one_output_is_caught_by_name(self) -> None:
        removals = {
            "mean": ("The **mean** single-test duration", "The headline figure"),
            "median": ("The **median**", "The middle one"),
            "deviants": ("**deviants**", "outliers"),
            "hangs and waits": ("**hang or wait**", "block"),
            "definitionally slow tests": ("**slow by construction**", "**costly**"),
            "the 80% and 90% wall-clock sets": (
                "80% of total wall clock",
                "most of the wall clock",
            ),
        }
        for name, (needle, replacement) in removals.items():
            with self.subTest(output=name):
                mutated = self.areas.replace(needle, replacement, 1)
                self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
                defects = duration_lens_defects(mutated)
                self.assertTrue(any(name in defect for defect in defects), defects)

    def test_removing_the_estimation_refusal_is_caught(self) -> None:
        mutated = self.areas.replace("never estimates", "estimates", 1)
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = duration_lens_defects(mutated)
        self.assertTrue(any("non-measurement rule" in d for d in defects), defects)

    def test_removing_the_division_by_count_refusal_is_caught(self) -> None:
        mutated = self.areas.replace(
            "division-by-count is refused", "division-by-count is available", 1
        )
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = duration_lens_defects(mutated)
        self.assertTrue(any("module total" in d for d in defects), defects)

    def test_this_card_adds_no_timing_instrumentation_to_the_runner(self) -> None:
        """Reconciled for `IMPL-6`: the lens still selects nothing.

        `IMPL-5` did change this runner — it now persists a timing record —
        deliberately and on the operator's request, so the premise this test
        started from ("the lens does not change a runner") has moved. What
        survives is narrower and still load-bearing: the lens itself adds no
        *selection* behaviour, and the flag it must never introduce is the one
        `#OP-09`'s own reading named, `--durations`. The runner's actual added
        flag, `--timing-log`, is a persisted record the lens now reads rather
        than a runner change the lens caused.
        """
        runner = (ROOT / "tools" / "concurrent_test_run.py").read_text(encoding="utf-8")
        self.assertNotIn("--durations", runner)
        self.assertIn(
            PERSISTED_TIMING_LOG_FLAG,
            runner,
            "IMPL-5's own flag is gone from the runner this test reads",
        )
        self.assertIn(
            "adds no selection behaviour to a runner",
            self.areas,
            "the reconciled half — the lens adds no selection behaviour — is "
            "no longer stated in the subject text",
        )

    def test_removing_the_persisted_record_guidance_is_caught(self) -> None:
        removals = {
            "record's exact default path": (
                PERSISTED_TIMING_LOG_PATH,
                "wherever the runner happens to write it",
            ),
            "flag that writes the persisted timing record": (
                PERSISTED_TIMING_LOG_FLAG,
                "--write-timing",
            ),
            "against the contention indicator rather than against wall clock alone": (
                "never against wall clock alone",
                "against wall clock alone",
            ),
            "measured contention spread": (
                CONTENTION_SPREAD,
                "a range of durations",
            ),
            "no named fallback for an absent persisted record": (
                "no such record exists",
                "a record is always available",
            ),
        }
        for name, (needle, replacement) in removals.items():
            with self.subTest(output=name):
                mutated = self.areas.replace(needle, replacement, 1)
                self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
                defects = duration_lens_defects(mutated)
                self.assertTrue(any(name in defect for defect in defects), defects)


class TestsReviewHostReproducibilityLensTests(unittest.TestCase):
    """`IMPL-69` / `#OP-10`: three checks, named drift, excluded scope."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.areas = AREAS_PATH.read_text(encoding="utf-8")

    def test_each_named_contract_file_carries_the_reproducibility_vocabulary(
        self,
    ) -> None:
        for path in CONTRACT_FILES:
            with self.subTest(file=path):
                text = (ROOT / path).read_text(encoding="utf-8")
                self.assertNotEqual(
                    [],
                    REPRODUCIBILITY_READER.findall(text),
                    f"{path} carries no cross-host reproducibility vocabulary; "
                    "reverting this one file alone empties its half of the "
                    "#OP-10 reader",
                )

    def test_the_host_reproducibility_subject_is_complete(self) -> None:
        self.assertEqual([], reproducibility_lens_defects(self.areas))

    def test_accepting_a_floor_instead_of_an_exact_pin_is_caught(self) -> None:
        mutated = self.areas.replace("not floored at a minimum", "or floored", 1)
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = reproducibility_lens_defects(mutated)
        self.assertTrue(any("floored" in defect for defect in defects), defects)

    def test_checking_only_that_a_lockfile_exists_is_caught(self) -> None:
        mutated = self.areas.replace(
            "honours the lockfile", "sits beside the lockfile", 1
        )
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = reproducibility_lens_defects(mutated)
        self.assertTrue(any("lockfile" in defect for defect in defects), defects)

    def test_dropping_an_out_of_scope_exclusion_is_caught_by_name(self) -> None:
        for excluded, replacement in (
            ("Network denial", "Retry policy"),
            ("timezone", "clock skew"),
            ("locale", "encoding"),
        ):
            with self.subTest(excluded=excluded):
                mutated = re.sub(
                    rf"\b{excluded}\b", replacement, self.areas, flags=re.I
                )
                self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
                defects = reproducibility_lens_defects(mutated)
                self.assertTrue(
                    any(excluded.lower() in d.lower() for d in defects), defects
                )

    def test_dropping_the_no_ci_branch_is_caught(self) -> None:
        mutated = self.areas.replace("no CI at all", "no release process", 1)
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = reproducibility_lens_defects(mutated)
        self.assertTrue(any("not-applicable" in defect for defect in defects), defects)


class TestsReviewLaneLensTests(unittest.TestCase):
    """`IMPL-70` / `#OP-11`: declared lanes only, two gaps, one vocabulary."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.areas = AREAS_PATH.read_text(encoding="utf-8")

    def test_the_lane_subject_is_complete(self) -> None:
        self.assertEqual([], lane_lens_defects(self.areas))

    def test_removing_the_undeclared_set_output_is_caught(self) -> None:
        mutated = self.areas.replace("**undeclared set**", "**assignment**", 1)
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = lane_lens_defects(mutated)
        self.assertTrue(any("undeclared set" in defect for defect in defects), defects)

    def test_collapsing_the_two_gaps_into_one_verdict_is_caught(self) -> None:
        mutated = self.areas.replace(
            "never one collapsed\n  verdict", "as one verdict", 1
        )
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = lane_lens_defects(mutated)
        self.assertTrue(
            any("two separate gaps" in defect for defect in defects), defects
        )

    def test_removing_the_no_taxonomy_refusal_is_caught(self) -> None:
        mutated = self.areas.replace(
            "no lane taxonomy and no runtime threshold of its own",
            "a recommended lane taxonomy",
            1,
        )
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = lane_lens_defects(mutated)
        self.assertTrue(any("taxonomy" in defect for defect in defects), defects)

    def test_removing_the_chapter_one_boundary_is_caught(self) -> None:
        mutated = self.areas.replace(
            "does not\n  implement this toolkit's own gate depths", "also covers", 1
        )
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = lane_lens_defects(mutated)
        self.assertTrue(any("gate depths" in defect for defect in defects), defects)

    def test_tier_is_never_a_lane_synonym(self) -> None:
        self.assertEqual([], lane_vocabulary_defects(self.areas))

    def test_substituting_tier_for_lane_is_caught_with_its_line(self) -> None:
        mutated = self.areas.replace(
            "Report each test's assignment", "Report each test's tier assignment", 1
        )
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = lane_vocabulary_defects(mutated)
        self.assertNotEqual([], defects)
        self.assertIn("references/tests-review-areas.md:", defects[0])

    def test_the_reserving_sentence_alone_does_not_trip_the_vocabulary_check(
        self,
    ) -> None:
        """Alive without being a trap: the one licensed use stays licensed."""
        self.assertRegex(self.areas, r"tier[^.]*two existing meanings")
        self.assertEqual([], lane_vocabulary_defects(self.areas))

    def test_the_reader_this_finding_closes_against_is_above_its_emission(
        self,
    ) -> None:
        """`#OP-11`'s own `Read how`, emitted at `1`, re-run over the tree."""
        count = sum(
            len(LANE_READER.findall((ROOT / path).read_text(encoding="utf-8")))
            for path in surface_files()
        )
        self.assertGreater(count, 1)

    def test_this_card_leaves_the_delivery_skills_alone(self) -> None:
        """The two chapter-1 findings keep their own owners and their own files."""
        for skill in ("impl-guide", "start-impl"):
            with self.subTest(skill=skill):
                text = (ROOT / skill / "SKILL.md").read_text(encoding="utf-8")
                self.assertNotIn("tests-review-areas.md", text)


class TestsReviewGateScopeLensTests(unittest.TestCase):
    """`IMPL-9` / `#OP-02`: a gate subject whose reading is derived, not listed."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.areas = AREAS_PATH.read_text(encoding="utf-8")

    def test_the_gate_scope_subject_is_complete(self) -> None:
        self.assertEqual([], gate_scope_lens_defects(self.areas))

    def test_removing_the_derivation_is_caught(self) -> None:
        mutated = self.areas.replace(
            "**Derive the gate set from the target repository's own declaration.**",
            "**Read the gates.**",
            1,
        )
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = gate_scope_lens_defects(mutated)
        self.assertTrue(any("derivation" in defect for defect in defects), defects)

    def test_a_hand_written_module_list_as_the_reading_is_caught(self) -> None:
        """The one answer this subject exists to refuse must stay refused."""
        mutated = self.areas.replace(
            "**A hand-written list of module names is the answer this subject "
            "exists to refuse.**",
            "**Write the module each gate runs into a list here.**",
            1,
        )
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = gate_scope_lens_defects(mutated)
        self.assertTrue(any("listed" in defect for defect in defects), defects)

    def test_removing_the_unnarrowed_set_output_is_caught(self) -> None:
        mutated = self.areas.replace(
            "**unnarrowed set**: every", "**gate set**: every", 1
        )
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = gate_scope_lens_defects(mutated)
        self.assertTrue(any("unnarrowed set" in defect for defect in defects), defects)

    def test_dropping_the_declared_versus_inferred_reading_is_caught(self) -> None:
        mutated = self.areas.replace(
            "**declared on the\n  test itself**", "**present**", 1
        )
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = gate_scope_lens_defects(mutated)
        self.assertTrue(
            any("declared-per-test" in defect for defect in defects), defects
        )

    def test_collapsing_the_two_readings_into_one_verdict_is_caught(self) -> None:
        mutated = self.areas.replace("separately, never collapsed", "as one verdict", 1)
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = gate_scope_lens_defects(mutated)
        self.assertTrue(
            any("collapsed into one verdict" in defect for defect in defects), defects
        )

    def test_removing_the_no_mechanism_refusal_is_caught(self) -> None:
        mutated = self.areas.replace(
            "**no narrowing mechanism, no scope vocabulary and no threshold of\n  its own**",
            "**a recommended narrowing mechanism**",
            1,
        )
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = gate_scope_lens_defects(mutated)
        self.assertTrue(
            any("scope vocabulary" in defect for defect in defects), defects
        )

    def test_allowing_a_deletion_remedy_is_caught(self) -> None:
        mutated = self.areas.replace(
            "**never proposes deleting a test to make a gate\n  cheaper**",
            "**may propose deleting a test**",
            1,
        )
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = gate_scope_lens_defects(mutated)
        self.assertTrue(
            any("/pragmatic-review" in defect for defect in defects), defects
        )

    def test_dropping_the_no_declared_gates_branch_is_caught(self) -> None:
        mutated = self.areas.replace(
            "declares none yields `N/A` with the command that", "declares none has", 1
        )
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = gate_scope_lens_defects(mutated)
        self.assertTrue(
            any("non-measurement branch" in defect for defect in defects), defects
        )

    def test_dropping_the_whole_suite_by_design_branch_is_caught(self) -> None:
        mutated = self.areas.replace(
            "unnarrowed set is empty and the reason is stated",
            "every such gate is a finding",
            1,
        )
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = gate_scope_lens_defects(mutated)
        self.assertTrue(
            any("empty-set result" in defect for defect in defects), defects
        )

    def test_removing_the_boundary_is_caught(self) -> None:
        mutated = self.areas.replace(
            "It does not\n  implement a narrowing mechanism for that repository",
            "It implements one",
            1,
        )
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = gate_scope_lens_defects(mutated)
        self.assertTrue(
            any("boundary is gone" in defect for defect in defects), defects
        )

    def test_the_subject_imports_no_identifier_of_this_repository(self) -> None:
        """The lens reviews foreign repositories, so it ships none of our names.

        This is the assertion that stays true whatever `#OP-01`'s six modules do:
        it is about what the subject may require of a target, not about how many
        gates this repository currently runs whole.
        """
        section = subject(self.areas, "6. Gate scope")
        self.assertNotEqual("", section)
        for identifier in TOOLKIT_ONLY_IDENTIFIERS:
            with self.subTest(identifier=identifier):
                self.assertNotIn(identifier, section)

    def test_the_reader_this_finding_closes_against_is_above_its_emission(
        self,
    ) -> None:
        """`#OP-02`'s own `Read how`, emitted at 5 subjects and 0 scope hits."""
        self.assertEqual(6, len(SUBJECT_HEADING.findall(self.areas)))
        hits = len(GATE_SCOPE_READER.findall(self.areas)) + len(
            NARROW_TO_STAGED_READER.findall(self.areas)
        )
        self.assertGreater(hits, 0)

    def test_the_skill_counts_six_subjects_and_gives_the_new_one_a_verdict(
        self,
    ) -> None:
        skill = SKILL_PATH.read_text(encoding="utf-8")
        self.assertIn("the six subjects and the", collapse(skill))
        self.assertRegex(skill, r"(?m)^\| 6 \| Gate scope \|")
        self.assertEqual([], area_count_defects(skill))

    def test_the_new_subject_mints_no_third_meaning_for_tier(self) -> None:
        """Subject 5's live vocabulary rule reaches subject 6 as well."""
        self.assertEqual([], lane_vocabulary_defects(self.areas))


CONTAINING_SKILLS = ("extended-code-review", "latest-changes-review")

# The two keys `#OP-12`'s own `Read how` reads, expressed once so the live half
# and the mutation half cannot drift apart in what they mean by "reached".
OP_12_KEYS = {
    "areas_cited": "tests-review-areas",
    "skill_named": "/tests-review",
}

# The attach point `#OP-12` names in `latest-changes-review`: the diff-trigger row
# that must keep its existing areas rather than gaining a new one.
TESTS_TRIGGER_ROW = re.compile(
    r"^\|\s*Tests\s*\|\s*4 \(Tests\), 17 \(Quality Feedback Loop\)\s*\|\s*$",
    re.M,
)

OFF_BY_DEFAULT = "Tests pillar (optional, off by default)"

# The one sentence in each block that carries the citation, and the unconditional
# imperative it is mutated into: every condition marker the classifier reads is
# inside this span, so replacing it is what makes the read mandatory.
CITING_SENTENCE = re.compile(
    r"\*\*Tests pillar \(optional, off by default\):\*\*.*?ordinary `CR-nn` rows\.",
    re.S,
)
UNCONDITIONAL_READ = (
    "Read `references/tests-review-areas.md` (relative to this skill), apply its "
    "admission gate, and fold what survives into ordinary `CR-nn` rows."
)
LENS_OWNERSHIP = (
    "hand the whole question to `/tests-review`, which owns this lens and its report"
)
SINGLE_REPORT = (
    "This review still writes exactly one report and never a separate tests report"
)

# What a block that emitted its own report would have to name; asserted absent so
# the "one report" rule is measured against a path, not only against prose.
TESTS_REPORT_PATH = "docs/audits/tests-review-report"


def containing_skill_text(skill: str) -> str:
    return (ROOT / skill / "SKILL.md").read_text(encoding="utf-8")


def flatten(text: str) -> str:
    """Soft wraps are invisible to a reader, so they must be invisible here too."""
    return " ".join(text.split())


def op_12_reading(text: str) -> dict[str, bool]:
    """`#OP-12`'s own reader, as a pure function over one skill's text."""
    return {key: token in text for key, token in OP_12_KEYS.items()}


def lens_is_mandatory(text: str) -> bool:
    """True when the real classifier puts the areas file on the invocation path.

    The gate that decides this is `mandatory_references` in
    `tests/test_skill_behaviour.py`; a local re-implementation would pass while the
    live gate reddened, so this calls the real reader.
    """
    from tests.test_skill_behaviour import mandatory_references

    return "tests-review-areas.md" in mandatory_references(text)


class TestsLensContainmentTests(unittest.TestCase):
    """`IMPL-71`: both containing review skills reach the lens, conditionally."""

    def test_both_containing_skills_reach_the_tests_lens(self) -> None:
        """`#OP-12`'s reader returns `True` for both keys in both files."""
        for skill in CONTAINING_SKILLS:
            reading = op_12_reading(containing_skill_text(skill))
            for key, value in reading.items():
                with self.subTest(skill=skill, key=key):
                    self.assertTrue(
                        value,
                        f"{skill}/SKILL.md does not satisfy #OP-12 key {key!r} "
                        f"(looked for {OP_12_KEYS[key]!r})",
                    )

    def test_removing_either_citation_reddens_the_reader(self) -> None:
        """The mutation half: neither key passes on a text without the block."""
        for skill in CONTAINING_SKILLS:
            for key, token in OP_12_KEYS.items():
                with self.subTest(skill=skill, key=key):
                    mutated = containing_skill_text(skill).replace(token, "REMOVED")
                    self.assertFalse(op_12_reading(mutated)[key])

    def test_the_lens_stays_off_both_mandatory_paths(self) -> None:
        """A conditional citation keeps the areas file off the invocation path."""
        for skill in CONTAINING_SKILLS:
            with self.subTest(skill=skill):
                self.assertFalse(lens_is_mandatory(containing_skill_text(skill)))

    def test_an_unconditional_read_would_move_the_lens_onto_it(self) -> None:
        """The mutation half of conditionality, run through the live classifier."""
        for skill in CONTAINING_SKILLS:
            with self.subTest(skill=skill):
                text = containing_skill_text(skill)
                mutated = CITING_SENTENCE.sub(UNCONDITIONAL_READ, text, count=1)
                self.assertNotEqual(mutated, text, "the mutation did not apply")
                self.assertTrue(lens_is_mandatory(mutated))

    def test_each_block_states_optional_and_off_by_default(self) -> None:
        for skill in CONTAINING_SKILLS:
            with self.subTest(skill=skill):
                self.assertIn(OFF_BY_DEFAULT, flatten(containing_skill_text(skill)))

    def test_each_block_names_tests_review_as_the_owner_of_the_lens(self) -> None:
        for skill in CONTAINING_SKILLS:
            with self.subTest(skill=skill):
                self.assertIn(LENS_OWNERSHIP, flatten(containing_skill_text(skill)))

    def test_neither_skill_writes_a_second_report(self) -> None:
        """Findings fold into `CR-nn` rows; no tests report is emitted here."""
        for skill in CONTAINING_SKILLS:
            with self.subTest(skill=skill):
                text = flatten(containing_skill_text(skill))
                self.assertIn(SINGLE_REPORT, text)
                self.assertIn("ordinary `CR-nn` rows", text)
                self.assertNotIn(TESTS_REPORT_PATH, text)

    def test_an_instruction_to_emit_a_tests_report_reddens_that_rule(self) -> None:
        """The mutation half of the single-report rule."""
        for skill in CONTAINING_SKILLS:
            with self.subTest(skill=skill):
                mutated = flatten(containing_skill_text(skill)).replace(
                    SINGLE_REPORT,
                    f"Write the findings to {TESTS_REPORT_PATH}-v1.md",
                )
                self.assertNotIn(SINGLE_REPORT, mutated)
                self.assertIn(TESTS_REPORT_PATH, mutated)

    def test_the_delta_lens_is_scoped_to_added_and_edited_tests(self) -> None:
        text = flatten(containing_skill_text("latest-changes-review"))
        self.assertIn("added and edited tests", text)
        self.assertIn("in proportion to the size of the diff", text)

    def test_the_delta_attach_point_keeps_its_existing_areas(self) -> None:
        """The `Tests` diff-trigger row still maps to areas 4 and 17."""
        text = containing_skill_text("latest-changes-review")
        self.assertEqual(len(TESTS_TRIGGER_ROW.findall(text)), 1)

    def test_deleting_the_attach_point_reddens_that_assertion(self) -> None:
        mutated = TESTS_TRIGGER_ROW.sub(
            "", containing_skill_text("latest-changes-review")
        )
        self.assertEqual(len(TESTS_TRIGGER_ROW.findall(mutated)), 0)

    def test_the_cited_areas_file_exists_on_disk(self) -> None:
        """A conditional read still has to resolve when the operator takes it."""
        self.assertTrue(AREAS_PATH.is_file())

    def test_the_area_inventory_is_untouched(self) -> None:
        """The cheap route: no area was added and no consumer set widened."""
        for path in ("references/review-areas.md", "tools/review_route_plan.py"):
            with self.subTest(path=path):
                self.assertNotIn(
                    "tests-review-areas",
                    (ROOT / path).read_text(encoding="utf-8"),
                )

    def test_both_containing_skills_stay_under_the_payload_target(self) -> None:
        for skill in CONTAINING_SKILLS:
            with self.subTest(skill=skill):
                size = (ROOT / skill / "SKILL.md").stat().st_size
                self.assertLess(size, skill_payload_budget.TARGET_BYTES)


# --- IMPL-7 / `#OP-07` (round 21): area 1's comment rule reads a derived threshold --------
#
# `docs/audits/operator-findings-20260908-1112-round-21-package.md#OP-07` measured
# `references/review-areas.md` carrying 24 areas, exactly one executable reading, one
# area stating the comment-explains-why rule, and zero thresholds derived from the
# target repository — the comment rule existed but nothing read it. Area 16's four
# absolute literals stay untouched (out of scope for this card); area 1's own
# threshold must instead be read against the target repository's own median, never
# an absolute ratio this toolkit carries.
AREA_16_ABSOLUTE_LITERALS = (">500 LOC", ">1000 LOC", ">50 lines", "20+ exports")


def comment_density_lens_defects(areas_text: str) -> list[str]:
    """`#OP-07`: area 1 reads a comment-density threshold derived from the target.

    Refuses an area whose threshold is a literal number this toolkit carries
    rather than one derived from the target repository under review — the same
    distinction `gate_scope_lens_defects` draws for the gate set, applied here to
    area 1 of the code-review areas file rather than to the tests-review lens
    file both live beside.
    """
    section = subject(areas_text, "1. Code Quality & Clean Code")
    if not section:
        return [
            "references/review-areas.md has no `### 1. Code Quality & Clean Code` "
            "subject"
        ]
    defects: list[str] = []
    if re.search(r"target repository's own", section, re.I) is None:
        defects.append(
            "area 1 no longer reads its comment-density threshold against the "
            "target repository's own median"
        )
    if re.search(r"never an absolute ratio", section, re.I) is None:
        defects.append(
            "area 1 no longer refuses an absolute ratio for its comment-density "
            "threshold"
        )
    defects.extend(
        f"area 1 carries {literal!r}, a literal toolkit constant that belongs to "
        "area 16, rather than a threshold derived from the target repository"
        for literal in AREA_16_ABSOLUTE_LITERALS
        if literal in section
    )
    return defects


def comment_ratio_outliers(ratios: dict[str, float]) -> list[str]:
    """Files whose comment-to-code ratio sits at or past twice the repository's own median.

    Judged against the repository's *own* distribution, never an absolute number:
    the same ratio is an outlier in one repository and unremarkable in another
    whose median already sits twice as high. A file with no code lines never
    reaches `ratios` at all — the caller excludes it before this runs, so an
    empty or all-zero distribution produces no finding rather than a division by
    zero.
    """
    if not ratios:
        return []
    median = statistics.median(ratios.values())
    if not median:
        return []
    return sorted(name for name, ratio in ratios.items() if ratio >= 2 * median)


class CommentDensityLensTests(unittest.TestCase):
    """IMPL-7 / `#OP-07`: area 1's comment rule, mechanical half and text half."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.areas = CODE_REVIEW_AREAS_PATH.read_text(encoding="utf-8")

    def test_area_1_carries_no_defect(self) -> None:
        self.assertEqual([], comment_density_lens_defects(self.areas))

    def test_removing_the_target_derivation_is_caught(self) -> None:
        mutated = self.areas.replace("target repository's own", "the repository's", 1)
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = comment_density_lens_defects(mutated)
        self.assertTrue(any("target repository's own" in d for d in defects), defects)

    def test_removing_the_absolute_ratio_refusal_is_caught(self) -> None:
        mutated = self.areas.replace("never an absolute ratio", "at ratio 2.0", 1)
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = comment_density_lens_defects(mutated)
        self.assertTrue(any("absolute ratio" in d for d in defects), defects)

    def test_an_area_16_literal_planted_in_area_1_is_refused(self) -> None:
        """The one answer this reader exists to refuse: a toolkit constant."""
        mutated = self.areas.replace(
            "never an absolute ratio:", "never an absolute ratio (flag >500 LOC):", 1
        )
        self.assertNotEqual(mutated, self.areas, "the mutation did not apply")
        defects = comment_density_lens_defects(mutated)
        self.assertTrue(any(">500 LOC" in d for d in defects), defects)

    def test_area_16s_own_literals_are_untouched(self) -> None:
        """Out of scope for this card: area 16's four thresholds stay exactly as they are."""
        section = subject(self.areas, "16. File Size & Bloat")
        for literal in AREA_16_ABSOLUTE_LITERALS:
            with self.subTest(literal=literal):
                self.assertIn(literal, section)

    def test_a_file_at_twice_its_repositorys_median_is_reported(self) -> None:
        ratios = {"a.py": 0.1, "b.py": 0.1, "c.py": 0.2}
        self.assertEqual(comment_ratio_outliers(ratios), ["c.py"])

    def test_the_same_file_in_a_repository_whose_median_is_twice_as_high_is_not(
        self,
    ) -> None:
        # Same file, same 0.2 ratio — but this repository's other files carry it
        # too, so the median doubles and 0.2 is no longer twice of anything.
        ratios = {"a.py": 0.2, "b.py": 0.2, "c.py": 0.2}
        self.assertEqual(comment_ratio_outliers(ratios), [])

    def test_a_repository_with_no_ratios_produces_no_finding(self) -> None:
        """A file with no code lines is excluded before this runs — never a ZeroDivisionError."""
        self.assertEqual(comment_ratio_outliers({}), [])

    def test_a_genuine_why_block_past_the_threshold_is_not_a_defect(self) -> None:
        """`#OP-07`'s edge case: legitimacy, not length alone, is the verdict."""
        section = subject(self.areas, "1. Code Quality & Clean Code")
        self.assertIn("legitimate, not as a defect", section)

    def test_area_1_reads_the_lens_through_the_shipped_tool(self) -> None:
        """IMPL-4 / `#OP-04`: the lens is the Git-backed tool, not an inline one-liner.

        The measurement now comes from `tools/review_evidence.py`, whose record the
        report gate recomputes; an inline `python3 -c` scan nothing re-reads is the
        shape `#OP-04` retired, so its return is refused by name.
        """
        section = subject(self.areas, "1. Code Quality & Clean Code")
        self.assertIn("tools/review_evidence.py measure", section)
        self.assertIn("comment_decisions", section)
        self.assertNotIn("import pathlib,re,statistics", section)


# --- IMPL-7 / `#OP-07` (round 21): rationale belongs to a gated artifact, not a comment ---
RATIONALE_WRITER_RULE_SENTENCE = (
    "Rationale explaining a decision belongs in the guide, the implementation "
    "report, or the decision row — the artifacts that are re-read and gated — "
    "never in a comment block no gate reads again."
)


def rationale_writer_rule_defects(text: str) -> list[str]:
    """`#OP-07`: `start-impl/SKILL.md` states where decision rationale belongs."""
    if RATIONALE_WRITER_RULE_SENTENCE not in collapse(text):
        return ["start-impl/SKILL.md omits the rationale-placement writer rule"]
    return []


class RationaleWriterRuleTests(unittest.TestCase):
    """IMPL-7 / `#OP-07`: rationale lives in re-read artifacts, not a dead comment."""

    def test_the_rule_is_present(self) -> None:
        text = START_IMPL_SKILL_PATH.read_text(encoding="utf-8")
        self.assertEqual([], rationale_writer_rule_defects(text))

    def test_removing_the_rule_is_caught(self) -> None:
        text = START_IMPL_SKILL_PATH.read_text(encoding="utf-8")
        mutated = collapse(text).replace(RATIONALE_WRITER_RULE_SENTENCE, "", 1)
        self.assertNotEqual(mutated, collapse(text), "the mutation did not apply")
        self.assertEqual(
            rationale_writer_rule_defects(mutated),
            ["start-impl/SKILL.md omits the rationale-placement writer rule"],
        )


if __name__ == "__main__":
    unittest.main()
