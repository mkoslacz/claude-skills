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

import ast
import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import tokenize
import unittest
from unittest import mock
from pathlib import Path

import lineage.git_head as git_head
from lineage.cli import main
from lineage.digests import file_digest
from lineage.git_head import (
    GitHeadError,
    current_git_ref_set,
    require_ref_set_matches_git,
)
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


class GitSubprocessHardeningTests(unittest.TestCase):
    """Every source-identity read uses the one hardened Git seam."""

    def test_git_child_has_no_inherited_repository_selection_or_stdio(self) -> None:
        completed = subprocess.CompletedProcess(
            ["git", "rev-parse", "HEAD"], 0, stdout="head\n", stderr=""
        )
        inherited = {
            "GIT_DIR": "/private/foreign/.git",
            "GIT_WORK_TREE": "/private/foreign",
            "GIT_INDEX_FILE": "/private/foreign/index",
            "GIT_COMMON_DIR": "/private/foreign/.git",
        }
        preserved = {
            "HOME": "/private/home-for-git",
            "PATH": "/private/git-bin",
            "LINEAGE_GIT_TEST_CONTEXT": "kept",
        }
        with (
            mock.patch.dict(os.environ, {**inherited, **preserved}, clear=True),
            mock.patch.object(
                git_head.subprocess, "run", return_value=completed
            ) as run,
        ):
            self.assertEqual(
                "head", git_head._git("/private/expected", "rev-parse", "HEAD")
            )

        command = run.call_args.args[0]
        options = run.call_args.kwargs
        self.assertEqual(
            ["git", "-C", "/private/expected", "rev-parse", "HEAD"], command
        )
        self.assertIs(subprocess.DEVNULL, options["stdin"])
        self.assertEqual(git_head._GIT_TIMEOUT_SECONDS, options["timeout"])
        self.assertEqual("utf-8", options["encoding"])
        self.assertEqual("replace", options["errors"])
        for key in inherited:
            self.assertNotIn(key, options["env"])
        for key, value in preserved.items():
            self.assertEqual(value, options["env"][key])

    def test_git_failure_keeps_the_operation_but_redacts_host_paths(self) -> None:
        completed = subprocess.CompletedProcess(
            ["git", "rev-parse", "HEAD"],
            128,
            stdout="",
            stderr=(
                b"fatal: cannot change to '/private/var/foreign path': "
                b"No such file \xff\nmore"
            ),
        )
        for argument in ("HEAD", "HEAD^{tree}"):
            with self.subTest(argument=argument):
                with (
                    mock.patch.object(
                        git_head.subprocess, "run", return_value=completed
                    ),
                    self.assertRaises(GitHeadError) as refusal,
                ):
                    git_head._git("/private/expected", "rev-parse", argument)

                reason = str(refusal.exception)
                self.assertTrue(
                    reason.startswith(f"GIT_HEAD_UNAVAILABLE:rev-parse:{argument}:")
                )
                self.assertIn("<path>", reason)
                self.assertNotIn("/private/var/foreign path", reason)
                self.assertIn("\ufffd", reason)

    def test_git_timeout_has_its_own_reason(self) -> None:
        with (
            mock.patch.object(
                git_head.subprocess,
                "run",
                side_effect=subprocess.TimeoutExpired(["git", "rev-parse"], 10),
            ),
            self.assertRaises(GitHeadError) as refusal,
        ):
            git_head._git("/private/expected", "rev-parse", "HEAD")
        self.assertEqual("GIT_TIMEOUT:rev-parse", str(refusal.exception))

    def test_stderr_redaction_covers_windows_and_posix_host_paths(self) -> None:
        reason = git_head._bounded_stderr(
            "fatal: C:\\Users\\operator\\foreign and /private/foreign"
        )
        self.assertEqual("fatal: <path> and <path>", reason)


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
        self.assertEqual("GIT_TREE_DIRTY:1:docs/report.md", str(refusal.exception))

    def test_dirty_tree_reason_is_bounded_and_reused_by_both_helpers(self) -> None:
        for index in range(6):
            (self.root / "docs" / f"dirty-{index}.md").write_text(
                "clean", encoding="utf-8"
            )
        self.commit("add dirty-tree fixtures")
        refs = current_git_ref_set(self.root, repo_id=self.REPO_ID, component="web")
        for index in range(6):
            (self.root / "docs" / f"dirty-{index}.md").write_text(
                "changed", encoding="utf-8"
            )

        with self.assertRaises(GitHeadError) as current_refusal:
            current_git_ref_set(self.root, repo_id=self.REPO_ID, component="web")
        with self.assertRaises(GitHeadError) as stated_refusal:
            require_ref_set_matches_git(self.root, refs, repo_id=self.REPO_ID)

        expected = (
            "GIT_TREE_DIRTY:6:docs/dirty-0.md,docs/dirty-1.md,docs/dirty-2.md,"
            "docs/dirty-3.md,docs/dirty-4.md"
        )
        self.assertEqual(expected, str(current_refusal.exception))
        self.assertEqual(expected, str(stated_refusal.exception))
        self.assertNotIn(str(self.root), expected)

    def test_dirty_tree_reason_parses_rename_and_quoted_porcelain_paths(self) -> None:
        # ``--porcelain=v1 -z`` emits the rename destination followed by its
        # source, without human-format quoting. The reason quotes only names
        # that need it and keeps every reported path repository-relative.
        status = (
            "R  docs/renamed report.md\0docs/original report.md\0?? docs/quoted ü.md\0"
        )
        self.assertEqual(
            'GIT_TREE_DIRTY:2:"docs/renamed report.md","docs/original report.md",'
            '"docs/quoted \\u00fc.md"',
            git_head._dirty_tree_reason(status),
        )

    def test_the_direct_helper_refuses_a_foreign_repository_identity(self) -> None:
        refs = current_git_ref_set(self.root, repo_id=self.REPO_ID, component="web")
        require_ref_set_matches_git(self.root, refs, repo_id=self.REPO_ID)

        foreign = [{**refs[0], "repo_id": "repo-foreign"}]
        with self.assertRaises(GitHeadError) as refusal:
            require_ref_set_matches_git(self.root, foreign, repo_id=self.REPO_ID)
        self.assertEqual("SOURCE_REF_SET_REPOSITORY_MISMATCH", str(refusal.exception))

    def test_a_foreign_git_dir_cannot_select_the_identity_read(self) -> None:
        """The source checkout wins even when a parent exports ``GIT_DIR``."""

        expected_head = self.git("rev-parse", "HEAD")
        with tempfile.TemporaryDirectory(prefix="lineage-foreign-git-") as directory:
            foreign = Path(directory)

            def foreign_git(*arguments: str) -> subprocess.CompletedProcess[str]:
                return subprocess.run(
                    ["git", "-C", str(foreign), *arguments],
                    capture_output=True,
                    text=True,
                    check=True,
                )

            foreign_git("init", "-q")
            (foreign / "foreign.md").write_text("foreign\n", encoding="utf-8")
            foreign_git(
                "-c",
                "user.name=lineage-test",
                "-c",
                "user.email=lineage-test@example.invalid",
                "add",
                "-A",
            )
            foreign_git(
                "-c",
                "user.name=lineage-test",
                "-c",
                "user.email=lineage-test@example.invalid",
                "commit",
                "-qm",
                "foreign commit",
            )
            foreign_head = foreign_git("rev-parse", "HEAD").stdout.strip()
            self.assertNotEqual(expected_head, foreign_head)

            with mock.patch.dict(
                os.environ, {"GIT_DIR": str(foreign / ".git")}, clear=False
            ):
                selected = subprocess.run(
                    ["git", "-C", str(self.root), "rev-parse", "HEAD"],
                    capture_output=True,
                    text=True,
                    check=True,
                ).stdout.strip()
                self.assertEqual(foreign_head, selected)
                ref_set = current_git_ref_set(
                    self.root, repo_id=self.REPO_ID, component="web"
                )

        self.assertEqual(f"git:{expected_head}", ref_set[0]["head"])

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
            "source_available": True,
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


