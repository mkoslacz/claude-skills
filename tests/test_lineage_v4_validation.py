"""Invariant, resolver, concurrency, and negative-path tests for V4."""

from __future__ import annotations

import ast
import contextlib
import inspect
import io
import json
import re
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

import lineage.model as model
import lineage.snapshot as snapshot_module

from lineage import (
    GraphError,
    SnapshotError,
    StaleGraphHead,
    create_snapshot,
    ingest_proposal,
    ingest_review,
    load_graph,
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
from lineage.linter import lint
from lineage.model import CASE_OPENING_ARTIFACT_TYPES, append_event
from lineage.resolver import resolve
from lineage.snapshot import (
    DEFAULT_EXCLUSIONS,
    RECORDED_EXCLUSIONS_PATH,
    RECORDED_EXCLUSIONS_SCHEMA,
    _normalise_exclusions,
    canonical_exclusions,
    create_or_reuse_snapshot,
    recorded_exclusions,
    snapshot_reuse_record,
    verify_snapshot,
)

from tests.lineage_test_support import LedgerHarness, digest, fixture, git_ref, ref_set
from tests.start_impl_test_support import read_start_impl_bundle

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = "references/lineage-v4.md"


def read_repository_file(relative_path: str) -> str:
    return (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")


def normalized(text: str) -> str:
    """Collapse every run of whitespace so a re-wrap is not a contract change."""

    return " ".join(text.split())


def section(raw: str, heading: str, next_heading: str) -> str:
    """The normalized text between two headings, exclusive of the second.

    `references/lineage-v4.md` cites its own headings and rules in prose, so an
    unscoped `assertIn` over the whole file is satisfied by the cross-reference
    that quotes a rule rather than by the rule itself. Every contract pin below
    is scoped through here, and a heading only counts on its own line — slicing
    from a citation silently widens the scope past the section it names.
    """

    opening = f"\n{heading}\n"
    closing = f"\n{next_heading}\n"
    start = raw.index(opening)
    end = raw.index(closing, start + len(opening))
    return normalized(raw[start:end])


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
        gate = resolve(
            h.root,
            h.request(
                "start-impl",
                ["case-parallel"],
                guide_artifact_id=guide,
                attempt_id="attempt-new-on-parallel-frontier",
                mode="create",
                expected_head_set=refs,
            ),
        )
        self.assertEqual("ambiguous", gate["status"])
        self.assertIn("PARALLEL_GRAPH_HEADS_REQUIRE_RECONCILIATION", gate["reasons"])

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

    def test_resolver_returns_complete_stale_unavailable_and_rejects_latest(
        self,
    ) -> None:
        vector = fixture("latest-selector.json")
        h = self.harness()
        case_id = "case-resolver"
        refs_a = h.base_refs
        refs_b = ref_set(h.primary_repo_id, h.primary_component, "resolver-new-head")
        h.open_case(case_id)
        _, review = h.observe("resolver-review", case_id, refs_a, "open")
        complete_request = h.request(
            "impl-guide",
            [case_id],
            source_artifact_id=review,
            source_ref_set=refs_a,
        )
        self.assertEqual("complete", resolve(h.root, complete_request)["status"])

        h.integrate(
            "resolver-manual-hotfix",
            operation="manual_hotfix",
            expected_refs=refs_a,
            result_refs=refs_b,
            case_ids=[case_id],
            reason="test the code-head staleness gate",
        )
        self.assertEqual("stale", resolve(h.root, complete_request)["status"])
        unavailable = resolve(
            h.root,
            h.request(
                "impl-guide",
                [case_id],
                source_artifact_id="artifact-missing",
                source_ref_set=refs_b,
            ),
        )
        self.assertEqual("unavailable", unavailable["status"])
        latest = resolve(
            h.root,
            h.request(
                "impl-guide",
                [case_id],
                source_artifact_id="latest",
                source_ref_set=refs_b,
            ),
        )
        self.assertEqual(vector["expected"]["resolver_status"], latest["status"])
        self.assertTrue(
            latest["reasons"][0].startswith(vector["expected"]["error_prefix"])
        )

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
        verify_gate = resolve(
            h.root,
            h.request(
                "impl-verify",
                [case_id],
                guide_artifact_id=guide,
                attempt_ids=["attempt-verify-authority"],
                verified_ref_set=h.base_refs,
            ),
        )
        self.assertEqual("stale", verify_gate["status"])
        self.assertIn(
            "ATTEMPT_NOT_IMPLEMENTED:attempt-verify-authority", verify_gate["reasons"]
        )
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
        h = self.harness()
        case_id = "case-cli-verify-writer"
        h.open_case(case_id)
        guide = h.guide("guide-cli-verify-writer", h.base_refs, case_ids=[case_id])
        h.start_attempt("attempt-cli-verify-writer", guide, [case_id], h.base_refs)
        h.progress_attempt("attempt-cli-verify-writer", h.base_refs)
        verify_run, verify_artifact = h.run_and_artifact(
            "verify-cli-writer",
            run_type="verification",
            artifact_type="verification_report",
            refs=h.base_refs,
        )
        h.append(
            "evt-observation-cli-verify-writer",
            "observation_recorded",
            {
                "observation_id": "observation-cli-verify-writer",
                "artifact_id": verify_artifact,
                "run_id": verify_run,
                "case_id": case_id,
                "status": "not_observed",
                "ref_set": h.base_refs,
            },
            scope=h.scope(h.base_refs),
        )
        event_file = h.root / "verification-event.json"
        event_file.write_text(
            json.dumps(
                h.raw_event(
                    "evt-cli-verify-writer",
                    "verification_recorded",
                    {
                        "verify_artifact_id": verify_artifact,
                        "verification_run_id": verify_run,
                        "guide_artifact_id": guide,
                        "attempt_ids": ["attempt-cli-verify-writer"],
                        "verified_ref_set": h.base_refs,
                        "outcome": "passed",
                        "case_results": [{"case_id": case_id, "result": "resolved"}],
                    },
                    scope=h.scope(h.base_refs),
                )
            ),
            encoding="utf-8",
        )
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

        writer_output = io.StringIO()
        with contextlib.redirect_stdout(writer_output):
            self.assertEqual(
                0,
                cli_main(
                    [
                        "impl-verify-record",
                        "--root",
                        str(h.root),
                        "--event",
                        str(event_file),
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

    def test_default_snapshot_exclusions_protect_the_ledger_and_bytecode(self) -> None:
        # No caller exclusions at all (the CLI's `--exclude` omitted, which
        # argparse passes through as `None`): the graph's own ledger, VCS
        # metadata, and generated Python bytecode must still never appear in
        # the snapshot.
        h = self.harness()
        (h.root / "app.py").write_text("print('source')\n", encoding="utf-8")
        git_dir = h.root / ".git"
        git_dir.mkdir()
        (git_dir / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
        # Bytecode goes where the interpreter actually writes it — inside each
        # package, never at the repository root. Asserting the root-level case
        # is what let this default be inert in every real tree: `__pycache__`
        # was in the tuple and matched nothing, so 26 `.pyc` files entered the
        # audited head and it moved whenever the tests ran under a different
        # runner.
        for package in ("pkg", "tests"):
            cache = h.root / package / "__pycache__"
            cache.mkdir(parents=True)
            (cache / f"{package}.cpython-312.pyc").write_bytes(b"\x00")
            (h.root / package / f"{package}.py").write_text("x = 1\n", encoding="utf-8")
        (h.root / ".pytest_cache").mkdir()
        (h.root / ".pytest_cache" / "CACHEDIR.TAG").write_text(
            "Signature\n", encoding="utf-8"
        )
        worktree = h.root / ".claude" / "worktrees" / "agent-a"
        worktree.mkdir(parents=True)
        (worktree / "app.py").write_text(
            "print('a whole second copy')\n", encoding="utf-8"
        )

        manifest = create_snapshot(
            h.root,
            repo_id=h.primary_repo_id,
            repo_key="github.com/acme/web",
            component=h.primary_component,
        )

        paths = {entry["path"] for entry in manifest["entries"]}
        self.assertEqual({"app.py", "pkg/pkg.py", "tests/tests.py"}, paths)
        self.assertEqual(
            {
                ".git",
                ".review-lineage",
                "__pycache__",
                ".pytest_cache",
                ".claude/worktrees",
                ".DS_Store",
            },
            set(manifest["exclusions"]),
        )

    def test_a_path_exclusion_stays_a_location_and_a_bare_name_is_a_kind(self) -> None:
        # The two entry shapes must not collapse into each other. `docs/audits`
        # names one directory and may not swallow an unrelated `audits/` deeper
        # in the tree; `__pycache__` names a kind of directory and must match
        # wherever the toolchain puts one.
        h = self.harness()
        for relative in (
            "src/audits/keep.py",
            "docs/audits/report.md",
            "src/__pycache__/gone.pyc",
        ):
            target = h.root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("x\n", encoding="utf-8")

        manifest = create_snapshot(
            h.root,
            repo_id=h.primary_repo_id,
            repo_key="github.com/acme/web",
            component=h.primary_component,
            exclusions=["docs/audits"],
        )

        self.assertEqual(
            {"src/audits/keep.py"}, {entry["path"] for entry in manifest["entries"]}
        )

    def test_caller_exclusions_union_with_immutable_defaults_instead_of_replacing_them(
        self,
    ) -> None:
        # This is the documented review-flow shape: every skill passes
        # `--exclude docs/audits` and nothing else. Under the old
        # replace-not-union code that silently dropped `.git` and
        # `.review-lineage` from protection; the v3 audit had to restate both
        # by hand. They must now survive on their own.
        h = self.harness()
        (h.root / "app.py").write_text("print('source')\n", encoding="utf-8")
        git_dir = h.root / ".git"
        git_dir.mkdir()
        (git_dir / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
        audits_dir = h.root / "docs" / "audits"
        audits_dir.mkdir(parents=True)
        (audits_dir / "report.md").write_text("# report\n", encoding="utf-8")

        manifest = create_snapshot(
            h.root,
            repo_id=h.primary_repo_id,
            repo_key="github.com/acme/web",
            component=h.primary_component,
            exclusions=["docs/audits"],
        )

        paths = {entry["path"] for entry in manifest["entries"]}
        self.assertEqual({"app.py"}, paths)
        # The manifest records the effective (unioned) exclusion list, not
        # just what the caller passed.
        self.assertEqual(
            {
                ".git",
                ".review-lineage",
                "__pycache__",
                ".pytest_cache",
                ".claude/worktrees",
                ".DS_Store",
                "docs/audits",
            },
            set(manifest["exclusions"]),
        )

    def test_cli_snapshot_survives_a_report_written_into_the_excluded_directory_after(
        self,
    ) -> None:
        # E2E, through the actual CLI: snapshot with `--exclude docs/audits`
        # -> write the review's own report into that now-excluded directory
        # -> verify-snapshot must still return `complete`. This is the exact
        # admit-then-self-invalidate sequence finding #7 described.
        h = self.harness()
        (h.root / "app.py").write_text("print('source')\n", encoding="utf-8")

        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-snapshot-cli-")
        self.addCleanup(temporary.cleanup)
        manifest_path = Path(temporary.name) / "snapshot.json"

        snapshot_output = io.StringIO()
        with contextlib.redirect_stdout(snapshot_output):
            snapshot_exit_code = cli_main(
                [
                    "snapshot",
                    "--root",
                    str(h.root),
                    "--repo-id",
                    h.primary_repo_id,
                    "--repo-key",
                    "github.com/acme/web",
                    "--component",
                    h.primary_component,
                    "--output",
                    str(manifest_path),
                    "--exclude",
                    "docs/audits",
                ]
            )
        self.assertEqual(0, snapshot_exit_code)

        audits_dir = h.root / "docs" / "audits"
        audits_dir.mkdir(parents=True)
        (audits_dir / "report.md").write_text("# report\n", encoding="utf-8")

        verify_output = io.StringIO()
        with contextlib.redirect_stdout(verify_output):
            verify_exit_code = cli_main(
                [
                    "verify-snapshot",
                    "--root",
                    str(h.root),
                    "--manifest",
                    str(manifest_path),
                ]
            )
        self.assertEqual(0, verify_exit_code)
        self.assertIn('"status": "complete"', verify_output.getvalue())


class SnapshotExclusionNarrowingGuardTests(unittest.TestCase):
    """IMPL-4 — `case_8649476f85e85e6bd722eb35`.

    Read `_normalise_exclusions` (`lineage/snapshot.py`) before trusting any
    assertion below: it already unions caller-supplied exclusions with
    `DEFAULT_EXCLUSIONS` (through `default_values`, then
    `sorted(set(normalised))`), so a caller cannot narrow them today.
    The case stayed open anyway because the working code arrived through an
    attemptless movement record, not an attempt, and the only existing
    coverage —
    `test_the_run_exclusions_really_leave_the_reports_outside_the_tree` in
    `tests/test_lineage_v4_routing_contract.py` — is a positive union test
    with no route that tries to narrow. These tests are that missing
    negative coverage: one per route enumerated in the card, each asserting
    the result still contains every member of `DEFAULT_EXCLUSIONS`
    (containment, never equality against a hard-coded tuple) or that the
    attempt is rejected outright.
    """

    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    def assert_defaults_are_a_subset_of(self, result: list[str]) -> None:
        self.assertLessEqual(set(DEFAULT_EXCLUSIONS), set(result))

    def test_an_empty_list_still_yields_every_default(self) -> None:
        self.assert_defaults_are_a_subset_of(_normalise_exclusions([]))

    def test_none_still_yields_every_default(self) -> None:
        # The CLI's `--exclude` omitted, which argparse passes through as
        # `None` — the everyday shape of "no caller exclusions at all".
        self.assert_defaults_are_a_subset_of(_normalise_exclusions(None))

    def test_a_list_that_omits_every_default_still_yields_every_default(self) -> None:
        result = _normalise_exclusions(["some/unrelated/path"])
        self.assert_defaults_are_a_subset_of(result)
        self.assertIn("some/unrelated/path", result)

    def test_a_list_containing_only_some_defaults_still_yields_every_default(
        self,
    ) -> None:
        # The caller names two of the five defaults and nothing else; the
        # other three must not be dropped just because the caller did not
        # repeat them.
        result = _normalise_exclusions([".git", "__pycache__"])
        self.assert_defaults_are_a_subset_of(result)

    def test_a_value_that_normalizes_to_a_defaults_path_prefix_does_not_replace_it(
        self,
    ) -> None:
        # ".claude" is a path-prefix of the default ".claude/worktrees" (the
        # default sits inside it). A caller supplying the shorter path must
        # not cause the code to treat the longer default as already covered
        # and drop it — the two are distinct entries under this module's own
        # matching rule (a bare name matches by kind anywhere; a path
        # matches only at its own location).
        result = _normalise_exclusions([".claude"])
        self.assert_defaults_are_a_subset_of(result)
        self.assertIn(".claude", result)
        self.assertIn(".claude/worktrees", result)

    def test_an_absolute_path_is_rejected_outright(self) -> None:
        # Fail closed, not silently narrowed-but-accepted: an absolute path
        # must never become part of the exclusion set.
        with self.assertRaises(SnapshotError):
            _normalise_exclusions(["/etc/passwd"])

    def test_a_dotdot_segment_is_rejected_outright(self) -> None:
        with self.assertRaises(SnapshotError):
            _normalise_exclusions(["../secrets"])
        # The same check must catch a `..` past the first segment, not only
        # a leading one.
        with self.assertRaises(SnapshotError):
            _normalise_exclusions([".git/../secrets"])

    def test_a_differently_spelled_separator_does_not_shadow_the_real_default(
        self,
    ) -> None:
        # A backslash is not a POSIX path separator, so
        # ".claude\\worktrees" is one opaque component, not two segments —
        # it must not be treated as an alternate spelling of the real
        # ".claude/worktrees" default. The real default must still be
        # present, untouched, alongside the caller's odd (and harmless)
        # extra entry.
        result = _normalise_exclusions([".claude\\worktrees"])
        self.assert_defaults_are_a_subset_of(result)
        self.assertIn(".claude/worktrees", result)

    def test_caller_passing_default_exclusions_back_produces_no_duplicates(
        self,
    ) -> None:
        # Edge case named in the card: a caller that repeats
        # `DEFAULT_EXCLUSIONS` verbatim, or re-spelled with a trailing
        # separator, must not change the manifest by duplicating entries.
        # Length is compared against `len(DEFAULT_EXCLUSIONS)` itself, never
        # a hard-coded count, so this stays true if a default is ever added.
        result = _normalise_exclusions(list(DEFAULT_EXCLUSIONS))
        self.assertEqual(len(DEFAULT_EXCLUSIONS), len(result))
        self.assert_defaults_are_a_subset_of(result)

        respelled = _normalise_exclusions([f"{item}/" for item in DEFAULT_EXCLUSIONS])
        self.assertEqual(len(DEFAULT_EXCLUSIONS), len(respelled))
        self.assert_defaults_are_a_subset_of(respelled)

    def test_review_lineage_has_no_admission_route_regardless_of_caller_input(
        self,
    ) -> None:
        # Edge case named in the card: `.review-lineage` is this graph's own
        # event log and has no caller-facing "include" route at all. Assert
        # it by name here, not only as one member of the whole-tuple
        # containment checks above.
        attempts: list[list[str] | None] = [
            [],
            None,
            [".review-lineage"],
            ["some/unrelated/path"],
            [".claude"],
        ]
        for attempt in attempts:
            with self.subTest(attempt=attempt):
                self.assertIn(".review-lineage", _normalise_exclusions(attempt))

    def test_full_snapshot_still_excludes_ledger_and_bytecode_with_caller_exclusions_present(
        self,
    ) -> None:
        # Integration scenario from the card: go through the real
        # `create_snapshot` entry point, not just the private normaliser,
        # against a tree with genuine ledger content (the harness's
        # `init_ledger`) and genuine bytecode, while the caller supplies its
        # own exclusion — mirroring every review skill's actual
        # `--exclude docs/audits` call.
        h = self.harness()
        (h.root / "app.py").write_text("print('source')\n", encoding="utf-8")
        cache = h.root / "lineage" / "__pycache__"
        cache.mkdir(parents=True)
        (cache / "snapshot.cpython-312.pyc").write_bytes(b"\x00")
        audits_dir = h.root / "docs" / "audits"
        audits_dir.mkdir(parents=True)
        (audits_dir / "report.md").write_text("# report\n", encoding="utf-8")

        manifest = create_snapshot(
            h.root,
            repo_id=h.primary_repo_id,
            repo_key="github.com/acme/web",
            component=h.primary_component,
            exclusions=["docs/audits"],
        )

        paths = {entry["path"] for entry in manifest["entries"]}
        self.assertEqual({"app.py"}, paths)
        self.assertNotIn("docs/audits/report.md", paths)
        self.assert_defaults_are_a_subset_of(manifest["exclusions"])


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

    def workspace(self) -> tuple[Path, Path, dict[str, Any]]:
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
        manifest = create_snapshot(
            root, repo_id=self.repo_id, repo_key=self.repo_key, component=self.component
        )
        return root, document, manifest

    def item(self, title: str = "Export bookings to CSV") -> dict[str, Any]:
        from lineage.ingress import review_case_fingerprint

        return {
            "producer_key": "PROP-1",
            "fingerprint": review_case_fingerprint(
                "impl-guide-proposal", {"kind": "capability", "outcome": title.lower()}
            ),
            "title": title,
        }

    def request(self, manifest: dict[str, Any], **overrides: Any) -> dict[str, Any]:
        body: dict[str, Any] = {
            "project_id": self.project_id,
            "project_key": self.project_key,
            "repo_id": self.repo_id,
            "repo_key": self.repo_key,
            "proposal_run_id": "run-proposal-refusal",
            "artifact_id": "artifact-proposal-refusal",
            "document_ref": (
                f"repo:{self.repo_key}@{manifest['snapshot_digest']}"
                ":docs/impl-guides/proposal.md"
            ),
            "items": [self.item()],
            "expected_graph_heads": ["GENESIS"],
        }
        body.update(overrides)
        return body

    def run_cli(
        self,
        root: Path,
        document: Path,
        manifest: dict[str, Any],
        request: dict[str, Any],
    ):
        base = document.parent
        request_path = base / "request.json"
        request_path.write_text(json.dumps(request), encoding="utf-8")
        snapshot_path = base / "snapshot.json"
        snapshot_path.write_text(json.dumps(manifest), encoding="utf-8")
        captured = io.StringIO()
        with contextlib.redirect_stdout(captured):
            exit_code = cli_main(
                [
                    "ingest-proposal",
                    "--root",
                    str(root),
                    "--snapshot",
                    str(snapshot_path),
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
        root, document, manifest = self.workspace()
        outcome = ingest_proposal(
            root,
            snapshot_manifest=manifest,
            artifact_file=document,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            proposal_run_id="run-proposal-refusal",
            artifact_id="artifact-proposal-refusal",
            document_ref=f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/i.md",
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

        root, document, manifest = self.workspace()
        outcome = ingest_review(
            root,
            snapshot_manifest=manifest,
            artifact_file=document,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-review-empty",
            artifact_id="artifact-review-empty",
            document_ref=f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/a.md",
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

        root, document, manifest = self.workspace()
        outcome = ingest_review(
            root,
            snapshot_manifest=manifest,
            artifact_file=document,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-proposal-direct",
            artifact_id="artifact-proposal-direct",
            document_ref=f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/i.md",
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
        root, document, manifest = self.workspace()
        request = self.request(manifest)
        request["findings"] = [request.pop("items")]

        exit_code, result = self.run_cli(root, document, manifest, request)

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

        root, document, manifest = self.workspace()
        request = self.request(manifest, Items=[self.item()], propsal_run_id="typo")

        exit_code, result = self.run_cli(root, document, manifest, request)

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

        source = inspect.getsource(run_ingest_proposal)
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

        root, document, manifest = self.workspace()
        request = self.request(manifest, source_available=True, bootstrap=None)
        self.assertEqual([], proposal_request_key_reasons(request))

        exit_code, result = self.run_cli(root, document, manifest, request)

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

    def workspace(self) -> tuple[Path, Path, dict[str, Any]]:
        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-review-refusal-")
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name)
        root = base / "repository"
        root.mkdir()
        (root / "service.py").write_text("def run():\n    return 1\n", encoding="utf-8")
        document = base / "review.md"
        document.write_text("# Review\n\nOne finding.\n", encoding="utf-8")
        manifest = create_snapshot(
            root, repo_id=self.repo_id, repo_key=self.repo_key, component=self.component
        )
        return root, document, manifest

    def finding(self, title: str = "Unbounded retry") -> dict[str, Any]:
        from lineage.ingress import review_case_fingerprint

        return {
            "producer_key": "CR-1",
            "fingerprint": review_case_fingerprint(
                "extended-code-review", {"area": 3, "outcome": title.lower()}
            ),
            "title": title,
        }

    def request(self, manifest: dict[str, Any], **overrides: Any) -> dict[str, Any]:
        body: dict[str, Any] = {
            "project_id": self.project_id,
            "project_key": self.project_key,
            "repo_id": self.repo_id,
            "repo_key": self.repo_key,
            "review_run_id": "run-review-refusal",
            "artifact_id": "artifact-review-refusal",
            "document_ref": (
                f"repo:{self.repo_key}@{manifest['snapshot_digest']}"
                ":docs/audits/code-review-report-v1.md"
            ),
            "findings": [self.finding()],
            "expected_graph_heads": ["GENESIS"],
        }
        body.update(overrides)
        return body

    def run_cli(
        self,
        root: Path,
        document: Path,
        manifest: dict[str, Any],
        request: dict[str, Any],
        command: str = "ingest-review",
    ) -> tuple[int, Any]:
        base = document.parent
        request_path = base / "request.json"
        request_path.write_text(json.dumps(request), encoding="utf-8")
        snapshot_path = base / "snapshot.json"
        snapshot_path.write_text(json.dumps(manifest), encoding="utf-8")
        captured = io.StringIO()
        with contextlib.redirect_stdout(captured):
            exit_code = cli_main(
                [
                    command,
                    "--root",
                    str(root),
                    "--snapshot",
                    str(snapshot_path),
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

        root, document, manifest = self.workspace()
        request = self.request(manifest)
        request["items"] = [request.pop("findings")]

        exit_code, result = self.run_cli(root, document, manifest, request)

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

        root, document, manifest = self.workspace()
        request = self.request(manifest, expect=["GENESIS"])

        exit_code, result = self.run_cli(root, document, manifest, request)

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

        root, document, manifest = self.workspace()
        request = self.request(manifest, Findings=[self.finding()], revie_run_id="typo")

        exit_code, result = self.run_cli(root, document, manifest, request)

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

        root, document, manifest = self.workspace()
        request = self.request(manifest, findings=[])

        exit_code, result = self.run_cli(root, document, manifest, request)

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

    def test_the_whitelist_covers_every_key_the_handler_actually_reads(self) -> None:
        """Derived from the handler's own source, not from a second hand list.

        The whitelist is only worth having while it equals what
        `run_ingest_review` reads. A key added to the handler and forgotten here
        is refused for every caller; a key dropped from the handler and left
        here goes back to being silently ignored. Reading the source catches
        both, which a hand-maintained copy of the list cannot.
        """

        source = inspect.getsource(run_ingest_review)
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

        root, document, manifest = self.workspace()
        request = self.request(manifest, source_available=True, bootstrap=None)
        self.assertEqual([], review_request_key_reasons(request))

        exit_code, result = self.run_cli(root, document, manifest, request)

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

        root, document, manifest = self.workspace()
        request = self.request(manifest, proposal_run_id="run-proposal-refusal")
        request["items"] = [request.pop("findings")]
        request["findings"] = [self.finding("A second list under the review key")]
        del request["review_run_id"]

        exit_code, result = self.run_cli(
            root, document, manifest, request, "ingest-proposal"
        )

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
    the point. `source_available` defaults to `True` at three sites: a misnamed
    key there does not lose a list, it turns a caller's explicit self-block into
    "source available", which is the same defect pointed the other way. Scanning
    only for empty containers would have left three fail-open reads inside the
    very file this guard is about — which is the failure this repository has now
    recorded five times.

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

    def workspace(self) -> tuple[Path, Path, dict[str, Any]]:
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
        manifest = create_snapshot(
            root, repo_id=self.repo_id, repo_key=self.repo_key, component=self.component
        )
        # A review that found nothing is legal, and it registers exactly the
        # artifact and run this command then admits a findings table from.
        seed = ingest_review(
            root,
            snapshot_manifest=manifest,
            artifact_file=document,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-findings-refusal",
            artifact_id="artifact-findings-refusal",
            document_ref=(
                f"repo:{self.repo_key}@{manifest['snapshot_digest']}"
                ":docs/audits/code-review-report-v1.md"
            ),
            findings=[],
            expected_graph_heads=["GENESIS"],
        )
        self.assertEqual("complete", seed["status"])
        self.seed = seed
        return root, document, manifest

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
    ) -> tuple[Path, Path, dict[str, Any]]:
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
        manifest = create_snapshot(
            root, repo_id=self.repo_id, repo_key=self.repo_key, component=self.component
        )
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
                snapshot_manifest=manifest,
                artifact_file=report,
                project_id=self.project_id,
                project_key=self.project_key,
                repo_id=self.repo_id,
                repo_key=self.repo_key,
                review_run_id=f"run-{name}-review",
                artifact_id=f"artifact-{name}-review",
                document_ref=(
                    f"repo:{self.repo_key}@{manifest['snapshot_digest']}"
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
                    "source_ref_set": manifest["ref_set"],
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
                f"repo:{self.repo_key}@{manifest['snapshot_digest']}"
                ":docs/audits/artifact-merged-review.md"
            ),
            "source_ref_set": manifest["ref_set"],
            "source_artifacts": receipts,
            "presentation_rows": (
                [{"presentation_key": "MR-01", "source_observations": rows}]
                if rows
                else []
            ),
            "expected_graph_heads": list(graph_heads(root)),
        }
        return root, merged, manifest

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

        from lineage.model import graph_heads, register_finalized_artifact
        from lineage.snapshot import file_digest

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
        manifest = create_snapshot(
            root, repo_id=self.repo_id, repo_key=self.repo_key, component=self.component
        )
        seed = ingest_review(
            root,
            snapshot_manifest=manifest,
            artifact_file=seed_document,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            review_run_id="run-root-review",
            artifact_id="artifact-root-review",
            document_ref=f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/root-review.md",
            findings=[],
            expected_graph_heads=["GENESIS"],
        )
        self.assertEqual("complete", seed["status"])
        refs = manifest["ref_set"]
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
                        f"repo:{self.repo_key}@{manifest['snapshot_digest']}:docs/verify-report.md"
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
        from lineage.snapshot import file_digest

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
        from lineage.snapshot import file_digest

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

    CONTRACT = Path(__file__).resolve().parents[1] / "references" / "lineage-v4.md"
    COUNT_WORDS = {
        1: "One",
        2: "Two",
        3: "Three",
        4: "Four",
        5: "Five",
        6: "Six",
        7: "Seven",
    }

    def slice_between(self, start: str, end: str) -> str:
        text = self.CONTRACT.read_text(encoding="utf-8")
        self.assertEqual(1, text.count(start), f"anchor is not unique: {start!r}")
        self.assertEqual(1, text.count(end), f"anchor is not unique: {end!r}")
        head = text.index(start)
        tail = text.index(end, head)
        self.assertGreater(tail, head)
        return text[head:tail]

    def test_the_chosen_route_is_stated_in_its_own_subsection(self) -> None:
        region = self.slice_between(
            "\n#### Reading the rows out of the registered document\n",
            "**Boundary — what a partial bootstrap never does.**",
        )
        self.assertLess(len(region), 4000, "slice grew past the subsection it pins")
        self.assertIn(
            "`ingest-findings --artifact-file <the registered document>` closes that. The\n"
            "request then carries `producer` and **no** `findings` key, and the command reads\n"
            "the rows itself through the one parser `lint`'s unadmitted-findings detector\n"
            "already uses",
            region,
        )

    def test_the_rejected_route_is_recorded_with_its_reason(self) -> None:
        region = self.slice_between(
            "\n#### Reading the rows out of the registered document\n",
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
            "For every flow, run:",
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
        self.assertNotIn("#### Reading the rows out of the registered document", region)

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
            "\n## Independent state axes\n",
        )
        for event_type, writer in PROVENANCE_EVENT_WRITERS.items():
            self.assertIn(
                f"`{event_type}`",
                region,
                f"{event_type} has a writer and no contract row",
            )
            self.assertIn(f"`{writer}`", region)

    def test_the_case_opening_set_is_named_rather_than_re_listed(self) -> None:
        """The stale sentence this card was told to fix, guarded by derivation.

        It spelled out three members while the code held four. The replacement
        names the symbol, so the pin is that no member is enumerated beside it.
        """

        region = self.slice_between(
            "`CASE_OPENING_ARTIFACT_TYPES` in\n`lineage/schema.py`",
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
            "\n## Immutable references\n",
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


class SnapshotProvenanceContractTests(unittest.TestCase):
    """IMPL-1 — `case_dd27ddd2237154c4ffb3957f`.

    A `ref_set` on the graph is the digest of a tree and nothing else: which
    paths, which exclusion set and which component it covered live only in the
    manifest. The v5 review's manifest was never written, four reconstructions
    of its head matched none, and "what did that digest describe" became
    permanently unanswerable. These pins are scoped to the sections that state
    the rule, because both sections are cited by name elsewhere in the same
    file and an unscoped assertion would be satisfied by the citation.
    """

    def setUp(self) -> None:
        self.raw = read_repository_file(CONTRACT_PATH)
        self.bootstrap = section(
            self.raw,
            "### Bootstrap, snapshots, and finalized bytes",
            "### Incompatible pre-hardening V4 ledgers",
        )
        self.finalization = section(
            self.raw,
            "### Artifact finalization order",
            "## CAS, worktrees, and manual changes",
        )

    def assert_states(self, text: str, fragment: str, explanation: str) -> None:
        self.assertTrue(
            fragment in text, f"{CONTRACT_PATH}: {explanation}\nmissing: {fragment}"
        )

    def test_the_persistence_rule_is_its_own_named_subsection(self) -> None:
        # Raw, not normalized: a heading only exists on its own line, and the
        # scoping helper above depends on that spelling.
        self.assertIn("\n#### The manifest is persisted, not scratch\n", self.raw)
        self.assertEqual(
            1, self.raw.count("\n#### The manifest is persisted, not scratch\n")
        )

    def test_the_rule_names_the_path(self) -> None:
        self.assert_states(
            self.bootstrap,
            "**Write it to `.review-lineage/pending/<run_id>.snapshot.json` and leave it there.**",
            "the manifest path is no longer named where snapshots are described",
        )

    def test_the_rule_says_why_a_head_without_a_manifest_is_not_evidence(self) -> None:
        self.assert_states(
            self.bootstrap,
            "A head whose manifest was never written therefore cannot be re-derived by anyone, "
            "including the run that recorded it",
            "the reason for persisting the manifest is gone",
        )

    def test_writing_the_manifest_there_is_argued_not_assumed(self) -> None:
        self.assert_states(
            self.bootstrap,
            "`.review-lineage` is a `DEFAULT_EXCLUSIONS` member, so writing the manifest inside "
            "it cannot move the head the manifest describes",
            "nothing says why writing the manifest into the ledger is safe",
        )

    def test_the_bound_flows_are_derived_rather_than_left_to_interpretation(
        self,
    ) -> None:
        self.assert_states(
            self.bootstrap,
            "**Which flows this binds, derived rather than listed:** every command that takes a "
            "manifest already reads one off disk.",
            "the rule no longer says which flows it binds",
        )
        for command in (
            "`ingest-review`",
            "`ingest-proposal`",
            "`legacy-bootstrap-preflight`",
            "`bootstrap-legacy-ledger`",
            "`legacy-detached-verify-preflight`",
        ):
            with self.subTest(command=command):
                self.assert_states(
                    self.bootstrap,
                    command,
                    "a manifest-consuming command left the bound list",
                )

    def test_a_manifest_for_an_unrecorded_head_is_named_as_clutter(self) -> None:
        self.assert_states(
            self.bootstrap,
            "**A manifest for a head no event ever recorded is clutter, not evidence.**",
            "the rule no longer says when a manifest is removed",
        )

    def test_the_rule_refuses_to_imply_the_back_catalogue_is_recoverable(self) -> None:
        self.assert_states(
            self.bootstrap,
            "**The rule is forward-looking only.** A run whose manifest was never written cannot "
            "acquire one.",
            "the rule reads as if old heads could still get a manifest",
        )
        self.assert_states(
            self.bootstrap,
            "a manifest that was not the input to that digest is a fabricated provenance record",
            "reconstructing a manifest for an old head is no longer forbidden",
        )

    def test_the_finalization_order_states_the_manifest_requirement_itself(
        self,
    ) -> None:
        # Scoped to `### Artifact finalization order` on purpose: the card
        # requires the requirement to be *in* that order, and the section above
        # already states it, so a whole-file assertion would pass with this
        # section untouched.
        self.assert_states(
            self.finalization,
            "**Before the first step, and outliving every one of them: the snapshot manifest is "
            "on disk at `.review-lineage/pending/<run_id>.snapshot.json`.**",
            "the finalization order no longer requires the manifest",
        )
        self.assert_states(
            self.finalization,
            "the chain ending is not a reason to delete it",
            "the finalization order no longer says the manifest outlives it",
        )

    def test_a_manifest_written_at_the_stated_path_cannot_move_the_head(self) -> None:
        # The edge case the card names: `.review-lineage/pending/` is inside a
        # default exclusion, so persisting the manifest there is free. Asserted
        # against the real walker, not against the exclusion list, because the
        # matching rule for a path entry is what actually decides this.
        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-manifest-path-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        (root / "app.py").write_text("print('source')\n", encoding="utf-8")

        before = create_snapshot(
            root, repo_id="repo-web", repo_key="github.com/acme/web", component="web"
        )

        pending = root / ".review-lineage" / "pending"
        pending.mkdir(parents=True)
        (pending / "run_v5_review_20260728.snapshot.json").write_text(
            json.dumps(before), encoding="utf-8"
        )

        after = create_snapshot(
            root, repo_id="repo-web", repo_key="github.com/acme/web", component="web"
        )
        self.assertEqual(before["snapshot_digest"], after["snapshot_digest"])

    def test_cli_snapshot_leaves_a_verifiable_manifest_at_the_stated_path(self) -> None:
        # The card's integration scenario, run against a throwaway root rather
        # than this repository's ledger: a snapshot taken through the CLI
        # leaves a manifest at the stated path, and that manifest still
        # verifies after it exists.
        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-manifest-cli-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        (root / "app.py").write_text("print('source')\n", encoding="utf-8")
        manifest_path = (
            root / ".review-lineage" / "pending" / "run_example_20260728.snapshot.json"
        )
        manifest_path.parent.mkdir(parents=True)

        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            exit_code = cli_main(
                [
                    "snapshot",
                    "--root",
                    str(root),
                    "--repo-id",
                    "repo-web",
                    "--repo-key",
                    "github.com/acme/web",
                    "--component",
                    "web",
                    "--output",
                    str(manifest_path),
                ]
            )
        self.assertEqual(0, exit_code)
        self.assertTrue(manifest_path.is_file())

        verify_output = io.StringIO()
        with contextlib.redirect_stdout(verify_output):
            verify_exit_code = cli_main(
                [
                    "verify-snapshot",
                    "--root",
                    str(root),
                    "--manifest",
                    str(manifest_path),
                ]
            )
        self.assertEqual(0, verify_exit_code)
        self.assertIn('"status": "complete"', verify_output.getvalue())


class RecordedSnapshotExclusionsTests(unittest.TestCase):
    """IMPL-2 — `case_c468e83cbcdf5e4271c73a7d`.

    Nothing stated which exclusion set a run's snapshot uses, so each skill
    chose one. Measured on this repository at the base commit: the same tree at
    the same instant digests to `sha256:0df4e773…` under the defaults (242
    entries) and `sha256:13b011ec…` with the two `docs/` directories excluded
    (158 entries), and nothing on the graph says which lens produced a recorded
    head. The set is now a recorded property of the repository, read by
    `create_snapshot` itself.
    """

    def root(self) -> Path:
        temporary = tempfile.TemporaryDirectory(
            prefix="lineage-v4-recorded-exclusions-"
        )
        self.addCleanup(temporary.cleanup)
        return Path(temporary.name)

    def record(self, root: Path, entries: list[dict[str, str]]) -> None:
        path = root / RECORDED_EXCLUSIONS_PATH
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps({"schema": RECORDED_EXCLUSIONS_SCHEMA, "exclusions": entries}),
            encoding="utf-8",
        )

    def write_raw(self, root: Path, raw: str) -> None:
        path = root / RECORDED_EXCLUSIONS_PATH
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(raw, encoding="utf-8")

    def snapshot(self, root: Path, **kwargs: Any) -> dict[str, Any]:
        return create_snapshot(
            root,
            repo_id="repo-web",
            repo_key="github.com/acme/web",
            component="web",
            **kwargs,
        )

    def test_a_project_that_recorded_nothing_gets_exactly_the_defaults(self) -> None:
        root = self.root()
        self.assertEqual((), recorded_exclusions(root))
        self.assertEqual(sorted(DEFAULT_EXCLUSIONS), canonical_exclusions(root))

    def test_a_project_with_a_recorded_set_derives_it_without_being_asked(self) -> None:
        root = self.root()
        (root / "app.py").write_text("print('source')\n", encoding="utf-8")
        generated = root / "docs" / "audits"
        generated.mkdir(parents=True)
        (generated / "report.md").write_text("# report\n", encoding="utf-8")
        self.record(
            root, [{"path": "docs/audits", "reason": "generated review output"}]
        )

        # No `exclusions` argument at all — the everyday CLI shape with no
        # `--exclude`. The derivation has to happen without the caller naming it.
        manifest = self.snapshot(root)

        self.assertEqual({"app.py"}, {entry["path"] for entry in manifest["entries"]})
        self.assertIn("docs/audits", manifest["exclusions"])
        self.assertLessEqual(set(DEFAULT_EXCLUSIONS), set(manifest["exclusions"]))

    def test_a_recorded_set_that_omits_every_default_still_yields_every_default(
        self,
    ) -> None:
        root = self.root()
        self.record(root, [{"path": "some/unrelated/path", "reason": "not a default"}])
        self.assertLessEqual(set(DEFAULT_EXCLUSIONS), set(canonical_exclusions(root)))

    def test_the_recorded_set_is_additive_to_what_the_call_adds(self) -> None:
        root = self.root()
        self.record(
            root, [{"path": "docs/audits", "reason": "generated review output"}]
        )

        manifest = self.snapshot(root, exclusions=["docs/impl-guides"])

        for expected in ("docs/audits", "docs/impl-guides", *DEFAULT_EXCLUSIONS):
            with self.subTest(exclusion=expected):
                self.assertIn(expected, manifest["exclusions"])

    def test_two_snapshots_of_one_tree_under_one_recorded_set_agree(self) -> None:
        root = self.root()
        (root / "app.py").write_text("print('source')\n", encoding="utf-8")
        self.record(
            root, [{"path": "docs/audits", "reason": "generated review output"}]
        )

        first = self.snapshot(root)
        second = self.snapshot(root)

        self.assertEqual(first["snapshot_digest"], second["snapshot_digest"])
        self.assertEqual(first["ref_set"], second["ref_set"])

    def test_recording_a_set_does_not_invalidate_a_manifest_taken_before_it(
        self,
    ) -> None:
        # The DoD's historical-reproducibility criterion, as behaviour rather
        # than as a sentence. A manifest recorded before the convention existed
        # covers `docs/audits/report.md`; recording an exclusion for that
        # directory afterwards must leave the old manifest verifiable, because
        # verification rebuilds with the set the manifest itself carries.
        root = self.root()
        (root / "app.py").write_text("print('source')\n", encoding="utf-8")
        generated = root / "docs" / "audits"
        generated.mkdir(parents=True)
        (generated / "report.md").write_text("# report\n", encoding="utf-8")

        historical = self.snapshot(root)
        self.assertIn(
            "docs/audits/report.md", {entry["path"] for entry in historical["entries"]}
        )

        self.record(
            root, [{"path": "docs/audits", "reason": "generated review output"}]
        )

        self.assertEqual("complete", verify_snapshot(root, historical)["status"])

    def test_a_manifest_taken_under_the_recorded_set_verifies_against_itself(
        self,
    ) -> None:
        root = self.root()
        (root / "app.py").write_text("print('source')\n", encoding="utf-8")
        generated = root / "docs" / "audits"
        generated.mkdir(parents=True)
        (generated / "report.md").write_text("# report\n", encoding="utf-8")
        self.record(
            root, [{"path": "docs/audits", "reason": "generated review output"}]
        )

        manifest = self.snapshot(root)

        self.assertEqual("complete", verify_snapshot(root, manifest)["status"])

    def test_the_recorded_file_is_no_route_to_admit_the_ledger(self) -> None:
        # The edge case the card names: `.review-lineage` has no include side,
        # and a recorded convention must not become one.
        root = self.root()
        self.record(
            root, [{"path": ".review-lineage", "reason": "trying to admit the ledger"}]
        )
        ledger = root / ".review-lineage" / "v4" / "events"
        ledger.mkdir(parents=True)
        (ledger / "event.json").write_text("{}\n", encoding="utf-8")
        (root / "app.py").write_text("print('source')\n", encoding="utf-8")

        manifest = self.snapshot(root)

        self.assertEqual({"app.py"}, {entry["path"] for entry in manifest["entries"]})
        self.assertIn(".review-lineage", manifest["exclusions"])

    def test_an_entry_without_a_reason_is_refused(self) -> None:
        # The reason is what makes the exclusion answerable where a reader
        # meets it, so an entry that omits it fails closed rather than
        # silently excluding a path nobody can account for.
        root = self.root()
        self.record(root, [{"path": "docs/audits"}])
        with self.assertRaises(SnapshotError) as refusal:
            recorded_exclusions(root)
        self.assertEqual("RECORDED_EXCLUSION_WITHOUT_REASON", str(refusal.exception))

        self.record(root, [{"path": "docs/audits", "reason": "   "}])
        with self.assertRaises(SnapshotError):
            recorded_exclusions(root)

    def test_a_malformed_recorded_file_fails_closed(self) -> None:
        root = self.root()
        cases: list[tuple[str, str]] = [
            ("not json at all", "INVALID_RECORDED_EXCLUSIONS"),
            (
                '{"schema": "something/else", "exclusions": []}',
                "INVALID_RECORDED_EXCLUSIONS",
            ),
            (
                json.dumps({"schema": RECORDED_EXCLUSIONS_SCHEMA}),
                "INVALID_RECORDED_EXCLUSIONS",
            ),
            (
                json.dumps([{"path": "docs/audits", "reason": "r"}]),
                "INVALID_RECORDED_EXCLUSIONS",
            ),
            (
                json.dumps(
                    {
                        "schema": RECORDED_EXCLUSIONS_SCHEMA,
                        "exclusions": ["docs/audits"],
                    }
                ),
                "INVALID_RECORDED_EXCLUSION",
            ),
            (
                json.dumps(
                    {
                        "schema": RECORDED_EXCLUSIONS_SCHEMA,
                        "exclusions": [{"reason": "r"}],
                    }
                ),
                "INVALID_RECORDED_EXCLUSION",
            ),
        ]
        for raw, expected in cases:
            with self.subTest(raw=raw):
                self.write_raw(root, raw)
                with self.assertRaises(SnapshotError) as refusal:
                    recorded_exclusions(root)
                self.assertEqual(expected, str(refusal.exception))

    def test_an_unreadable_recorded_file_is_distinguished_from_an_absent_one(
        self,
    ) -> None:
        # Absence is the normal case and returns the empty set; anything else
        # that stops the file being read is a refusal, because silently
        # treating an unreadable convention as "no convention" would produce a
        # head under a narrower set than the project recorded.
        root = self.root()
        (root / RECORDED_EXCLUSIONS_PATH).mkdir(parents=True)
        with self.assertRaises(SnapshotError) as refusal:
            recorded_exclusions(root)
        self.assertEqual("RECORDED_EXCLUSIONS_UNREADABLE", str(refusal.exception))

    def test_a_recorded_path_still_goes_through_the_same_validation(self) -> None:
        # A recorded entry is not a privileged one: an absolute path or a `..`
        # segment is rejected exactly as a caller-supplied one is.
        root = self.root()
        for value in ("/etc/passwd", "../secrets"):
            with self.subTest(path=value):
                self.record(
                    root, [{"path": value, "reason": "should not be reachable"}]
                )
                with self.assertRaises(SnapshotError):
                    canonical_exclusions(root)

    def test_cli_snapshot_picks_up_the_recorded_set_with_no_exclude_flag(self) -> None:
        root = self.root()
        (root / "app.py").write_text("print('source')\n", encoding="utf-8")
        generated = root / "docs" / "impl-guides"
        generated.mkdir(parents=True)
        (generated / "guide.md").write_text("# guide\n", encoding="utf-8")
        self.record(
            root, [{"path": "docs/impl-guides", "reason": "generated planning output"}]
        )
        manifest_path = (
            root / ".review-lineage" / "pending" / "run_example.snapshot.json"
        )
        manifest_path.parent.mkdir(parents=True, exist_ok=True)

        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            exit_code = cli_main(
                [
                    "snapshot",
                    "--root",
                    str(root),
                    "--repo-id",
                    "repo-web",
                    "--repo-key",
                    "github.com/acme/web",
                    "--component",
                    "web",
                    "--output",
                    str(manifest_path),
                ]
            )
        self.assertEqual(0, exit_code)
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertIn("docs/impl-guides", manifest["exclusions"])
        self.assertEqual({"app.py"}, {entry["path"] for entry in manifest["entries"]})

    def test_a_no_exclude_snapshot_equals_the_set_the_detached_flow_compares_against(
        self,
    ) -> None:
        # `legacy_detached_verify_preflight` accepts a manifest only when its
        # exclusions equal the canonical set exactly. Before the recorded
        # convention existed that was `sorted(DEFAULT_EXCLUSIONS)`, so a project
        # that recorded anything would have had no reachable way to produce an
        # acceptable snapshot — the flow demands the plain `snapshot` command,
        # which now derives the recorded set on its own. The two must agree.
        root = self.root()
        (root / "app.py").write_text("print('source')\n", encoding="utf-8")
        self.record(
            root, [{"path": "docs/audits", "reason": "generated review output"}]
        )

        manifest = self.snapshot(root)

        self.assertEqual(canonical_exclusions(root), manifest["exclusions"])

    def test_no_module_still_treats_the_bare_defaults_as_the_canonical_set(
        self,
    ) -> None:
        # An absence test across every file that could hold the pattern, not a
        # presence test in the one file that was changed. `DEFAULT_EXCLUSIONS`
        # is what *every* project excludes; "canonical" now means the recorded
        # union, and a second comparison against the bare tuple would be a
        # silently different rule.
        offenders = [
            path.name
            for path in sorted((REPOSITORY_ROOT / "lineage").glob("*.py"))
            if "sorted(DEFAULT_EXCLUSIONS)" in path.read_text(encoding="utf-8")
        ]
        self.assertEqual([], offenders)

    def test_the_contract_states_the_derivation_and_its_fallback(self) -> None:
        raw = read_repository_file(CONTRACT_PATH)
        self.assertIn(
            "\n#### The exclusion set is recorded once per repository, not chosen per run\n",
            raw,
        )
        bootstrap = section(
            raw,
            "### Bootstrap, snapshots, and finalized bytes",
            "### Incompatible pre-hardening V4 ledgers",
        )
        for fragment in (
            "effective exclusions = DEFAULT_EXCLUSIONS ∪ what the repository recorded ∪ what this "
            "call adds",
            "**A repository that has recorded nothing gets `DEFAULT_EXCLUSIONS` and nothing else.**",
            "The recorded set is repository-wide and is not per component",
            "**Recording a set cannot change a ref set already on the graph.**",
            "A new default applies only to fresh snapshots; `verify_snapshot` rebuilds an existing "
            "manifest from the complete exclusion list stored in that manifest",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, bootstrap)


class SnapshotReuseContractTests(unittest.TestCase):
    """IMPL-2 — `case_41d1ccc81defd136e0d7c59d`.

    Reuse is an optimisation layered on a fresh snapshot, not a second
    authority path.  The tests keep the cache policy, immutable identity,
    purpose, and historical verification separate so a future caller cannot
    accidentally turn a green cache lookup into a code-head assertion.
    """

    def root(self) -> Path:
        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-snapshot-reuse-")
        self.addCleanup(temporary.cleanup)
        return Path(temporary.name)

    def record(self, root: Path, entries: list[dict[str, str]]) -> None:
        path = root / RECORDED_EXCLUSIONS_PATH
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps({"schema": RECORDED_EXCLUSIONS_SCHEMA, "exclusions": entries}),
            encoding="utf-8",
        )

    def snapshot(self, root: Path) -> dict[str, Any]:
        return create_snapshot(
            root,
            repo_id="repo-web",
            repo_key="github.com/acme/web",
            component="web",
        )

    def reuse(
        self,
        root: Path,
        manifest: dict[str, Any] | None,
        record: dict[str, Any] | None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        return create_or_reuse_snapshot(
            root,
            repo_id="repo-web",
            repo_key="github.com/acme/web",
            component="web",
            purpose="routine-quality-gate",
            cached_manifest=manifest,
            cached_reuse_record=record,
            **kwargs,
        )

    def test_repository_policy_excludes_runtime_caches_but_not_similar_source_names(
        self,
    ) -> None:
        root = self.root()
        (root / "app.py").write_text("print('source')\n", encoding="utf-8")
        for relative in (
            ".mypy_cache/state.json",
            "pkg/.ruff_cache/state.json",
            "src/.mypy_cache_notes.py",
            "src/ruff_cache_report.py",
            "fixtures/cache-like/input.txt",
        ):
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("source\n", encoding="utf-8")
        self.record(
            root,
            [
                {"path": ".mypy_cache", "reason": "generated type cache"},
                {"path": ".ruff_cache", "reason": "generated lint cache"},
            ],
        )

        manifest = self.snapshot(root)
        paths = {entry["path"] for entry in manifest["entries"]}

        self.assertNotIn(".mypy_cache/state.json", paths)
        self.assertNotIn("pkg/.ruff_cache/state.json", paths)
        self.assertTrue(
            {
                "app.py",
                "src/.mypy_cache_notes.py",
                "src/ruff_cache_report.py",
                "fixtures/cache-like/input.txt",
            }.issubset(paths)
        )
        self.assertTrue({".mypy_cache", ".ruff_cache"}.issubset(manifest["exclusions"]))

    def test_exact_tree_policy_and_purpose_reuse_the_manifest(self) -> None:
        root = self.root()
        (root / "app.py").write_text("print('source')\n", encoding="utf-8")
        manifest = self.snapshot(root)
        record = snapshot_reuse_record(manifest, purpose="routine-quality-gate")

        result = self.reuse(root, manifest, record)

        self.assertEqual("complete", result["status"])
        self.assertTrue(result["reused"])
        self.assertEqual(["SNAPSHOT_REUSED"], result["reasons"])
        self.assertEqual(manifest, result["manifest"])
        self.assertEqual(record, result["reuse_record"])

    def test_in_scope_mutation_refuses_reuse_and_returns_a_new_identity(self) -> None:
        root = self.root()
        source = root / "app.py"
        source.write_text("print('before')\n", encoding="utf-8")
        manifest = self.snapshot(root)
        record = snapshot_reuse_record(manifest, purpose="routine-quality-gate")
        source.write_text("print('after')\n", encoding="utf-8")

        result = self.reuse(root, manifest, record)

        self.assertFalse(result["reused"])
        self.assertEqual(["SNAPSHOT_REUSE_IDENTITY_MISMATCH"], result["reasons"])
        self.assertNotEqual(
            manifest["snapshot_digest"], result["manifest"]["snapshot_digest"]
        )

    def test_policy_change_refuses_reuse_without_rewriting_historical_manifest(
        self,
    ) -> None:
        root = self.root()
        (root / "app.py").write_text("print('source')\n", encoding="utf-8")
        cache = root / ".mypy_cache" / "state.json"
        cache.parent.mkdir(parents=True)
        cache.write_text("generated\n", encoding="utf-8")
        historical = self.snapshot(root)
        record = snapshot_reuse_record(historical, purpose="routine-quality-gate")
        self.assertIn(
            ".mypy_cache/state.json", {entry["path"] for entry in historical["entries"]}
        )

        self.record(
            root,
            [{"path": ".mypy_cache", "reason": "generated type cache"}],
        )
        result = self.reuse(root, historical, record)

        self.assertEqual("complete", verify_snapshot(root, historical)["status"])
        self.assertFalse(result["reused"])
        self.assertEqual(["SNAPSHOT_REUSE_IDENTITY_MISMATCH"], result["reasons"])
        self.assertNotIn(
            ".mypy_cache/state.json",
            {entry["path"] for entry in result["manifest"]["entries"]},
        )

    def test_authority_boundary_never_substitutes_a_saved_manifest(self) -> None:
        root = self.root()
        (root / "app.py").write_text("print('source')\n", encoding="utf-8")
        manifest = self.snapshot(root)
        record = snapshot_reuse_record(manifest, purpose="routine-quality-gate")

        result = self.reuse(
            root,
            manifest,
            record,
            authority_requires_fresh_snapshot=True,
        )

        self.assertFalse(result["reused"])
        self.assertEqual(["SNAPSHOT_REUSE_AUTHORITY_BOUNDARY"], result["reasons"])
        self.assertEqual(manifest, result["manifest"])

    def test_a_record_bound_to_another_purpose_is_not_reused(self) -> None:
        root = self.root()
        (root / "app.py").write_text("print('source')\n", encoding="utf-8")
        manifest = self.snapshot(root)
        wrong_purpose_record = snapshot_reuse_record(manifest, purpose="review-ingress")

        result = self.reuse(root, manifest, wrong_purpose_record)

        self.assertFalse(result["reused"])
        self.assertEqual(["SNAPSHOT_REUSE_RECORD_MISMATCH"], result["reasons"])

    def test_this_repository_records_both_python_cache_reasons(self) -> None:
        entries = {
            entry["path"]: entry["reason"]
            for entry in json.loads(read_repository_file(RECORDED_EXCLUSIONS_PATH))[
                "exclusions"
            ]
        }
        for cache in (".mypy_cache", ".ruff_cache"):
            with self.subTest(cache=cache):
                self.assertTrue(entries[cache].strip())
                self.assertIn(cache, recorded_exclusions(REPOSITORY_ROOT))


class SnapshotMetadataDefaultExclusionsTests(unittest.TestCase):
    """IMPL-1 — `case_6ba97a5237a4461f5dedccc5`."""

    def root(self) -> Path:
        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-os-metadata-")
        self.addCleanup(temporary.cleanup)
        return Path(temporary.name)

    def snapshot(self, root: Path) -> dict[str, Any]:
        return create_snapshot(
            root,
            repo_id="repo-web",
            repo_key="github.com/acme/web",
            component="web",
        )

    def test_root_and_nested_finder_metadata_do_not_move_a_fresh_snapshot(self) -> None:
        root = self.root()
        source = root / "app.py"
        source.write_text("print('source')\n", encoding="utf-8")
        baseline = self.snapshot(root)

        self.assertIn(".DS_Store", baseline["exclusions"])
        for relative in (".DS_Store", "docs/.DS_Store"):
            metadata = root / relative
            metadata.parent.mkdir(parents=True, exist_ok=True)
            metadata.write_bytes(b"Finder metadata\x00")

            with self.subTest(metadata=relative):
                observed = self.snapshot(root)
                self.assertEqual(
                    baseline["snapshot_digest"], observed["snapshot_digest"]
                )
                self.assertEqual(baseline["ref_set"], observed["ref_set"])
                self.assertEqual(baseline["exclusions"], observed["exclusions"])
                self.assertNotIn(
                    relative, {entry["path"] for entry in observed["entries"]}
                )

        source.write_text("print('changed source')\n", encoding="utf-8")
        self.assertNotEqual(
            baseline["snapshot_digest"], self.snapshot(root)["snapshot_digest"]
        )

    def test_gitignored_non_metadata_stays_in_scope_until_explicitly_recorded(
        self,
    ) -> None:
        root = self.root()
        (root / ".gitignore").write_text("editor-state.txt\n", encoding="utf-8")
        (root / "editor-state.txt").write_text(
            "local but reviewable\n", encoding="utf-8"
        )

        unrecorded = self.snapshot(root)
        self.assertIn(
            "editor-state.txt", {entry["path"] for entry in unrecorded["entries"]}
        )

        recorded_path = root / RECORDED_EXCLUSIONS_PATH
        recorded_path.parent.mkdir(parents=True, exist_ok=True)
        recorded_path.write_text(
            json.dumps(
                {
                    "schema": RECORDED_EXCLUSIONS_SCHEMA,
                    "exclusions": [
                        {
                            "path": "editor-state.txt",
                            "reason": "deliberately excluded fixture state",
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )

        recorded = self.snapshot(root)
        self.assertNotIn(
            "editor-state.txt", {entry["path"] for entry in recorded["entries"]}
        )

    def test_historical_manifest_replays_its_recorded_default_policy(self) -> None:
        root = self.root()
        (root / "app.py").write_text("print('source')\n", encoding="utf-8")
        historical_defaults = tuple(
            exclusion for exclusion in DEFAULT_EXCLUSIONS if exclusion != ".DS_Store"
        )

        with patch.object(snapshot_module, "DEFAULT_EXCLUSIONS", historical_defaults):
            historical = self.snapshot(root)

        self.assertNotIn(".DS_Store", historical["exclusions"])
        self.assertEqual("complete", verify_snapshot(root, historical)["status"])


class MachineLocalStateStaysOutOfTheHeadTests(unittest.TestCase):
    """IMPL-3 — `case_3efc617e93080ef61837317f`.

    `.claude/settings.local.json` is written by the agent harness whenever a
    permission changes, so with it in scope a permission granted mid-run moves
    the recorded code head. Measured on this repository at the base commit: it
    was one of 242 entries in a defaults-only snapshot of the working tree.
    """

    def root(self) -> Path:
        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-machine-local-")
        self.addCleanup(temporary.cleanup)
        return Path(temporary.name)

    def repository_recorded_set(self) -> list[dict[str, str]]:
        document = json.loads(read_repository_file(RECORDED_EXCLUSIONS_PATH))
        return list(document["exclusions"])

    def test_this_repository_records_the_harness_file_with_its_reason(self) -> None:
        entries = {
            entry["path"]: entry["reason"] for entry in self.repository_recorded_set()
        }
        self.assertIn(".claude/settings.local.json", entries)
        self.assertTrue(entries[".claude/settings.local.json"].strip())
        # Read back through the production reader, so a file this test accepts
        # is a file `create_snapshot` accepts.
        self.assertIn(
            ".claude/settings.local.json", recorded_exclusions(REPOSITORY_ROOT)
        )

    def test_the_fix_did_not_go_through_the_immutable_defaults(self) -> None:
        # `DEFAULT_EXCLUSIONS` is an input to every ref set already on this
        # ledger, so an entry added there makes historical refs unverifiable.
        # The recorded set exists precisely so this fix does not need it.
        self.assertNotIn(".claude/settings.local.json", DEFAULT_EXCLUSIONS)
        self.assertNotIn(".claude/settings.local.json", _normalise_exclusions(None))

    def test_a_tree_differing_only_in_the_harness_file_yields_one_digest(self) -> None:
        root = self.root()
        (root / "app.py").write_text("print('source')\n", encoding="utf-8")
        claude = root / ".claude"
        claude.mkdir()
        (claude / "settings.json").write_text('{"permissions": {}}\n', encoding="utf-8")
        path = root / RECORDED_EXCLUSIONS_PATH
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(
                {
                    "schema": RECORDED_EXCLUSIONS_SCHEMA,
                    "exclusions": [
                        {
                            "path": ".claude/settings.local.json",
                            "reason": "machine-local",
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )

        before = create_snapshot(
            root, repo_id="repo-web", repo_key="github.com/acme/web", component="web"
        )
        (claude / "settings.local.json").write_text(
            '{"permissions": {"allow": ["Bash(ls:*)"]}}\n', encoding="utf-8"
        )
        after = create_snapshot(
            root, repo_id="repo-web", repo_key="github.com/acme/web", component="web"
        )

        self.assertEqual(before["snapshot_digest"], after["snapshot_digest"])
        self.assertEqual(before["ref_set"], after["ref_set"])

    def test_the_committed_settings_file_still_participates_in_the_digest(self) -> None:
        # The edge case the card names: `.claude/settings.json` is project
        # state and is reviewable. Excluding the machine-local sibling must not
        # take it with it.
        root = self.root()
        claude = root / ".claude"
        claude.mkdir()
        (claude / "settings.json").write_text('{"permissions": {}}\n', encoding="utf-8")
        path = root / RECORDED_EXCLUSIONS_PATH
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(
                {
                    "schema": RECORDED_EXCLUSIONS_SCHEMA,
                    "exclusions": [
                        {
                            "path": ".claude/settings.local.json",
                            "reason": "machine-local",
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )

        before = create_snapshot(
            root, repo_id="repo-web", repo_key="github.com/acme/web", component="web"
        )
        self.assertIn(
            ".claude/settings.json", {entry["path"] for entry in before["entries"]}
        )
        (claude / "settings.json").write_text(
            '{"permissions": {"deny": []}}\n', encoding="utf-8"
        )
        after = create_snapshot(
            root, repo_id="repo-web", repo_key="github.com/acme/web", component="web"
        )

        self.assertNotEqual(before["snapshot_digest"], after["snapshot_digest"])

    def test_the_contract_states_the_reason_where_the_reader_meets_it(self) -> None:
        bootstrap = section(
            read_repository_file(CONTRACT_PATH),
            "### Bootstrap, snapshots, and finalized bytes",
            "### Incompatible pre-hardening V4 ledgers",
        )
        self.assertIn(
            "the agent harness rewrites it whenever a permission changes — so without the "
            "exclusion, granting a permission mid-run moves the recorded code head",
            bootstrap,
        )
        self.assertIn(
            "`.claude/settings.json` is committed project state, is reviewable, and stays in scope",
            bootstrap,
        )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
