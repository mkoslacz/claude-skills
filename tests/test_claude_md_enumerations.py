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
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CLAUDE_MD = REPOSITORY_ROOT / "CLAUDE.md"
TEMPLATE_PATH = REPOSITORY_ROOT / "references" / "claude-md-template.md"
LINEAGE_PACKAGE = REPOSITORY_ROOT / "lineage"

# The bullet that describes the package layering.  Anchored on its opening
# words rather than a line number, because a line number in this repository is
# stale roughly as often as it is right.
LAYERING_BULLET_ANCHOR = "- `lineage/` layers so each module imports only downwards:"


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
        self.assertEqual(2, len(entry_points), f"unexpected entry-point set: {entry_points}")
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
        self.assertIsNotNone(match, "the `lineage/` bullet states no file count to check")
        assert match is not None  # for mypy; the assertion above is the real check
        self.assertEqual(
            len(modules_on_disk()),
            int(match.group(1)),
            "the file count in `CLAUDE.md` contradicts `lineage/*.py` — this is "
            "the defect the check exists for, not a number to bump by hand",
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

    def test_the_known_issues_preamble_states_how_the_section_is_re_derived(self) -> None:
        # Raw for the two commands, because a line break inside a shell command
        # is a different command; normalized for the prose, because a re-wrap is
        # not a contract change.
        raw = known_issues_preamble()
        prose = " ".join(raw.split())
        for fragment, text in (
            ("python3 references/lineage-v4.py project-cases --root . --case-id {case_id}\n", raw),
            # Not a prefix collision with the line above: this one ends at the
            # newline where that one continues into `--case-id`.
            ("python3 references/lineage-v4.py project-cases --root .\n", raw),
            ("re-derived, never edited in place", prose),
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


if __name__ == "__main__":  # pragma: no cover - convenience entry point
    unittest.main()
