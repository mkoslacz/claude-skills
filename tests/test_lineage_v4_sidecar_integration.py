"""End-to-end sidecar storage DoD across remotes, CAS and worktrees.

These tests deliberately do not share the unit-fixture helpers in
``test_lineage_v4_sidecar_storage``.  Each scenario owns a real temporary Git
repository so the storage boundary is exercised through a branch, a bare
remote, a clean clone, and linked worktrees rather than by inspecting a local
implementation detail.
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import Any

from lineage.digests import file_digest
from lineage.git_head import current_git_ref_set
from lineage.linter import lint
from lineage.model import (
    append_lifecycle_event,
    finalize_pipeline_artifact,
    graph_heads,
    init_ledger,
    load_graph,
    prepare_pipeline_settlement,
    register_finalized_artifact,
)
from lineage.schema import LedgerError, StaleGraphHead
from lineage.storage import (
    CUTOVER_MARKER,
    fetch_namespace,
    git_common_dir,
    grant_sidecar_write_handoff,
    migrate_legacy,
    push_namespace,
    reclaim_sidecar_write_handoff,
    sidecar_status,
    transaction_refs,
    write_cutover_marker as write_storage_cutover_marker,
)


@unittest.skipUnless(shutil.which("git"), "sidecar integration needs local Git")
class LineageV4SidecarIntegrationTests(unittest.TestCase):
    """Exercise the boundaries that are invisible to in-process unit tests."""

    project_id = "project-sidecar-dod"
    project_key = "example/sidecar-dod"
    repo_id = "repo-sidecar-dod"
    repo_key = "github.com/example/sidecar-dod"
    component = "toolkit"

    def setUp(self) -> None:
        self._temporary = tempfile.TemporaryDirectory(prefix="lineage-sidecar-dod-")
        self.addCleanup(self._temporary.cleanup)
        self.root = Path(self._temporary.name) / "source"
        self.root.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "lineage-sidecar-dod")
        self.git("config", "user.email", "lineage-sidecar-dod@example.invalid")
        self.git("config", "core.autocrlf", "false")
        (self.root / "README.md").write_bytes(b"# Sidecar integration\n")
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

    def commit(self, root: Path, message: str) -> None:
        self.git("add", "-A", root=root)
        self.git("commit", "-qm", message, root=root)

    def refs(self, root: Path) -> list[dict[str, str]]:
        return current_git_ref_set(root, repo_id=self.repo_id, component=self.component)

    def project(self) -> dict[str, str]:
        return {"project_id": self.project_id, "project_key": self.project_key}

    def scope(self) -> list[dict[str, str]]:
        return [{"repo_id": self.repo_id, "component": self.component}]

    def init_sidecar(self, root: Path) -> list[dict[str, str]]:
        refs = self.refs(root)
        init_ledger(
            root,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            initial_ref_set=refs,
        )
        self.assertEqual("sidecar", sidecar_status(root).mode)
        return refs

    def run_event(
        self,
        *,
        event_id: str,
        run_id: str,
        refs: list[dict[str, str]],
    ) -> dict[str, Any]:
        return {
            "event_id": event_id,
            "event_type": "run_recorded",
            "project": self.project(),
            "scope": self.scope(),
            "payload": {
                "run_id": run_id,
                "run_type": "implementation",
                "ref_set": refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
        }

    def write_cutover_marker(self, root: Path, published: Any) -> Path:
        marker = root / CUTOVER_MARKER
        self.assertTrue(write_storage_cutover_marker(root, published))
        return marker

    @staticmethod
    def legacy_event_bytes(root: Path) -> dict[str, bytes]:
        directory = root / ".review-lineage" / "v4" / "events"
        return {
            path.name: path.read_bytes() for path in sorted(directory.glob("*.json"))
        }

    def make_full_legacy_graph(self) -> tuple[Path, list[dict[str, str]], Path]:
        """Create an actual pre-cutover graph before its directory is Git."""

        root = Path(self._temporary.name) / "legacy"
        root.mkdir()
        refs = [
            {
                "repo_id": self.repo_id,
                "component": self.component,
                "head": "git:" + "a" * 40,
                "tree": "git-tree:" + "b" * 40,
                "content_digest": "sha256:" + "c" * 64,
            }
        ]
        report = root / "docs" / "legacy-report.md"
        report.parent.mkdir(parents=True)
        report.write_bytes(b"# Legacy sidecar report\n\nExact bytes matter.\n")

        # The root is intentionally not a Git checkout yet: this makes these
        # files an authentic old-format ledger rather than a fresh sidecar
        # genesis.  The subsequent commit gives the remote/clone a real branch.
        init_ledger(
            root,
            project_id=self.project_id,
            project_key=self.project_key,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            initial_ref_set=refs,
        )
        run = append_lifecycle_event(
            root,
            self.run_event(
                event_id="evt-legacy-dod-run",
                run_id="run-legacy-dod",
                refs=refs,
            ),
            graph_heads(root),
        )
        register_finalized_artifact(
            root,
            {
                "event_id": "evt-legacy-dod-artifact",
                "event_type": "artifact_registered",
                "project": self.project(),
                "scope": self.scope(),
                "payload": {
                    "artifact_id": "art-legacy-dod",
                    "artifact_type": "implementation_report",
                    "document_ref": (
                        f"repo:{self.repo_key}@{refs[0]['head']}:docs/legacy-report.md"
                    ),
                    "content_digest": file_digest(report),
                    "ref_set": refs,
                    "document_ref_set": refs,
                    "run_id": "run-legacy-dod",
                    "based_on": [],
                },
            },
            [run["event_id"]],
            report,
        )
        self.assertEqual(4, len(load_graph(root).events))

        # These attributes are part of the migration fixture, not a test
        # workaround: event and artifact bytes are digest authority and must
        # survive a clone whose user enables CRLF conversion.
        (root / ".gitattributes").write_text(
            ".review-lineage/v4/events/*.json -text\ndocs/legacy-report.md -text\n",
            encoding="utf-8",
        )
        (root / "README.md").write_text("# Legacy graph\n", encoding="utf-8")
        self.git("init", "-q", root=root)
        self.git("config", "user.name", "lineage-sidecar-dod", root=root)
        self.git(
            "config", "user.email", "lineage-sidecar-dod@example.invalid", root=root
        )
        self.git("config", "core.autocrlf", "false", root=root)
        self.commit(root, "commit full legacy graph")
        return root, refs, report

    def test_full_legacy_migration_survives_autocrlf_clone_and_explicit_fetch(
        self,
    ) -> None:
        """A sidecar remote is fetched explicitly and replays the same graph."""

        legacy, refs, report = self.make_full_legacy_graph()
        raw_events = self.legacy_event_bytes(legacy)
        self.assertEqual(4, len(raw_events))
        self.assertEqual("legacy", sidecar_status(legacy).mode)

        published = migrate_legacy(legacy)
        marker = self.write_cutover_marker(legacy, published)
        self.git("add", str(marker.relative_to(legacy)), root=legacy)
        self.git("commit", "-qm", "commit sidecar cutover marker", root=legacy)
        self.assertEqual("sidecar", sidecar_status(legacy).mode)
        source_graph = load_graph(legacy)
        self.assertEqual("complete", lint(legacy)["status"])

        remote = Path(self._temporary.name) / "sidecar-remote.git"
        clone = Path(self._temporary.name) / "sidecar-clone"
        subprocess.run(
            ["git", "init", "--bare", "-q", "--initial-branch=main", str(remote)],
            check=True,
            capture_output=True,
        )
        self.git("branch", "-M", "main", root=legacy)
        self.git("remote", "add", "origin", str(remote), root=legacy)
        # A regular branch push and the immutable sidecar namespace are
        # intentionally independent transports.
        self.git("push", "-q", "origin", "main", root=legacy)
        pushed = push_namespace(legacy, "origin")
        self.assertEqual((published.ref.ref,), tuple(item.ref for item in pushed))

        # Configure autocrlf before the first checkout, so this is a real
        # portability test rather than a post-checkout config assertion.
        subprocess.run(
            ["git", "clone", "-q", "--no-checkout", str(remote), str(clone)],
            check=True,
            capture_output=True,
        )
        self.git("config", "core.autocrlf", "true", root=clone)
        self.git("checkout", "-q", "main", root=clone)
        self.assertEqual((), transaction_refs(clone))
        self.assertEqual(raw_events, self.legacy_event_bytes(clone))

        fetched = fetch_namespace(clone, "origin")
        self.assertEqual((published.ref.ref,), tuple(item.ref for item in fetched))
        self.assertEqual("sidecar", sidecar_status(clone).mode)
        clone_graph = load_graph(clone)
        clone_lint = lint(clone)

        self.assertEqual("complete", clone_lint["status"])
        self.assertEqual(source_graph.heads, clone_graph.heads)
        self.assertEqual(source_graph.current_refs, clone_graph.current_refs)
        self.assertEqual(
            refs, [clone_graph.current_refs[(self.repo_id, self.component)]]
        )
        self.assertEqual(
            source_graph.artifacts["art-legacy-dod"]["content_digest"],
            clone_graph.artifacts["art-legacy-dod"]["content_digest"],
        )
        self.assertEqual(
            source_graph.artifacts["art-legacy-dod"]["document_ref"],
            clone_graph.artifacts["art-legacy-dod"]["document_ref"],
        )
        self.assertEqual(
            file_digest(report), file_digest(clone / "docs/legacy-report.md")
        )
        self.assertEqual("", self.git("status", "--porcelain=v1", root=clone))

    def test_continuity_circuit_matrix_is_repeatable(self) -> None:
        """The continuity-circuit acceptance rows as one repeatable control.

        Encodes the one-shot ``/private/tmp`` driver's core rows so the whole
        circuit can be re-run from the repository: a local append leaves the
        tree clean, a bare-remote publication and a clean clone reconstruct the
        identical frontier, a nested root resolves the same plane, and an
        external movement moves no graph head and stays visible as movement.
        """

        from lineage.model import append_lifecycle_event

        refs = self.init_sidecar(self.root)
        frontier = graph_heads(self.root)

        # Row: local append — tree stays clean, frontier advances, lint complete.
        appended = append_lifecycle_event(
            self.root,
            self.run_event(
                event_id="evt-circuit-append", run_id="run-circuit-append", refs=refs
            ),
            frontier,
        )
        self.assertEqual("", self.git("status", "--porcelain"))
        after_append = graph_heads(self.root)
        self.assertNotEqual(frontier, after_append)
        self.assertEqual("complete", lint(self.root)["status"])

        # Row: bare-remote publication — every transaction ref arrives.
        remote = Path(self._temporary.name) / "circuit-origin.git"
        subprocess.run(
            ["git", "init", "--bare", "-q", str(remote)],
            check=True,
            capture_output=True,
        )
        self.git("remote", "add", "origin", str(remote))
        push_namespace(self.root, "origin")
        local_refs = self.git(
            "for-each-ref", "refs/review-lineage/v4/transactions/"
        ).splitlines()
        remote_refs = self.git(
            "ls-remote", "origin", "refs/review-lineage/v4/transactions/*"
        ).splitlines()
        self.assertEqual(len(local_refs), len(remote_refs))

        # Row: clean-clone reconstruction — empty before fetch, identical after.
        self.git("push", "-q", "origin", "HEAD:refs/heads/main")
        clone = Path(self._temporary.name) / "circuit-clone"
        subprocess.run(
            ["git", "clone", "-q", str(remote), str(clone)],
            check=True,
            capture_output=True,
        )
        self.assertEqual((), transaction_refs(clone))
        fetch_namespace(clone, "origin")
        self.assertEqual(after_append, graph_heads(clone))
        self.assertEqual("complete", lint(clone)["status"])

        # Row: nested root — same plane, same frontier, no second ledger.
        nested = self.root / "nested" / "checkout"
        nested.mkdir(parents=True)
        self.assertEqual(after_append, graph_heads(nested))

        # Row: external movement negative — a git commit outside the pipeline
        # moves no graph head, breaks nothing, and stays visible as movement.
        (self.root / "external.md").write_bytes(b"external movement\n")
        self.commit(self.root, "external movement")
        self.assertEqual(after_append, graph_heads(self.root))
        self.assertEqual("complete", lint(self.root)["status"])
        moved = self.refs(self.root)
        self.assertNotEqual(refs[0]["head"], moved[0]["head"])

    def test_two_independent_writers_at_one_frontier_use_real_cas(self) -> None:
        """Authorization precedes the existing CAS refusal for linked worktrees."""

        refs = self.init_sidecar(self.root)
        frontier = graph_heads(self.root)
        first = Path(self._temporary.name) / "writer-one"
        second = Path(self._temporary.name) / "writer-two"
        self.git(
            "worktree", "add", "-q", "-b", "sidecar-writer-one", str(first), "HEAD"
        )
        self.git(
            "worktree", "add", "-q", "-b", "sidecar-writer-two", str(second), "HEAD"
        )
        self.addCleanup(self._remove_worktree, second)
        self.addCleanup(self._remove_worktree, first)

        with self.assertRaisesRegex(
            LedgerError, "SIDECAR_WRITE_PRIMARY_OWNER_REQUIRED"
        ):
            append_lifecycle_event(
                second,
                self.run_event(
                    event_id="evt-sidecar-unowned-writer",
                    run_id="run-sidecar-unowned-writer",
                    refs=refs,
                ),
                frontier,
            )

        handoff = grant_sidecar_write_handoff(self.root, first)
        self.assertEqual(first.resolve(), handoff.writer_worktree)
        accepted = append_lifecycle_event(
            first,
            self.run_event(
                event_id="evt-sidecar-cas-winner",
                run_id="run-sidecar-cas-winner",
                refs=refs,
            ),
            frontier,
        )
        with self.assertRaisesRegex(LedgerError, "SIDECAR_WRITE_HANDOFF_UNAUTHORIZED"):
            append_lifecycle_event(
                second,
                self.run_event(
                    event_id="evt-sidecar-not-owner",
                    run_id="run-sidecar-not-owner",
                    refs=refs,
                ),
                graph_heads(self.root),
            )

        self.assertTrue(reclaim_sidecar_write_handoff(self.root))
        grant_sidecar_write_handoff(self.root, second)
        with self.assertRaisesRegex(StaleGraphHead, r"^STALE_GRAPH_HEAD:"):
            append_lifecycle_event(
                second,
                self.run_event(
                    event_id="evt-sidecar-cas-loser",
                    run_id="run-sidecar-cas-loser",
                    refs=refs,
                ),
                frontier,
            )

        self.assertEqual((accepted["event_id"],), graph_heads(self.root))
        graph = load_graph(self.root)
        self.assertIn(accepted["event_id"], graph.events)
        self.assertNotIn("evt-sidecar-cas-loser", graph.events)
        self.assertEqual(1, len(graph.heads))
        self.assertEqual("complete", lint(self.root)["status"])
        self.assertEqual("", self.git("status", "--porcelain=v1", root=first))
        self.assertEqual("", self.git("status", "--porcelain=v1", root=second))

    def test_bounded_handoff_refuses_displaced_linked_and_primary_heads(self) -> None:
        """A head move is a recovery condition, never a delegated write."""

        refs = self.init_sidecar(self.root)
        frontier = graph_heads(self.root)
        linked = Path(self._temporary.name) / "displaced-writer"
        self.git(
            "worktree",
            "add",
            "-q",
            "-b",
            "sidecar-displaced-writer",
            str(linked),
            "HEAD",
        )
        self.addCleanup(self._remove_worktree, linked)

        grant_sidecar_write_handoff(self.root, linked)
        (linked / "linked-change.md").write_text("linked\n", encoding="utf-8")
        self.git("add", "linked-change.md", root=linked)
        self.git("commit", "-qm", "move linked writer", root=linked)
        with self.assertRaisesRegex(LedgerError, "SIDECAR_WRITE_HANDOFF_DISPLACED"):
            append_lifecycle_event(
                linked,
                self.run_event(
                    event_id="evt-sidecar-displaced-linked",
                    run_id="run-sidecar-displaced-linked",
                    refs=refs,
                ),
                frontier,
            )

        self.assertTrue(reclaim_sidecar_write_handoff(self.root))
        grant_sidecar_write_handoff(self.root, linked)
        (self.root / "primary-change.md").write_text("primary\n", encoding="utf-8")
        self.git("add", "primary-change.md")
        self.git("commit", "-qm", "move primary owner")
        with self.assertRaisesRegex(LedgerError, "SIDECAR_WRITE_HANDOFF_DISPLACED"):
            append_lifecycle_event(
                linked,
                self.run_event(
                    event_id="evt-sidecar-displaced-primary",
                    run_id="run-sidecar-displaced-primary",
                    refs=refs,
                ),
                frontier,
            )
        self.assertEqual(frontier, graph_heads(self.root))

    def test_linked_worktree_append_and_finalizer_share_clean_sidecar_frontier(
        self,
    ) -> None:
        """A linked checkout may settle its report without dirtying either tree."""

        refs = self.init_sidecar(self.root)
        root_head_before = self.git("rev-parse", "HEAD")
        linked = Path(self._temporary.name) / "linked-finalizer"
        self.git(
            "worktree",
            "add",
            "-q",
            "-b",
            "sidecar-linked-finalizer",
            str(linked),
            "HEAD",
        )
        self.addCleanup(self._remove_worktree, linked)
        self.assertEqual(git_common_dir(self.root), git_common_dir(linked))
        grant_sidecar_write_handoff(self.root, linked)

        appended = append_lifecycle_event(
            linked,
            self.run_event(
                event_id="evt-sidecar-linked-append",
                run_id="run-sidecar-linked-append",
                refs=refs,
            ),
            graph_heads(linked),
        )
        self.assertTrue(reclaim_sidecar_write_handoff(self.root))
        final = b"# Linked finalization\n\nPublished through the common sidecar.\n"
        report = linked / "docs" / "linked-finalization.md"
        report.parent.mkdir(parents=True)
        report.write_bytes(final)
        invocation_id = "inv-sidecar-linked-finalizer-20260801"
        prepare_pipeline_settlement(
            linked,
            invocation_id=invocation_id,
            expected_ref_set=refs,
            allowed_paths=["docs/linked-finalization.md"],
            document_bindings=[
                {"path": "docs/linked-finalization.md", "digest": file_digest(report)}
            ],
        )
        self.git("add", "docs/linked-finalization.md", root=linked)
        self.git("commit", "-qm", "commit linked finalization", root=linked)
        document_refs = self.refs(linked)

        finalization = {
            "run_event": self.run_event(
                event_id="evt-sidecar-linked-finalizer-run",
                run_id="run-sidecar-linked-finalizer",
                refs=refs,
            ),
            "artifact_event": {
                "event_id": "evt-sidecar-linked-finalizer-artifact",
                "event_type": "artifact_registered",
                "project": self.project(),
                "scope": self.scope(),
                "payload": {
                    "artifact_id": "art-sidecar-linked-finalizer",
                    "artifact_type": "implementation_report",
                    "document_ref": (
                        f"repo:{self.repo_key}@{document_refs[0]['head']}:"
                        "docs/linked-finalization.md"
                    ),
                    "content_digest": file_digest(report),
                    "ref_set": refs,
                    "document_ref_set": document_refs,
                    "run_id": "run-sidecar-linked-finalizer",
                    "based_on": [],
                },
            },
            "settlement_event": {
                "event_id": "evt-sidecar-linked-finalizer-settlement",
                "event_type": "integration_recorded",
                "project": self.project(),
                "scope": self.scope(),
                "payload": {
                    "operation": "pipeline_settlement",
                    "expected_head_set": refs,
                    "attempt_ids": [],
                    "attempt_source_ref_sets": [],
                    "case_ids": [],
                },
            },
            "expected_heads": [appended["event_id"]],
            "artifact_file": report,
            "invocation_id": invocation_id,
        }
        with self.assertRaisesRegex(
            LedgerError, "SIDECAR_WRITE_PRIMARY_OWNER_REQUIRED"
        ):
            finalize_pipeline_artifact(linked, **finalization)
        grant_sidecar_write_handoff(self.root, linked)
        result = finalize_pipeline_artifact(linked, **finalization)

        settlement_id = result["events"][-1]["event_id"]
        self.assertEqual((settlement_id,), graph_heads(self.root))
        self.assertEqual(graph_heads(self.root), graph_heads(linked))
        self.assertEqual(root_head_before, self.git("rev-parse", "HEAD"))
        self.assertEqual("", self.git("status", "--porcelain=v1", root=self.root))
        self.assertEqual("", self.git("status", "--porcelain=v1", root=linked))
        self.assertEqual("complete", lint(linked)["status"])
        root_graph = load_graph(self.root)
        self.assertEqual(
            document_refs,
            [root_graph.current_refs[(self.repo_id, self.component)]],
        )
        self.assertEqual(
            file_digest(report),
            root_graph.artifacts["art-sidecar-linked-finalizer"]["content_digest"],
        )

    def _remove_worktree(self, path: Path) -> None:
        if path.exists():
            self.git("worktree", "remove", "--force", str(path))


if __name__ == "__main__":  # pragma: no cover - unittest module entrypoint
    unittest.main()
