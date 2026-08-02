"""Invariant, ingress-admission, concurrency, and negative-path tests for V4."""

from __future__ import annotations

import ast
import contextlib
import inspect
import io
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

import lineage.cli as lineage_cli
import lineage.ingress as ingress_module
import lineage.model as model

from lineage import (
    GraphError,
    LedgerError,
    StaleGraphHead,
    ingest_proposal,
    ingest_review,
    load_graph,
)
from lineage.artifact_binding import (
    ARTIFACT_BINDING_CORRECTION_EVENT,
    append_artifact_binding_correction_batch,
)
from lineage.cli import (
    EXIT_BY_STATUS,
    FINDINGS_REQUEST_KEY_CORRECTIONS,
    FINDINGS_REQUEST_KEYS,
    MERGED_REVIEW_REQUEST_KEY_CORRECTIONS,
    MERGED_REVIEW_REQUEST_KEYS,
    PROPOSAL_REQUEST_KEY_CORRECTIONS,
    PROPOSAL_REQUEST_KEYS,
    REVIEW_REQUEST_KEY_CORRECTIONS,
    REVIEW_REQUEST_KEYS,
    derive_git_source_ref_set,
    findings_request_key_reasons,
    merged_review_request_key_reasons,
    proposal_request_key_reasons,
    review_request_key_reasons,
    run_ingest_findings,
    run_ingest_merged_review,
    run_ingest_proposal,
    run_ingest_review,
    unread_request_key_reasons,
)
from lineage.cli import main as cli_main
from lineage.digests import file_digest
from lineage.git_head import current_git_ref_set
from lineage.linter import lint
from lineage.model import (
    CASE_OPENING_ARTIFACT_TYPES,
    append_event,
    graph_heads,
    init_ledger,
    register_finalized_artifact,
)
from lineage.projection import project_artifact_bindings

from tests.lineage_test_support import LedgerHarness, digest, fixture, git_ref, ref_set
from tests.start_impl_test_support import read_start_impl_bundle

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


