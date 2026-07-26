"""Tests for the fail-closed bootstrap and detached artifact proof contract."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from lineage import GraphError, LedgerError, create_snapshot, load_graph
from lineage.model import (
    append_event,
    graph_heads,
    init_ledger,
    initialization_transaction_path,
    register_finalized_artifact,
    verify_finalized_artifact,
)
from lineage.snapshot import file_digest, verify_snapshot


class LineageV4BootstrapTests(unittest.TestCase):
    repo_id = "repo-bootstrap"
    repo_key = "github.com/example/bootstrap"
    component = "toolkit"

    def make_repository(self) -> tuple[tempfile.TemporaryDirectory[str], Path]:
        temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-bootstrap-")
        root = Path(temporary.name)
        (root / "src").mkdir()
        (root / "src" / "module.py").write_text("value = 1\n", encoding="utf-8")
        (root / "README.md").write_text("snapshot fixture\n", encoding="utf-8")
        (root / ".git").mkdir()
        (root / ".git" / "ignored-state").write_text("not source\n", encoding="utf-8")
        return temporary, root

    def snapshot(self, root: Path) -> dict[str, object]:
        return create_snapshot(
            root,
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            component=self.component,
        )

    def test_snapshot_is_deterministic_and_detects_every_in_scope_change(self) -> None:
        temporary, root = self.make_repository()
        self.addCleanup(temporary.cleanup)
        first = self.snapshot(root)
        second = self.snapshot(root)
        self.assertEqual(first, second)
        self.assertEqual("complete", verify_snapshot(root, first)["status"])

        mutations = {
            "bytes": lambda: (root / "src" / "module.py").write_text("value = 2\n", encoding="utf-8"),
            "extra": lambda: (root / "src" / "extra.py").write_text("extra = True\n", encoding="utf-8"),
            "missing": lambda: (root / "README.md").unlink(),
        }
        if hasattr(os, "symlink"):
            (root / "link").symlink_to("README.md")
            symlink_manifest = self.snapshot(root)
            (root / "link").unlink()
            (root / "link").symlink_to("src/module.py")
            self.assertIn("SNAPSHOT_CHANGED:link", verify_snapshot(root, symlink_manifest)["reasons"])
            (root / "link").unlink()
        for label, mutate in mutations.items():
            with self.subTest(label=label):
                fresh_temporary, fresh_root = self.make_repository()
                self.addCleanup(fresh_temporary.cleanup)
                manifest = self.snapshot(fresh_root)
                if label == "bytes":
                    (fresh_root / "src" / "module.py").write_text("value = 2\n", encoding="utf-8")
                elif label == "extra":
                    (fresh_root / "src" / "extra.py").write_text("extra = True\n", encoding="utf-8")
                else:
                    (fresh_root / "README.md").unlink()
                result = verify_snapshot(fresh_root, manifest)
                self.assertEqual("invalid", result["status"])
        executable_temporary, executable_root = self.make_repository()
        self.addCleanup(executable_temporary.cleanup)
        executable_manifest = self.snapshot(executable_root)
        module = executable_root / "src" / "module.py"
        module.chmod(module.stat().st_mode | 0o111)
        self.assertIn("SNAPSHOT_CHANGED:src/module.py", verify_snapshot(executable_root, executable_manifest)["reasons"])

    def test_initialization_is_recoverable_without_genesis_fallback(self) -> None:
        temporary, root = self.make_repository()
        self.addCleanup(temporary.cleanup)
        refs = self.snapshot(root)["ref_set"]
        assert isinstance(refs, list)
        from lineage import model

        real_write = model._write_event_file
        calls = 0

        def fail_after_first(directory: Path, event: dict[str, object]) -> Path:
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("injected crash boundary")
            return real_write(directory, event)

        with patch("lineage.model._write_event_file", side_effect=fail_after_first):
            with self.assertRaises(OSError):
                init_ledger(
                    root,
                    project_id="project-bootstrap",
                    project_key="example/bootstrap",
                    repo_id=self.repo_id,
                    repo_key=self.repo_key,
                    initial_ref_set=refs,
                )
        self.assertTrue(initialization_transaction_path(root).exists())
        with self.assertRaisesRegex(LedgerError, "RECOVERY_REQUIRED"):
            load_graph(root)
        with self.assertRaisesRegex(LedgerError, "RECOVERY_REQUIRED"):
            graph_heads(root)

        project_event, repository_event = init_ledger(
            root,
            project_id="project-bootstrap",
            project_key="example/bootstrap",
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            initial_ref_set=refs,
        )
        self.assertFalse(initialization_transaction_path(root).exists())
        graph = load_graph(root)
        self.assertEqual((repository_event["event_id"],), graph.heads)
        self.assertIn(project_event["event_id"], graph.events)

    def test_artifact_registration_is_bound_to_final_bytes_and_detects_tampering(self) -> None:
        temporary, root = self.make_repository()
        self.addCleanup(temporary.cleanup)
        snapshot = self.snapshot(root)
        refs = snapshot["ref_set"]
        assert isinstance(refs, list)
        init_ledger(
            root,
            project_id="project-artifact",
            project_key="example/artifact",
            repo_id=self.repo_id,
            repo_key=self.repo_key,
            initial_ref_set=refs,
        )
        append_event(
            root,
            {
                "event_id": "evt-run-final-artifact",
                "event_type": "run_recorded",
                "project": {"project_id": "project-artifact", "project_key": "example/artifact"},
                "scope": [{"repo_id": self.repo_id, "component": self.component}],
                "payload": {
                    "run_id": "run-final-artifact",
                    "run_type": "review",
                    "ref_set": refs,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
            },
            graph_heads(root),
        )
        report = root / "final-report.md"
        report.write_text("# Final report\n\nImmutable review bytes.\n", encoding="utf-8")
        event = {
            "event_id": "evt-artifact-final-bytes",
            "event_type": "artifact_registered",
            "project": {"project_id": "project-artifact", "project_key": "example/artifact"},
            "scope": [{"repo_id": self.repo_id, "component": self.component}],
            "payload": {
                "artifact_id": "artifact-final-bytes",
                "artifact_type": "review",
                "document_ref": f"repo:{self.repo_key}@{snapshot['snapshot_digest']}:docs/audits/final-report.md",
                "content_digest": file_digest(report),
                "ref_set": refs,
                "run_id": "run-final-artifact",
                "based_on": [],
            },
        }
        register_finalized_artifact(root, event, graph_heads(root), report)
        self.assertEqual("complete", verify_finalized_artifact(root, "artifact-final-bytes", report)["status"])
        report.write_text("# Final report\n\nTampered.\n", encoding="utf-8")
        self.assertEqual("invalid", verify_finalized_artifact(root, "artifact-final-bytes", report)["status"])

        malformed = {**event, "event_id": "evt-artifact-wrong-bytes", "payload": {**event["payload"], "artifact_id": "artifact-wrong-bytes", "content_digest": "sha256:" + "0" * 64}}
        before = graph_heads(root)
        with self.assertRaisesRegex(GraphError, "ARTIFACT_DIGEST_BYTES_MISMATCH"):
            register_finalized_artifact(root, malformed, before, report)
        self.assertEqual(before, graph_heads(root))


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
