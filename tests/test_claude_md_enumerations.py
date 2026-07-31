"""Checks on the hand-maintained enumerations inside this repository's `CLAUDE.md`.

**These are project rules, not toolkit contract.**  Every other test file in
`tests/` pins something a skill promises its callers and would mean the same in
any repository the toolkit is installed into.  Nothing here would: `CLAUDE.md`
is this project's own context file, and the assertions below are about keeping
*its* lists honest.  Kept in a separate module so nobody reads them as a
portable rule.

The root cause they address is one shared defect with three instances — a list
maintained by hand in a file that describes something which changes every round.
Two of the three have a source of truth that sits still long enough for a test:
the `lineage/` module set and the skill directories, both on the filesystem.
The third — the case bullets under *Known Issues* — has the ledger as its
source of truth, and the ledger legitimately changes on every append, so a suite
assertion over live case outcomes would fail on each one.  That third instance
is therefore a written re-derivation step rather than a test, and the only thing
asserted here is that the step is still written down.  See
`test_the_known_issues_preamble_states_how_the_section_is_re_derived`.

A fourth, differently-shaped check also lives here: `ReleaseTagContractTests`
compares `version.txt` against the newest annotated `v*` tag.  Not a
hand-maintained list — a two-place agreement between a file and a git ref,
with a legitimate temporary disagreement window mid-release — but the same
"project rule, not toolkit contract" framing belongs beside the other three
rather than opening a second module for one class.  See that class's own
docstring for why the window is not scoped away.
"""

from __future__ import annotations

import re
import subprocess
import tempfile
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CLAUDE_MD = REPOSITORY_ROOT / "CLAUDE.md"
README_MD = REPOSITORY_ROOT / "README.md"
TEMPLATE_PATH = REPOSITORY_ROOT / "references" / "claude-md-template.md"
LINEAGE_PACKAGE = REPOSITORY_ROOT / "lineage"

# The bullet that describes the package layering.  Anchored on its opening
# words rather than a line number, because a line number in this repository is
# stale roughly as often as it is right.
LAYERING_BULLET_ANCHOR = "- `lineage/` layers so each module imports only downwards:"
README_SKILL_INDEX_HEADING = "### Skills at a glance"


def claude_md_text() -> str:
    return CLAUDE_MD.read_text(encoding="utf-8")


def layering_bullet() -> str:
    """The one line of `CLAUDE.md` that enumerates the `lineage/` modules.

    Scoped to the bullet, not to the file: `model.py`, `cli.py` and the package
    name are all mentioned elsewhere in `CLAUDE.md`, so an unscoped search over
    the whole file would be satisfied by a sentence that enumerates nothing.
    """

    text = claude_md_text()
    start = text.index(LAYERING_BULLET_ANCHOR)
    return text[start : text.index("\n", start)]


def modules_on_disk() -> set[str]:
    return {path.name for path in LINEAGE_PACKAGE.glob("*.py")}


def skill_md_paths(root: Path = REPOSITORY_ROOT) -> list[Path]:
    """Every skill declaration, derived from the filesystem rather than prose."""

    return sorted(root.glob("*/SKILL.md"))


def current_state_section() -> str:
    """The Current State slice, where live skill coverage must stay derived."""

    return claude_md_text().split("## Current State\n", 1)[1].split("\n## ", 1)[0]


def readme_skill_index() -> set[str]:
    """The compact README inventory, scoped to its one Markdown table."""

    text = README_MD.read_text(encoding="utf-8")
    section = text.split(f"{README_SKILL_INDEX_HEADING}\n", 1)[1].split("\n### ", 1)[0]
    return set(re.findall(r"^\| `/(.+?)` \|", section, flags=re.MULTILINE))


def package_entry_points(names: set[str]) -> set[str]:
    """`__init__.py` / `__main__.py`, derived rather than listed.

    The side this file takes, and the side `CLAUDE.md` states in prose: a dunder
    file is a package entry point, not a module in the layering sense, so it is
    excluded from the enumeration and counted only in the file total.
    """

    return {name for name in names if name.startswith("__")}


def known_issues_preamble() -> str:
    """Everything between the Known Issues heading and its first subsection.

    Scoped, because the sentences pinned against it would otherwise be satisfied
    by any bullet in the sections they are supposed to govern.
    """

    text = claude_md_text()
    return text.split("## Known Issues & Tech Debt", 1)[1].split("\n### ", 1)[0]