class ProductionSourceHeadBypassGuardTests(unittest.TestCase):
    """Only synthetic test callers may opt out of the Git source check."""

    REPOSITORY_ROOT = Path(__file__).resolve().parent.parent

    @staticmethod
    def false_bypass_calls(source: str) -> list[tuple[str, int]]:
        tree = ast.parse(source)
        calls = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            if not any(
                keyword.arg == "verify_source_head"
                and isinstance(keyword.value, ast.Constant)
                and keyword.value.value is False
                for keyword in node.keywords
            ):
                continue
            calls.append((ast.unparse(node.func), node.lineno))
        return calls

    def production_python_sources(self) -> list[Path]:
        """Return every current implementation module, never the test suite."""

        return sorted(
            path
            for path in self.REPOSITORY_ROOT.rglob("*.py")
            if "tests" not in path.relative_to(self.REPOSITORY_ROOT).parts
            and ".git" not in path.relative_to(self.REPOSITORY_ROOT).parts
        )

    def test_no_production_module_has_a_source_head_false_bypass(self) -> None:
        sources = self.production_python_sources()
        ingress = self.REPOSITORY_ROOT / "lineage" / "ingress.py"
        self.assertIn(ingress, sources)
        survivors = []
        for path in sources:
            source = path.read_text(encoding="utf-8")
            for function, line in self.false_bypass_calls(source):
                survivors.append(
                    (
                        str(path.relative_to(self.REPOSITORY_ROOT)),
                        function,
                        line,
                    )
                )
        self.assertEqual([], survivors)

    def test_the_bypass_classifier_is_not_vacuous(self) -> None:
        mutated = (
            "def production_escape():\n"
            "    return ingest_review(root, verify_source_head=False)\n"
        )
        self.assertEqual([("ingest_review", 2)], self.false_bypass_calls(mutated))


