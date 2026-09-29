from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.test_report_content_contract import tracked_report_corpus
from tests.test_runtime_execution_contract import (
    guide_plan_baseline_failures,
    load_fixture,
    trimmed_guide_plan_baseline,
)
from tools.worker_terminal_record import (
    SCHEMA,
    CommittedReport,
    WorkerReceiptError,
    _writer_provenance,
    canonical_json,
    collect_receipts,
    committed_report_errors,
    normalize_ownership,
    parse_changed_paths,
    validate_writer_provenance,
)


HEAD = "a" * 40


class WriterHistory:
    """Real isolated commit, distinct cherry-pick, then an evidence writer."""

    def __init__(self, directory: Path) -> None:
        self.root = directory / "repo"
        self.root.mkdir()
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Worker")
        self.paths = [f"owned-{number}.txt" for number in range(10)]
        for path in self.paths:
            (self.root / path).write_text("before\n")
        self.base = self.commit("base")
        worker = directory / "worker"
        self.git("worktree", "add", "--detach", str(worker), self.base)
        for path in self.paths:
            (worker / path).write_text("worker output\n")
        self.git("add", ".", root=worker)
        self.git("commit", "-qm", "worker", root=worker)
        self.worker_head = self.git("rev-parse", "HEAD", root=worker)
        self.git("-c", "user.name=Integrator", "cherry-pick", self.worker_head)
        self.integrated_head = self.git("rev-parse", "HEAD")
        (self.root / "report.md").write_text("delivery evidence\n")
        self.report_head = self.commit("report")

    def git(self, *args: str, root: Path | None = None) -> str:
        return subprocess.run(
            ["git", "-C", str(root or self.root), *args],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()

    def commit(self, message: str) -> str:
        self.git("add", ".")
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def receipt(self, *, report: bool = False) -> dict[str, object]:
        owner = "writer-report" if report else "writer-a"
        paths = ["report.md"] if report else self.paths
        base = self.integrated_head if report else self.base
        head = self.report_head if report else self.worker_head
        return collect_receipts(
            {"workers": [{"owner": owner, "cards": [], "owned_paths": paths}]},
            base,
            "isolated",
            [
                {
                    "owner": owner,
                    "actual_changed_paths": paths,
                    "final_head": head,
                    "collector_status": "normal",
                    "terminal_state": "complete",
                    "workspace_closeout": "clean",
                }
            ],
            paths,
            root=self.root,
        )[0]


class CommittedWriterTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.history = WriterHistory(Path(temporary.name))

    def test_isolated_commit_and_report_are_accounted_for_after_cherry_pick(
        self,
    ) -> None:
        history = self.history
        self.assertEqual(
            history.git("rev-parse", f"{history.worker_head}^"), history.base
        )
        self.assertNotEqual(history.worker_head, history.integrated_head)
        self.assertEqual(
            history.git("rev-parse", f"{history.worker_head}^{{tree}}"),
            history.git("rev-parse", f"{history.integrated_head}^{{tree}}"),
        )
        receipts = [history.receipt(), history.receipt(report=True)]
        self.assertEqual(receipts[0]["schema"], SCHEMA)
        self.assertEqual(receipts[0]["expected_base"], history.base)
        validate_writer_provenance(history.root, receipts, history.report_head)

    def test_unreachable_commit_names_the_worker(self) -> None:
        history = self.history
        receipt = history.receipt()
        receipt["expected_base"] = history.report_head
        with self.assertRaisesRegex(WorkerReceiptError, "writer-a.*unreachable"):
            validate_writer_provenance(history.root, [receipt])

    def test_wave_cli_admits_the_committed_worker_and_refuses_unreachable_head(
        self,
    ) -> None:
        history = self.history
        directory = history.root.parent
        ownership = {
            "workers": [
                {"owner": "writer-a", "owned_paths": history.paths, "cards": []}
            ]
        }
        record = history.receipt()
        (directory / "manifest.json").write_text(json.dumps(ownership))
        (directory / "inventory").write_bytes(
            b"\0".join(path.encode() for path in history.paths) + b"\0"
        )
        for head, status in ((history.worker_head, 0), (history.base, 1)):
            record["final_head"] = head
            (directory / "terminal.json").write_text(json.dumps([record]))
            result = subprocess.run(
                [
                    sys.executable,
                    str(
                        Path(__file__).resolve().parents[1]
                        / "tools/worker_terminal_record.py"
                    ),
                    "--manifest",
                    str(directory / "manifest.json"),
                    "--terminal-records",
                    str(directory / "terminal.json"),
                    "--changed-inventory",
                    str(directory / "inventory"),
                    "--expected-base",
                    history.base,
                    "--workspace-mode",
                    "isolated",
                    "--root",
                    str(history.root),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, status, result.stderr)
            if status == 0:
                self.assertEqual(json.loads(result.stdout)[0]["schema"], SCHEMA)
            else:
                self.assertIn("writer-a", result.stderr)
                self.assertIn("changed paths differ", result.stderr)

    def test_same_owned_path_with_unproduced_bytes_is_refused(self) -> None:
        history = self.history
        receipts = [history.receipt(), history.receipt(report=True)]
        (history.root / history.paths[0]).write_text("unattributed edit\n")
        head = history.commit("unattributed")
        with self.assertRaisesRegex(WorkerReceiptError, "owned-0.txt.*not produced"):
            validate_writer_provenance(history.root, receipts, head)

    def test_later_report_needs_its_own_writer_and_commit_paths_are_exact(self) -> None:
        history = self.history
        receipt = history.receipt()
        with self.assertRaisesRegex(WorkerReceiptError, "terminal writer union"):
            validate_writer_provenance(history.root, [receipt], history.report_head)
        receipt["actual_changed_paths"] = history.paths[:-1]
        with self.assertRaisesRegex(
            WorkerReceiptError, "writer-a.*changed paths differ"
        ):
            validate_writer_provenance(history.root, [receipt])


class PrunedWriterHistory:
    """Two writers on throw-away branches, cherry-picked, admitted, then reported.

    The integration writer's head is the admitted head, so it stays reachable;
    the two writer heads are reachable from no ref once ``prune`` has run — the
    state every fresh clone of the report commit is in, produced here in this
    fixture repository only.
    """

    START = "2026-01-01T02:00:00Z"
    JOIN = "2026-01-01T01:00:00Z"
    INTEGRATION = "orchestrator:integration"
    WRITERS = (("writer-a", "a.txt"), ("writer-b", "b.txt"))
    REPORT = "docs/impl-guides/fixture-impl-guide-20260101-0000-verify-report-20260101-0200.md"

    def __init__(self, directory: Path) -> None:
        self.root = directory / "repo"
        self.root.mkdir()
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Worker")
        (self.root / "shared.txt").write_text("base\n")
        self.base = self.commit("base")
        self.writer_heads: dict[str, str] = {}
        for owner, path in self.WRITERS:
            self.git("checkout", "-q", "-b", f"throwaway/{owner}", self.base)
            (self.root / path).write_text(f"{owner} output\n")
            self.writer_heads[owner] = self.commit(owner)
            self.git("checkout", "-q", "main")
        for head in self.writer_heads.values():
            self.git("-c", "user.name=Integrator", "cherry-pick", head)
        integrated = self.git("rev-parse", "HEAD")
        (self.root / "integration.txt").write_text("integration output\n")
        self.admitted_head = self.commit("integration")
        self.receipts = [
            self.receipt(
                self.INTEGRATION, ["integration.txt"], integrated, self.admitted_head
            ),
            *(
                self.receipt(owner, [path], self.base, self.writer_heads[owner])
                for owner, path in self.WRITERS
            ),
        ]
        self.record = self.admission(self.receipts)
        self.report = self.commit_report(self.REPORT, self.record)
        self.report_commit = self.git("rev-parse", "HEAD")

    def git(self, *args: str) -> str:
        return subprocess.run(
            ["git", "-C", str(self.root), *args],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()

    def commit(self, message: str) -> str:
        self.git("add", "--all")
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def receipt(
        self, owner: str, paths: list[str], base: str, head: str
    ) -> dict[str, object]:
        return collect_receipts(
            {"workers": [{"owner": owner, "cards": [], "owned_paths": paths}]},
            base,
            "isolated",
            [
                {
                    "owner": owner,
                    "actual_changed_paths": paths,
                    "final_head": head,
                    "collector_status": "normal",
                    "terminal_state": "complete",
                    "workspace_closeout": "clean",
                }
            ],
            paths,
            root=self.root,
        )[0]

    def admission(self, receipts: list[dict[str, object]]) -> dict[str, object]:
        """One direct-protected-admission-v1 record binding every receipt."""
        rows = sorted(receipts, key=lambda receipt: str(receipt["owner"]))
        return {
            "schema": "direct-protected-admission-v1",
            "admission_started_at": self.START,
            "verifier_resolved_model": "fixture-model",
            "verifier_resolved_effort": "high",
            "direct_launch_receipt": {
                "accepted_model": "fixture-model",
                "accepted_effort": "high",
                "admitted_writer_owners": [str(row["owner"]) for row in rows],
                "execution_owner": "execution:fixture-verifier",
                "verdict_owner": "verdict:fixture-verifier",
                "expected_base": self.admitted_head,
                "issued_at": self.START,
                "no_history_run_id": "fixture-run",
            },
            "admitted_writer_rows": [
                {
                    "owner": row["owner"],
                    "final_head": row["final_head"],
                    "joined_at": self.JOIN,
                    "terminal_state": row["terminal_state"],
                    "workspace_closeout": row["workspace_closeout"],
                    "terminal_receipt": row,
                }
                for row in rows
            ],
        }

    def variant(self, owner: str, **changes: object) -> dict[str, object]:
        """The admission with one writer's receipt (and row) edited."""
        record = json.loads(json.dumps(self.record))
        for row in record["admitted_writer_rows"]:
            if row["owner"] == owner:
                row["terminal_receipt"].update(changes)
                row.update({key: value for key, value in changes.items() if key in row})
        return record

    def report_bytes(self, path: str, record: object) -> bytes:
        """A report embedding the record's canonical JSON the way reports do."""
        return (
            f"# Implementation Verification Report — {path}\n\n"
            f"- **Commit:** `{self.admitted_head}`\n\n"
            "## Protected independent admission\n\n"
            f"```json\n{canonical_json(record)}```\n"
        ).encode()

    def commit_report(self, path: str, record: object) -> CommittedReport:
        data = self.report_bytes(path, record)
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        self.commit(f"report {path}")
        return CommittedReport(path=path, data=data)

    def reachable(self, commit: str) -> bool:
        return (
            subprocess.run(
                ["git", "-C", str(self.root), "cat-file", "-e", f"{commit}^{{commit}}"],
                capture_output=True,
                check=False,
            ).returncode
            == 0
        )

    def prune(self) -> None:
        """Drop every ref and reflog keeping a writer head, then collect it."""
        for owner, _ in self.WRITERS:
            self.git("branch", "-D", f"throwaway/{owner}")
        self.git("reflog", "expire", "--expire=now", "--all")
        self.git("gc", "-q", "--prune=now")


class CommittedReportIdentityTests(unittest.TestCase):
    """The committed-report claim is Git's to prove, never the caller's to assert."""

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.history = PrunedWriterHistory(Path(temporary.name))

    def refusal(self, report: CommittedReport) -> tuple[str | None, list[str]]:
        return committed_report_errors(self.history.root, report)

    def test_an_unchanged_committed_report_resolves_to_its_commit(self) -> None:
        history = self.history
        self.assertEqual(self.refusal(history.report), (history.report_commit, []))
        # The claim is read at an explicit commit too, and survives later history.
        history.commit_report("docs/audits/later-report-20260101-0300.md", {})
        self.assertEqual(
            self.refusal(
                CommittedReport(
                    history.REPORT, history.report.data, at=history.report_commit
                )
            ),
            (history.report_commit, []),
        )
        self.assertEqual(
            self.refusal(history.report), (history.git("rev-parse", "HEAD"), [])
        )

    def test_a_claim_git_cannot_prove_is_refused_with_its_reason(self) -> None:
        history = self.history
        head = history.report_commit
        path = history.REPORT
        self.assertEqual(
            self.refusal(CommittedReport(path, history.report.data + b"edit\n")),
            (None, [f"{path}: the parsed bytes are not the blob committed at {head}"]),
        )
        self.assertEqual(
            self.refusal(CommittedReport(path, history.report.data, at="missing")),
            (None, ["'missing' does not resolve to a commit"]),
        )
        self.assertEqual(
            self.refusal(
                CommittedReport(path, history.report.data, at=history.admitted_head)
            ),
            (None, [f"{path} is not one regular blob at {history.admitted_head}"]),
        )
        for malformed in ("/" + path, "docs/../" + path, "./" + path, ""):
            with self.subTest(path=malformed):
                self.assertEqual(
                    self.refusal(CommittedReport(malformed, history.report.data)),
                    (
                        None,
                        [
                            f"{malformed!r} is not a normalised repository-relative "
                            "POSIX path"
                        ],
                    ),
                )
        self.assertEqual(
            self.refusal(CommittedReport("docs", history.report.data)),
            (None, [f"docs is not one regular blob at {head}"]),
        )

    def test_a_rewrite_copy_or_move_is_not_the_report_that_was_added(self) -> None:
        history = self.history
        rewritten = history.commit_report(
            "docs/impl-guides/rewritten-verify-report-20260101-0300.md", history.record
        )
        (history.root / rewritten.path).write_bytes(rewritten.data + b"\nrewritten\n")
        history.commit("rewrite at the same path")
        self.assertEqual(
            self.refusal(
                CommittedReport(rewritten.path, rewritten.data + b"\nrewritten\n")
            ),
            (None, [f"{rewritten.path} changed after the commit that added it"]),
        )

        copied = history.commit_report(
            "docs/impl-guides/source-verify-report-20260101-0400.md", history.record
        )
        added = history.git("rev-parse", "HEAD")
        copy = "docs/audits/copied-verify-report-20260101-0500.md"
        (history.root / copy).parent.mkdir(parents=True, exist_ok=True)
        (history.root / copy).write_bytes(copied.data)
        copied_at = history.commit("copy")
        blob = history.git("rev-parse", f"HEAD:{copy}")
        # Both ends lose the context: the blob now occurs in two additions.
        for claimed in (CommittedReport(copy, copied.data), copied):
            with self.subTest(copy=claimed.path):
                self.assertEqual(
                    self.refusal(claimed),
                    (
                        None,
                        [
                            f"{claimed.path}: its blob occurs outside the commit that "
                            "added it (a rewrite, copy or move)"
                        ],
                    ),
                )
        self.assertEqual(
            history.git("log", "--format=%H", f"--find-object={blob}").split(),
            [copied_at, added],
        )

        moved = history.commit_report(
            "docs/impl-guides/moved-verify-report-20260101-0600.md", history.record
        )
        destination = "docs/impl-guides/renamed-verify-report-20260101-0600.md"
        history.git("mv", moved.path, destination)
        history.commit("move")
        self.assertEqual(
            self.refusal(CommittedReport(destination, moved.data)),
            (
                None,
                [
                    f"{destination}: its blob occurs outside the commit that added it "
                    "(a rewrite, copy or move)"
                ],
            ),
        )

    def merge_side(self, fork: str, data: bytes, *, conflict: bool) -> str:
        """Add ``data`` at the report path on a branch from ``fork``; merge it.

        The merge result for the report path is the side's bytes, so the merge
        is TREESAME to the side and Git's default simplification walks only it.
        """
        history = self.history
        history.git("checkout", "-q", "-b", "side", fork)
        (history.root / history.REPORT).parent.mkdir(parents=True, exist_ok=True)
        (history.root / history.REPORT).write_bytes(data)
        side = history.commit("side adds the report path")
        history.git("checkout", "-q", "main")
        merged = subprocess.run(
            ["git", "-C", str(history.root), "merge", "-q", "--no-edit", "side"],
            capture_output=True,
            check=False,
        )
        self.assertEqual(bool(merged.returncode), conflict)
        if merged.returncode:
            # An add/add conflict: the resolution takes the side's bytes.
            (history.root / history.REPORT).write_bytes(data)
            history.commit("merge side")
        merge = history.git("rev-parse", "HEAD")
        self.assertEqual((history.root / history.REPORT).read_bytes(), data)
        self.assertEqual(
            history.git("rev-parse", "HEAD^1", "HEAD^2").split()[1:], [side]
        )
        # Default simplification would see the side's addition alone.
        self.assertEqual(
            history.git(
                "log",
                "--format=%H",
                "--no-renames",
                "--diff-filter=A",
                merge,
                "--",
                history.REPORT,
            ).split(),
            [side],
        )
        return merge

    def test_a_report_added_on_a_merged_branch_is_the_report_that_was_added(
        self,
    ) -> None:
        history = self.history
        path = "docs/impl-guides/branch-verify-report-20260101-0300.md"
        history.git("checkout", "-q", "-b", "branch")
        branch = history.commit_report(path, history.record)
        history.git("checkout", "-q", "main")
        (history.root / "main.txt").write_text("main moves on\n")
        history.commit("main moves on")
        history.git("merge", "-q", "--no-ff", "--no-edit", "branch")
        merge = history.git("rev-parse", "HEAD")
        self.assertEqual(self.refusal(branch), (merge, []))

    def test_a_merge_re_adding_the_report_path_is_not_the_report_that_was_added(
        self,
    ) -> None:
        history = self.history
        forged = history.report_bytes(
            history.REPORT, history.variant("writer-a", final_head="f" * 40)
        )
        # The side forks before the report commit, so the two additions conflict.
        merge = self.merge_side(history.admitted_head, forged, conflict=True)
        self.assertEqual(
            self.refusal(CommittedReport(history.REPORT, forged)),
            (
                None,
                [
                    f"{history.REPORT} was not added exactly once in the history of {merge}"
                ],
            ),
        )

    def test_a_clean_merge_re_adding_a_deleted_report_is_not_the_report_added(
        self,
    ) -> None:
        history = self.history
        history.git("rm", "-q", history.REPORT)
        history.commit("delete the report on main")
        forged = history.report_bytes(
            history.REPORT, history.variant("writer-a", final_head="f" * 40)
        )
        merge = self.merge_side(history.admitted_head, forged, conflict=False)
        self.assertEqual(
            self.refusal(CommittedReport(history.REPORT, forged)),
            (
                None,
                [
                    f"{history.REPORT} was not added exactly once in the history of {merge}"
                ],
            ),
        )

    def test_a_copy_of_a_root_commit_blob_is_refused_whatever_log_show_root_says(
        self,
    ) -> None:
        history = self.history
        data = (history.root / "shared.txt").read_bytes()
        copy = "docs/audits/root-copy-verify-report-20260101-0300.md"
        (history.root / copy).parent.mkdir(parents=True, exist_ok=True)
        (history.root / copy).write_bytes(data)
        copied_at = history.commit("copy a file the root commit added")
        blob = history.git("rev-parse", f"HEAD:{copy}")
        for show_root in ("true", "false"):
            with self.subTest(show_root=show_root):
                history.git("config", "log.showRoot", show_root)
                self.assertEqual(
                    self.refusal(CommittedReport(copy, data)),
                    (
                        None,
                        [
                            f"{copy}: its blob occurs outside the commit that added "
                            "it (a rewrite, copy or move)"
                        ],
                    ),
                )
        # The host setting really hides the root commit's addition from a plain log.
        self.assertEqual(
            history.git("log", "--format=%H", f"--find-object={blob}").split(),
            [copied_at],
        )

    def test_a_copy_of_a_blob_a_merge_itself_created_is_refused(self) -> None:
        history = self.history
        history.git("checkout", "-q", "-b", "evil")
        (history.root / "side.txt").write_text("side work\n")
        history.commit("side work")
        history.git("checkout", "-q", "main")
        history.git("merge", "-q", "--no-ff", "--no-commit", "evil")
        data = b"# a report no parent of the merge carries\n"
        original = "docs/audits/merge-created-verify-report-20260101-0300.md"
        (history.root / original).parent.mkdir(parents=True, exist_ok=True)
        (history.root / original).write_bytes(data)
        merge = history.commit("merge evil, creating a report in the merge itself")
        self.assertEqual(len(history.git("rev-parse", f"{merge}^@").split()), 2)
        copy = "docs/audits/merge-copy-verify-report-20260101-0400.md"
        (history.root / copy).write_bytes(data)
        copied_at = history.commit("copy the merge-created report")
        blob = history.git("rev-parse", f"HEAD:{copy}")
        # Without merge diffs Git sees only the copy's own commit.
        self.assertEqual(
            history.git("log", "--format=%H", f"--find-object={blob}").split(),
            [copied_at],
        )
        self.assertEqual(
            self.refusal(CommittedReport(copy, data)),
            (
                None,
                [
                    f"{copy}: its blob occurs outside the commit that added "
                    "it (a rewrite, copy or move)"
                ],
            ),
        )

    def rewritten_in_place(self) -> tuple[CommittedReport, str]:
        """A report rewritten at its own path, then one later commit."""
        history = self.history
        added = history.commit_report(
            "docs/impl-guides/rewritten-verify-report-20260101-0300.md", history.record
        )
        claim = CommittedReport(added.path, added.data + b"\nrewritten\n")
        (history.root / claim.path).write_bytes(claim.data)
        rewrite = history.commit("rewrite at the same path")
        (history.root / "later.txt").write_text("later\n")
        history.commit("later")
        self.assertEqual(
            self.refusal(claim),
            (None, [f"{claim.path} changed after the commit that added it"]),
        )
        return claim, rewrite

    def test_a_shallow_clone_of_a_rewritten_report_proves_nothing(self) -> None:
        claim, _ = self.rewritten_in_place()
        shallow = self.history.root.parent / "shallow"
        # The boundary is the rewrite, which then reads as the path's addition.
        subprocess.run(
            [
                "git",
                "clone",
                "-q",
                "--depth",
                "2",
                self.history.root.as_uri(),
                str(shallow),
            ],
            capture_output=True,
            check=True,
        )
        head = self.history.git("rev-parse", "HEAD")
        self.assertEqual(
            committed_report_errors(shallow, claim),
            (
                None,
                [
                    f"{claim.path}: the history of {head} is shaped here by a shallow "
                    "boundary, local state no clone of it carries"
                ],
            ),
        )

    def test_a_grafted_history_of_a_rewritten_report_proves_nothing(self) -> None:
        history = self.history
        claim, rewrite = self.rewritten_in_place()
        grafts = history.root / history.git("rev-parse", "--git-path", "info/grafts")
        grafts.parent.mkdir(parents=True, exist_ok=True)
        # The rewrite loses its parents here, so it reads as the path's addition.
        grafts.write_text(f"{rewrite}\n")
        self.assertEqual(
            self.refusal(claim),
            (
                None,
                [
                    f"{claim.path}: the history of {history.git('rev-parse', 'HEAD')} "
                    "is shaped here by a grafts file, local state no clone of it "
                    "carries"
                ],
            ),
        )

    def test_recorded_heads_join_the_union_and_reachable_heads_are_re_read(
        self,
    ) -> None:
        history = self.history
        history.prune()
        receipts = history.receipts
        self.assertFalse(any(map(history.reachable, history.writer_heads.values())))
        with self.assertRaisesRegex(
            WorkerReceiptError, "provenance commit is unreadable"
        ):
            validate_writer_provenance(history.root, receipts, history.admitted_head)
        _writer_provenance(
            history.root,
            receipts,
            history.admitted_head,
            recorded_from=history.report_commit,
        )
        integration = dict(
            receipts[0], actual_changed_paths=["a.txt", "integration.txt"]
        )
        with self.assertRaisesRegex(
            WorkerReceiptError,
            "'orchestrator:integration' provenance changed paths differ",
        ):
            _writer_provenance(
                history.root,
                [integration, *receipts[1:]],
                history.admitted_head,
                recorded_from=history.report_commit,
            )


def manifest() -> dict[str, object]:
    return {
        "workers": [
            {
                "owner": "worker:alpha",
                "cards": ["docs/impl-guides/guide.md#IMPL-03"],
                "owned_paths": ["owned.py", "removed.py"],
            },
            {
                "owner": "worker:beta",
                "cards": [],
                "owned_paths": ["other.py"],
            },
        ]
    }


def records(
    *, alpha_paths: list[str], beta_paths: list[str], alpha_status: str = "normal"
) -> list[dict[str, object]]:
    return [
        {
            "owner": "worker:alpha",
            "terminal_state": "complete" if alpha_status == "normal" else "blocked",
            "collector_status": alpha_status,
            "actual_changed_paths": alpha_paths,
            "final_head": HEAD,
            "workspace_closeout": "clean",
        },
        {
            "owner": "worker:beta",
            "terminal_state": "complete",
            "collector_status": "no-op",
            "actual_changed_paths": beta_paths,
            "final_head": HEAD,
            "workspace_closeout": "clean",
        },
    ]


class ChangedPathInventoryTests(unittest.TestCase):
    def test_nul_safe_inventory_retains_status_deleted_untracked_and_rename_ends(
        self,
    ) -> None:
        inventory = b" M owned.py\0D  removed.py\0?? untracked.py\0R  old.py\0new.py\0"
        self.assertEqual(
            parse_changed_paths(inventory),
            {"owned.py", "removed.py", "untracked.py", "old.py", "new.py"},
        )

    def test_name_status_inventory_is_also_nul_safe(self) -> None:
        self.assertEqual(
            parse_changed_paths(b"M\0owned.py\0R100\0old.py\0new.py\0"),
            {"owned.py", "old.py", "new.py"},
        )

    def test_malformed_rename_inventory_blocks(self) -> None:
        with self.assertRaisesRegex(WorkerReceiptError, "missing its destination"):
            parse_changed_paths(b"R  old.py\0")


class WorkerReceiptTests(unittest.TestCase):
    def test_only_one_integration_amendment_to_one_writer_may_overlap(self) -> None:
        for roles, admitted in (
            ((None, "integration"), True),
            (("integration", None), True),
            ((None, None), False),
            (("integration", "integration"), False),
            ((None, "repair"), False),
            ((None, None, "integration"), False),
            ((None, "integration", "integration"), False),
        ):
            entries = [
                {
                    "owner": f"worker:{number}",
                    "owned_paths": ["shared.py"],
                    "role": role,
                }
                for number, role in enumerate(roles)
            ]
            with self.subTest(roles=roles):
                _, errors = normalize_ownership(entries)
                self.assertEqual(not errors, admitted, errors)
                if not admitted:
                    self.assertEqual(
                        errors,
                        [
                            "ownership overlap: 'shared.py' is claimed by more than one worker: "
                            + ", ".join(
                                f"worker:{number}" for number in range(len(roles))
                            )
                        ],
                    )

    def test_integration_role_does_not_bypass_duplicate_owner_or_path_errors(
        self,
    ) -> None:
        integration = {
            "owner": "integration",
            "role": "integration",
            "owned_paths": ["shared.py"],
        }
        for entries, message in (
            ([integration, integration], "duplicate worker owner"),
            (
                [{**integration, "owned_paths": ["shared.py", "shared.py"]}],
                "duplicate paths",
            ),
            ([{**integration, "owned_paths": ["../outside"]}], "non-canonical path"),
        ):
            with self.subTest(entries=entries):
                _, errors = normalize_ownership(entries)
                self.assertIn(message, "; ".join(errors))

    def test_normal_and_explicit_no_op_receipts_are_canonical(self) -> None:
        result = collect_receipts(
            manifest(),
            HEAD,
            "isolated",
            records(alpha_paths=["owned.py"], beta_paths=[]),
            b" M owned.py\0",
        )
        self.assertEqual([item["schema"] for item in result], [SCHEMA, SCHEMA])
        self.assertEqual(result[0]["actual_changed_paths"], ["owned.py"])
        self.assertEqual(result[1]["collector_status"], "no-op")
        self.assertEqual(canonical_json(list(result)), canonical_json(list(result)))

    def test_bounded_shutdown_is_terminal_evidence(self) -> None:
        result = collect_receipts(
            manifest(),
            HEAD,
            "isolated",
            records(
                alpha_paths=["owned.py"], beta_paths=[], alpha_status="bounded-shutdown"
            ),
            ["owned.py"],
        )
        self.assertEqual(result[0]["terminal_state"], "blocked")
        self.assertEqual(result[0]["collector_status"], "bounded-shutdown")

    def test_missing_receipt_is_not_reinterpreted_as_no_op(self) -> None:
        incomplete = records(alpha_paths=["owned.py"], beta_paths=[])[:1]
        with self.assertRaisesRegex(
            WorkerReceiptError, "missing terminal worker receipt"
        ):
            collect_receipts(manifest(), HEAD, "isolated", incomplete, ["owned.py"])

    def test_still_live_duplicate_and_head_mismatch_block(self) -> None:
        bad = records(alpha_paths=["owned.py"], beta_paths=[])
        bad[0]["terminal_state"] = "running"
        bad.append(dict(bad[1]))
        bad[-1]["owner"] = "worker:alpha"
        bad[1]["final_head"] = "b" * 40
        with self.assertRaisesRegex(
            WorkerReceiptError, "duplicate terminal worker receipt"
        ) as caught:
            collect_receipts(manifest(), HEAD, "isolated", bad, ["owned.py"])
        self.assertIn("still-live", str(caught.exception))
        self.assertIn("final HEAD differs", str(caught.exception))

    def test_unowned_untracked_deletion_and_rename_endpoint_block(self) -> None:
        bad = records(alpha_paths=["owned.py", "new.py"], beta_paths=[])
        with self.assertRaisesRegex(
            WorkerReceiptError, "outside its ownership boundary"
        ):
            collect_receipts(
                manifest(),
                HEAD,
                "isolated",
                bad,
                b" M owned.py\0?? untracked.py\0R  removed.py\0new.py\0",
            )

    def test_cross_owner_edit_and_global_union_are_both_checked(self) -> None:
        bad = records(alpha_paths=["other.py"], beta_paths=[])
        with self.assertRaisesRegex(
            WorkerReceiptError, "outside its ownership boundary"
        ) as caught:
            collect_receipts(
                manifest(), HEAD, "isolated", bad, ["other.py", "unseen.py"]
            )
        self.assertIn("outside ownership union", str(caught.exception))
        self.assertIn("global changed-path set differs", str(caught.exception))

    def test_parallel_shared_directory_refuses_without_attribution(self) -> None:
        with self.assertRaisesRegex(
            WorkerReceiptError, "parallel shared-directory execution refused"
        ):
            collect_receipts(
                manifest(),
                HEAD,
                "shared",
                records(alpha_paths=["owned.py"], beta_paths=[]),
                ["owned.py"],
            )

    def test_serial_shared_directory_can_attribute_each_owner(self) -> None:
        result = collect_receipts(
            manifest(),
            HEAD,
            "shared",
            records(alpha_paths=["owned.py"], beta_paths=[]),
            ["owned.py"],
            shared_serial=True,
        )
        self.assertEqual(len(result), 2)

    def test_no_op_with_a_path_and_malformed_record_block(self) -> None:
        bad = records(alpha_paths=["owned.py"], beta_paths=["other.py"])
        with self.assertRaisesRegex(WorkerReceiptError, "no-op receipt"):
            collect_receipts(
                manifest(), HEAD, "isolated", bad, ["owned.py", "other.py"]
            )


class WorkerReceiptCliTests(unittest.TestCase):
    def test_shipped_cli_emits_canonical_json(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "manifest.json").write_text(
                json.dumps(manifest()), encoding="utf-8"
            )
            (root / "records.json").write_text(
                json.dumps(records(alpha_paths=["owned.py"], beta_paths=[])),
                encoding="utf-8",
            )
            (root / "inventory").write_bytes(b" M owned.py\0")
            result = subprocess.run(
                [
                    sys.executable,
                    "tools/worker_terminal_record.py",
                    "--manifest",
                    str(root / "manifest.json"),
                    "--terminal-records",
                    str(root / "records.json"),
                    "--changed-inventory",
                    str(root / "inventory"),
                    "--expected-base",
                    HEAD,
                    "--workspace-mode",
                    "isolated",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)[0]["schema"], SCHEMA)


# --- IV-06: the receipt obligation is a wave gate, not prose -------------------------
#
# `…-1818-verify-report-20260903-2044.md#IV-06`: `start-impl/SKILL.md` said a missing or
# malformed record "stop[s] the wave", the `-1818` round ran roughly 38 waves and
# collected zero, and the sweep over 91 preserved agent records returned 0.
# `tools/worker_terminal_record.py` shipped in that same round and was never invoked on
# a worker of it.
#
# Branch taken: the **gate** arm, not the downgrade. The tool already exits non-zero
# naming the worker at fault, so what was missing was an invocation whose exit status is
# the wave's own result. `start-impl/SKILL.md` step 6 now carries that invocation in the
# mandated-gate shape — its own command, never chained, exit status recorded — and the
# tests below drive the shipped CLI as a subprocess so the exit status, not an
# in-process exception, is what is asserted.
SKILL_ROOT = Path(__file__).resolve().parents[1]
START_IMPL = SKILL_ROOT / "start-impl" / "SKILL.md"
WORKER_PROTOCOL = SKILL_ROOT / "references" / "worker-execution-protocol.md"


def _run_gate(root: Path, entries: list[dict[str, object]], inventory: bytes) -> object:
    (root / "manifest.json").write_text(json.dumps(manifest()), encoding="utf-8")
    (root / "records.json").write_text(json.dumps(entries), encoding="utf-8")
    (root / "inventory").write_bytes(inventory)
    return subprocess.run(
        [
            sys.executable,
            "tools/worker_terminal_record.py",
            "--manifest",
            str(root / "manifest.json"),
            "--terminal-records",
            str(root / "records.json"),
            "--changed-inventory",
            str(root / "inventory"),
            "--expected-base",
            HEAD,
            "--workspace-mode",
            "isolated",
        ],
        capture_output=True,
        text=True,
        check=False,
    )


class WaveGateExitStatusTests(unittest.TestCase):
    """A missing record is a non-zero exit that names the worker, not a warning."""

    def test_a_two_worker_wave_with_both_records_passes_the_gate(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = _run_gate(
                Path(directory),
                records(alpha_paths=["owned.py"], beta_paths=[]),
                b" M owned.py\0",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                [receipt["owner"] for receipt in json.loads(result.stdout)],
                ["worker:alpha", "worker:beta"],
            )

    def test_removing_either_record_fails_the_gate_and_names_that_worker(self) -> None:
        both = records(alpha_paths=["owned.py"], beta_paths=[])
        for index, owner in enumerate(("worker:alpha", "worker:beta")):
            with self.subTest(owner=owner), tempfile.TemporaryDirectory() as directory:
                remaining = [
                    entry for position, entry in enumerate(both) if position != index
                ]
                inventory = b"" if owner == "worker:alpha" else b" M owned.py\0"
                result = _run_gate(Path(directory), remaining, inventory)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertIn("missing terminal worker receipt", result.stderr)
                self.assertIn(owner, result.stderr)

    def test_a_duplicate_record_is_refused_naming_the_worker(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            entries = records(alpha_paths=["owned.py"], beta_paths=[])
            entries.append(dict(entries[0]))
            result = _run_gate(Path(directory), entries, b" M owned.py\0")
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertIn("duplicate terminal worker receipt", result.stderr)
            self.assertIn("worker:alpha", result.stderr)

    def test_a_still_live_record_is_refused_and_a_terminated_one_admitted(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            live = records(alpha_paths=["owned.py"], beta_paths=[])
            live[0]["terminal_state"] = "running"
            result = _run_gate(Path(directory), live, b" M owned.py\0")
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertIn("still-live", result.stderr)
        with tempfile.TemporaryDirectory() as directory:
            result = _run_gate(
                Path(directory),
                records(alpha_paths=["owned.py"], beta_paths=[]),
                b" M owned.py\0",
            )
            self.assertEqual(result.returncode, 0, result.stderr)


class WaveGateIsDocumentedTests(unittest.TestCase):
    """`start-impl/SKILL.md` names the gate that stops the wave, in the mandated shape."""

    def collapsed(self) -> str:
        return " ".join(START_IMPL.read_text(encoding="utf-8").split())

    def test_step_six_names_the_shipped_invocation(self) -> None:
        text = self.collapsed()
        self.assertIn("tools/worker_terminal_record.py --manifest <", text)
        for flag in (
            "--terminal-records",
            "--changed-inventory",
            "--expected-base",
            "--workspace-mode",
        ):
            self.assertIn(flag, text, f"the wave gate names no {flag}")

    def test_step_six_rejects_a_renamed_manifest_flag(self) -> None:
        """Negative control for #IMPL-2: a `--manifest` -> `--manifest-path` rename must not
        satisfy the whole-token check above — `--manifest` is a proper prefix of
        `--manifest-path`, so a substring check would pass on the renamed, mismatched CLI."""
        text = self.collapsed()
        mutated = text.replace(
            "tools/worker_terminal_record.py --manifest <",
            "tools/worker_terminal_record.py --manifest-path <",
        )
        self.assertNotIn("tools/worker_terminal_record.py --manifest <", mutated)

    def test_the_exit_status_is_the_wave_s_own_result(self) -> None:
        text = self.collapsed()
        self.assertIn("its exit status is this wave's own result", text)
        self.assertIn("A non-zero exit **stops the wave**", text)

    def test_the_gate_is_its_own_command(self) -> None:
        self.assertIn("its own command, never chained", self.collapsed())


# --- IV-08: a wave with no recorded gate exit status is refused ----------------------
#
# `…-20260904-0305.md#IV-08`: the round that shipped the wave gate produced zero canonical
# receipts, and no wave section of its round record carried the gate's exit status. A
# missing worker *record* was refused by the CLI by name; a missing *status* in the round
# record was refused by nothing, so the enforcement stayed prose. The reader below is that
# refusal.
#
# It reads the field label out of the published `start-impl/SKILL.md` template rather than
# from a literal here, so renaming the field in the skill moves this reader's subject with
# it — `test_renaming_the_published_field_moves_the_readers_subject` is the executed
# demonstration, not a claim.
SUMMARY_FIELD = re.compile(r"^- \*\*([^*]+):\*\*", re.MULTILINE)
# Entries are separated by `;`, so a `blocked` reason carries no semicolon of its own.
WAVE_GATE_ENTRY = re.compile(r"wave\s+(\d+)\s*:\s*([^;]*)")
GATE_EXIT_CODE = re.compile(r"\d+")
# F-69: a bare exit code is byte-for-byte what round 15's launcher notification produced
# with a 0-byte log and no marker on disk \u2014 the same text a real gate-measured `wave 1: 0`
# would also carry. The two are indistinguishable from the recorded string alone, so the
# recorded string must carry the completion evidence itself: the exit code plus a
# parenthetical naming the marker/log (or job wait-status) check that observed it.
GATE_EXIT_WITH_EVIDENCE = re.compile(r"\d+\s*\([^)]*(?:marker|log|wait status)[^)]*\)")
GATE_BLOCKED = re.compile(r"blocked\s*(?:\u2014|--)?\s*(.*)", re.DOTALL)


class WaveGateFieldError(Exception):
    """`start-impl/SKILL.md` does not publish exactly one wave-gate report field."""


def published_wave_gate_field(skill_text: str) -> str:
    """The `## Summary` label the skill publishes for the wave gate's per-wave status."""
    labels = [
        match.group(1)
        for match in SUMMARY_FIELD.finditer(skill_text)
        if "wave gate" in match.group(1).lower()
    ]
    if len(labels) != 1:
        raise WaveGateFieldError(
            f"start-impl/SKILL.md publishes {len(labels)} wave-gate report fields; "
            "the reader's subject is the one field the template names"
        )
    return labels[0]


def wave_gate_record_defects(report: str, waves: int, field: str) -> list[str]:
    """One refusal per guide execution wave the round record does not admissibly cover.

    Missing and malformed are the protocol's own classes: an absent entry is missing the
    way a missing worker record is, a `blocked` with no reason is malformed, and anything
    that is neither the gate's own exit code with completion evidence nor that blocked
    form is malformed too — which is what rejects a chained invocation's status recorded
    as the wave's own. A *bare* exit code is its own malformed class (F-69): it is
    byte-for-byte what a backgrounded launch's own return or a harness completion
    notification would also read, so the recorded string must carry the completion
    evidence itself before a status may be admitted.
    """
    prefix = f"- **{field}:**"
    line = ""
    for candidate in report.splitlines():
        stripped = candidate.strip()
        if stripped.startswith(prefix):
            line = stripped[len(prefix) :]
            break
    recorded = {
        int(number): status.strip() for number, status in WAVE_GATE_ENTRY.findall(line)
    }
    defects: list[str] = []
    for wave in range(1, waves + 1):
        status = recorded.get(wave)
        if status is None:
            defects.append(
                f"wave {wave}: the round record carries no wave gate exit status"
            )
        elif GATE_EXIT_WITH_EVIDENCE.fullmatch(status):
            continue
        elif GATE_EXIT_CODE.fullmatch(status):
            defects.append(
                f"wave {wave}: {status!r} is a bare exit code with no completion "
                "evidence — indistinguishable from a backgrounded launch's own return "
                "or a harness completion notification nobody observed"
            )
        elif (blocked := GATE_BLOCKED.fullmatch(status)) is not None:
            if not blocked.group(1).strip():
                defects.append(f"wave {wave}: `blocked` carries no exact reason")
        else:
            defects.append(
                f"wave {wave}: {status!r} is neither the gate's own exit code with "
                "completion evidence nor a `blocked` absence carrying an exact reason"
            )
    return defects


class WaveGateRecordTests(unittest.TestCase):
    """A wave with no recorded gate exit status is refused, as a missing record is."""

    def setUp(self) -> None:
        self.field = published_wave_gate_field(START_IMPL.read_text(encoding="utf-8"))

    def record(self, entries: str) -> str:
        return (
            "## Summary\n"
            "- **Ownership result:** validated\n"
            f"- **{self.field}:** {entries}\n"
            "- **Result commit:** `abc1234`\n"
        )

    def test_a_wave_with_no_recorded_gate_exit_status_is_refused(self) -> None:
        defects = wave_gate_record_defects(
            self.record("wave 1: 0 (marker present, log 1024B)"),
            waves=2,
            field=self.field,
        )
        self.assertEqual(len(defects), 1, defects)
        self.assertIn("wave 2", defects[0])

    def test_a_record_missing_the_field_entirely_refuses_every_wave(self) -> None:
        report = "## Summary\n- **Ownership result:** validated\n"
        defects = wave_gate_record_defects(report, waves=3, field=self.field)
        self.assertEqual(len(defects), 3, defects)

    def test_one_entry_per_wave_is_admitted(self) -> None:
        self.assertEqual(
            wave_gate_record_defects(
                self.record(
                    "wave 1: 0 (marker present, log 1024B); "
                    "wave 2: 1 (marker present, log 2048B); "
                    "wave 3: 0 (marker present, log 512B); "
                    "wave 4: 0 (marker present, log 4096B)"
                ),
                waves=4,
                field=self.field,
            ),
            [],
        )

    def test_a_blocked_absence_carrying_an_exact_reason_is_admitted(self) -> None:
        self.assertEqual(
            wave_gate_record_defects(
                self.record(
                    "wave 1: 0 (marker present, log 1024B); "
                    "wave 2: blocked \u2014 the host is not Darwin"
                ),
                waves=2,
                field=self.field,
            ),
            [],
        )

    def test_a_bare_blocked_absence_is_refused(self) -> None:
        defects = wave_gate_record_defects(
            self.record("wave 1: 0 (marker present, log 1024B); wave 2: blocked"),
            waves=2,
            field=self.field,
        )
        self.assertEqual(len(defects), 1, defects)
        self.assertIn("wave 2", defects[0])
        self.assertIn("exact reason", defects[0])

    def test_a_chained_invocations_status_is_not_the_waves(self) -> None:
        """The protocol's compound-command rule, as a refusal rather than as prose.

        A bare digit is indistinguishable from a chained command's status by any reader
        of the record alone; what is distinguishable, and refused here, is an entry that
        records the chain instead of the gate's own status.
        """
        defects = wave_gate_record_defects(
            self.record("wave 1: 0 (gate && git commit)"), waves=1, field=self.field
        )
        self.assertEqual(len(defects), 1, defects)
        self.assertIn("wave 1", defects[0])

    def test_a_status_recorded_from_a_launcher_with_no_completion_evidence_is_refused(
        self,
    ) -> None:
        """F-69: round 15's own shape, run for real.

        Round 15's actual capture was the launching shell's one-second "completed, exit
        code 0" return over a still-running gate: a 0-byte log, no marker on disk, and
        the real work alive at pid 35338. Byte-for-byte that is what a bare `wave 1: 0`
        also reads, so the bare digit alone \u2014 with no completion evidence beside it \u2014 is
        refused under its own name rather than silently admitted.
        """
        defects = wave_gate_record_defects(
            self.record("wave 1: 0"), waves=1, field=self.field
        )
        self.assertEqual(len(defects), 1, defects)
        self.assertIn("wave 1", defects[0])
        self.assertIn("completion evidence", defects[0])

    def test_a_gate_measured_status_with_completion_evidence_is_admitted(self) -> None:
        """Companion to the round-15 refusal: a status the gate itself observed stays admitted."""
        self.assertEqual(
            wave_gate_record_defects(
                self.record("wave 1: 0 (marker present, log 42039B)"),
                waves=1,
                field=self.field,
            ),
            [],
        )

    def test_the_field_is_derived_from_the_published_template(self) -> None:
        self.assertIn(f"- **{self.field}:**", START_IMPL.read_text(encoding="utf-8"))

    def test_renaming_the_published_field_moves_the_readers_subject(self) -> None:
        """Negative control: the reader follows the template, not a hand-typed copy.

        Renaming the field in a copy of the skill text moves what the reader looks for,
        so a round record still written against the old label is refused. A reader with
        the label typed into this module would keep passing on the stale record.
        """
        skill = START_IMPL.read_text(encoding="utf-8")
        renamed = skill.replace(f"- **{self.field}:**", "- **Wave gate result:**", 1)
        moved = published_wave_gate_field(renamed)
        self.assertNotEqual(moved, self.field)
        stale = self.record("wave 1: 0 (marker present, log 1024B)")
        self.assertEqual(wave_gate_record_defects(stale, waves=1, field=self.field), [])
        self.assertEqual(len(wave_gate_record_defects(stale, waves=1, field=moved)), 1)

    def test_step_six_routes_the_status_into_the_published_field(self) -> None:
        """The orchestrator's half: the wave gate's status has a recorded home.

        Named against the derived field, so renaming the report field in the template
        without changing step 6 leaves step 6 pointing at a field the report shape no
        longer publishes — and reddens here instead of shipping.
        """
        text = " ".join(START_IMPL.read_text(encoding="utf-8").split())
        self.assertIn(
            f"Record that status in this round's report under **{self.field}**", text
        )
        self.assertIn(
            "a wave carrying no entry there is refused the way a missing worker "
            "record is",
            text,
        )

    def test_the_protocol_states_the_refusal_for_the_published_field(self) -> None:
        """Step 6 cites the protocol for this refusal; bind the two textually.

        The protocol names the report field it refuses on, so a rename in the skill
        that never reaches the protocol reddens rather than leaving the citation
        pointing at a rule about a field the report shape no longer has.
        """
        protocol = " ".join(WORKER_PROTOCOL.read_text(encoding="utf-8").split())
        self.assertIn(f"`**{self.field}:**`", protocol)
        self.assertIn(
            "is **missing** in exactly the sense a missing worker record is", protocol
        )
        self.assertIn("blocked \u2014 {exact reason}", protocol)
        self.assertIn("carrying no reason is refused as malformed", protocol)

    def test_a_template_publishing_no_wave_gate_field_is_a_reader_defect(self) -> None:
        skill = START_IMPL.read_text(encoding="utf-8")
        without = skill.replace(f"- **{self.field}:**", "- **Ownership tail:**", 1)
        with self.assertRaises(WaveGateFieldError):
            published_wave_gate_field(without)


# --- OP-02: the wave-gate field reader reaches produced implementation reports -------
#
# The source report's exact role shape is `docs/impl-guides/*-impl-report-*.md`, not
# the narrower end-of-name regex used by another report reader.  `tracked_report_corpus`
# is the guide sweep's composed HEAD/index inventory: committed additions after this
# rule's boundary plus guide-shaped paths staged as new.  The existing reader is asked
# only for its missing-field class here.  Older reports that carry the field in a shape
# the round-record parser cannot validate are not this card's subject; changing that
# parser would widen the already-correct rule.
WAVE_GATE_FIELD_RULE_COMMIT = "02e008ef0d530d60a5dfeb0b31d98382a0132361"
WAVE_GATE_FIELD_REPORT_ROLE = re.compile(r"-impl-report-.*\.md$")
WAVE_GATE_FIELD_BASELINE_KEY = "wave_gate_field"
WAVE_GATE_FIELD_MISSING = "wave 1: the round record carries no wave gate exit status"
WAVE_GATE_FIELD_FIXTURE = (
    SKILL_ROOT
    / "tests"
    / "fixtures"
    / "runtime-execution"
    / "guide-plan-defect-baseline.json"
)


def live_wave_gate_field_sweep() -> dict[str, list[str]]:
    """Read the missing-field class over the live post-rule report corpus."""
    corpus = tracked_report_corpus(
        WAVE_GATE_FIELD_RULE_COMMIT,
        prefix="docs/impl-guides/",
        role=WAVE_GATE_FIELD_REPORT_ROLE,
        subtree="docs/impl-guides",
        root=SKILL_ROOT,
    )
    if corpus is None:
        raise unittest.SkipTest(
            "no Git work tree, or the wave-gate field boundary cannot be derived"
        )
    field = published_wave_gate_field(START_IMPL.read_text(encoding="utf-8"))
    live: dict[str, list[str]] = {}
    for record, report in corpus[0]:
        defects = wave_gate_record_defects(report, waves=1, field=field)
        missing = [
            defect
            for defect in defects
            if defect == WAVE_GATE_FIELD_MISSING and f"- **{field}:**" not in report
        ]
        if missing:
            live[record] = missing
    return live


def wave_gate_field_ceiling() -> dict[str, list[str]]:
    """Return the separate per-report ceiling mapping from the shared fixture."""
    mapping = load_fixture(WAVE_GATE_FIELD_FIXTURE.name).get(
        WAVE_GATE_FIELD_BASELINE_KEY
    )
    if not isinstance(mapping, dict):
        raise AssertionError(
            f"fixture has no object-valued {WAVE_GATE_FIELD_BASELINE_KEY} mapping"
        )
    reports = mapping.get("reports")
    if not isinstance(reports, dict) or any(
        not isinstance(record, str)
        or not isinstance(defects, list)
        or not all(isinstance(defect, str) for defect in defects)
        for record, defects in reports.items()
    ):
        raise AssertionError("wave-gate field ceiling has malformed reports")
    return reports


def wave_gate_field_ceiling_failures(
    live: dict[str, list[str]], recorded: dict[str, list[str]]
) -> list[str]:
    """Apply the existing multiplicity ceiling to the live missing-field defects."""
    return [
        failure
        for record in sorted(live)
        for failure in guide_plan_baseline_failures(
            record, live[record], recorded.get(record, [])
        )
    ]


class LiveWaveGateFieldTests(unittest.TestCase):
    """The existing wave-gate reader is exercised against produced reports."""

    def test_the_live_post_rule_reports_fit_their_per_report_ceiling(self) -> None:
        live = live_wave_gate_field_sweep()
        recorded = wave_gate_field_ceiling()
        self.assertEqual(len(live), 12)
        self.assertEqual(set(live), set(recorded))
        self.assertEqual(
            trimmed_guide_plan_baseline(recorded, live),
            recorded,
            "every recorded ceiling must still be produced by the live reader",
        )
        self.assertEqual(wave_gate_field_ceiling_failures(live, recorded), [])

    def test_a_staged_new_report_without_the_field_is_refused(self) -> None:
        record = "docs/impl-guides/synthetic-impl-report-20260908-9999.md"
        report = "# Implementation Report — synthetic\n\n## Summary\n"
        with mock.patch(
            __name__ + ".tracked_report_corpus",
            return_value=([(record, report)], []),
        ):
            live = live_wave_gate_field_sweep()
        recorded = wave_gate_field_ceiling()
        self.assertEqual(live, {record: [WAVE_GATE_FIELD_MISSING]})
        self.assertEqual(recorded.get(record, []), [])
        failures = wave_gate_field_ceiling_failures(live, recorded)
        self.assertEqual(len(failures), 1, failures)
        self.assertIn(record, failures[0])

    def test_a_report_with_the_field_is_not_refused(self) -> None:
        record = "docs/impl-guides/synthetic-impl-report-20260908-9998.md"
        field = published_wave_gate_field(START_IMPL.read_text(encoding="utf-8"))
        report = f"# Implementation Report — synthetic\n\n- **{field}:** wave 1: 0\n"
        with mock.patch(
            __name__ + ".tracked_report_corpus",
            return_value=([(record, report)], []),
        ):
            self.assertEqual(live_wave_gate_field_sweep(), {})

    def test_a_pre_rule_report_is_out_of_scope(self) -> None:
        record = "docs/impl-guides/synthetic-impl-report-20260808-9999.md"
        report = "# Implementation Report — historical\n\n## Summary\n"
        with mock.patch(
            __name__ + ".tracked_report_corpus",
            return_value=([], [(record, report)]),
        ):
            self.assertEqual(live_wave_gate_field_sweep(), {})


# F-69's other half: the exclusion clause must name both the backgrounded-launch class and
# the harness-notification class in *both* writer files, not just one. Mirrors
# `gate_repetition_defects` in `tests/test_lightweight_contract.py`: both copies are read as
# a pair, so deleting either clause from either file reddens by name instead of passing on
# the surviving copy.
BACKGROUND_EXCLUSION_FILES = (
    "references/worker-execution-protocol.md",
    "start-impl/SKILL.md",
)
BACKGROUND_LAUNCH_EXCLUSION = re.compile(
    r"backgrounded\s+launch's\s+own\s+return", re.IGNORECASE
)
HARNESS_NOTIFICATION_EXCLUSION = re.compile(
    r"harness\s+completion\s+notification\s+for\s+the\s+launching\s+process",
    re.IGNORECASE,
)


def background_exclusion_defects(texts: dict[str, str]) -> list[str]:
    """Both copies must exclude a backgrounded launch's return and a harness notification.

    Soft wraps are collapsed first, exactly as `gate_repetition_defects` does: both
    copies wrap, and a Markdown soft wrap is one line to a reader.
    """
    defects: list[str] = []
    for name, raw in sorted(texts.items()):
        text = " ".join(raw.split())
        if not BACKGROUND_LAUNCH_EXCLUSION.search(text):
            defects.append(f"{name} never excludes a backgrounded launch's own return")
        if not HARNESS_NOTIFICATION_EXCLUSION.search(text):
            defects.append(
                f"{name} never excludes a harness completion notification for the "
                "launching process"
            )
    return defects


class BackgroundLaunchExclusionTests(unittest.TestCase):
    """F-69: the wave-gate contract excludes a backgrounded launch, not only a compound command."""

    def shipped(self) -> dict[str, str]:
        return {
            name: (SKILL_ROOT / name).read_text(encoding="utf-8")
            for name in BACKGROUND_EXCLUSION_FILES
        }

    def test_both_copies_exclude_a_backgrounded_launch_and_a_harness_notification(
        self,
    ) -> None:
        self.assertEqual(background_exclusion_defects(self.shipped()), [])

    def test_deleting_the_backgrounded_launch_clause_from_either_file_reddens(
        self,
    ) -> None:
        for name in BACKGROUND_EXCLUSION_FILES:
            texts = self.shipped()
            texts[name] = BACKGROUND_LAUNCH_EXCLUSION.sub("removed", texts[name])
            defects = background_exclusion_defects(texts)
            self.assertTrue(any(name in defect for defect in defects), (name, defects))

    def test_deleting_the_harness_notification_clause_from_either_file_reddens(
        self,
    ) -> None:
        for name in BACKGROUND_EXCLUSION_FILES:
            texts = self.shipped()
            texts[name] = HARNESS_NOTIFICATION_EXCLUSION.sub("removed", texts[name])
            defects = background_exclusion_defects(texts)
            self.assertTrue(any(name in defect for defect in defects), (name, defects))


if __name__ == "__main__":
    unittest.main()
