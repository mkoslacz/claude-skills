"""Conversion and UX producer contracts over the shared V4 review ingress."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from lineage import ingest_review, load_graph, review_case_fingerprint
from lineage.model import graph_heads

from tests.lineage_test_support import ref_set


class ConversionUxIngressContractTests(unittest.TestCase):
    project_id = "project-conversion-ux"
    project_key = "example/conversion-ux"
    repo_id = "repo-conversion-ux"
    repo_key = "github.com/example/conversion-ux"
    component = "application"

    def workspace(self) -> tuple[tempfile.TemporaryDirectory[str], Path, Path]:
        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-conversion-ux-")
        base = Path(temporary.name)
        root = base / "repository"
        root.mkdir()
        reports = base / "reports"
        reports.mkdir()
        return temporary, root, reports

    def source_refs(self) -> list[dict[str, str]]:
        return ref_set(self.repo_id, self.component, "conversion-ux-source")

    def ingress(
        self,
        root: Path,
        refs: list[dict[str, str]],
        report: Path,
        *,
        producer: str,
        producer_key: str,
        run_id: str,
        artifact_id: str,
        normalized_finding: dict[str, str],
        expected_graph_heads: object = "GENESIS",
    ) -> dict[str, object]:
        return ingest_review(
            root,
            source_ref_set=refs,
            verify_source_head=False,
            artifact_file=report,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id=run_id,
            artifact_id=artifact_id,
            document_ref=f"repo:{self.repo_key}@{refs[0]['head']}:docs/audits/{report.name}",
            findings=[
                {
                    "producer_key": producer_key,
                    "fingerprint": review_case_fingerprint(
                        producer, normalized_finding
                    ),
                    "title": normalized_finding["mechanism"],
                }
            ],
            expected_graph_heads=expected_graph_heads,
        )

    def test_conversion_sourceable_ingress_is_detached_from_the_report_bytes(
        self,
    ) -> None:
        temporary, root, reports = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.source_refs()
        report = reports / "conversion-review.md"
        report.write_text(
            "# Conversion Review\n\n## V4 source boundary\n"
            "- Planning authority: sourceable pending detached ingress receipt\n",
            encoding="utf-8",
        )
        final_bytes = report.read_bytes()
        normalized = {
            "area": "18",
            "step": "checkout",
            "location": "/checkout#payment",
            "mechanism": "payment error hides the recovery action",
        }
        result = self.ingress(
            root,
            refs,
            report,
            producer="conversion-review",
            producer_key="CONV-01",
            run_id="run-conversion-root",
            artifact_id="artifact-conversion-root",
            normalized_finding=normalized,
        )

        self.assertEqual("complete", result["status"])
        self.assertTrue(result["appended"])
        self.assertEqual(
            final_bytes,
            report.read_bytes(),
            "ingress must not mutate finalized report bytes",
        )
        self.assertNotIn(
            str(result["artifact_digest"]), report.read_text(encoding="utf-8")
        )
        mapping = result["case_mapping"]
        self.assertEqual("CONV-01", mapping[0]["producer_key"])
        self.assertNotEqual("CONV-01", mapping[0]["case_id"])
        self.assertEqual(refs, result["source_ref_set"])

    def test_external_only_ux_is_source_unavailable_and_appends_nothing(self) -> None:
        temporary, root, reports = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.source_refs()
        conversion_report = reports / "conversion-review.md"
        conversion_report.write_text("# Conversion Review\n", encoding="utf-8")
        conversion = self.ingress(
            root,
            refs,
            conversion_report,
            producer="conversion-review",
            producer_key="CONV-01",
            run_id="run-conversion-root",
            artifact_id="artifact-conversion-root",
            normalized_finding={
                "area": "18",
                "step": "checkout",
                "location": "/checkout",
                "mechanism": "recovery action is hidden",
            },
        )
        self.assertEqual("complete", conversion["status"])
        before_heads = graph_heads(root)
        external_report = reports / "ux-external-only.md"
        external_report.write_text(
            "# UX Review\n\nScreenshot-only audit\n", encoding="utf-8"
        )
        unavailable = ingest_review(
            root,
            source_ref_set=None,
            artifact_file=external_report,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-ux-external-only",
            artifact_id="artifact-ux-external-only",
            document_ref=f"repo:{self.repo_key}@{refs[0]['head']}:docs/audits/ux-external-only.md",
            findings=[],
            expected_graph_heads=before_heads,
            source_available=False,
        )

        self.assertEqual("unavailable", unavailable["status"])
        self.assertEqual(["SOURCE_UNAVAILABLE"], unavailable["reasons"])
        self.assertFalse(unavailable["appended"])
        self.assertEqual(
            before_heads,
            graph_heads(root),
            "source-unavailable review must append nothing",
        )
        self.assertNotIn(
            "artifact-ux-external-only",
            load_graph(root).artifacts,
            "an unadmitted external-only review must leave no planning source",
        )

    def test_ux_delta_not_observed_at_ref_retains_the_open_case_and_history(
        self,
    ) -> None:
        temporary, root, reports = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.source_refs()
        initial_report = reports / "ux-review-v1.md"
        initial_report.write_text("# UX Review — v1\n", encoding="utf-8")
        initial = self.ingress(
            root,
            refs,
            initial_report,
            producer="ux-review",
            producer_key="UX-01",
            run_id="run-ux-root",
            artifact_id="artifact-ux-root",
            normalized_finding={
                "area": "8",
                "screen": "Orders",
                "location": "/orders#retry",
                "mechanism": "failure state has no recovery action",
            },
        )
        self.assertEqual("complete", initial["status"])
        case_id = initial["case_mapping"][0]["case_id"]
        graph_before = load_graph(root)
        original_observations = list(graph_before.cases[case_id]["observations"])

        delta_report = reports / "ux-review-v2.md"
        delta_report.write_text(
            "# UX Review — v2\n\n## Status flow\n"
            "| not_observed_at_ref | UX-01 | exact reviewed ref |\n",
            encoding="utf-8",
        )
        delta = ingest_review(
            root,
            source_ref_set=refs,
            verify_source_head=False,
            artifact_file=delta_report,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-ux-delta",
            artifact_id="artifact-ux-delta",
            document_ref=f"repo:{self.repo_key}@{refs[0]['head']}:docs/audits/ux-review-v2.md",
            findings=[],
            expected_graph_heads=initial["graph_heads"],
        )
        self.assertEqual("complete", delta["status"])
        graph_after = load_graph(root)
        self.assertEqual("open", graph_after.cases[case_id]["outcome"])
        self.assertEqual(
            original_observations, graph_after.cases[case_id]["observations"]
        )
        self.assertIn(case_id, graph_after.cases)

    def test_producer_keys_are_stable_local_keys_and_skill_contracts_keep_boundaries(
        self,
    ) -> None:
        temporary, root, reports = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = self.source_refs()
        conversion_report = reports / "conversion-review.md"
        conversion_report.write_text("# Conversion Review\n", encoding="utf-8")
        conversion = self.ingress(
            root,
            refs,
            conversion_report,
            producer="conversion-review",
            producer_key="CONV-01",
            run_id="run-conversion-root",
            artifact_id="artifact-conversion-root",
            normalized_finding={
                "area": "10",
                "step": "evaluation",
                "location": "/offers",
                "mechanism": "price information is unavailable before commitment",
            },
        )
        ux_report = reports / "ux-review.md"
        ux_report.write_text("# UX Review\n", encoding="utf-8")
        ux = self.ingress(
            root,
            refs,
            ux_report,
            producer="ux-review",
            producer_key="UX-01",
            run_id="run-ux-root",
            artifact_id="artifact-ux-root",
            normalized_finding={
                "area": "10",
                "screen": "Offers",
                "location": "/offers",
                "mechanism": "price information is unavailable before commitment",
            },
            expected_graph_heads=conversion["graph_heads"],
        )
        self.assertEqual("complete", ux["status"])
        self.assertNotEqual("CONV-01", conversion["case_mapping"][0]["case_id"])
        self.assertNotEqual("UX-01", ux["case_mapping"][0]["case_id"])
        self.assertNotEqual(
            review_case_fingerprint("conversion-review", {"location": "/offers"}),
            review_case_fingerprint("ux-review", {"location": "/offers"}),
        )

        root_path = Path(__file__).resolve().parents[1]
        conversion_skill = (root_path / "conversion-review" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        ux_skill = (root_path / "ux-review" / "SKILL.md").read_text(encoding="utf-8")
        for skill, producer_key in ((conversion_skill, "CONV-nn"), (ux_skill, "UX-nn")):
            self.assertIn("source-unavailable / non-plannable", skill)
            self.assertIn("review_case_fingerprint", skill)
            self.assertIn(producer_key, skill)
            self.assertIn("not_observed_at_ref", skill)
            self.assertIn("detached receipt", skill)
            self.assertIn("only a valid `/impl-verify` flow", skill)
            self.assertIn(
                "Never add the result, digest, frontier, or mapping back", skill
            )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