def version_txt_value() -> str:
    """The toolkit version this checkout's `version.txt` currently holds."""

    return (REPOSITORY_ROOT / "version.txt").read_text(encoding="utf-8").strip()


def run_git(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
    )


def sorted_v_tags(cwd: Path) -> list[str] | None:
    """Every `v*` tag in `cwd`, newest first; `None` if git itself is unusable.

    The exact command `CLAUDE.md`'s release procedure names: ``git tag --list
    'v*' --sort=-version:refname``. `None` is kept distinct from an empty
    list: a real checkout can legitimately carry zero `v*` tags (a shallow
    clone, a fresh worktree), which is a different, non-failing state from
    git being absent or `cwd` not being a repository at all.
    """

    try:
        completed = run_git(["tag", "--list", "v*", "--sort=-version:refname"], cwd)
    except (OSError, subprocess.CalledProcessError):
        return None
    return [line for line in completed.stdout.splitlines() if line.strip()]


def no_v_tags_reason(tags: list[str] | None) -> str | None:
    """`None` when `tags` is usable and non-empty; else a skip reason.

    Mirrors `core_symlinks_disabled_reason` in
    `test_shared_reference_integrity.py`: a non-empty return means "skip",
    never "fail". A checkout with no `v*` tag at all — a shallow clone or a
    fresh worktree — has nothing for the release-tag gate to compare
    `version.txt` against, and a test that failed there would be worse than
    the untagged-release defect this gate exists to catch.
    """

    if tags is None:
        return "git tag listing failed against this checkout; not a git repository, or git is unavailable"
    if not tags:
        return (
            "this checkout carries no v* tags at all (shallow clone or fresh worktree)"
        )
    return None


def tag_object_type(tag_name: str, cwd: Path) -> str:
    """`git cat-file -t <tag>`: `"tag"` for annotated, `"commit"` for lightweight."""

    return run_git(["cat-file", "-t", tag_name], cwd).stdout.strip()


def release_tag_gap(version: str, tag_name: str, tag_type: str) -> str | None:
    """`None` when `version` is correctly released; else a message naming both.

    Pure over plain strings — not git or the filesystem — so the disagreement
    and lightweight-tag cases below exercise a fixture instead of mutating a
    real checkout's tags. `tag_name` and `tag_type` are the newest `v*` tag's
    own name and its `git cat-file -t` result; callers derive both from
    `sorted_v_tags` and `tag_object_type` against a real checkout, or supply
    them directly as a fixture.
    """

    expected = f"v{version}"
    if tag_name != expected:
        return f"version.txt is {version!r} but the newest v* tag is {tag_name!r}, not {expected!r}"
    if tag_type != "tag":
        return (
            f"the newest v* tag {tag_name!r} matches version.txt {version!r} but is a "
            f"lightweight tag (git object type {tag_type!r}, not 'tag'); CLAUDE.md's "
            "release step requires an annotated tag, created with `git tag -a`"
        )
    return None


class LineageModuleEnumerationTests(unittest.TestCase):
    """`CLAUDE.md`'s `lineage/` bullet, checked against the package on disk."""

    def test_the_bullet_enumerates_exactly_the_modules_on_disk(self) -> None:
        bullet = layering_bullet()
        enumerated = set(re.findall(r"`([a-z_]+\.py)`", bullet))
        on_disk = modules_on_disk()
        expected = on_disk - package_entry_points(on_disk)
        self.assertEqual(
            expected,
            enumerated,
            "`CLAUDE.md`'s `lineage/` bullet no longer matches `lineage/*.py`; "
            "add the module to the layering sentence, or say why it is excluded",
        )

    def test_the_entry_points_are_excluded_by_criterion_not_by_omission(self) -> None:
        bullet = layering_bullet()
        on_disk = modules_on_disk()
        entry_points = package_entry_points(on_disk)
        # Guard the derivation: if the package ever holds no dunder file, the
        # exclusion above becomes a no-op and this file stops asserting anything.
        self.assertEqual(
            2, len(entry_points), f"unexpected entry-point set: {entry_points}"
        )
        for name in sorted(entry_points):
            with self.subTest(entry_point=name):
                self.assertNotIn(
                    f"`{name}`",
                    bullet,
                    "the bullet enumerates a package entry point; the prose says "
                    "entry points are counted, not listed",
                )
        self.assertIn(
            "package entry points",
            bullet,
            "the bullet no longer states why two files are absent from its list",
        )

    def test_the_stated_file_count_matches_the_package(self) -> None:
        bullet = layering_bullet()
        match = re.search(r"that is (\d+) files", bullet)
        self.assertIsNotNone(
            match, "the `lineage/` bullet states no file count to check"
        )
        assert match is not None  # for mypy; the assertion above is the real check
        self.assertEqual(
            len(modules_on_disk()),
            int(match.group(1)),
            "the file count in `CLAUDE.md` contradicts `lineage/*.py` — this is "
            "the defect the check exists for, not a number to bump by hand",
        )


