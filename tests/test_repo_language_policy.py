"""Regression coverage for the repository-language policy introduced by IMPL-7."""

from __future__ import annotations

import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = REPOSITORY_ROOT / "references" / "repo-language-policy.md"
REVIEW_AREAS_PATH = REPOSITORY_ROOT / "references" / "review-areas.md"
POLICY_CITATION = "references/repo-language-policy.md"
VAULT_ONLY_EXCLUSIONS = frozenset({"brain-memory"})
POLICY_START = "## Repository-facing default\n"
POLICY_END = "## Product-language exemption\n"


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
