"""Contracts for evidence-backed project discovery in ``learn-project``."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from tests.test_skill_behaviour import (
    agent_launch_briefs,
    invocation_bytes,
    invocation_files,
    skill_texts,
)

ROOT = Path(__file__).resolve().parents[1]
DISCOVERY_RECORD = ROOT / "references" / "discovery-record.md"
LEARN_PROJECT = ROOT / "learn-project" / "SKILL.md"

SECTION_HEADING = re.compile(
    r"^## `((?:facts|gotchas|gaps|injection_attempts)\[\])`$", re.MULTILINE
)
EXPECTED_SECTIONS = [
    "facts[]",
    "gotchas[]",
    "gaps[]",
    "injection_attempts[]",
]

UNVERIFIED_RULE = "Never promote an unverified claim to a fact."
ABSENCE_RULE = (
    "An absence is a result: record what you looked for and did not find, and where "
    "you looked."
)
BRIEF_BOUNDARY = (
    "Each launched agent receives its slice of the tree, the record shape in "
    "`references/discovery-record.md`, `references/untrusted-content.md`, and the "
    "expected base commit."
)

ORIGINAL_SEQUENTIAL_PATH = """Read 5-10 most important files — entry points, main modules, configuration:
- Main entry point (index.ts, main.py, main.go, App.tsx, etc.)
- Router / routing (if web)
- Configuration (config.ts, settings.py, etc.)
- Model/schema (if DB)
- 2-3 typical "business logic" files — to understand style and patterns"""

ORIGINAL_DESCRIPTION = """description: >
  Deep discovery of an existing project and CLAUDE.md setup with conventions
  aligned to review-driven development. Does not change code — learns the project
  and configures Claude's memory.
  Trigger when the user says: "learn project", "discover project", "learn this repo",
  "set up context", "configure claude for this project", "bootstrap claude",
  "onboard", "prepare claude", "poznaj projekt", "naucz się tego repo",
  "przygotuj kontekst projektu", "skonfiguruj claude".
  Run on EXISTING projects with code.
  Optional argument: short project brief from the user — what the project does,
  what matters, what to focus on (e.g., "/learn-project payment gateway, focus on security and API design")."""


def section_body(text: str, section: str) -> str:
    """Return one schema section without coupling to its current line numbers."""
    match = re.search(
        rf"^## `{re.escape(section)}`\n(.*?)(?=^## `|\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    if not match:
        raise AssertionError(f"missing discovery-record section: {section}")
    return match.group(1)


class DiscoveryRecordContractTests(unittest.TestCase):
    """IMPL-1 — every discovery claim has an explicit evidence status."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.record = DISCOVERY_RECORD.read_text(encoding="utf-8")
        cls.skill = LEARN_PROJECT.read_text(encoding="utf-8")

    def test_the_record_defines_all_four_sections_with_their_evidence_fields(
        self,
    ) -> None:
        sections = SECTION_HEADING.findall(self.record)
        self.assertEqual(sections, EXPECTED_SECTIONS)

        facts = section_body(self.record, "facts[]")
        self.assertIn("{claim, evidence}", facts)
        self.assertIn("path:line", facts)
        self.assertIn("actually opened", facts)

        gotchas = section_body(self.record, "gotchas[]")
        self.assertIn("{claim, evidence}", gotchas)
        self.assertIn("path:line", gotchas)

        gaps = section_body(self.record, "gaps[]")
        self.assertIn("{claim, reason, searched}", gaps)
        self.assertRegex(
            " ".join(gaps.split()),
            r"not established.*why.*paths|not established.*paths",
        )

        attempts = section_body(self.record, "injection_attempts[]")
        self.assertIn("{quote, location}", attempts)
        self.assertIn("verbatim", attempts)
        self.assertIn("path:line", attempts)
        self.assertIn("references/untrusted-content.md", attempts)

        for section in sections:
            with self.subTest(section=section):
                self.assertIn(section, self.skill)

    def test_the_record_forbids_promoting_an_unverified_claim(self) -> None:
        self.assertEqual(self.record.count(UNVERIFIED_RULE), 1)

    def test_an_absence_and_an_empty_injection_array_remain_explicit(self) -> None:
        self.assertEqual(self.record.count(ABSENCE_RULE), 1)
        self.assertIn("An absence cannot be grepped for", self.record)
        for measured_absence in (
            "no compiler for 2,178 LESS files",
            "phpstan pinned at level 0",
            "production deployed from a job with `needs: []`",
        ):
            with self.subTest(measured_absence=measured_absence):
                self.assertIn(measured_absence, " ".join(self.record.split()))
        self.assertRegex(
            self.record,
            r"Keep all four arrays, even when an\s+array is empty",
        )

    def test_the_record_has_a_minute_stamped_non_lifecycle_home(self) -> None:
        self.assertIn("docs/context/discovery-record-YYYYMMDD-HHMM.md", self.record)
        self.assertIn("Never place it under `docs/audits/`", self.record)
        self.assertIn("or give it a `## Findings` heading", self.record)

    def test_the_record_is_on_learn_projects_mandatory_path(self) -> None:
        names = {path.name for path in invocation_files("learn-project")}
        self.assertIn("discovery-record.md", names)


