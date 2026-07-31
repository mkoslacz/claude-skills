"""End-to-end V4 lineage flow over a real temporary repository.

This is deliberately broader than unit-level state-machine coverage.  It
starts with four finalized producer reports, carries their detached receipts
through an explicit merge and guide, then proves the lifecycle remains sound
across a subset attempt, mixed verification, retry, regression, byte tamper
detection, and a single-head recovery receipt.
"""

from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path
from typing import Any

from lineage import (
    append_verification_event,
    create_snapshot,
    ingest_merged_review,
    ingest_review,
    load_graph,
    register_finalized_artifact,
    resolve,
    review_case_fingerprint,
    verify_finalized_artifact,
)
from lineage.linter import lint

# `append_event` is package-internal: it refuses only the verification closure,
# so it is reached through `lineage.model` rather than the package surface. This
# harness needs that layer deliberately — it appends `integration_recorded`
# without the receipt-bytes proof, to build states the public writers refuse.
from lineage.model import append_event, graph_heads
from lineage.snapshot import file_digest


class LineageV4EndToEndTests(unittest.TestCase):
    project_id = "project-lineage-e2e"
    project_key = "example/lineage-e2e"
    repo_id = "repo-lineage-e2e"
    repo_key = "github.com/example/lineage-e2e"
    component = "toolkit"

    @staticmethod
    def digest(value: str) -> str:
        return "sha256:" + hashlib.sha256(value.encode("utf-8")).hexdigest()

    @staticmethod
    def scope(ref_set: list[dict[str, Any]]) -> list[dict[str, str]]:
        return [
            {"repo_id": ref["repo_id"], "component": ref["component"]}
            for ref in ref_set
        ]

    def event(
        self,
        event_id: str,
        event_type: str,
        payload: dict[str, Any],
        ref_set: list[dict[str, Any]],
    ) -> dict[str, Any]:
        return {
            "event_id": event_id,
            "event_type": event_type,
            "project": {"project_id": self.project_id, "project_key": self.project_key},
            "scope": self.scope(ref_set),
            "payload": payload,
        }

    def append(
        self,
        root: Path,
        event_id: str,
        event_type: str,
        payload: dict[str, Any],
        ref_set: list[dict[str, Any]],
    ) -> dict[str, Any]:
        return append_event(
            root, self.event(event_id, event_type, payload, ref_set), graph_heads(root)
        )

    def record_final_artifact(
        self,
        root: Path,
        artifacts: Path,
        *,
        run_id: str,
        run_type: str,
        artifact_id: str,
        artifact_type: str,
        ref_set: list[dict[str, Any]],
        contents: str,
        based_on: list[str] | None = None,
        case_ids: list[str] | None = None,
        source_artifact_ids: list[str] | None = None,
    ) -> tuple[Path, str]:
        """Finalize a non-review artifact before registering its byte digest."""

        based_on = based_on or []
        self.append(
            root,
            f"evt-{run_id}",
            "run_recorded",
            {
                "run_id": run_id,
                "run_type": run_type,
                "ref_set": ref_set,
                "input_artifact_ids": based_on,
                "status": "completed",
            },
            ref_set,
        )
        artifact_file = artifacts / f"{artifact_id}.md"
        artifact_file.write_text(contents, encoding="utf-8")
        payload: dict[str, Any] = {
            "artifact_id": artifact_id,
            "artifact_type": artifact_type,
            "document_ref": (
                f"repo:{self.repo_key}@{ref_set[0]['content_digest']}:docs/e2e/{artifact_id}.md"
            ),
            "content_digest": file_digest(artifact_file),
            "ref_set": ref_set,
            "run_id": run_id,
            "based_on": based_on,
        }
        if case_ids is not None:
            payload["case_ids"] = case_ids
        if source_artifact_ids is not None:
            payload["source_artifact_ids"] = source_artifact_ids
        register_finalized_artifact(
            root,
            self.event(f"evt-{artifact_id}", "artifact_registered", payload, ref_set),
            graph_heads(root),
            artifact_file,
        )
        return artifact_file, payload["content_digest"]

    def append_attempt(
        self,
        root: Path,
        *,
        attempt_id: str,
        guide_id: str,
        guide_digest: str,
        guide_run_id: str,
        case_ids: list[str],
        ref_set: list[dict[str, Any]],
        hypothesis: str,
        root_cause: str,
    ) -> dict[str, Any]:
        gate = resolve(
            root,
            {
                "flow": "start-impl",
                "project_id": self.project_id,
                "project_key": self.project_key,
                "expected_graph_heads": list(graph_heads(root)),
                "guide_artifact_id": guide_id,
                "guide_artifact_digest": guide_digest,
                "guide_run_id": guide_run_id,
                "attempt_id": attempt_id,
                "mode": "create",
                "case_ids": case_ids,
                "expected_head_set": ref_set,
            },
        )
        self.assertEqual("complete", gate["status"], gate)
        self.append(
            root,
            f"evt-{attempt_id}",
            "attempt_started",
            {
                "attempt_id": attempt_id,
                "guide_artifact_id": guide_id,
                "case_ids": case_ids,
                "hypothesis_id": hypothesis,
                "hypothesis_digest": self.digest(hypothesis),
                "root_cause_digest": self.digest(root_cause),
                "base_ref_set": ref_set,
                "head_ref_set": ref_set,
                "expected_head_set": ref_set,
            },
            ref_set,
        )
        return gate

    def append_progress(
        self,
        root: Path,
        *,
        attempt_id: str,
        case_ids: list[str],
        result_ref_set: list[dict[str, Any]],
        evidence_label: str,
    ) -> str:
        evidence_digest = self.digest(evidence_label)
        self.append(
            root,
            f"evt-progress-{attempt_id}",
            "attempt_progressed",
            {
                "attempt_id": attempt_id,
                "case_ids": case_ids,
                "work_state": "implemented",
                "result_ref_set": result_ref_set,
                "evidence_state": "unverified",
                "evidence_digest": evidence_digest,
            },
            result_ref_set,
        )
        return evidence_digest

    def append_integration(
        self,
        root: Path,
        artifacts: Path,
        *,
        name: str,
        expected_ref_set: list[dict[str, Any]],
        result_ref_set: list[dict[str, Any]],
        attempt_ids: list[str],
        case_ids: list[str],
        progress_evidence: dict[str, str],
        operation: str = "merge",
    ) -> None:
        proof_run_id = f"run-e2e-integration-proof-{name}"
        proof_artifact_id = f"artifact-e2e-integration-proof-{name}"
        _, proof_digest = self.record_final_artifact(
            root,
            artifacts,
            run_id=proof_run_id,
            run_type="integration",
            artifact_id=proof_artifact_id,
            artifact_type="integration_receipt",
            ref_set=result_ref_set,
            contents=f"# Integration proof {name}\n",
        )
        payload: dict[str, Any] = {
            "operation": operation,
            "expected_head_set": expected_ref_set,
            "result_ref_set": result_ref_set,
            "attempt_ids": attempt_ids,
            "attempt_source_ref_sets": [
                {
                    "attempt_id": attempt_id,
                    "result_ref_set": result_ref_set,
                    "progress_evidence_digest": progress_evidence[attempt_id],
                }
                for attempt_id in attempt_ids
            ],
            "case_ids": case_ids,
            "integration_proof_run_id": proof_run_id,
            "integration_proof_artifact_id": proof_artifact_id,
            "integration_proof_digest": proof_digest,
        }
        if operation != "merge":
            payload["reason"] = (
                "The tested integration intentionally changes the canonical snapshot."
            )
        self.append(
            root,
            f"evt-e2e-integration-{name}",
            "integration_recorded",
            payload,
            result_ref_set,
        )

    def record_verification(
        self,
        root: Path,
        artifacts: Path,
        *,
        name: str,
        guide_id: str,
        guide_digest: str,
        guide_run_id: str,
        attempt_ids: list[str],
        case_results: list[dict[str, str]],
        ref_set: list[dict[str, Any]],
    ) -> tuple[str, str]:
        case_ids = [result["case_id"] for result in case_results]
        verification_run_id = f"run-e2e-verification-{name}"
        verification_artifact_id = f"artifact-e2e-verification-{name}"
        prepare = resolve(
            root,
            {
                "flow": "impl-verify",
                "project_id": self.project_id,
                "project_key": self.project_key,
                "expected_graph_heads": list(graph_heads(root)),
                "guide_artifact_id": guide_id,
                "guide_artifact_digest": guide_digest,
                "guide_run_id": guide_run_id,
                "attempt_ids": attempt_ids,
                "case_ids": case_ids,
                "verified_ref_set": ref_set,
                "verification_phase": "prepare",
                "verification_run_id": verification_run_id,
                "verify_artifact_id": verification_artifact_id,
            },
        )
        self.assertEqual("complete", prepare["status"], prepare)
        _, verification_digest = self.record_final_artifact(
            root,
            artifacts,
            run_id=verification_run_id,
            run_type="verification",
            artifact_id=verification_artifact_id,
            artifact_type="verification_report",
            ref_set=ref_set,
            contents=f"# Verification {name}\n",
        )
        observation_status = {"resolved": "not_observed", "unresolved": "persists"}
        for index, result in enumerate(case_results, start=1):
            self.append(
                root,
                f"evt-e2e-observation-{name}-{index}",
                "observation_recorded",
                {
                    "observation_id": f"observation-e2e-{name}-{index}",
                    "artifact_id": verification_artifact_id,
                    "run_id": verification_run_id,
                    "case_id": result["case_id"],
                    "status": observation_status[result["result"]],
                    "ref_set": ref_set,
                },
                ref_set,
            )
        outcome = (
            "passed"
            if all(result["result"] == "resolved" for result in case_results)
            else "partial"
        )
        verification_event = self.event(
            f"evt-e2e-verification-{name}",
            "verification_recorded",
            {
                "verify_artifact_id": verification_artifact_id,
                "verification_run_id": verification_run_id,
                "guide_artifact_id": guide_id,
                "attempt_ids": attempt_ids,
                "verified_ref_set": ref_set,
                "outcome": outcome,
                "case_results": case_results,
            },
            ref_set,
        )
        appended = append_verification_event(
            root, verification_event, graph_heads(root)
        )
        self.assertEqual("impl-verify", appended["payload"]["emitted_by"])
        recorded = resolve(
            root,
            {
                "flow": "impl-verify",
                "project_id": self.project_id,
                "project_key": self.project_key,
                "expected_graph_heads": list(graph_heads(root)),
                "guide_artifact_id": guide_id,
                "guide_artifact_digest": guide_digest,
                "guide_run_id": guide_run_id,
                "attempt_ids": attempt_ids,
                "case_ids": case_ids,
                "verified_ref_set": ref_set,
                "verification_phase": "recorded",
                "verification_run_id": verification_run_id,
                "verify_artifact_id": verification_artifact_id,
                "verify_artifact_digest": verification_digest,
            },
        )
        self.assertEqual("complete", recorded["status"], recorded)
        return verification_run_id, verification_artifact_id

    def test_full_lifecycle_preserves_authority_and_open_work(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-e2e-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name) / "repository"
        root.mkdir()
        (root / "src").mkdir()
        source_file = root / "src" / "service.py"
        source_file.write_text("def run():\n    return 1\n", encoding="utf-8")
        artifacts = Path(temporary.name) / "artifacts"
        artifacts.mkdir()

        initial = create_snapshot(
            root,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            component=self.component,
        )
        initial_ref_set = initial["ref_set"]
        producers = (
            ("code", "extended-code-review", "CR-1", "Input validation is absent"),
            ("product", "product-review", "PR-1", "Self-service recovery is absent"),
            (
                "conversion",
                "conversion-review",
                "CONV-1",
                "Checkout confirmation loses the next step",
            ),
            ("ux", "ux-review", "UX-1", "Recovery state is not explained"),
        )
        reports: dict[str, dict[str, Any]] = {}
        for name, producer, producer_key, title in producers:
            report = artifacts / f"{name}-review.md"
            report.write_text(f"# {name.title()} review\n\n{title}\n", encoding="utf-8")
            fingerprint = review_case_fingerprint(
                producer, {"title": title, "key": producer_key}
            )
            result = ingest_review(
                root,
                snapshot_manifest=initial,
                artifact_file=report,
                project_id=self.project_id,
                project_key=self.project_key,
                repo_id=self.repo_id,
                repo_key=self.repo_key,
                review_run_id=f"run-e2e-{name}-review",
                artifact_id=f"artifact-e2e-{name}-review",
                document_ref=(
                    f"repo:{self.repo_key}@{initial['snapshot_digest']}:docs/audits/{name}-review.md"
                ),
                findings=[
                    {
                        "producer_key": producer_key,
                        "fingerprint": fingerprint,
                        "title": title,
                    }
                ],
                expected_graph_heads=graph_heads(root),
            )
            self.assertEqual("complete", result["status"], result)
            reports[name] = {
                "result": result,
                "file": report,
                "fingerprint": fingerprint,
            }

        graph = load_graph(root)
        self.assertEqual(4, len(graph.cases))
        self.assertEqual(4, len(graph.observations))
        self.assertTrue(all(case["outcome"] == "open" for case in graph.cases.values()))

        source_artifacts = [
            {
                "artifact_id": reports[name]["result"]["artifact_id"],
                "artifact_digest": reports[name]["result"]["artifact_digest"],
                "source_run_id": reports[name]["result"]["review_run_id"],
                "source_ref_set": initial_ref_set,
                "source_file": str(reports[name]["file"]),
            }
            # The caller's explicit set is deliberately not chronological.
            for name in ("ux", "conversion", "product", "code")
        ]
        rows = []
        for index, name in enumerate(("code", "product", "conversion", "ux"), start=1):
            mapping = reports[name]["result"]["case_mapping"][0]
            rows.append(
                {
                    "presentation_key": f"MR-{index:02d}",
                    "source_observations": [
                        {
                            "source_artifact_id": reports[name]["result"][
                                "artifact_id"
                            ],
                            "case_id": mapping["case_id"],
                            "observation_id": mapping["observation_id"],
                        }
                    ],
                }
            )
        merged_file = artifacts / "merged-review.md"
        merged_file.write_text("# Explicit four-source merge\n", encoding="utf-8")
        merged = ingest_merged_review(
            root,
            artifact_file=merged_file,
            project_id=self.project_id,
            project_key=self.project_key,
            merge_run_id="run-e2e-merged-review",
            artifact_id="artifact-e2e-merged-review",
            document_ref=(
                f"repo:{self.repo_key}@{initial['snapshot_digest']}:docs/audits/merged-review.md"
            ),
            source_ref_set=initial_ref_set,
            source_artifacts=source_artifacts,
            presentation_rows=rows,
            expected_graph_heads=graph_heads(root),
        )
        self.assertEqual("complete", merged["status"], merged)
        self.assertEqual(4, len(merged["source_artifact_ids"]))

        case_ids = sorted(
            reports[name]["result"]["case_mapping"][0]["case_id"]
            for name in ("code", "product", "conversion", "ux")
        )
        guide_gate = resolve(
            root,
            {
                "flow": "impl-guide",
                "project_id": self.project_id,
                "project_key": self.project_key,
                "expected_graph_heads": list(graph_heads(root)),
                "source_artifact_id": merged["artifact_id"],
                "source_artifact_digest": merged["artifact_digest"],
                "source_run_id": merged["merge_run_id"],
                "source_ref_set": initial_ref_set,
                "merge_source_artifacts": source_artifacts,
                "case_ids": case_ids,
            },
        )
        self.assertEqual("complete", guide_gate["status"], guide_gate)
        guide_source_ids = guide_gate["source_artifact_ids"]
        self.assertEqual(5, len(guide_source_ids))
        guide_id = "artifact-e2e-guide"
        guide_run_id = "run-e2e-guide"
        guide_file, guide_digest = self.record_final_artifact(
            root,
            artifacts,
            run_id=guide_run_id,
            run_type="planning",
            artifact_id=guide_id,
            artifact_type="guide",
            ref_set=initial_ref_set,
            contents="# V4 successor guide\n\nAll four explicit review receipts are in scope.\n",
            based_on=guide_source_ids,
            case_ids=case_ids,
            source_artifact_ids=guide_source_ids,
        )
        self.assertEqual(
            "complete", verify_finalized_artifact(root, guide_id, guide_file)["status"]
        )

        code_case = reports["code"]["result"]["case_mapping"][0]["case_id"]
        product_case = reports["product"]["result"]["case_mapping"][0]["case_id"]
        conversion_case = reports["conversion"]["result"]["case_mapping"][0]["case_id"]
        ux_case = reports["ux"]["result"]["case_mapping"][0]["case_id"]
        first_attempt_cases = [code_case, product_case]

        first_start = self.append_attempt(
            root,
            attempt_id="attempt-e2e-code-product",
            guide_id=guide_id,
            guide_digest=guide_digest,
            guide_run_id=guide_run_id,
            case_ids=first_attempt_cases,
            ref_set=initial_ref_set,
            hypothesis="validate-input-and-explain-recovery",
            root_cause="missing-boundary-and-recovery-state",
        )
        self.assertIn(
            "GUIDE_CASES_REMAIN_OUTSTANDING:"
            + ",".join(sorted([conversion_case, ux_case])),
            first_start["warnings"],
        )
        source_file.write_text("def run():\n    return 2\n", encoding="utf-8")
        after_first_change = create_snapshot(
            root,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            component=self.component,
        )
        first_evidence = self.append_progress(
            root,
            attempt_id="attempt-e2e-code-product",
            case_ids=first_attempt_cases,
            result_ref_set=after_first_change["ref_set"],
            evidence_label="first subset implementation evidence",
        )
        self.append_integration(
            root,
            artifacts,
            name="first-subset",
            expected_ref_set=initial_ref_set,
            result_ref_set=after_first_change["ref_set"],
            attempt_ids=["attempt-e2e-code-product"],
            case_ids=first_attempt_cases,
            progress_evidence={"attempt-e2e-code-product": first_evidence},
        )
        self.record_verification(
            root,
            artifacts,
            name="mixed-subset",
            guide_id=guide_id,
            guide_digest=guide_digest,
            guide_run_id=guide_run_id,
            attempt_ids=["attempt-e2e-code-product"],
            case_results=[
                {"case_id": code_case, "result": "resolved"},
                {"case_id": product_case, "result": "unresolved"},
            ],
            ref_set=after_first_change["ref_set"],
        )
        graph = load_graph(root)
        self.assertEqual("verified_resolved", graph.cases[code_case]["outcome"])
        self.assertEqual("open", graph.cases[product_case]["outcome"])
        self.assertEqual("open", graph.cases[conversion_case]["outcome"])
        self.assertEqual("open", graph.cases[ux_case]["outcome"])

        retry_start = self.append_attempt(
            root,
            attempt_id="attempt-e2e-product-retry",
            guide_id=guide_id,
            guide_digest=guide_digest,
            guide_run_id=guide_run_id,
            case_ids=[product_case],
            ref_set=after_first_change["ref_set"],
            hypothesis="retry-product-recovery-with-new-state-model",
            root_cause="first-attempt-proved-a-separate-product-gap",
        )
        self.assertIn(
            "GUIDE_CASES_REMAIN_OUTSTANDING:"
            + ",".join(sorted([conversion_case, ux_case])),
            retry_start["warnings"],
        )
        source_file.write_text("def run():\n    return 3\n", encoding="utf-8")
        after_retry_change = create_snapshot(
            root,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            component=self.component,
        )
        retry_evidence = self.append_progress(
            root,
            attempt_id="attempt-e2e-product-retry",
            case_ids=[product_case],
            result_ref_set=after_retry_change["ref_set"],
            evidence_label="product retry evidence",
        )
        self.append_integration(
            root,
            artifacts,
            name="product-retry",
            expected_ref_set=after_first_change["ref_set"],
            result_ref_set=after_retry_change["ref_set"],
            attempt_ids=["attempt-e2e-product-retry"],
            case_ids=[product_case],
            progress_evidence={"attempt-e2e-product-retry": retry_evidence},
        )
        self.record_verification(
            root,
            artifacts,
            name="product-retry",
            guide_id=guide_id,
            guide_digest=guide_digest,
            guide_run_id=guide_run_id,
            attempt_ids=["attempt-e2e-product-retry"],
            case_results=[{"case_id": product_case, "result": "resolved"}],
            ref_set=after_retry_change["ref_set"],
        )
        self.assertEqual(
            "verified_resolved", load_graph(root).cases[product_case]["outcome"]
        )

        # A later, independently evidenced integration can reintroduce a case
        # that was properly closed by impl-verify.  It must be a regression,
        # not an accidental exact match or a hidden state rewrite.
        source_file.write_text("def run():\n    return 1\n", encoding="utf-8")
        after_regression_change = create_snapshot(
            root,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            component=self.component,
        )
        self.append_integration(
            root,
            artifacts,
            name="regression-inducing-hotfix",
            expected_ref_set=after_retry_change["ref_set"],
            result_ref_set=after_regression_change["ref_set"],
            attempt_ids=[],
            case_ids=[code_case],
            progress_evidence={},
            operation="manual_hotfix",
        )
        regression_report = artifacts / "code-regression-review.md"
        regression_report.write_text(
            "# Code regression review\n\nInput validation is absent again.\n",
            encoding="utf-8",
        )
        regression = ingest_review(
            root,
            snapshot_manifest=after_regression_change,
            artifact_file=regression_report,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-e2e-code-regression",
            artifact_id="artifact-e2e-code-regression",
            document_ref=(
                f"repo:{self.repo_key}@{after_regression_change['snapshot_digest']}:docs/audits/code-regression.md"
            ),
            findings=[
                {
                    "producer_key": "CR-2",
                    "fingerprint": reports["code"]["fingerprint"],
                    "title": "Input validation is absent again",
                }
            ],
            expected_graph_heads=graph_heads(root),
        )
        self.assertEqual("complete", regression["status"], regression)
        self.assertEqual("regression", regression["case_mapping"][0]["match"])
        self.assertEqual("regressed", load_graph(root).cases[code_case]["outcome"])

        # The graph stores only a detached digest.  A mutable local Markdown
        # path cannot silently retain authority once its final bytes change.
        self.assertEqual(
            "complete",
            verify_finalized_artifact(root, merged["artifact_id"], merged_file)[
                "status"
            ],
        )
        merged_file.write_text("# Tampered merge\n", encoding="utf-8")
        tampered = verify_finalized_artifact(root, merged["artifact_id"], merged_file)
        self.assertEqual("invalid", tampered["status"])
        self.assertIn("ARTIFACT_BYTES_MUTATED", tampered["reasons"])

        # No missing branch is fabricated: recovery names the surviving head
        # and records the unavailable one as provenance only.
        graph = load_graph(root)
        parent_id = graph.heads[0]
        parent_event = graph.events[parent_id]
        recovery = self.append(
            root,
            "evt-e2e-single-head-recovery",
            "reconciliation_recorded",
            {
                "mode": "single_head_recovery",
                "result_ref_set": after_regression_change["ref_set"],
                "reason": "The E2E fixture retains one verified worktree event head.",
                "recovery_proof_digest": self.digest("e2e single head recovery proof"),
                "recovery_provenance": [
                    {
                        "event_id": parent_id,
                        "event_digest": parent_event["event_digest"],
                        "ref_set": after_regression_change["ref_set"],
                        "availability": "surviving",
                    },
                    {
                        "event_id": "evt-e2e-unavailable-worktree-head",
                        "event_digest": self.digest("unavailable e2e worktree head"),
                        "ref_set": after_regression_change["ref_set"],
                        "availability": "unavailable",
                    },
                ],
            },
            after_regression_change["ref_set"],
        )
        self.assertEqual((recovery["event_id"],), load_graph(root).heads)
        self.assertEqual("regressed", load_graph(root).cases[code_case]["outcome"])
        self.assertEqual("complete", lint(root)["status"])


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
