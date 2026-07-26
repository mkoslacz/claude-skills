"""Contract checks for the code and product review V4 producer instructions."""

from __future__ import annotations

import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


class CodeAndProductReviewContractTests(unittest.TestCase):
    """Keep producer docs aligned with the shared, detached ingress contract."""

    def read_skill(self, relative_path: str) -> str:
        return (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")

    def assert_common_ingress_contract(self, text: str) -> None:
        for required in (
            "## V4 REVIEW INGRESS — FINALIZED REPORT → DETACHED RECEIPT",
            "lineage.ingress.ingest_review",
            "ingest-review --root .",
            "--artifact-file",
            "expected_graph_heads",
            "--exclude docs/audits",
            "source-unavailable",
            "non-plannable",
            "source_available=false",
            "review_ingested",
            ".review-lineage/receipts/",
            "graph event ID/digest — not the sidecar copy — is authority",
            "Only a valid `impl-verify` flow",
            "never amend this Markdown after hashing",
        ):
            with self.subTest(required=required):
                self.assertIn(required, text)

        self.assertIn("Never exclude audited source", text)
        self.assertIn("Do not initialize a graph or append\n   a partial event by hand.", text)
        self.assertIn("new / exact / related / regression", text)

    def test_extended_code_review_uses_stable_findings_and_observational_closure(self) -> None:
        text = self.read_skill("extended-code-review/SKILL.md")

        self.assert_common_ingress_contract(text)
        self.assertIn('"extended-code-review"', text)
        self.assertIn('producer_key = "CR-A{area:02d}-{first-12-hex-of-fingerprint}"', text)
        self.assertIn("The rendered\n   `#` column", text)
        self.assertIn("not observed at this precise source\n   ref", text)
        self.assertNotIn("RESOLVED → remove", text)

    def test_product_review_projects_proposals_and_gaps_without_closing_cases(self) -> None:
        text = self.read_skill("product-review/SKILL.md")

        self.assert_common_ingress_contract(text)
        self.assertIn('"product-review"', text)
        self.assertIn('producer_key = "PR-{PROPOSAL|GAP}-{first-12-hex-of-fingerprint}"', text)
        self.assertIn("A feature-map row, roadmap repetition, Product Quick Win, or statistic is\n   not another case.", text)
        self.assertIn("A feature's `complete`/`partial` inventory label is not evidence that a V4\n   case was resolved.", text)
        self.assertIn("not observed at this precise\n   source ref", text)
        self.assertNotIn("RESOLVED → remove", text)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
