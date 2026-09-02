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
        self.assertIn(
            "## The five lenses plus the committed-invocation lens", self.skill
        )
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


if __name__ == "__main__":
    unittest.main()
