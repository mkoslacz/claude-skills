from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tests.test_report_content_contract import tracked_report_corpus
from tools.report_preflight import (
    WaveGateFieldError,
    published_wave_gate_field,
    wave_gate_record_defects,
)
from tools.worker_terminal_record import (
    SCHEMA,
    CommittedReport,
    WorkerReceiptError,
    _writer_provenance,
    absent_writer_heads,
    canonical_json,
    collect_receipts,
    committed_report_errors,
    lifecycle_apart,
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

    def test_lifecycle_apart_requires_only_lifecycle_paths_on_a_descendant(
        self,
    ) -> None:
        history = self.history
        older = history.report_head
        lifecycle = history.root / "docs/cycle-state/x.md"
        lifecycle.parent.mkdir(parents=True)
        lifecycle.write_text("reservation\n")
        newer = history.commit("lifecycle reservation")
        self.assertTrue(lifecycle_apart(history.root, older, newer))

        source = history.root / "src/x.py"
        source.parent.mkdir(parents=True)
        source.write_text("source change\n")
        source_change = history.commit("source change")
        self.assertFalse(lifecycle_apart(history.root, newer, source_change))
        self.assertFalse(lifecycle_apart(history.root, source_change, newer))

    def test_writer_union_starts_at_newest_lifecycle_apart_card_base(self) -> None:
        history = self.history
        older = history.report_head
        reservation = history.root / "docs/cycle-state/reservation.md"
        reservation.parent.mkdir(parents=True)
        reservation.write_text("reservation\n")
        newer = history.commit("second reservation")

        def writer(name: str, path: str, base: str) -> tuple[str, dict[str, object]]:
            worktree = history.root.parent / name
            history.git("worktree", "add", "--detach", str(worktree), base)
            (worktree / path).parent.mkdir(parents=True, exist_ok=True)
            (worktree / path).write_text(f"{name}\n")
            history.git("add", "--", path, root=worktree)
            history.git("commit", "-qm", name, root=worktree)
            head = history.git("rev-parse", "HEAD", root=worktree)
            receipt = {
                "actual_changed_paths": [path],
                "cards": ["IMPL-1"],
                "collector_status": "normal",
                "expected_base": base,
                "final_head": head,
                "owner": name,
                "schema": SCHEMA,
                "terminal_state": "complete",
                "workspace_closeout": "clean",
            }
            return head, receipt

        first, first_receipt = writer("writer-a", "src/a.py", older)
        second, second_receipt = writer("writer-b", "src/b.py", newer)
        history.git("cherry-pick", first)
        history.git("cherry-pick", second)
        admitted = history.git("rev-parse", "HEAD")

        validate_writer_provenance(
            history.root, [first_receipt, second_receipt], admitted
        )

    def test_writer_union_keeps_an_unowned_source_change_between_card_bases(
        self,
    ) -> None:
        history = self.history
        older = history.report_head
        unowned = history.root / "src" / "unowned.py"
        unowned.parent.mkdir(parents=True)
        unowned.write_text("unowned source\n")
        history.commit("unowned source change")
        reservation = history.root / "docs/cycle-state/reservation.md"
        reservation.parent.mkdir(parents=True)
        reservation.write_text("reservation\n")
        newer = history.commit("lifecycle reservation after source change")

        def writer(name: str, path: str, base: str) -> tuple[str, dict[str, object]]:
            worktree = history.root.parent / f"{name}-non-lifecycle"
            history.git("worktree", "add", "--detach", str(worktree), base)
            (worktree / path).parent.mkdir(parents=True, exist_ok=True)
            (worktree / path).write_text(f"{name}\n")
            history.git("add", "--", path, root=worktree)
            history.git("commit", "-qm", name, root=worktree)
            head = history.git("rev-parse", "HEAD", root=worktree)
            return head, {
                "actual_changed_paths": [path],
                "cards": ["IMPL-1"],
                "collector_status": "normal",
                "expected_base": base,
                "final_head": head,
                "owner": name,
                "schema": SCHEMA,
                "terminal_state": "complete",
                "workspace_closeout": "clean",
            }

        first, first_receipt = writer("writer-a", "src/a.py", older)
        second, second_receipt = writer("writer-b", "src/b.py", newer)
        history.git("cherry-pick", first)
        history.git("cherry-pick", second)
        admitted = history.git("rev-parse", "HEAD")

        with self.assertRaisesRegex(
            WorkerReceiptError,
            "admitted tree changed paths differ from terminal writer union",
        ):
            validate_writer_provenance(
                history.root, [first_receipt, second_receipt], admitted
            )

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


class NetZeroWriterUnionTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.history = WriterHistory(Path(temporary.name))

    def repair_receipt(self, value: str) -> tuple[Path, dict[str, object]]:
        history = self.history
        repair = history.root.parent / "repair"
        history.git("worktree", "add", "--detach", str(repair), history.worker_head)
        for path in history.paths:
            (repair / path).write_text(
                value if path == history.paths[0] else "before\n"
            )
        history.git("add", ".", root=repair)
        history.git("-c", "user.name=Repair", "commit", "-qm", "repair", root=repair)
        head = history.git("rev-parse", "HEAD", root=repair)
        return repair, {
            "actual_changed_paths": history.paths,
            "cards": ["IMPL-1"],
            "collector_status": "normal",
            "expected_base": history.worker_head,
            "final_head": head,
            "owner": "worker:repair",
            "schema": SCHEMA,
            "terminal_state": "complete",
            "workspace_closeout": "clean",
        }

    def planned_receipt(self) -> dict[str, object]:
        receipt = self.history.receipt()
        receipt["cards"] = ["IMPL-1"]
        return receipt

    def test_one_card_base_keeps_the_gap_collection_base(self) -> None:
        history = self.history
        gap_receipt = history.receipt(report=True)
        unreceipted = history.root / "src" / "q.py"
        unreceipted.parent.mkdir(parents=True)
        unreceipted.write_text("temporary source change\n")
        card_base = history.commit("unreceipted source change")

        writer = history.root.parent / "one-card-writer"
        history.git("worktree", "add", "--detach", str(writer), card_base)
        card_path = history.paths[0]
        (writer / card_path).write_text("one card output\n")
        history.git("add", "--", card_path, root=writer)
        history.git("commit", "-qm", "one card", root=writer)
        card_head = history.git("rev-parse", "HEAD", root=writer)
        card_receipt = {
            "actual_changed_paths": [card_path],
            "cards": ["IMPL-1"],
            "collector_status": "normal",
            "expected_base": card_base,
            "final_head": card_head,
            "owner": "writer-one-card",
            "schema": SCHEMA,
            "terminal_state": "complete",
            "workspace_closeout": "clean",
        }

        history.git("cherry-pick", card_head)
        unreceipted.unlink()
        history.commit("unreceipted source restore")
        admitted = history.git("rev-parse", "HEAD")

        validate_writer_provenance(history.root, [gap_receipt, card_receipt], admitted)

    def replayed_restoration(self) -> tuple[Path, str, str, dict[str, object]]:
        history = self.history
        repair_worktree = history.root.parent / "replay-repair"
        history.git(
            "worktree", "add", "--detach", str(repair_worktree), history.integrated_head
        )
        for path in history.paths:
            (repair_worktree / path).write_text("before\n")
        history.git("add", ".", root=repair_worktree)
        history.git(
            "-c", "user.name=Repair", "commit", "-qm", "repair", root=repair_worktree
        )
        repair_head = history.git("rev-parse", "HEAD", root=repair_worktree)
        repair = {
            "actual_changed_paths": history.paths,
            "cards": ["IMPL-1"],
            "collector_status": "normal",
            "expected_base": history.integrated_head,
            "final_head": repair_head,
            "owner": "worker:repair",
            "schema": SCHEMA,
            "terminal_state": "complete",
            "workspace_closeout": "clean",
        }
        replay = history.root.parent / "replay"
        history.git("worktree", "add", "--detach", str(replay), history.integrated_head)
        history.git(
            "-c",
            "user.name=Integrator",
            "cherry-pick",
            str(repair["final_head"]),
            root=replay,
        )
        admitted = history.git("rev-parse", "HEAD", root=replay)
        (replay / "report.md").write_text("committed replay report\n")
        history.git("add", "--", "report.md", root=replay)
        history.git("-c", "user.name=Reporter", "commit", "-qm", "report", root=replay)
        recorded_from = history.git("rev-parse", "HEAD", root=replay)
        return replay, admitted, recorded_from, repair

    def test_planned_writer_and_repair_that_restores_paths_are_admitted(self) -> None:
        history = self.history
        _, repair = self.repair_receipt("before\n")
        validate_writer_provenance(
            history.root,
            [self.planned_receipt(), repair],
            str(repair["final_head"]),
        )

    def test_dropping_the_repair_receipt_refuses_the_same_net_zero_history(
        self,
    ) -> None:
        history = self.history
        _, repair = self.repair_receipt("before\n")

        with self.assertRaises(WorkerReceiptError) as caught:
            validate_writer_provenance(
                history.root,
                [self.planned_receipt()],
                str(repair["final_head"]),
            )

        self.assertEqual(
            str(caught.exception),
            "admitted tree changed paths differ from terminal writer union: "
            "only in the admitted tree (0): none; only in the writer union "
            "(10): owned-0.txt, owned-1.txt, owned-2.txt, owned-3.txt, "
            "owned-4.txt, owned-5.txt, owned-6.txt, owned-7.txt, owned-8.txt, "
            "owned-9.txt",
        )

    def test_unattributed_commit_refuses_with_the_union_message(self) -> None:
        history = self.history
        path = history.root.parent / "unattributed"
        history.git("worktree", "add", "--detach", str(path), history.worker_head)
        (path / "unattributed.txt").write_text("outside writer union\n")
        history.git("add", "unattributed.txt", root=path)
        history.git(
            "-c", "user.name=Integrator", "commit", "-qm", "unattributed", root=path
        )
        admitted = history.git("rev-parse", "HEAD", root=path)
        with self.assertRaises(WorkerReceiptError) as caught:
            validate_writer_provenance(history.root, [history.receipt()], admitted)
        self.assertEqual(
            str(caught.exception),
            "admitted tree changed paths differ from terminal writer union: "
            "only in the admitted tree (1): unattributed.txt; only in the "
            "writer union (0): none",
        )

    def test_dropped_union_path_without_a_restoring_writer_refuses(self) -> None:
        history = self.history
        history.git("checkout", "-b", "landing", history.base)
        (history.root / history.paths[1]).write_text("worker output\n")
        history.commit("integration keeps one writer path")
        history.git(
            "-c",
            "user.name=Integrator",
            "merge",
            "-s",
            "ours",
            "--no-edit",
            history.worker_head,
        )
        admitted = history.git("rev-parse", "HEAD")

        with self.assertRaises(WorkerReceiptError) as caught:
            validate_writer_provenance(history.root, [history.receipt()], admitted)

        self.assertEqual(
            str(caught.exception),
            "admitted tree changed paths differ from terminal writer union: "
            "only in the admitted tree (0): none; only in the writer union "
            "(9): owned-0.txt, owned-2.txt, owned-3.txt, owned-4.txt, "
            "owned-5.txt, owned-6.txt, owned-7.txt, owned-8.txt, owned-9.txt",
        )

    def test_restoring_writer_with_a_third_value_does_not_excuse_the_path(self) -> None:
        history = self.history
        _, repair = self.repair_receipt("third value\n")
        restore = history.root.parent / "integration-restore"
        history.git(
            "worktree", "add", "--detach", str(restore), str(repair["final_head"])
        )
        (restore / history.paths[0]).write_text("before\n")
        history.git("add", history.paths[0], root=restore)
        history.git(
            "-c", "user.name=Integrator", "commit", "-qm", "restore", root=restore
        )
        admitted = history.git("rev-parse", "HEAD", root=restore)
        with self.assertRaises(WorkerReceiptError) as caught:
            validate_writer_provenance(
                history.root, [self.planned_receipt(), repair], admitted
            )
        self.assertEqual(
            str(caught.exception),
            "admitted tree changed paths differ from terminal writer union: "
            "only in the admitted tree (0): none; only in the writer union "
            "(1): owned-0.txt",
        )

    def test_unread_recorded_writers_do_not_excuse_net_zero_paths(self) -> None:
        history = self.history
        second = history.root.parent / "unread-writer"
        history.git("worktree", "add", "--detach", str(second), history.base)
        (second / history.paths[0]).write_text("unread output\n")
        history.git("add", history.paths[0], root=second)
        history.git("-c", "user.name=Unread", "commit", "-qm", "unread", root=second)
        second_head = history.git("rev-parse", "HEAD", root=second)
        unread = {
            "actual_changed_paths": [history.paths[0]],
            "cards": ["IMPL-1"],
            "collector_status": "normal",
            "expected_base": history.base,
            "final_head": second_head,
            "owner": "worker:unread",
            "schema": SCHEMA,
            "terminal_state": "complete",
            "workspace_closeout": "clean",
        }
        with self.assertRaises(WorkerReceiptError) as caught:
            _writer_provenance(
                history.root,
                [self.planned_receipt(), unread],
                history.base,
                recorded_from=history.base,
            )
        self.assertEqual(
            str(caught.exception),
            "admitted tree changed paths differ from terminal writer union: "
            "only in the admitted tree (0): none; only in the writer union "
            "(10): owned-0.txt, owned-1.txt, owned-2.txt, owned-3.txt, "
            "owned-4.txt, owned-5.txt, owned-6.txt, owned-7.txt, owned-8.txt, "
            "owned-9.txt",
        )

    def test_replay_rereads_present_nonancestor_writer_pair_and_admits_restoration(
        self,
    ) -> None:
        replay, admitted, recorded_from, repair = self.replayed_restoration()
        history = self.history
        receipts = [self.planned_receipt(), repair]

        for receipt in receipts:
            self.assertEqual(
                history.git(
                    "cat-file", "-e", f"{receipt['final_head']}^{{commit}}", root=replay
                ),
                "",
            )
            self.assertNotEqual(
                subprocess.run(
                    [
                        "git",
                        "-C",
                        str(replay),
                        "merge-base",
                        "--is-ancestor",
                        str(receipt["final_head"]),
                        recorded_from,
                    ],
                    capture_output=True,
                    check=False,
                ).returncode,
                0,
            )

        _writer_provenance(replay, receipts, admitted, recorded_from=recorded_from)

    def test_replay_reread_rejects_a_nonancestor_receipt_with_forged_paths(
        self,
    ) -> None:
        replay, admitted, recorded_from, repair = self.replayed_restoration()
        planned = self.planned_receipt()
        planned["actual_changed_paths"] = [*self.history.paths, "forged.txt"]

        with self.assertRaises(WorkerReceiptError) as caught:
            _writer_provenance(
                replay,
                [planned, repair],
                admitted,
                recorded_from=recorded_from,
            )

        self.assertEqual(
            str(caught.exception),
            "writer 'writer-a' provenance changed paths differ from terminal commit",
        )


class UnionRefusalNamesBothSidesTests(unittest.TestCase):
    """`docs/audits/pragmatic-review-report-v127.md#CR-02`: the refusal names its paths."""

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.history = WriterHistory(Path(temporary.name))

    def test_paths_only_in_the_admitted_tree_are_named_and_capped(self) -> None:
        history = self.history
        for name in ("extra-a.txt", "extra-b.txt"):
            (history.root / name).write_text("integration only\n")
        admitted = history.commit("an integration commit no collection covers")
        anchor = {
            "actual_changed_paths": [],
            "cards": [],
            "collector_status": "no-op",
            "expected_base": history.base,
            "final_head": history.base,
            "owner": "anchor",
            "schema": SCHEMA,
            "terminal_state": "complete",
            "workspace_closeout": "clean",
        }
        with self.assertRaises(WorkerReceiptError) as caught:
            validate_writer_provenance(
                history.root, [anchor, history.receipt(report=True)], admitted
            )
        self.assertEqual(
            str(caught.exception),
            "admitted tree changed paths differ from terminal writer union: "
            "only in the admitted tree (12): extra-a.txt, extra-b.txt, "
            + ", ".join(f"owned-{number}.txt" for number in range(8))
            + ", +2 more; only in the writer union (0): none",
        )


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


class AbsentWriterHeadTests(unittest.TestCase):
    """The writer commits of passing admissions that no longer exist."""

    def test_one_git_process_names_each_reports_absent_heads(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        history = PrunedWriterHistory(Path(temporary.name))
        history.prune()
        rows = history.record["admitted_writer_rows"]
        held = {**history.record, "admitted_writer_rows": rows[:1]}
        bare = {
            "admitted_writer_rows": [
                {key: row[key] for key in ("owner", "final_head")} for row in rows
            ]
        }
        admissions = {
            path: canonical_json(record)
            for path, record in (
                ("docs/a.md", history.record),
                ("docs/b.md", history.record),
                ("docs/held.md", held),
                ("docs/bare.md", bare),
            )
        }
        absent = [(owner, history.writer_heads[owner]) for owner, _ in history.WRITERS]
        with mock.patch.object(subprocess, "run", wraps=subprocess.run) as run:
            found = absent_writer_heads(history.root, admissions)
            self.assertEqual(1, run.call_count)
            without = {"docs/bare.md": admissions["docs/bare.md"]}
            self.assertEqual({}, absent_writer_heads(history.root, without))
            self.assertEqual(1, run.call_count)
        self.assertEqual({"docs/a.md": absent, "docs/b.md": absent}, found)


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

    def test_a_blob_none_partial_clone_proves_the_claim_without_fetching(
        self,
    ) -> None:
        """The copy check reads object IDs only, so a partial clone never fetches.

        Measured on a consumer's blob:none clone: the ``--find-object`` walk
        prefetched every blob in history (pack 1.2 -> 10 GiB, disk full twice).
        """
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
        history.commit("merge evil, creating a report in the merge itself")
        copy = "docs/audits/merge-copy-verify-report-20260101-0400.md"
        (history.root / copy).write_bytes(data)
        history.commit("copy the merge-created report")
        history.git("config", "uploadpack.allowFilter", "true")
        partial = history.root.parent / "partial"
        history.git(
            "clone",
            "-q",
            "--no-checkout",
            "--filter=blob:none",
            f"file://{history.root}",
            str(partial),
        )

        def missing() -> int:
            listed = subprocess.run(
                ["git", "-C", str(partial), "rev-list", "--objects", "--all"]
                + ["--missing=print"],
                check=True,
                capture_output=True,
                text=True,
                env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
            ).stdout.splitlines()
            return sum(line.startswith("?") for line in listed)

        before = missing()
        self.assertGreater(before, 0)
        claims = (history.report, CommittedReport(copy, data))
        expected = [self.refusal(claim) for claim in claims]
        self.assertEqual(expected[0], (history.git("rev-parse", "HEAD"), []))
        self.assertIsNone(expected[1][0])
        lazy = {k: v for k, v in os.environ.items() if k != "GIT_NO_LAZY_FETCH"}
        with mock.patch.dict(os.environ, lazy, clear=True):
            read = [committed_report_errors(partial, claim) for claim in claims]
        self.assertEqual(read, expected)
        self.assertEqual(missing(), before)

    def test_a_treeless_partial_clone_is_refused_without_fetching(self) -> None:
        history = self.history
        history.git("config", "uploadpack.allowFilter", "true")
        treeless = history.root.parent / "treeless"
        history.git(
            "clone",
            "-q",
            "--no-checkout",
            "--filter=tree:0",
            f"file://{history.root}",
            str(treeless),
        )

        def missing() -> int:
            listed = subprocess.run(
                ["git", "-C", str(treeless), "rev-list", "--objects", "--all"]
                + ["--missing=print"],
                check=True,
                capture_output=True,
                text=True,
                env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
            ).stdout.splitlines()
            return sum(line.startswith("?") for line in listed)

        before = missing()
        self.assertGreater(before, 0)
        lazy = {k: v for k, v in os.environ.items() if k != "GIT_NO_LAZY_FETCH"}
        with mock.patch.dict(os.environ, lazy, clear=True):
            result = committed_report_errors(treeless, history.report)
        self.assertIsNone(result[0])
        self.assertEqual(len(result[1]), 1)
        self.assertEqual(missing(), before)

    def test_a_history_git_cannot_read_here_is_refused_by_name(self) -> None:
        history = self.history
        directory = "unreadable-history"
        (history.root / directory).mkdir()
        (history.root / directory / "other.txt").write_text("unrelated tree\n")
        head = history.commit("add an unrelated directory")
        self.assertEqual(self.refusal(history.report), (head, []))

        tree = history.git("rev-parse", f"{head}:{directory}")
        loose_tree = history.root / ".git" / "objects" / tree[:2] / tree[2:]
        self.assertTrue(loose_tree.is_file())
        loose_tree.unlink()
        self.assertEqual(
            self.refusal(history.report),
            (
                None,
                [
                    f"{history.REPORT}: the history of {head} is not readable here "
                    "without fetching"
                ],
            ),
        )

    def test_an_octopus_merge_counts_a_blob_it_creates_and_none_it_carries(
        self,
    ) -> None:
        history = self.history
        branches = []
        for number in range(3):
            branch = f"octopus-{number}"
            history.git("checkout", "-q", "-b", branch, history.report_commit)
            (history.root / f"{branch}.txt").write_text(f"{branch}\n")
            history.commit(f"commit {branch}")
            history.git("checkout", "-q", "main")
            branches.append(branch)
        history.git("merge", "-q", "--no-commit", *branches)
        data = b"# an octopus-created report\n"
        original = "docs/audits/octopus-created-verify-report-20260101-0300.md"
        (history.root / original).parent.mkdir(parents=True, exist_ok=True)
        (history.root / original).write_bytes(data)
        merge = history.commit("octopus merge creates a report")
        self.assertEqual(len(history.git("rev-parse", f"{merge}^@").split()), 3)

        copy = "docs/audits/octopus-copy-verify-report-20260101-0400.md"
        (history.root / copy).write_bytes(data)
        copied_at = history.commit("copy the octopus-created report")
        self.assertEqual(self.refusal(history.report), (copied_at, []))
        self.assertEqual(
            self.refusal(CommittedReport(copy, data)),
            (
                None,
                [
                    f"{copy}: its blob occurs outside the commit that added it "
                    "(a rewrite, copy or move)"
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
    def test_normalize_ownership_leaves_overlap_admission_to_collect(self) -> None:
        for roles in (
            (None, "integration"),
            ("integration", None),
            (None, None),
            ("integration", "integration"),
            (None, "repair"),
            (None, None, "integration"),
            (None, "integration", "integration"),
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
                ownership, errors = normalize_ownership(entries)
                self.assertFalse(errors)
                self.assertEqual(len(ownership), len(roles))
                self.assertTrue(
                    all(
                        row["owned_paths"] == ["shared.py"]
                        for row in ownership.values()
                    )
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

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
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
        self.assertIn("one with no reason is malformed", protocol)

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
WAVE_GATE_FIELD_MISSING = "wave 1: the round record carries no wave gate exit status"


def live_wave_gate_field_sweep() -> dict[str, list[str]]:
    """Read the missing-field class over the gate's one post-rule report.

    `tracked_report_corpus` selects the staged report, else the newest report of the
    role (operator decisions D2-A and D3-A); no historical report is swept or waived.
    """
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


class LiveWaveGateFieldTests(unittest.TestCase):
    """The existing wave-gate reader is exercised against produced reports.

    The live sweep itself runs in `tests/test_report_content_contract_2.py`, a reader
    the report roles' staged gates run (OP-01 of
    `docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md`); these
    fixture tests keep the sweep's own behaviour pinned here.
    """

    def test_a_staged_new_report_without_the_field_is_refused(self) -> None:
        record = "docs/impl-guides/synthetic-impl-report-20260908-9999.md"
        report = "# Implementation Report — synthetic\n\n## Summary\n"
        with mock.patch(
            __name__ + ".tracked_report_corpus",
            return_value=([(record, report)], []),
        ):
            live = live_wave_gate_field_sweep()
        self.assertEqual(live, {record: [WAVE_GATE_FIELD_MISSING]})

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
