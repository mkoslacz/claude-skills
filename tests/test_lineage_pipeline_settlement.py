"""Host-proof tests for a pipeline-owned finalisation commit.

These tests do not create a lineage graph.  The graph integration deliberately
lives above :mod:`lineage.settlement`; this suite proves the checkout boundary
it will call before sealing and publishing an integration event.
"""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from lineage.git_head import current_git_ref_set
from lineage.settlement import (
    SettlementError,
    prepare_pipeline_settlement,
    settle_pipeline_invocation,
)
from lineage.schema import CARRY_FORWARD_OPERATIONS, heads_carried_into
from lineage.storage import grant_sidecar_write_handoff


@unittest.skipUnless(shutil.which("git"), "Git is required")
class PipelineSettlementTests(unittest.TestCase):
    """A settlement is proven by a real, clean temporary Git checkout."""

    repo_id = "repo-settlement"
    component = "toolkit"
    invocation_id = "invocation-settlement-20260801"

    def setUp(self) -> None:
        self._temporary = tempfile.TemporaryDirectory(prefix="lineage-settlement-")
        self.addCleanup(self._temporary.cleanup)
        self.root = Path(self._temporary.name)
        (self.root / "docs").mkdir()
        (self.root / "src").mkdir()
        (self.root / "docs" / "report.md").write_bytes(b"# Draft\n")
        (self.root / "src" / "app.py").write_text("VALUE = 1\n", encoding="utf-8")
        self.git("init", "-q")
        self.commit("base")

    def git(self, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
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
            text=True,
            capture_output=True,
            check=check,
        )

    def commit(self, message: str) -> None:
        self.git("add", "-A")
        self.git("commit", "-qm", message)

    def refs(self) -> list[dict[str, str]]:
        return current_git_ref_set(
            self.root, repo_id=self.repo_id, component=self.component
        )

    @staticmethod
    def digest(value: bytes) -> str:
        return "sha256:" + hashlib.sha256(value).hexdigest()

    def draft_event(self, refs: list[dict[str, str]]) -> dict:
        return {
            "event_type": "integration_recorded",
            "payload": {
                "operation": "pipeline_settlement",
                "expected_head_set": refs,
                "attempt_ids": [],
                "attempt_source_ref_sets": [],
                "case_ids": [],
            },
        }

    def prepare(self, refs: list[dict[str, str]], final_bytes: bytes) -> dict:
        return prepare_pipeline_settlement(
            self.root,
            invocation_id=self.invocation_id,
            expected_ref_set=refs,
            allowed_paths=["docs/report.md"],
            document_bindings=[
                {"path": "docs/report.md", "digest": self.digest(final_bytes)}
            ],
        )

    def commit_final_report(self, final_bytes: bytes) -> None:
        (self.root / "docs" / "report.md").write_bytes(final_bytes)
        self.commit("pipeline final report")

    def test_valid_owned_finalization_returns_an_event_at_the_committed_result(
        self,
    ) -> None:
        refs = self.refs()
        final = b"# Final report\n\nEverything is pinned.\n"
        intent = self.prepare(refs, final)
        self.commit_final_report(final)

        result = settle_pipeline_invocation(
            self.root,
            self.draft_event(refs),
            ["evt-base"],
            invocation_id=self.invocation_id,
        )

        result_refs = result.event["payload"]["result_ref_set"]
        self.assertNotEqual(refs, result_refs)
        self.assertEqual(
            "git:" + self.git("rev-parse", "HEAD").stdout.strip(),
            result_refs[0]["head"],
        )
        self.assertEqual(
            {
                "invocation_id": self.invocation_id,
                "intent_digest": intent["intent_digest"],
                "expected_ref_set": refs,
                "result_ref_set": result_refs,
                "document_bindings": [
                    {"path": "docs/report.md", "digest": self.digest(final)}
                ],
            },
            result.event["payload"]["pipeline_settlement"],
        )
        self.assertEqual(["evt-base"], result.receipt["expected_graph_heads"])
        self.assertEqual(["docs/report.md"], result.receipt["changed_paths"])
        self.assertEqual("", self.git("status", "--porcelain").stdout)

        common_dir = Path(self.git("rev-parse", "--git-common-dir").stdout.strip())
        if not common_dir.is_absolute():
            common_dir = self.root / common_dir
        self.assertTrue(
            (common_dir / "review-lineage" / "v4" / "pipeline-settlement").is_dir()
        )
        self.assertFalse((self.root / "review-lineage").exists())

    def test_settlement_carries_source_reachability_without_claiming_work_or_release(
        self,
    ) -> None:
        source_refs = self.refs()
        final = b"# Reachable final report\n"
        self.prepare(source_refs, final)
        self.commit_final_report(final)
        result_refs = self.refs()
        payload = self.draft_event(source_refs)["payload"]
        payload["result_ref_set"] = result_refs

        carried = heads_carried_into(
            [
                {
                    "operation": "pipeline_settlement",
                    "from": source_refs,
                    "to": result_refs,
                }
            ],
            result_refs,
        )

        self.assertIn("pipeline_settlement", CARRY_FORWARD_OPERATIONS)
        self.assertIn(source_refs, carried)
        self.assertEqual([], payload["attempt_ids"])
        self.assertEqual([], payload["attempt_source_ref_sets"])
        self.assertEqual([], payload["case_ids"])
        for absent_claim in (
            "evidence",
            "repair",
            "verification",
            "release",
            "deployment",
        ):
            with self.subTest(absent_claim=absent_claim):
                self.assertNotIn(absent_claim, payload)

    def test_dirty_tree_refuses_even_after_the_finalisation_commit(self) -> None:
        refs = self.refs()
        final = b"# Final report\n"
        self.prepare(refs, final)
        self.commit_final_report(final)
        (self.root / "scratch.md").write_text("not committed\n", encoding="utf-8")

        with self.assertRaisesRegex(
            SettlementError, r"^PIPELINE_SETTLEMENT_GIT_TREE_DIRTY:1$"
        ):
            settle_pipeline_invocation(
                self.root,
                self.draft_event(refs),
                ["evt-base"],
                invocation_id=self.invocation_id,
            )

    def test_direct_finalisation_with_foreign_source_path_is_refused_by_the_bounded_diff(
        self,
    ) -> None:
        refs = self.refs()
        final = b"# Final report\n"
        self.prepare(refs, final)
        (self.root / "src" / "app.py").write_text("VALUE = 2\n", encoding="utf-8")
        (self.root / "docs" / "report.md").write_bytes(final)
        self.commit("pipeline final report plus foreign source change")

        with self.assertRaisesRegex(
            SettlementError,
            r"^PIPELINE_SETTLEMENT_RESTRICTED_PATH:src/app\.py$",
        ):
            settle_pipeline_invocation(
                self.root,
                self.draft_event(refs),
                ["evt-base"],
                invocation_id=self.invocation_id,
            )

    def test_empty_foreign_commit_before_final_report_is_not_a_direct_child(
        self,
    ) -> None:
        refs = self.refs()
        final = b"# Final report\n"
        self.prepare(refs, final)
        self.git("commit", "--allow-empty", "-qm", "foreign empty commit")
        self.commit_final_report(final)

        with self.assertRaisesRegex(
            SettlementError,
            r"^PIPELINE_SETTLEMENT_RESULT_NOT_DIRECT_CHILD$",
        ):
            settle_pipeline_invocation(
                self.root,
                self.draft_event(refs),
                ["evt-base"],
                invocation_id=self.invocation_id,
            )

    def test_allowlisted_foreign_commit_before_final_report_is_not_a_direct_child(
        self,
    ) -> None:
        refs = self.refs()
        final = b"# Final report\n"
        self.prepare(refs, final)
        (self.root / "docs" / "report.md").write_bytes(b"# Foreign intermediate\n")
        self.commit("foreign allowlisted document edit")
        self.commit_final_report(final)

        with self.assertRaisesRegex(
            SettlementError,
            r"^PIPELINE_SETTLEMENT_RESULT_NOT_DIRECT_CHILD$",
        ):
            settle_pipeline_invocation(
                self.root,
                self.draft_event(refs),
                ["evt-base"],
                invocation_id=self.invocation_id,
            )

    def test_wrong_document_blob_is_refused_from_the_committed_git_object(self) -> None:
        refs = self.refs()
        expected = b"# Expected final report\n"
        actual = b"# Different final report\n"
        self.prepare(refs, expected)
        self.commit_final_report(actual)

        with self.assertRaisesRegex(
            SettlementError,
            r"^PIPELINE_SETTLEMENT_DOCUMENT_DIGEST_MISMATCH:docs/report\.md$",
        ):
            settle_pipeline_invocation(
                self.root,
                self.draft_event(refs),
                ["evt-base"],
                invocation_id=self.invocation_id,
            )

    def test_retry_after_commit_before_graph_publication_is_idempotent(self) -> None:
        refs = self.refs()
        final = b"# Final report\n"
        prepared = self.prepare(refs, final)
        self.commit_final_report(final)

        self.assertEqual(prepared, self.prepare(refs, final))

        first = settle_pipeline_invocation(
            self.root,
            self.draft_event(refs),
            ["evt-base"],
            invocation_id=self.invocation_id,
        )
        second = settle_pipeline_invocation(
            self.root,
            self.draft_event(refs),
            ["evt-base"],
            invocation_id=self.invocation_id,
        )

        self.assertEqual(first, second)

    def test_same_checkout_can_settle_multiple_components_without_dropping_scope(
        self,
    ) -> None:
        refs = self.refs()
        refs.append({**refs[0], "component": "docs"})
        refs = sorted(refs, key=lambda item: (item["repo_id"], item["component"]))
        final = b"# Final report\n"
        self.prepare(refs, final)
        self.commit_final_report(final)

        result = settle_pipeline_invocation(
            self.root,
            self.draft_event(refs),
            ["evt-base"],
            invocation_id=self.invocation_id,
        )

        self.assertEqual(
            ["docs", "toolkit"],
            [item["component"] for item in result.event["payload"]["result_ref_set"]],
        )

    def test_linked_worktree_keeps_intent_in_the_git_common_directory(self) -> None:
        self.git("branch", "settlement-linked")
        with tempfile.TemporaryDirectory(
            prefix="lineage-settlement-linked-"
        ) as directory:
            linked = Path(directory) / "checkout"
            self.git("worktree", "add", "-q", str(linked), "settlement-linked")
            try:
                refs = current_git_ref_set(
                    linked, repo_id=self.repo_id, component=self.component
                )
                final = b"# Linked final report\n"
                prepare_pipeline_settlement(
                    linked,
                    invocation_id=self.invocation_id,
                    expected_ref_set=refs,
                    allowed_paths=["docs/report.md"],
                    document_bindings=[
                        {"path": "docs/report.md", "digest": self.digest(final)}
                    ],
                )
                (linked / "docs" / "report.md").write_bytes(final)
                completed = subprocess.run(
                    [
                        "git",
                        "-C",
                        str(linked),
                        "-c",
                        "user.name=Lineage Tests",
                        "-c",
                        "user.email=lineage-tests@example.invalid",
                        "add",
                        "docs/report.md",
                    ],
                    check=True,
                    capture_output=True,
                )
                self.assertEqual(0, completed.returncode)
                subprocess.run(
                    [
                        "git",
                        "-C",
                        str(linked),
                        "-c",
                        "user.name=Lineage Tests",
                        "-c",
                        "user.email=lineage-tests@example.invalid",
                        "-c",
                        "commit.gpgsign=false",
                        "commit",
                        "-qm",
                        "linked final report",
                    ],
                    check=True,
                    capture_output=True,
                )
                grant_sidecar_write_handoff(self.root, linked)
                settle_pipeline_invocation(
                    linked,
                    self.draft_event(refs),
                    ["evt-base"],
                    invocation_id=self.invocation_id,
                )

                common = Path(
                    subprocess.run(
                        ["git", "-C", str(linked), "rev-parse", "--git-common-dir"],
                        check=True,
                        capture_output=True,
                        text=True,
                    ).stdout.strip()
                )
                self.assertEqual((self.root / ".git").resolve(), common.resolve())
                self.assertTrue(
                    (
                        common
                        / "review-lineage"
                        / "v4"
                        / "pipeline-settlement"
                        / "intents"
                    ).is_dir()
                )
                self.assertFalse((linked / ".git" / "review-lineage").exists())
            finally:
                self.git("worktree", "remove", "--force", str(linked))


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
