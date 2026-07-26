"""Public root-review ingress tests: source evidence, matching and blocking."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from lineage import create_snapshot, ingest_review, load_graph, review_case_fingerprint, root_review_preflight
from lineage.model import graph_heads


class ReviewIngressTests(unittest.TestCase):
    project_id = "project-review-ingress"
    project_key = "example/review-ingress"
    repo_id = "repo-review-ingress"
    repo_key = "github.com/example/review-ingress"
    component = "toolkit"

    def workspace(self) -> tuple[tempfile.TemporaryDirectory[str], Path, Path]:
        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-ingress-")
        base = Path(temporary.name)
        root = base / "repository"
        root.mkdir()
        (root / "src").mkdir()
        (root / "src" / "service.py").write_text("def run():\n    return 1\n", encoding="utf-8")
        report_directory = base / "artifacts"
        report_directory.mkdir()
        return temporary, root, report_directory

    def manifest(self, root: Path) -> dict[str, object]:
        return create_snapshot(
            root,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            component=self.component,
        )

    def request(
        self,
        manifest: dict[str, object],
        report: Path,
        *,
        run: str,
        artifact: str,
        findings: list[dict[str, str]],
        expected_graph_heads: object = "GENESIS",
    ):
        return ingest_review(
            report.parent.parent / "repository",
            snapshot_manifest=manifest,
            artifact_file=report,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id=run,
            artifact_id=artifact,
            document_ref=f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/audits/{artifact}.md",
            findings=findings,
            expected_graph_heads=expected_graph_heads,
        )

    def test_graphless_root_ingress_materializes_review_source_and_exact_match(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.manifest(root)
        fingerprint = review_case_fingerprint("extended-code-review", {"area": 5, "problem": "input validation"})
        report_one = artifacts / "code-review.md"
        report_one.write_text("# Code review\n\nFinding CR-1\n", encoding="utf-8")
        result = ingest_review(
            root,
            snapshot_manifest=manifest,
            artifact_file=report_one,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-code-root",
            artifact_id="artifact-code-root",
            document_ref=f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/audits/code-review.md",
            findings=[{"producer_key": "CR-1", "fingerprint": fingerprint, "title": "Input validation is absent"}],
        )
        self.assertEqual("complete", result["status"])
        self.assertTrue(result["appended"])
        graph = load_graph(root)
        case_id = result["case_mapping"][0]["case_id"]
        self.assertEqual(1, len(graph.runs))
        self.assertEqual(1, len(graph.artifacts))
        self.assertEqual(1, len(graph.cases))
        self.assertEqual(1, len(graph.observations))
        self.assertEqual("new", result["case_mapping"][0]["match"])
        self.assertEqual(case_id, graph.review_projections[("artifact-code-root", "CR-1")]["case_id"])

        report_two = artifacts / "code-rerun.md"
        report_two.write_text("# Code review rerun\n\nFinding CR-1\n", encoding="utf-8")
        rerun = ingest_review(
            root,
            snapshot_manifest=manifest,
            artifact_file=report_two,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-code-rerun",
            artifact_id="artifact-code-rerun",
            document_ref=f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/audits/code-rerun.md",
            findings=[{"producer_key": "CR-1", "fingerprint": fingerprint, "title": "Input validation is still absent"}],
            expected_graph_heads=graph_heads(root),
        )
        self.assertEqual("complete", rerun["status"])
        self.assertEqual(case_id, rerun["case_mapping"][0]["case_id"])
        self.assertEqual("exact", rerun["case_mapping"][0]["match"])
        self.assertEqual(1, len(load_graph(root).cases))

    def test_ambiguous_fingerprint_and_source_unavailable_append_nothing(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.manifest(root)
        report = artifacts / "report.md"
        report.write_text("# Report\n", encoding="utf-8")
        unavailable = ingest_review(
            root,
            snapshot_manifest=None,
            artifact_file=report,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-external-only",
            artifact_id="artifact-external-only",
            document_ref=f"repo:{self.repo_key}@sha256:{'0' * 64}:docs/audits/external.md",
            findings=[],
            source_available=False,
        )
        self.assertEqual("unavailable", unavailable["status"])
        self.assertFalse(unavailable["appended"])
        self.assertEqual(("GENESIS",), graph_heads(root))

        fingerprint = review_case_fingerprint("product-review", {"gap": "duplicate"})
        first = self.request(
            manifest,
            report,
            run="run-product-root",
            artifact="artifact-product-root",
            findings=[{"producer_key": "PR-1", "fingerprint": fingerprint, "title": "Product gap"}],
        )
        self.assertEqual("complete", first["status"])
        # The ingress itself prevents duplicates.  Simulate malformed historic
        # data through the append-only model only to prove a later producer
        # refuses to guess between equally plausible cases.
        graph = load_graph(root)
        from lineage.model import append_event, sha256

        append_event(
            root,
            {
                "event_id": "evt-duplicate-fingerprint",
                "event_type": "case_opened",
                "project": {"project_id": self.project_id, "project_key": self.project_key},
                "scope": [],
                "payload": {
                    "case_id": "case-duplicate-fingerprint",
                    "fingerprint": fingerprint,
                    "title": "Malformed duplicate",
                    "history_incomplete": False,
                },
            },
            graph.heads,
        )
        second_report = artifacts / "ambiguous.md"
        second_report.write_text("# Ambiguous\n", encoding="utf-8")
        ambiguous = self.request(
            manifest,
            second_report,
            run="run-product-ambiguous",
            artifact="artifact-product-ambiguous",
            findings=[{"producer_key": "PR-2", "fingerprint": fingerprint, "title": "Product gap again"}],
            expected_graph_heads=graph_heads(root),
        )
        self.assertEqual("invalid", ambiguous["status"])
        self.assertIn("AMBIGUOUS_CASE_FINGERPRINT", ambiguous["reasons"])

    def test_root_preflight_accepts_only_explicit_genesis_authority(self) -> None:
        temporary, root, _ = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.manifest(root)
        request = {
            "flow": "root-review",
            "project_id": self.project_id,
            "project_key": self.project_key,
            "repo_id": self.repo_id,
            "repo_key": self.repo_key,
            "source_ref_set": manifest["ref_set"],
            "review_run_id": "run-preflight-root",
            "artifact_id": "artifact-preflight-root",
            "document_ref": f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/audits/root.md",
            "expected_graph_heads": ["GENESIS"],
        }
        self.assertEqual("complete", root_review_preflight(root, request)["status"])
        request["expected_graph_heads"] = ["evt_not_genesis"]
        self.assertEqual("stale", root_review_preflight(root, request)["status"])

    def test_invalid_findings_do_not_initialize_a_graph(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.manifest(root)
        report = artifacts / "invalid-findings.md"
        report.write_text("# Invalid findings\n", encoding="utf-8")
        result = ingest_review(
            root,
            snapshot_manifest=manifest,
            artifact_file=report,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-invalid-findings",
            artifact_id="artifact-invalid-findings",
            document_ref=f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/audits/invalid-findings.md",
            findings=None,  # type: ignore[arg-type]
        )
        self.assertEqual("invalid", result["status"])
        self.assertFalse(result["appended"])
        self.assertEqual(("GENESIS",), graph_heads(root))


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
