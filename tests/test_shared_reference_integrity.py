"""Absence tests for the shared-reference mechanism: citations and symlinks.

Both `references/untrusted-content.md` (16 skills) and
`references/version-display.md` (all 17) were verified by hand at the moment
they were introduced, and nothing in the suite has asserted either since — a
skill added tomorrow without the citation, or a version-display line that
re-drifts into a second variant, would leave a clean `git status` and a
passing build. That is the exact five-variant decay 1.22.0 undid, this time
with no test standing guard afterward.

This file is the absence test for both, in the shape
`tests/test_lineage_v4_artifact_names.py` already uses for the naming rule:
discover the subject set from the filesystem, assert containment rather than
a hard-coded count (`tests/test_lineage_v4_planning_window.py` is the
existing example of why this repository asserts containment and not
equality), and name the offending file when an assertion fails.

The inner `{skill}/references` symlink is the third mechanism covered here,
and it has its own trap, documented in `CLAUDE.md` under Gotchas: a
`core.symlinks=false` checkout — which is exactly what Claude Code's
`isolation: "worktree"` produces — materializes every one of those symlinks
as a 13-byte regular file containing `../references`, while the git index
still records mode 120000 and `git status` reports the tree clean. That
checkout state is not a defect in the repository, so `SymlinkIntegrityTests`
detects it and skips with a stated reason instead of reporting all 17 skills
as broken. **This check is main-tree only** — do not "repair" the symlinks
from inside a worktree where this test skips; verify the real state from a
normal, non-worktree checkout.
"""

from __future__ import annotations

import subprocess
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]

UNTRUSTED_CONTENT_CITATION = "references/untrusted-content.md"
VERSION_DISPLAY_CITATION_MARKER = "references/version-display.md"

# kickstart is the one skill that reads nothing it did not author: Phase 0
# refuses to run against a non-empty repository, so its only inputs are the
# operator's own memory and a brief typed in the same conversation — there is
# no README, code, report or live product to treat as untrusted content. A
# second exclusion is added here, with its own reason, never by editing a
# count elsewhere.
UNTRUSTED_CONTENT_EXCLUSIONS = frozenset({"kickstart"})


def discover_skill_dirs() -> list[Path]:
    """Every directory holding a `SKILL.md`, read from the filesystem.

    Never hard-code the skill count or list here: this repository has already
    recorded that a fix which names its sites, instead of deriving them from
    the thing itself, is exactly the fix that goes stale (`CLAUDE.md` >
    Gotchas, "A fix that names its sites will be incomplete").
    """

    return sorted(p.parent for p in REPOSITORY_ROOT.glob("*/SKILL.md"))


def read_skill_md(skill_dir: Path) -> str:
    return skill_dir.joinpath("SKILL.md").read_text(encoding="utf-8")


class UntrustedContentCitationTests(unittest.TestCase):
    """Absence test for `references/untrusted-content.md` (source finding 6)."""

    def test_every_skill_but_the_stated_exclusion_cites_the_rule(self) -> None:
        skill_dirs = discover_skill_dirs()
        all_skills = {p.name for p in skill_dirs}
        citing_skills = {
            p.name for p in skill_dirs if UNTRUSTED_CONTENT_CITATION in read_skill_md(p)
        }

        required = all_skills - UNTRUSTED_CONTENT_EXCLUSIONS
        missing = sorted(required - citing_skills)

        # Containment, never equality against a hard-coded count: `required`
        # is derived from the filesystem glob above, so a skill added
        # tomorrow is automatically in scope for this assertion.
        self.assertLessEqual(
            required,
            citing_skills,
            f"these skill directories do not cite {UNTRUSTED_CONTENT_CITATION}: {missing}",
        )

    def test_the_exclusion_set_names_only_skills_that_still_exist(self) -> None:
        # A stale exclusion (a removed or renamed skill) would silently widen
        # this test's blind spot instead of erroring — guard that directly.
        all_skills = {p.name for p in discover_skill_dirs()}
        self.assertLessEqual(
            UNTRUSTED_CONTENT_EXCLUSIONS,
            all_skills,
            f"UNTRUSTED_CONTENT_EXCLUSIONS names a skill that no longer exists: "
            f"{sorted(UNTRUSTED_CONTENT_EXCLUSIONS - all_skills)}",
        )