class StagingDirectoryDoesNotDirtyTheTreeTests(unittest.TestCase):
    """IMPL-1 — `case_9e12a41ba2267f5108723c20`.

    `references/review-ingress.md` tells every review producer to write its
    ingress request under `.review-lineage/pending/` and then run
    `ingest-review`.  Since the lean cutover that command derives its ref set
    from the checkout and refuses a dirty tree, so an un-ignored staging file
    makes the documented recipe refuse itself with
    `GIT_TREE_DIRTY:1:<pending-relative-path>` — measured on this repository at
    commit b135439 before the ignore rule existed.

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
        probe = self.STAGING / "invariant-probe.review-ingress.json"
        ignored = self.git("check-ignore", "-q", str(probe))
        self.assertEqual(0, ignored.returncode, ignored.stderr)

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


class LeanCutoverResidueTests(unittest.TestCase):
    """IMPL-15 — classify deleted machinery without banning ordinary language.

    The lean cutover removed CLI spellings and writers, not `Path.resolve()` or
    prose such as "resolve a conflict". This scans live lineage
    docstrings/comments, active references, every discovered skill, CLAUDE.md,
    and the ignore file; it deliberately excludes tests, history, and the
    byte-for-byte sealed archive.
    """

    REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
    DELETED_CUTOVER_PATTERNS = {
        "attempt header module": re.compile(r"\battempt_header(?:\.py)?\b"),
        "attempt dispatch tool": re.compile(r"\battempt_dispatch\.py\b"),
        "attempt header writer": re.compile(r"\bappend_guide_bound_attempt\b"),
        "integration event writer": re.compile(r"\bappend_integration_event\b"),
        "integration proof payload": re.compile(r"\bintegration_proof_[A-Za-z0-9_]*\b"),
        "integration receipt artifact": re.compile(r"\bintegration_receipt\b"),
        "verification event writer": re.compile(r"\bappend_verification_event\b"),
        "resolver module": re.compile(r"\b(?:lineage/)?resolver\.py\b"),
        "snapshot module": re.compile(
            r"(?:\b(?:lineage/)?snapshot\.py\b|`{0,2}snapshot`{0,2}\s+module\b)"
        ),
        "legacy bootstrap module": re.compile(r"\blegacy_bootstrap(?:\.py)?\b"),
        "profile harness module": re.compile(r"\bprofile_harness(?:\.py)?\b"),
        "profile instrumentation module": re.compile(
            r"\bprofile_instrumentation(?:\.py)?\b"
        ),
        "lineage profile reference": re.compile(r"\blineage-profile\.(?:py|md)\b"),
        "legacy bootstrap lock": re.compile(r"\.legacy-bootstrap\.lock\b"),
        "verify-snapshot command": re.compile(r"\bverify-snapshot\b"),
        "record-integration command": re.compile(r"\brecord-integration\b"),
        "impl-verify-record command": re.compile(r"\bimpl-verify-record\b"),
        "verify-artifact command": re.compile(r"\bverify-artifact\b"),
        "create snapshot helper": re.compile(r"\bcreate_snapshot\b"),
        "init command": re.compile(
            r"(?:lineage-v4\.py\s+init\b|`init`(?=\s*(?:/|,|or|and|$)))"
        ),
        "recover-init command": re.compile(r"\brecover-init\b"),
        "recover-verification-batch command": re.compile(
            r"\brecover-verification-batch\b"
        ),
        "legacy-bootstrap-preflight command": re.compile(
            r"\blegacy-bootstrap-preflight\b"
        ),
        "bootstrap-legacy-ledger command": re.compile(r"\bbootstrap-legacy-ledger\b"),
        "recover-legacy-bootstrap command": re.compile(r"\brecover-legacy-bootstrap\b"),
        "verify-legacy-archive command": re.compile(r"\bverify-legacy-archive\b"),
        "legacy-detached-verify-preflight command": re.compile(
            r"\blegacy-detached-verify-preflight\b"
        ),
        "resolve command": re.compile(
            r"(?:lineage-v4\.py\s+resolve\b|`resolve(?:`|\s+--root\b))"
        ),
        "snapshot command": re.compile(
            r"(?:lineage-v4\.py\s+snapshot\b|`snapshot(?:`|\s+--root\b))"
        ),
    }
    CODE_ONLY_PATTERNS = {
        "removed resolver": re.compile(r"\bresolver\b"),
    }
    MUTATION_EXAMPLES = {
        "attempt header module": "lineage/attempt_header.py",
        "attempt dispatch tool": "attempt_dispatch.py",
        "attempt header writer": "append_guide_bound_attempt",
        "integration event writer": "append_integration_event",
        "integration proof payload": "integration_proof_run_id",
        "integration receipt artifact": "integration_receipt",
        "verification event writer": "append_verification_event",
        "resolver module": "resolver.py",
        "snapshot module": "``snapshot`` module",
        "legacy bootstrap module": "legacy_bootstrap.py",
        "profile harness module": "profile_harness.py",
        "profile instrumentation module": "profile_instrumentation.py",
        "lineage profile reference": "lineage-profile.md",
        "legacy bootstrap lock": ".legacy-bootstrap.lock",
        "verify-snapshot command": "verify-snapshot",
        "record-integration command": "record-integration",
        "impl-verify-record command": "impl-verify-record",
        "verify-artifact command": "verify-artifact",
        "create snapshot helper": "create_snapshot",
        "init command": "`init`",
        "recover-init command": "recover-init",
        "recover-verification-batch command": "recover-verification-batch",
        "legacy-bootstrap-preflight command": "legacy-bootstrap-preflight",
        "bootstrap-legacy-ledger command": "bootstrap-legacy-ledger",
        "recover-legacy-bootstrap command": "recover-legacy-bootstrap",
        "verify-legacy-archive command": "verify-legacy-archive",
        "legacy-detached-verify-preflight command": "legacy-detached-verify-preflight",
        "resolve command": "`resolve --root .`",
        "snapshot command": "`snapshot --root .`",
        "removed resolver": "resolver",
    }

    @staticmethod
    def lineage_docstrings_and_comments(path: Path) -> str:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source)
        docstrings = [
            value
            for node in ast.walk(tree)
            if isinstance(
                node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
            )
            and (value := ast.get_docstring(node, clean=False)) is not None
        ]
        comments = [
            token.string
            for token in tokenize.generate_tokens(io.StringIO(source).readline)
            if token.type == tokenize.COMMENT
        ]
        return "\n".join([*docstrings, *comments])

    @classmethod
    def classify(cls, text: str, *, lineage_source: bool) -> list[str]:
        patterns = dict(cls.DELETED_CUTOVER_PATTERNS)
        if lineage_source:
            patterns.update(cls.CODE_ONLY_PATTERNS)
        return sorted(
            name for name, pattern in patterns.items() if pattern.search(text)
        )

    @classmethod
    def live_prose_surfaces(
        cls, root: Path | None = None
    ) -> tuple[tuple[Path, str, bool], ...]:
        """All shipped prose surfaces, never tests or sealed/history inputs."""

        root = (root or cls.REPOSITORY_ROOT).resolve()
        lineage = tuple(
            (
                path,
                cls.lineage_docstrings_and_comments(path),
                True,
            )
            for path in sorted((root / "lineage").glob("*.py"))
        )
        documents = tuple(
            (path, path.read_text(encoding="utf-8"), False)
            for path in (
                *sorted((root / "references").glob("*.md")),
                *sorted(root.glob("*/SKILL.md")),
                root / "CLAUDE.md",
                root / ".gitignore",
            )
        )
        return (*lineage, *documents)

    @classmethod
    def executable_remnants(cls, root: Path) -> tuple[str, ...]:
        """Find only runnable/cache remnants, not prose or sealed history."""

        excluded_roots = {".git", ".review-lineage", ".review-lineage-archive"}
        remnants: list[str] = []
        for path in root.rglob("*attempt_dispatch*"):
            relative = path.relative_to(root)
            if relative.parts and relative.parts[0] in excluded_roots:
                continue
            if not path.is_file():
                continue
            if path.suffix in {".py", ".pyc", ".pyi"} or os.access(path, os.X_OK):
                remnants.append(relative.as_posix())
        return tuple(sorted(remnants))

    def test_no_classified_deleted_symbol_survives_live_prose(self) -> None:
        hits: dict[str, list[str]] = {}
        for path, text, lineage_source in self.live_prose_surfaces():
            found = self.classify(text, lineage_source=lineage_source)
            if found:
                hits[path.relative_to(self.REPOSITORY_ROOT).as_posix()] = found
        self.assertEqual({}, hits)

    def test_every_live_surface_is_discovered_and_mutation_checked(self) -> None:
        surfaces = self.live_prose_surfaces()
        paths = {path for path, _, _ in surfaces}
        discovered_skills = set(self.REPOSITORY_ROOT.glob("*/SKILL.md"))
        scanned_skills = {path for path in paths if path.name == "SKILL.md"}
        self.assertEqual(discovered_skills, scanned_skills)
        self.assertIn(self.REPOSITORY_ROOT / "CLAUDE.md", paths)
        self.assertIn(self.REPOSITORY_ROOT / ".gitignore", paths)
        self.assertTrue(
            any(path.parent.name == "references" for path in paths),
            "reference inventory disappeared from the live-prose scan",
        )
        self.assertTrue(
            any(path.parent.name == "lineage" for path in paths),
            "lineage docstrings/comments disappeared from the live-prose scan",
        )
        for path, text, lineage_source in surfaces:
            with self.subTest(surface=path.relative_to(self.REPOSITORY_ROOT)):
                self.assertIn(
                    "verify-artifact command",
                    self.classify(
                        text + "\nverify-artifact", lineage_source=lineage_source
                    ),
                )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "injected").mkdir()
            (root / "references").mkdir()
            (root / "lineage").mkdir()
            (root / "injected" / "SKILL.md").write_text(
                "The removed verify-artifact command is not a valid route.\n",
                encoding="utf-8",
            )
            (root / "references" / "contract.md").write_text(
                "# Current contract\n", encoding="utf-8"
            )
            (root / "lineage" / "surface.py").write_text(
                '"""Current lineage prose."""\n', encoding="utf-8"
            )
            (root / "CLAUDE.md").write_text("Current instructions.\n", encoding="utf-8")
            (root / ".gitignore").write_text(".cache/\n", encoding="utf-8")

            temporary_surfaces = self.live_prose_surfaces(root)
            temporary_paths = {
                path.relative_to(root).as_posix() for path, _, _ in temporary_surfaces
            }
            self.assertEqual(
                {
                    "CLAUDE.md",
                    ".gitignore",
                    "injected/SKILL.md",
                    "lineage/surface.py",
                    "references/contract.md",
                },
                temporary_paths,
            )
            temporary_hits = {
                path.relative_to(root).as_posix(): self.classify(
                    text, lineage_source=lineage_source
                )
                for path, text, lineage_source in temporary_surfaces
            }
            self.assertEqual(
                {"injected/SKILL.md": ["verify-artifact command"]},
                {path: hits for path, hits in temporary_hits.items() if hits},
            )

    def test_no_attempt_dispatch_executable_or_cache_remnant_survives(self) -> None:
        self.assertEqual((), self.executable_remnants(self.REPOSITORY_ROOT))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            remnant = (
                root / "tools" / "__pycache__" / "attempt_dispatch.cpython-313.pyc"
            )
            remnant.parent.mkdir(parents=True)
            remnant.write_bytes(b"not Python source, but executable cache")
            self.assertEqual(
                ("tools/__pycache__/attempt_dispatch.cpython-313.pyc",),
                self.executable_remnants(root),
            )

    def test_every_classifier_is_non_vacuous_and_does_not_ban_path_resolve(
        self,
    ) -> None:
        for marker, example in self.MUTATION_EXAMPLES.items():
            with self.subTest(marker=marker):
                self.assertIn(
                    marker,
                    self.classify(
                        example,
                        lineage_source=marker == "removed resolver",
                    ),
                )
        self.assertEqual([], self.classify("Path.resolve()", lineage_source=True))

    def test_cutover_tombstone_catalogues_the_later_contract_copy(self) -> None:
        receipt_path = (
            self.REPOSITORY_ROOT
            / ".review-lineage-archive/20260731-v4/cutover-receipt.json"
        )
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        self.assertIn("lineage-v4-contract.md", receipt["archived"]["contents"])
        self.assertEqual("2026-08-01", receipt["amendments"][0]["date"])


if __name__ == "__main__":
    unittest.main()
