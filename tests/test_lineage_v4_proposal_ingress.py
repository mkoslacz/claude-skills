"""Operator proposals: new capability reaches the graph without an audit.

The route these tests cover exists because a pipeline that can only open a case
by auditing something can only ever repair.  Code also has to be *developed*,
and routing every wanted capability through a review made saying "build X" more
expensive than finding a bug.

What the route deliberately does **not** relax is the requirement a case has
always had: it traces to immutable bytes, bound to an exact tree, under a stated
frontier.  A proposal satisfies that by being written down and hashed, exactly
as a report is.  The thing that stays refused is a case with no artifact behind
it at all — a guide minting cases from its own cards.
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from lineage import (
    create_snapshot,
    ingest_proposal,
    ingest_review,
    load_graph,
    resolve,
    review_case_fingerprint,
)
from lineage.model import graph_heads


class ProposalIngressTests(unittest.TestCase):
    project_id = "project-proposal"
    project_key = "example/proposal"
    repo_id = "repo-proposal"
    repo_key = "github.com/example/proposal"
    component = "toolkit"

    def workspace(self) -> tuple[tempfile.TemporaryDirectory[str], Path, Path]:
        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-proposal-")
        base = Path(temporary.name)
        root = base / "repository"
        root.mkdir()
        (root / "src").mkdir()
        (root / "src" / "service.py").write_text(
            "def run():\n    return 1\n", encoding="utf-8"
        )
        documents = base / "artifacts"
        documents.mkdir()
        return temporary, root, documents

    def manifest(self, root: Path) -> dict:
        return create_snapshot(
            root,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            component=self.component,
        )

    def proposal_document(
        self, documents: Path, body: str = "Export bookings to CSV.\n"
    ) -> Path:
        path = documents / "proposal.md"
        path.write_text(f"# What to build\n\n{body}", encoding="utf-8")
        return path

    def ingest(
        self, root: Path, document: Path, manifest: dict, *, items, heads="GENESIS"
    ):
        return ingest_proposal(
            root,
            snapshot_manifest=manifest,
            artifact_file=document,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            proposal_run_id="run-proposal-1",
            artifact_id="artifact-proposal-1",
            document_ref=(
                f"repo:{self.repo_key}@{manifest['snapshot_digest']}"
                ":docs/impl-guides/proposal.md"
            ),
            items=items,
            expected_graph_heads=heads,
        )

    def one_item(self, title: str = "Export bookings to CSV") -> list[dict]:
        return [
            {
                "producer_key": "PROP-1",
                "fingerprint": review_case_fingerprint(
                    "impl-guide-proposal",
                    {"kind": "capability", "outcome": title.lower()},
                ),
                "title": title,
            }
        ]

    def test_an_operator_proposal_opens_a_case_with_no_review_anywhere(self) -> None:
        temporary, root, documents = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.manifest(root)
        result = self.ingest(
            root, self.proposal_document(documents), manifest, items=self.one_item()
        )

        self.assertEqual("complete", result["status"])
        self.assertTrue(result["appended"])
        graph = load_graph(root)
        self.assertEqual(1, len(graph.cases))
        self.assertEqual(1, len(graph.observations))
        self.assertEqual("new", result["case_mapping"][0]["match"])
        # The whole point: nothing in this graph is a review.
        self.assertEqual(
            {"proposal"},
            {artifact["artifact_type"] for artifact in graph.artifacts.values()},
        )
        self.assertEqual({"proposal"}, {run["run_type"] for run in graph.runs.values()})

    def test_the_proposal_is_a_plannable_guide_source(self) -> None:
        temporary, root, documents = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.manifest(root)
        result = self.ingest(
            root, self.proposal_document(documents), manifest, items=self.one_item()
        )
        case_id = result["case_mapping"][0]["case_id"]

        # Admission without plannability would be a case nobody can act on —
        # the exact defect `GUIDE_SOURCE_ARTIFACT_TYPES` was widened to prevent.
        outcome = resolve(
            root,
            {
                "flow": "impl-guide",
                "project_id": self.project_id,
                "project_key": self.project_key,
                "source_artifact_id": "artifact-proposal-1",
                "source_artifact_digest": result["artifact_digest"],
                "source_run_id": "run-proposal-1",
                "source_ref_set": result["source_ref_set"],
                "case_ids": [case_id],
                "expected_graph_heads": graph_heads(root),
            },
        )
        self.assertEqual("complete", outcome["status"], outcome.get("reasons"))

    def test_bytes_are_still_bound_so_a_dictated_case_is_not_a_caseless_case(
        self,
    ) -> None:
        temporary, root, documents = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.manifest(root)
        document = self.proposal_document(documents)
        result = self.ingest(root, document, manifest, items=self.one_item())
        recorded = load_graph(root).artifacts["artifact-proposal-1"]["content_digest"]

        # Editing the proposal after ingest must be detectable, or "the operator
        # said so" would be unfalsifiable and the artifact requirement cosmetic.
        document.write_text(
            "# What to build\n\nSomething else entirely.\n", encoding="utf-8"
        )
        from lineage.snapshot import file_digest

        self.assertNotEqual(recorded, file_digest(document))
        self.assertEqual(result["artifact_digest"], recorded)

    def test_a_stale_frontier_is_refused_exactly_as_it_is_for_a_review(self) -> None:
        temporary, root, documents = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.manifest(root)
        self.ingest(
            root, self.proposal_document(documents), manifest, items=self.one_item()
        )

        second = documents / "proposal-2.md"
        second.write_text("# What to build\n\nAdd a second thing.\n", encoding="utf-8")
        outcome = ingest_proposal(
            root,
            snapshot_manifest=manifest,
            artifact_file=second,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            proposal_run_id="run-proposal-2",
            artifact_id="artifact-proposal-2",
            document_ref=(
                f"repo:{self.repo_key}@{manifest['snapshot_digest']}"
                ":docs/impl-guides/proposal-2.md"
            ),
            items=self.one_item("Add a second thing"),
            expected_graph_heads="GENESIS",
        )
        self.assertNotEqual("complete", outcome["status"])
        self.assertFalse(outcome["appended"])

    def test_a_proposal_and_a_review_coexist_on_one_graph(self) -> None:
        temporary, root, documents = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.manifest(root)
        self.ingest(
            root, self.proposal_document(documents), manifest, items=self.one_item()
        )

        report = documents / "review.md"
        report.write_text("# Review\n\nA real defect.\n", encoding="utf-8")
        outcome = ingest_review(
            root,
            snapshot_manifest=manifest,
            artifact_file=report,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-review-1",
            artifact_id="artifact-review-1",
            document_ref=f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/audits/review.md",
            findings=[
                {
                    "producer_key": "CR-A01-abc",
                    "fingerprint": review_case_fingerprint(
                        "extended-code-review", {"area": 1}
                    ),
                    "title": "A real defect",
                }
            ],
            expected_graph_heads=graph_heads(root),
        )
        self.assertEqual("complete", outcome["status"], outcome.get("reasons"))
        graph = load_graph(root)
        self.assertEqual(2, len(graph.cases))
        self.assertEqual(
            {"proposal", "review"},
            {artifact["artifact_type"] for artifact in graph.artifacts.values()},
        )

    def test_a_mismatched_artifact_and_run_kind_is_refused_before_any_append(
        self,
    ) -> None:
        temporary, root, documents = self.workspace()
        self.addCleanup(temporary.cleanup)
        manifest = self.manifest(root)
        outcome = ingest_review(
            root,
            snapshot_manifest=manifest,
            artifact_file=self.proposal_document(documents),
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-mixed",
            artifact_id="artifact-mixed",
            document_ref=f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/audits/mixed.md",
            findings=self.one_item(),
            expected_graph_heads="GENESIS",
            artifact_type="proposal",
            run_type="review",
        )
        # Registering dictated bytes under a review run would let a proposal be
        # called an audit afterwards, which is the one confusion this pairing
        # exists to prevent.
        self.assertEqual("invalid", outcome["status"])
        self.assertEqual(
            ["INVALID_INGRESS_SOURCE_KIND:proposal/review"], outcome["reasons"]
        )
        self.assertFalse(outcome["appended"])
        self.assertEqual(("GENESIS",), tuple(graph_heads(root)))


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