class VersionDisplayCitationTests(unittest.TestCase):
    """Absence test for `references/version-display.md` (source finding 6).

    Every skill must cite it, and the citation *line* must be byte-identical
    everywhere — the five-variant decay 1.22.0 undid. The per-skill
    `**Display target:**` clause sits on its own line directly beneath the
    citation and is deliberately different in every skill; since it never
    contains the marker string below, it can never be folded into this check.
    """

    def citation_lines_by_skill(self) -> dict[str, list[str]]:
        result: dict[str, list[str]] = {}
        for skill_dir in discover_skill_dirs():
            text = read_skill_md(skill_dir)
            result[skill_dir.name] = [
                line
                for line in text.splitlines()
                if VERSION_DISPLAY_CITATION_MARKER in line
            ]
        return result

    def test_every_skill_cites_version_display(self) -> None:
        by_skill = self.citation_lines_by_skill()
        missing = sorted(name for name, lines in by_skill.items() if not lines)
        self.assertEqual(
            [],
            missing,
            f"these skill directories do not cite {VERSION_DISPLAY_CITATION_MARKER}: {missing}",
        )

    def test_the_citation_line_has_exactly_one_variant(self) -> None:
        by_skill = self.citation_lines_by_skill()

        # Count distinct files per variant, not raw hits: a citation that
        # happened to appear twice in one file with identical text must not
        # look like two variants.
        variant_to_skills: dict[str, list[str]] = {}
        for name, lines in by_skill.items():
            for line in {line.strip() for line in lines}:
                variant_to_skills.setdefault(line, []).append(name)

        detail = "; ".join(
            f"{variant!r} -> {sorted(names)}"
            for variant, names in sorted(variant_to_skills.items())
        )
        self.assertEqual(
            1,
            len(variant_to_skills),
            f"version-display citation line has {len(variant_to_skills)} distinct variants, expected 1: {detail}",
        )


def core_symlinks_disabled_reason() -> str | None:
    """Detect a `core.symlinks=false` checkout, main-tree check only.

    Compares each discovered skill's `references` entry against its own git
    index mode via `git ls-files -s`. A healthy checkout has the on-disk
    entry type match the tracked mode (`120000` = symlink). Claude Code's
    `isolation: "worktree"` — and any other `core.symlinks=false` checkout —
    reproduces every one of those paths as a plain regular file while the
    index still says `120000`, and `git status` reports the tree clean
    throughout. That is a property of the checkout, not of the repository:
    a non-empty return here means "skip", never "repair the symlinks".
    """

    skill_dirs = discover_skill_dirs()
    if not skill_dirs:
        return None

    reference_paths = [
        str((p / "references").relative_to(REPOSITORY_ROOT)) for p in skill_dirs
    ]

    try:
        completed = subprocess.run(
            ["git", "ls-files", "-s", "--", *reference_paths],
            cwd=REPOSITORY_ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        # No git available, or this is not a git checkout at all — nothing to
        # compare against, so fall through to the real filesystem check
        # rather than guessing at a skip.
        return None

    mismatched: list[str] = []
    for line in completed.stdout.splitlines():
        # `git ls-files -s` format: "<mode> <sha> <stage>\t<path>"
        mode_and_rest, _, tracked_path = line.partition("\t")
        mode = mode_and_rest.split()[0] if mode_and_rest else ""
        if mode == "120000" and not (REPOSITORY_ROOT / tracked_path).is_symlink():
            mismatched.append(tracked_path)

    if not mismatched:
        return None

    return (
        f"{len(mismatched)} skill(s) are tracked as symlinks (git mode 120000) but are "
        "regular files on disk: this is a core.symlinks=false checkout (e.g. a Claude Code "
        '`isolation: "worktree"` checkout), not a broken repository. This check is main-tree '
        "only — do not 're-link' these paths from inside such a checkout; verify the real "
        "state from the main tree instead."
    )


class SymlinkIntegrityTests(unittest.TestCase):
    """Every skill's inner `references` symlink resolves (source finding 12).

    Main-tree only. See `core_symlinks_disabled_reason` above — inside a
    `core.symlinks=false` checkout (a Claude Code `isolation: "worktree"`
    checkout included) this test skips instead of reporting all 17 skills as
    broken, because that checkout state does not mean the repository itself
    is unhealthy. A skill directory that genuinely has no `references`
    symlink at all (freshly added, never linked) is a different state and
    still fails below, because `core_symlinks_disabled_reason` only fires
    when the index disagrees with the disk — a never-committed symlink
    produces no such disagreement.
    """

    def test_every_skill_has_a_resolving_references_symlink(self) -> None:
        reason = core_symlinks_disabled_reason()
        if reason:
            self.skipTest(reason)

        for skill_dir in discover_skill_dirs():
            references = skill_dir / "references"
            with self.subTest(skill=skill_dir.name):
                self.assertTrue(
                    references.is_symlink(),
                    f"{skill_dir.name}/references is not a symlink",
                )
                self.assertTrue(
                    references.resolve().is_dir(),
                    f"{skill_dir.name}/references does not resolve to an existing directory",
                )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
