"""Regression coverage for the repository-language policy introduced by IMPL-7."""

from __future__ import annotations

import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = REPOSITORY_ROOT / "references" / "repo-language-policy.md"
POLISH_PROFILE_PATH = REPOSITORY_ROOT / "references" / "polish-output-profile.md"
REVIEW_AREAS_PATH = REPOSITORY_ROOT / "references" / "review-areas.md"
POLICY_CITATION = "references/repo-language-policy.md"
POLISH_PROFILE_CITATION = "references/polish-output-profile.md"
TERMINAL_PROFILE_CITATION = "](polish-output-profile.md)"
BRAIN_MEMORY_PATH = REPOSITORY_ROOT / "brain-memory" / "SKILL.md"
GOAL_LOOP_PATH = REPOSITORY_ROOT / "references" / "goal-loop.md"
TERMINAL_CONTRACT_PATH = REPOSITORY_ROOT / "references" / "terminal-continuation.md"
VAULT_ONLY_EXCLUSIONS = frozenset({"brain-memory"})
POLICY_START = "## Repository-facing default\n"
POLICY_END = "## Polish operational-output exception\n"
OPERATIONAL_EXCEPTION_START = POLICY_END
OPERATIONAL_EXCEPTION_END = "## Product-language exemption\n"
PROFILE_SCOPE_START = "## Scope and boundary\n"
PROFILE_RENDER_START = "## Rendered-prose rule\n"
PROFILE_RENDER_END = "## Verbatim machine tokens\n"
PROFILE_SCOPE_END = PROFILE_RENDER_END
PROFILE_TOKENS_START = PROFILE_SCOPE_END
PROFILE_TOKENS_END = "## Accepted technical vocabulary\n"
PROFILE_VOCABULARY_START = PROFILE_TOKENS_END
PROFILE_VOCABULARY_END = "## Avoid hybrids and calques\n"
PROFILE_AVOID_START = PROFILE_VOCABULARY_END
PROFILE_AVOID_END = "## Practical review rule\n"
BRAIN_MEMORY_SAVE_START = "## Mode: SAVE\n"
BRAIN_MEMORY_SAVE_END = "## Mode: UPDATE core\n"
GOAL_CONDITION_START = "## Condition-string template\n"
GOAL_CONDITION_END = "## Guardrail defaults — rationale (challenge these per project)\n"


def normalized(text: str) -> str:
    """Compare prose without treating a harmless line wrap as a contract change."""

    return " ".join(text.split())


def skill_directories() -> list[Path]:
    """Derive the coverage set from the filesystem, never from a stale count."""

    return sorted(path.parent for path in REPOSITORY_ROOT.glob("*/SKILL.md"))


def between(raw: str, start: str, end: str) -> str:
    """Return a named policy section so a citation cannot satisfy its own pin."""

    offset = raw.index(start)
    return raw[offset : raw.index(end, offset)]


