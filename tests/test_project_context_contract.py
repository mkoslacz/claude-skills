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
CLAUDE_MD_TEMPLATE = ROOT / "references" / "claude-md-template.md"

# IV-04. The 60,292 B this assertion carried was a bare literal: no derivation, no
# round, no recorded measurement — it entered with the discovery fan-out at 4bf8248
# and nothing has ever said what produced it. It broke without `learn-project` being
# touched at all: the skill's own SKILL.md is byte-identical to base 4836089, and the
# whole 3,130 B of growth is three shared references it reads on its mandatory path
# and does not own — references/memory-schema.md +1,247 B,
# references/quality-feedback-loop.md +1,104 B, references/baseline-allowlist.md
# +779 B, every byte of it rule text other cards of this round were commissioned to
# add.
#
# Trimming was ranked first and is unavailable for exactly that reason: the material
# is other cards' delivered work. Making one of the three citations conditional was
# ranked second and rejected as a lie about the invocation — `learn-project` really
# does read all three unconditionally, and the fixture's own `what_is_measured`
# records that an over-count is the useful error direction for a budget.
#
# So the number is re-recorded, under this repository's own published rule rather
# than by eye. `tests/fixtures/skill-behaviour/context-budget.json` `headroom_rule`:
# ceiling >= measured_max * (1 + headroom_rule_fraction), rounded up to the next
# 1,000 B. Measured 61,110 B at 5f8e597950f7dd275e2d274f749d9b787c01de72 (this card's
# base; `learn-project` is in no context family, so this line is the only budget it
# has). 61,110 x 1.10 = 67,221.0, rounded up to 68,000 B. The decision is recorded in
# docs/audits/operator-decisions-20260904-0055.md.
#
# Re-recorded the same way for IMPL-1 of
# docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261201-2136.md,
# under decision G-429-Q2 (option A): learn-project's own `--critical-paths` line, which
# names the skeleton command and `record_errors`, took it to 68,133 B, measured over the
# wave-1 tree on base 802efabd0c4f3327d233cd7906defe75bc59f797 (67,906 B at that base).
# 68,133 x 1.10 = 74,946.3, rounded up to 75,000 B.
LEARN_PROJECT_INVOCATION_BUDGET = 75_000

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

