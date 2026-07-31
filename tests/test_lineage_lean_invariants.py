"""The three invariants that survive every cut of the lineage diet, forced.

The 2026-07-31 lean cutover (docs/impl-guides/lineage-diet-plan-20260731.md,
Step 2) removed snapshot manifests, attempt headers, integration receipts, the
resolver preflight layer and the legacy bootstrap.  The plan names exactly
three behaviours that must demonstrably survive, each with one forced negative
test:

1. **Single-writer closure** — only impl-verify's journaled batch writer can
   set a verified outcome.
2. **Unadmitted-row lint** — a finding written in a registered report but never
   admitted stays loudly visible.
3. **Stale-head detection** — planning against moved code is still refused,
   now bound to a plain git commit SHA on a clean tree.

This file also re-homes the planning-source containment guards that lived in
``tests/test_lineage_v4_planning_window.py`` before the resolver died with
that file: the containment direction and the write-path admission are schema
and projection facts, not resolver facts, so they outlive it.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from lineage.cli import main
from lineage.digests import file_digest
from lineage.git_head import GitHeadError, current_git_ref_set
from lineage.ingress import ingest_findings, ingest_review
from lineage.linter import lint
from lineage.model import (
    CASE_OPENING_ARTIFACT_TYPES,
    GUIDE_SOURCE_ARTIFACT_TYPES,
    GraphError,
    append_lifecycle_event,
    load_graph,
)

from .lineage_test_support import LedgerHarness


class SingleWriterClosureTests(unittest.TestCase):
    """Invariant 1: only impl-verify sets a verified outcome."""

    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    def closed_fixture(self, h: LedgerHarness) -> tuple[str, str, str]:
        """One implemented attempt over one case, ready for closure."""

        case_id = "case-closure"
        h.open_case(case_id)
        guide_id = h.guide("plan-closure", h.base_refs, case_ids=[case_id])
        h.start_attempt("attempt-closure", guide_id, [case_id], h.base_refs)
        h.progress_attempt("attempt-closure", h.base_refs)
        return case_id, guide_id, "attempt-closure"

    def test_generic_append_refuses_the_closure_event(self) -> None:
        # The forced negative: the generic lifecycle writer, handed a
        # perfectly-shaped verification_recorded event, refuses it by name.
        h = self.harness()
        case_id, guide_id, attempt_id = self.closed_fixture(h)
        event = h.raw_event(
            "evt-illicit-closure",
            "verification_recorded",
            {
                "verify_artifact_id": "artifact-illicit",
                "verification_run_id": "run-illicit",
                "guide_artifact_id": guide_id,
                "attempt_ids": [attempt_id],
                "verified_ref_set": h.base_refs,
                "outcome": "passed",
                "emitted_by": "impl-verify",
                "case_results": [{"case_id": case_id, "result": "resolved"}],
            },
            scope=h.scope(h.base_refs),
        )
        with self.assertRaises(GraphError) as refusal:
            append_lifecycle_event(h.root, event, h.heads)
        self.assertIn(
            "VERIFICATION_EVENT_REQUIRES_IMPL_VERIFY_WRITER", str(refusal.exception)
        )
        self.assertEqual("open", h.graph.cases[case_id]["outcome"])

    def test_the_batch_writer_refuses_a_foreign_emitter(self) -> None:
        h = self.harness()
        case_id, guide_id, attempt_id = self.closed_fixture(h)
        with self.assertRaises(GraphError) as refusal:
            h.verify(
                "illicit-verify",
                guide_artifact_id=guide_id,
                attempt_ids=[attempt_id],
                refs=h.base_refs,
                outcome="passed",
                case_results=[{"case_id": case_id, "result": "resolved"}],
                emitted_by="start-impl",
            )
        self.assertIn("VERIFICATION_WRITER_MISMATCH", str(refusal.exception))
        self.assertEqual("open", h.graph.cases[case_id]["outcome"])

    def test_a_smuggled_closure_event_fails_projection_at_load(self) -> None:
        # Even an event that bypasses every writer (modelling a foreign
        # worktree) cannot claim `resolved` without the impl-verify marker:
        # the projection itself refuses it on replay.
        h = self.harness()
        case_id, guide_id, attempt_id = self.closed_fixture(h)
        run_id, artifact_id = h.run_and_artifact(
            "smuggled-verify",
            run_type="verification",
            artifact_type="verification_report",
            refs=h.base_refs,
        )
        h.append(
            "evt-observation-smuggled",
            "observation_recorded",
            {
                "observation_id": "observation-smuggled",
                "artifact_id": artifact_id,
                "run_id": run_id,
                "case_id": case_id,
                "status": "not_observed",
                "ref_set": h.base_refs,
            },
            scope=h.scope(h.base_refs),
        )
        h.unchecked(
            "evt-smuggled-closure",
            "verification_recorded",
            {
                "verify_artifact_id": artifact_id,
                "verification_run_id": run_id,
                "guide_artifact_id": guide_id,
                "attempt_ids": [attempt_id],
                "verified_ref_set": h.base_refs,
                "outcome": "passed",
                "emitted_by": "start-impl",
                "case_results": [{"case_id": case_id, "result": "resolved"}],
            },
            parents=h.graph.heads,
            scope=h.scope(h.base_refs),
        )
        with self.assertRaises(GraphError) as refusal:
            load_graph(h.root)
        self.assertIn("VERIFIED_RESOLVED_REQUIRES_IMPL_VERIFY", str(refusal.exception))

    def test_the_one_legitimate_route_still_closes(self) -> None:
        # The positive control that keeps the negatives honest: the journaled
        # batch writer, emitting as impl-verify, is sufficient to close.
        h = self.harness()
        case_id, guide_id, attempt_id = self.closed_fixture(h)
        h.verify(
            "legitimate-verify",
            guide_artifact_id=guide_id,
            attempt_ids=[attempt_id],
            refs=h.base_refs,
            outcome="passed",
            case_results=[{"case_id": case_id, "result": "resolved"}],
        )
        self.assertEqual("verified_resolved", h.graph.cases[case_id]["outcome"])


FINDINGS_DOCUMENT = """# Review with two findings

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | bug | high | lineage/model.py | The first defect nobody admitted | Fix it |
| 2 | bug | low | lineage/cli.py | The second defect nobody admitted | Fix it too |
"""


class UnadmittedRowLintTests(unittest.TestCase):
    """Invariant 2: a written-but-unadmitted finding row stays loudly visible."""

    def test_unadmitted_rows_are_reported_until_admitted(self) -> None:
        h = LedgerHarness()
        self.addCleanup(h.close)
        document = h.root / "docs" / "review-inv2.md"
        document.parent.mkdir(parents=True, exist_ok=True)
        document.write_text(FINDINGS_DOCUMENT, encoding="utf-8")
        digest = file_digest(document)
        run_id = "run-inv2"
        artifact_id = "artifact-inv2"
        h.append(
            "evt-run-inv2",
            "run_recorded",
            {
                "run_id": run_id,
                "run_type": "review",
                "ref_set": h.base_refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
            scope=h.scope(h.base_refs),
        )
        h.append(
            "evt-artifact-inv2",
            "artifact_registered",
            {
                "artifact_id": artifact_id,
                "artifact_type": "review",
                "document_ref": (
                    f"repo:github.com/acme/web@{h.base_refs[0]['head']}:"
                    "docs/review-inv2.md"
                ),
                "content_digest": digest,
                "ref_set": h.base_refs,
                "run_id": run_id,
                "based_on": [],
            },
            scope=h.scope(h.base_refs),
        )

        # The forced negative: the report is registered, its rows admitted
        # nowhere, and lint names the artifact and both exact rows.
        result = lint(h.root)
        self.assertEqual("complete", result["status"])
        self.assertIn(f"ARTIFACT_FINDINGS_UNADMITTED:{artifact_id}", result["warnings"])
        self.assertEqual(
            [1, 2],
            [row["row_number"] for row in result["unadmitted_findings_rows"]],
        )
        self.assertEqual(1, result["unadmitted_findings"]["rows_unadmitted"])

        # Admission through the registered document clears it, which pins the
        # warning to the admission state rather than to the file's existence.
        admitted = ingest_findings(
            h.root,
            project_id=h.project["project_id"],
            project_key=h.project["project_key"],
            artifact_id=artifact_id,
            artifact_digest=digest,
            run_id=run_id,
            findings=[
                {
                    "producer_key": f"{artifact_id}:finding-{row}",
                    "fingerprint": f"sha256:{str(row) * 64}"[:71],
                    "title": f"finding {row}",
                }
                for row in (1, 2)
            ],
            expected_graph_heads=list(h.heads),
        )
        self.assertEqual("complete", admitted["status"])
        cleared = lint(h.root)
        self.assertEqual("complete", cleared["status"])
        self.assertEqual([], cleared["unadmitted_findings_rows"])
        self.assertNotIn(
            f"ARTIFACT_FINDINGS_UNADMITTED:{artifact_id}", cleared["warnings"]
        )


@unittest.skipUnless(shutil.which("git"), "stale-head detection binds to git")
class GitStaleHeadTests(unittest.TestCase):
    """Invariant 3: planning against moved code is refused, on commit SHA."""

    REPO_ID = "repo-web"
    REPO_KEY = "github.com/acme/web"

    def setUp(self) -> None:
        self._temporary = tempfile.TemporaryDirectory(prefix="lineage-git-test-")
        self.addCleanup(self._temporary.cleanup)
        self.root = Path(self._temporary.name)
        self.git("init", "-q")
        (self.root / "docs").mkdir()
        (self.root / "docs" / "report.md").write_text(
            "# Review\n\nNone.\n", encoding="utf-8"
        )
        self.commit("first commit")

    def git(self, *args: str) -> str:
        completed = subprocess.run(
            [
                "git",
                "-C",
                str(self.root),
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

    def commit(self, message: str) -> None:
        self.git("add", "-A")
        self.git("commit", "-qm", message)

    def ingest(self, ref_set, *, artifact_id: str, heads) -> dict:
        return ingest_review(
            self.root,
            source_ref_set=ref_set,
            artifact_file=self.root / "docs" / "report.md",
            project_id="project-git",
            project_key="acme/lean",
            repo_id=self.REPO_ID,
            repo_key=self.REPO_KEY,
            review_run_id=f"run-{artifact_id}",
            artifact_id=artifact_id,
            document_ref=(f"repo:{self.REPO_KEY}@{ref_set[0]['head']}:docs/report.md"),
            findings=[],
            expected_graph_heads=heads,
        )

    def test_the_ref_set_reads_the_actual_head_and_refuses_a_dirty_tree(
        self,
    ) -> None:
        refs = current_git_ref_set(self.root, repo_id=self.REPO_ID, component="web")
        self.assertEqual(f"git:{self.git('rev-parse', 'HEAD')}", refs[0]["head"])
        (self.root / "docs" / "report.md").write_text("dirty", encoding="utf-8")
        with self.assertRaises(GitHeadError) as refusal:
            current_git_ref_set(self.root, repo_id=self.REPO_ID, component="web")
        self.assertIn("GIT_TREE_DIRTY", str(refusal.exception))

    def test_a_stated_head_the_repo_moved_past_is_refused(self) -> None:
        stale_refs = current_git_ref_set(
            self.root, repo_id=self.REPO_ID, component="web"
        )
        # Move the head: one more commit. The old ref set now names a commit
        # that is no longer what is checked out.
        (self.root / "docs" / "second.md").write_text("more", encoding="utf-8")
        self.commit("second commit")

        # The forced negative: admission with the stale ref set is refused by
        # name, and nothing is written.
        refused = self.ingest(stale_refs, artifact_id="art-stale", heads="GENESIS")
        self.assertEqual("invalid", refused["status"])
        self.assertFalse(refused["appended"])
        self.assertTrue(
            any(
                reason.startswith("SOURCE_HEAD_STALE:head:")
                for reason in refused["reasons"]
            ),
            refused["reasons"],
        )

        # The positive control: the same admission at the actual head lands.
        current_refs = current_git_ref_set(
            self.root, repo_id=self.REPO_ID, component="web"
        )
        admitted = self.ingest(current_refs, artifact_id="art-live", heads="GENESIS")
        self.assertEqual("complete", admitted["status"], admitted)

    def test_a_dirty_tree_cannot_admit_at_all(self) -> None:
        refs = current_git_ref_set(self.root, repo_id=self.REPO_ID, component="web")
        (self.root / "docs" / "report.md").write_text("edited", encoding="utf-8")
        refused = self.ingest(refs, artifact_id="art-dirty", heads="GENESIS")
        self.assertEqual("invalid", refused["status"])
        self.assertTrue(
            any("GIT_TREE_DIRTY" in reason for reason in refused["reasons"]),
            refused["reasons"],
        )

    def test_the_cli_derives_and_refuses_from_the_same_git_facts(self) -> None:
        # The CLI route: the request names only the component; the host
        # supplies the commit. A dirty tree is a structured stale refusal.
        request = {
            "project_id": "project-git",
            "project_key": "acme/lean",
            "repo_id": self.REPO_ID,
            "repo_key": self.REPO_KEY,
            "component": "web",
            "review_run_id": "run-cli",
            "artifact_id": "art-cli",
            "document_ref": (
                "repo:github.com/acme/web@"
                f"git:{self.git('rev-parse', 'HEAD')}:docs/report.md"
            ),
            "findings": [],
            "expected_graph_heads": ["GENESIS"],
        }
        request_path = self.root / "request.json"
        request_path.write_text(json.dumps(request), encoding="utf-8")
        (self.root / "docs" / "report.md").write_text("dirty", encoding="utf-8")
        exit_code = main(
            [
                "ingest-review",
                "--root",
                str(self.root),
                "--request",
                str(request_path),
                "--artifact-file",
                str(self.root / "docs" / "report.md"),
            ]
        )
        self.assertEqual(11, exit_code)  # stale


class StagingDirectoryDoesNotDirtyTheTreeTests(unittest.TestCase):
    """IMPL-1 — `case_9e12a41ba2267f5108723c20`.

    `references/review-ingress.md` tells every review producer to write its
    ingress request under `.review-lineage/pending/` and then run
    `ingest-review`.  Since the lean cutover that command derives its ref set
    from the checkout and refuses a dirty tree, so an un-ignored staging file
    makes the documented recipe refuse itself with `GIT_TREE_DIRTY:1` — measured
    on this repository at commit b135439 before the ignore rule existed.

    The assertion is on the **property the ingress depends on**, not on the
    presence of a particular `.gitignore` line: staging must leave `git status`
    with nothing to say about it, however that is achieved.  The second half is
    the containment direction — the rule must not reach the event log, which is
    history and stays tracked.
    """

    REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
    STAGING = Path(".review-lineage/pending")

    def git(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", "-C", str(self.REPOSITORY_ROOT), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_a_staged_request_is_invisible_to_git_status(self) -> None:
        staging = self.REPOSITORY_ROOT / self.STAGING
        created = not staging.exists()
        staging.mkdir(parents=True, exist_ok=True)
        probe = staging / "invariant-probe.review-ingress.json"
        probe.write_text("{}\n", encoding="utf-8")
        try:
            status = self.git("status", "--porcelain")
            self.assertEqual(0, status.returncode, status.stderr)
            offending = [
                line
                for line in status.stdout.splitlines()
                if ".review-lineage/pending" in line
            ]
            self.assertEqual([], offending)
        finally:
            probe.unlink()
            if created:
                staging.rmdir()

    def test_the_rule_does_not_reach_the_event_log(self) -> None:
        tracked = self.git("check-ignore", "-q", ".review-lineage/v4/events/probe.json")
        # `check-ignore -q` exits 1 when the path is *not* ignored, which is the
        # answer this test wants: event files are history and stay tracked.
        self.assertEqual(1, tracked.returncode)


class PlanningSourceContainmentTests(unittest.TestCase):
    """Re-homed from the deleted planning-window file: the schema guards.

    The containment direction and the write-path admission are facts about
    ``lineage/schema.py`` and ``_apply_artifact``, not about the deleted
    resolver, so they survive it.
    """

    def harness(self) -> LedgerHarness:
        result = LedgerHarness()
        self.addCleanup(result.close)
        return result

    def source_with_one_case(
        self, h: LedgerHarness, prefix: str, *, artifact_type: str = "review"
    ) -> tuple[str, str]:
        case_id = f"case-{prefix}"
        h.open_case(case_id)
        run_type = {
            "review": "review",
            "verification_report": "verification",
            "implementation_report": "implementation",
            "proposal": "proposal",
        }[artifact_type]
        run_id, artifact_id = h.run_and_artifact(
            prefix, run_type=run_type, artifact_type=artifact_type, refs=h.base_refs
        )
        h.append(
            f"evt-observation-{prefix}",
            "observation_recorded",
            {
                "observation_id": f"observation-{prefix}",
                "artifact_id": artifact_id,
                "run_id": run_id,
                "case_id": case_id,
                "status": "open",
                "ref_set": h.base_refs,
            },
            scope=h.scope(h.base_refs),
        )
        return case_id, artifact_id

    def test_every_case_opening_type_is_a_planning_source(self) -> None:
        # The containment that caused the original defect, asserted as
        # containment rather than as a list: adding a type to one set and
        # forgetting the other is exactly how a case became unplannable, and
        # equality would be wrong — `merged_review` and `legacy` are plannable
        # without opening cases.
        self.assertLessEqual(
            set(CASE_OPENING_ARTIFACT_TYPES),
            set(GUIDE_SOURCE_ARTIFACT_TYPES),
            "an artifact type can open a case that no guide may be planned from",
        )

    def test_the_write_path_admits_every_plannable_type(self) -> None:
        # Drives the write path once per type: whatever the vocabulary admits,
        # a guide registration admits. `merged_review` is excluded because its
        # own ingress owns it (MERGED_REVIEW_REQUIRES_INGRESS) and `legacy`
        # because it registers with no run.
        for artifact_type in sorted(
            GUIDE_SOURCE_ARTIFACT_TYPES - {"merged_review", "legacy"}
        ):
            with self.subTest(artifact_type=artifact_type):
                h = self.harness()
                case_id, artifact_id = self.source_with_one_case(
                    h, f"write-path-{artifact_type}", artifact_type=artifact_type
                )
                h.guide(
                    f"plan-{artifact_type}",
                    h.base_refs,
                    inputs=[artifact_id],
                    case_ids=[case_id],
                )
                self.assertEqual("complete", lint(h.root)["status"])


if __name__ == "__main__":
    unittest.main()