class RepositoryLanguagePolicyTests(unittest.TestCase):
    """The English default is explicit, scoped, and present at every repo skill."""

    def test_default_rule_is_pinned_without_its_cross_reference(self) -> None:
        raw = POLICY_PATH.read_text(encoding="utf-8")
        default = between(raw, POLICY_START, POLICY_END)

        self.assertNotIn(POLICY_CITATION, default)
        self.assertIn(
            "Write repository-facing content in English unless it is a user-facing string "
            "covered by the product-language exemption below.",
            normalized(default),
        )
        self.assertIn(
            "source code, identifiers, comments, docstrings, documentation, reports",
            normalized(default),
        )
        self.assertIn(
            "Classify a change by its intended reader and behavior", normalized(default)
        )

    def test_exemption_ambiguous_cases_and_migration_boundary_are_decided(self) -> None:
        policy = normalized(POLICY_PATH.read_text(encoding="utf-8"))
        for phrase in (
            "A log line",
            "A database seed containing product copy",
            "A test asserting a Polish user-visible string",
            "A comment explaining a Polish string",
            "does **not** authorize a mass translation of an existing repository",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, policy)

    def test_operational_polish_exception_is_narrow_and_preserves_the_default(
        self,
    ) -> None:
        raw = POLICY_PATH.read_text(encoding="utf-8")
        exception = normalized(
            between(raw, OPERATIONAL_EXCEPTION_START, OPERATIONAL_EXCEPTION_END)
        )

        self.assertIn(POLISH_PROFILE_CITATION, exception)
        for phrase in (
            "intentional Polish operator-facing output",
            "terminal continuations and their rendered handoffs",
            "does not cover source code, identifiers, comments, documentation, reports, guides, test names, or commit messages",
            "The repository-facing English default remains intact.",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, exception)

    def test_polish_operational_profile_has_substantive_contracts(self) -> None:
        raw = POLISH_PROFILE_PATH.read_text(encoding="utf-8")
        scope = normalized(between(raw, PROFILE_SCOPE_START, PROFILE_SCOPE_END))
        render = normalized(between(raw, PROFILE_RENDER_START, PROFILE_RENDER_END))
        tokens = normalized(between(raw, PROFILE_TOKENS_START, PROFILE_TOKENS_END))
        vocabulary = normalized(
            between(raw, PROFILE_VOCABULARY_START, PROFILE_VOCABULARY_END)
        )
        avoided = normalized(between(raw, PROFILE_AVOID_START, PROFILE_AVOID_END))
        review_rule = normalized(raw[raw.index(PROFILE_AVOID_END) :])

        for phrase in (
            "intentional Polish operator-facing output",
            "terminal continuations and their rendered handoffs",
            "Repository-facing artifacts remain English",
            "never authorizes bulk translation",
        ):
            with self.subTest(section="scope", phrase=phrase):
                self.assertIn(phrase, scope)
        for phrase in (
            "Copy commands, paths, code identifiers, opaque IDs, versions, hashes, and exact machine status values verbatim.",
            "Do not translate, expand, decline, pluralize, or otherwise inflect them.",
            "`case_1c6c1fc2e37a901cc1f1a28a` ma status `verified_resolved`",
        ):
            with self.subTest(section="tokens", phrase=phrase):
                self.assertIn(phrase, tokens)
        self.assertIn(
            "`test`, `commit`, `branch`, `worktree`, `cache`, `log`, `timeout`, and `workflow`",
            vocabulary,
        )
        for phrase in (
            "Render every surrounding sentence in idiomatic Polish.",
            "The whitelist is not an escape hatch for ordinary prose",
            "`plan`, `graf`, `próba`, `przypadek`, and `ustalenie`",
            "only an actual literal such as `case_1c6c1fc2e37a901cc1f1a28a`",
        ):
            with self.subTest(section="render", phrase=phrase):
                self.assertIn(phrase, render)
        for phrase in (
            "`zdeployuj`, `zmerguj`, `zrollbackuj`, `zdebuguj`, and `wylistuj`",
            "`zaadresować problem` and `przesunąć igłę`",
        ):
            with self.subTest(section="avoid", phrase=phrase):
                self.assertIn(phrase, avoided)
        self.assertIn(
            "scan every command, path, identifier, opaque ID, and machine status",
            review_rule,
        )

    def test_polish_operational_consumers_cite_and_apply_the_profile(self) -> None:
        brain_memory = BRAIN_MEMORY_PATH.read_text(encoding="utf-8")
        goal_loop = GOAL_LOOP_PATH.read_text(encoding="utf-8")
        save = normalized(
            between(brain_memory, BRAIN_MEMORY_SAVE_START, BRAIN_MEMORY_SAVE_END)
        )
        condition = normalized(
            between(goal_loop, GOAL_CONDITION_START, GOAL_CONDITION_END)
        )

        terminal_contract = TERMINAL_CONTRACT_PATH.read_text(encoding="utf-8")
        policy = POLICY_PATH.read_text(encoding="utf-8")
        for consumer, content in (("brain-memory", save), ("goal-loop", condition)):
            with self.subTest(consumer=consumer):
                self.assertIn(POLISH_PROFILE_CITATION, content)
                self.assertIn(
                    "Preserve commands, paths, opaque IDs, and exact machine status values verbatim",
                    content,
                )
                self.assertIn("do not translate or inflect them", content)
        self.assertIn("Write session records in Polish under", save)
        self.assertIn("Tekst operacyjny pisz po polsku", condition)
        self.assertIn("bez tłumaczenia i odmiany", condition)
        self.assertIn(
            "na dokładnym planie, próbie i zweryfikowanym odniesieniu", condition
        )
        for hybrid in (
            "attempcie",
            "case'a",
            "nowy attempt",
            "identycznego fixa",
            "scoped case",
            "ważona liczba findings",
        ):
            with self.subTest(consumer="goal-loop", hybrid=hybrid):
                self.assertNotIn(hybrid, condition)
        self.assertIn(TERMINAL_PROFILE_CITATION, terminal_contract)
        self.assertIn(
            "rendered handoff and persisted continuation are intentional Polish operator-facing output",
            normalized(terminal_contract),
        )
        self.assertIn(
            "A terminal handoff or `memory_write` result for an operator", policy
        )

    def test_every_repository_skill_cites_the_policy(self) -> None:
        skills = skill_directories()
        all_names = {skill.name for skill in skills}
        required = all_names - VAULT_ONLY_EXCLUSIONS
        cited = {
            skill.name
            for skill in skills
            if POLICY_CITATION in skill.joinpath("SKILL.md").read_text(encoding="utf-8")
        }

        self.assertTrue(
            required, "the filesystem-derived policy coverage set must not be empty"
        )
        self.assertLessEqual(
            VAULT_ONLY_EXCLUSIONS,
            all_names,
            f"stale repository-language exclusions: {sorted(VAULT_ONLY_EXCLUSIONS - all_names)}",
        )
        self.assertLessEqual(
            required,
            cited,
            f"skills missing {POLICY_CITATION}: {sorted(required - cited)}",
        )

    def test_vault_only_exception_and_review_area_are_explicit(self) -> None:
        brain_memory = (REPOSITORY_ROOT / "brain-memory" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        review_areas = REVIEW_AREAS_PATH.read_text(encoding="utf-8")

        self.assertIn(
            "configured Obsidian vault rather than a repository artifact", brain_memory
        )
        self.assertIn(POLICY_CITATION, review_areas)
        self.assertIn("mass-translation backlog", review_areas)


if __name__ == "__main__":  # pragma: no cover - convenience entry point
    unittest.main()
