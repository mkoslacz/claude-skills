"""Two vocabulary/plumbing repairs that were felt on every single invocation.

**The head always moved.** `current_refs` advanced only on integration, but
*everything* moves a working tree — most often the pipeline's own documentation
writes. So the graph fell behind after nearly every session and the next flow
had to append a three-event `manual_hotfix` movement record before doing its
job. Worse than the ceremony: a movement record's only evidence is a reason
string somebody typed, so the ledger filled with unfalsifiable prose. An ingress
already verifies the stated ref set against the actual clean git checkout, so it
holds strictly better evidence and now carries the head in its own atomic event.

**One word carried two predicates.** Every case closed as `verified_resolved`,
so a delivered feature was recorded as a repaired fault, and an attempt over a
capability had to supply a `root_cause_digest` for a fault that never existed.
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from lineage import (
    ingest_proposal,
    ingest_review,
    load_graph,
    review_case_fingerprint,
)
from lineage import GraphError
from lineage.git_head import current_git_ref_set
from lineage.model import graph_heads, sha256

from tests.lineage_test_support import LedgerHarness, ref_set


class Fixture(unittest.TestCase):
    project_id = "project-kind"
    project_key = "example/kind"
    repo_id = "repo-kind"
    repo_key = "github.com/example/kind"
    component = "app"

    def workspace(self) -> tuple[tempfile.TemporaryDirectory[str], Path, Path]:
        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-kind-")
        base = Path(temporary.name)
        root = base / "repository"
        root.mkdir()
        documents = base / "documents"
        documents.mkdir()
        return temporary, root, documents

    def item(self, producer: str, seed: str, title: str) -> list[dict]:
        return [
            {
                "producer_key": producer,
                "fingerprint": review_case_fingerprint(producer, {"seed": seed}),
                "title": title,
            }
        ]


class CaseKindTests(Fixture):
    def test_a_proposal_opens_a_capability_and_a_review_opens_a_defect(self) -> None:
        temporary, root, documents = self.workspace()
        self.addCleanup(temporary.cleanup)
        refs = ref_set(self.repo_id, self.component, "kind-base")

        proposal = documents / "proposal.md"
        proposal.write_text("# What to build\n\nCSV export.\n", encoding="utf-8")
        first = ingest_proposal(
            root,
            source_ref_set=refs,
            verify_source_head=False,
            artifact_file=proposal,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            proposal_run_id="run-prop",
            artifact_id="artifact-prop",
            document_ref=f"repo:{self.repo_key}@{refs[0]['head']}:docs/impl-guides/p.md",
            items=self.item("PROP-1", "csv", "CSV export"),
            expected_graph_heads="GENESIS",
        )
        self.assertEqual("complete", first["status"], first.get("reasons"))

        report = documents / "review.md"
        report.write_text("# Review\n\nA fault.\n", encoding="utf-8")
        second = ingest_review(
            root,
            source_ref_set=refs,
            verify_source_head=False,
            artifact_file=report,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-rev",
            artifact_id="artifact-rev",
            document_ref=f"repo:{self.repo_key}@{refs[0]['head']}:docs/audits/r.md",
            findings=self.item("CR-1", "fault", "A fault"),
            expected_graph_heads=graph_heads(root),
        )
        self.assertEqual("complete", second["status"], second.get("reasons"))

        graph = load_graph(root)
        kinds = {case["title"]: case["kind"] for case in graph.cases.values()}
        self.assertEqual({"CSV export": "capability", "A fault": "defect"}, kinds)

    def test_an_unknown_kind_is_refused_rather_than_coerced(self) -> None:
        from lineage.model import Graph, GraphError

        graph = Graph(events={}, topological_order=[], heads=())
        with self.assertRaises(GraphError) as caught:
            graph._apply_case_opened(
                {
                    "case_id": "case-bad",
                    "fingerprint": "sha256:" + "0" * 64,
                    "title": "Neither",
                    "kind": "wish",
                }
            )
        self.assertIn("INVALID_CASE_KIND:wish", str(caught.exception))

    def test_a_case_with_no_declared_kind_is_a_defect(self) -> None:
        # Every event written before `kind` existed must keep replaying to the
        # same state, or the ledger's history would change meaning under it.
        from lineage.model import Graph

        graph = Graph(events={}, topological_order=[], heads=())
        graph._apply_case_opened(
            {
                "case_id": "case-legacy",
                "fingerprint": "sha256:" + "1" * 64,
                "title": "Written before kinds existed",
            }
        )
        self.assertEqual("defect", graph.cases["case-legacy"]["kind"])


@unittest.skipUnless(shutil.which("git"), "the head carry binds to git")
class HeadCarryTests(Fixture):
    """The carry is only reachable through a git-verified source ref set.

    `verify_source_head=False` keeps the strict equality check, so these tests
    run against a real repository: the ingress compares the stated head to the
    actual clean checkout, and only that verification may carry the head.
    """

    def git_workspace(self) -> tuple[tempfile.TemporaryDirectory[str], Path, Path]:
        temporary, root, documents = self.workspace()
        # The ledger lands inside the audited checkout, so it must be ignored
        # or every ingest would dirty the tree it just verified.
        (root / ".gitignore").write_text(".review-lineage/\n", encoding="utf-8")
        (root / "src").mkdir()
        (root / "src" / "app.py").write_text(
            "def run():\n    return 1\n", encoding="utf-8"
        )
        self.git(root, "init", "-q")
        self.commit(root, "first commit")
        return temporary, root, documents

    @staticmethod
    def git(root: Path, *args: str) -> str:
        completed = subprocess.run(
            [
                "git",
                "-C",
                str(root),
                "-c",
                "user.name=lineage-test",
                "-c",
                "user.email=lineage-test@example.invalid",
                *args,
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        return completed.stdout.strip()

    def commit(self, root: Path, message: str) -> None:
        self.git(root, "add", "-A")
        self.git(root, "commit", "-qm", message)

    def current_refs(self, root: Path) -> list[dict]:
        return current_git_ref_set(root, repo_id=self.repo_id, component=self.component)

    def review(self, root: Path, documents: Path, name: str, heads) -> dict:
        report = documents / f"{name}.md"
        report.write_text(f"# Review {name}\n", encoding="utf-8")
        refs = self.current_refs(root)
        return ingest_review(
            root,
            source_ref_set=refs,
            artifact_file=report,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id=f"run-{name}",
            artifact_id=f"artifact-{name}",
            document_ref=f"repo:{self.repo_key}@{refs[0]['head']}:docs/audits/{name}.md",
            findings=self.item(f"CR-{name}", name, f"Finding {name}"),
            expected_graph_heads=heads,
        )

    def test_a_review_of_a_moved_tree_needs_no_movement_record(self) -> None:
        temporary, root, documents = self.git_workspace()
        self.addCleanup(temporary.cleanup)
        self.assertEqual(
            "complete", self.review(root, documents, "one", "GENESIS")["status"]
        )
        events_before = len(load_graph(root).events)

        # The ordinary end of any session: the audited tree moved to a new
        # commit nobody integrated through the pipeline.
        (root / "src" / "app.py").write_text(
            "def run():\n    return 2\n", encoding="utf-8"
        )
        self.commit(root, "moved outside the pipeline")

        outcome = self.review(root, documents, "two", graph_heads(root))
        self.assertEqual("complete", outcome["status"], outcome.get("reasons"))
        self.assertIn("CODE_HEAD_CARRIED_BY_OBSERVATION", outcome["warnings"])
        graph = load_graph(root)
        # One event, not the four a run/artifact/integration movement took.
        self.assertEqual(events_before + 1, len(graph.events))
        self.assertEqual(outcome["source_ref_set"], list(graph.current_refs.values()))

    def test_the_carry_is_recorded_as_observed_not_as_an_integration(self) -> None:
        temporary, root, documents = self.git_workspace()
        self.addCleanup(temporary.cleanup)
        self.review(root, documents, "one", "GENESIS")
        (root / "src" / "app.py").write_text(
            "def run():\n    return 3\n", encoding="utf-8"
        )
        self.commit(root, "moved again outside the pipeline")
        self.review(root, documents, "two", graph_heads(root))

        moves = load_graph(root).head_moves
        self.assertEqual(["observed"], [move["operation"] for move in moves])
        # It carries work forward, so a later verification can still reach an
        # attempt integrated before the move.
        from lineage.model import CARRY_FORWARD_OPERATIONS

        self.assertIn("observed", CARRY_FORWARD_OPERATIONS)

    def test_an_unmoved_tree_records_no_movement_at_all(self) -> None:
        temporary, root, documents = self.git_workspace()
        self.addCleanup(temporary.cleanup)
        self.review(root, documents, "one", "GENESIS")
        outcome = self.review(root, documents, "two", graph_heads(root))

        self.assertEqual("complete", outcome["status"])
        self.assertEqual([], outcome["warnings"])
        # An identity movement would be a permanent claim that code arrived when
        # it did not — the failure the contract warns about at length.
        self.assertEqual([], load_graph(root).head_moves)

    def test_a_hand_written_ref_set_still_gets_the_strict_check(self) -> None:
        # Only a caller that verified the actual checkout may carry the head.
        # A stated ref set may simply be an old request, and silently
        # retargeting it would append a move nobody verified.
        from lineage.ingress import root_review_preflight

        temporary, root, documents = self.git_workspace()
        self.addCleanup(temporary.cleanup)
        self.review(root, documents, "one", "GENESIS")
        stale_ref_set = [
            {
                **ref,
                "head": "sha256:" + "9" * 64,
                "content_digest": "sha256:" + "9" * 64,
                "tree": "tree:sha256:" + "9" * 64,
            }
            for ref in load_graph(root).current_refs.values()
        ]
        request = {
            "project_id": self.project_id,
            "project_key": self.project_key,
            "repo_id": self.repo_id,
            "repo_key": self.repo_key,
            "source_ref_set": stale_ref_set,
            "review_run_id": "run-three",
            "artifact_id": "artifact-three",
            "document_ref": f"repo:{self.repo_key}@sha256:{'9' * 64}:docs/audits/three.md",
            "expected_graph_heads": list(graph_heads(root)),
        }
        self.assertEqual("stale", root_review_preflight(root, request)["status"])


class CapabilityClosureTests(unittest.TestCase):
    """A delivered feature must not be recorded as a repaired fault."""

    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    def _deliver(
        self, kind: str, *, approach: str | None, root_cause: str | None
    ) -> dict:
        h = self.harness()
        case_id = f"case-{kind}"
        h.open_case(case_id, kind=kind)
        guide = h.guide(f"guide-{kind}", h.base_refs, case_ids=[case_id])
        after = ref_set(h.primary_repo_id, h.primary_component, f"after-{kind}")
        attempt_kwargs = (
            {"approach": approach}
            if approach is not None
            else {"root_cause": root_cause}
        )
        h.start_attempt(
            f"attempt-{kind}", guide, [case_id], h.base_refs, **attempt_kwargs
        )
        h.progress_attempt(f"attempt-{kind}", after)
        h.integrate(
            f"integration-{kind}",
            operation="cherry_pick",
            expected_refs=h.base_refs,
            result_refs=after,
            attempt_ids=[f"attempt-{kind}"],
            reason=f"deliver {kind}",
        )
        h.verify(
            f"verify-{kind}",
            guide_artifact_id=guide,
            attempt_ids=[f"attempt-{kind}"],
            refs=after,
            outcome="passed",
            case_results=[{"case_id": case_id, "result": "resolved"}],
        )
        return h.graph.cases[case_id]

    def test_a_capability_closes_as_delivered_not_as_resolved(self) -> None:
        case = self._deliver("capability", approach="build-the-export", root_cause=None)
        self.assertEqual("verified_delivered", case["outcome"])
        self.assertEqual("verified", case["evidence_state"])

    def test_a_defect_still_closes_as_resolved(self) -> None:
        case = self._deliver("defect", approach=None, root_cause="the-real-cause")
        self.assertEqual("verified_resolved", case["outcome"])

    def test_a_capability_attempt_may_not_claim_a_root_cause(self) -> None:
        h = self.harness()
        h.open_case("case-cap", kind="capability")
        guide = h.guide("guide-cap", h.base_refs, case_ids=["case-cap"])
        with self.assertRaises(GraphError) as caught:
            h.start_attempt(
                "attempt-cap", guide, ["case-cap"], h.base_refs, root_cause="invented"
            )
        self.assertIn("CAPABILITY_ATTEMPT_HAS_NO_ROOT_CAUSE", str(caught.exception))

    def test_a_capability_attempt_hashes_its_exact_approach_under_the_honest_wire_name(
        self,
    ) -> None:
        h = self.harness()
        h.open_case("case-cap-digest", kind="capability")
        guide = h.guide("guide-cap-digest", h.base_refs, case_ids=["case-cap-digest"])
        approach = "Generate CSV from the filtered report rows."

        event = h.start_attempt(
            "attempt-cap-digest",
            guide,
            ["case-cap-digest"],
            h.base_refs,
            approach=approach,
        )

        expected = sha256({"approach": approach})
        self.assertEqual(expected, event["payload"]["approach_digest"])
        self.assertNotIn("root_cause_digest", event["payload"])
        # The projection keeps its original storage name so old events and
        # consumers stay readable, while new input remains semantically honest.
        self.assertEqual(
            expected, h.graph.attempts["attempt-cap-digest"]["root_cause_digest"]
        )
        from lineage.projection import project_cases

        projected = project_cases(h.root, ["case-cap-digest"])
        self.assertEqual("complete", projected["status"], projected)
        self.assertEqual(
            expected, projected["cases"][0]["attempts"][0]["root_cause_digest"]
        )

    def test_a_defect_attempt_may_not_hide_behind_an_approach(self) -> None:
        h = self.harness()
        h.open_case("case-def", kind="defect")
        guide = h.guide("guide-def", h.base_refs, case_ids=["case-def"])
        with self.assertRaises(GraphError) as caught:
            h.start_attempt(
                "attempt-def",
                guide,
                ["case-def"],
                h.base_refs,
                approach="skip-the-diagnosis",
            )
        self.assertIn("DEFECT_ATTEMPT_REQUIRES_ROOT_CAUSE", str(caught.exception))


class ObservedMovementWriterTests(unittest.TestCase):
    """The writer's own guards, reached directly rather than through ingress.

    `ingest_review` only ever builds a movement block when the tree really
    moved, so these conditions are unreachable from it — which is exactly why
    they need testing here. They are the reason a caller cannot talk the graph
    into recording a move.
    """

    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    def test_an_identity_movement_is_refused(self) -> None:
        h = self.harness()
        graph = h.graph
        refs = h.base_refs
        graph._active_scope = h.scope(refs)
        with self.assertRaises(GraphError) as caught:
            graph._apply_observed_movement(
                {"expected_head_set": refs, "result_ref_set": refs}, refs
            )
        self.assertIn("OBSERVED_MOVEMENT_IS_IDENTITY", str(caught.exception))

    def test_the_new_head_must_be_the_tree_this_ingress_verified(self) -> None:
        h = self.harness()
        graph = h.graph
        with self.assertRaises(GraphError) as caught:
            graph._apply_observed_movement(
                {
                    "expected_head_set": h.base_refs,
                    "result_ref_set": ref_set(
                        h.primary_repo_id, h.primary_component, "invented"
                    ),
                },
                ref_set(h.primary_repo_id, h.primary_component, "actually-verified"),
            )
        self.assertIn(
            "OBSERVED_MOVEMENT_MUST_EQUAL_VERIFIED_SOURCE", str(caught.exception)
        )

    def test_no_movement_block_means_no_movement(self) -> None:
        h = self.harness()
        graph = h.graph
        graph._apply_observed_movement(None, h.base_refs)
        self.assertEqual([], graph.head_moves)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
