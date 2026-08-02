"""One naming rule for every pipeline artifact, and a guard against its return.

`impl-guide` was fixed to name a guide from a short subject slug instead of from
its source document's filename.  The same composition survived untouched in
`start-impl` and `impl-verify` — six sites — because the card that fixed it was
scoped to one file and its own warning counted the pattern at two occurrences.
The instruction then went both stale *and* unfollowed: `start-impl`'s naming
line would have produced a 115-character report name, and the run that wrote
that line quietly wrote a 52-character one instead, recording no deviation.

So the rule moved to `references/lineage-v4-artifacts.md` and the three skills
point at it.  The load-bearing test here is the absence one: `test_no_skill_composes_a
_name_out_of_a_source_filename` fails the moment a seventh site appears, which
is the failure mode this whole finding is an instance of.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from tests.start_impl_test_support import read_start_impl_bundle

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]

CONTRACT_PATH = "references/lineage-v4-artifacts.md"
PIPELINE_NOTES_PATH = "docs/pipeline-notes.md"
NAMING_SECTION = "### Artifact document names"

# The skills that write a pipeline artifact, plus the shared goal-loop reference
# that names one of its own.
NAMING_SKILLS = ("impl-guide/SKILL.md", "start-impl/SKILL.md", "impl-verify/SKILL.md")
SEARCHED_FILES = NAMING_SKILLS + (CONTRACT_PATH, "references/goal-loop.md")

# The banned shape, in the spellings it actually appeared in.  `{guide-name}`
# and `{report-name-without-extension}` are the two the repository has held; a
# new spelling of the same idea would need adding here, and the worked example
# below is what stops that from being the only defence.
SOURCE_FILENAME_PLACEHOLDERS = (
    "{guide-name}",
    "{report-name-without-extension}",
    "{name}-impl-report",
)


def read(relative_path: str) -> str:
    if relative_path == "start-impl/SKILL.md":
        return read_start_impl_bundle(REPOSITORY_ROOT)
    return (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")


def normalized(text: str) -> str:
    return " ".join(text.split())


def section(raw: str, heading: str) -> str:
    """The text of one `###` section, up to the next heading of any level."""

    start = raw.index(heading)
    match = re.compile(r"^#{1,3} ", re.MULTILINE).search(raw, start + len(heading))
    return raw[start : match.start() if match else len(raw)]


class ArtifactNamingContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.contract = read(CONTRACT_PATH)

    def test_the_rule_is_one_named_section_in_the_contract(self) -> None:
        self.assertEqual(
            1,
            self.contract.count(NAMING_SECTION),
            f"{CONTRACT_PATH}: the naming rule must be stated exactly once",
        )

    def test_the_rule_states_the_slug_and_its_bound(self) -> None:
        body = normalized(section(self.contract, NAMING_SECTION))
        self.assertIn("`{subject-slug}-{artifact_id}.md`", body)
        self.assertIn("at most three hyphenated words", body)
        self.assertIn(
            "never from the source document's filename",
            body,
            "the rule no longer forbids the composition it exists to prevent",
        )

    def test_the_rule_says_a_name_is_never_how_a_document_is_resolved(self) -> None:
        # Without this, a skill "follows" the rule and still greps for a
        # filename pattern — which is what two impl-verify steps did.
        body = normalized(section(self.contract, NAMING_SECTION))
        self.assertIn("Never resolve a document by its name.", body)
        self.assertIn("never by a glob", body)

    def test_documents_already_on_disk_keep_their_names(self) -> None:
        body = normalized(section(self.contract, NAMING_SECTION))
        self.assertIn("Documents already on disk keep the names they have.", body)
        self.assertIn("document_ref", body)

    def test_the_measured_lengths_reproduce(self) -> None:
        """The document argues with numbers, so the numbers must be real."""

        body = normalized(section(self.contract, NAMING_SECTION))
        match = re.search(r"produced a (\d+)-character name", body)
        self.assertIsNotNone(
            match, f"{CONTRACT_PATH}: the worked example lost its measurement"
        )

        chained = (
            "code-review-report-v3-impl-guide-verify-report-"
            "artifact_v3_verify_report_20260727-impl-guide-artifact_v3_verify_plan_20260727_r2.md"
        )
        self.assertEqual(len(chained), int(match.group(1)))

        short = re.search(r"the same case under this rule is (\d+) characters", body)
        self.assertIsNotNone(
            short, f"{CONTRACT_PATH}: the rule stopped stating what it produces"
        )
        self.assertEqual(
            len("v3-residual-artifact_v3_verify_plan_20260727_r2.md"),
            int(short.group(1)),
        )


class NoSkillComposesFromASourceFilenameTests(unittest.TestCase):
    """The guard. A seventh site fails here rather than in a year's audit."""

    def test_no_skill_composes_a_name_out_of_a_source_filename(self) -> None:
        for relative_path in SEARCHED_FILES:
            raw = read(relative_path)
            for placeholder in SOURCE_FILENAME_PLACEHOLDERS:
                with self.subTest(file=relative_path, placeholder=placeholder):
                    # `impl-guide` cites the old rule once, as the thing it
                    # replaced. That citation is inside a sentence saying so.
                    occurrences = [
                        line
                        for line in raw.splitlines()
                        if placeholder in line and "old rule" not in line
                    ]
                    self.assertEqual(
                        [],
                        occurrences,
                        f"{relative_path}: {placeholder} composes an artifact name out of its "
                        f"source's filename — the rule this repository already fixed once "
                        f"({CONTRACT_PATH} > {NAMING_SECTION})",
                    )

    def test_every_writing_skill_points_at_the_shared_rule(self) -> None:
        for relative_path in NAMING_SKILLS:
            with self.subTest(file=relative_path):
                raw = normalized(read(relative_path))
                self.assertIn(
                    "{subject-slug}",
                    raw,
                    f"{relative_path}: no longer names its artifact with a subject slug",
                )

    def test_the_two_downstream_skills_defer_rather_than_restate(self) -> None:
        # `impl-guide` owns the worked example (its own card pins it); the other
        # two must not grow a second copy of the rationale, or the rule has three
        # homes again.
        for relative_path in ("start-impl/SKILL.md", "impl-verify/SKILL.md"):
            with self.subTest(file=relative_path):
                raw = normalized(read(relative_path))
                self.assertIn(
                    NAMING_SECTION,
                    raw,
                    f"{relative_path}: does not name the contract section that owns the rule",
                )


class PipelineSettlementArtifactContractTests(unittest.TestCase):
    """The document finalizer's movement cannot be read as repair evidence."""

    def test_contract_names_semantic_reachability_and_excludes_work_claims(
        self,
    ) -> None:
        contract = read(CONTRACT_PATH)
        region = section(contract, "### Which events the generic writer may emit")

        self.assertIn("semantically reachable", region)
        for fragment in (
            "no attempt progress",
            "case outcome",
            "evidence",
            "repair",
            "release",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, region)

    def test_pipeline_notes_preserve_the_single_rationale(self) -> None:
        notes = read(PIPELINE_NOTES_PATH)
        self.assertIn("`pipeline_settlement` carries source reachability", notes)
        self.assertIn("no evidence, repair, verification, release", notes)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
