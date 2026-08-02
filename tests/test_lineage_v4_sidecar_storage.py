"""Contract tests for ref-backed, worktree-clean V4 sidecar storage."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

from lineage.model import (
    append_event,
    append_lifecycle_event,
    finalize_pipeline_artifact,
    finalize_pipeline_verification_batch,
    graph_heads,
    init_ledger,
    load_graph,
    prepare_pipeline_settlement,
    register_finalized_artifact,
    seal_event,
    sha256,
)
from lineage.schema import GraphError, LedgerError
from lineage.digests import file_digest
from lineage.ingress import ingest_review, review_case_fingerprint
from lineage.git_head import current_git_ref_set
from lineage.storage import (
    CUTOVER_MARKER,
    SidecarError,
    fetch_namespace,
    load_events,
    migrate_legacy,
    publish_events,
    push_namespace,
    repository_plane,
    sidecar_status,
    transaction_refs,
    write_cutover_marker as write_storage_cutover_marker,
)


@unittest.skipUnless(shutil.which("git"), "sidecar storage needs local git")
class LineageV4SidecarStorageTests(unittest.TestCase):
    def setUp(self) -> None:
        self._temporary = tempfile.TemporaryDirectory(prefix="lineage-sidecar-")
        self.addCleanup(self._temporary.cleanup)
        self.root = Path(self._temporary.name) / "source"
        self.root.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "lineage-sidecar-test")
        self.git("config", "user.email", "lineage-sidecar@example.invalid")
        (self.root / "README.md").write_text("# sidecar\n", encoding="utf-8")
        self.git("add", "README.md")
        self.git("commit", "-qm", "seed")

    def git(self, *args: str, root: Path | None = None) -> str:
        completed = subprocess.run(
            ["git", "-C", str(root or self.root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="strict",
            check=True,
        )
        return completed.stdout.strip()

    def git_bytes(self, *args: str, root: Path | None = None) -> bytes:
        return subprocess.run(
            ["git", "-C", str(root or self.root), *args],
            capture_output=True,
            check=True,
        ).stdout

    def bare_remote(self, name: str) -> Path:
        remote = Path(self._temporary.name) / name
        subprocess.run(
            ["git", "init", "--bare", "-q", str(remote)],
            check=True,
            capture_output=True,
        )
        return remote

    @staticmethod
    def refs() -> list[dict[str, str]]:
        return [
            {
                "repo_id": "repo-sidecar",
                "component": "toolkit",
                "head": "git:" + "1" * 40,
                "tree": "git-tree:" + "2" * 40,
                "content_digest": "sha256:" + "3" * 64,
            }
        ]

    def write_cutover_marker(self, published: Any, *, root: Path | None = None) -> Path:
        """Write the one immutable migration receipt a caller must commit."""

        marker = (root or self.root) / CUTOVER_MARKER
        self.assertTrue(write_storage_cutover_marker(root or self.root, published))
        return marker

    def legacy_git_ledger(self) -> tuple[Path, list[dict[str, str]]]:
        """Create a tracked legacy ledger that must explicitly cross cutover."""

        root = Path(self._temporary.name) / "legacy-source"
        root.mkdir()
        refs = self.refs()
        init_ledger(
            root,
            project_id="project-sidecar",
            project_key="example/sidecar",
            repo_id="repo-sidecar",
            repo_key="github.com/example/sidecar",
            initial_ref_set=refs,
        )
        (root / "README.md").write_text("# legacy sidecar\n", encoding="utf-8")
        self.git("init", "-q", root=root)
        self.git("config", "user.name", "lineage-sidecar-test", root=root)
        self.git("config", "user.email", "lineage-sidecar@example.invalid", root=root)
        self.git("add", "README.md", ".review-lineage", root=root)
        self.git("commit", "-qm", "legacy ledger", root=root)
        return root, refs

    def prepare_document_finalisation(
        self, *, final: bytes, invocation_id: str
    ) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
        """Prepare and commit the one source document a finalizer may settle."""

        (self.root / "docs").mkdir()
        (self.root / "docs" / "report.md").write_text("# Draft\n", encoding="utf-8")
        self.git("add", "docs/report.md")
        self.git("commit", "-qm", "prepare document finalisation")
        refs = current_git_ref_set(
            self.root, repo_id="repo-sidecar", component="toolkit"
        )
        init_ledger(
            self.root,
            project_id="project-sidecar",
            project_key="example/sidecar",
            repo_id="repo-sidecar",
            repo_key="github.com/example/sidecar",
            initial_ref_set=refs,
        )
        prepare_pipeline_settlement(
            self.root,
            invocation_id=invocation_id,
            expected_ref_set=refs,
            allowed_paths=["docs/report.md"],
            document_bindings=[
                {
                    "path": "docs/report.md",
                    "digest": "sha256:" + hashlib.sha256(final).hexdigest(),
                }
            ],
        )
        (self.root / "docs" / "report.md").write_bytes(final)
        self.git("add", "docs/report.md")
        self.git("commit", "-qm", "commit document final bytes")
        document_refs = current_git_ref_set(
            self.root, repo_id="repo-sidecar", component="toolkit"
        )
        return refs, document_refs

    @staticmethod
    def finalisation_events(
        *,
        refs: list[dict[str, str]],
        document_refs: list[dict[str, str]],
        final: bytes,
        suffix: str,
        document_path: str = "docs/report.md",
    ) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
        """Build the only graph shape allowed to settle a document commit."""

        project = {"project_id": "project-sidecar", "project_key": "example/sidecar"}
        scope = [{"repo_id": "repo-sidecar", "component": "toolkit"}]
        run_event = {
            "event_id": f"evt-sidecar-document-run-{suffix}",
            "event_type": "run_recorded",
            "project": project,
            "scope": scope,
            "payload": {
                "run_id": f"run-sidecar-document-{suffix}",
                "run_type": "implementation",
                "ref_set": refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
        }
        artifact_event = {
            "event_id": f"evt-sidecar-document-artifact-{suffix}",
            "event_type": "artifact_registered",
            "project": project,
            "scope": scope,
            "payload": {
                "artifact_id": f"art-sidecar-document-{suffix}",
                "artifact_type": "implementation_report",
                "document_ref": (
                    "repo:github.com/example/sidecar@"
                    + document_refs[0]["head"]
                    + ":"
                    + document_path
                ),
                "content_digest": "sha256:" + hashlib.sha256(final).hexdigest(),
                "ref_set": refs,
                "document_ref_set": document_refs,
                "run_id": f"run-sidecar-document-{suffix}",
                "based_on": [],
            },
        }
        settlement_event = {
            "event_id": f"evt-sidecar-document-settlement-{suffix}",
            "event_type": "integration_recorded",
            "project": project,
            "scope": scope,
            "payload": {
                "operation": "pipeline_settlement",
                "expected_head_set": refs,
                "attempt_ids": [],
                "attempt_source_ref_sets": [],
                "case_ids": [],
            },
        }
        return run_event, artifact_event, settlement_event

    def verification_finalisation_inputs(self, *, suffix: str) -> dict[str, Any]:
        """Build a complete, settled implementation lineage for retry tests.

        The verification finalizer validates all semantic links, so its retry
        contract needs a real guide, attempt and integration rather than a
        hand-built event fragment.  Keeping this setup in the sidecar test also
        proves that recovery does not write the source checkout a second time.
        """

        project = {"project_id": "project-sidecar", "project_key": "example/sidecar"}
        scope = [{"repo_id": "repo-sidecar", "component": "toolkit"}]
        source = self.root / "src" / "app.py"
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
        review_file = self.root / "docs" / f"review-{suffix}.md"
        review_file.parent.mkdir(parents=True, exist_ok=True)
        review_file.write_text(
            "# Review\n\nThe operation is wrong.\n", encoding="utf-8"
        )
        self.git("add", "src/app.py", str(review_file.relative_to(self.root)))
        self.git("commit", "-qm", f"review source {suffix}")
        review_refs = current_git_ref_set(
            self.root, repo_id="repo-sidecar", component="toolkit"
        )
        admitted = ingest_review(
            self.root,
            source_ref_set=review_refs,
            artifact_file=review_file,
            project_id=project["project_id"],
            project_key=project["project_key"],
            repo_id="repo-sidecar",
            repo_key="github.com/example/sidecar",
            review_run_id=f"run-retry-review-{suffix}",
            artifact_id=f"art-retry-review-{suffix}",
            document_ref=(
                "repo:github.com/example/sidecar@"
                + review_refs[0]["head"]
                + ":"
                + str(review_file.relative_to(self.root))
            ),
            findings=[
                {
                    "producer_key": f"art-retry-review-{suffix}:finding",
                    "fingerprint": review_case_fingerprint(
                        "sidecar-test", {"problem": "wrong operation", "suffix": suffix}
                    ),
                    "title": "wrong operation",
                }
            ],
            expected_graph_heads="GENESIS",
        )
        self.assertEqual("complete", admitted["status"], admitted)
        case_id = admitted["case_mapping"][0]["case_id"]

        guide_file = self.root / "docs" / f"guide-{suffix}.md"
        guide_file.write_text("# Guide\n\nCorrect the operation.\n", encoding="utf-8")
        guide_invocation = f"sidecar-guide-{suffix}"
        prepare_pipeline_settlement(
            self.root,
            invocation_id=guide_invocation,
            expected_ref_set=review_refs,
            allowed_paths=[str(guide_file.relative_to(self.root))],
            document_bindings=[
                {
                    "path": str(guide_file.relative_to(self.root)),
                    "digest": file_digest(guide_file),
                }
            ],
        )
        self.git("add", str(guide_file.relative_to(self.root)))
        self.git("commit", "-qm", f"guide {suffix}")
        guide_document_refs = current_git_ref_set(
            self.root, repo_id="repo-sidecar", component="toolkit"
        )
        finalize_pipeline_artifact(
            self.root,
            run_event={
                "event_id": f"evt-retry-guide-run-{suffix}",
                "event_type": "run_recorded",
                "project": project,
                "scope": scope,
                "payload": {
                    "run_id": f"run-retry-guide-{suffix}",
                    "run_type": "planning",
                    "ref_set": review_refs,
                    "input_artifact_ids": [f"art-retry-review-{suffix}"],
                    "status": "completed",
                },
            },
            artifact_event={
                "event_id": f"evt-retry-guide-artifact-{suffix}",
                "event_type": "artifact_registered",
                "project": project,
                "scope": scope,
                "payload": {
                    "artifact_id": f"art-retry-guide-{suffix}",
                    "artifact_type": "guide",
                    "document_ref": (
                        "repo:github.com/example/sidecar@"
                        + guide_document_refs[0]["head"]
                        + ":"
                        + str(guide_file.relative_to(self.root))
                    ),
                    "content_digest": file_digest(guide_file),
                    "ref_set": review_refs,
                    "document_ref_set": guide_document_refs,
                    "run_id": f"run-retry-guide-{suffix}",
                    "based_on": [f"art-retry-review-{suffix}"],
                    "source_artifact_ids": [f"art-retry-review-{suffix}"],
                    "case_ids": [case_id],
                },
            },
            settlement_event={
                "event_id": f"evt-retry-guide-settlement-{suffix}",
                "event_type": "integration_recorded",
                "project": project,
                "scope": scope,
                "payload": {
                    "operation": "pipeline_settlement",
                    "expected_head_set": review_refs,
                    "attempt_ids": [],
                    "attempt_source_ref_sets": [],
                    "case_ids": [],
                },
            },
            expected_heads=admitted["graph_heads"],
            artifact_file=guide_file,
            invocation_id=guide_invocation,
        )

        attempt_id = f"attempt-retry-{suffix}"
        attempt = append_lifecycle_event(
            self.root,
            {
                "event_id": f"evt-retry-attempt-{suffix}",
                "event_type": "attempt_started",
                "project": project,
                "scope": scope,
                "payload": {
                    "attempt_id": attempt_id,
                    "guide_artifact_id": f"art-retry-guide-{suffix}",
                    "case_ids": [case_id],
                    "hypothesis_id": f"hypothesis-retry-{suffix}",
                    "hypothesis_digest": sha256({"hypothesis": suffix}),
                    "root_cause_digest": sha256({"cause": suffix}),
                    "base_ref_set": guide_document_refs,
                    "head_ref_set": guide_document_refs,
                    "expected_head_set": guide_document_refs,
                },
            },
            graph_heads(self.root),
        )
        source.write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
        self.git("add", "src/app.py")
        self.git("commit", "-qm", f"implementation {suffix}")
        implementation_refs = current_git_ref_set(
            self.root, repo_id="repo-sidecar", component="toolkit"
        )
        evidence_digest = sha256({"evidence": suffix})
        progress = append_lifecycle_event(
            self.root,
            {
                "event_id": f"evt-retry-progress-{suffix}",
                "event_type": "attempt_progressed",
                "project": project,
                "scope": scope,
                "payload": {
                    "attempt_id": attempt_id,
                    "case_ids": [case_id],
                    "work_state": "implemented",
                    "result_ref_set": implementation_refs,
                    "evidence_state": "unverified",
                    "evidence_digest": evidence_digest,
                },
            },
            [attempt["event_id"]],
        )
        append_lifecycle_event(
            self.root,
            {
                "event_id": f"evt-retry-integration-{suffix}",
                "event_type": "integration_recorded",
                "project": project,
                "scope": scope,
                "payload": {
                    "operation": "merge",
                    "expected_head_set": guide_document_refs,
                    "result_ref_set": implementation_refs,
                    "attempt_ids": [attempt_id],
                    "case_ids": [case_id],
                    "attempt_source_ref_sets": [
                        {
                            "attempt_id": attempt_id,
                            "result_ref_set": implementation_refs,
                            "progress_evidence_digest": evidence_digest,
                        }
                    ],
                },
            },
            [progress["event_id"]],
        )

        verification_file = self.root / "docs" / f"verify-{suffix}.md"
        verification_file.write_text("# Verification\n\nPassed.\n", encoding="utf-8")
        invocation_id = f"sidecar-verify-{suffix}"
        prepare_pipeline_settlement(
            self.root,
            invocation_id=invocation_id,
            expected_ref_set=implementation_refs,
            allowed_paths=[str(verification_file.relative_to(self.root))],
            document_bindings=[
                {
                    "path": str(verification_file.relative_to(self.root)),
                    "digest": file_digest(verification_file),
                }
            ],
        )
        self.git("add", str(verification_file.relative_to(self.root)))
        self.git("commit", "-qm", f"verification report {suffix}")
        verification_document_refs = current_git_ref_set(
            self.root, repo_id="repo-sidecar", component="toolkit"
        )
        run_event = {
            "event_id": f"evt-retry-verify-run-{suffix}",
            "event_type": "run_recorded",
            "project": project,
            "scope": scope,
            "payload": {
                "run_id": f"run-retry-verify-{suffix}",
                "run_type": "verification",
                "ref_set": implementation_refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
        }
        artifact_event = {
            "event_id": f"evt-retry-verify-artifact-{suffix}",
            "event_type": "artifact_registered",
            "project": project,
            "scope": scope,
            "payload": {
                "artifact_id": f"art-retry-verify-{suffix}",
                "artifact_type": "verification_report",
                "document_ref": (
                    "repo:github.com/example/sidecar@"
                    + verification_document_refs[0]["head"]
                    + ":"
                    + str(verification_file.relative_to(self.root))
                ),
                "content_digest": file_digest(verification_file),
                "ref_set": implementation_refs,
                "document_ref_set": verification_document_refs,
                "run_id": f"run-retry-verify-{suffix}",
                "based_on": [],
            },
        }
        observation_events = [
            {
                "event_id": f"evt-retry-verify-observation-{suffix}",
                "event_type": "observation_recorded",
                "project": project,
                "scope": scope,
                "payload": {
                    "observation_id": f"observation-retry-{suffix}",
                    "artifact_id": f"art-retry-verify-{suffix}",
                    "run_id": f"run-retry-verify-{suffix}",
                    "case_id": case_id,
                    "status": "not_observed",
                    "ref_set": implementation_refs,
                },
            }
        ]
        verification_event = {
            "event_id": f"evt-retry-verification-{suffix}",
            "event_type": "verification_recorded",
            "project": project,
            "scope": scope,
            "payload": {
                "verify_artifact_id": f"art-retry-verify-{suffix}",
                "verification_run_id": f"run-retry-verify-{suffix}",
                "guide_artifact_id": f"art-retry-guide-{suffix}",
                "attempt_ids": [attempt_id],
                "verified_ref_set": implementation_refs,
                "outcome": "passed",
                "emitted_by": "impl-verify",
                "case_results": [{"case_id": case_id, "result": "resolved"}],
            },
        }
        settlement_event = {
            "event_id": f"evt-retry-verify-settlement-{suffix}",
            "event_type": "integration_recorded",
            "project": project,
            "scope": scope,
            "payload": {
                "operation": "pipeline_settlement",
                "expected_head_set": implementation_refs,
                "attempt_ids": [],
                "attempt_source_ref_sets": [],
                "case_ids": [],
            },
        }
        return {
            "run_event": run_event,
            "artifact_event": artifact_event,
            "observation_events": observation_events,
            "verification_event": verification_event,
            "settlement_event": settlement_event,
            "expected_heads": graph_heads(self.root),
            "artifact_file": verification_file,
            "invocation_id": invocation_id,
            "document_refs": verification_document_refs,
        }

    @staticmethod
    def event(event_id: str) -> dict[str, Any]:
        return seal_event(
            {
                "event_id": event_id,
                "event_type": "project_registered",
                "project": {
                    "project_id": "project-sidecar",
                    "project_key": "example/sidecar",
                },
                "scope": [],
                "payload": {"note": "raw bytes stay raw: Łódź"},
            },
            [],
        )

    def test_publish_preserves_raw_bytes_without_changing_head_or_worktree(
        self,
    ) -> None:
        event = self.event("evt-sidecar-raw")
        # The envelope digest is semantic, so whitespace and key order may be
        # meaningful evidence bytes without changing the sealed event identity.
        raw_bytes = (
            json.dumps(
                event, ensure_ascii=False, sort_keys=False, separators=(", ", ": ")
            )
            + "\n"
        ).encode("utf-8")
        head_before = self.git("rev-parse", "HEAD")
        status_before = self.git("status", "--porcelain=v1")

        published = publish_events(self.root, [raw_bytes])

        self.assertTrue(published.created)
        self.assertEqual(head_before, self.git("rev-parse", "HEAD"))
        self.assertEqual(status_before, self.git("status", "--porcelain=v1"))
        event_path = "events/" + event["event_digest"].removeprefix("sha256:") + ".json"
        self.assertEqual(
            raw_bytes,
            self.git_bytes("show", f"{published.ref.object_id}:{event_path}"),
        )
        self.assertEqual(
            [event["event_id"]], [item["event_id"] for item in load_events(self.root)]
        )
        self.assertEqual("sidecar", sidecar_status(self.root).mode)

    def test_publish_is_idempotent_and_ref_collision_fails_closed(self) -> None:
        event = self.event("evt-sidecar-idempotent")
        first = publish_events(self.root, [event])
        second = publish_events(self.root, [event])

        self.assertTrue(first.created)
        self.assertFalse(second.created)
        self.assertEqual(first.ref, second.ref)

        # A ref name is content-addressed.  Repointing it to an unrelated
        # commit must never be accepted as a successful retry.
        self.git("update-ref", first.ref.ref, "HEAD")
        with self.assertRaisesRegex(SidecarError, "SIDECAR_TRANSACTION_COLLISION"):
            publish_events(self.root, [event])

    def test_repository_plane_is_canonical_for_nested_and_linked_worktrees(
        self,
    ) -> None:
        """A reader/writer never derives sidecar authority from ``root/.git``."""

        non_git = Path(self._temporary.name) / "non-git"
        non_git.mkdir()
        self.assertIsNone(repository_plane(non_git))
        nested = self.root / "nested" / "directory"
        nested.mkdir(parents=True)
        nested.joinpath(".keep").write_text("nested\n", encoding="utf-8")
        self.git("add", "nested/directory/.keep")
        self.git("commit", "-qm", "add nested checkout path")

        event = self.event("evt-sidecar-nested-plane")
        publish_events(nested, [event])
        linked = Path(self._temporary.name) / "linked-reader"
        self.git("worktree", "add", "-q", "-b", "sidecar-linked-reader", str(linked))
        self.addCleanup(
            lambda: (
                self.git("worktree", "remove", "--force", str(linked))
                if linked.exists()
                else None
            )
        )

        root_plane = repository_plane(self.root)
        nested_plane = repository_plane(nested)
        linked_plane = repository_plane(linked)
        self.assertIsNotNone(root_plane)
        self.assertIsNotNone(nested_plane)
        self.assertIsNotNone(linked_plane)
        self.assertEqual(root_plane.common_dir, nested_plane.common_dir)
        self.assertEqual(root_plane.common_dir, linked_plane.common_dir)
        self.assertTrue(root_plane.is_primary)
        self.assertFalse(linked_plane.is_primary)
        self.assertEqual(transaction_refs(self.root), transaction_refs(nested))
        self.assertEqual(transaction_refs(self.root), transaction_refs(linked))
        self.assertEqual("sidecar", sidecar_status(nested).mode)
        self.assertEqual("sidecar", sidecar_status(linked).mode)
        # The graph frontier is identical from every root of the same
        # repository plane — the second-ledger hole stays closed.
        from lineage.model import graph_heads

        self.assertEqual(graph_heads(self.root), graph_heads(nested))
        self.assertEqual(graph_heads(self.root), graph_heads(linked))

    def test_impl_save_anchor_inventory_lists_tags_read_only(self) -> None:
        """Recovery anchors become auditable without mutating a single tag."""

        from lineage.storage import impl_save_anchor_inventory

        self.assertEqual([], impl_save_anchor_inventory(self.root))
        head = self.git("rev-parse", "HEAD")
        tag = f"impl-save/T-{head}"
        self.git("tag", tag, head)
        anchors = impl_save_anchor_inventory(self.root)
        self.assertEqual(1, len(anchors))
        self.assertEqual(f"refs/tags/{tag}", anchors[0]["ref"])
        self.assertEqual(head, anchors[0]["object_id"])
        # read-only: the census never deletes or moves a tag
        self.assertEqual(head, self.git("rev-parse", f"refs/tags/{tag}"))

    def test_plane_resolution_never_probes_root_dot_git_by_filesystem(self) -> None:
        """The old ``root/.git`` existence oracle must not return: it opened a
        second legacy ledger for a subdirectory root."""

        import inspect
        import lineage.model as model_module

        source = inspect.getsource(model_module._sidecar_is_active)
        self.assertNotIn('/ ".git"', source)
        self.assertNotIn("'.git').exists", source)
        self.assertNotIn('".git").exists', source)
        # Non-vacuity: the probe pattern is detectable when present.
        mutant = source + '\n_x = (Path(".") / ".git").exists()\n'
        self.assertIn('/ ".git"', mutant)

    def test_sidecar_push_empty_namespace_is_a_valid_remote_census(self) -> None:
        remote = self.bare_remote("empty-sidecar-remote.git")

        self.assertEqual((), push_namespace(self.root, str(remote)))
        self.assertEqual(
            "",
            self.git("for-each-ref", "--format=%(refname)", root=remote),
        )

    def test_sidecar_push_is_idempotent_and_preserves_remote_collision(self) -> None:
        event = self.event("evt-sidecar-push-idempotent")
        published = publish_events(self.root, [event])
        remote = self.bare_remote("push-sidecar-remote.git")

        first = push_namespace(self.root, str(remote))
        second = push_namespace(self.root, str(remote))
        self.assertEqual((published.ref,), first)
        self.assertEqual(first, second)

        collision_object = self.git("rev-parse", "HEAD")
        self.git("push", "-q", str(remote), "HEAD:refs/heads/main")
        self.git("update-ref", published.ref.ref, collision_object, root=remote)
        remote_before = self.git("rev-parse", published.ref.ref, root=remote)
        with self.assertRaisesRegex(SidecarError, "SIDECAR_TRANSACTION_COLLISION"):
            push_namespace(self.root, str(remote))
        self.assertEqual(
            remote_before, self.git("rev-parse", published.ref.ref, root=remote)
        )

    def test_sidecar_push_reports_remote_rejection_without_creating_a_ref(self) -> None:
        event = self.event("evt-sidecar-push-rejected")
        published = publish_events(self.root, [event])
        remote = self.bare_remote("rejected-sidecar-remote.git")
        hook = remote / "hooks" / "pre-receive"
        hook.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        hook.chmod(0o755)

        with self.assertRaisesRegex(SidecarError, "SIDECAR_REMOTE_PUBLISH_FAILED"):
            push_namespace(self.root, str(remote))
        self.assertEqual(
            "",
            self.git(
                "for-each-ref", "--format=%(refname)", published.ref.ref, root=remote
            ),
        )

    def test_sidecar_fetch_refuses_to_replace_an_immutable_local_ref(self) -> None:
        event = self.event("evt-sidecar-fetch-collision")
        published = publish_events(self.root, [event])
        remote = self.bare_remote("fetch-sidecar-remote.git")
        self.git("push", "-q", str(remote), "HEAD:refs/heads/main")
        push_namespace(self.root, str(remote))
        clone = Path(self._temporary.name) / "fetch-collision-clone"
        subprocess.run(["git", "clone", "-q", str(remote), str(clone)], check=True)
        self.assertEqual((), transaction_refs(clone))

        self.git("update-ref", published.ref.ref, "HEAD", root=clone)
        local_before = self.git("rev-parse", published.ref.ref, root=clone)
        with self.assertRaisesRegex(SidecarError, "SIDECAR_TRANSACTION_COLLISION"):
            fetch_namespace(clone, "origin")
        self.assertEqual(
            local_before, self.git("rev-parse", published.ref.ref, root=clone)
        )

    def test_migrate_legacy_preserves_source_bytes_and_uses_one_transaction(
        self,
    ) -> None:
        event = self.event("evt-sidecar-legacy")
        raw_bytes = (
            json.dumps(event, ensure_ascii=False, sort_keys=False, indent=1) + "\n"
        ).encode("utf-8")
        legacy_directory = self.root / ".review-lineage" / "v4" / "events"
        legacy_directory.mkdir(parents=True)
        legacy_file = legacy_directory / (
            event["event_digest"].removeprefix("sha256:") + ".json"
        )
        legacy_file.write_bytes(raw_bytes)

        migrated = migrate_legacy(self.root)
        repeated = migrate_legacy(self.root)

        self.assertTrue(migrated.created)
        self.assertFalse(repeated.created)
        self.assertEqual(migrated.ref, repeated.ref)
        event_path = "events/" + legacy_file.name
        self.assertEqual(
            raw_bytes,
            self.git_bytes("show", f"{migrated.ref.object_id}:{event_path}"),
        )
        self.assertEqual("cutover-pending", sidecar_status(self.root).mode)
        with self.assertRaisesRegex(SidecarError, "SIDECAR_CUTOVER_MARKER_REQUIRED"):
            load_events(self.root)

        self.write_cutover_marker(migrated)

        self.assertEqual("sidecar", sidecar_status(self.root).mode)
        self.assertEqual(
            [event["event_id"]], [item["event_id"] for item in load_events(self.root)]
        )
        self.assertEqual(1, len(transaction_refs(self.root)))

    def test_migration_refuses_a_pending_legacy_recovery_journal(self) -> None:
        """A cutover cannot strand the only recovery description."""

        event = self.event("evt-sidecar-legacy-recovery")
        legacy_directory = self.root / ".review-lineage" / "v4" / "events"
        legacy_directory.mkdir(parents=True)
        legacy_directory.joinpath(
            event["event_digest"].removeprefix("sha256:") + ".json"
        ).write_bytes(json.dumps(event, sort_keys=True).encode("utf-8"))

        for name in (
            ".initialization-recovery.json",
            ".verification-batch-recovery.json",
        ):
            with self.subTest(name=name):
                journal = self.root / ".review-lineage" / "v4" / name
                journal.write_text("{}\n", encoding="utf-8")
                with self.assertRaisesRegex(
                    SidecarError, "SIDECAR_LEGACY_RECOVERY_REQUIRED"
                ):
                    migrate_legacy(self.root)
                self.assertEqual((), transaction_refs(self.root))
                journal.unlink()

    def test_marker_without_a_transaction_ref_fails_closed(self) -> None:
        marker = self.root / CUTOVER_MARKER
        marker.parent.mkdir(parents=True)
        marker.write_text('{"schema":"review-lineage/v4-cutover"}\n', encoding="utf-8")

        self.assertEqual("cutover-broken", sidecar_status(self.root).mode)
        with self.assertRaisesRegex(SidecarError, "SIDECAR_CUTOVER_MISSING"):
            load_events(self.root)

    def test_cutover_marker_mismatch_never_selects_sidecar_history(self) -> None:
        """A structurally valid marker must still bind the exact import."""

        event = self.event("evt-sidecar-marker-mismatch")
        legacy_directory = self.root / ".review-lineage" / "v4" / "events"
        legacy_directory.mkdir(parents=True)
        legacy_directory.joinpath(
            event["event_digest"].removeprefix("sha256:") + ".json"
        ).write_bytes(json.dumps(event, sort_keys=True).encode("utf-8"))
        published = migrate_legacy(self.root)
        marker = self.root / CUTOVER_MARKER
        # Start from the actual current marker writer.  Each subtest changes
        # only the one proof field under test, rather than duplicating either
        # historical marker layout or its JSON serialization contract.
        self.assertTrue(write_storage_cutover_marker(self.root, published))
        canonical_receipt = json.loads(marker.read_text(encoding="utf-8"))

        for field, replacement, error in (
            (
                "transaction_digest",
                "sha256:" + "0" * 64,
                "SIDECAR_CUTOVER_TRANSACTION_MISMATCH",
            ),
            (
                "event_digests",
                ["sha256:" + "f" * 64],
                "SIDECAR_CUTOVER_EVENT_SET_MISMATCH",
            ),
        ):
            with self.subTest(field=field):
                receipt = dict(canonical_receipt)
                receipt[field] = replacement
                marker.write_text(
                    json.dumps(receipt, sort_keys=True) + "\n", encoding="utf-8"
                )
                with self.assertRaisesRegex(SidecarError, error):
                    load_events(self.root)

    def test_clone_with_cutover_marker_requires_explicit_namespace_fetch(self) -> None:
        """A clone must not mistake its branch marker for fetched authority."""

        event = self.event("evt-sidecar-remote")
        legacy_directory = self.root / ".review-lineage" / "v4" / "events"
        legacy_directory.mkdir(parents=True)
        legacy_directory.joinpath(
            event["event_digest"].removeprefix("sha256:") + ".json"
        ).write_bytes(json.dumps(event, sort_keys=True).encode("utf-8"))
        published = migrate_legacy(self.root)
        self.write_cutover_marker(published)
        self.git("add", ".review-lineage")
        self.git("commit", "-qm", "commit cutover marker")
        remote = Path(self._temporary.name) / "remote.git"
        clone = Path(self._temporary.name) / "clone"
        subprocess.run(
            ["git", "init", "--bare", "-q", "--initial-branch=main", str(remote)],
            check=True,
            capture_output=True,
        )
        self.git("branch", "-M", "main")
        self.git("remote", "add", "origin", str(remote))
        self.git("push", "-q", "origin", "main")
        self.git("push", "-q", "origin", f"{published.ref.ref}:{published.ref.ref}")
        subprocess.run(["git", "clone", "-q", str(remote), str(clone)], check=True)

        self.assertEqual((), transaction_refs(clone))
        with self.assertRaisesRegex(SidecarError, "SIDECAR_CUTOVER_MISSING"):
            load_events(clone)
        fetched = fetch_namespace(clone, "origin")

        self.assertEqual((published.ref.ref,), tuple(item.ref for item in fetched))
        self.assertEqual("sidecar", sidecar_status(clone).mode)
        self.assertEqual(
            [event["event_id"]], [item["event_id"] for item in load_events(clone)]
        )

    def test_fresh_git_genesis_publishes_sidecar_without_worktree_dirt(self) -> None:
        """A Git-root born after cutover never creates legacy event files."""

        refs = current_git_ref_set(
            self.root, repo_id="repo-sidecar", component="toolkit"
        )
        head_before = self.git("rev-parse", "HEAD")
        status_before = self.git("status", "--porcelain=v1")

        events = init_ledger(
            self.root,
            project_id="project-sidecar",
            project_key="example/sidecar",
            repo_id="repo-sidecar",
            repo_key="github.com/example/sidecar",
            initial_ref_set=refs,
        )

        self.assertEqual(
            ["project_registered", "repository_registered"],
            [event["event_type"] for event in events],
        )
        self.assertEqual("sidecar", sidecar_status(self.root).mode)
        self.assertFalse((self.root / ".review-lineage" / "v4" / "events").exists())
        self.assertEqual(1, len(transaction_refs(self.root)))
        self.assertEqual(head_before, self.git("rev-parse", "HEAD"))
        self.assertEqual(status_before, self.git("status", "--porcelain=v1"))
        self.assertEqual(
            refs,
            [load_graph(self.root).current_refs[("repo-sidecar", "toolkit")]],
        )

    def test_fresh_git_genesis_refuses_any_legacy_recovery_journal(self) -> None:
        """An empty sidecar must not strand the sole legacy recovery route."""

        refs = current_git_ref_set(
            self.root, repo_id="repo-sidecar", component="toolkit"
        )
        for name, error in (
            (".initialization-recovery.json", "INITIALIZATION_JOURNAL_INVALID"),
            (
                ".verification-batch-recovery.json",
                "VERIFICATION_BATCH_RECOVERY_REQUIRED",
            ),
        ):
            with self.subTest(name=name):
                journal = self.root / ".review-lineage" / "v4" / name
                journal.parent.mkdir(parents=True, exist_ok=True)
                journal.write_text("{}\n", encoding="utf-8")
                with self.assertRaisesRegex(LedgerError, error):
                    init_ledger(
                        self.root,
                        project_id="project-sidecar",
                        project_key="example/sidecar",
                        repo_id="repo-sidecar",
                        repo_key="github.com/example/sidecar",
                        initial_ref_set=refs,
                    )
                self.assertEqual((), transaction_refs(self.root))
                self.assertNotEqual("sidecar", sidecar_status(self.root).mode)
                journal.unlink()

    def test_model_writers_use_the_sidecar_after_legacy_migration(self) -> None:
        """Run and artifact writes must not revive the worktree event log."""

        root, refs = self.legacy_git_ledger()
        legacy_events = sorted(
            (root / ".review-lineage" / "v4" / "events").glob("*.json")
        )
        legacy_names = [path.name for path in legacy_events]
        migrated = migrate_legacy(root)
        marker = self.write_cutover_marker(migrated, root=root)
        self.git("add", str(marker.relative_to(root)), root=root)
        self.git("commit", "-qm", "commit cutover marker", root=root)
        head_before = self.git("rev-parse", "HEAD", root=root)
        status_before = self.git("status", "--porcelain=v1", root=root)

        run = append_event(
            root,
            {
                "event_id": "evt-sidecar-run",
                "event_type": "run_recorded",
                "project": {
                    "project_id": "project-sidecar",
                    "project_key": "example/sidecar",
                },
                "scope": [{"repo_id": "repo-sidecar", "component": "toolkit"}],
                "payload": {
                    "run_id": "run-sidecar",
                    "run_type": "review",
                    "ref_set": refs,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
            },
            graph_heads(root),
        )
        report = Path(self._temporary.name) / "report.md"
        report.write_text("# Sidecar report\n", encoding="utf-8")
        artifact = register_finalized_artifact(
            root,
            {
                "event_id": "evt-sidecar-artifact",
                "event_type": "artifact_registered",
                "project": {
                    "project_id": "project-sidecar",
                    "project_key": "example/sidecar",
                },
                "scope": [{"repo_id": "repo-sidecar", "component": "toolkit"}],
                "payload": {
                    "artifact_id": "art-sidecar",
                    "artifact_type": "review",
                    "document_ref": (
                        "repo:github.com/example/sidecar@"
                        + refs[0]["head"]
                        + ":docs/audits/sidecar.md"
                    ),
                    "content_digest": "sha256:"
                    + hashlib.sha256(report.read_bytes()).hexdigest(),
                    "ref_set": refs,
                    "document_ref_set": refs,
                    "run_id": "run-sidecar",
                    "based_on": [],
                },
            },
            graph_heads(root),
            report,
        )

        self.assertEqual(head_before, self.git("rev-parse", "HEAD", root=root))
        self.assertEqual(status_before, self.git("status", "--porcelain=v1", root=root))
        self.assertEqual(legacy_names, sorted(path.name for path in legacy_events))
        self.assertEqual(
            {"evt-sidecar-run", "evt-sidecar-artifact"},
            {run["event_id"], artifact["event_id"]},
        )
        self.assertIn("art-sidecar", load_graph(root).artifacts)

    def test_generic_writers_cannot_settle_a_document_commit(self) -> None:
        """Only ``finalize_pipeline_artifact`` may advance a document's refs."""

        refs = current_git_ref_set(
            self.root, repo_id="repo-sidecar", component="toolkit"
        )
        init_ledger(
            self.root,
            project_id="project-sidecar",
            project_key="example/sidecar",
            repo_id="repo-sidecar",
            repo_key="github.com/example/sidecar",
            initial_ref_set=refs,
        )
        heads_before = graph_heads(self.root)
        refs_before = load_graph(self.root).current_refs.copy()
        event = {
            "event_id": "evt-sidecar-forbidden-settlement",
            "event_type": "integration_recorded",
            "project": {
                "project_id": "project-sidecar",
                "project_key": "example/sidecar",
            },
            "scope": [{"repo_id": "repo-sidecar", "component": "toolkit"}],
            "payload": {
                "operation": "pipeline_settlement",
                "expected_head_set": refs,
                "attempt_ids": [],
                "attempt_source_ref_sets": [],
                "case_ids": [],
            },
        }
        for writer in (append_event, append_lifecycle_event):
            with (
                self.subTest(writer=writer.__name__),
                self.assertRaisesRegex(
                    GraphError, "PIPELINE_SETTLEMENT_REQUIRES_DEDICATED_WRITER"
                ),
            ):
                writer(self.root, event, heads_before)

        self.assertEqual(heads_before, graph_heads(self.root))
        self.assertEqual(refs_before, load_graph(self.root).current_refs)

    def test_document_run_artifact_and_settlement_share_one_transaction(self) -> None:
        """The finalisation writer must not leave an observable half-receipt."""

        final = b"# Atomic final\n"
        invocation_id = "sidecar-document-finalisation-20260801"
        refs, document_refs = self.prepare_document_finalisation(
            final=final, invocation_id=invocation_id
        )
        run_event, artifact_event, settlement_event = self.finalisation_events(
            refs=refs,
            document_refs=document_refs,
            final=final,
            suffix="atomic",
        )
        transactions_before = len(transaction_refs(self.root))
        expected_heads = graph_heads(self.root)
        head_after_commit = self.git("rev-parse", "HEAD")
        status_after_commit = self.git("status", "--porcelain=v1")

        finalised = finalize_pipeline_artifact(
            self.root,
            run_event=run_event,
            artifact_event=artifact_event,
            settlement_event=settlement_event,
            expected_heads=expected_heads,
            artifact_file=self.root / "docs" / "report.md",
            invocation_id=invocation_id,
        )

        self.assertEqual(3, len(finalised["events"]))
        self.assertEqual(transactions_before + 1, len(transaction_refs(self.root)))
        self.assertEqual(head_after_commit, self.git("rev-parse", "HEAD"))
        self.assertEqual(status_after_commit, self.git("status", "--porcelain=v1"))
        graph = load_graph(self.root)
        self.assertIn("run-sidecar-document-atomic", graph.runs)
        self.assertEqual(
            document_refs,
            graph.artifacts["art-sidecar-document-atomic"]["document_ref_set"],
        )
        self.assertEqual(
            document_refs[0], graph.current_refs[("repo-sidecar", "toolkit")]
        )

    def test_finalizer_refuses_an_artifact_outside_its_proven_binding(self) -> None:
        """A settled report path cannot be swapped for a second local document."""

        final = b"# Bound final\n"
        invocation_id = "sidecar-document-binding-mismatch-20260801"
        refs, document_refs = self.prepare_document_finalisation(
            final=final, invocation_id=invocation_id
        )
        run_event, artifact_event, settlement_event = self.finalisation_events(
            refs=refs,
            document_refs=document_refs,
            final=final,
            suffix="binding-mismatch",
            document_path="docs/unbound.md",
        )
        heads_before = graph_heads(self.root)
        transactions_before = len(transaction_refs(self.root))

        with self.assertRaisesRegex(
            GraphError, "PIPELINE_FINALIZATION_DOCUMENT_BINDING_MISMATCH"
        ):
            finalize_pipeline_artifact(
                self.root,
                run_event=run_event,
                artifact_event=artifact_event,
                settlement_event=settlement_event,
                expected_heads=heads_before,
                artifact_file=self.root / "docs" / "report.md",
                invocation_id=invocation_id,
            )

        self.assertEqual(heads_before, graph_heads(self.root))
        self.assertEqual(transactions_before, len(transaction_refs(self.root)))
        self.assertEqual(
            refs[0], load_graph(self.root).current_refs[("repo-sidecar", "toolkit")]
        )

    def test_finalizer_retries_after_atomic_publication_without_a_second_move(
        self,
    ) -> None:
        """A crash after publication is idempotent for the same invocation."""

        final = b"# Retry final\n"
        invocation_id = "sidecar-document-retry-20260801"
        refs, document_refs = self.prepare_document_finalisation(
            final=final, invocation_id=invocation_id
        )
        run_event, artifact_event, settlement_event = self.finalisation_events(
            refs=refs,
            document_refs=document_refs,
            final=final,
            suffix="retry",
        )
        expected_heads = graph_heads(self.root)
        first = finalize_pipeline_artifact(
            self.root,
            run_event=run_event,
            artifact_event=artifact_event,
            settlement_event=settlement_event,
            expected_heads=expected_heads,
            artifact_file=self.root / "docs" / "report.md",
            invocation_id=invocation_id,
        )
        transactions_after_first = len(transaction_refs(self.root))

        retry = finalize_pipeline_artifact(
            self.root,
            run_event=run_event,
            artifact_event=artifact_event,
            settlement_event=settlement_event,
            expected_heads=expected_heads,
            artifact_file=self.root / "docs" / "report.md",
            invocation_id=invocation_id,
        )

        self.assertFalse(first["recovered"])
        self.assertTrue(retry["recovered"])
        self.assertEqual(first["events"], retry["events"])
        self.assertIsNone(retry["receipt"])
        self.assertEqual(transactions_after_first, len(transaction_refs(self.root)))
        self.assertEqual(
            document_refs[0],
            load_graph(self.root).current_refs[("repo-sidecar", "toolkit")],
        )

    def test_finalizer_recovers_after_publish_failure_before_the_sidecar_ref(
        self,
    ) -> None:
        """A committed document plus durable intent retries after an invisible append."""

        final = b"# Retry before publish\n"
        invocation_id = "sidecar-document-before-publish-retry-20260801"
        refs, document_refs = self.prepare_document_finalisation(
            final=final, invocation_id=invocation_id
        )
        run_event, artifact_event, settlement_event = self.finalisation_events(
            refs=refs,
            document_refs=document_refs,
            final=final,
            suffix="before-publish-retry",
        )
        expected_heads = graph_heads(self.root)
        transactions_before = len(transaction_refs(self.root))

        with (
            patch(
                "lineage.model.publish_sidecar_events",
                side_effect=SidecarError("SIDECAR_UPDATE_REF_FAILED"),
            ),
            self.assertRaisesRegex(LedgerError, "SIDECAR_UPDATE_REF_FAILED"),
        ):
            finalize_pipeline_artifact(
                self.root,
                run_event=run_event,
                artifact_event=artifact_event,
                settlement_event=settlement_event,
                expected_heads=expected_heads,
                artifact_file=self.root / "docs" / "report.md",
                invocation_id=invocation_id,
            )

        self.assertEqual(expected_heads, graph_heads(self.root))
        self.assertEqual(transactions_before, len(transaction_refs(self.root)))
        retry = finalize_pipeline_artifact(
            self.root,
            run_event=run_event,
            artifact_event=artifact_event,
            settlement_event=settlement_event,
            expected_heads=expected_heads,
            artifact_file=self.root / "docs" / "report.md",
            invocation_id=invocation_id,
        )

        self.assertFalse(retry["recovered"])
        self.assertEqual(transactions_before + 1, len(transaction_refs(self.root)))
        self.assertEqual(
            document_refs[0],
            load_graph(self.root).current_refs[("repo-sidecar", "toolkit")],
        )

    def test_verification_finalizer_retries_only_the_published_chain(self) -> None:
        """A post-publication retry is read-only for the exact same batch."""

        inputs = self.verification_finalisation_inputs(suffix="retry")
        document_refs = inputs.pop("document_refs")
        first = finalize_pipeline_verification_batch(self.root, **inputs)
        transactions_after_first = len(transaction_refs(self.root))

        retry = finalize_pipeline_verification_batch(self.root, **inputs)

        self.assertFalse(first["recovered"])
        self.assertTrue(retry["recovered"])
        self.assertEqual(first["events"], retry["events"])
        self.assertIsNone(retry["receipt"])
        self.assertEqual(transactions_after_first, len(transaction_refs(self.root)))
        self.assertEqual(
            document_refs[0],
            load_graph(self.root).current_refs[("repo-sidecar", "toolkit")],
        )

    def test_verification_finalizer_rejects_a_modified_retry_chain(self) -> None:
        """Matching IDs do not turn a changed verification into a retry."""

        inputs = self.verification_finalisation_inputs(suffix="conflict")
        inputs.pop("document_refs")
        finalize_pipeline_verification_batch(self.root, **inputs)
        transactions_after_first = len(transaction_refs(self.root))
        inputs["observation_events"][0]["payload"]["status"] = "persists"

        with self.assertRaisesRegex(
            LedgerError, "PIPELINE_VERIFICATION_FINALIZATION_RECOVERY_CONFLICT"
        ):
            finalize_pipeline_verification_batch(self.root, **inputs)

        self.assertEqual(transactions_after_first, len(transaction_refs(self.root)))


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