COMMAND_RULE = "A command that does not work today is a finding, not a list entry."
STAMP_RULE = (
    "Stamp that commit into the header of CLAUDE.md and of every file this run "
    "writes under docs/."
)
SPLIT_CRITERION = (
    'Ask not "is this true" but "will a session waste time not knowing this before '
    'it learns the task".'
)
PROVENANCE_RULE = (
    "A provenance stamp is not volatile state: it records when a claim was true, "
    "and it is what makes staleness detectable."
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
        normalized = self.collapsed.replace("`", "")
        for field in (
            "files actually opened",
            "tracked files",
            "areas of the tree never visited",
            "CLAUDE.md and every generated discovery artifact",
        ):
            with self.subTest(field=field):
                self.assertIn(field, normalized)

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
        measured = invocation_bytes("learn-project")
        self.assertLess(
            measured,
            LEARN_PROJECT_INVOCATION_BUDGET,
            f"learn-project reads {measured:,} B on its mandatory path "
            f"({[path.name for path in invocation_files('learn-project')]}) against a "
            f"{LEARN_PROJECT_INVOCATION_BUDGET:,} B budget. The derivation of that "
            "number is beside it; move detail off the mandatory path, or re-record it "
            "the same way — with a measurement, a commit and a decision row",
        )


class LearnProjectProcedureTests(unittest.TestCase):
    """IMPL-3/4 — synthesis admits only verified, provenance-backed rows."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = LEARN_PROJECT.read_text(encoding="utf-8")
        cls.record = DISCOVERY_RECORD.read_text(encoding="utf-8")
        cls.collapsed = " ".join(cls.skill.split())

    def test_inherited_context_is_judged_with_four_routed_verdicts(self) -> None:
        self.assertNotIn("keep what's good", self.skill)
        for verdict, route in (
            ("CONFIRMED", "facts[]"),
            ("PARTLY_WRONG", "gotchas[]"),
            ("WRONG", "gotchas[]"),
            ("UNVERIFIABLE", "gaps[]"),
        ):
            with self.subTest(verdict=verdict):
                row = re.search(
                    rf"^\s*\| `{verdict}` \| (.*?) \| `(.*?)`(?: .*?)?\|$",
                    self.skill,
                    re.MULTILINE,
                )
                self.assertIsNotNone(row, f"missing defined verdict row: {verdict}")
                assert row is not None
                self.assertTrue(row.group(1).strip(), f"undefined verdict: {verdict}")
                self.assertEqual(row.group(2), route)

        self.assertIn("sceptically by default", self.skill)
        self.assertIn("its own adversarial agent", self.skill)
        self.assertIn(
            "docs/context/inherited-context-audit-YYYYMMDD-HHMM.md", self.skill
        )
        self.assertIn("`## Claim verdicts`", self.skill)
        self.assertIn(
            "not a `## Findings` table under a lifecycle audit root", self.skill
        )
        self.assertIn("write no empty audit", self.skill)
        for verdict in ("CONFIRMED", "PARTLY_WRONG", "WRONG", "UNVERIFIABLE"):
            with self.subTest(record_verdict=verdict):
                self.assertIn(verdict, self.record)

    def test_a_command_is_executed_before_it_is_recorded(self) -> None:
        self.assertEqual(self.skill.count(COMMAND_RULE), 1)
        run = self.skill.index(
            "Before a command can enter `CLAUDE.md`, run the command"
        )
        synthesis = self.skill.index("### Phase 2: Synthesis")
        self.assertLess(run, synthesis)
        self.assertIn("add a `gaps[]` entry naming", self.skill)
        self.assertIn("then add a `CLAUDE.md` line", self.skill)
        self.assertIn("`CI-only`", self.skill)
        self.assertIn("name that workflow file and job", self.skill)
        self.assertIn("writes outside the tree", self.skill)

    def test_runtime_version_comes_from_the_lock_intersection(self) -> None:
        lock_rule = (
            "derive its compatible version from the lock file as the intersection of "
            "all constraints, never from the manifest"
        )
        self.assertIn(lock_rule, self.collapsed)
        ecosystems = (
            "composer.lock",
            "package-lock.json",
            "poetry.lock",
            "Cargo.lock",
            "go.sum",
            ".tool-versions",
        )
        self.assertGreaterEqual(
            sum(name in self.skill for name in ecosystems),
            4,
            "the rule no longer names a cross-ecosystem lock/pin class",
        )
        self.assertIn("manifest↔lock divergence", self.skill)
        self.assertIn(
            "one opened `path:line` evidence point from each source", self.collapsed
        )
        self.assertIn("If no lock or pin exists", self.skill)

    def test_level_two_output_has_a_named_producer(self) -> None:
        for output in (
            "docs/context/project-architecture-YYYYMMDD-HHMM.md",
            "docs/context/project-intelligence-YYYYMMDD-HHMM.md",
            "docs/context/debugging-playbook-YYYYMMDD-HHMM.md",
        ):
            with self.subTest(output=output):
                self.assertIn(output, self.skill)
        self.assertIn("Write the non-empty Phase 2 transcriptions", self.skill)
        self.assertIn("directory creation alone does not complete this", self.collapsed)
        self.assertIn("never overwrite an existing file", self.collapsed)

    def test_level_two_rows_are_transcribed_without_paraphrase(self) -> None:
        for rule in (
            "Render level 2 programmatically from discovery-record row objects",
            "may drop rows and may reorder them",
            "may never restate a row in different words",
            "deterministic non-LLM renderer",
            "claim and `path:line` evidence byte-for-byte",
        ):
            with self.subTest(rule=rule):
                self.assertIn(rule, self.collapsed)
        self.assertIn("Lossless level-2 transcription", self.record)

    def test_every_written_artifact_carries_the_reconnaissance_commit(self) -> None:
        self.assertEqual(self.skill.count(STAMP_RULE), 1)
        self.assertEqual(self.skill.count("`git rev-parse HEAD`"), 1)
        self.assertIn("`git status --porcelain`", self.skill)
        self.assertIn("uncommitted work is not", self.collapsed)
        self.assertIn("`git diff <sha>..HEAD -- <path>`", self.skill)
        self.assertIn("documentation areas that are now suspect", self.skill)
        self.assertIn("unavailable — no commit", self.collapsed)


class ClaudeMdTemplateContractTests(unittest.TestCase):
    """IMPL-5 — one split criterion and a durable provenance carve-out."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.template = CLAUDE_MD_TEMPLATE.read_text(encoding="utf-8")
        cls.skill = LEARN_PROJECT.read_text(encoding="utf-8")

    def test_the_template_owns_the_single_level_split_criterion(self) -> None:
        self.assertEqual(self.template.count(SPLIT_CRITERION), 1)
        self.assertNotIn(SPLIT_CRITERION, self.skill)
        self.assertIn(
            "canonical level-1/level-2 split criterion from\n"
            "`references/claude-md-template.md`",
            self.skill,
        )
        self.assertIn("each line is a standing tax", self.template)
        self.assertIn("costs nothing until a session opens it", self.template)

    def test_the_volatile_state_rule_carves_out_a_provenance_stamp(self) -> None:
        self.assertEqual(self.template.count(PROVENANCE_RULE), 1)
        self.assertIn("branch, test counts, stashes", self.template)
        self.assertIn("Do NOT write volatile state", self.template)

    def test_the_header_carries_the_provenance_and_dirty_tree_marker(self) -> None:
        header = (
            "- Documentation provenance: {reconnaissance commit SHA}"
            "{; tree was dirty at discovery start, if true}"
        )
        self.assertEqual(self.template.count(header), 1)


if __name__ == "__main__":
    unittest.main()
