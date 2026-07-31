"""Canonical full/delta review findings rows and detached-ingress parity."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from lineage import ingest_review, load_graph, review_case_fingerprint
from lineage.findings_table import (
    COLUMNS_UNREADABLE,
    FINGERPRINTED_COLUMNS,
    PARSED,
    finding_producer_key,
    parse_findings_table,
)

from tests.lineage_test_support import ref_set


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
FIXTURES = REPOSITORY_ROOT / "tests" / "fixtures" / "review-findings"
SHARED_INGRESS_REFERENCE = "references/review-ingress.md"


class ReviewFindingsSchemaTests(unittest.TestCase):
    """Both graph-review producers use the parser's one row contract.

    The fixture tests deliberately pass the exact parser-derived values to the
    public review ingress.  This is the contract the former Area-only delta
    template could not satisfy: the table, fingerprint and receipt must all
    describe one row, rather than three hand-written approximations.
    """

    project_id = "project-review-findings-schema"
    project_key = "example/review-findings-schema"
    repo_id = "repo-review-findings-schema"
    repo_key = "github.com/example/review-findings-schema"
    component = "toolkit"

    REPORTS = {
        "full": {
            "fixture": "full-code-review.md",
            "skill": "extended-code-review/SKILL.md",
            "producer": "extended-code-review",
            "run_id": "run-full-review-schema",
            "artifact_id": "art-full-review-schema",
        },
        "delta": {
            "fixture": "delta-code-review.md",
            "skill": "redo-code-review/SKILL.md",
            "producer": "redo-code-review",
            "run_id": "run-delta-review-schema",
            "artifact_id": "art-delta-review-schema",
        },
    }
    REPORTS_BY_PRODUCER = {
        metadata["producer"]: metadata["skill"] for metadata in REPORTS.values()
    }

    def workspace(self) -> tuple[tempfile.TemporaryDirectory[str], Path]:
        temporary = tempfile.TemporaryDirectory(prefix="review-findings-schema-")
        root = Path(temporary.name) / "repository"
        root.mkdir()
        return temporary, root

    def test_both_report_templates_have_the_parser_required_columns_and_derivation(
        self,
    ) -> None:
        for name, metadata in self.REPORTS.items():
            with self.subTest(report=name):
                skill = (REPOSITORY_ROOT / metadata["skill"]).read_text(
                    encoding="utf-8"
                )
                table = parse_findings_table(skill)
                self.assertEqual(PARSED, table.state)
                self.assertTrue(table.rows)
                self.assertEqual(
                    set(FINGERPRINTED_COLUMNS), set(table.rows[0].normalized)
                )
                self.assertIn("Type", table.rows[0].cells)
                self.assertIn("Area", table.rows[0].cells)
                self.assertIn("row.normalized", skill)
                self.assertIn(SHARED_INGRESS_REFERENCE, skill)

    def test_the_shared_recipe_owns_the_derivation_and_the_area_boundary(self) -> None:
        """Both producers derive their rows from one recipe, so pin it once.

        The derivation and the `Area`-is-not-`Type` boundary moved into
        `references/review-ingress.md` with the rest of the shared ingress
        prose; each skill keeps only its producer literal. Re-anchored here
        rather than dropped — the rules are the same rules.
        """

        recipe = (REPOSITORY_ROOT / SHARED_INGRESS_REFERENCE).read_text(
            encoding="utf-8"
        )

        self.assertIn("finding_producer_key(artifact_id, row.row_number)", recipe)
        self.assertIn("row.normalized", recipe)
        self.assertIn("never mapped to it", recipe)
        for producer in ("extended-code-review", "redo-code-review"):
            with self.subTest(producer=producer):
                skill = (
                    REPOSITORY_ROOT / self.REPORTS_BY_PRODUCER[producer]
                ).read_text(encoding="utf-8")
                self.assertIn(
                    f'review_case_fingerprint("{producer}", row.normalized)', skill
                )

    def test_full_review_keeps_the_legal_zero_findings_path(self) -> None:
        recipe = (REPOSITORY_ROOT / SHARED_INGRESS_REFERENCE).read_text(
            encoding="utf-8"
        )

        self.assertIn("NO_FINDINGS_TABLE", recipe)
        self.assertIn("unreadable Findings columns", recipe)

    def test_full_and_delta_fixtures_round_trip_through_the_receipt(self) -> None:
        expected = {
            "full": {
                "type": "defect",
                "severity": "medium",
                "location": "`lineage/ingress.py:ingest_review`",
                "problem": "review ingress must derive its fingerprint from the finalized findings row.",
            },
            "delta": {
                "type": "defect",
                "severity": "medium",
                "location": "`redo-code-review/skill.md:findings report format`",
                "problem": "delta review ingress must use the same canonical findings row as a full review.",
            },
        }
        for name, metadata in self.REPORTS.items():
            with self.subTest(report=name):
                report = FIXTURES / metadata["fixture"]
                table = parse_findings_table(report.read_text(encoding="utf-8"))
                self.assertEqual(PARSED, table.state)
                self.assertEqual(1, len(table.rows))
                row = table.rows[0]
                self.assertEqual(expected[name], row.normalized)

                findings = [
                    {
                        "producer_key": finding_producer_key(
                            metadata["artifact_id"], row.row_number
                        ),
                        "fingerprint": review_case_fingerprint(
                            metadata["producer"], row.normalized
                        ),
                        "title": row.cells["Problem"],
                    }
                    for row in table.rows
                ]
                temporary, root = self.workspace()
                self.addCleanup(temporary.cleanup)
                refs = ref_set(self.repo_id, self.component, f"schema-{name}")
                result = ingest_review(
                    root,
                    source_ref_set=refs,
                    verify_source_head=False,
                    artifact_file=report,
                    project_id=self.project_id,
                    project_key=self.project_key,
                    repo_id=self.repo_id,
                    repo_key=self.repo_key,
                    review_run_id=metadata["run_id"],
                    artifact_id=metadata["artifact_id"],
                    document_ref=(
                        f"repo:{self.repo_key}@{refs[0]['head']}:"
                        f"docs/audits/{report.name}"
                    ),
                    findings=findings,
                    expected_graph_heads="GENESIS",
                )

                self.assertEqual("complete", result["status"], result)
                self.assertTrue(result["appended"])
                self.assertEqual(
                    [findings[0]["producer_key"]],
                    [entry["producer_key"] for entry in result["case_mapping"]],
                )
                self.assertEqual(
                    ["new"], [entry["match"] for entry in result["case_mapping"]]
                )
                case_id = result["case_mapping"][0]["case_id"]
                graph = load_graph(root)
                self.assertEqual(
                    findings[0]["fingerprint"], graph.cases[case_id]["fingerprint"]
                )
                self.assertEqual(
                    case_id,
                    graph.review_projections[
                        (metadata["artifact_id"], findings[0]["producer_key"])
                    ]["case_id"],
                )

    def test_an_area_only_row_remains_unreadable(self) -> None:
        table = parse_findings_table(
            "## Findings\n\n"
            "| # | Area | Severity | Location | Problem | Recommendation |\n"
            "|---|------|----------|----------|---------|----------------|\n"
            "| 1 | 21. Output Parsing & Validation | medium | `lineage/x.py` | no type | add one |\n"
        )

        self.assertEqual(COLUMNS_UNREADABLE, table.state)
        self.assertEqual((), table.rows)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
