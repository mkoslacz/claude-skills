"""Invariant, resolver, concurrency, and negative-path tests for V4."""

from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from typing import Any

from lineage import GraphError, SnapshotError, StaleGraphHead, create_snapshot
from lineage.cli import main as cli_main
from lineage.linter import lint
from lineage.model import append_event
from lineage.resolver import resolve
from lineage.snapshot import DEFAULT_EXCLUSIONS, _normalise_exclusions

from tests.lineage_test_support import LedgerHarness, digest, fixture, git_ref, ref_set


class LineageV4ValidationTests(unittest.TestCase):
    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    def test_parallel_worktree_heads_are_ambiguous_until_explicit_reconciliation(self) -> None:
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

    def test_resolver_returns_complete_stale_unavailable_and_rejects_latest(self) -> None:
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
        self.assertTrue(latest["reasons"][0].startswith(vector["expected"]["error_prefix"]))

    def test_case_relation_cycle_is_detected_from_unchecked_merged_history(self) -> None:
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

    def test_only_verification_can_close_a_case_and_it_needs_an_implemented_attempt(self) -> None:
        h = self.harness()
        case_id = "case-verify-authority"
        h.open_case(case_id)
        with self.assertRaisesRegex(GraphError, "VERIFICATION_EVENT_REQUIRES_IMPL_VERIFY_WRITER"):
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
        self.assertIn("ATTEMPT_NOT_IMPLEMENTED:attempt-verify-authority", verify_gate["reasons"])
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

    def test_dedicated_impl_verify_writer_stamps_the_only_supported_closure_event(self) -> None:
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
                cli_main(["append", "--root", str(h.root), "--event", str(event_file), "--expect", frontier]),
            )
        self.assertIn("VERIFICATION_EVENT_REQUIRES_IMPL_VERIFY_WRITER", generic_output.getvalue())

        writer_output = io.StringIO()
        with contextlib.redirect_stdout(writer_output):
            self.assertEqual(
                0,
                cli_main(
                    ["impl-verify-record", "--root", str(h.root), "--event", str(event_file), "--expect", frontier]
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
        (h.root / ".pytest_cache" / "CACHEDIR.TAG").write_text("Signature\n", encoding="utf-8")
        worktree = h.root / ".claude" / "worktrees" / "agent-a"
        worktree.mkdir(parents=True)
        (worktree / "app.py").write_text("print('a whole second copy')\n", encoding="utf-8")

        manifest = create_snapshot(
            h.root,
            repo_id=h.primary_repo_id,
            repo_key="github.com/acme/web",
            component=h.primary_component,
        )

        paths = {entry["path"] for entry in manifest["entries"]}
        self.assertEqual({"app.py", "pkg/pkg.py", "tests/tests.py"}, paths)
        self.assertEqual(
            {".git", ".review-lineage", "__pycache__", ".pytest_cache", ".claude/worktrees"},
            set(manifest["exclusions"]),
        )

    def test_a_path_exclusion_stays_a_location_and_a_bare_name_is_a_kind(self) -> None:
        # The two entry shapes must not collapse into each other. `docs/audits`
        # names one directory and may not swallow an unrelated `audits/` deeper
        # in the tree; `__pycache__` names a kind of directory and must match
        # wherever the toolchain puts one.
        h = self.harness()
        for relative in ("src/audits/keep.py", "docs/audits/report.md", "src/__pycache__/gone.pyc"):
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

        self.assertEqual({"src/audits/keep.py"}, {entry["path"] for entry in manifest["entries"]})

    def test_caller_exclusions_union_with_immutable_defaults_instead_of_replacing_them(self) -> None:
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
                "docs/audits",
            },
            set(manifest["exclusions"]),
        )

    def test_cli_snapshot_survives_a_report_written_into_the_excluded_directory_after(self) -> None:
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
                ["verify-snapshot", "--root", str(h.root), "--manifest", str(manifest_path)]
            )
        self.assertEqual(0, verify_exit_code)
        self.assertIn('"status": "complete"', verify_output.getvalue())


class SnapshotExclusionNarrowingGuardTests(unittest.TestCase):
    """IMPL-4 — `case_8649476f85e85e6bd722eb35`.

    Read `_normalise_exclusions` (`lineage/snapshot.py`) before trusting any
    assertion below: it already unions caller-supplied exclusions with
    `DEFAULT_EXCLUSIONS` (`for raw in (*DEFAULT_EXCLUSIONS, *caller_values)`,
    then `sorted(set(normalised))`), so a caller cannot narrow them today.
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

    def test_a_list_containing_only_some_defaults_still_yields_every_default(self) -> None:
        # The caller names two of the five defaults and nothing else; the
        # other three must not be dropped just because the caller did not
        # repeat them.
        result = _normalise_exclusions([".git", "__pycache__"])
        self.assert_defaults_are_a_subset_of(result)

    def test_a_value_that_normalizes_to_a_defaults_path_prefix_does_not_replace_it(self) -> None:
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

    def test_a_differently_spelled_separator_does_not_shadow_the_real_default(self) -> None:
        # A backslash is not a POSIX path separator, so
        # ".claude\\worktrees" is one opaque component, not two segments —
        # it must not be treated as an alternate spelling of the real
        # ".claude/worktrees" default. The real default must still be
        # present, untouched, alongside the caller's odd (and harmless)
        # extra entry.
        result = _normalise_exclusions([".claude\\worktrees"])
        self.assert_defaults_are_a_subset_of(result)
        self.assertIn(".claude/worktrees", result)

    def test_caller_passing_default_exclusions_back_produces_no_duplicates(self) -> None:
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

    def test_review_lineage_has_no_admission_route_regardless_of_caller_input(self) -> None:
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

    def test_full_snapshot_still_excludes_ledger_and_bytecode_with_caller_exclusions_present(self) -> None:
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


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