def read_repository_file(relative_path: str) -> str:
    return (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")


def init_git_checkout(root: Path) -> str:
    """Commit everything under ``root`` and return the clean HEAD as a V4 ref.

    The ingress CLI derives its source ref set from the actual checkout — `git
    rev-parse HEAD` on a clean tree — so a test that reaches derivation needs a
    real repository whose HEAD the request's `document_ref` can name.  Identity
    is pinned per invocation so a host with no global git config still commits.
    """

    def git(*args: str) -> str:
        completed = subprocess.run(
            [
                "git",
                "-c",
                "user.name=Lineage Tests",
                "-c",
                "user.email=lineage-tests@example.invalid",
                "-c",
                "commit.gpgsign=false",
                *args,
            ],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
        )
        return completed.stdout.strip()

    git("init", "-q")
    git("add", "-A")
    git("commit", "-q", "-m", "test fixture tree")
    return "git:" + git("rev-parse", "HEAD")


class LineageV4ValidationTests(unittest.TestCase):
    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    @staticmethod
    def relation_chain(
        prefix: str, edge_count: int, *, cycle: bool = False
    ) -> dict[str, set[str]]:
        edges = {
            f"{prefix}-{index}": {f"{prefix}-{index + 1}"}
            for index in range(edge_count)
        }
        if cycle:
            edges[f"{prefix}-{edge_count - 1}"] = {f"{prefix}-0"}
        return edges

    def test_parallel_worktree_heads_are_ambiguous_until_explicit_reconciliation(
        self,
    ) -> None:
        vector = fixture("parallel-heads.json")
        h = self.harness()
        refs = h.base_refs

        stale_frontier = h.heads
        h.open_case("case-cas-probe")
        with self.assertRaises(StaleGraphHead):
            append_event(
                h.root,
                h.raw_event(
                    "evt-cas-stale-write",
                    "case_opened",
                    {
                        "case_id": "case-cas-stale",
                        "fingerprint": digest("case-cas-stale"),
                        "title": "must not be appended",
                        "history_incomplete": False,
                    },
                ),
                stale_frontier,
            )

        h.open_case("case-parallel")
        guide = h.guide("guide-parallel", refs, case_ids=["case-parallel"])
        common_parent = h.heads

        def attempt_payload(attempt_id: str, hypothesis: str) -> dict[str, Any]:
            return {
                "attempt_id": attempt_id,
                "guide_artifact_id": guide,
                "case_ids": ["case-parallel"],
                "hypothesis_id": hypothesis,
                "hypothesis_digest": digest(hypothesis),
                "root_cause_digest": digest("root-cause-parallel"),
                "base_ref_set": refs,
                "head_ref_set": refs,
                "expected_head_set": refs,
            }

        branch_a = h.unchecked(
            "evt-parallel-attempt-a",
            "attempt_started",
            attempt_payload("attempt-parallel-a", "hypothesis-a"),
            parents=common_parent,
            scope=h.scope(refs),
        )
        branch_b = h.unchecked(
            "evt-parallel-attempt-b",
            "attempt_started",
            attempt_payload("attempt-parallel-b", "hypothesis-b"),
            parents=common_parent,
            scope=h.scope(refs),
        )
        before = lint(h.root)
        expected = vector["expected"]
        self.assertEqual(expected["before_reconciliation"], before["status"])
        self.assertTrue(expected["stale_cas"])
        self.assertIn("PARALLEL_GRAPH_HEADS_REQUIRE_RECONCILIATION", before["warnings"])

        h.append(
            "evt-reconcile-parallel",
            "reconciliation_recorded",
            {
                "parallel_head_sets": [refs, refs],
                "result_ref_set": refs,
                "reason": "explicit owner-approved reconciliation of independent worktrees",
            },
            expected_heads=[branch_a["event_id"], branch_b["event_id"]],
            scope=h.scope(refs),
        )
        after = lint(h.root)
        self.assertEqual(expected["after_reconciliation"], after["status"])

    def test_case_relation_cycle_is_detected_from_unchecked_merged_history(
        self,
    ) -> None:
        vector = fixture("graph-cycle.json")
        h = self.harness()
        h.open_case("case-cycle-a")
        h.open_case("case-cycle-b")
        h.append(
            "evt-cycle-a-to-b",
            "case_related",
            {
                "relation": "duplicate_of",
                "source_case_id": "case-cycle-a",
                "target_case_ids": ["case-cycle-b"],
            },
        )
        h.unchecked(
            "evt-cycle-b-to-a",
            "case_related",
            {
                "relation": "duplicate_of",
                "source_case_id": "case-cycle-b",
                "target_case_ids": ["case-cycle-a"],
            },
            parents=h.heads,
        )
        result = lint(h.root)
        self.assertEqual(vector["expected"]["lint_status"], result["status"])
        self.assertEqual([vector["expected"]["error"]], result["errors"])

    def test_relation_validation_accepts_deep_disconnected_chains(self) -> None:
        case_edges = self.relation_chain("case-deep-left", 1_200)
        case_edges.update(self.relation_chain("case-deep-right", 1_200))
        artifact_edges = self.relation_chain("artifact-deep", 1_200)

        model._validate_relation_graphs_acyclic(case_edges, artifact_edges)

    def test_relation_validation_detects_deep_case_and_artifact_cycles(self) -> None:
        with self.assertRaisesRegex(GraphError, r"^GRAPH_CYCLE:case$"):
            model._validate_relation_graphs_acyclic(
                self.relation_chain("case-deep-cycle", 1_200, cycle=True), {}
            )

        with self.assertRaisesRegex(GraphError, r"^GRAPH_CYCLE:artifact$"):
            model._validate_relation_graphs_acyclic(
                {}, self.relation_chain("artifact-deep-cycle", 1_200, cycle=True)
            )

    def test_relation_validation_detects_case_and_artifact_self_loops(self) -> None:
        with self.assertRaisesRegex(GraphError, r"^GRAPH_CYCLE:case$"):
            model._validate_relation_graphs_acyclic(
                {"case-self-loop": {"case-self-loop"}}, {}
            )

        with self.assertRaisesRegex(GraphError, r"^GRAPH_CYCLE:artifact$"):
            model._validate_relation_graphs_acyclic(
                {}, {"artifact-self-loop": {"artifact-self-loop"}}
            )

    def test_relation_validation_budget_exhaustion_is_a_lint_error(self) -> None:
        h = self.harness()
        h.open_case("case-budget-a")
        h.open_case("case-budget-b")
        h.append(
            "evt-budget-a-to-b",
            "case_related",
            {
                "relation": "duplicate_of",
                "source_case_id": "case-budget-a",
                "target_case_ids": ["case-budget-b"],
            },
        )

        with patch.object(model, "RELATION_GRAPH_VALIDATION_WORK_BUDGET", 2):
            result = lint(h.root)

        self.assertEqual("invalid", result["status"])
        self.assertEqual(["GRAPH_VALIDATION_BUDGET_EXHAUSTED:case"], result["errors"])

    def test_missing_referenced_artifact_is_an_integrity_failure(self) -> None:
        vector = fixture("missing-ref.json")
        h = self.harness()
        h.append(
            "evt-run-missing-base-probe",
            "run_recorded",
            {
                "run_id": "run-missing-base-probe",
                "run_type": "review",
                "ref_set": h.base_refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
            scope=h.scope(h.base_refs),
        )
        h.unchecked(
            "evt-artifact-with-missing-base",
            "artifact_registered",
            {
                "artifact_id": "artifact-missing-base",
                "artifact_type": "review",
                "document_ref": f"repo:acme/review-lineage@{git_ref('missing-base')}:docs/missing.md",
                "content_digest": digest("artifact-missing-base"),
                "ref_set": h.base_refs,
                "run_id": "run-missing-base-probe",
                "based_on": ["artifact-absent"],
            },
            parents=h.heads,
            scope=h.scope(h.base_refs),
        )
        result = lint(h.root)
        self.assertEqual(vector["expected"]["lint_status"], result["status"])
        self.assertEqual([vector["expected"]["error"]], result["errors"])

    def test_only_verification_can_close_a_case_and_it_needs_an_implemented_attempt(
        self,
    ) -> None:
        h = self.harness()
        case_id = "case-verify-authority"
        h.open_case(case_id)
        with self.assertRaisesRegex(
            GraphError, "VERIFICATION_EVENT_REQUIRES_IMPL_VERIFY_WRITER"
        ):
            h.append(
                "evt-illegal-generic-verification",
                "verification_recorded",
                {},
            )
        with self.assertRaisesRegex(GraphError, "INVALID_CASE_OUTCOME"):
            h.append(
                "evt-illegal-verified-outcome",
                "case_outcome_recorded",
                {"outcome": "verified_resolved", "case_ids": [case_id]},
            )
        guide = h.guide("guide-verify-authority", h.base_refs, case_ids=[case_id])
        h.start_attempt("attempt-verify-authority", guide, [case_id], h.base_refs)
        h.progress_attempt("attempt-verify-authority", h.base_refs)
        with self.assertRaisesRegex(GraphError, "VERIFICATION_WRITER_MISMATCH"):
            h.verify(
                "verify-wrong-emitter",
                guide_artifact_id=guide,
                attempt_ids=["attempt-verify-authority"],
                refs=h.base_refs,
                outcome="passed",
                emitted_by="start-impl",
                case_results=[{"case_id": case_id, "result": "resolved"}],
            )

    def test_dedicated_impl_verify_writer_stamps_the_only_supported_closure_event(
        self,
    ) -> None:
        from lineage.digests import file_digest

        h = self.harness()
        case_id = "case-cli-verify-writer"
        h.open_case(case_id)
        guide = h.guide("guide-cli-verify-writer", h.base_refs, case_ids=[case_id])
        h.start_attempt("attempt-cli-verify-writer", guide, [case_id], h.base_refs)
        h.progress_attempt("attempt-cli-verify-writer", h.base_refs)
        report = h.root / "verify-cli-writer.md"
        report.write_text("# Verification cli-writer\n\nNone.\n", encoding="utf-8")
        repo_key = h.graph.repositories[h.primary_repo_id]["repo_key"]
        run_event = h.raw_event(
            "evt-run-verify-cli-writer",
            "run_recorded",
            {
                "run_id": "run-verify-cli-writer",
                "run_type": "verification",
                "ref_set": h.base_refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
            scope=h.scope(h.base_refs),
        )
        artifact_event = h.raw_event(
            "evt-artifact-verify-cli-writer",
            "artifact_registered",
            {
                "artifact_id": "artifact-verify-cli-writer",
                "artifact_type": "verification_report",
                "document_ref": (
                    f"repo:{repo_key}@{h.base_refs[0]['head']}"
                    ":docs/verify-cli-writer.md"
                ),
                "content_digest": file_digest(report),
                "ref_set": h.base_refs,
                "run_id": "run-verify-cli-writer",
                "based_on": [],
            },
            scope=h.scope(h.base_refs),
        )
        observation_event = h.raw_event(
            "evt-observation-cli-verify-writer",
            "observation_recorded",
            {
                "observation_id": "observation-cli-verify-writer",
                "artifact_id": "artifact-verify-cli-writer",
                "run_id": "run-verify-cli-writer",
                "case_id": case_id,
                "status": "not_observed",
                "ref_set": h.base_refs,
            },
            scope=h.scope(h.base_refs),
        )
        verification_event = h.raw_event(
            "evt-cli-verify-writer",
            "verification_recorded",
            {
                "verify_artifact_id": "artifact-verify-cli-writer",
                "verification_run_id": "run-verify-cli-writer",
                "guide_artifact_id": guide,
                "attempt_ids": ["attempt-cli-verify-writer"],
                "verified_ref_set": h.base_refs,
                "outcome": "passed",
                "case_results": [{"case_id": case_id, "result": "resolved"}],
            },
            scope=h.scope(h.base_refs),
        )
        event_file = h.root / "verification-event.json"
        event_file.write_text(json.dumps(verification_event), encoding="utf-8")
        frontier = ",".join(h.heads)
        generic_output = io.StringIO()
        with contextlib.redirect_stdout(generic_output):
            self.assertEqual(
                13,
                cli_main(
                    [
                        "append",
                        "--root",
                        str(h.root),
                        "--event",
                        str(event_file),
                        "--expect",
                        frontier,
                    ]
                ),
            )
        self.assertIn(
            "VERIFICATION_EVENT_REQUIRES_IMPL_VERIFY_WRITER", generic_output.getvalue()
        )

        batch_file = h.root / "verification-batch.json"
        batch_file.write_text(
            json.dumps(
                {
                    "run_event": run_event,
                    "artifact_event": artifact_event,
                    "observation_events": [observation_event],
                    "verification_event": verification_event,
                }
            ),
            encoding="utf-8",
        )
        writer_output = io.StringIO()
        with contextlib.redirect_stdout(writer_output):
            self.assertEqual(
                0,
                cli_main(
                    [
                        "impl-verify-batch",
                        "--root",
                        str(h.root),
                        "--request",
                        str(batch_file),
                        "--artifact-file",
                        str(report),
                        "--expect",
                        frontier,
                    ]
                ),
            )
        self.assertIn('"status": "complete"', writer_output.getvalue())
        writer_event = next(
            event
            for event in h.graph.events.values()
            if event["event_id"] == "evt-cli-verify-writer"
        )
        self.assertEqual("impl-verify", writer_event["payload"]["emitted_by"])
        self.assertEqual("verified_resolved", h.graph.cases[case_id]["outcome"])

    def test_artifact_handle_is_not_a_global_identifier(self) -> None:
        h = self.harness()
        with self.assertRaisesRegex(GraphError, "ARTIFACT_HANDLE_NOT_ID"):
            h.append(
                "evt-artifact-handle-as-id",
                "artifact_registered",
                {
                    "artifact_id": "artifact-forbidden-handle",
                    "artifact_type": "review",
                    "document_ref": "artifact://docs/audits/not-a-global-id",
                    "content_digest": digest("forbidden-handle"),
                    "ref_set": h.base_refs,
                    "based_on": [],
                },
                scope=h.scope(h.base_refs),
            )

    def test_cli_lint_is_offline_and_returns_machine_readable_complete(self) -> None:
        h = self.harness()
        captured = io.StringIO()
        with contextlib.redirect_stdout(captured):
            exit_code = cli_main(["lint", "--root", str(h.root)])
        self.assertEqual(0, exit_code)
        self.assertIn('"status": "complete"', captured.getvalue())


class ProposalIngressRefusalTests(unittest.TestCase):
    """A proposal that named no item is refused instead of reported complete.

    Reproduced on a clean repository before this guard existed: a request whose
    item list sat under `findings` — the key every other ingress in this toolkit
    reads — returned `status: complete`, `appended: true`, `reasons: []`,
    `warnings: []`, and left one artifact, one run, **zero cases and zero
    observations** behind, with `lint` still `complete`
    (docs/audits/pipeline-contract-review-art_pipeline_contract_20260728.md#7).

    Two mistakes, two reasons, deliberately: `PROPOSAL_HAS_NO_ITEMS` for a list
    that is empty, and `PROPOSAL_ITEMS_UNDER_WRONG_KEY` /
    `UNKNOWN_PROPOSAL_REQUEST_KEY` for a list that arrived under a name the
    request format does not read. One reason for both would leave the operator
    unable to tell which of the two they did.
    """

    project_id = "project-proposal-refusal"
    project_key = "example/proposal-refusal"
    repo_id = "repo-proposal-refusal"
    repo_key = "github.com/example/proposal-refusal"
    component = "toolkit"

    def workspace(self) -> tuple[Path, Path]:
        """A plain repository directory and a finalized proposal document.

        No git checkout on purpose: every refusal below fires at the frontier
        or whitelist check, which the CLI runs *before* deriving the source ref
        set from git — proving that order is part of what these tests pin.
        """

        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-proposal-refusal-")
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name)
        root = base / "repository"
        root.mkdir()
        (root / "service.py").write_text("def run():\n    return 1\n", encoding="utf-8")
        document = base / "proposal.md"
        document.write_text(
            "# What to build\n\nExport bookings to CSV.\n", encoding="utf-8"
        )
        return root, document

    def git_workspace(self) -> tuple[Path, Path, str]:
        """The same workspace as a committed git checkout, for derivation paths."""

        root, document = self.workspace()
        return root, document, init_git_checkout(root)

    def source_refs(self, seed: str) -> list[dict[str, str]]:
        return ref_set(self.repo_id, self.component, seed)

    def item(self, title: str = "Export bookings to CSV") -> dict[str, Any]:
        from lineage.ingress import review_case_fingerprint

        return {
            "producer_key": "PROP-1",
            "fingerprint": review_case_fingerprint(
                "impl-guide-proposal", {"kind": "capability", "outcome": title.lower()}
            ),
            "title": title,
        }

    def request(
        self, head: str = "git:" + "0" * 40, **overrides: Any
    ) -> dict[str, Any]:
        body: dict[str, Any] = {
            "project_id": self.project_id,
            "project_key": self.project_key,
            "repo_id": self.repo_id,
            "repo_key": self.repo_key,
            "component": self.component,
            "proposal_run_id": "run-proposal-refusal",
            "artifact_id": "artifact-proposal-refusal",
            "document_ref": (
                f"repo:{self.repo_key}@{head}:docs/impl-guides/proposal.md"
            ),
            "items": [self.item()],
            "source_available": True,
            "expected_graph_heads": ["GENESIS"],
        }
        body.update(overrides)
        return body

    def run_cli(
        self,
        root: Path,
        document: Path,
        request: dict[str, Any],
    ):
        base = document.parent
        request_path = base / "request.json"
        request_path.write_text(json.dumps(request), encoding="utf-8")
        captured = io.StringIO()
        with contextlib.redirect_stdout(captured):
            exit_code = cli_main(
                [
                    "ingest-proposal",
                    "--root",
                    str(root),
                    "--request",
                    str(request_path),
                    "--artifact-file",
                    str(document),
                ]
            )
        return exit_code, json.loads(captured.getvalue())

    def assert_nothing_was_written(self, root: Path) -> None:
        """No artifact, no run, no case — and no ledger at all on a root ingest.

        The defect's whole cost was the events it *did* leave behind while
        reporting success, so an empty-graph assertion is the subject here.
        """

        self.assertFalse((root / ".review-lineage").exists())

    def test_a_proposal_with_an_empty_item_list_is_refused_and_writes_nothing(
        self,
    ) -> None:
        root, document = self.workspace()
        refs = self.source_refs("proposal-empty-items")
        outcome = ingest_proposal(
            root,
            source_ref_set=refs,
            verify_source_head=False,
            artifact_file=document,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            proposal_run_id="run-proposal-refusal",
            artifact_id="artifact-proposal-refusal",
            document_ref=f"repo:{self.repo_key}@{refs[0]['head']}:docs/i.md",
            items=[],
            expected_graph_heads="GENESIS",
        )

        self.assertEqual("invalid", outcome["status"])
        self.assertEqual(["PROPOSAL_HAS_NO_ITEMS"], outcome["reasons"])
        self.assertFalse(outcome["appended"])
        self.assert_nothing_was_written(root)

    def test_a_review_with_no_findings_table_stays_legal(self) -> None:
        """The refusal is scoped to the source kind, not to an empty list.

        A review that found nothing is a real result the contract deliberately
        admits; if this ever fails, the proposal guard has leaked onto the
        review path.
        """

        root, document = self.workspace()
        refs = self.source_refs("review-empty-findings")
        outcome = ingest_review(
            root,
            source_ref_set=refs,
            verify_source_head=False,
            artifact_file=document,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-review-empty",
            artifact_id="artifact-review-empty",
            document_ref=f"repo:{self.repo_key}@{refs[0]['head']}:docs/a.md",
            findings=[],
            expected_graph_heads="GENESIS",
        )

        self.assertEqual("complete", outcome["status"], outcome.get("reasons"))
        self.assertTrue(outcome["appended"])

    def test_the_refusal_follows_the_source_kind_not_the_entry_point(self) -> None:
        """`ingest_review` with the proposal pair is refused the same way.

        `ingest_proposal` only fills in the source kind and delegates, so a
        guard placed there would be walked past by any caller that names the
        pair itself — the "a fix that names its sites is incomplete" shape.
        """

        root, document = self.workspace()
        refs = self.source_refs("proposal-direct")
        outcome = ingest_review(
            root,
            source_ref_set=refs,
            verify_source_head=False,
            artifact_file=document,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-proposal-direct",
            artifact_id="artifact-proposal-direct",
            document_ref=f"repo:{self.repo_key}@{refs[0]['head']}:docs/i.md",
            findings=[],
            expected_graph_heads="GENESIS",
            artifact_type="proposal",
            run_type="proposal",
        )

        self.assertEqual("invalid", outcome["status"])
        self.assertEqual(["PROPOSAL_HAS_NO_ITEMS"], outcome["reasons"])
        self.assertFalse(outcome["appended"])
        self.assert_nothing_was_written(root)

    def test_items_under_the_findings_key_are_refused_with_the_right_key_named(
        self,
    ) -> None:
        root, document = self.workspace()
        request = self.request()
        request["findings"] = [request.pop("items")]

        exit_code, result = self.run_cli(root, document, request)

        self.assertEqual(EXIT_BY_STATUS["invalid"], exit_code)
        self.assertEqual("invalid", result["status"])
        self.assertEqual(
            ["PROPOSAL_ITEMS_UNDER_WRONG_KEY:findings:items"], result["reasons"]
        )
        self.assertFalse(result["appended"])
        self.assert_nothing_was_written(root)

    def test_any_other_unread_key_is_refused_under_its_own_reason(self) -> None:
        """The whitelist, not a special case for `findings`.

        `findings` is the likeliest spelling of this mistake, not the only one;
        a misspelling the CLI reads past loses the list exactly as completely.
        """

        root, document = self.workspace()
        request = self.request(Items=[self.item()], propsal_run_id="typo")

        exit_code, result = self.run_cli(root, document, request)

        self.assertEqual(EXIT_BY_STATUS["invalid"], exit_code)
        self.assertEqual("invalid", result["status"])
        self.assertEqual(
            [
                "UNKNOWN_PROPOSAL_REQUEST_KEY:Items",
                "UNKNOWN_PROPOSAL_REQUEST_KEY:propsal_run_id",
            ],
            result["reasons"],
        )
        self.assertNotIn("PROPOSAL_HAS_NO_ITEMS", result["reasons"])
        self.assert_nothing_was_written(root)

    def test_the_whitelist_covers_every_key_the_handler_actually_reads(self) -> None:
        """Derived from the handler's own source, not from a second hand list.

        The whitelist is only worth having while it equals what
        `run_ingest_proposal` reads. A key added to the handler and forgotten
        here is refused for every caller; a key dropped from the handler and
        left here goes back to being silently ignored. Reading the source
        catches both, which a hand-maintained copy of the list cannot.
        """

        # The handler delegates the `component`/`repo_id` reads that feed git
        # derivation to `derive_git_source_ref_set`, so the scanned source is
        # the pair of them — the same boundary one whitelist protects.
        source = inspect.getsource(run_ingest_proposal) + inspect.getsource(
            derive_git_source_ref_set
        )
        read = set(re.findall(r'request\.get\("([^"]+)"', source))
        read |= set(re.findall(r'"([^"]+)" (?:not )?in request', source))
        # Guard the extraction itself: an empty match set would make the
        # comparison below vacuous rather than false.
        self.assertTrue(read)
        self.assertEqual(read, set(PROPOSAL_REQUEST_KEYS))

    def test_every_key_the_handler_reads_is_accepted_and_the_cases_still_open(
        self,
    ) -> None:
        """The whitelist must not stand between a real request and its cases."""

        root, document, head = self.git_workspace()
        request = self.request(head, source_available=True, bootstrap=None)
        self.assertEqual([], proposal_request_key_reasons(request))

        exit_code, result = self.run_cli(root, document, request)

        self.assertEqual(0, exit_code, result.get("reasons"))
        self.assertEqual("complete", result["status"], result.get("reasons"))
        self.assertTrue(result["appended"])
        self.assertEqual(1, len(result["case_mapping"]))
        graph = load_graph(root)
        self.assertEqual(1, len(graph.cases))
        self.assertEqual(1, len(graph.observations))

    def test_the_alias_map_only_holds_keys_the_handler_does_not_read(self) -> None:
        """A correction must never shadow a key the request may legally carry.

        `expect` is the counter-example that makes this worth asserting: it is
        an accepted alias of `expected_graph_heads`, so it belongs in the
        whitelist and must never appear as a correction.
        """

        self.assertEqual(
            frozenset(),
            frozenset(PROPOSAL_REQUEST_KEY_CORRECTIONS) & PROPOSAL_REQUEST_KEYS,
        )
        for wrong, correct in PROPOSAL_REQUEST_KEY_CORRECTIONS.items():
            with self.subTest(key=wrong):
                self.assertIn(correct, PROPOSAL_REQUEST_KEYS)


class ReviewIngressRefusalTests(unittest.TestCase):
    """IMPL-1 — `case_81ea1b57ec63ff54ac0b1381`.

    `run_ingest_review` read past any unrecognized request key exactly as
    `run_ingest_proposal` did before its own whitelist. Reproduced on a clean
    graph at `bc0d7cf`: a review request naming its list `items` returned
    `status: complete`, `appended: true`, `reasons: []`, and left **one
    artifact, one run, zero cases and zero observations** behind
    (docs/impl-guides/pipeline-contract-impl-artifact_pc_impl_report_20260728.md#3).

    Only the unknown-key half crosses over. A review that found nothing is a
    real result the contract admits, so `findings: []` stays legal here while
    `items: []` stays illegal on the proposal path — the guard is about the
    key, never about emptiness.
    """

    project_id = "project-review-refusal"
    project_key = "example/review-refusal"
    repo_id = "repo-review-refusal"
    repo_key = "github.com/example/review-refusal"
    component = "toolkit"

    def workspace(self) -> tuple[Path, Path]:
        """A plain repository directory: every refusal fires before derivation."""

        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-review-refusal-")
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name)
        root = base / "repository"
        root.mkdir()
        (root / "service.py").write_text("def run():\n    return 1\n", encoding="utf-8")
        document = base / "review.md"
        document.write_text("# Review\n\nOne finding.\n", encoding="utf-8")
        return root, document

    def git_workspace(self) -> tuple[Path, Path, str]:
        """The same workspace as a committed git checkout, for derivation paths."""

        root, document = self.workspace()
        return root, document, init_git_checkout(root)

    def finding(self, title: str = "Unbounded retry") -> dict[str, Any]:
        from lineage.ingress import review_case_fingerprint

        return {
            "producer_key": "CR-1",
            "fingerprint": review_case_fingerprint(
                "extended-code-review", {"area": 3, "outcome": title.lower()}
            ),
            "title": title,
        }

    def request(
        self, head: str = "git:" + "0" * 40, **overrides: Any
    ) -> dict[str, Any]:
        body: dict[str, Any] = {
            "project_id": self.project_id,
            "project_key": self.project_key,
            "repo_id": self.repo_id,
            "repo_key": self.repo_key,
            "component": self.component,
            "review_run_id": "run-review-refusal",
            "artifact_id": "artifact-review-refusal",
            "document_ref": (
                f"repo:{self.repo_key}@{head}:docs/audits/code-review-report-v1.md"
            ),
            "findings": [self.finding()],
            "source_available": True,
            "expected_graph_heads": ["GENESIS"],
        }
        body.update(overrides)
        return body

    def run_cli(
        self,
        root: Path,
        document: Path,
        request: dict[str, Any],
        command: str = "ingest-review",
    ) -> tuple[int, Any]:
        base = document.parent
        request_path = base / "request.json"
        request_path.write_text(json.dumps(request), encoding="utf-8")
        captured = io.StringIO()
        with contextlib.redirect_stdout(captured):
            exit_code = cli_main(
                [
                    command,
                    "--root",
                    str(root),
                    "--request",
                    str(request_path),
                    "--artifact-file",
                    str(document),
                ]
            )
        return exit_code, json.loads(captured.getvalue())

    def assert_nothing_was_written(self, root: Path) -> None:
        """The defect's whole cost was the events it left while reporting success."""

        self.assertFalse((root / ".review-lineage").exists())

    def test_findings_under_the_proposal_key_are_refused_with_the_right_key_named(
        self,
    ) -> None:
        """The reproduced defect: the list arrives under `items` and vanishes."""

        root, document = self.workspace()
        request = self.request()
        request["items"] = [request.pop("findings")]

        exit_code, result = self.run_cli(root, document, request)

        self.assertEqual(EXIT_BY_STATUS["invalid"], exit_code)
        self.assertEqual("invalid", result["status"])
        self.assertEqual(
            ["REVIEW_VALUE_UNDER_WRONG_KEY:items:findings"], result["reasons"]
        )
        self.assertFalse(result["appended"])
        self.assert_nothing_was_written(root)

    def test_the_abbreviated_frontier_alias_is_refused_naming_the_canonical_key(
        self,
    ) -> None:
        """`expect` is `ingest-proposal`'s alias and this handler never read it.

        Stated alone it is answered by the frontier check; stated beside the
        canonical key it would have been read past, so it is the second
        cross-command spelling worth a correction rather than an `UNKNOWN`.
        """

        root, document = self.workspace()
        request = self.request(expect=["GENESIS"])

        exit_code, result = self.run_cli(root, document, request)

        self.assertEqual(EXIT_BY_STATUS["invalid"], exit_code)
        self.assertEqual(
            ["REVIEW_VALUE_UNDER_WRONG_KEY:expect:expected_graph_heads"],
            result["reasons"],
        )
        self.assert_nothing_was_written(root)

    def test_any_other_unread_key_is_refused_under_its_own_reason(self) -> None:
        """The whitelist, not a special case for `items` alone.

        A key a *future* version will read is refused today, which is correct;
        the reason names it so the operator can act rather than guess.
        """

        root, document = self.workspace()
        request = self.request(Findings=[self.finding()], revie_run_id="typo")

        exit_code, result = self.run_cli(root, document, request)

        self.assertEqual(EXIT_BY_STATUS["invalid"], exit_code)
        self.assertEqual(
            [
                "UNKNOWN_REVIEW_REQUEST_KEY:Findings",
                "UNKNOWN_REVIEW_REQUEST_KEY:revie_run_id",
            ],
            result["reasons"],
        )
        self.assert_nothing_was_written(root)

    def test_an_empty_findings_list_is_still_a_legal_review_result(self) -> None:
        """The proposal's `PROPOSAL_HAS_NO_ITEMS` rule must not follow the whitelist over.

        Driven through the CLI rather than the library, because the CLI is where
        the whitelist sits and where copying the empty-list half would land. A
        review that found nothing registers its artifact, its run and its exact
        tree, and opens no case; that is the result, not a mistake.
        """

        root, document, head = self.git_workspace()
        request = self.request(head, findings=[])

        exit_code, result = self.run_cli(root, document, request)

        self.assertEqual(0, exit_code, result.get("reasons"))
        self.assertEqual("complete", result["status"], result.get("reasons"))
        self.assertTrue(result["appended"])
        self.assertEqual([], result["reasons"])
        self.assertEqual([], result["case_mapping"])
        graph = load_graph(root)
        self.assertEqual(1, len(graph.artifacts))
        self.assertEqual(1, len(graph.runs))
        self.assertEqual(0, len(graph.cases))
        self.assertEqual(0, len(graph.observations))

    def test_cli_rejects_a_mismatched_derived_source_identity_before_append(
        self,
    ) -> None:
        """The public CLI keeps the library's identity boundary as a backstop.

        The real CLI derives this ref set itself.  Stubbing that derivation here
        models a broken or compromised host boundary: the public handler must
        still refuse the foreign repository/component before it can write.
        """

        cases = (
            ("matching", {}, None),
            (
                "repository-mismatch",
                {"repo_id": "repo-foreign"},
                "SOURCE_REF_SET_REPOSITORY_MISMATCH",
            ),
            (
                "component-mismatch",
                {"component": "foreign-component"},
                "SOURCE_REF_SET_COMPONENT_MISMATCH",
            ),
        )
        for label, changed, expected_reason in cases:
            with self.subTest(identity=label):
                root, document, head = self.git_workspace()
                refs = current_git_ref_set(
                    root, repo_id=self.repo_id, component=self.component
                )
                request = self.request(head, findings=[])
                derived = [{**refs[0], **changed}]

                with patch.object(
                    lineage_cli,
                    "derive_git_source_ref_set",
                    return_value=(derived, None),
                ):
                    exit_code, result = self.run_cli(root, document, request)

                if expected_reason is None:
                    self.assertEqual(0, exit_code, result)
                    self.assertEqual("complete", result["status"], result)
                    self.assertTrue(result["appended"])
                else:
                    self.assertEqual(EXIT_BY_STATUS["invalid"], exit_code)
                    self.assertEqual("invalid", result["status"])
                    self.assertFalse(result["appended"])
                    self.assertEqual([expected_reason], result["reasons"])
                    self.assert_nothing_was_written(root)

    def test_the_whitelist_covers_every_key_the_handler_actually_reads(self) -> None:
        """Derived from the handler's own source, not from a second hand list.

        The whitelist is only worth having while it equals what
        `run_ingest_review` reads. A key added to the handler and forgotten here
        is refused for every caller; a key dropped from the handler and left
        here goes back to being silently ignored. Reading the source catches
        both, which a hand-maintained copy of the list cannot.
        """

        # As on the proposal path: the `component`/`repo_id` reads that feed
        # git derivation live in `derive_git_source_ref_set`, so both bodies
        # are scanned as the one admission boundary they form.
        source = inspect.getsource(run_ingest_review) + inspect.getsource(
            derive_git_source_ref_set
        )
        read = set(re.findall(r'request\.get\("([^"]+)"', source))
        read |= set(re.findall(r'"([^"]+)" (?:not )?in request', source))
        # Guard the extraction itself: an empty match set would make the
        # comparison below vacuous rather than false.
        self.assertTrue(read)
        self.assertEqual(read, set(REVIEW_REQUEST_KEYS))

    def test_every_key_the_handler_reads_is_accepted_and_the_cases_still_open(
        self,
    ) -> None:
        """The whitelist must not stand between a real review and its cases."""

        root, document, head = self.git_workspace()
        request = self.request(head, source_available=True, bootstrap=None)
        self.assertEqual([], review_request_key_reasons(request))

        exit_code, result = self.run_cli(root, document, request)

        self.assertEqual(0, exit_code, result.get("reasons"))
        self.assertEqual("complete", result["status"], result.get("reasons"))
        self.assertTrue(result["appended"])
        self.assertEqual(1, len(result["case_mapping"]))
        graph = load_graph(root)
        self.assertEqual(1, len(graph.cases))
        self.assertEqual(1, len(graph.observations))

    def test_the_alias_map_only_holds_keys_the_handler_does_not_read(self) -> None:
        """A correction must never shadow a key the request may legally carry.

        Asserted by containment in both directions rather than against a count:
        wiring `expect` into this handler later must fail here and force the
        map to be updated, not silently shadow a key the handler now reads.
        """

        self.assertEqual(
            frozenset(), frozenset(REVIEW_REQUEST_KEY_CORRECTIONS) & REVIEW_REQUEST_KEYS
        )
        for wrong, correct in REVIEW_REQUEST_KEY_CORRECTIONS.items():
            with self.subTest(key=wrong):
                self.assertIn(correct, REVIEW_REQUEST_KEYS)

    def test_the_proposal_path_answers_only_in_its_own_vocabulary(self) -> None:
        """`ingest_proposal` delegates to `ingest_review`; the refusals must not.

        The two whitelists sit at two CLI entry points and the delegation is
        below both, so a proposal request carrying `findings` must be answered
        once, by the proposal's own reason — never twice, and never with a
        review reason that would tell the operator to do the opposite.
        """

        root, document = self.workspace()
        request = self.request(proposal_run_id="run-proposal-refusal")
        request["items"] = [request.pop("findings")]
        request["findings"] = [self.finding("A second list under the review key")]
        del request["review_run_id"]

        exit_code, result = self.run_cli(root, document, request, "ingest-proposal")

        self.assertEqual(EXIT_BY_STATUS["invalid"], exit_code)
        self.assertEqual(
            ["PROPOSAL_ITEMS_UNDER_WRONG_KEY:findings:items"], result["reasons"]
        )
        for reason in result["reasons"]:
            self.assertNotIn("REVIEW_VALUE_UNDER_WRONG_KEY", reason)
            self.assertNotIn("UNKNOWN_REVIEW_REQUEST_KEY", reason)
        self.assert_nothing_was_written(root)

    def test_the_two_handlers_answer_in_disjoint_vocabularies(self) -> None:
        """One shared mechanism, two reason vocabularies, no overlap.

        A single token used by both would make a refusal ambiguous about which
        command produced it, which is the mistake the shared mechanism makes
        easy and this pins shut.
        """

        review = set(review_request_key_reasons({"items": [], "nonsense": 1}))
        proposal = set(proposal_request_key_reasons({"findings": [], "nonsense": 1}))
        self.assertTrue(review)
        self.assertTrue(proposal)
        self.assertEqual(set(), review & proposal)

    def test_the_mechanism_is_parameterized_rather_than_bound_to_one_handler(
        self,
    ) -> None:
        """`case_afa70a753ea3422cdc8a4763` reuses this rather than building a second.

        `run_ingest_findings` and `run_ingest_merged_review` carry the same
        shape and are scoped to a separate round. Applying the mechanism there
        must stay three constants and one call, so this asserts the shared
        function names no handler and no vocabulary of its own.
        """

        source = inspect.getsource(unread_request_key_reasons)
        for handler_specific in (
            "PROPOSAL_REQUEST_KEYS",
            "REVIEW_REQUEST_KEYS",
            "UNKNOWN_PROPOSAL_REQUEST_KEY",
            "UNKNOWN_REVIEW_REQUEST_KEY",
            "findings",
            "items",
        ):
            with self.subTest(token=handler_specific):
                self.assertNotIn(handler_specific, source)
        self.assertEqual(
            ["MADE_UP:zzz"],
            unread_request_key_reasons(
                {"kept": 1, "zzz": 2},
                read_keys=frozenset({"kept"}),
                corrections={},
                unknown_reason="MADE_UP",
                misplaced_reason="UNUSED",
            ),
        )


class NoOpIntegrationRefusalTests(unittest.TestCase):
    """A carry integration whose ref sets are identical arrives no code."""

    @staticmethod
    def _noop_event(operation: str, *, distinct: bool = False) -> dict[str, object]:
        row = {
            "repo_id": "repo_x",
            "component": "toolkit",
            "head": "git:" + "a" * 40,
            "tree": "git-tree:" + "b" * 40,
            "content_digest": "sha256:" + "c" * 64,
        }
        result = dict(row)
        if distinct:
            result["head"] = "git:" + "d" * 40
        return {
            "schema": "review-lineage/v4",
            "event_id": "evt_noop_probe",
            "event_type": "integration_recorded",
            "project": {"project_id": "prj_x", "project_key": "example/x"},
            "scope": [{"repo_id": "repo_x", "component": "toolkit"}],
            "payload": {
                "attempt_ids": ["attempt_x"],
                "case_ids": ["case_x"],
                "operation": operation,
                "expected_head_set": [row],
                "result_ref_set": [result],
            },
        }

    def test_new_no_op_carry_appends_are_refused_before_any_ledger_access(
        self,
    ) -> None:
        for operation in ("merge", "cherry_pick", "rebase"):
            with (
                self.subTest(operation=operation),
                self.assertRaisesRegex(
                    GraphError, f"NO_OP_INTEGRATION_ARRIVES_NO_CODE:{operation}"
                ),
            ):
                model.append_lifecycle_event(
                    "/nonexistent-root", self._noop_event(operation), "GENESIS"
                )

    def test_a_real_movement_passes_the_no_op_boundary(self) -> None:
        """The guard reads only the payload; a distinct result reaches the ledger."""

        with self.assertRaises(Exception) as caught:
            model.append_lifecycle_event(
                "/nonexistent-root",
                self._noop_event("merge", distinct=True),
                "GENESIS",
            )
        self.assertNotIn("NO_OP_INTEGRATION", str(caught.exception))


class SourceIdentityBoundaryTests(unittest.TestCase):
    """IMPL-3 — stable identity never follows the optional live-head gate."""

    @staticmethod
    def identity_call_gate_states(source: str) -> list[bool]:
        """Return whether each identity check is nested by the head gate."""

        tree = ast.parse(source)
        function = next(
            node
            for node in tree.body
            if isinstance(node, ast.FunctionDef)
            and node.name == "_validate_source_identity"
        )

        class Visitor(ast.NodeVisitor):
            def __init__(self) -> None:
                self.head_gate_depth = 0
                self.identity_call_states: list[bool] = []

            def visit_If(self, node: ast.If) -> None:
                is_head_gate = (
                    isinstance(node.test, ast.Name)
                    and node.test.id == "verify_source_head"
                )
                self.head_gate_depth += int(is_head_gate)
                self.generic_visit(node)
                self.head_gate_depth -= int(is_head_gate)

            def visit_Call(self, node: ast.Call) -> None:
                if (
                    isinstance(node.func, ast.Name)
                    and node.func.id == "require_ref_set_identity"
                ):
                    self.identity_call_states.append(self.head_gate_depth > 0)
                self.generic_visit(node)

        visitor = Visitor()
        visitor.visit(function)
        return visitor.identity_call_states

    @classmethod
    def renest_identity_under_head_gate(cls, source: str) -> str:
        """Mutate the live boundary into the historical bypass shape."""

        tree = ast.parse(source)
        function = next(
            node
            for node in tree.body
            if isinstance(node, ast.FunctionDef)
            and node.name == "_validate_source_identity"
        )
        identity_try = next(
            statement
            for statement in function.body
            if any(
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "require_ref_set_identity"
                for node in ast.walk(statement)
            )
        )
        assert isinstance(identity_try, ast.Try)
        identity_statement = next(
            statement
            for statement in identity_try.body
            if any(
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "require_ref_set_identity"
                for node in ast.walk(statement)
            )
        )
        head_gate = next(
            statement
            for statement in identity_try.body
            if isinstance(statement, ast.If)
            and isinstance(statement.test, ast.Name)
            and statement.test.id == "verify_source_head"
        )
        identity_try.body.remove(identity_statement)
        head_gate.body.insert(0, identity_statement)
        return ast.unparse(ast.fix_missing_locations(tree))

    def test_identity_validation_remains_outside_the_live_head_gate(self) -> None:
        """A mutation that re-nests identity under the flag must be detected."""

        source = inspect.getsource(ingress_module._validate_source_identity)
        self.assertEqual([False], self.identity_call_gate_states(source))

        mutated = self.renest_identity_under_head_gate(source)

        self.assertEqual([True], self.identity_call_gate_states(mutated))


CLI_PATH = "lineage/cli.py"

# The one call that makes a handler's refusal real. Membership is read out of
# the handler's own body rather than from a list of handler names here, so a
# handler added tomorrow is measured by what it does, not by whether somebody
# remembered to add it below.
REFUSAL_CALL = "emit_unread_request_key_refusal"

# `(function, key) -> why this silent default needs no whitelist`.
#
# Empty at this commit, and that is the finding rather than an oversight: all
# five silent defaults in `lineage/cli.py` sit in handlers that refuse an
# unread key, so none needs exempting. The mapping exists because the card that
# opened `case_afa70a753ea3422cdc8a4763` named a shape it must be able to
# express — a site unreachable from the CLI at all is an exemption with a
# reason, not a fix — and because a guard whose only answer is "fix it" gets
# worked around instead of used. `test_an_exemption_with_a_reason_is_accepted`
# drives the mechanism over a synthetic module so an empty mapping here does
# not leave it untested.
SILENT_REQUEST_DEFAULT_EXEMPTIONS: dict[tuple[str, str], str] = {}


def _enclosing_function(tree: ast.Module) -> Any:
    """Map a line number to the innermost function that contains it."""

    spans = [
        (node.lineno, node.end_lineno or node.lineno, node)
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]

    def owner(lineno: int) -> Any:
        best = None
        for start, end, node in spans:
            if start <= lineno <= end and (best is None or start > best[0]):
                best = (start, node)
        return None if best is None else best[1]

    return owner


def classify_request_defaults(source: str) -> list[dict[str, Any]]:
    """Every `request.get(key, default)` in `source`, classified by its default.

    Deliberately wider than the card's `[]`/`{}` wording, and the widening is
    the point. `source_available` defaults to `True`: a misnamed key there does
    not lose a list, it turns a caller's explicit self-block into "source
    available", which is the same defect pointed the other way. Scanning only
    for empty containers would have left fail-open reads inside the very file
    this guard is about — which is the failure this repository has now recorded
    five times.

    Two classifications, because two different things are happening:

    * ``alias`` — the default is *another read of the same request*, as in
      ``request.get("expected_graph_heads", request.get("expect"))``. Nothing is
      dropped; the value is looked for under a second name, and the operator's
      data reaches the handler either way. Flagging it would be wrong.
    * ``silent`` — anything else. An absent key becomes a value the code
      invented, and the caller is never told.
    """

    tree = ast.parse(source)
    owner = _enclosing_function(tree)
    found: list[dict[str, Any]] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        function = node.func
        if not (isinstance(function, ast.Attribute) and function.attr == "get"):
            continue
        if not (
            isinstance(function.value, ast.Name) and function.value.id == "request"
        ):
            continue
        if len(node.args) != 2:
            continue
        key = node.args[0]
        if not (isinstance(key, ast.Constant) and isinstance(key.value, str)):
            continue
        default = node.args[1]
        alias = (
            isinstance(default, ast.Call)
            and isinstance(default.func, ast.Attribute)
            and default.func.attr == "get"
            and isinstance(default.func.value, ast.Name)
            and default.func.value.id == "request"
        )
        holder = owner(node.lineno)
        found.append(
            {
                "function": "<module>" if holder is None else holder.name,
                "key": key.value,
                "lineno": node.lineno,
                "classification": "alias" if alias else "silent",
                "expression": ast.unparse(node),
                # A whitelist call that runs *after* the read protects nothing, so
                # the refusal has to precede it rather than merely share a body.
                "refused_before": holder is not None
                and any(
                    isinstance(inner, ast.Call)
                    and isinstance(inner.func, ast.Name)
                    and inner.func.id == REFUSAL_CALL
                    and inner.lineno < node.lineno
                    for inner in ast.walk(holder)
                ),
            }
        )
    return found


def unguarded_request_defaults(
    source: str, exemptions: dict[tuple[str, str], str]
) -> list[dict[str, Any]]:
    """The silent defaults that are neither whitelist-protected nor exempted."""

    return [
        site
        for site in classify_request_defaults(source)
        if site["classification"] == "silent"
        and not site["refused_before"]
        and (site["function"], site["key"]) not in exemptions
    ]


class SilentRequestDefaultInventoryTests(unittest.TestCase):
    """IMPL-1 — `case_afa70a753ea3422cdc8a4763`.

    The pipeline-contract round fixed one silent `request.get(key, [])` and its
    DoD asked for an inventory of the siblings. The inventory was the bullet
    that got skipped, so `run_ingest_findings` and `run_ingest_merged_review`
    were examined by nobody. Both were reproduced on clean graphs before this
    guard existed:

    * `ingest-findings` with the table under `Findings` — `status: complete`,
      exit `0`, `case_mapping: []`, zero cases, **and** the warning
      `FINDINGS_ALREADY_ADMITTED`. It did not lose the list quietly; it
      reported that the findings were already on the graph.
    * `ingest-merged-review` with the rows under `presentation_row`, over two
      sources that found nothing — `status: complete`, `appended: true`, exit
      `0`, and a merge receipt with an empty presentation projection.
    * `ingest-merged-review` with the sources misnamed — refused already, at
      `MISSING_REF:source_artifacts`, because `_prepare_merge_sources` rejects
      any list shorter than two. That one was never exploitable, which is a
      finding the inventory had to produce rather than assume.

    This class is the absence test the report asked for. It asserts a property
    of **every** silent default in `lineage/cli.py` by containment, never
    against a count — the count was five when the card was written and changes
    whenever a request field is added.
    """

    def setUp(self) -> None:
        self.source = read_repository_file(CLI_PATH)
        self.sites = classify_request_defaults(self.source)

    def test_no_silent_request_default_is_left_unguarded(self) -> None:
        """The absence assertion: no offender anywhere in the file.

        Phrased as "the offender list is empty" rather than "these five sites
        are fine", so a sixth site added to a new handler fails here without
        anyone updating this test.
        """

        offenders = unguarded_request_defaults(
            self.source, SILENT_REQUEST_DEFAULT_EXEMPTIONS
        )
        self.assertEqual(
            [],
            offenders,
            "unguarded silent request defaults in "
            + CLI_PATH
            + ": "
            + ", ".join(
                f"{site['function']}:{site['lineno']} {site['expression']}"
                for site in offenders
            ),
        )

    def test_the_scan_is_not_vacuously_empty(self) -> None:
        """A broken matcher would make every assertion above pass.

        Guards the extraction itself, the way
        `test_the_whitelist_covers_every_key_the_handler_actually_reads` guards
        its own regex.
        """

        self.assertTrue(self.sites)
        self.assertTrue(
            [site for site in self.sites if site["classification"] == "silent"]
        )

    def test_the_three_sites_this_card_was_opened_for_are_classified_and_protected(
        self,
    ) -> None:
        """Containment, by symbol and key — never by line number or by count.

        The card cited `cli.py:536`, `:557` and `:558`; all three were stale by
        roughly a hundred lines before this was written, which is why the
        subjects here are `(function, key)` pairs. A symbol cannot drift on a
        move.
        """

        protected = {
            (site["function"], site["key"])
            for site in self.sites
            if site["classification"] == "silent" and site["refused_before"]
        }
        for subject in (
            ("run_ingest_findings", "findings"),
            ("run_ingest_merged_review", "source_artifacts"),
            ("run_ingest_merged_review", "presentation_rows"),
            # The two the earlier rounds already covered, kept so a regression
            # in either is caught here rather than only in its own class.
            ("run_ingest_review", "findings"),
            ("run_ingest_proposal", "items"),
        ):
            with self.subTest(site=subject):
                self.assertIn(subject, protected)

    def test_the_fail_open_scalar_defaults_are_covered_too(self) -> None:
        """`source_available` is the same defect pointed the other way.

        Its default is `True`, so a misspelling turns a deliberate "I cannot
        reach the source" into "the source was there". Empty containers are the
        shape the card named; this is the shape it would have missed.
        """

        protected = {
            (site["function"], site["key"])
            for site in self.sites
            if site["classification"] == "silent" and site["refused_before"]
        }
        readers = {
            site["function"] for site in self.sites if site["key"] == "source_available"
        }
        self.assertTrue(readers)
        for function in readers:
            with self.subTest(function=function):
                self.assertIn((function, "source_available"), protected)

    def test_the_frontier_alias_is_not_a_silent_default(self) -> None:
        """`request.get("expected_graph_heads", request.get("expect"))` is a second name.

        The distinction has to be asserted rather than described: a scan that
        flagged it would push someone to "fix" a read that loses nothing, and
        the abbreviated frontier spelling would stop working.
        """

        aliases = [site for site in self.sites if site["classification"] == "alias"]
        self.assertEqual(
            [("run_ingest_proposal", "expected_graph_heads")],
            [(site["function"], site["key"]) for site in aliases],
        )
        self.assertEqual(
            [],
            [
                site
                for site in aliases
                if site in unguarded_request_defaults(self.source, {})
            ],
        )

    def test_an_unguarded_default_in_a_new_handler_is_named(self) -> None:
        """The mutation probe, kept as a test rather than run once by hand.

        A scratch handler with a silent default and no whitelist call must be
        reported, and the report must name the function and the key — an
        offender list that says only "something is wrong" cannot be acted on.
        """

        scratch = (
            "def run_ingest_scratch(args):\n"
            "    request = load_json(args.request)\n"
            "    return ingest_scratch(rows=request.get('rows', []))\n"
        )
        offenders = unguarded_request_defaults(self.source + "\n\n" + scratch, {})
        self.assertEqual(
            [("run_ingest_scratch", "rows")],
            [(site["function"], site["key"]) for site in offenders],
        )

    def test_a_whitelist_call_after_the_read_protects_nothing(self) -> None:
        """Sharing a function body is not the property; preceding the read is.

        Without the ordering check a handler could be "protected" by a refusal
        that runs after the value has already been read past.
        """

        scratch = (
            "def run_ingest_late(args):\n"
            "    request = load_json(args.request)\n"
            "    result = ingest_late(rows=request.get('rows', []))\n"
            "    if late_request_key_reasons(request):\n"
            "        return emit_unread_request_key_refusal(['too late'])\n"
            "    return result\n"
        )
        offenders = unguarded_request_defaults(scratch, {})
        self.assertEqual(
            [("run_ingest_late", "rows")],
            [(site["function"], site["key"]) for site in offenders],
        )

    def test_an_exemption_with_a_reason_is_accepted(self) -> None:
        """The exemption route, exercised even though the live mapping is empty.

        A site unreachable from the CLI is an exemption, not a fix, and the
        guard has to be able to say so or it will be worked around.
        """

        scratch = (
            "def run_ingest_unreachable(args):\n"
            "    request = load_json(args.request)\n"
            "    return ingest_unreachable(rows=request.get('rows', []))\n"
        )
        self.assertTrue(unguarded_request_defaults(scratch, {}))
        self.assertEqual(
            [],
            unguarded_request_defaults(
                scratch,
                {
                    (
                        "run_ingest_unreachable",
                        "rows",
                    ): "no subparser reaches this handler"
                },
            ),
        )

    def test_every_exemption_carries_a_reason(self) -> None:
        """An exemption without a reason is a silent default with extra steps."""

        for subject, reason in SILENT_REQUEST_DEFAULT_EXEMPTIONS.items():
            with self.subTest(site=subject):
                self.assertTrue(reason.strip())

    def test_no_exemption_survives_the_site_it_names_disappearing(self) -> None:
        """A stale exemption is how the list drifts back into a hand-kept copy."""

        live = {(site["function"], site["key"]) for site in self.sites}
        for subject in SILENT_REQUEST_DEFAULT_EXEMPTIONS:
            with self.subTest(site=subject):
                self.assertIn(subject, live)


class FindingsIngressRefusalTests(unittest.TestCase):
    """IMPL-1 — `case_afa70a753ea3422cdc8a4763`, the `ingest-findings` half.

    The verification that opened this case tried to probe this handler and was
    refused earlier in the pipeline for an unrelated reason, so nothing was
    settled. These drive the CLI end to end on a real graph instead.
    """

    project_id = "project-findings-refusal"
    project_key = "example/findings-refusal"
    repo_id = "repo-findings-refusal"
    repo_key = "github.com/example/findings-refusal"
    component = "toolkit"

    def workspace(self) -> tuple[Path, Path, list[dict[str, str]]]:
        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-findings-refusal-")
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name)
        root = base / "repository"
        root.mkdir()
        (root / "service.py").write_text("def run():\n    return 1\n", encoding="utf-8")
        document = base / "review.md"
        document.write_text(
            "# Review\n\nIts findings are admitted later.\n", encoding="utf-8"
        )
        refs = ref_set(self.repo_id, self.component, "findings-refusal")
        # A review that found nothing is legal, and it registers exactly the
        # artifact and run this command then admits a findings table from.
        # `ingest-findings` itself never touches git, so the seed states a
        # synthetic ref set instead of deriving one from a checkout.
        seed = ingest_review(
            root,
            source_ref_set=refs,
            verify_source_head=False,
            artifact_file=document,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-findings-refusal",
            artifact_id="artifact-findings-refusal",
            document_ref=(
                f"repo:{self.repo_key}@{refs[0]['head']}"
                ":docs/audits/code-review-report-v1.md"
            ),
            findings=[],
            expected_graph_heads=["GENESIS"],
        )
        self.assertEqual("complete", seed["status"])
        self.seed = seed
        return root, document, refs

    def finding(self, title: str = "Unbounded retry") -> dict[str, Any]:
        from lineage.ingress import review_case_fingerprint

        return {
            "producer_key": "CR-7",
            "fingerprint": review_case_fingerprint(
                "extended-code-review", {"area": 7, "outcome": title.lower()}
            ),
            "title": title,
        }

    def request(self, root: Path, **overrides: Any) -> dict[str, Any]:
        from lineage.model import graph_heads

        body: dict[str, Any] = {
            "project_id": self.project_id,
            "project_key": self.project_key,
            "artifact_id": "artifact-findings-refusal",
            "artifact_digest": self.seed["artifact_digest"],
            "run_id": "run-findings-refusal",
            "findings": [self.finding()],
            "expected_graph_heads": list(graph_heads(root)),
        }
        body.update(overrides)
        return body

    def run_cli(
        self, root: Path, base: Path, request: dict[str, Any]
    ) -> tuple[int, Any]:
        request_path = base / "findings-request.json"
        request_path.write_text(json.dumps(request), encoding="utf-8")
        captured = io.StringIO()
        with contextlib.redirect_stdout(captured):
            exit_code = cli_main(
                ["ingest-findings", "--root", str(root), "--request", str(request_path)]
            )
        return exit_code, json.loads(captured.getvalue())

    def test_the_table_under_a_misspelled_key_is_refused_instead_of_reported_admitted(
        self,
    ) -> None:
        """The reproduced defect, and the misleading warning it used to carry."""

        root, document, _ = self.workspace()
        request = self.request(root)
        request["Findings"] = request.pop("findings")

        exit_code, result = self.run_cli(root, document.parent, request)

        self.assertEqual(EXIT_BY_STATUS["invalid"], exit_code)
        self.assertEqual(["UNKNOWN_FINDINGS_REQUEST_KEY:Findings"], result["reasons"])
        self.assertFalse(result["appended"])
        self.assertNotIn("FINDINGS_ALREADY_ADMITTED", result["warnings"])
        graph = load_graph(root)
        self.assertEqual(0, len(graph.cases))
        self.assertEqual(0, len(graph.observations))

    def test_the_table_under_the_proposal_key_names_the_key_this_command_reads(
        self,
    ) -> None:
        root, document, _ = self.workspace()
        request = self.request(root)
        request["items"] = request.pop("findings")

        exit_code, result = self.run_cli(root, document.parent, request)

        self.assertEqual(EXIT_BY_STATUS["invalid"], exit_code)
        self.assertEqual(
            ["FINDINGS_VALUE_UNDER_WRONG_KEY:items:findings"], result["reasons"]
        )

    def test_a_sibling_run_identifier_names_the_one_this_command_reads(self) -> None:
        """`run_id` is this command's spelling; three siblings spell it otherwise."""

        root, document, _ = self.workspace()
        request = self.request(root)
        request["review_run_id"] = request.pop("run_id")

        exit_code, result = self.run_cli(root, document.parent, request)

        self.assertEqual(EXIT_BY_STATUS["invalid"], exit_code)
        self.assertEqual(
            ["FINDINGS_VALUE_UNDER_WRONG_KEY:review_run_id:run_id"], result["reasons"]
        )

    def test_a_correctly_spelled_request_still_opens_its_cases(self) -> None:
        """The whitelist must not stand between a real findings table and its cases."""

        root, document, _ = self.workspace()

        exit_code, result = self.run_cli(root, document.parent, self.request(root))

        self.assertEqual(0, exit_code, result.get("reasons"))
        self.assertEqual("complete", result["status"])
        self.assertTrue(result["appended"])
        self.assertEqual(1, len(result["case_mapping"]))
        self.assertEqual(1, len(load_graph(root).cases))

    def test_the_whitelist_covers_every_key_the_handler_actually_reads(self) -> None:
        """Derived from the handler's own source, not from a second hand list."""

        source = inspect.getsource(run_ingest_findings)
        read = set(re.findall(r'request\.get\("([^"]+)"', source))
        read |= set(re.findall(r'"([^"]+)" (?:not )?in request', source))
        self.assertTrue(read)
        self.assertEqual(read, set(FINDINGS_REQUEST_KEYS))

    def test_the_alias_map_only_holds_keys_the_handler_does_not_read(self) -> None:
        """A correction pointing at a key the handler reads would refuse a valid request."""

        self.assertEqual(
            set(), set(FINDINGS_REQUEST_KEY_CORRECTIONS) & set(FINDINGS_REQUEST_KEYS)
        )
        self.assertTrue(
            set(FINDINGS_REQUEST_KEY_CORRECTIONS.values()) <= set(FINDINGS_REQUEST_KEYS)
        )


