"""Partial-bootstrap roots: a graph started from what a skill already had.

The routing preflight promises a cheap admission, and the state that needs it
most is a repository whose only code-observing artifact is a verification or
implementation report.  Admitting one is legal and produces an ordinary graph;
what makes it different is a marker on the root and a warning every skill sees,
recommending the full review that was never run.
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from typing import Any

from lineage import (
    create_snapshot,
    ingest_review,
    load_graph,
    resolve,
    review_case_fingerprint,
)
from lineage.linter import lint
from lineage.model import ROOT_BOOTSTRAP_SOURCE_KINDS

WARNING_PREFIX = "ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:"


class PartialBootstrapTests(unittest.TestCase):
    project_id = "project-partial-bootstrap"
    project_key = "example/partial-bootstrap"
    repo_id = "repo-partial-bootstrap"
    repo_key = "github.com/example/partial-bootstrap"
    component = "toolkit"

    def workspace(self) -> tuple[tempfile.TemporaryDirectory[str], Path, Path]:
        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-partial-")
        base = Path(temporary.name)
        root = base / "repository"
        root.mkdir()
        (root / "src").mkdir()
        (root / "src" / "scanner.py").write_text(
            "def walk():\n    return 1\n", encoding="utf-8"
        )
        artifacts = base / "artifacts"
        artifacts.mkdir()
        return temporary, root, artifacts

    def manifest(self, root: Path) -> dict[str, Any]:
        return create_snapshot(
            root, repo_id=self.repo_id, repo_key=self.repo_key, component=self.component
        )

    def ingest(
        self,
        root: Path,
        manifest: dict[str, Any],
        report: Path,
        *,
        run: str = "run-verify-root",
        artifact: str = "artifact-verify-root",
        findings: list[dict[str, str]] | None = None,
        bootstrap: Any = None,
        expected_graph_heads: Any = "GENESIS",
    ) -> dict[str, Any]:
        if findings is None:
            findings = [
                {
                    "producer_key": f"{artifact}:finding-1",
                    "fingerprint": review_case_fingerprint(
                        "impl-verify",
                        {
                            "type": "broken product invariant",
                            "severity": "high",
                            "location": "progressreporter",
                            "problem": "status file goes stale inside one blocking read",
                        },
                    ),
                    "title": "Progress publication is bound to the work loop",
                }
            ]
        return ingest_review(
            root,
            snapshot_manifest=manifest,
            artifact_file=report,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id=run,
            artifact_id=artifact,
            document_ref=f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/impl-guides/{artifact}.md",
            findings=findings,
            expected_graph_heads=expected_graph_heads,
            bootstrap=bootstrap,
        )

    def report(self, artifacts: Path, name: str = "verify-report.md") -> Path:
        path = artifacts / name
        path.write_text(
            "# Verification report\n\n| # | Type |\n|---|---|\n| 1 | invariant |\n",
            encoding="utf-8",
        )
        return path

    def test_verification_report_bootstraps_a_root_that_warns_but_does_not_block(
        self,
    ) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.manifest(root)

        result = self.ingest(
            root,
            manifest,
            self.report(artifacts),
            bootstrap={
                "source_kind": "verification_report",
                "reason": "no review exists; findings were observed by running the tree",
            },
        )

        self.assertEqual(result["status"], "complete", result)
        self.assertTrue(result["appended"])
        graph = load_graph(root)
        self.assertEqual(graph.root_bootstrap["source_kind"], "verification_report")
        self.assertEqual(len(graph.cases), 1)

        integrity = lint(root)
        self.assertEqual(integrity["status"], "complete", integrity)
        self.assertIn(WARNING_PREFIX + "verification_report", integrity["warnings"])

        case_id = next(iter(graph.cases))
        planning = resolve(
            root,
            {
                "flow": "impl-guide",
                "project_id": self.project_id,
                "project_key": self.project_key,
                "expected_graph_heads": list(graph.heads),
                "source_artifact_id": "artifact-verify-root",
                "source_artifact_digest": graph.artifacts["artifact-verify-root"][
                    "content_digest"
                ],
                "source_run_id": "run-verify-root",
                "source_ref_set": manifest["ref_set"],
                "case_ids": [case_id],
            },
        )
        # The whole point of the marker: planning continues on a real case, and
        # carries the recommendation instead of being blocked by it.
        self.assertEqual(planning["status"], "complete", planning)
        self.assertIn(WARNING_PREFIX + "verification_report", planning["warnings"])

    def test_full_review_root_stays_silent(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.manifest(root)

        result = self.ingest(
            root, manifest, self.report(artifacts, "code-review.md"), bootstrap=None
        )

        self.assertEqual(result["status"], "complete", result)
        self.assertIsNone(load_graph(root).root_bootstrap)
        integrity = lint(root)
        self.assertEqual(integrity["warnings"], [])

    def test_unknown_source_kind_is_rejected_and_appends_nothing(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.manifest(root)

        result = self.ingest(
            root,
            manifest,
            self.report(artifacts),
            bootstrap={
                "source_kind": "impl_guide",
                "reason": "a plan is not an observation",
            },
        )

        self.assertEqual(result["status"], "invalid", result)
        self.assertIn(
            "UNKNOWN_ROOT_BOOTSTRAP_SOURCE_KIND:impl_guide", result["reasons"]
        )
        self.assertFalse(result["appended"])
        self.assertFalse((root / ".review-lineage").exists())

    def test_reason_is_required_because_the_warning_is_read_by_a_person(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.manifest(root)

        result = self.ingest(
            root,
            manifest,
            self.report(artifacts),
            bootstrap={"source_kind": "verification_report"},
        )

        self.assertEqual(result["status"], "invalid", result)
        self.assertIn("INVALID_ROOT_BOOTSTRAP:bootstrap", result["reasons"])
        self.assertFalse((root / ".review-lineage").exists())

    def test_marker_cannot_be_added_to_an_existing_graph(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.manifest(root)
        first = self.ingest(
            root, manifest, self.report(artifacts, "code-review.md"), bootstrap=None
        )
        self.assertEqual(first["status"], "complete", first)
        heads = list(load_graph(root).heads)

        later = self.ingest(
            root,
            manifest,
            self.report(artifacts, "verify-report.md"),
            run="run-verify-later",
            artifact="artifact-verify-later",
            findings=[
                {
                    "producer_key": "artifact-verify-later:finding-1",
                    "fingerprint": review_case_fingerprint(
                        "impl-verify", {"problem": "a later observation"}
                    ),
                    "title": "A later observation",
                }
            ],
            bootstrap={
                "source_kind": "verification_report",
                "reason": "retrofitting a marker",
            },
            expected_graph_heads=heads,
        )

        self.assertEqual(later["status"], "invalid", later)
        self.assertIn("BOOTSTRAP_FLAG_REQUIRES_GENESIS", later["reasons"])
        self.assertIsNone(load_graph(root).root_bootstrap)

    def test_every_declared_source_kind_is_admissible_and_names_itself(self) -> None:
        for source_kind in sorted(ROOT_BOOTSTRAP_SOURCE_KINDS):
            with self.subTest(source_kind=source_kind):
                temporary, root, artifacts = self.workspace()
                self.addCleanup(temporary.cleanup)
                manifest = self.manifest(root)
                result = self.ingest(
                    root,
                    manifest,
                    self.report(artifacts),
                    bootstrap={
                        "source_kind": source_kind,
                        "reason": "bootstrapped from what the invocation had",
                    },
                )
                self.assertEqual(result["status"], "complete", result)
                self.assertIn(WARNING_PREFIX + source_kind, lint(root)["warnings"])

    def test_the_recommendation_reaches_the_flows_that_own_their_preflight(
        self,
    ) -> None:
        """`root-review` and `merge-reviews` never reach `resolve_graph`.

        `resolve` routes both to their own root-aware preflights in
        `lineage/ingress.py`, so a warning attached inside `resolve_graph`
        skipped exactly the five skills that would *cure* a partial root by
        running the full review it recommends.  The attachment therefore lives
        at the public entry point, and this pins it there.
        """

        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.manifest(root)
        self.ingest(
            root,
            manifest,
            self.report(artifacts),
            bootstrap={
                "source_kind": "verification_report",
                "reason": "only a verify report exists",
            },
        )
        heads = list(load_graph(root).heads)
        expected = WARNING_PREFIX + "verification_report"

        review = resolve(
            root,
            {
                "flow": "root-review",
                "project_id": self.project_id,
                "project_key": self.project_key,
                "repo_id": self.repo_id,
                "repo_key": self.repo_key,
                "expected_graph_heads": heads,
                "source_ref_set": manifest["ref_set"],
                "review_run_id": "run-review-2",
                "artifact_id": "artifact-review-2",
                "document_ref": f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/audits/review-2.md",
            },
        )
        self.assertEqual(review["status"], "complete", review)
        self.assertIn(expected, review["warnings"])

        merge = resolve(
            root,
            {
                "flow": "merge-reviews",
                "project_id": self.project_id,
                "project_key": self.project_key,
                "expected_graph_heads": heads,
                "source_ref_set": manifest["ref_set"],
                "merge_run_id": "run-merge-1",
                "artifact_id": "artifact-merge-1",
                "document_ref": f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/audits/merge-1.md",
                "source_artifacts": [],
            },
        )
        # Its own gate still rejects an empty source set; the recommendation
        # rides along regardless, because it describes the graph, not the request.
        self.assertNotEqual(merge["status"], "complete")
        self.assertIn(expected, merge["warnings"])

    def test_a_full_root_leaves_every_preflight_silent(self) -> None:
        temporary, root, artifacts = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.manifest(root)
        self.ingest(root, manifest, self.report(artifacts))
        review = resolve(
            root,
            {
                "flow": "root-review",
                "project_id": self.project_id,
                "project_key": self.project_key,
                "repo_id": self.repo_id,
                "repo_key": self.repo_key,
                "expected_graph_heads": list(load_graph(root).heads),
                "source_ref_set": manifest["ref_set"],
                "review_run_id": "run-review-2",
                "artifact_id": "artifact-review-2",
                "document_ref": f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/audits/review-2.md",
            },
        )
        self.assertEqual(review["status"], "complete", review)
        self.assertEqual(
            [w for w in review["warnings"] if w.startswith(WARNING_PREFIX)], []
        )

    def test_a_guide_is_not_an_admissible_bootstrap_source(self) -> None:
        # Stated as a test because it is the one exclusion an eager caller will
        # try: a guide states intent nobody observed against code.
        self.assertNotIn("guide", ROOT_BOOTSTRAP_SOURCE_KINDS)
        self.assertNotIn("impl_guide", ROOT_BOOTSTRAP_SOURCE_KINDS)


if __name__ == "__main__":
    unittest.main()
