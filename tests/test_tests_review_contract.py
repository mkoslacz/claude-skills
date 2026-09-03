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
import unittest
from pathlib import Path

from tools import skill_payload_budget

ROOT = Path(__file__).resolve().parents[1]
SKILL_PATH = ROOT / "tests-review" / "SKILL.md"
AREAS_PATH = ROOT / "references" / "tests-review-areas.md"
SEVERITY_MAPPING = ROOT / "references" / "severity-mapping.md"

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


if __name__ == "__main__":
    unittest.main()