class MergedReviewIngressRefusalTests(unittest.TestCase):
    """IMPL-1 — `case_afa70a753ea3422cdc8a4763`, the `ingest-merged-review` half.

    Two lists, two different answers, which is why the card said to decide per
    site rather than by analogy. `source_artifacts` was already safe;
    `presentation_rows` was not, and the path that proves it is the one where an
    empty row list is *legal*.
    """

    project_id = "project-merge-refusal"
    project_key = "example/merge-refusal"
    repo_id = "repo-merge-refusal"
    repo_key = "github.com/example/merge-refusal"
    component = "toolkit"

    def workspace(
        self, *, sources_find_something: bool
    ) -> tuple[Path, Path, list[dict[str, str]]]:
        from lineage.ingress import review_case_fingerprint
        from lineage.model import graph_heads

        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-merge-refusal-")
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name)
        root = base / "repository"
        root.mkdir()
        (root / "service.py").write_text("def run():\n    return 1\n", encoding="utf-8")
        artifacts = base / "artifacts"
        artifacts.mkdir()
        refs = ref_set(self.repo_id, self.component, "merge-refusal")
        receipts = []
        rows = []
        for name, producer_key, title in (
            ("code", "CR-1", "Input validation"),
            ("ux", "UX-1", "Confusing form recovery"),
        ):
            report = artifacts / f"{name}.md"
            report.write_text(f"# {name} report\n\n{title}\n", encoding="utf-8")
            findings = (
                [
                    {
                        "producer_key": producer_key,
                        "fingerprint": review_case_fingerprint(name, {"title": title}),
                        "title": title,
                    }
                ]
                if sources_find_something
                else []
            )
            result = ingest_review(
                root,
                source_ref_set=refs,
                verify_source_head=False,
                artifact_file=report,
                project_id=self.project_id,
                project_key=self.project_key,
                repo_id=self.repo_id,
                repo_key=self.repo_key,
                review_run_id=f"run-{name}-review",
                artifact_id=f"artifact-{name}-review",
                document_ref=(
                    f"repo:{self.repo_key}@{refs[0]['head']}"
                    f":docs/audits/{name}-review.md"
                ),
                findings=findings,
                expected_graph_heads=list(graph_heads(root)),
            )
            self.assertEqual("complete", result["status"], result.get("reasons"))
            receipts.append(
                {
                    "artifact_id": result["artifact_id"],
                    "artifact_digest": result["artifact_digest"],
                    "source_run_id": result["review_run_id"],
                    "source_ref_set": refs,
                    "source_file": str(report),
                }
            )
            if sources_find_something:
                mapping = result["case_mapping"][0]
                rows.append(
                    {
                        "source_artifact_id": result["artifact_id"],
                        "case_id": mapping["case_id"],
                        "observation_id": mapping["observation_id"],
                    }
                )
        merged = artifacts / "merged.md"
        merged.write_text("# Merged review\n\nTwo sources.\n", encoding="utf-8")
        self.request_body = {
            "project_id": self.project_id,
            "project_key": self.project_key,
            "merge_run_id": "run-merged-review",
            "artifact_id": "artifact-merged-review",
            "document_ref": (
                f"repo:{self.repo_key}@{refs[0]['head']}"
                ":docs/audits/artifact-merged-review.md"
            ),
            "source_ref_set": refs,
            "source_artifacts": receipts,
            "presentation_rows": (
                [{"presentation_key": "MR-01", "source_observations": rows}]
                if rows
                else []
            ),
            "source_available": True,
            "expected_graph_heads": list(graph_heads(root)),
        }
        return root, merged, refs

    def run_cli(
        self, root: Path, merged: Path, request: dict[str, Any]
    ) -> tuple[int, Any]:
        request_path = merged.parent / "merge-request.json"
        request_path.write_text(json.dumps(request), encoding="utf-8")
        captured = io.StringIO()
        with contextlib.redirect_stdout(captured):
            exit_code = cli_main(
                [
                    "ingest-merged-review",
                    "--root",
                    str(root),
                    "--request",
                    str(request_path),
                    "--artifact-file",
                    str(merged),
                ]
            )
        return exit_code, json.loads(captured.getvalue())

    def test_misnamed_rows_no_longer_produce_a_merge_with_no_presentation(self) -> None:
        """The exploitable half, on the graph shape that made it reachable.

        Two sources that found nothing leave the coverage check's expected set
        empty, so zero rows satisfied it and the merge appended with an empty
        projection. The rows the operator wrote were never looked at.
        """

        root, merged, _ = self.workspace(sources_find_something=False)
        request = dict(self.request_body)
        request["presentation_row"] = request.pop("presentation_rows")

        exit_code, result = self.run_cli(root, merged, request)

        self.assertEqual(EXIT_BY_STATUS["invalid"], exit_code)
        self.assertEqual(
            ["UNKNOWN_MERGED_REVIEW_REQUEST_KEY:presentation_row"], result["reasons"]
        )
        self.assertFalse(result["appended"])
        self.assertEqual(0, len(load_graph(root).merge_projections))

    def test_an_empty_row_list_over_sources_that_found_nothing_stays_legal(
        self,
    ) -> None:
        """The path the guard must not break, and the reason it is about the key.

        Emptiness and an unknown key are different mistakes. A merge of two
        reviews with no findings has nothing to project, the coverage rule
        agrees, and refusing it would be the conflation the card warned about.
        """

        root, merged, _ = self.workspace(sources_find_something=False)

        exit_code, result = self.run_cli(root, merged, dict(self.request_body))

        self.assertEqual(0, exit_code, result.get("reasons"))
        self.assertEqual("complete", result["status"])
        self.assertTrue(result["appended"])

    def test_misnamed_sources_were_already_refused_and_still_are(self) -> None:
        """The site that was never exploitable — a finding, not a fix.

        `_prepare_merge_sources` rejects any list shorter than two outright,
        because a merge of fewer than two sources is not a merge. The whitelist
        changes only *which* refusal the operator reads, from a missing
        reference to the key they actually wrote.
        """

        root, merged, _ = self.workspace(sources_find_something=True)
        request = dict(self.request_body)
        request["Source_artifacts"] = request.pop("source_artifacts")

        exit_code, result = self.run_cli(root, merged, request)

        self.assertEqual(EXIT_BY_STATUS["invalid"], exit_code)
        self.assertEqual(
            ["UNKNOWN_MERGED_REVIEW_REQUEST_KEY:Source_artifacts"], result["reasons"]
        )
        self.assertFalse(result["appended"])

    def test_a_correctly_spelled_merge_still_appends_its_projection(self) -> None:
        root, merged, _ = self.workspace(sources_find_something=True)

        exit_code, result = self.run_cli(root, merged, dict(self.request_body))

        self.assertEqual(0, exit_code, result.get("reasons"))
        self.assertTrue(result["appended"])
        self.assertEqual(1, len(load_graph(root).merge_projections))

    def test_the_whitelist_covers_every_key_the_handler_actually_reads(self) -> None:
        source = inspect.getsource(run_ingest_merged_review)
        read = set(re.findall(r'request\.get\("([^"]+)"', source))
        read |= set(re.findall(r'"([^"]+)" (?:not )?in request', source))
        self.assertTrue(read)
        self.assertEqual(read, set(MERGED_REVIEW_REQUEST_KEYS))

    def test_the_alias_map_only_holds_keys_the_handler_does_not_read(self) -> None:
        self.assertEqual(
            set(),
            set(MERGED_REVIEW_REQUEST_KEY_CORRECTIONS)
            & set(MERGED_REVIEW_REQUEST_KEYS),
        )
        self.assertTrue(
            set(MERGED_REVIEW_REQUEST_KEY_CORRECTIONS.values())
            <= set(MERGED_REVIEW_REQUEST_KEYS)
        )

    def test_neither_list_key_gets_a_correction_pointing_at_the_other(self) -> None:
        """Two candidate lists, so a correction would have to guess between them.

        Sending an operator to `presentation_rows` when they meant
        `source_artifacts` is a worse answer than naming the key they wrote, so
        `findings` and `items` deliberately stay `UNKNOWN` here even though both
        are sibling list keys.
        """

        for key in ("findings", "items"):
            with self.subTest(key=key):
                self.assertNotIn(key, MERGED_REVIEW_REQUEST_KEY_CORRECTIONS)

    def test_all_four_ingresses_answer_in_disjoint_vocabularies(self) -> None:
        """One shared mechanism, four reason vocabularies, no token shared.

        Extended from the two-handler version: a token used by two commands
        would make a refusal ambiguous about which one produced it, and that
        risk grows with each handler the mechanism is reused by.
        """

        probe = {"zzz_unread": 1}
        vocabularies = [
            set(review_request_key_reasons(probe)),
            set(proposal_request_key_reasons(probe)),
            set(findings_request_key_reasons(probe)),
            set(merged_review_request_key_reasons(probe)),
        ]
        for vocabulary in vocabularies:
            self.assertTrue(vocabulary)
        for index, vocabulary in enumerate(vocabularies):
            for other in vocabularies[index + 1 :]:
                self.assertEqual(set(), vocabulary & other)