class LearnProjectFanoutContractTests(unittest.TestCase):
    """IMPL-2 — large-tree discovery stays bounded and falsifiable."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = LEARN_PROJECT.read_text(encoding="utf-8")
        cls.collapsed = " ".join(cls.skill.split())

    def test_repository_size_selects_between_two_execution_paths(self) -> None:
        self.assertIn("git ls-files | wc -l", self.skill)
        self.assertRegex(
            self.collapsed,
            r"fewer than 1,500 tracked files.*sequential path.*at least 1,500.*fan-out",
        )
        self.assertIn(ORIGINAL_SEQUENTIAL_PATH, self.skill)

    def test_the_threshold_carries_its_derivation_and_feedback_signals(self) -> None:
        for evidence in (
            "5-10 files stop being a representative sample and become an anecdote",
            "20,196 tracked files",
            "12 agents",
            "926 tool calls",
            "29 minutes",
            "threshold is too high",
            "threshold is too low or the split is wrong",
        ):
            with self.subTest(evidence=evidence):
                self.assertIn(evidence, self.skill)

    def test_the_agent_brief_carries_boundary_record_and_head_precondition(
        self,
    ) -> None:
        self.assertEqual(self.skill.count(BRIEF_BOUNDARY), 1)
        self.assertIn("git -C <repo> rev-parse HEAD", self.skill)
        self.assertRegex(
            self.collapsed,
            r"first action.*git -C <repo> rev-parse HEAD.*mismatch.*stop",
        )
        self.assertIn("returns only one discovery record", self.skill)

    def test_learn_project_is_in_the_derived_launcher_set(self) -> None:
        launchers = {
            skill for skill, text in skill_texts().items() if agent_launch_briefs(text)
        }
        self.assertIn("learn-project", launchers)

    def test_slices_are_disjoint_and_the_no_agent_fallback_is_explicit(self) -> None:
        self.assertIn("disjoint slices", self.skill)
        self.assertIn("takes the same slices in order", self.skill)
        self.assertIn("ran sequentially", self.collapsed)

    def test_reconciliation_uses_evidence_before_any_written_output(self) -> None:
        merge = self.skill.index("Merge the returned records")
        reconcile = self.skill.index("Reconcile the merged record")
        write = self.skill.index("### Phase 2: Synthesis")
        self.assertLess(merge, reconcile)
        self.assertLess(reconcile, write)
        for rule in (
            "evidence only",
            "never by averaging, hedging, or keeping both",
            "both claims and both evidence sets",
            "gaps[]",
        ):
            with self.subTest(rule=rule):
                self.assertIn(rule, self.skill)

    def test_coverage_is_written_into_the_artifacts(self) -> None:
        for field in (
            "files actually opened",
            "tracked files",
            "areas of the tree never visited",
            "CLAUDE.md and every generated discovery artifact",
        ):
            with self.subTest(field=field):
                self.assertIn(field, self.collapsed)

    def test_cost_is_evaluated_before_current_turn_opt_in_and_launch(self) -> None:
        formula = "discovery sessions = 1 orchestrator + N slice agents"
        opt_in = "explicit operator opt-in in the current turn"
        launch = "Only after that opt-in, launch"
        self.assertIn(formula, self.skill)
        self.assertIn("1 + N = total sessions", self.skill)
        self.assertLess(self.skill.index(formula), self.skill.index(opt_in))
        self.assertLess(self.skill.index(opt_in), self.skill.index(launch))

    def test_frontmatter_description_and_memory_budget_are_unchanged(self) -> None:
        self.assertIn(ORIGINAL_DESCRIPTION, self.skill)
        self.assertLess(invocation_bytes("learn-project"), 60_292)


if __name__ == "__main__":
    unittest.main()
