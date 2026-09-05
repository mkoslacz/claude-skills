"""Generated round inputs must account for real delivered bytes and write time."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch

from tools import round_evidence as evidence
from tools import tier_honouring as tier
from tools.worker_terminal_record import (
    WorkerReceiptError,
    collect_receipts,
    validate_writer_provenance,
)


ROOT = Path(__file__).resolve().parents[1]
ROUND2_BASE = "ace79f793c435a211f7d6af97602ad8e07bc72a9"
ROUND2_WRITER = "3bb6811b922ba58d409245d62ed4f2e307975353"
ROUND2_GUIDE = (
    ROOT
    / "docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300.md"
)


def guide(*agents: tuple[str, str, str]) -> str:
    return (
        "**Start profile:** default\n\n## Execution plan\n\n### Guide execution wave 1 (parallel)\n"
        + "".join(
            f"- **{name} — Workstream X: fixture** — {card} — files: `{path}` — complexity: M — reasoning: high\n"
            for name, card, path in agents
        )
    )


class RoundEvidenceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name) / "repo"
        self.root.mkdir()
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "fixture")
        (self.root / "base").write_text("base\n")
        self.base = self.commit("base")

    def git(self, *args: str) -> str:
        return evidence.git(self.root, *args).decode().strip()

    def commit(self, message: str) -> str:
        self.git("add", "-A")
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def native(self, owner: str = "worker:A", *, terminal: bool = True) -> Path:
        path = Path(self.directory.name) / f"{owner.replace(':', '-')}.jsonl"
        records = [
            {
                "type": "session_meta",
                "timestamp": "2026-09-05T10:00:00Z",
                "payload": {"session_id": owner},
            }
        ]
        if terminal:
            records.append({"type": "event_msg", "payload": {"type": "task_complete"}})
        path.write_text("\n".join(json.dumps(row) for row in records))
        return path

    def capture(
        self, agent: str = "Agent 1", owner: str = "worker:A", base: str | None = None
    ) -> dict:
        return evidence.capture(
            self.root,
            base or self.base,
            agent=agent,
            runtime="codex",
            record=self.native(owner),
        )

    def historical_snapshot(
        self, owner: str, base: str, head: str, agent: str | None
    ) -> dict:
        before, after = evidence.tree(ROOT, base), evidence.tree(ROOT, head)
        return {
            "owner": owner,
            "agent": agent,
            "expected_base": base,
            "observed_head": base if agent else head,
            "committed": not agent,
            "terminal_state": "complete",
            "workspace": str(Path(self.directory.name) / "closed"),
            "produced_entries": {
                p: after.get(p)
                for p in before.keys() | after.keys()
                if before.get(p) != after.get(p)
            },
        }

    def test_real_round_two_requires_its_integration_writer(self) -> None:
        head = evidence.git(ROOT, "rev-parse", "92ec746^{commit}").decode().strip()
        worker = self.historical_snapshot(
            "codex:A", ROUND2_BASE, ROUND2_WRITER, "Agent 1"
        )
        integration = self.historical_snapshot(
            "orchestrator:integration", ROUND2_WRITER, head, None
        )
        result = evidence.generate_round(
            ROOT, ROUND2_GUIDE.read_text(), 1, [worker, integration], head
        )
        receipts = result["receipts"]
        self.assertEqual(
            [len(row["actual_changed_paths"]) for row in receipts], [12, 8]
        )
        self.assertEqual(receipts[0]["final_head"], ROUND2_WRITER)
        validate_writer_provenance(ROOT, receipts, admitted_head=head)
        gated = collect_receipts(
            result["manifest"],
            ROUND2_BASE,
            "isolated",
            result["terminal_records"],
            sorted(
                {p for receipt in receipts for p in receipt["actual_changed_paths"]}
            ),
            root=ROOT,
        )
        self.assertEqual(list(gated), receipts)
        validate_writer_provenance(ROOT, gated, admitted_head=head)
        with self.assertRaisesRegex(
            WorkerReceiptError,
            "admitted tree changed paths differ from terminal writer union",
        ):
            evidence.generate_round(ROOT, ROUND2_GUIDE.read_text(), 1, [worker], head)

    def test_uncommitted_capture_resolves_the_orchestrators_produced_commit(
        self,
    ) -> None:
        (self.root / "code.py").write_text("output\n")
        snapshot = self.capture()
        self.assertFalse(snapshot["committed"])
        self.assertEqual(snapshot["observed_head"], self.base)
        produced = self.commit("integrate returned output")
        result = evidence.generate_round(
            self.root, guide(("Agent 1", "IMPL-1", "code.py")), 1, [snapshot], produced
        )
        self.assertEqual(result["receipts"][0]["final_head"], produced)

    def test_committed_capture_keeps_the_workers_own_commit(self) -> None:
        (self.root / "code.py").write_text("output\n")
        produced = self.commit("worker commit")
        snapshot = self.capture()
        self.assertTrue(snapshot["committed"])
        # An empty integration commit changes the admitted SHA, not writer identity.
        self.git("commit", "--allow-empty", "-qm", "integration")
        result = evidence.generate_round(
            self.root,
            guide(("Agent 1", "IMPL-1", "code.py")),
            1,
            [snapshot],
            self.git("rev-parse", "HEAD"),
        )
        self.assertEqual(result["receipts"][0]["final_head"], produced)

    def test_two_writers_and_a_noop_each_receive_a_receipt(self) -> None:
        (self.root / "a.py").write_text("A")
        first_head = self.commit("A")
        first = self.capture()
        (self.root / "b.py").write_text("B")
        head = self.commit("B")
        second = self.capture("Agent 2", "worker:B", first_head)
        noop = self.capture("Agent 3", "worker:C", head)
        result = evidence.generate_round(
            self.root,
            guide(
                ("Agent 1", "IMPL-1", "a.py"),
                ("Agent 2", "IMPL-2", "b.py"),
                ("Agent 3", "IMPL-3", "unused.py"),
            ),
            1,
            [first, second, noop],
            head,
        )
        self.assertEqual(len(result["receipts"]), 3)
        self.assertEqual(result["receipts"][2]["collector_status"], "no-op")
        self.assertEqual(result["receipts"][2]["actual_changed_paths"], [])

    def test_capture_retains_deletion_rename_binary_mode_and_new_paths(self) -> None:
        (self.root / "old").write_bytes(b"\x00old")
        base = self.commit("old file")
        (self.root / "old").rename(self.root / "new name")
        (self.root / "new name").chmod(0o755)
        snapshot = self.capture(base=base)
        self.assertEqual(set(snapshot["produced_entries"]), {"old", "new name"})
        self.assertIsNone(snapshot["produced_entries"]["old"])
        self.assertTrue(
            snapshot["produced_entries"]["new name"].startswith("100755 blob ")
        )
        head = self.commit("rename")
        self.assertEqual(
            evidence.resolve_produced_commit(self.root, snapshot, head), head
        )

    def test_two_uncommitted_linked_writers_resolve_their_separate_produced_commits(
        self,
    ) -> None:
        snapshots, produced = [], []
        for number, filename in ((1, "a.py"), (2, "b.py")):
            workspace = Path(self.directory.name) / str(number)
            self.git("worktree", "add", "--detach", str(workspace), self.base)
            (workspace / filename).write_text(filename)
            snapshots.append(
                evidence.capture(
                    workspace,
                    self.base,
                    agent=f"Agent {number}",
                    runtime="codex",
                    record=self.native(f"worker:{number}"),
                )
            )
            evidence.git(workspace, "add", "--", filename)
            evidence.git(
                workspace, "commit", "-qm", "orchestrator commits returned bytes"
            )
            produced.append(
                evidence.git(workspace, "rev-parse", "HEAD").decode().strip()
            )
        for commit in produced:
            self.git("cherry-pick", commit)
        result = evidence.generate_round(
            self.root,
            guide(("Agent 1", "IMPL-1", "a.py"), ("Agent 2", "IMPL-2", "b.py")),
            1,
            snapshots,
            self.git("rev-parse", "HEAD"),
        )
        self.assertEqual([row["final_head"] for row in result["receipts"]], produced)

    def test_uncommitted_or_different_bytes_cannot_claim_clean_closeout(self) -> None:
        (self.root / "a.py").write_text("A")
        snapshot = self.capture()
        with self.assertRaisesRegex(evidence.RoundEvidenceError, "no commit matching"):
            evidence.resolve_produced_commit(self.root, snapshot, self.base)
        head = self.commit("A")
        (self.root / "a.py").write_text("B")
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "closeout is not clean"
        ):
            evidence.generate_round(
                self.root, guide(("Agent 1", "IMPL-1", "a.py")), 1, [snapshot], head
            )

    def test_missing_duplicate_and_outside_owner_captures_refuse(self) -> None:
        (self.root / "a.py").write_text("A")
        self.commit("A")
        snapshot = self.capture()
        text = guide(("Agent 1", "IMPL-1", "a.py"))
        head = self.git("rev-parse", "HEAD")
        for snapshots in ([], [snapshot, snapshot]):
            with (
                self.subTest(snapshots=len(snapshots)),
                self.assertRaisesRegex(evidence.RoundEvidenceError, "every wave agent"),
            ):
                evidence.generate_round(self.root, text, 1, snapshots, head)
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "outside guide ownership"
        ):
            evidence.generate_round(
                self.root, guide(("Agent 1", "IMPL-1", "b.py")), 1, [snapshot], head
            )

    def test_a_live_native_record_is_not_a_terminal_capture(self) -> None:
        with self.assertRaisesRegex(ValueError, "writer_terminal_evidence"):
            evidence.capture(
                self.root,
                self.base,
                agent="Agent 1",
                runtime="codex",
                record=self.native(terminal=False),
            )

    def test_integration_capture_derives_its_own_committed_paths(self) -> None:
        (self.root / "report.md").write_text("report")
        with self.assertRaisesRegex(evidence.RoundEvidenceError, "clean committed"):
            evidence.capture(
                self.root, self.base, integration_owner="orchestrator:integration"
            )
        head = self.commit("report")
        snapshot = evidence.capture(
            self.root, self.base, integration_owner="orchestrator:integration"
        )
        self.assertEqual(snapshot["observed_head"], head)
        self.assertEqual(set(snapshot["produced_entries"]), {"report.md"})

    def test_declaration_write_time_orders_both_sides_of_a_launch(self) -> None:
        path = Path(self.directory.name) / "guide.md"
        path.write_text(guide(("Agent 1", "IMPL-1", "a.py")))
        output = Path(self.directory.name) / "tier-resolution.json"
        calls = [
            {
                "agent": "Agent 1",
                "runtime": "codex",
                "record": "native.jsonl",
                "argv": [
                    "codex",
                    "exec",
                    "--cd",
                    ".",
                    "--model",
                    "model-a",
                    "-c",
                    "model_reasoning_effort=effort-1",
                    "--sandbox",
                    "workspace-write",
                ],
            }
        ]
        catalogue = Path(self.directory.name) / "models.json"
        catalogue.write_text(
            json.dumps(
                {
                    "data": [
                        {
                            "model": "model-a",
                            "supportedReasoningEfforts": [
                                {"reasoningEffort": "effort-1"}
                            ],
                        }
                    ],
                    "nextCursor": None,
                }
            )
        )
        calls[0]["catalogue"] = str(catalogue)
        before = datetime.now(UTC)
        with patch.object(
            evidence, "installed_codex_version", return_value="codex-cli 0.153.3"
        ):
            evidence.declare(path, 1, calls, output)
        after = datetime.now(UTC)
        declaration = tier.read_declaration(output)
        self.assertLessEqual(before, declaration.declared_at)
        self.assertLessEqual(declaration.declared_at, after)
        self.assertAlmostEqual(
            output.stat().st_mtime, declaration.declared_at.timestamp(), places=5
        )
        for offset, expected in ((-1, tier.EXIT_REFUSED), (1, tier.EXIT_OK)):
            record = tier.LaunchRecord(
                Path("native.jsonl"),
                "codex",
                ("IMPL-1",),
                None,
                "model-a",
                "effort-1",
                (declaration.declared_at + timedelta(seconds=offset)).isoformat(),
            )
            self.assertEqual(
                tier.compare(
                    tier.read_plan(path.read_text()), [record], declaration
                ).exit_code,
                expected,
            )
        with (
            self.assertRaises(FileExistsError),
            patch.object(
                evidence, "installed_codex_version", return_value="codex-cli 0.153.3"
            ),
        ):
            evidence.declare(path, 1, calls, output)
        output.unlink()
        with (
            self.assertRaisesRegex(ValueError, "DELEGATED_MODEL_UNREACHABLE"),
            patch.object(
                evidence, "installed_codex_version", return_value="codex-cli 0.151.0"
            ),
        ):
            evidence.declare(path, 1, calls, output)
        self.assertFalse(
            output.exists(), "preflight refusal must precede declaration and dispatch"
        )

    def test_launch_pair_requires_explicit_coordinates_and_supports_native_calls(
        self,
    ) -> None:
        self.assertEqual(
            evidence.launch_pair(
                {
                    "runtime": "claude",
                    "arguments": {"model": "model-a", "effort": "effort-1"},
                }
            ),
            ("model-a", "effort-1"),
        )
        for call in (
            {"runtime": "codex", "argv": ["codex", "exec"]},
            {"runtime": "claude", "arguments": {"model": "model-a"}},
        ):
            with (
                self.subTest(call=call),
                self.assertRaises(evidence.RoundEvidenceError),
            ):
                evidence.launch_pair(call)

    def test_cli_capture_and_collect_generate_the_same_consumer_shapes(self) -> None:
        (self.root / "a.py").write_text("A")
        head = self.commit("A")
        output = io.StringIO()
        with redirect_stdout(output):
            status = evidence.main(
                [
                    "capture",
                    "--root",
                    str(self.root),
                    "--expected-base",
                    self.base,
                    "--agent",
                    "Agent 1",
                    "--runtime",
                    "codex",
                    "--record",
                    str(self.native()),
                ]
            )
        self.assertEqual(status, 0)
        snapshot = Path(self.directory.name) / "capture.json"
        snapshot.write_text(output.getvalue())
        plan = Path(self.directory.name) / "guide.md"
        plan.write_text(guide(("Agent 1", "IMPL-1", "a.py")))
        output = io.StringIO()
        with redirect_stdout(output):
            status = evidence.main(
                [
                    "collect",
                    "--root",
                    str(self.root),
                    "--guide",
                    str(plan),
                    "--wave",
                    "1",
                    "--capture",
                    str(snapshot),
                    "--admitted-head",
                    head,
                ]
            )
        self.assertEqual(status, 0)
        result = json.loads(output.getvalue())
        self.assertEqual(set(result), {"manifest", "terminal_records", "receipts"})
        validate_writer_provenance(self.root, result["receipts"], head)
        with redirect_stderr(io.StringIO()):
            self.assertEqual(
                evidence.main(
                    [
                        "collect",
                        "--root",
                        str(self.root),
                        "--guide",
                        str(plan),
                        "--wave",
                        "2",
                        "--capture",
                        str(snapshot),
                        "--admitted-head",
                        head,
                    ]
                ),
                1,
            )


if __name__ == "__main__":
    unittest.main()
