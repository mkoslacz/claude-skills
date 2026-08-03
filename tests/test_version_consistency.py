"""One home for the toolkit version: version.txt, CHANGELOG.md, and CLAUDE.md must agree,
and AGENTS.md must never carry its own literal copy of the number (CR-07).

The same "one fact, several copies" shape covers the quality-gate command block, which is
duplicated across CLAUDE.md, AGENTS.md, README.md and the CI workflow. IMPL-22 had to move a
coverage flag and two floors through all four; the card asserted this module already proved
those copies agree, and it did not — only the semver was covered. That gap is the silent-loss
class this repository keeps paying for, so the guard below is derived from the invariant
(every documented copy is the same block, and CI runs those same commands) rather than from
the copies that happen to match today.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
SEMVER = re.compile(r"\b\d+\.\d+\.\d+\b")
CHANGELOG_HEADING = re.compile(r"^## \[(\d+\.\d+\.\d+)\] - ", re.MULTILINE)
CLAUDE_CURRENT_VERSION = re.compile(r"^- Version: `(\d+\.\d+\.\d+)`\.$", re.MULTILINE)

GATE_DOCS = ("CLAUDE.md", "AGENTS.md", "README.md")
GATE_ANCHOR = "coverage run"
BASH_FENCE = re.compile(r"^```bash\n(.*?)^```", re.MULTILINE | re.DOTALL)
WORKFLOW_RUN = re.compile(r"^\s*run: (python -m coverage .*)$", re.MULTILINE)


def read_gate_blocks(root: Path) -> dict[str, str]:
    """Return {file: the bash fence holding the quality-gate block} for every doc copy.

    Selects the fence by content (the one running coverage), not by position, so a doc
    growing another bash fence above it does not silently change what is compared.
    """
    blocks: dict[str, str] = {}
    for name in GATE_DOCS:
        fences = [
            fence
            for fence in BASH_FENCE.findall((root / name).read_text(encoding="utf-8"))
            if GATE_ANCHOR in fence
        ]
        assert len(fences) == 1, (
            f"{name}: expected exactly one gate fence, got {len(fences)}"
        )
        blocks[name] = fences[0]
    return blocks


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

    def test_every_documented_gate_block_copy_is_identical(self) -> None:
        blocks = read_gate_blocks(ROOT)
        distinct = set(blocks.values())
        self.assertEqual(
            len(distinct),
            1,
            "quality-gate block copies disagree: "
            + ", ".join(sorted(blocks))
            + " are not byte-identical",
        )

    def test_ci_runs_the_coverage_commands_the_docs_publish(self) -> None:
        # The workflow is the fourth copy, but it is not byte-identical by construction:
        # CI calls `python`, the docs call `python3`. The invariant is that the commands
        # themselves match, so compare after normalising only the interpreter name.
        workflow = (ROOT / ".github/workflows/tests.yml").read_text(encoding="utf-8")
        ci_commands = WORKFLOW_RUN.findall(workflow)
        self.assertTrue(ci_commands, "workflow runs no coverage command")
        documented = read_gate_blocks(ROOT)["CLAUDE.md"]
        for command in ci_commands:
            with self.subTest(command=command):
                self.assertIn(
                    command.replace("python -m", "python3 -m", 1),
                    documented,
                    f"CI runs a coverage command the docs do not publish: {command}",
                )

    def test_a_drifted_gate_block_copy_is_detected(self) -> None:
        # Non-vacuity, derived from the rule rather than from today's matching copies:
        # each doc in turn is given a different floor and must be caught.
        with TemporaryDirectory() as directory:
            root = Path(directory)
            block = (
                "```bash\npython3 -m coverage run --branch -m unittest discover\n```\n"
            )
            for divergent in GATE_DOCS:
                with self.subTest(divergent=divergent):
                    for name in GATE_DOCS:
                        text = (
                            block
                            if name != divergent
                            else block.replace("--branch", "")
                        )
                        (root / name).write_text(f"# doc\n\n{text}", encoding="utf-8")
                    self.assertGreater(len(set(read_gate_blocks(root).values())), 1)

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
