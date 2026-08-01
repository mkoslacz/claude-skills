"""Contract checks for the code and product review V4 producer instructions."""

from __future__ import annotations

import unittest
from pathlib import Path

from tests.start_impl_test_support import read_start_impl_bundle


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]

ARTIFACT_FINALIZATION_ORDER = (
    "lint complete → finalize the bytes → commit the document source revision → "
    "verify document_ref_set and bytes at that commit → publish the same-invocation "
    "sidecar run + artifact binding + pipeline_settlement → append dependent "
    "lifecycle events only where the flow requires them → lint"
)

# The order moved out of the entry-point contract in the diet: it binds a flow
# that produces a document, which is not every graph skill.
FINALIZATION_REFERENCE = "references/lineage-v4-artifacts.md"

# The one recipe the four review producers run. Each skill keeps only its
# producer literal, key shape, projection and report path.
SHARED_INGRESS_REFERENCE = "references/review-ingress.md"


class CodeAndProductReviewContractTests(unittest.TestCase):
    """Keep producer docs aligned with the shared, detached ingress contract."""

    def read_skill(self, relative_path: str) -> str:
        return (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")

    def test_the_shared_recipe_owns_the_common_ingress_contract(self) -> None:
        """Every rule the four producers used to restate, asserted once.

        The prose diet replaced four near-identical recipes with
        `references/review-ingress.md`, so each rule is pinned in the file that
        now owns it rather than dropped. Two literals did not move because
        their subject was deleted by the lean cutover, not relocated:
        `--exclude docs/audits` and `Never exclude audited source` configured
        the `snapshot` subcommand, and there is no snapshot subcommand — the
        source ref set is derived from the clean git head.
        """

        text = self.read_skill(SHARED_INGRESS_REFERENCE)
        for required in (
            "lineage.ingress.ingest_review",
            "ingest-review --root .",
            "--artifact-file",
            "expected_graph_heads",
            "source-unavailable",
            "non-plannable",
            "source_available=false",
            "review_ingested",
            ".review-lineage/receipts/",
            "graph event ID/digest — not the sidecar copy — is authority",
            "Only a valid `/impl-verify` flow",
            "never amend this Markdown after hashing",
            "new / exact / related / regression",
            "Do not initialize a graph or append a partial\nevent by hand.",
            "not observed at this precise source ref",
        ):
            with self.subTest(required=required):
                self.assertIn(required, text)

        # The command that no longer exists must not come back with the recipe.
        self.assertNotIn("--snapshot", text)
        self.assertNotIn("--exclude docs/audits", text)

    def assert_cites_the_shared_recipe(self, text: str) -> None:
        self.assertIn(SHARED_INGRESS_REFERENCE, text)

    def test_extended_code_review_uses_stable_findings_and_observational_closure(
        self,
    ) -> None:
        text = self.read_skill("extended-code-review/SKILL.md")

        self.assertIn("## REVIEW INGRESS — FINALIZED REPORT → DETACHED RECEIPT", text)
        self.assert_cites_the_shared_recipe(text)
        self.assertIn('"extended-code-review"', text)
        self.assertIn("finding_producer_key(artifact_id, row.row_number)", text)
        self.assertIn(
            'review_case_fingerprint("extended-code-review", row.normalized)', text
        )
        self.assertNotIn('"kind": "code-finding"', text)
        self.assertIn("The rendered `#`", text)
        self.assertNotIn("RESOLVED → remove", text)

    def test_product_review_projects_proposals_and_gaps_without_closing_cases(
        self,
    ) -> None:
        text = self.read_skill("product-review/SKILL.md")

        self.assertIn("## REVIEW INGRESS — FINALIZED REPORT → DETACHED RECEIPT", text)
        self.assert_cites_the_shared_recipe(text)
        self.assertIn('"product-review"', text)
        self.assertIn(
            'producer_key = "PR-{PROPOSAL|GAP}-{first-12-hex-of-fingerprint}"', text
        )
        self.assertIn(
            "A feature-map row, roadmap repetition,\n  Product Quick Win, or statistic is not another case",
            text,
        )
        self.assertIn(
            "a feature's `complete`/`partial` inventory label\n  says nothing about whether a V4 case was resolved",
            text,
        )
        self.assertNotIn("RESOLVED → remove", text)

    def test_review_preparation_names_only_live_admission_failures(self) -> None:
        for relative_path in (
            "extended-code-review/SKILL.md",
            "product-review/SKILL.md",
        ):
            with self.subTest(path=relative_path):
                text = self.read_skill(relative_path)
                preparation = text.split("\n## PREPARATION\n", 1)[1].split(
                    "\n---\n", 1
                )[0]
                self.assertIn("GIT_TREE_DIRTY", preparation)
                self.assertIn("SOURCE_HEAD_STALE", preparation)
                self.assertNotIn("integration_proof_run_id", preparation)
                self.assertNotIn("LEGACY_LEDGER_BOOTSTRAP_REQUIRED", preparation)


class ArtifactFinalizationOrderContractTests(unittest.TestCase):
    """One executable artifact finalization order, stated once and quoted."""

    PIPELINE_SKILLS = (
        "impl-guide/SKILL.md",
        "start-impl/SKILL.md",
        "impl-verify/SKILL.md",
    )

    def read_file(self, relative_path: str) -> str:
        if relative_path == "start-impl/SKILL.md":
            return read_start_impl_bundle(REPOSITORY_ROOT)
        return (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")

    def test_reference_states_the_order_once(self) -> None:
        text = self.read_file(FINALIZATION_REFERENCE)

        self.assertIn("### Artifact finalization order", text)
        self.assertEqual(text.count(ARTIFACT_FINALIZATION_ORDER), 1)

    def test_reference_binds_the_sequence_not_the_command_spelling(self) -> None:
        text = self.read_file(FINALIZATION_REFERENCE)

        self.assertIn(
            "The sequence is the contract, not the command spelling",
            text,
        )

    def test_reference_exempts_the_atomic_review_ingresses(self) -> None:
        text = self.read_file(FINALIZATION_REFERENCE)

        # The lean cutover made `impl-verify-batch` atomic too, so the exemption
        # covers four commands now. Derived from the code rather than copied:
        # every command whose handler journals its own multi-event batch.
        self.assertIn(
            "**This does not apply to `ingest-review`, `ingest-proposal`,\n"
            "`ingest-merged-review` or `impl-verify-batch`.**",
            text,
        )
        self.assertIn(
            "Do not change\neither ingress to match the sequence above.", text
        )

    def test_pipeline_skills_quote_the_order_and_name_its_source(self) -> None:
        for relative_path in self.PIPELINE_SKILLS:
            text = self.read_file(relative_path)
            with self.subTest(skill=relative_path):
                self.assertIn(ARTIFACT_FINALIZATION_ORDER, text)
                self.assertIn("`### Artifact finalization order`", text)
                self.assertIn(f"`{FINALIZATION_REFERENCE}`", text)

    def test_no_skill_registers_an_artifact_before_its_run(self) -> None:
        text = self.read_file("impl-guide/SKILL.md")

        self.assertNotIn("bind their raw digest through", text)

    def test_no_skill_hashes_bytes_before_they_are_written(self) -> None:
        text = self.read_file("start-impl/SKILL.md")

        self.assertNotIn("before writing any summary", text)

    def test_impl_verify_binds_the_verification_report_raw_bytes(self) -> None:
        text = self.read_file("impl-verify/SKILL.md")

        self.assertIn("binding its raw bytes", text)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
