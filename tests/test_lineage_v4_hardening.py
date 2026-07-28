"""Adversarial V4 invariants added after the first graph-contract pass."""

from __future__ import annotations

import ast
import contextlib
import io
import json
import tempfile
import unittest
from collections.abc import Iterable
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from lineage import GraphError, LedgerError, StaleGraphHead, load_graph
from lineage.cli import main as cli_main
from lineage.linter import lint
from lineage.model import (
    PROVENANCE_EVENT_WRITERS,
    append_integration_event,
    append_lifecycle_event,
    append_verification_event,
    events_path,
    register_finalized_artifact,
    validate_document_ref,
    write_unchecked_event,
)
from lineage.resolver import resolve
from lineage.snapshot import file_digest

from tests.lineage_test_support import LedgerHarness, digest, git_ref, ref_set


def run_cli(*argv: str) -> tuple[int, str]:
    """Invoke the shared launcher's entry point and capture its only output."""

    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        exit_code = cli_main(list(argv))
    return exit_code, captured.getvalue()


class LineageV4HardeningTests(unittest.TestCase):
    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    def event_count(self, h: LedgerHarness) -> int:
        directory = events_path(h.root)
        return len(list(directory.glob("*.json"))) if directory.is_dir() else 0

    def write_json(self, path: Path, value: Any) -> str:
        path.write_text(json.dumps(value), encoding="utf-8")
        return str(path)

    @staticmethod
    def references_symbol(path: Path, name: str) -> bool:
        """Report whether a module's *code* names a symbol.

        Parsed rather than grepped: a docstring that explains why a writer is
        internal must not count as reaching for it, and `_append_event` — the
        layer below — must not be mistaken for it either.
        """

        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ImportFrom | ast.Import):
                named = {alias.name.rsplit(".", 1)[-1] for alias in node.names}
            elif isinstance(node, ast.Name):
                named = {node.id}
            elif isinstance(node, ast.Attribute):
                named = {node.attr}
            else:
                continue
            if name in named:
                return True
        return False

    def unchecked_at(
        self,
        h: LedgerHarness,
        event_id: str,
        payload: dict[str, Any],
        *,
        parents: Iterable[str],
        recorded_at: datetime,
    ) -> dict[str, Any]:
        """Write one event file at a chosen instant, past the CAS writer.

        This is how the inversions on the real ledger arrived — hand-authored
        event files carrying a timestamp the writer never generated — so it is
        also how a test has to reproduce them.
        """

        raw = h.raw_event(event_id, "case_opened", payload)
        raw["parents"] = list(parents)
        raw["recorded_at"] = recorded_at.isoformat().replace("+00:00", "Z")
        return write_unchecked_event(h.root, raw)

    def document_ref(self, h: LedgerHarness, refs: list[dict[str, str]], path: str) -> str:
        """Build a locator that binds against the ref set being admitted.

        `register_finalized_artifact` requires the locator's repository key to be
        a registered `repo_key` and its revision to be the `head` of one of that
        repository's admitted refs.  Deriving both from the graph rather than
        spelling them out is what stops a fixture drifting back into recording an
        artifact at a revision nobody admitted.
        """

        repo_key = h.graph.repositories[refs[0]["repo_id"]]["repo_key"]
        return f"repo:{repo_key}@{refs[0]['head']}:{path}"

    def integration_proof(
        self, h: LedgerHarness, prefix: str, refs: list[dict[str, str]]
    ) -> tuple[str, str, Path, str]:
        """Record an integration run and register a receipt from real bytes.

        This is the movement route's step 2 exactly as the contract states it,
        so the tests below exercise the documented sequence rather than a
        convenient shortcut.
        """

        receipt = h.root / f"{prefix}-receipt.md"
        receipt.write_text(f"# integration receipt {prefix}\n", encoding="utf-8")
        content_digest = file_digest(receipt)
        run_id = f"run-{prefix}"
        artifact_id = f"artifact-{prefix}"
        h.append(
            f"evt-run-{prefix}",
            "run_recorded",
            {
                "run_id": run_id,
                "run_type": "integration",
                "ref_set": refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
            scope=h.scope(refs),
        )
        register_finalized_artifact(
            h.root,
            h.raw_event(
                f"evt-artifact-{prefix}",
                "artifact_registered",
                {
                    "artifact_id": artifact_id,
                    "artifact_type": "integration_receipt",
                    "document_ref": self.document_ref(h, refs, f"docs/{prefix}.md"),
                    "content_digest": content_digest,
                    "ref_set": refs,
                    "run_id": run_id,
                    "based_on": [],
                },
                scope=h.scope(refs),
            ),
            h.heads,
            receipt,
        )
        return run_id, artifact_id, receipt, content_digest

    def movement_payload(
        self,
        h: LedgerHarness,
        proof: tuple[str, str, Path, str],
        *,
        expected_refs: list[dict[str, str]],
        result_refs: list[dict[str, str]],
        attempt_ids: list[str] | None = None,
        attempt_source_ref_sets: list[dict[str, Any]] | None = None,
        case_ids: list[str] | None = None,
    ) -> dict[str, Any]:
        run_id, artifact_id, _, content_digest = proof
        return {
            "operation": "manual_hotfix",
            "expected_head_set": expected_refs,
            "result_ref_set": result_refs,
            "attempt_ids": attempt_ids or [],
            "attempt_source_ref_sets": attempt_source_ref_sets or [],
            "case_ids": case_ids or [],
            "integration_proof_run_id": run_id,
            "integration_proof_artifact_id": artifact_id,
            "integration_proof_digest": content_digest,
            "reason": "movement, not repair: code arrived outside the pipeline",
        }

    def test_parallel_semantic_branches_are_order_independent_and_need_explicit_resolution(self) -> None:
        h = self.harness()
        shared = "case-parallel-shared"
        canonical = "case-parallel-canonical"
        h.open_case(shared)
        h.open_case(canonical)
        guide = h.guide("guide-parallel-semantic", h.base_refs, case_ids=[shared])
        common_parent = h.heads
        duplicate_branch = h.unchecked(
            "evt-aaa-duplicate-branch",
            "case_related",
            {
                "relation": "duplicate_of",
                "source_case_id": shared,
                "target_case_ids": [canonical],
            },
            parents=common_parent,
        )
        attempt_branch = h.unchecked(
            "evt-zzz-attempt-branch",
            "attempt_started",
            {
                "attempt_id": "attempt-parallel-semantic",
                "guide_artifact_id": guide,
                "case_ids": [shared],
                "hypothesis_id": "hypothesis-parallel-semantic",
                "hypothesis_digest": digest("hypothesis-parallel-semantic"),
                "root_cause_digest": digest("root-cause-parallel-semantic"),
                "base_ref_set": h.base_refs,
                "head_ref_set": h.base_refs,
                "expected_head_set": h.base_refs,
            },
            parents=common_parent,
            scope=h.scope(h.base_refs),
        )
        self.assertEqual("ambiguous", lint(h.root)["status"])

        h.append(
            "evt-reconcile-semantic-branches",
            "reconciliation_recorded",
            {
                "parallel_head_sets": [h.base_refs, h.base_refs],
                "result_ref_set": h.base_refs,
                "reason": "owner chose the active case interpretation after worktree conflict",
                "case_resolutions": [
                    {"case_id": shared, "states": {"outcome": "open", "work_state": "in_progress"}}
                ],
            },
            expected_heads=[duplicate_branch["event_id"], attempt_branch["event_id"]],
            scope=h.scope(h.base_refs),
        )
        self.assertEqual("complete", lint(h.root)["status"])
        gate = resolve(
            h.root,
            h.request(
                "start-impl",
                [shared],
                guide_artifact_id=guide,
                attempt_id="attempt-parallel-semantic",
                mode="resume",
                expected_head_set=h.base_refs,
            ),
        )
        self.assertEqual("complete", gate["status"])

    def test_reconciliation_cannot_manufacture_a_terminal_case_state(self) -> None:
        h = self.harness()
        shared = "case-reconcile-guard-shared"
        canonical = "case-reconcile-guard-canonical"
        h.open_case(shared)
        h.open_case(canonical)
        guide = h.guide("guide-reconcile-guard", h.base_refs, case_ids=[shared])
        common_parent = h.heads
        duplicate_branch = h.unchecked(
            "evt-reconcile-guard-duplicate",
            "case_related",
            {
                "relation": "duplicate_of",
                "source_case_id": shared,
                "target_case_ids": [canonical],
            },
            parents=common_parent,
        )
        attempt_branch = h.unchecked(
            "evt-reconcile-guard-attempt",
            "attempt_started",
            {
                "attempt_id": "attempt-reconcile-guard",
                "guide_artifact_id": guide,
                "case_ids": [shared],
                "hypothesis_id": "hypothesis-reconcile-guard",
                "hypothesis_digest": digest("hypothesis-reconcile-guard"),
                "root_cause_digest": digest("root-cause-reconcile-guard"),
                "base_ref_set": h.base_refs,
                "head_ref_set": h.base_refs,
                "expected_head_set": h.base_refs,
            },
            parents=common_parent,
            scope=h.scope(h.base_refs),
        )
        h.append(
            "evt-reconcile-guard-invalid-selection",
            "reconciliation_recorded",
            {
                "parallel_head_sets": [h.base_refs, h.base_refs],
                "result_ref_set": h.base_refs,
                "reason": "a reconciliation cannot invent verification evidence",
                "case_resolutions": [
                    {"case_id": shared, "states": {"outcome": "verified_resolved", "work_state": "implemented"}}
                ],
            },
            expected_heads=[duplicate_branch["event_id"], attempt_branch["event_id"]],
            scope=h.scope(h.base_refs),
        )
        self.assertEqual("ambiguous", lint(h.root)["status"])
        self.assertNotEqual("verified_resolved", h.graph.cases[shared]["outcome"])

    def test_verification_needs_matching_observations_and_cannot_close_from_a_mismatched_artifact_ref(self) -> None:
        h = self.harness()
        case_id = "case-observation-proof"
        h.open_case(case_id)
        guide = h.guide("guide-observation-proof", h.base_refs, case_ids=[case_id])
        h.start_attempt("attempt-observation-proof", guide, [case_id], h.base_refs)
        h.progress_attempt("attempt-observation-proof", h.base_refs)
        verify_run, verify_artifact = h.run_and_artifact(
            "verify-without-observation",
            run_type="verification",
            artifact_type="verification_report",
            refs=h.base_refs,
        )
        with self.assertRaisesRegex(GraphError, "VERIFY_OBSERVATION_COVERAGE_MISMATCH"):
            append_verification_event(
                h.root,
                h.raw_event(
                    "evt-verify-without-observation",
                    "verification_recorded",
                    {
                        "verify_artifact_id": verify_artifact,
                        "verification_run_id": verify_run,
                        "guide_artifact_id": guide,
                        "attempt_ids": ["attempt-observation-proof"],
                        "verified_ref_set": h.base_refs,
                        "outcome": "passed",
                        "case_results": [{"case_id": case_id, "result": "resolved"}],
                    },
                    scope=h.scope(h.base_refs),
                ),
                h.heads,
            )
        self.assertIn(verify_run, h.graph.runs)

    def test_guide_scope_and_stale_historical_observations_cannot_restart_a_case(self) -> None:
        h = self.harness()
        case_a = "case-guide-a"
        case_b = "case-guide-b"
        h.open_case(case_a)
        h.open_case(case_b)
        _, source = h.observe("guide-scope-source", case_a, h.base_refs, "open")
        guide = h.guide("guide-scope", h.base_refs, inputs=[source], case_ids=[case_a])
        with self.assertRaisesRegex(GraphError, "ATTEMPT_GUIDE_CASE_SCOPE_MISMATCH"):
            h.start_attempt("attempt-wrong-guide-scope", guide, [case_b], h.base_refs)

        h.start_attempt("attempt-guide-a", guide, [case_a], h.base_refs)
        refs_b = ref_set(h.primary_repo_id, h.primary_component, "guide-scope-fixed")
        h.progress_attempt("attempt-guide-a", refs_b)
        h.integrate(
            "merge-guide-a",
            operation="merge",
            expected_refs=h.base_refs,
            result_refs=refs_b,
            attempt_ids=["attempt-guide-a"],
        )
        h.verify(
            "verify-guide-a",
            guide_artifact_id=guide,
            attempt_ids=["attempt-guide-a"],
            refs=refs_b,
            outcome="passed",
            case_results=[{"case_id": case_a, "result": "resolved"}],
        )
        old_run, old_artifact = h.run_and_artifact(
            "historical-review-a", run_type="review", artifact_type="review", refs=h.base_refs
        )
        with self.assertRaises(StaleGraphHead):
            h.append(
                "evt-historical-observation-a",
                "observation_recorded",
                {
                    "observation_id": "observation-historical-a",
                    "artifact_id": old_artifact,
                    "run_id": old_run,
                    "case_id": case_a,
                    "status": "persists",
                    "ref_set": h.base_refs,
                },
                scope=h.scope(h.base_refs),
            )
        self.assertEqual("verified_resolved", h.graph.cases[case_a]["outcome"])

    def test_release_and_locator_boundaries_fail_closed(self) -> None:
        h = self.harness()
        case_id = "case-release-boundary"
        h.open_case(case_id)
        with self.assertRaisesRegex(GraphError, "LIVE_VERIFICATION_REQUIRES_DEPLOYMENT"):
            h.append(
                "evt-live-before-deploy",
                "release_recorded",
                {
                    "release_state": "live-verified",
                    "ref_set": h.base_refs,
                    "case_ids": [case_id],
                    "live_evidence": "must not be accepted before deployment",
                },
                scope=h.scope(h.base_refs),
            )
        for locator in [
            "Artifact://docs/audits/opaque",
            "repo:/Users/alice/app@git:" + "a" * 40 + ":docs/report.md",
            "repo:github.com/acme/app@git:" + "a" * 40 + ":/Users/alice/report.md",
            "repo:github.com/acme/app@git:" + "a" * 40 + ":./docs/report.md",
        ]:
            with self.assertRaises(GraphError):
                validate_document_ref(locator, "test.document_ref")

    # ------------------------------------------------------------------
    # IMPL-6 — the generic writer emits ordinary lifecycle records only
    # ------------------------------------------------------------------

    def test_the_refused_set_is_exactly_the_provenance_establishing_event_types(self) -> None:
        """Pin the allowlist itself, so neither adding nor dropping a type is silent."""

        self.assertEqual(
            {
                "project_registered",
                "repository_registered",
                "artifact_registered",
                "review_ingested",
                "review_merged",
                "integration_recorded",
                "verification_recorded",
                # Opening a case makes a finding in an outside document
                # authoritative inside the graph, and projection cannot check
                # that the artifact it names still carries that digest.
                "findings_observed",
            },
            set(PROVENANCE_EVENT_WRITERS),
        )

    def test_generic_append_refuses_every_provenance_event_and_names_its_writer(self) -> None:
        h = self.harness()
        before = self.event_count(h)
        for event_type, command in sorted(PROVENANCE_EVENT_WRITERS.items()):
            with self.subTest(event_type=event_type):
                expected = (
                    "VERIFICATION_EVENT_REQUIRES_IMPL_VERIFY_WRITER"
                    if event_type == "verification_recorded"
                    else f"PROVENANCE_EVENT_REQUIRES_DEDICATED_WRITER:{event_type}:{command}"
                )
                with self.assertRaises(GraphError) as raised:
                    append_lifecycle_event(
                        h.root,
                        h.raw_event(f"evt-refused-{event_type}", event_type, {}),
                        h.heads,
                    )
                self.assertIn(expected, str(raised.exception))
        self.assertEqual(before, self.event_count(h))

    def test_ordinary_lifecycle_events_still_reach_the_generic_writer(self) -> None:
        h = self.harness()
        case_id = "case-ordinary-lifecycle"
        append_lifecycle_event(
            h.root,
            h.raw_event(
                "evt-case-ordinary-lifecycle",
                "case_opened",
                {
                    "case_id": case_id,
                    "fingerprint": digest(f"fingerprint:{case_id}"),
                    "title": case_id,
                    "history_incomplete": False,
                },
            ),
            h.heads,
        )
        append_lifecycle_event(
            h.root,
            h.raw_event(
                "evt-run-ordinary-lifecycle",
                "run_recorded",
                {
                    "run_id": "run-ordinary-lifecycle",
                    "run_type": "integration",
                    "ref_set": h.base_refs,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
                scope=h.scope(h.base_refs),
            ),
            h.heads,
        )
        graph = h.graph
        self.assertIn(case_id, graph.cases)
        self.assertIn("run-ordinary-lifecycle", graph.runs)
        self.assertEqual("complete", lint(h.root)["status"])

    def test_integration_writer_rejects_a_receipt_whose_bytes_no_longer_match(self) -> None:
        h = self.harness()
        moved = ref_set(h.primary_repo_id, h.primary_component, "moved-out-of-pipeline")
        proof = self.integration_proof(h, "integration-tamper", moved)
        event = h.raw_event(
            "evt-integration-tamper",
            "integration_recorded",
            self.movement_payload(h, proof, expected_refs=h.base_refs, result_refs=moved),
            scope=h.scope(moved),
        )
        proof[2].write_text("# integration receipt edited after registration\n", encoding="utf-8")
        before = self.event_count(h)
        with self.assertRaisesRegex(GraphError, "INTEGRATION_RECEIPT_BYTES_MISMATCH"):
            append_integration_event(h.root, event, h.heads, proof[2])
        self.assertEqual(before, self.event_count(h))

        proof[2].unlink()
        with self.assertRaisesRegex(LedgerError, "ARTIFACT_UNREADABLE"):
            append_integration_event(h.root, event, h.heads, proof[2])
        self.assertEqual(before, self.event_count(h))

        with self.assertRaisesRegex(GraphError, "INTEGRATION_WRITER_REQUIRES_INTEGRATION_EVENT"):
            append_integration_event(
                h.root,
                h.raw_event("evt-not-an-integration", "run_recorded", {}),
                h.heads,
                proof[2],
            )
        self.assertEqual(before, self.event_count(h))

    def test_out_of_pipeline_movement_route_still_runs_through_the_cli(self) -> None:
        """The documented movement route, executed as the contract writes it."""

        h = self.harness()
        case_id = "case-movement-untouched"
        h.open_case(case_id)
        moved = ref_set(h.primary_repo_id, h.primary_component, "moved-through-cli")
        receipt = h.root / "movement-receipt.md"
        receipt.write_text("# out-of-pipeline movement receipt\n", encoding="utf-8")
        content_digest = file_digest(receipt)

        run_event = self.write_json(
            h.root / "movement-run.json",
            h.raw_event(
                "evt-run-movement-cli",
                "run_recorded",
                {
                    "run_id": "run-movement-cli",
                    "run_type": "integration",
                    "ref_set": moved,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
                scope=h.scope(moved),
            ),
        )
        exit_code, _ = run_cli(
            "append", "--root", str(h.root), "--event", run_event, "--expect", ",".join(h.heads)
        )
        self.assertEqual(0, exit_code)

        artifact_event = self.write_json(
            h.root / "movement-artifact.json",
            h.raw_event(
                "evt-artifact-movement-cli",
                "artifact_registered",
                {
                    "artifact_id": "artifact-movement-cli",
                    "artifact_type": "integration_receipt",
                    "document_ref": self.document_ref(h, moved, "docs/movement.md"),
                    "content_digest": content_digest,
                    "ref_set": moved,
                    "run_id": "run-movement-cli",
                    "based_on": [],
                },
                scope=h.scope(moved),
            ),
        )
        exit_code, _ = run_cli(
            "register-artifact",
            "--root", str(h.root),
            "--event", artifact_event,
            "--expect", ",".join(h.heads),
            "--artifact-file", str(receipt),
        )
        self.assertEqual(0, exit_code)

        integration_event = self.write_json(
            h.root / "movement-integration.json",
            h.raw_event(
                "evt-integration-movement-cli",
                "integration_recorded",
                {
                    "operation": "manual_hotfix",
                    "expected_head_set": h.base_refs,
                    "result_ref_set": moved,
                    "attempt_ids": [],
                    "attempt_source_ref_sets": [],
                    "case_ids": [],
                    "integration_proof_run_id": "run-movement-cli",
                    "integration_proof_artifact_id": "artifact-movement-cli",
                    "integration_proof_digest": content_digest,
                    "reason": "movement, not repair: the tree advanced outside start-impl",
                },
                scope=h.scope(moved),
            ),
        )
        exit_code, output = run_cli(
            "record-integration",
            "--root", str(h.root),
            "--event", integration_event,
            "--expect", ",".join(h.heads),
            "--receipt-file", str(receipt),
        )
        self.assertEqual(0, exit_code)
        self.assertIn('"status": "complete"', output)

        graph = h.graph
        self.assertEqual(moved[0]["head"], graph.current_refs[(h.primary_repo_id, h.primary_component)]["head"])
        self.assertEqual({}, dict(graph.attempts))
        self.assertEqual("open", graph.cases[case_id]["outcome"])
        self.assertEqual("complete", lint(h.root)["status"])

    def test_standalone_init_is_not_reachable_without_explicit_confirmation(self) -> None:
        with tempfile.TemporaryDirectory(prefix="lineage-v4-init-") as raw_root:
            root = Path(raw_root)
            refs = self.write_json(root / "refs.json", ref_set("repo-init", "web", "init-gate"))
            arguments = [
                "init",
                "--root", str(root),
                "--project-id", "project-init-gate",
                "--project-key", "acme/init-gate",
                "--repo-id", "repo-init",
                "--repo-key", "github.com/acme/init-gate",
                "--initial-ref-set", refs,
            ]
            exit_code, output = run_cli(*arguments)
            self.assertEqual(13, exit_code)
            self.assertIn("STANDALONE_INIT_REQUIRES_CONFIRMATION", output)
            self.assertIn("ingest-review", output)
            self.assertFalse(events_path(root).is_dir())

            exit_code, output = run_cli(*arguments, "--confirm-standalone-init")
            self.assertEqual(0, exit_code)
            self.assertIn('"status": "complete"', output)
            self.assertEqual(2, len(list(events_path(root).glob("*.json"))))

    # ------------------------------------------------------------------
    # IMPL-7 — an attemptless movement record may name no case
    # ------------------------------------------------------------------

    def test_attemptless_movement_may_name_no_case_while_a_repair_still_must(self) -> None:
        h = self.harness()
        case_id = "case-attemptless-movement"
        h.open_case(case_id)
        moved = ref_set(h.primary_repo_id, h.primary_component, "attemptless-movement")
        proof = self.integration_proof(h, "integration-attemptless", moved)
        append_integration_event(
            h.root,
            h.raw_event(
                "evt-integration-attemptless",
                "integration_recorded",
                self.movement_payload(h, proof, expected_refs=h.base_refs, result_refs=moved),
                scope=h.scope(moved),
            ),
            h.heads,
            proof[2],
        )
        graph = h.graph
        self.assertEqual(moved[0]["head"], graph.current_refs[(h.primary_repo_id, h.primary_component)]["head"])
        self.assertEqual("open", graph.cases[case_id]["outcome"])
        # Naming no case is the point: the movement touched no case state at
        # all, so the case is still exactly as `case_opened` left it.
        self.assertEqual("unmerged", graph.cases[case_id]["integration_state"])
        self.assertEqual("complete", lint(h.root)["status"])

        guide = h.guide("guide-attemptless-movement", moved, case_ids=[case_id])
        h.start_attempt("attempt-attemptless-movement", guide, [case_id], moved)
        repaired = ref_set(h.primary_repo_id, h.primary_component, "attemptless-movement-repaired")
        h.progress_attempt("attempt-attemptless-movement", repaired)
        repair_proof = self.integration_proof(h, "integration-repair", repaired)
        attempt = h.graph.attempts["attempt-attemptless-movement"]
        with self.assertRaisesRegex(GraphError, "MISSING_REF:integration.case_ids"):
            append_integration_event(
                h.root,
                h.raw_event(
                    "evt-integration-repair-without-cases",
                    "integration_recorded",
                    self.movement_payload(
                        h,
                        repair_proof,
                        expected_refs=moved,
                        result_refs=repaired,
                        attempt_ids=["attempt-attemptless-movement"],
                        attempt_source_ref_sets=[
                            {
                                "attempt_id": "attempt-attemptless-movement",
                                "result_ref_set": attempt["result_ref_set"],
                                "progress_evidence_digest": attempt["progress_history"][-1]["evidence_digest"],
                            }
                        ],
                    ),
                    scope=h.scope(repaired),
                ),
                h.heads,
                repair_proof[2],
            )

    def test_an_attemptless_movement_that_names_a_case_is_still_valid(self) -> None:
        """The rule relaxes; it does not retro-invalidate a record written under the old one."""

        h = self.harness()
        case_id = "case-named-by-old-rule"
        h.open_case(case_id)
        moved = ref_set(h.primary_repo_id, h.primary_component, "old-rule-movement")
        proof = self.integration_proof(h, "integration-old-rule", moved)
        append_integration_event(
            h.root,
            h.raw_event(
                "evt-integration-old-rule",
                "integration_recorded",
                self.movement_payload(
                    h, proof, expected_refs=h.base_refs, result_refs=moved, case_ids=[case_id]
                ),
                scope=h.scope(moved),
            ),
            h.heads,
            proof[2],
        )
        self.assertEqual("manual-hotfix", h.graph.cases[case_id]["integration_state"])
        self.assertEqual("open", h.graph.cases[case_id]["outcome"])
        self.assertEqual("complete", lint(h.root)["status"])

    # ------------------------------------------------------------------
    # IMPL-8 — the CLI answers in statuses, never in tracebacks
    # ------------------------------------------------------------------

    def test_snapshot_manifest_write_is_atomic_and_an_unwritable_target_is_structured(self) -> None:
        h = self.harness()
        blocker = h.root / "blocker"
        blocker.write_text("not a directory\n", encoding="utf-8")
        exit_code, output = run_cli(
            "snapshot",
            "--root", str(h.root),
            "--repo-id", h.primary_repo_id,
            "--repo-key", "github.com/acme/web",
            "--component", h.primary_component,
            "--output", str(blocker / "manifest.json"),
        )
        self.assertEqual(12, exit_code)
        self.assertIn("SNAPSHOT_MANIFEST_UNWRITABLE:manifest.json", output)
        self.assertIn('"status": "unavailable"', output)

        manifest_path = h.root / "manifest.json"
        exit_code, output = run_cli(
            "snapshot",
            "--root", str(h.root),
            "--repo-id", h.primary_repo_id,
            "--repo-key", "github.com/acme/web",
            "--component", h.primary_component,
            "--output", str(manifest_path),
            "--exclude", ".git",
            "--exclude", ".review-lineage",
            "--exclude", "manifest.json",
        )
        self.assertEqual(0, exit_code)
        self.assertEqual([], sorted(h.root.glob(".*.tmp")))
        exit_code, output = run_cli(
            "verify-snapshot", "--root", str(h.root), "--manifest", str(manifest_path)
        )
        self.assertEqual(0, exit_code)
        self.assertIn('"status": "complete"', output)

    def test_the_cli_never_invents_a_graph_frontier_the_caller_did_not_state(self) -> None:
        h = self.harness()
        before = self.event_count(h)
        report = h.root / "review.md"
        report.write_text("# review\n", encoding="utf-8")
        manifest = self.write_json(h.root / "snapshot.json", {})
        request = self.write_json(
            h.root / "ingress.json",
            {
                "project_id": h.project["project_id"],
                "project_key": h.project["project_key"],
                "repo_id": h.primary_repo_id,
                "repo_key": "github.com/acme/web",
                "review_run_id": "run-frontier-probe",
                "artifact_id": "artifact-frontier-probe",
                "document_ref": f"repo:acme/review-lineage@{git_ref('frontier-probe')}:docs/review.md",
                "findings": [],
            },
        )
        exit_code, output = run_cli(
            "ingest-review",
            "--root", str(h.root),
            "--snapshot", manifest,
            "--request", request,
            "--artifact-file", str(report),
        )
        self.assertEqual(12, exit_code)
        self.assertIn("MISSING_REF:expected_graph_heads", output)
        self.assertIn('"appended": false', output)
        self.assertEqual(before, self.event_count(h))

    def test_the_package_exports_one_append_writer_and_no_module_reaches_past_it(self) -> None:
        """Assert the boundary, not merely the export list.

        Dropping a name from `__all__` does not remove the attribute, so the
        load-bearing half of this test is the containment below: the set of
        modules under `lineage/` that touch the unguarded writer must be a
        *subset* of the two named here.  Containment, never equality against a
        count — a new module reaching for it fails, and dropping one of these
        two callers legitimately does not.
        """

        import lineage

        self.assertIn("append_lifecycle_event", lineage.__all__)
        self.assertNotIn("append_event", lineage.__all__)
        self.assertFalse(hasattr(lineage, "append_event"))

        package = Path(lineage.__file__ or "").parent
        reaching_past_the_boundary = {
            path.name
            for path in sorted(package.glob("*.py"))
            if self.references_symbol(path, "append_event")
        }
        self.assertLessEqual(
            reaching_past_the_boundary,
            {
                # Defines it, and every dedicated writer below it delegates.
                "model.py",
                # The dedicated writer for `review_ingested`, `findings_observed`
                # and `review_merged` — each runs its own admission check first.
                "ingress.py",
            },
        )

    def test_an_append_stamped_before_its_parent_is_refused_and_equality_is_accepted(self) -> None:
        """`recorded_at` may not contradict the chain the event descends from.

        Reading a ledger in timestamp order reconstructs a false history when it
        can, which is how the three inversions already recorded were found.  The
        refusal is strict: two events of the same second are ordinary, and
        equality is also the remedy available to a writer whose *parent* carries
        the wrong clock.
        """

        h = self.harness()
        parent = h.graph.events[h.heads[0]]
        parent_instant = datetime.fromisoformat(parent["recorded_at"])

        def case_event(suffix: str, recorded_at: datetime) -> dict[str, Any]:
            raw = h.raw_event(
                f"evt-case-clock-{suffix}",
                "case_opened",
                {
                    "case_id": f"case-clock-{suffix}",
                    "fingerprint": digest(f"clock:{suffix}"),
                    "title": f"clock {suffix}",
                    "history_incomplete": False,
                },
            )
            raw["recorded_at"] = recorded_at.isoformat().replace("+00:00", "Z")
            return raw

        before = self.event_count(h)
        with self.assertRaises(GraphError) as raised:
            append_lifecycle_event(
                h.root, case_event("earlier", parent_instant - timedelta(seconds=1)), h.heads
            )
        self.assertIn("RECORDED_AT_PRECEDES_PARENT", str(raised.exception))
        # The operator cannot act on a refusal that does not name the parent it
        # lost to, so the offending pair is part of the reason string.
        self.assertIn(parent["event_id"], str(raised.exception))
        self.assertIn(parent["recorded_at"], str(raised.exception))
        self.assertEqual(before, self.event_count(h))

        append_lifecycle_event(h.root, case_event("equal", parent_instant), h.heads)
        append_lifecycle_event(
            h.root, case_event("later", parent_instant + timedelta(seconds=1)), h.heads
        )
        self.assertEqual(before + 2, self.event_count(h))
        self.assertEqual("complete", lint(h.root)["status"])

    def test_the_latest_of_several_parents_decides_the_clock_refusal(self) -> None:
        """A reconciliation has two parents; the maximum is what binds."""

        h = self.harness()
        common_parent = h.heads
        # Two worktrees recorded a case each; their clocks are ten seconds
        # apart, so "later than one parent, earlier than the other" is a state
        # the ledger can genuinely be in.
        early_instant = datetime.fromisoformat(h.graph.events[h.heads[0]]["recorded_at"]) + timedelta(seconds=10)
        late_instant = early_instant + timedelta(seconds=10)
        early = self.unchecked_at(
            h,
            "evt-clock-branch-early",
            {
                "case_id": "case-clock-branch-early",
                "fingerprint": digest("clock:branch:early"),
                "title": "early branch",
                "history_incomplete": False,
            },
            parents=common_parent,
            recorded_at=early_instant,
        )
        late = self.unchecked_at(
            h,
            "evt-clock-branch-late",
            {
                "case_id": "case-clock-branch-late",
                "fingerprint": digest("clock:branch:late"),
                "title": "late branch",
                "history_incomplete": False,
            },
            parents=common_parent,
            recorded_at=late_instant,
        )

        def reconciliation(recorded_at: datetime) -> dict[str, Any]:
            raw = h.raw_event(
                "evt-clock-reconcile",
                "reconciliation_recorded",
                {
                    "parallel_head_sets": [h.base_refs, h.base_refs],
                    "result_ref_set": h.base_refs,
                    "reason": "two worktrees recorded a case before the clocks agreed",
                    "case_resolutions": [],
                },
                scope=h.scope(h.base_refs),
            )
            raw["recorded_at"] = recorded_at.isoformat().replace("+00:00", "Z")
            return raw

        heads = [early["event_id"], late["event_id"]]
        with self.assertRaises(GraphError) as raised:
            append_lifecycle_event(h.root, reconciliation(early_instant + timedelta(seconds=5)), heads)
        self.assertIn(late["event_id"], str(raised.exception))
        self.assertNotIn(early["event_id"], str(raised.exception))

        append_lifecycle_event(h.root, reconciliation(late_instant), heads)
        self.assertEqual("complete", lint(h.root)["status"])

    def test_a_parent_child_inversion_already_recorded_still_projects(self) -> None:
        """The clock check is write-time only, and provably so.

        Three inversions exist on this toolkit's own ledger.  A check in
        `validate_envelope`, `build_graph`, `load_graph` or any projection
        handler would make that graph invalid and every historical event
        unreplayable, so an inversion on disk must still materialize.
        """

        h = self.harness()
        parent = h.graph.events[h.heads[0]]
        self.unchecked_at(
            h,
            "evt-inverted-child",
            {
                "case_id": "case-inverted-child",
                "fingerprint": digest("clock:inverted"),
                "title": "child stamped before its parent",
                "history_incomplete": False,
            },
            parents=h.heads,
            recorded_at=datetime.fromisoformat(parent["recorded_at"]) - timedelta(hours=2),
        )
        self.assertIn("case-inverted-child", load_graph(h.root).cases)
        self.assertEqual("complete", lint(h.root)["status"])


if __name__ == "__main__":  # pragma: no cover
    unittest.main()


class IngressRecordedAtEscapeTests(unittest.TestCase):
    """A ledger head stamped ahead of true UTC must not freeze every ingress.

    `_append_event` refuses only a strict `recorded_at` inversion against the
    maximum parent, but an ingress builds its own event, so before `recorded_at`
    was threaded through it had no way to act on the skew its own refusal
    reported: no case could be opened until the wall clock passed the head's
    stamp. Reproduced live on this repository's own graph, which carried a head
    stamped ~1h50m ahead. Equality is accepted, so restating the parent's
    instant is always legal and never widens the skew.
    """

    def test_every_ingress_accepts_a_caller_supplied_recorded_at(self) -> None:
        import inspect

        from lineage.ingress import (
            ingest_findings,
            ingest_merged_review,
            ingest_proposal,
            ingest_review,
        )

        # Containment, not equality: a new ingress added later must also carry
        # the escape hatch, and this asserts the direction rather than a count.
        required = {ingest_review, ingest_proposal, ingest_findings, ingest_merged_review}
        missing = sorted(
            fn.__name__
            for fn in required
            if "recorded_at" not in inspect.signature(fn).parameters
        )
        self.assertEqual([], missing, f"ingress functions with no recorded_at escape: {missing}")

    def test_the_cli_passes_recorded_at_through_for_every_ingress(self) -> None:
        source = (Path(__file__).resolve().parents[1] / "lineage" / "cli.py").read_text(encoding="utf-8")
        for handler in (
            "run_ingest_review",
            "run_ingest_proposal",
            "run_ingest_findings",
            "run_ingest_merged_review",
        ):
            start = source.index(f"def {handler}(")
            end = source.find("\ndef ", start + 1)
            body = source[start : end if end != -1 else len(source)]
            self.assertIn(
                'recorded_at=request.get("recorded_at")',
                body,
                f"{handler} drops recorded_at, so the CLI cannot reach the escape hatch",
            )
