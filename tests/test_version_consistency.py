"""One home for the toolkit version: version.txt, CHANGELOG.md, and CLAUDE.md must agree,
and AGENTS.md must never carry its own literal copy of the number (CR-07)."""

from __future__ import annotations

import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
SEMVER = re.compile(r"\b\d+\.\d+\.\d+\b")
CHANGELOG_HEADING = re.compile(r"^## \[(\d+\.\d+\.\d+)\] - ", re.MULTILINE)
CLAUDE_CURRENT_VERSION = re.compile(r"^- Version: `(\d+\.\d+\.\d+)`\.$", re.MULTILINE)


def read_version_sources(root: Path) -> dict[str, str]:
    """Return {source label: version} for every copy this repo keeps in sync.

    Reads whatever the three files currently say — nothing here is a hardcoded
    expectation, so a future version bump never has to touch this function.
    """
    sources: dict[str, str] = {
        "version.txt": (root / "version.txt").read_text(encoding="utf-8").strip()
    }

    changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    changelog_match = CHANGELOG_HEADING.search(changelog)
    assert changelog_match, "CHANGELOG.md: no '## [x.y.z] - date' heading found"
    sources["CHANGELOG.md (newest entry)"] = changelog_match.group(1)

    claude_md = (root / "CLAUDE.md").read_text(encoding="utf-8")
    claude_match = CLAUDE_CURRENT_VERSION.search(claude_md)
    assert claude_match, "CLAUDE.md: no '- Version: `x.y.z`.' line under Current state"
    sources["CLAUDE.md (Current state)"] = claude_match.group(1)

    return sources


def write_version_fixture(
    root: Path, *, version_txt: str, changelog_version: str, claude_version: str
) -> None:
    (root / "version.txt").write_text(f"{version_txt}\n", encoding="utf-8")
    (root / "CHANGELOG.md").write_text(
        "# Changelog\n\n"
        f"## [{changelog_version}] - 2026-08-03\n\n### Changed\n- fixture entry\n\n"
        "## [1.0.0] - 2026-01-01\n\n### Added\n- older fixture entry\n",
        encoding="utf-8",
    )
    (root / "CLAUDE.md").write_text(
        f"## Current state\n\n- Version: `{claude_version}`.\n- other fact.\n",
        encoding="utf-8",
    )


class VersionConsistencyTests(unittest.TestCase):
    def test_version_copies_agree_on_the_live_tree(self) -> None:
        sources = read_version_sources(ROOT)
        self.assertEqual(
            len(set(sources.values())), 1, f"version copies disagree: {sources}"
        )

    def test_agents_md_names_no_literal_toolkit_semver(self) -> None:
        # The invariant is the absence itself ("one home for the fact"), not
        # today's value — AGENTS.md must point at version.txt instead.
        text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertNotRegex(text, SEMVER)

    def test_a_drifted_copy_fails_naming_the_divergent_file(self) -> None:
        baseline = {
            "version_txt": "1.2.3",
            "changelog_version": "1.2.3",
            "claude_version": "1.2.3",
        }
        for divergent_label in (
            "version.txt",
            "CHANGELOG.md (newest entry)",
            "CLAUDE.md (Current state)",
        ):
            with self.subTest(divergent=divergent_label):
                values = dict(baseline)
                values[
                    {
                        "version.txt": "version_txt",
                        "CHANGELOG.md (newest entry)": "changelog_version",
                        "CLAUDE.md (Current state)": "claude_version",
                    }[divergent_label]
                ] = "9.9.9"
                with TemporaryDirectory() as directory:
                    root = Path(directory)
                    write_version_fixture(root, **values)
                    sources = read_version_sources(root)
                    self.assertGreater(len(set(sources.values())), 1)
                    self.assertEqual(sources[divergent_label], "9.9.9")

    def test_matching_copies_pass_in_a_temp_tree(self) -> None:
        # Non-vacuity in the other direction: the check must not always fail.
        with TemporaryDirectory() as directory:
            root = Path(directory)
            write_version_fixture(
                root,
                version_txt="1.2.3",
                changelog_version="1.2.3",
                claude_version="1.2.3",
            )
            sources = read_version_sources(root)
            self.assertEqual(len(set(sources.values())), 1)


if __name__ == "__main__":
    unittest.main()