class SkillDirectoryEnumerationTests(unittest.TestCase):
    """The Current State inventory and README index, both derived from `*/SKILL.md`."""

    def test_the_skill_matcher_is_not_vacuously_empty(self) -> None:
        self.assertGreater(
            len(skill_md_paths()),
            0,
            "the */SKILL.md matcher found no skills, so every derived-count check would pass vacuously",
        )

    def test_the_current_state_declares_a_derived_inventory_not_a_live_count(
        self,
    ) -> None:
        current_state = current_state_section()
        self.assertIn(
            "Skills are discovered from `*/SKILL.md`; the README inventory is checked against that filesystem source",
            current_state,
        )
        self.assertIsNone(
            re.search(r"^- \d+ skills\b", current_state, flags=re.MULTILINE),
            "CLAUDE.md must not make a hand-maintained live skill-count claim",
        )

    def test_adding_a_temporary_skill_declaration_moves_the_derived_count(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fixture_root = Path(tmp)
            before = len(skill_md_paths(fixture_root))
            fixture_skill = fixture_root / "temporary-skill"
            fixture_skill.mkdir()
            fixture_skill.joinpath("SKILL.md").write_text(
                "---\nname: temporary-skill\n---\n", encoding="utf-8"
            )
            self.assertEqual(
                before + 1,
                len(skill_md_paths(fixture_root)),
                "a new */SKILL.md did not change the derived count; the matcher no longer observes its subject",
            )

    def test_the_readme_skill_index_matches_skill_declarations_on_disk(self) -> None:
        self.assertEqual(
            {path.parent.name for path in skill_md_paths()},
            readme_skill_index(),
            "README's Skills at a glance table no longer matches */SKILL.md",
        )


class ClaudeMdBudgetTests(unittest.TestCase):
    """The byte cap, read from the template that owns it."""

    def test_claude_md_is_within_the_cap_its_own_template_states(self) -> None:
        template = TEMPLATE_PATH.read_text(encoding="utf-8")
        match = re.search(r"Hard cap:\s*\*{0,2}\s*([\d,]+)\s*bytes", template)
        self.assertIsNotNone(
            match,
            f"no hard cap found in {TEMPLATE_PATH.name}; the cap is read from "
            "there rather than duplicated here, so a reworded cap must be "
            "re-pointed, not silently ignored",
        )
        assert match is not None  # for mypy; the assertion above is the real check
        cap = int(match.group(1).replace(",", ""))
        size = len(CLAUDE_MD.read_bytes())
        self.assertLessEqual(
            size,
            cap,
            f"CLAUDE.md is {size} bytes against a {cap}-byte cap; move the "
            "overflow to docs/pipeline-notes.md rather than raising it here",
        )


class KnownIssuesDerivationTests(unittest.TestCase):
    """That the re-derivation step is written down — not what it currently finds."""

    def test_the_known_issues_preamble_states_how_the_section_is_re_derived(
        self,
    ) -> None:
        # Raw for the two commands, because a line break inside a shell command
        # is a different command; normalized for the prose, because a re-wrap is
        # not a contract change.
        raw = known_issues_preamble()
        prose = " ".join(raw.split())
        for fragment, text in (
            (
                "python3 references/lineage-v4.py project-cases --root . --case-id {case_id}\n",
                raw,
            ),
            # The census replaced the full-graph dump here: same four numbers,
            # ~4.6 KB instead of ~480 KB. Not a prefix collision with the line
            # above — each ends at the newline where the other continues.
            (
                "python3 references/lineage-v4.py project-cases --root . --summary\n",
                raw,
            ),
            ("re-derived, never edited in place", prose),
            # The one thing the census cannot do. Without this caveat the next
            # re-derivation answers "no case exists for this subject" from a
            # document that carries no titles to compare it against.
            (
                "cannot answer *does a case already exist for this described subject*",
                prose,
            ),
            ("check keeps the full-graph `project-cases --root .`", prose),
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(
                    fragment,
                    text,
                    "the Known Issues preamble no longer says how the two "
                    "sections below it are produced",
                )

    def test_the_preamble_says_why_no_test_checks_the_outcomes(self) -> None:
        """The one thing that keeps the next agent from adding the wrong test.

        Asserting the absence directly is not available: six test modules open a
        `.review-lineage` ledger under a temporary root quite legitimately, and
        a grep cannot tell those from one that reads *this* repository's ledger.
        So the guard is the written reason, at the site where such a test would
        be justified.
        """

        self.assertIn(
            "No test asserts these outcomes",
            " ".join(known_issues_preamble().split()),
            "the Known Issues preamble no longer says why the suite does not "
            "check case outcomes — without it the next agent adds a test that "
            "fails on every legitimate append",
        )


class ReleaseTagContractTests(unittest.TestCase):
    """`version.txt` against the newest annotated `v*` tag — release step 4.

    Source: `art_pd_v5p_verify_20260728` finding 1. The 2026-07-28 round
    released 1.24.0 — `version.txt` said so and `CHANGELOG.md` carried the
    entry — and left the annotated tag uncreated; nothing noticed until the
    next verification round read the tags by hand. Steps 1-3 of `CLAUDE.md`'s
    release procedure each have something that would notice a skipped step;
    step 4 had nothing, so this class is that something.

    Deliberately NOT special-cased to stay green during a release in
    progress. `version.txt` is bumped in step 1, the gates (this suite
    included) run in step 3, and the tag is only created in step 4 — so at
    the moment step 3 runs, the tag for the version just bumped cannot exist
    yet, by construction. This class does not scope that window away: it
    stays red from the bump until step 4 actually creates the tag, and that
    redness is the point. The alternative — checking this only from a
    separate, optional release-checklist script — is exactly the unchecked,
    memorizable step that produced the defect this class exists to catch. A
    few minutes of expected local redness between "bump" and "tag" is the
    accepted cost of a check that cannot be silently skipped.
    """

    def test_version_txt_matches_the_newest_annotated_tag_on_this_repository(
        self,
    ) -> None:
        tags = sorted_v_tags(REPOSITORY_ROOT)
        reason = no_v_tags_reason(tags)
        if reason:
            self.skipTest(reason)
        assert tags  # no_v_tags_reason already ruled out None and empty above
        newest = tags[0]
        gap = release_tag_gap(
            version_txt_value(), newest, tag_object_type(newest, REPOSITORY_ROOT)
        )
        self.assertIsNone(gap, gap)

    def test_a_disagreeing_fixture_fails_naming_both_values(self) -> None:
        gap = release_tag_gap("9.9.9", "v9.9.8", "tag")
        self.assertIsNotNone(gap)
        assert (
            gap is not None
        )  # for mypy-shaped readers; the assertion above is the real check
        self.assertIn("9.9.9", gap)
        self.assertIn("v9.9.8", gap)

    def test_an_agreeing_annotated_fixture_passes(self) -> None:
        # Without this, a `release_tag_gap` that always returns a message
        # would only be caught on a checkout that actually carries `v*`
        # tags — the live-repository test above skips in exactly the
        # checkout state (no tags) where this fixture is the only thing
        # left exercising the "match" path.
        self.assertIsNone(release_tag_gap("1.24.0", "v1.24.0", "tag"))

    def test_a_lightweight_tag_does_not_satisfy_the_gate(self) -> None:
        gap = release_tag_gap("1.24.0", "v1.24.0", "commit")
        self.assertIsNotNone(
            gap,
            "a lightweight tag (git object type 'commit') matched the version "
            "string and the gate accepted it anyway — this is the exact failure "
            "CLAUDE.md's release step calls out by name",
        )
        assert (
            gap is not None
        )  # for mypy-shaped readers; the assertion above is the real check
        self.assertIn("lightweight", gap)

    def test_a_checkout_with_no_v_tags_is_a_skip_condition_not_a_failure(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            run_git(["init", "--quiet"], tmp_path)
            reason = no_v_tags_reason(sorted_v_tags(tmp_path))
            self.assertIsNotNone(
                reason,
                "a checkout with zero v* tags must be classified as a skip "
                "reason, not silently treated as a passing or failing comparison",
            )


if __name__ == "__main__":  # pragma: no cover - convenience entry point
    unittest.main()