DERIVED_FINDINGS_DOCUMENT = (
    "# Implementation Verification Report\n"
    "\n"
    "## Findings (sorted by severity)\n"
    "\n"
    "| Type | Severity | Location | Problem | Recommendation |\n"
    "|---|---|---|---|---|\n"
    "| Process defect | medium | `lineage/cli.py` `run_ingest_findings` | "
    "Admission was a step someone had to remember | Run it from the producing skill |\n"
    "| Contract gap | low | `references/lineage-v4.md`, e.g. `grep 'a\\|b'` | "
    "A closed set re-listed in prose drifted from the code | Name the symbol instead |\n"
)


class DerivedFindingsAdmissionTests(unittest.TestCase):
    """IMPL-3 — `case_58608dce44ce7d9fb91eb791`.

    `ingest-findings` could always open cases from a registered report and could
    never *read* one, so every producer key, fingerprint and title was
    transcribed by hand and admission was a step someone had to remember. It was
    not remembered. `--artifact-file` reads the rows through the one parser
    `lint`'s detector already uses; these drive that path through `cli_main` on
    real ledgers, because the defect that opened this case lived at exactly the
    CLI boundary no test entered.
    """

    project_id = "project-derived-findings"
    project_key = "example/derived-findings"
    repo_id = "repo-derived-findings"
    repo_key = "github.com/example/derived-findings"
    component = "toolkit"
    artifact_id = "artifact-derived-verify"
    run_id = "run-derived-verify"

    def workspace(self, document_text: str = DERIVED_FINDINGS_DOCUMENT) -> Path:
        """Seed a root, then finalize and register one verification report.

        Exactly `### Artifact finalization order` up to the step before
        admission — the run event, then `register-artifact` on the finalized
        bytes — because admission is what these tests are about.
        """

        from lineage.digests import file_digest
        from lineage.model import graph_heads, register_finalized_artifact

        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-derived-findings-")
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name)
        root = base / "repository"
        (root / "docs").mkdir(parents=True)
        (root / "service.py").write_text("def run():\n    return 1\n", encoding="utf-8")
        seed_document = root / "docs" / "root-review.md"
        seed_document.write_text("# Root review\n\nNo findings.\n", encoding="utf-8")
        self.report = root / "docs" / "verify-report.md"
        self.report.write_text(document_text, encoding="utf-8")
        refs = ref_set(self.repo_id, self.component, "derived-findings")
        seed = ingest_review(
            root,
            source_ref_set=refs,
            verify_source_head=False,
            artifact_file=seed_document,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-root-review",
            artifact_id="artifact-root-review",
            document_ref=f"repo:{self.repo_key}@{refs[0]['head']}:docs/root-review.md",
            findings=[],
            expected_graph_heads=["GENESIS"],
        )
        self.assertEqual("complete", seed["status"])
        scope = [
            {"repo_id": item["repo_id"], "component": item["component"]}
            for item in refs
        ]
        project = {"project_id": self.project_id, "project_key": self.project_key}
        append_event(
            root,
            {
                "event_id": "evt-run-derived-verify",
                "event_type": "run_recorded",
                "project": project,
                "scope": scope,
                "payload": {
                    "run_id": self.run_id,
                    "run_type": "verification",
                    "ref_set": refs,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
            },
            graph_heads(root),
        )
        self.report_digest = file_digest(self.report)
        register_finalized_artifact(
            root,
            {
                "event_id": "evt-artifact-derived-verify",
                "event_type": "artifact_registered",
                "project": project,
                "scope": scope,
                "payload": {
                    "artifact_id": self.artifact_id,
                    "artifact_type": "verification_report",
                    "document_ref": (
                        f"repo:{self.repo_key}@{refs[0]['head']}:docs/verify-report.md"
                    ),
                    "content_digest": self.report_digest,
                    "ref_set": refs,
                    "run_id": self.run_id,
                    "based_on": [],
                },
            },
            graph_heads(root),
            self.report,
        )
        self.base = base
        return root

    def request(self, root: Path, **overrides: Any) -> dict[str, Any]:
        from lineage.model import graph_heads

        body: dict[str, Any] = {
            "project_id": self.project_id,
            "project_key": self.project_key,
            "artifact_id": self.artifact_id,
            "artifact_digest": self.report_digest,
            "run_id": self.run_id,
            "producer": "impl-verify",
            "expected_graph_heads": list(graph_heads(root)),
        }
        body.update(overrides)
        return body

    def run_cli(
        self, root: Path, request: dict[str, Any], *, artifact_file: Path | None
    ) -> tuple[int, Any]:
        request_path = self.base / "findings-request.json"
        request_path.write_text(json.dumps(request), encoding="utf-8")
        argv = ["ingest-findings", "--root", str(root), "--request", str(request_path)]
        if artifact_file is not None:
            argv += ["--artifact-file", str(artifact_file)]
        captured = io.StringIO()
        with contextlib.redirect_stdout(captured):
            exit_code = cli_main(argv)
        return exit_code, json.loads(captured.getvalue())

    def test_a_two_row_table_opens_two_cases_with_nothing_transcribed(self) -> None:
        """The card's whole point: the request names no row, and two cases open."""

        root = self.workspace()
        request = self.request(root)
        self.assertNotIn("findings", request)

        exit_code, result = self.run_cli(root, request, artifact_file=self.report)

        self.assertEqual(0, exit_code, result.get("reasons"))
        self.assertTrue(result["appended"])
        self.assertEqual(
            [f"{self.artifact_id}:finding-1", f"{self.artifact_id}:finding-2"],
            sorted(entry["producer_key"] for entry in result["case_mapping"]),
        )
        self.assertEqual({"new"}, {entry["match"] for entry in result["case_mapping"]})
        self.assertEqual(2, len(load_graph(root).cases))

    def test_the_row_the_detector_reports_is_the_row_the_admitter_admits(self) -> None:
        """The card's literal requirement, crossed over two modules.

        `lint` names the unadmitted rows before, and names none after. Neither
        half is provable from inside one module: the detector composes producer
        keys from the document and the admitter composes them for the graph, and
        this is what proves they compose the same string.
        """

        root = self.workspace()
        before = lint(root)
        self.assertEqual(
            [f"{self.artifact_id}:finding-1", f"{self.artifact_id}:finding-2"],
            sorted(row["producer_key"] for row in before["unadmitted_findings_rows"]),
        )
        self.assertEqual(1, before["unadmitted_findings"]["rows_unadmitted"])

        self.run_cli(root, self.request(root), artifact_file=self.report)

        after = lint(root)
        self.assertEqual("complete", after["status"])
        self.assertEqual([], after["unadmitted_findings_rows"])
        self.assertEqual(0, after["unadmitted_findings"]["rows_unadmitted"])
        self.assertEqual(1, after["unadmitted_findings"]["all_rows_admitted"])

    def test_an_escaped_pipe_inside_a_cell_admits_as_one_cell(self) -> None:
        """Row 2's `location` carries `\\|`; two cases means it did not split."""

        root = self.workspace()

        _, result = self.run_cli(root, self.request(root), artifact_file=self.report)

        titles = {case["title"] for case in load_graph(root).cases.values()}
        self.assertEqual(2, len(result["case_mapping"]))
        self.assertIn("A closed set re-listed in prose drifted from the code", titles)

    def test_the_title_is_the_whole_problem_cell_and_is_not_truncated(self) -> None:
        """Truncation is what `TITLE_TRUNCATED` exists to flag; derivation adds none."""

        root = self.workspace()

        self.run_cli(root, self.request(root), artifact_file=self.report)

        titles = {case["title"] for case in load_graph(root).cases.values()}
        self.assertIn("Admission was a step someone had to remember", titles)
        for title in titles:
            self.assertFalse(title.rstrip().endswith(("...", "…")))

    def test_the_same_command_twice_appends_once(self) -> None:
        root = self.workspace()
        self.run_cli(root, self.request(root), artifact_file=self.report)
        events_after_first = len(load_graph(root).events)

        exit_code, result = self.run_cli(
            root, self.request(root), artifact_file=self.report
        )

        self.assertEqual(0, exit_code)
        self.assertFalse(result["appended"])
        self.assertIn("FINDINGS_ALREADY_ADMITTED", result["warnings"])
        self.assertEqual(events_after_first, len(load_graph(root).events))
        self.assertEqual(2, len(load_graph(root).cases))

    def test_a_findings_section_that_says_none_in_prose_opens_nothing(self) -> None:
        """The corpus's real shape for "no findings" — prose, never a table row."""

        root = self.workspace(
            "# Implementation Verification Report\n"
            "\n"
            "## Findings (sorted by severity)\n"
            "\n"
            "None. Every card closed against its own DoD.\n"
        )

        exit_code, result = self.run_cli(
            root, self.request(root), artifact_file=self.report
        )

        self.assertEqual(0, exit_code)
        self.assertFalse(result["appended"])
        self.assertEqual(["FINDINGS_DOCUMENT_HAS_NO_ROWS"], result["warnings"])
        self.assertNotIn("FINDINGS_ALREADY_ADMITTED", result["warnings"])
        self.assertEqual(0, len(load_graph(root).cases))

    def test_a_row_that_states_no_problem_is_named_and_the_rest_still_admit(
        self,
    ) -> None:
        """Skipped, not refused: an artifact is immutable, so refusing the whole
        admission over one malformed row would strand every real finding beside
        it forever."""

        root = self.workspace(DERIVED_FINDINGS_DOCUMENT + "| None. | | | | |\n")

        exit_code, result = self.run_cli(
            root, self.request(root), artifact_file=self.report
        )

        self.assertEqual(0, exit_code, result.get("reasons"))
        self.assertTrue(result["appended"])
        self.assertIn("FINDINGS_ROW_HAS_NO_PROBLEM_TEXT:3", result["warnings"])
        self.assertEqual(2, len(result["case_mapping"]))

    def test_a_document_whose_table_lacks_the_four_columns_is_refused(self) -> None:
        """Refused rather than reported empty: a table under a findings heading
        plainly holds findings, and admitting zero from it is the silent loss."""

        root = self.workspace(
            "# Report\n\n## Findings\n\n| Area | Verdict |\n|---|---|\n| 7 | broken |\n"
        )

        exit_code, result = self.run_cli(
            root, self.request(root), artifact_file=self.report
        )

        self.assertEqual(EXIT_BY_STATUS["invalid"], exit_code)
        self.assertEqual(["FINDINGS_DOCUMENT_COLUMNS_UNREADABLE"], result["reasons"])
        self.assertFalse(result["appended"])
        self.assertEqual(0, len(load_graph(root).cases))

    def test_duplicate_required_headers_are_refused_without_an_append(self) -> None:
        """The CLI receives one unreadable-columns answer for every collision."""

        displayed = {
            "type": "Type",
            "severity": "Severity",
            "location": "Location",
            "problem": "Problem",
        }
        for duplicate, name in displayed.items():
            with self.subTest(duplicate=duplicate):
                header = list(displayed.values())
                position = header.index(name)
                header.insert(position + 1, f" {name.upper()} ")
                row = ["Contract gap", "medium", "`lineage/x.py`", "real"]
                row.insert(position + 1, "conflicting value")
                root = self.workspace(
                    "# Report\n\n## Findings\n\n"
                    + "| "
                    + " | ".join(header)
                    + " |\n| "
                    + " | ".join("---" for _ in header)
                    + " |\n| "
                    + " | ".join(row)
                    + " |\n"
                )
                events_before = len(load_graph(root).events)

                exit_code, result = self.run_cli(
                    root, self.request(root), artifact_file=self.report
                )

                self.assertEqual(EXIT_BY_STATUS["invalid"], exit_code)
                self.assertEqual(
                    ["FINDINGS_DOCUMENT_COLUMNS_UNREADABLE"], result["reasons"]
                )
                self.assertFalse(result["appended"])
                self.assertNotIn("case_mapping", result)
                self.assertEqual(events_before, len(load_graph(root).events))
                self.assertEqual(0, len(load_graph(root).cases))
                census = lint(root)
                self.assertEqual(1, census["unadmitted_findings"]["columns_unreadable"])
                self.assertEqual(
                    [self.artifact_id], census["unreadable_findings_artifacts"]
                )

    def test_duplicate_optional_headers_are_refused_without_overwriting_cells(
        self,
    ) -> None:
        """Optional names share the row dictionary and cannot silently collide."""

        root = self.workspace(
            "# Report\n\n## Findings\n\n"
            "| Type | Severity | Location | Problem | Notes |  notes  |\n"
            "|---|---|---|---|---|---|\n"
            "| Contract gap | medium | `lineage/x.py` | real | first | overwritten |\n"
        )
        events_before = len(load_graph(root).events)

        exit_code, result = self.run_cli(
            root, self.request(root), artifact_file=self.report
        )

        self.assertEqual(EXIT_BY_STATUS["invalid"], exit_code)
        self.assertEqual(["FINDINGS_DOCUMENT_COLUMNS_UNREADABLE"], result["reasons"])
        self.assertFalse(result["appended"])
        self.assertEqual(events_before, len(load_graph(root).events))
        self.assertEqual(0, len(load_graph(root).cases))

    def test_a_file_that_is_not_the_registered_bytes_is_refused(self) -> None:
        """The check the graph cannot run, and the reason this event keeps a
        dedicated writer: the request may name the right digest while the rows
        come out of an edited file."""

        root = self.workspace()
        self.report.write_text(
            DERIVED_FINDINGS_DOCUMENT + "| Bogus | low | x | y | z |\n",
            encoding="utf-8",
        )

        exit_code, result = self.run_cli(
            root, self.request(root), artifact_file=self.report
        )

        self.assertEqual(EXIT_BY_STATUS["stale"], exit_code)
        self.assertEqual(["FINDINGS_ARTIFACT_FILE_DIGEST_MISMATCH"], result["reasons"])
        self.assertFalse(result["appended"])
        self.assertEqual(0, len(load_graph(root).cases))

    def test_a_listed_findings_key_and_an_artifact_file_together_are_refused(
        self,
    ) -> None:
        """Two answers to one question; picking either silently is the drift."""

        root = self.workspace()

        exit_code, result = self.run_cli(
            root, self.request(root, findings=[]), artifact_file=self.report
        )

        self.assertEqual(EXIT_BY_STATUS["invalid"], exit_code)
        self.assertEqual(
            ["FINDINGS_LIST_CONFLICTS_WITH_ARTIFACT_FILE:findings"], result["reasons"]
        )
        self.assertFalse(result["appended"])

    def test_a_producer_with_no_artifact_file_is_refused_rather_than_ignored(
        self,
    ) -> None:
        """An unread key is indistinguishable from an absent one — the rule this
        handler's whole request-key whitelist exists for, applied to its own
        newest key."""

        root = self.workspace()
        request = self.request(root)
        request["findings"] = []

        exit_code, result = self.run_cli(root, request, artifact_file=None)

        self.assertEqual(EXIT_BY_STATUS["invalid"], exit_code)
        self.assertEqual(
            ["FINDINGS_PRODUCER_REQUIRES_ARTIFACT_FILE:producer"], result["reasons"]
        )

    def test_an_artifact_file_with_no_producer_names_the_missing_key(self) -> None:
        root = self.workspace()
        request = self.request(root)
        del request["producer"]

        exit_code, result = self.run_cli(root, request, artifact_file=self.report)

        self.assertEqual(EXIT_BY_STATUS["invalid"], exit_code)
        self.assertEqual(["MISSING_REF:producer"], result["reasons"])

    def test_the_hand_composed_route_is_untouched_and_an_empty_list_stays_legal(
        self,
    ) -> None:
        """`findings: []` is a real result for a review that found nothing, and
        this card must not have changed what it does."""

        root = self.workspace()
        request = self.request(root)
        del request["producer"]
        request["findings"] = []

        exit_code, result = self.run_cli(root, request, artifact_file=None)

        self.assertEqual(0, exit_code, result.get("reasons"))
        self.assertFalse(result["appended"])
        self.assertIn("FINDINGS_ALREADY_ADMITTED", result["warnings"])

    def test_an_artifact_file_with_no_artifact_id_names_the_missing_key(self) -> None:
        root = self.workspace()
        request = self.request(root)
        del request["artifact_id"]

        exit_code, result = self.run_cli(root, request, artifact_file=self.report)

        self.assertEqual(EXIT_BY_STATUS["invalid"], exit_code)
        self.assertEqual(["MISSING_REF:artifact_id"], result["reasons"])

    def test_an_artifact_file_that_is_not_there_is_unavailable(self) -> None:
        """`unavailable`, not `invalid`: the request may be perfectly correct and
        the checkout simply not hold the document."""

        root = self.workspace()

        exit_code, result = self.run_cli(
            root, self.request(root), artifact_file=root / "docs" / "absent.md"
        )

        self.assertEqual(EXIT_BY_STATUS["unavailable"], exit_code)
        self.assertFalse(result["appended"])
        self.assertEqual(0, len(load_graph(root).cases))

    def test_an_artifact_the_graph_does_not_hold_reuses_the_ingress_reason(
        self,
    ) -> None:
        """One fact about one artifact keeps one machine-readable name, rather
        than the derivation inventing a second answer beside the ingress."""

        root = self.workspace()

        exit_code, result = self.run_cli(
            root,
            self.request(root, artifact_id="artifact-never-registered"),
            artifact_file=self.report,
        )

        self.assertEqual(EXIT_BY_STATUS["unavailable"], exit_code)
        self.assertEqual(
            ["MISSING_REF:artifact:artifact-never-registered"], result["reasons"]
        )

    def test_the_derived_route_carries_no_currency_rule_of_its_own(self) -> None:
        """An artifact at a ref the head chain no longer carries forward cannot
        admit, and that refusal must not be relaxed to make this card work.

        Asserted as an **absence**, which is the only form that holds: the rule
        lives in `_admit_findings_ingress` and its behaviour is already driven in
        `tests/test_lineage_v4_findings_ingress.py`, so what this card could
        break is not the rule but the derived route acquiring a second, weaker
        copy of it. Neither function may mention a ref set, the current head, the
        carry-forward walk, or that error at all.
        """

        from lineage.cli import findings_from_registered_document

        for function in (run_ingest_findings, findings_from_registered_document):
            source = inspect.getsource(function)
            for forbidden in (
                "ref_set",
                "current_refs",
                "carried_forward",
                "STALE_CODE_HEAD",
            ):
                self.assertNotIn(
                    forbidden, source, f"{function.__name__} restates the currency rule"
                )

    def test_a_guide_admits_nothing_and_is_refused_by_name(self) -> None:
        """`FINDINGS_TABLE_ARTIFACT_TYPES` is imported, not restated, so the set
        the detector scans and the set this admits from cannot drift apart."""

        from lineage.cli import findings_from_registered_document
        from lineage.digests import file_digest

        harness = LedgerHarness()
        self.addCleanup(harness.close)
        document = harness.root / "guide.md"
        document.write_text(DERIVED_FINDINGS_DOCUMENT, encoding="utf-8")
        harness.open_case("case-derived-guide")
        guide_id = harness.guide(
            "derived-guide",
            harness.base_refs,
            case_ids=["case-derived-guide"],
            content_digest=file_digest(document),
        )

        result = findings_from_registered_document(
            str(harness.root),
            str(document),
            artifact_id=guide_id,
            artifact_digest=file_digest(document),
            producer="impl-guide",
        )

        self.assertEqual("invalid", result["status"])
        self.assertEqual(
            ["ARTIFACT_TYPE_HAS_NO_FINDINGS_TABLE:guide"], result["reasons"]
        )
        self.assertNotIn("findings", result)

    def test_a_proposal_admits_nothing_even_though_it_may_open_cases(self) -> None:
        """The half that is not cosmetic: `proposal` *is* in
        `CASE_OPENING_ARTIFACT_TYPES`, so nothing downstream would stop it, and
        its items carry producer keys of an entirely different shape."""

        from lineage.cli import findings_from_registered_document
        from lineage.digests import file_digest

        harness = LedgerHarness()
        self.addCleanup(harness.close)
        document = harness.root / "proposal.md"
        document.write_text(DERIVED_FINDINGS_DOCUMENT, encoding="utf-8")
        run_id, artifact_id = harness.run_and_artifact(
            "derived-proposal",
            run_type="proposal",
            artifact_type="proposal",
            refs=harness.base_refs,
        )

        result = findings_from_registered_document(
            str(harness.root),
            str(document),
            artifact_id=artifact_id,
            artifact_digest=file_digest(document),
            producer="impl-guide-proposal",
        )

        self.assertIn("proposal", CASE_OPENING_ARTIFACT_TYPES)
        self.assertEqual("invalid", result["status"])
        self.assertEqual(
            ["ARTIFACT_TYPE_HAS_NO_FINDINGS_TABLE:proposal"], result["reasons"]
        )

    def test_the_type_gate_carries_no_second_literal_of_the_artifact_types(
        self,
    ) -> None:
        """Where two sets must agree, assert the containment rather than copy it.

        The gate is `FINDINGS_TABLE_ARTIFACT_TYPES` itself, so a type added to
        `CASE_OPENING_ARTIFACT_TYPES` is admitted from that moment on rather than
        silently exempt. This asserts the source names the symbol and no member.
        """

        import lineage.cli as cli_module
        from lineage.cli import findings_from_registered_document
        from lineage.linter import FINDINGS_TABLE_ARTIFACT_TYPES

        # Identity, not equality: the admitter gates on the very object the
        # detector scans by, so no copy exists to fall behind.
        self.assertIs(
            FINDINGS_TABLE_ARTIFACT_TYPES, cli_module.FINDINGS_TABLE_ARTIFACT_TYPES
        )
        source = inspect.getsource(findings_from_registered_document)
        gate = source.split("not in FINDINGS_TABLE_ARTIFACT_TYPES")[0].rsplit("if ", 1)[
            -1
        ]
        self.assertEqual("artifact_type ", gate)
        for artifact_type in CASE_OPENING_ARTIFACT_TYPES:
            self.assertNotIn(f'"{artifact_type}"', source)


class DerivedFindingsContractPinTests(unittest.TestCase):
    """IMPL-3 — the contract half, scoped and mutation-checked.

    Each pin is bounded by two anchors that occur exactly once, and the slice is
    asserted to exclude the sentence that cross-references it, so a pointer
    provably cannot satisfy the pin.
    """

    ROOT = Path(__file__).resolve().parents[1]
    CONTRACT = ROOT / "references" / "lineage-v4-ingress.md"
    ARTIFACTS = ROOT / "references" / "lineage-v4-artifacts.md"
    COUNT_WORDS = {
        1: "One",
        2: "Two",
        3: "Three",
        4: "Four",
        5: "Five",
        6: "Six",
        7: "Seven",
    }

    def slice_between(self, start: str, end: str, source: Path | None = None) -> str:
        text = (source or self.CONTRACT).read_text(encoding="utf-8")
        self.assertEqual(1, text.count(start), f"anchor is not unique: {start!r}")
        self.assertEqual(1, text.count(end), f"anchor is not unique: {end!r}")
        head = text.index(start)
        tail = text.index(end, head)
        self.assertGreater(tail, head)
        return text[head:tail]

    def test_the_chosen_route_is_stated_in_its_own_subsection(self) -> None:
        region = self.slice_between(
            "\n### Reading the rows out of the registered document\n",
            "**Boundary — what a partial bootstrap never does.**",
        )
        self.assertLess(len(region), 5000, "slice grew past the subsection it pins")
        self.assertIn(
            "`ingest-findings --artifact-file <the registered document>` closes that. The\n"
            "request then carries `producer` and **no** `findings` key, and the command reads\n"
            "the rows itself through the one parser `lint`'s unadmitted-findings detector\n"
            "already uses",
            region,
        )

    def test_the_rejected_route_is_recorded_with_its_reason(self) -> None:
        region = self.slice_between(
            "\n### Reading the rows out of the registered document\n",
            "**Boundary — what a partial bootstrap never does.**",
        )
        self.assertIn(
            "**The rejected route, and why.** The alternative was to admit the rows inside\n"
            "`register-artifact`, so nothing would ever have to run a second command at all.\n"
            "It is refused.",
            region,
        )
        self.assertIn(
            "a second\nprovenance-establishing event type behind that one command",
            region,
        )
        self.assertIn(
            "`merge-reviews` registers a document over observations whose cases\nalready exist.",
            region,
        )

    def test_the_rejected_route_is_recorded_beside_the_code_as_well(self) -> None:
        """The contract says it is; this is the assertion that it is."""

        source = inspect.getsource(run_ingest_findings)
        self.assertIn(
            "**The route this repository rejected is recorded here, beside the code that",
            source,
        )
        self.assertIn("admit the rows inside\n    # `register-artifact`", source)

    def test_the_authority_boundary_names_the_skills_and_why_it_is_safe(self) -> None:
        region = self.slice_between(
            "**The findings admission in the `start-impl` and `impl-verify` rows is the one",
            "\n### Later admission: producer reproduction",
        )
        self.assertLess(len(region), 2500, "slice grew past the paragraph it pins")
        self.assertIn(
            "Those two skills may now open a case, which on an existing graph only\n"
            "`impl-guide` could do. It is safe because the authority was\n"
            "never the skill's in the first place",
            region,
        )
        self.assertIn(
            "**Opening is not closing.** A newly opened case has no attempt, and\n"
            "  `verification_recorded` resolves only cases an attempt covers",
            region,
        )
        # A pointer must not be able to satisfy the pin: the subsection that
        # states the route in full is cross-referenced from elsewhere and its
        # own text must not be inside this slice.
        self.assertNotIn("### Reading the rows out of the registered document", region)

    def test_every_dedicated_writer_the_code_holds_is_named_in_the_contract_table(
        self,
    ) -> None:
        """The containment that would have caught the row this card had to add.

        `findings_observed` had a dedicated writer in `PROVENANCE_EVENT_WRITERS`
        and no row in the table, so the contract read as though `append` could
        emit it. Derived from the code, one direction, never as equality.
        """

        from lineage.model import PROVENANCE_EVENT_WRITERS

        region = self.slice_between(
            "\n### Which events the generic writer may emit\n",
            "\n## Attempts, integration, and verification\n",
            source=self.ARTIFACTS,
        )
        for event_type, writer in PROVENANCE_EVENT_WRITERS.items():
            self.assertIn(
                f"`{event_type}`",
                region,
                f"{event_type} has a writer and no contract row",
            )
            self.assertIn(
                f"`{writer}`",
                region,
                f"{event_type}'s writer is named {writer} in the code and not in"
                " the table",
            )

    def test_the_case_opening_set_is_named_rather_than_re_listed(self) -> None:
        """The stale sentence this card was told to fix, guarded by derivation.

        It spelled out three members while the code held four. The replacement
        names the symbol, so the pin is that no member is enumerated beside it.
        """

        region = self.slice_between(
            "`CASE_OPENING_ARTIFACT_TYPES`\nin `lineage/schema.py`",
            "\nA registered report admits its findings",
        )
        self.assertIn("named here and deliberately not re-listed", region)
        for artifact_type in CASE_OPENING_ARTIFACT_TYPES:
            self.assertNotIn(f"`{artifact_type}`", region)

    def test_the_one_section_that_does_enumerate_them_matches_the_code(self) -> None:
        """`### A case does not have to come from an audit` introduces the set to
        a reader and is the better for listing it — so the guard is that its list
        and its count both come out equal to the code's."""

        region = self.slice_between(
            "### A case does not have to come from an audit",
            "\n## Event envelope\n",
            source=self.ARTIFACTS,
        )
        self.assertIn(
            f"{self.COUNT_WORDS[len(CASE_OPENING_ARTIFACT_TYPES)]} artifact types open cases",
            region,
        )
        for artifact_type in CASE_OPENING_ARTIFACT_TYPES:
            self.assertIn(f"`{artifact_type}`", region)


class ProducingSkillsAdmitTheirOwnFindingsTests(unittest.TestCase):
    """IMPL-3 — the step that stops admission being remembered.

    The skill files are where the widening is actually spent: a contract row
    that permits an append nobody runs changes nothing.
    """

    SKILLS = Path(__file__).resolve().parents[1]

    def slice_of(self, skill: str, start: str, end: str) -> str:
        if skill == "start-impl":
            text = read_start_impl_bundle(self.SKILLS)
        else:
            text = (self.SKILLS / skill / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(1, text.count(start), f"anchor is not unique: {start!r}")
        self.assertEqual(1, text.count(end), f"anchor is not unique: {end!r}")
        head = text.index(start)
        return text[head : text.index(end, head)]

    def test_impl_verify_admits_its_own_report_as_a_numbered_step(self) -> None:
        region = self.slice_of(
            "impl-verify",
            "10. **Normal graph flow only:** Admit this report's own `## Findings` rows",
            "\n### Step 2: Per-card verification\n",
        )
        self.assertLess(len(region), 2500)
        self.assertIn(
            "python3 references/lineage-v4.py ingest-findings --root . \\\n"
            "      --request findings-request.json --artifact-file <the report just registered>",
            region,
        )
        self.assertIn("`producer:\n    impl-verify`", region)
        self.assertIn("It carries **no `findings` key**", region)
        self.assertIn("This opens cases and\n    closes none", region)

    def test_start_impl_admits_its_own_report_where_the_rows_are_collected(
        self,
    ) -> None:
        region = self.slice_of(
            "start-impl",
            "**This run admits that table itself**",
            "\nCollecting writes no file",
        )
        self.assertLess(len(region), 2500)
        self.assertIn(
            "python3 references/lineage-v4.py ingest-findings --root . \\\n"
            "  --request findings-request.json --artifact-file <the report just registered>",
            region,
        )
        self.assertIn(
            "`producer: start-impl`,\nand `expected_graph_heads` — and **no `findings` key**",
            region,
        )
        self.assertIn("This opens cases and\ncloses none", region)

    def test_neither_skill_claims_the_derivation_can_declare_a_relation(self) -> None:
        """The one shape it cannot express, stated in both places a run meets it,
        because silence here loses a relation permanently to an immutable event."""

        for skill, anchor, end in (
            (
                "impl-verify",
                "Every finding this run wants to reach the graph belongs in",
                "\n## POST-REPORT: APPLY CLAUDE.md UPDATES\n",
            ),
            (
                "start-impl",
                "**This run admits that table itself**",
                "\nCollecting writes no file",
            ),
        ):
            region = self.slice_of(skill, anchor, end)
            self.assertIn("`related_case_ids`", region)
            self.assertIn("explicit `findings` list", region)


@unittest.skipUnless(shutil.which("git"), "Git is required")
class ArtifactBindingCorrectionTests(unittest.TestCase):
    """Corrections preserve artifact identity while replacing only retrieval binding."""

    repo_id = "repo-binding"
    repo_key = "github.com/acme/binding"
    component = "toolkit"
    project = {
        "project_id": "project-binding",
        "project_key": "acme/binding",
        "initiative_id": "initiative-binding",
    }

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="lineage-binding-correction-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / "README.md").write_text("base\n", encoding="utf-8")
        # The correction relation repairs an old registration, so the fixture
        # intentionally uses the pre-cutover event-file plane.
        init_ledger(
            self.root,
            project_id=self.project["project_id"],
            project_key=self.project["project_key"],
            initiative_id=self.project["initiative_id"],
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            initial_ref_set=ref_set(self.repo_id, self.component, "binding-root"),
        )
        self.git("init", "-q")
        self.git("add", "README.md", ".review-lineage")
        self.git("commit", "-qm", "base without reports")
        self.old_refs = current_git_ref_set(
            self.root, repo_id=self.repo_id, component=self.component
        )
        docs = self.root / "docs"
        docs.mkdir()
        self.documents: dict[str, Path] = {}
        for index in range(1, 9):
            path = docs / f"receipt-{index}.md"
            path.write_bytes(f"# Receipt {index}\n".encode())
            self.documents[f"artifact-correction-{index}"] = path
        (docs / "wrong.md").write_bytes(b"# Different document\n")
        self.git("add", "docs")
        self.git("commit", "-qm", "finalize eight reports")
        self.new_refs = current_git_ref_set(
            self.root, repo_id=self.repo_id, component=self.component
        )

    def git(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                "git",
                "-C",
                str(self.root),
                "-c",
                "user.name=Lineage Tests",
                "-c",
                "user.email=lineage-tests@example.invalid",
                "-c",
                "commit.gpgsign=false",
                *args,
            ],
            check=True,
            capture_output=True,
            text=True,
        )

    @staticmethod
    def scope(refs: list[dict[str, str]]) -> list[dict[str, str]]:
        return [
            {"repo_id": ref["repo_id"], "component": ref["component"]} for ref in refs
        ]

    def event(
        self,
        event_id: str,
        event_type: str,
        payload: dict[str, Any],
        *,
        scope: list[dict[str, str]] | None = None,
    ) -> dict[str, Any]:
        return {
            "event_id": event_id,
            "event_type": event_type,
            "project": self.project,
            "scope": self.scope(self.new_refs) if scope is None else scope,
            "payload": payload,
        }

    def register_invalid_artifact(self, index: int) -> dict[str, Any]:
        artifact_id = f"artifact-correction-{index}"
        run_id = f"run-correction-{index}"
        document = self.documents[artifact_id]
        relative_path = f"docs/{document.name}"
        append_event(
            self.root,
            self.event(
                f"evt-run-correction-{index}",
                "run_recorded",
                {
                    "run_id": run_id,
                    "run_type": "implementation",
                    "ref_set": self.old_refs,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
                scope=self.scope(self.old_refs),
            ),
            graph_heads(self.root),
        )
        content_digest = file_digest(document)
        register_finalized_artifact(
            self.root,
            self.event(
                f"evt-artifact-correction-{index}",
                "artifact_registered",
                {
                    "artifact_id": artifact_id,
                    "artifact_type": "implementation_report",
                    "document_ref": (
                        f"repo:{self.repo_key}@{self.old_refs[0]['head']}:{relative_path}"
                    ),
                    "content_digest": content_digest,
                    "ref_set": self.old_refs,
                    "document_ref_set": self.old_refs,
                    "run_id": run_id,
                    "based_on": [],
                },
                scope=self.scope(self.old_refs),
            ),
            graph_heads(self.root),
            document,
        )
        return {
            "artifact_id": artifact_id,
            "run_id": run_id,
            "path": relative_path,
            "content_digest": content_digest,
        }

    def correction(self, artifact: dict[str, Any]) -> dict[str, Any]:
        return {
            "artifact_id": artifact["artifact_id"],
            "run_id": artifact["run_id"],
            "ref_set": self.old_refs,
            "content_digest": artifact["content_digest"],
            "previous_document_ref": (
                f"repo:{self.repo_key}@{self.old_refs[0]['head']}:{artifact['path']}"
            ),
            "previous_document_ref_set": self.old_refs,
            "document_ref": (
                f"repo:{self.repo_key}@{self.new_refs[0]['head']}:{artifact['path']}"
            ),
            "document_ref_set": self.new_refs,
        }

    def correction_event(
        self,
        corrections: list[dict[str, Any]],
        *,
        event_id: str = "evt-artifact-bindings-corrected",
        scope: list[dict[str, str]] | None = None,
    ) -> dict[str, Any]:
        return self.event(
            event_id,
            ARTIFACT_BINDING_CORRECTION_EVENT,
            {"corrections": corrections},
            scope=scope,
        )

    def append_corrections(
        self, corrections: list[dict[str, Any]], **kwargs: Any
    ) -> dict[str, Any]:
        return append_artifact_binding_correction_batch(
            self.root,
            self.correction_event(corrections, **kwargs),
            graph_heads(self.root),
        )

    def test_eight_corrections_preserve_identity_and_expose_original_and_effective_bindings(
        self,
    ) -> None:
        artifacts = [self.register_invalid_artifact(index) for index in range(1, 9)]
        before = {
            artifact["artifact_id"]: {
                "run_id": artifact["run_id"],
                "ref_set": self.old_refs,
                "content_digest": artifact["content_digest"],
            }
            for artifact in artifacts
        }

        sealed = self.append_corrections(
            [self.correction(artifact) for artifact in artifacts]
        )
        projected = project_artifact_bindings(self.root)
        lint_result = lint(self.root)

        self.assertEqual(ARTIFACT_BINDING_CORRECTION_EVENT, sealed["event_type"])
        self.assertEqual("complete", projected["status"])
        self.assertEqual("complete", lint_result["status"])
        self.assertEqual(8, lint_result["artifact_binding_integrity"]["verified_bytes"])
        self.assertEqual(8, len(projected["artifact_bindings"]))
        for row in projected["artifact_bindings"]:
            artifact_id = row["artifact_id"]
            expected = before[artifact_id]
            self.assertEqual(expected["run_id"], row["run_id"])
            self.assertEqual(expected["ref_set"], row["ref_set"])
            self.assertEqual(expected["content_digest"], row["content_digest"])
            self.assertIn(
                self.old_refs[0]["head"], row["original_binding"]["document_ref"]
            )
            self.assertIn(
                self.new_refs[0]["head"], row["effective_binding"]["document_ref"]
            )
            self.assertEqual(self.old_refs, row["original_binding"]["document_ref_set"])
            self.assertEqual(
                self.new_refs, row["effective_binding"]["document_ref_set"]
            )
            artifact = load_graph(self.root).artifacts[artifact_id]
            self.assertEqual(expected["run_id"], artifact["run_id"])
            self.assertEqual(expected["ref_set"], artifact["ref_set"])
            self.assertEqual(expected["content_digest"], artifact["content_digest"])

    def assert_refused(
        self,
        corrections: list[dict[str, Any]],
        pattern: str,
        *,
        exception: type[Exception] = GraphError,
        **kwargs: Any,
    ) -> None:
        before = graph_heads(self.root)
        with self.assertRaisesRegex(exception, pattern):
            self.append_corrections(corrections, **kwargs)
        self.assertEqual(before, graph_heads(self.root))

    def test_correction_batch_refuses_identity_staleness_scope_and_byte_proof_bypasses(
        self,
    ) -> None:
        artifact = self.register_invalid_artifact(1)
        correction = self.correction(artifact)

        forged_run = dict(correction)
        forged_run["run_id"] = "run-forged"
        self.assert_refused([forged_run], r"^ARTIFACT_BINDING_CORRECTION_RUN_MISMATCH$")
        forged_semantic_ref = dict(correction)
        forged_semantic_ref["ref_set"] = self.new_refs
        self.assert_refused(
            [forged_semantic_ref],
            r"^ARTIFACT_BINDING_CORRECTION_SEMANTIC_REF_MISMATCH$",
        )
        forged_digest = dict(correction)
        forged_digest["content_digest"] = digest("forged artifact digest")
        self.assert_refused(
            [forged_digest], r"^ARTIFACT_BINDING_CORRECTION_DIGEST_IDENTITY_MISMATCH$"
        )
        stale_previous = dict(correction)
        stale_previous["previous_document_ref"] = (
            f"repo:{self.repo_key}@{self.old_refs[0]['head']}:docs/stale.md"
        )
        self.assert_refused(
            [stale_previous],
            r"^ARTIFACT_BINDING_CORRECTION_PREVIOUS_DOCUMENT_REF_MISMATCH$",
        )
        no_change = dict(correction)
        no_change["document_ref"] = no_change["previous_document_ref"]
        no_change["document_ref_set"] = no_change["previous_document_ref_set"]
        self.assert_refused([no_change], r"^ARTIFACT_BINDING_CORRECTION_NO_CHANGE$")
        wrong_ref_set = dict(correction)
        wrong_ref_set["document_ref_set"] = self.old_refs
        self.assert_refused([wrong_ref_set], r"^DOCUMENT_REF_REVISION_NOT_ADMITTED:")
        duplicate = [dict(correction), dict(correction)]
        self.assert_refused(
            duplicate,
            r"^DUPLICATE_ARTIFACT_BINDING_CORRECTION:artifact-correction-1$",
        )
        self.assert_refused(
            [correction],
            r"^ARTIFACT_BINDING_CORRECTION_SCOPE_MISMATCH$",
            scope=[],
        )
        missing_bytes = dict(correction)
        missing_bytes["document_ref"] = (
            f"repo:{self.repo_key}@{self.new_refs[0]['head']}:docs/missing.md"
        )
        self.assert_refused(
            [missing_bytes],
            r"^ARTIFACT_BINDING_CORRECTION_DOCUMENT_MISSING_AT_BOUND_REVISION:",
        )
        mismatched_bytes = dict(correction)
        mismatched_bytes["document_ref"] = (
            f"repo:{self.repo_key}@{self.new_refs[0]['head']}:docs/wrong.md"
        )
        self.assert_refused(
            [mismatched_bytes],
            r"^ARTIFACT_BINDING_CORRECTION_DIGEST_MISMATCH:artifact-correction-1$",
        )
        unavailable_bytes = dict(correction)
        unavailable_refs = [
            {**self.new_refs[0], "head": git_ref("correction-unavailable")}
        ]
        unavailable_bytes["document_ref"] = (
            f"repo:{self.repo_key}@{unavailable_refs[0]['head']}:docs/receipt-1.md"
        )
        unavailable_bytes["document_ref_set"] = unavailable_refs
        self.assert_refused(
            [unavailable_bytes],
            r"^ARTIFACT_BINDING_CORRECTION_REPOSITORY_UNAVAILABLE:artifact-correction-1$",
            exception=LedgerError,
        )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
