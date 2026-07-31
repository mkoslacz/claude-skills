"""End-to-end lean V4 flow over a real temporary git repository.

This is deliberately broader than unit-level state-machine coverage: it runs
the whole lean cycle the 2026-07-31 cutover left behind, on a real git
checkout, with every source admission verified against the actual clean HEAD.

The choreography is the real one a pipeline session performs: commit, admit,
commit the ledger, work, integrate, verify.  Only source admissions (review /
proposal ingests) require the clean-tree git proof; lifecycle appends and
artifact registrations bind to the graph's own refs.
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import Any

from lineage.cli import main
from lineage.digests import file_digest
from lineage.git_head import current_git_ref_set
from lineage.ingress import ingest_review, review_case_fingerprint
from lineage.linter import lint
from lineage.model import (
    append_lifecycle_event,
    append_verification_batch,
    load_graph,
    register_finalized_artifact,
    sha256,
)
from lineage.projection import summarize_cases


@unittest.skipUnless(shutil.which("git"), "the lean flow binds sources to git")
class LineageLeanEndToEndTests(unittest.TestCase):
    project_id = "project-lineage-e2e"
    project_key = "example/lineage-e2e"
    repo_id = "repo-lineage-e2e"
    repo_key = "github.com/example/lineage-e2e"
    component = "toolkit"

    def setUp(self) -> None:
        self._temporary = tempfile.TemporaryDirectory(prefix="lineage-e2e-")
        self.addCleanup(self._temporary.cleanup)
        self.root = Path(self._temporary.name)
        self.git("init", "-q")

    def git(self, *args: str) -> str:
        completed = subprocess.run(
            [
                "git",
                "-C",
                str(self.root),
                "-c",
                "user.name=lineage-e2e",
                "-c",
                "user.email=lineage-e2e@example.invalid",
                *args,
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        return completed.stdout.strip()

    def commit_all(self, message: str) -> None:
        self.git("add", "-A")
        self.git("commit", "-qm", message)

    def refs(self) -> list[dict[str, Any]]:
        return current_git_ref_set(
            self.root, repo_id=self.repo_id, component=self.component
        )

    def scope(self, ref_set: list[dict[str, Any]]) -> list[dict[str, str]]:
        return [
            {"repo_id": ref["repo_id"], "component": ref["component"]}
            for ref in ref_set
        ]

    def append(
        self,
        event_id: str,
        event_type: str,
        payload: dict[str, Any],
        ref_set: list[dict[str, Any]],
        heads,
    ) -> dict[str, Any]:
        return append_lifecycle_event(
            self.root,
            {
                "event_id": event_id,
                "event_type": event_type,
                "project": {
                    "project_id": self.project_id,
                    "project_key": self.project_key,
                },
                "scope": self.scope(ref_set),
                "payload": payload,
            },
            heads,
        )

    def write(self, relative: str, text: str) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_full_lean_cycle_on_a_real_git_repository(self) -> None:
        # ── 1. The reviewed tree: source plus a finalized review report. ──
        self.write("src/app.py", "def add(a, b):\n    return a - b\n")
        report = self.write(
            "docs/review.md",
            "# Review\n\n"
            "## Findings\n\n"
            "| # | Type | Severity | Location | Problem | Recommendation |\n"
            "|---|------|----------|----------|---------|----------------|\n"
            "| 1 | bug | high | src/app.py | add subtracts | fix operator |\n"
            "| 2 | gap | low | src/app.py | no docstring | add one |\n",
        )
        self.commit_all("source and review report")
        review_refs = self.refs()

        # ── 2. Bootstrap admission at GENESIS, git-verified. ──
        producer = "extended-code-review"
        findings = [
            {
                "producer_key": "art-review:finding-1",
                "fingerprint": review_case_fingerprint(
                    producer, {"problem": "add subtracts"}
                ),
                "title": "add subtracts",
            },
            {
                "producer_key": "art-review:finding-2",
                "fingerprint": review_case_fingerprint(
                    producer, {"problem": "no docstring"}
                ),
                "title": "no docstring",
            },
        ]
        admitted = ingest_review(
            self.root,
            source_ref_set=review_refs,
            artifact_file=report,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-review",
            artifact_id="art-review",
            document_ref=(
                f"repo:{self.repo_key}@{review_refs[0]['head']}:docs/review.md"
            ),
            findings=findings,
            expected_graph_heads="GENESIS",
        )
        self.assertEqual("complete", admitted["status"], admitted)
        case_ids = sorted(row["case_id"] for row in admitted["case_mapping"])
        self.assertEqual(2, len(case_ids))
        defect_case = admitted["case_mapping"][0]["case_id"]
        other_case = next(cid for cid in case_ids if cid != defect_case)
        heads = tuple(admitted["graph_heads"])

        # ── 3. Plan: register a guide over both cases from real bytes. ──
        guide = self.write(
            "docs/guide.md", "# Guide\n\nFix the operator; add the docstring.\n"
        )
        planning_run = self.append(
            "evt-run-plan",
            "run_recorded",
            {
                "run_id": "run-plan",
                "run_type": "planning",
                "ref_set": review_refs,
                "input_artifact_ids": ["art-review"],
                "status": "completed",
            },
            review_refs,
            heads,
        )
        heads = (planning_run["event_id"],)
        guide_event = register_finalized_artifact(
            self.root,
            {
                "event_id": "evt-artifact-guide",
                "event_type": "artifact_registered",
                "project": {
                    "project_id": self.project_id,
                    "project_key": self.project_key,
                },
                "scope": self.scope(review_refs),
                "payload": {
                    "artifact_id": "art-guide",
                    "artifact_type": "guide",
                    "document_ref": (
                        f"repo:{self.repo_key}@{review_refs[0]['head']}:docs/guide.md"
                    ),
                    "content_digest": file_digest(guide),
                    "ref_set": review_refs,
                    "run_id": "run-plan",
                    "based_on": ["art-review"],
                    "source_artifact_ids": ["art-review"],
                    "case_ids": case_ids,
                },
            },
            heads,
            guide,
        )
        heads = (guide_event["event_id"],)

        # ── 4. Attempt through the plain lifecycle writer (no header). ──
        attempt = self.append(
            "evt-attempt-fix",
            "attempt_started",
            {
                "attempt_id": "attempt-fix",
                "guide_artifact_id": "art-guide",
                "case_ids": case_ids,
                "hypothesis_id": "hypothesis-operator",
                "hypothesis_digest": sha256({"hypothesis": "wrong operator"}),
                "root_cause_digest": sha256({"root_cause": "minus for plus"}),
                "base_ref_set": review_refs,
                "head_ref_set": review_refs,
                "expected_head_set": review_refs,
            },
            review_refs,
            heads,
        )
        heads = (attempt["event_id"],)

        # The implementation lands as a real commit; its refs are the result.
        self.write("src/app.py", 'def add(a, b):\n    """Add."""\n    return a + b\n')
        self.commit_all("fix add")
        implemented_refs = self.refs()
        progress = self.append(
            "evt-progress-fix",
            "attempt_progressed",
            {
                "attempt_id": "attempt-fix",
                "case_ids": case_ids,
                "work_state": "implemented",
                "result_ref_set": implemented_refs,
                "evidence_state": "unverified",
                "evidence_digest": sha256({"evidence": "unit tests pass"}),
            },
            implemented_refs,
            heads,
        )
        heads = (progress["event_id"],)

        # ── 5. Integration moves the head; the commit itself is the proof. ──
        integration = self.append(
            "evt-integration-fix",
            "integration_recorded",
            {
                "operation": "merge",
                "expected_head_set": review_refs,
                "result_ref_set": implemented_refs,
                "attempt_ids": ["attempt-fix"],
                "case_ids": case_ids,
                "attempt_source_ref_sets": [
                    {
                        "attempt_id": "attempt-fix",
                        "result_ref_set": implemented_refs,
                        "progress_evidence_digest": sha256(
                            {"evidence": "unit tests pass"}
                        ),
                    }
                ],
            },
            implemented_refs,
            heads,
        )
        heads = (integration["event_id"],)
        graph = load_graph(self.root)
        self.assertEqual(
            {ref["head"] for ref in implemented_refs},
            {ref["head"] for ref in graph.current_refs.values()},
        )

        # ── 6. impl-verify closes through the one journaled batch route. ──
        verification_report = self.write("docs/verify.md", "# Verification\n\nNone.\n")
        common = {
            "project": {
                "project_id": self.project_id,
                "project_key": self.project_key,
            },
            "scope": self.scope(implemented_refs),
        }
        batch = append_verification_batch(
            self.root,
            run_event={
                "event_id": "evt-run-verify",
                "event_type": "run_recorded",
                **common,
                "payload": {
                    "run_id": "run-verify",
                    "run_type": "verification",
                    "ref_set": implemented_refs,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
            },
            artifact_event={
                "event_id": "evt-artifact-verify",
                "event_type": "artifact_registered",
                **common,
                "payload": {
                    "artifact_id": "art-verify",
                    "artifact_type": "verification_report",
                    "document_ref": (
                        f"repo:{self.repo_key}@{implemented_refs[0]['head']}:"
                        "docs/verify.md"
                    ),
                    "content_digest": file_digest(verification_report),
                    "ref_set": implemented_refs,
                    "run_id": "run-verify",
                    "based_on": [],
                },
            },
            observation_events=[
                {
                    "event_id": f"evt-observation-verify-{index}",
                    "event_type": "observation_recorded",
                    **common,
                    "payload": {
                        "observation_id": f"observation-verify-{index}",
                        "artifact_id": "art-verify",
                        "run_id": "run-verify",
                        "case_id": case_id,
                        "status": status,
                        "ref_set": implemented_refs,
                    },
                }
                for index, (case_id, status) in enumerate(
                    [(defect_case, "not_observed"), (other_case, "persists")],
                    start=1,
                )
            ],
            verification_event={
                "event_id": "evt-verification",
                "event_type": "verification_recorded",
                **common,
                "payload": {
                    "verify_artifact_id": "art-verify",
                    "verification_run_id": "run-verify",
                    "guide_artifact_id": "art-guide",
                    "attempt_ids": ["attempt-fix"],
                    "verified_ref_set": implemented_refs,
                    "outcome": "partial",
                    "emitted_by": "impl-verify",
                    "case_results": [
                        {"case_id": defect_case, "result": "resolved"},
                        {"case_id": other_case, "result": "unresolved"},
                    ],
                },
            },
            expected_heads=heads,
            artifact_file=verification_report,
        )
        heads = (batch[-1]["event_id"],)
        graph = load_graph(self.root)
        self.assertEqual("verified_resolved", graph.cases[defect_case]["outcome"])
        self.assertEqual("open", graph.cases[other_case]["outcome"])
        self.assertEqual("failed", graph.cases[other_case]["evidence_state"])

        # ── 7. A delta review admits at the moved head, git-verified again. ──
        delta = self.write(
            "docs/review-delta.md",
            "# Delta review\n\n## Findings\n\nNone.\n",
        )
        self.commit_all("ledger, verification, delta review")
        delta_refs = self.refs()
        delta_admitted = ingest_review(
            self.root,
            source_ref_set=delta_refs,
            artifact_file=delta,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-review-delta",
            artifact_id="art-review-delta",
            document_ref=(
                f"repo:{self.repo_key}@{delta_refs[0]['head']}:docs/review-delta.md"
            ),
            findings=[],
            expected_graph_heads=list(heads),
        )
        self.assertEqual("complete", delta_admitted["status"], delta_admitted)
        # The delta head was ahead of the graph's refs: the admission carries
        # it as an observed movement rather than refusing the fresh tree.
        graph = load_graph(self.root)
        self.assertEqual(
            {ref["head"] for ref in delta_refs},
            {ref["head"] for ref in graph.current_refs.values()},
        )

        # ── 8. The census and the linter agree about the whole story. ──
        census = summarize_cases(self.root)
        self.assertEqual("complete", census["status"])
        self.assertEqual(2, census["case_count"])
        self.assertEqual(1, census["active_case_count"])
        self.assertEqual(
            [other_case],
            sorted(
                case_id
                for case_ids in census["active_cases"].values()
                for case_id in case_ids
            ),
        )
        health = lint(self.root)
        self.assertEqual("complete", health["status"])
        self.assertEqual([], health["unadmitted_findings_rows"])

        # ── 9. Byte tampering of a registered report is loudly visible. ──
        report.write_text("# Review\n\nedited after registration\n", encoding="utf-8")
        tampered = lint(self.root)
        self.assertIn(
            "ARTIFACT_BYTES_MUTATED:art-review",
            [
                warning
                for warning in tampered["warnings"]
                if warning.startswith("ARTIFACT_BYTES_MUTATED")
            ],
        )

        # ── 10. gc clears leftover pending staging and nothing else. ──
        staging = self.root / ".review-lineage" / "pending" / "leftover.json"
        staging.parent.mkdir(parents=True, exist_ok=True)
        staging.write_text("{}", encoding="utf-8")
        exit_code = main(["gc", "--root", str(self.root)])
        self.assertEqual(0, exit_code)
        self.assertFalse(staging.parent.exists())
        self.assertEqual(
            "complete", lint(self.root)["status"], "gc must not touch the ledger"
        )


if __name__ == "__main__":
    unittest.main()
