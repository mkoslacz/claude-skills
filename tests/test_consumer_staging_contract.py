"""Contract pins for consumer repositories that stage lineage requests."""

from __future__ import annotations

import re
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = "references/lineage-v4.md"
CONSUMER_STAGING_HEADING = "### Consumer staging"
CONTRACT_RULE = (
    "A graph-hosting repository **must ignore `.review-lineage/pending/` in\n"
    "`.gitignore`** before an ingress request is staged; caller-written staging must\n"
    "not make the checkout dirty before admission."
)
STAGING_CITATION = (
    "Before writing anything under `.review-lineage/pending/`, apply the [shared "
    "graph-hosting staging rule](lineage-v4.md#consumer-staging) to the "
    "repository's `.gitignore`; it prevents the staging file from causing "
    "`GIT_TREE_DIRTY`."
)

STAGING_RECIPES = (
    "references/review-ingress.md",
    "references/impl-guide-proposal.md",
    "references/active-backlog-companion.md",
    "references/impl-guide-active-backlog.md",
)
BOOTSTRAP_GITIGNORE_SECTIONS = {
    "kickstart/SKILL.md": "#### 4c. .gitignore",
    "learn-project/SKILL.md": "### Phase 3: Configure docs/",
}


def read(relative_path: str) -> str:
    return (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")


def normalized(text: str) -> str:
    return " ".join(text.split())


def section(raw: str, heading: str) -> str:
    """Return the named heading through the next equal-or-higher heading."""

    start = raw.index(heading)
    level = len(heading) - len(heading.lstrip("#"))
    following = re.compile(rf"^#{{1,{level}}} ", re.MULTILINE).search(
        raw, start + len(heading)
    )
    return raw[start : following.start() if following else len(raw)]


def paragraph_containing(raw: str, start: str) -> str:
    """Keep a citation bound to its exact staging instruction."""

    begin = raw.index(start)
    end = raw.find("\n\n", begin)
    return raw[begin : end if end != -1 else len(raw)]


class ConsumerStagingContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.contract = read(CONTRACT_PATH)

    def test_contract_owns_one_anchored_consumer_staging_rule(self) -> None:
        body = section(self.contract, CONSUMER_STAGING_HEADING)

        self.assertIn(normalized(CONTRACT_RULE), normalized(body))
        self.assertEqual(
            1,
            normalized(self.contract).count(normalized(CONTRACT_RULE)),
            f"{CONTRACT_PATH}: consumer staging must have one authoritative rule",
        )
        self.assertIn("caller-written staging, never ledger state", body)

    def test_every_pending_writer_cites_the_contract_at_its_staging_step(self) -> None:
        for relative_path in STAGING_RECIPES:
            with self.subTest(file=relative_path):
                raw = read(relative_path)
                paragraph = paragraph_containing(
                    raw, "Before writing anything"
                )
                self.assertIn(
                    normalized(STAGING_CITATION),
                    normalized(paragraph),
                    f"{relative_path}: pending staging no longer points at the shared rule",
                )
                self.assertEqual(
                    1,
                    raw.count("Before writing anything"),
                    f"{relative_path}: the staging step must cite the rule exactly once",
                )

    def test_bootstrap_skills_emit_the_exact_gitignore_entry_in_its_section(self) -> None:
        for relative_path, heading in BOOTSTRAP_GITIGNORE_SECTIONS.items():
            with self.subTest(file=relative_path):
                body = section(read(relative_path), heading)
                self.assertRegex(body, r"(?m)^\.review-lineage/pending/$")
                self.assertIn(
                    "references/lineage-v4.md#consumer-staging",
                    body,
                    f"{relative_path}: emitted entry no longer cites its contract",
                )


if __name__ == "__main__":  # pragma: no cover - convenience entry point
    unittest.main()
