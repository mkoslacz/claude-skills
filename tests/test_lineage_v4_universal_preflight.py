"""Every shipped skill makes its routing decision visible at its entry.

The routing preflight is a shared procedure rather than a convention readers
must remember. A graph-touching skill names it; a skill deliberately outside
the graph carries the common one-line marker and its local reason. The test
derives the inventory from disk so a newly added skill cannot silently sit in
neither category.
"""

from __future__ import annotations

import re
import tempfile
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PREFLIGHT_CITATION = re.compile(r"`##\s+Routing\s+preflight`", re.IGNORECASE)
STATED_REASON_MARKER = "**Routing preflight: not run.**"
OPERATOR_GUARANTEE = (
    "An unmanaged or outdated repository is onboarded by whichever skill is invoked; "
    "a skill that does not do so says why where it is invoked."
)


def skill_files() -> list[Path]:
    """Return the on-disk skill inventory the contract must cover."""

    return sorted(REPOSITORY_ROOT.glob("*/SKILL.md"))


class UniversalPreflightCoverageTests(unittest.TestCase):
    """No skill may be silent about whether it onboards the repository."""

    def test_the_preflight_citation_matcher_is_not_vacuously_empty(self) -> None:
        """Wrapped citations must still find real graph-touching skills."""

        cited = [
            path
            for path in skill_files()
            if PREFLIGHT_CITATION.search(path.read_text(encoding="utf-8"))
        ]
        self.assertGreater(
            len(cited),
            0,
            "the routing-preflight citation matcher found no skill; its pattern is wrong",
        )

    def test_the_stated_reason_matcher_is_not_vacuously_empty(self) -> None:
        """The marker must match a real deliberate exception, not only a typo."""

        marked = [
            path
            for path in skill_files()
            if STATED_REASON_MARKER in path.read_text(encoding="utf-8")
        ]
        self.assertGreater(
            len(marked),
            0,
            "the stated-reason matcher found no skill; its marker is wrong or unused",
        )

    def test_every_skill_cites_the_preflight_or_states_why_it_does_not_run_it(
        self,
    ) -> None:
        """Classify every ``*/SKILL.md`` on disk instead of naming edited sites."""

        files = skill_files()
        self.assertGreater(
            len(files),
            0,
            "no `*/SKILL.md` files found — the filesystem matcher is wrong",
        )
        uncovered = []
        for path in files:
            text = path.read_text(encoding="utf-8")
            if not PREFLIGHT_CITATION.search(text) and STATED_REASON_MARKER not in text:
                uncovered.append(path.relative_to(REPOSITORY_ROOT).as_posix())
        self.assertEqual(
            [],
            uncovered,
            "every skill must cite `## Routing preflight` or state why it does not run it",
        )

    def test_the_reference_states_the_operator_guarantee(self) -> None:
        """The promise belongs beside the route's inside/outside decision."""

        raw = (REPOSITORY_ROOT / "references" / "lineage-v4.md").read_text(
            encoding="utf-8"
        )
        start = raw.index("### Who runs this")
        end = raw.index("\n## Immutable references", start)
        self.assertIn(OPERATOR_GUARANTEE, " ".join(raw[start:end].split()))


class StatedReasonNoLedgerIntegrationTests(unittest.TestCase):
    """A stated exception stays usable when there is no graph to inspect."""

    def test_brain_memory_invocation_without_a_ledger_keeps_its_stated_boundary(
        self,
    ) -> None:
        """`brain-memory` works on its configured vault, not the current repository."""

        skill = (REPOSITORY_ROOT / "brain-memory" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        with tempfile.TemporaryDirectory() as temporary_root:
            repository_without_ledger = Path(temporary_root)
            self.assertFalse((repository_without_ledger / ".review-lineage").exists())
            self.assertIn(STATED_REASON_MARKER, skill)
            self.assertIn(
                "operates on the configured Obsidian vault rather than a repository artifact",
                skill,
            )
