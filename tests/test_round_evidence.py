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
from tools.protected_runtime_record import (
    ProtectedAdmissionError,
    _cli as protected_cli,
    produce_record,
)
from tools.worker_terminal_record import (
    WorkerReceiptError,
    collect_receipts,
    validate_writer_provenance,
)
from tests.test_launch_preconditions import seven_model_catalogue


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

    def test_declare_and_collect_admit_a_card_subset_of_a_wave(self) -> None:
        # A dirty repair launches one agent of a wave; the same card ids the phase
        # machine admitted it with select exactly that agent here.
        plan = Path(self.directory.name) / "guide.md"
        plan.write_text(
            guide(("Agent 1", "IMPL-1", "a.py"), ("Agent 2", "IMPL-2", "b.py"))
        )
        call = {
            "agent": "Agent 2",
            "runtime": "claude",
            "record": "agent-2.jsonl",
            "arguments": {"model": "claude-opus-5", "effort": "medium"},
        }
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "do not cover the guide wave exactly"
        ):
            evidence.declare(plan, 1, [call], Path(self.directory.name) / "d0.json")
        declared = evidence.declare(
            plan, 1, [call], Path(self.directory.name) / "d1.json", ["IMPL-2"]
        )
        self.assertEqual([entry["agent"] for entry in declared["agents"]], ["Agent 2"])
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, r"outside wave 1: \['IMPL-9'\]"
        ):
            evidence.declare(
                plan, 1, [call], Path(self.directory.name) / "d2.json", ["IMPL-9"]
            )
        (self.root / "b.py").write_text("B")
        head = self.commit("B")
        snapshot = self.capture(agent="Agent 2", owner="worker:B")
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "cover every wave agent exactly once"
        ):
            evidence.generate_round(self.root, plan.read_text(), 1, [snapshot], head)
        result = evidence.generate_round(
            self.root, plan.read_text(), 1, [snapshot], head, ["IMPL-2"]
        )
        self.assertEqual(
            [worker["cards"] for worker in result["manifest"]["workers"]], [["IMPL-2"]]
        )
        self.assertEqual([r["cards"] for r in result["receipts"]], [["IMPL-2"]])
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "cover the card subset exactly once"
        ):
            evidence.generate_round(
                self.root, plan.read_text(), 1, [snapshot], head, ["IMPL-1"]
            )
        snapshot_path = Path(self.directory.name) / "b.json"
        snapshot_path.write_text(json.dumps(snapshot))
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
                    "--cards",
                    "IMPL-2",
                    "--capture",
                    str(snapshot_path),
                    "--admitted-head",
                    head,
                ]
            )
        self.assertEqual(status, 0)
        collected = json.loads(output.getvalue())
        self.assertEqual(
            [worker["owner"] for worker in collected["manifest"]["workers"]],
            ["worker:B"],
        )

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
            "workspace_closeout": "retained-clean",
            "worktree_list": f"worktree {Path(self.directory.name) / 'closed'}\nHEAD {head}\n",
            "captured_at": "2026-09-05T10:00:00Z",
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

    def test_a_minute_stamped_capture_is_owned_by_its_directory_boundary(
        self,
    ) -> None:
        # OP-01/F-27: the round-7 guide declared the `YYYYMMDD-HHMM` placeholder no
        # reader can match; a `docs/audits/` trailing-slash boundary admits the
        # writer's actual stamped path, and the placeholder form still refuses it.
        (self.root / "docs" / "audits").mkdir(parents=True)
        (self.root / "docs" / "audits" / "open-threads-20260906-0451.md").write_text(
            "open threads\n"
        )
        head = self.commit("stamped capture")
        snapshot = self.capture()
        result = evidence.generate_round(
            self.root, guide(("Agent 1", "IMPL-1", "docs/audits/")), 1, [snapshot], head
        )
        self.assertEqual(
            [row["actual_changed_paths"] for row in result["receipts"]],
            [["docs/audits/open-threads-20260906-0451.md"]],
        )
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "outside guide ownership"
        ):
            evidence.generate_round(
                self.root,
                guide(
                    ("Agent 1", "IMPL-1", "docs/audits/open-threads-YYYYMMDD-HHMM.md")
                ),
                1,
                [snapshot],
                head,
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
                    "gpt-5.6-sol",
                    "-c",
                    "model_reasoning_effort=ultra",
                    "--sandbox",
                    "workspace-write",
                ],
            }
        ]
        catalogue = Path(self.directory.name) / "models.json"
        catalogue.write_text(json.dumps(seven_model_catalogue()))
        calls[0]["catalogue"] = str(catalogue)
        before = datetime.now(UTC)
        with patch.object(
            evidence, "installed_codex_version", return_value="codex-cli 0.153.3"
        ):
            evidence.declare(path, 1, calls, output)
        after = datetime.now(UTC)
        self.assertEqual(
            json.loads(output.read_text())["agents"][0]["resolution_reason"],
            "resolved: gpt-5.6-sol/ultra from high/default",
        )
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
                "gpt-5.6-sol",
                "ultra",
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

    def test_a_silent_difference_from_the_resolved_pair_is_refused(self) -> None:
        directory = Path(self.directory.name)
        path = directory / "guide.md"
        path.write_text(guide(("Agent 1", "IMPL-1", "a.py")))
        catalogue = directory / "models.json"
        catalogue.write_text(json.dumps(seven_model_catalogue()))
        output = directory / "tier-resolution.json"
        calls = [
            {
                "agent": "Agent 1",
                "runtime": "codex",
                "record": "native.jsonl",
                "catalogue": str(catalogue),
                "argv": [
                    "codex",
                    "exec",
                    "--model",
                    "gpt-6-astra",
                    "-c",
                    "model_reasoning_effort=xhigh",
                ],
            }
        ]
        with (
            patch.object(
                evidence, "installed_codex_version", return_value="codex-cli 0.153.3"
            ),
            patch.object(evidence, "codex_preflight") as preflight,
            self.assertRaisesRegex(ValueError, "DELEGATED_PAIR_DISAGREES"),
        ):
            evidence.declare(path, 1, calls, output)
        preflight.assert_called_once_with(
            "codex-cli 0.153.3", seven_model_catalogue(), "gpt-5.6-sol", "ultra"
        )
        self.assertFalse(output.exists())

    def test_an_explicit_degradation_records_the_executed_pair_and_reason(self) -> None:
        directory = Path(self.directory.name)
        path = directory / "guide.md"
        path.write_text(guide(("Agent 1", "IMPL-1", "a.py")))
        catalogue = directory / "models.json"
        catalogue.write_text(json.dumps(seven_model_catalogue()))
        output = directory / "tier-resolution.json"
        reason = "grant absent for sol"
        calls = [
            {
                "agent": "Agent 1",
                "runtime": "codex",
                "record": "native.jsonl",
                "catalogue": str(catalogue),
                "degradation_reason": reason,
                "argv": [
                    "codex",
                    "exec",
                    "--model",
                    "gpt-6-astra",
                    "-c",
                    "model_reasoning_effort=xhigh",
                    "--degradation-reason",
                    reason,
                ],
            }
        ]
        with patch.object(
            evidence, "installed_codex_version", return_value="codex-cli 0.153.3"
        ):
            result = evidence.declare(path, 1, calls, output)
        declared = result["agents"][0]
        self.assertEqual(
            (declared["declared_model"], declared["declared_effort"]),
            ("gpt-6-astra", "xhigh"),
        )
        self.assertEqual(declared["resolution_reason"], f"degraded: {reason}")
        declaration = tier.read_declaration(output)
        comparison = tier.compare(
            tier.read_plan(path.read_text()),
            [
                tier.LaunchRecord(
                    Path("native.jsonl"),
                    "codex",
                    ("IMPL-1",),
                    None,
                    "gpt-6-astra",
                    "xhigh",
                    (declaration.declared_at + timedelta(seconds=1)).isoformat(),
                )
            ],
            declaration,
        )
        self.assertEqual(comparison.exit_code, tier.EXIT_OK)
        self.assertEqual(comparison.rows[0].verdict, tier.AGREE)

    def test_launch_pair_requires_explicit_coordinates_and_supports_native_calls(
        self,
    ) -> None:
        # A non-Codex model must be the canonical transcript id (IMPL-2); a
        # synthetic fixture name like "model-a" is exactly the harness-alias
        # shape the declare step now refuses.
        self.assertEqual(
            evidence.launch_pair(
                {
                    "runtime": "claude",
                    "arguments": {"model": "claude-opus-5", "effort": "effort-1"},
                }
            ),
            ("claude-opus-5", "effort-1"),
        )
        for call in (
            {"runtime": "codex", "argv": ["codex", "exec"]},
            {"runtime": "claude", "arguments": {"model": "claude-opus-5"}},
        ):
            with (
                self.subTest(call=call),
                self.assertRaises(evidence.RoundEvidenceError),
            ):
                evidence.launch_pair(call)

    def test_declare_refuses_a_harness_alias_and_names_the_canonical_form(
        self,
    ) -> None:
        # OP-02/F-28: wave 1's declaration carried the harness alias `opus`, the
        # Claude adapter compares the canonical id the transcript records, and
        # every pair read `mismatch` although each was the declared rung.
        with self.assertRaises(evidence.RoundEvidenceError) as caught:
            evidence.launch_pair(
                {
                    "runtime": "claude",
                    "arguments": {"model": "opus", "effort": "xhigh"},
                }
            )
        message = str(caught.exception)
        self.assertIn("DECLARED_MODEL_IS_AN_ALIAS", message)
        self.assertIn("opus", message)
        self.assertIn("claude-opus-5", message)

    def test_declare_records_the_canonical_claude_id_untranslated(self) -> None:
        for model in ("claude-opus-5", "claude-sonnet-5", "claude-fable-5-1"):
            with self.subTest(model=model):
                self.assertEqual(
                    evidence.launch_pair(
                        {
                            "runtime": "claude",
                            "arguments": {"model": model, "effort": "xhigh"},
                        }
                    ),
                    (model, "xhigh"),
                )

    def test_declare_alias_refusal_is_scoped_to_the_non_codex_branch(self) -> None:
        # Edge case: a Codex call is read from argv as before; the canonical-id
        # grammar applies to the non-Codex branch only.
        self.assertEqual(
            evidence.launch_pair(
                {
                    "runtime": "codex",
                    "argv": [
                        "codex",
                        "exec",
                        "--model",
                        "opus",
                        "-c",
                        "model_reasoning_effort=xhigh",
                    ],
                }
            ),
            ("opus", "xhigh"),
        )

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
        self.assertEqual(
            set(result), {"manifest", "terminal_records", "receipts", "writers"}
        )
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

    def two_commit_fixture(self) -> tuple[str, list[dict], str, str]:
        workspace = Path(self.directory.name) / "writer"
        self.git("worktree", "add", "--detach", str(workspace), self.base)
        (workspace / "code").mkdir()
        (workspace / "code/a.py").write_text("writer A\n")
        (workspace / "code/b.py").write_text("writer B\n")
        writer = evidence.capture(
            workspace, self.base, agent="Agent 1", runtime="codex", record=self.native()
        )
        evidence.git(workspace, "add", "--", "code")
        evidence.git(workspace, "commit", "-qm", "verbatim writer output")
        produced = evidence.git(workspace, "rev-parse", "HEAD").decode().strip()
        self.git("merge", "--ff-only", produced)
        (self.root / "code/a.py").write_text("integrator repair\n")
        (self.root / "report.md").write_text("delivery evidence\n")
        admitted = self.commit("integration repair and documents")
        integration = evidence.capture(
            self.root, produced, integration_owner="orchestrator:integration"
        )
        return (
            guide(("Agent 1", "IMPL-1", "code/")),
            [writer, integration],
            produced,
            admitted,
        )

    def test_a_dirty_writer_closeout_names_the_producing_commit_as_its_remedy(
        self,
    ) -> None:
        # IMPL-5 (…-0421) / OP-05 / F-22. `collect` refused a single-writer round
        # because the producing commit had never been made in the writer's own
        # worktree — and the refusal named the state, not the step, so the
        # orchestrator had to derive the remedy from the contract. It says it now.
        workspace = Path(self.directory.name) / "writer"
        self.git("worktree", "add", "--detach", str(workspace), self.base)
        (workspace / "code").mkdir()
        (workspace / "code/a.py").write_text("writer A\n")
        writer = evidence.capture(
            workspace, self.base, agent="Agent 1", runtime="codex", record=self.native()
        )
        self.assertEqual(writer["workspace_closeout"], "dirty")
        # The orchestrator integrates the returned bytes without the writer ever
        # having made its own producing commit — exactly the round F-22 recorded.
        (self.root / "code").mkdir()
        (self.root / "code/a.py").write_text("writer A\n")
        produced = self.commit("verbatim bytes, committed by the orchestrator")
        (self.root / "report.md").write_text("delivery evidence\n")
        admitted = self.commit("round reports")
        integration = evidence.capture(
            self.root, produced, integration_owner="orchestrator:integration"
        )
        with self.assertRaises(evidence.RoundEvidenceError) as raised:
            evidence.generate_round(
                self.root,
                guide(("Agent 1", "IMPL-1", "code/")),
                1,
                [writer, integration],
                admitted,
            )
        self.assertEqual(
            str(raised.exception),
            "writer 'worker:A' workspace closeout is not clean — make the producing "
            "commit in the writer's workspace from the captured bytes, then re-capture",
        )

    def test_declare_records_a_promoted_high_launch_as_it_records_default(
        self,
    ) -> None:
        # IMPL-2 (…-0421) / OP-02. `('high', 'promoted')` refused
        # `DELEGATED_PAIR_UNRESOLVED` while the Codex `high` row named one rung; with
        # the ordered promoted rung in place the declaration records the promoted
        # resolution in exactly the place it records the default one.
        path = Path(self.directory.name) / "guide.md"
        path.write_text(
            "**Start profile:** default\n\n## Execution plan\n\n"
            "### Guide execution wave 1 (parallel)\n"
            "- **Agent 1 — Workstream X: fixture** — IMPL-1 — files: `a.py` — "
            "complexity: M — reasoning: high — starting profile: promoted\n"
        )
        catalogue = Path(self.directory.name) / "models.json"
        catalogue.write_text(json.dumps(seven_model_catalogue()))
        output = Path(self.directory.name) / "tier-resolution.json"
        calls = [
            {
                "agent": "Agent 1",
                "runtime": "codex",
                "record": "native.jsonl",
                "catalogue": str(catalogue),
                "argv": [
                    "codex",
                    "exec",
                    "--cd",
                    ".",
                    "--model",
                    "gpt-6-astra",
                    "-c",
                    "model_reasoning_effort=ultra",
                    "--sandbox",
                    "workspace-write",
                ],
            }
        ]
        with patch.object(
            evidence, "installed_codex_version", return_value="codex-cli 0.153.3"
        ):
            declared = evidence.declare(path, 1, calls, output)
        agent = declared["agents"][0]
        self.assertEqual(agent["start_profile"], "promoted")
        self.assertEqual(agent["declared_model"], "gpt-6-astra")
        self.assertEqual(
            agent["resolution_reason"],
            "resolved: gpt-6-astra/ultra from high/promoted",
        )

    def test_two_commit_round_keeps_verbatim_writer_and_named_amendment(self) -> None:
        plan, snapshots, produced, admitted = self.two_commit_fixture()
        result = evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        self.assertEqual(
            [row["final_head"] for row in result["receipts"]], [produced, admitted]
        )
        self.assertEqual(result["manifest"]["workers"][1]["role"], "integration")
        self.assertNotIn("role", result["manifest"]["workers"][0])
        validate_writer_provenance(
            self.root, result["receipts"], admitted_head=admitted
        )
        # The ordinary wave collector consumes the same role marker and retains
        # each producer's own base, even where their exact path sets overlap.
        receipts = collect_receipts(
            result["manifest"],
            self.base,
            "isolated",
            result["terminal_records"],
            ["code/a.py", "code/b.py", "report.md"],
            root=self.root,
        )
        validate_writer_provenance(self.root, receipts, admitted_head=admitted)
        by_owner = {row["owner"]: row for row in result["writers"]}
        for snapshot, receipt in zip(snapshots, result["receipts"], strict=True):
            self.assertEqual(
                by_owner[snapshot["owner"]],
                {
                    "owner": snapshot["owner"],
                    "final_head": receipt["final_head"],
                    "workspace_closeout": "clean",
                    "joined_at": snapshot["captured_at"],
                    "terminal_receipt": receipt,
                },
            )

    def test_omitting_the_integration_capture_refuses_the_admitted_union(self) -> None:
        plan, snapshots, _, admitted = self.two_commit_fixture()
        with self.assertRaisesRegex(
            WorkerReceiptError,
            "admitted tree changed paths differ from terminal writer union",
        ):
            evidence.generate_round(self.root, plan, 1, snapshots[:1], admitted)

    def test_rewriting_the_writer_capture_to_integrator_bytes_is_not_laundered(
        self,
    ) -> None:
        plan, snapshots, _, admitted = self.two_commit_fixture()
        snapshots[0]["produced_entries"]["code/a.py"] = evidence.tree(
            self.root, admitted
        )["code/a.py"]
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "has no commit matching its captured output"
        ):
            evidence.generate_round(self.root, plan, 1, snapshots, admitted)

    def test_two_plan_agents_claiming_the_same_output_still_refuse(self) -> None:
        (self.root / "a.py").write_text("output")
        head = self.commit("writer output")
        snapshots = [self.capture(), self.capture("Agent 2", "worker:B")]
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError,
            "ownership overlap: 'a.py' is claimed by more than one worker: worker:A, worker:B",
        ):
            evidence.generate_round(
                self.root,
                guide(("Agent 1", "IMPL-1", "a.py"), ("Agent 2", "IMPL-2", "a.py")),
                1,
                snapshots,
                head,
            )

    def test_the_resolver_keeps_its_byte_exact_equality(self) -> None:
        self.assertIn(
            "        if changed == entries:\n", Path(evidence.__file__).read_text()
        )

    def test_capture_persists_every_blob_and_records_its_own_instant_and_closeout(
        self,
    ) -> None:
        (self.root / "a.py").write_bytes(b"new output\x00")
        (self.root / "link").symlink_to("a.py")
        before = datetime.now(UTC)
        snapshot = self.capture()
        after = datetime.now(UTC)
        for entry in snapshot["produced_entries"].values():
            self.assertEqual(self.git("cat-file", "-t", entry.split()[-1]), "blob")
        self.assertLessEqual(before, datetime.fromisoformat(snapshot["captured_at"]))
        self.assertLessEqual(datetime.fromisoformat(snapshot["captured_at"]), after)
        self.assertEqual(snapshot["workspace_closeout"], "dirty")
        self.assertEqual(
            snapshot["worktree_list"],
            evidence.git(self.root, "worktree", "list", "--porcelain").decode(),
        )
        self.commit("writer")
        self.assertEqual(self.capture()["workspace_closeout"], "retained-clean")

    def test_removed_workspace_needs_a_recorded_clean_capture(self) -> None:
        plan, snapshots, _, admitted = self.two_commit_fixture()
        workspace = Path(snapshots[0]["workspace"])
        clean = evidence.capture(
            workspace, self.base, agent="Agent 1", runtime="codex", record=self.native()
        )
        self.git("worktree", "remove", str(workspace))
        with self.assertRaisesRegex(
            evidence.RoundEvidenceError, "workspace closeout is not clean"
        ):
            evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        snapshots[0] = clean
        evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        for field in ("workspace_closeout", "worktree_list", "captured_at"):
            with self.subTest(field=field):
                altered = {key: value for key, value in clean.items() if key != field}
                with self.assertRaises(evidence.RoundEvidenceError):
                    evidence.generate_round(
                        self.root, plan, 1, [altered, snapshots[1]], admitted
                    )

    def test_integration_native_record_supplies_identity_and_terminal_state(
        self,
    ) -> None:
        native = Path(self.directory.name) / "integration.jsonl"
        native.write_text(
            json.dumps(
                {
                    "owner": "integrator",
                    "terminal_state": "blocked",
                    "timestamp": "2026-09-05T10:00:00Z",
                }
            )
        )
        snapshot = evidence.capture(
            self.root,
            self.base,
            integration_owner="integrator",
            runtime="claude",
            record=native,
        )
        self.assertEqual(
            (snapshot["owner"], snapshot["terminal_state"]), ("integrator", "blocked")
        )
        for options in (
            {"runtime": "claude"},
            {"record": native},
            {"runtime": "codex", "record": self.native()},
        ):
            with (
                self.subTest(options=options),
                self.assertRaises(evidence.RoundEvidenceError),
            ):
                evidence.capture(
                    self.root, self.base, integration_owner="integrator", **options
                )
        (self.root / "dirty").write_text("dirty")
        with self.assertRaisesRegex(evidence.RoundEvidenceError, "clean committed"):
            evidence.capture(
                self.root,
                self.base,
                integration_owner="integrator",
                runtime="claude",
                record=native,
            )

    def test_ancestry_refusal_names_both_commits(self) -> None:
        (self.root / "a.py").write_text("output")
        head = self.commit("later")
        with self.assertRaises(evidence.RoundEvidenceError) as raised:
            evidence.git(self.root, "merge-base", "--is-ancestor", head, self.base)
        self.assertIn(head, str(raised.exception))
        self.assertIn(self.base, str(raised.exception))

    def test_two_writers_and_their_integrator_amendments_keep_all_receipts(
        self,
    ) -> None:
        (self.root / "a.py").write_text("A")
        first_head = self.commit("A")
        first = self.capture()
        (self.root / "b.py").write_text("B")
        second_head = self.commit("B")
        second = self.capture("Agent 2", "worker:B", first_head)
        noop = self.capture("Agent 3", "worker:C", second_head)
        for path in ("a.py", "b.py"):
            (self.root / path).write_text("repair")
        head = self.commit("integrator repairs")
        integration = evidence.capture(
            self.root, second_head, integration_owner="integration"
        )
        result = evidence.generate_round(
            self.root,
            guide(
                ("Agent 1", "IMPL-1", "a.py"),
                ("Agent 2", "IMPL-2", "b.py"),
                ("Agent 3", "IMPL-3", "unused"),
            ),
            1,
            [first, second, noop, integration],
            head,
        )
        self.assertEqual(
            [row["final_head"] for row in result["receipts"]],
            [first_head, second_head, second_head, head],
        )
        self.assertEqual(result["receipts"][2]["collector_status"], "no-op")

    def test_admitted_state_cli_projects_both_files_without_hand_edited_fields(
        self,
    ) -> None:
        plan, snapshots, _, admitted = self.two_commit_fixture()
        collected = evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        directory = Path(self.directory.name)
        collection = directory / "collected.json"
        collection.write_text(json.dumps(collected))
        verifier = directory / "verifier.jsonl"
        started = datetime.now(UTC).isoformat()
        verifier.write_text(
            json.dumps(
                {
                    "type": "assistant",
                    "agentId": "verifier",
                    "timestamp": started,
                    "effort": "high",
                    "message": {"model": "verifier-model"},
                }
            )
        )
        output = directory / "state.json"
        with redirect_stdout(io.StringIO()):
            status = evidence.main(
                [
                    "admitted-state",
                    "--root",
                    str(self.root),
                    "--collected",
                    str(collection),
                    "--runtime",
                    "claude",
                    "--native",
                    str(verifier),
                    "--execution-owner",
                    "verifier-exec",
                    "--verdict-owner",
                    "verifier-verdict",
                    "--output",
                    str(output),
                ]
            )
        self.assertEqual(status, 0)
        state = json.loads(output.read_text())
        self.assertEqual(state["writers"], collected["writers"])
        self.assertEqual(state["admission_started_at"], started)
        result = json.loads(produce_record("claude", verifier, state))
        self.assertEqual(
            [row["owner"] for row in result["admitted_writer_rows"]],
            ["orchestrator:integration", "worker:A"],
        )
        stdout = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(io.StringIO()):
            self.assertEqual(
                protected_cli(
                    [
                        "--runtime",
                        "claude",
                        "--native",
                        str(verifier),
                        "--state",
                        str(output),
                    ]
                ),
                0,
            )
        self.assertEqual(json.loads(stdout.getvalue()), result)

    def test_admitted_state_refuses_a_changed_receipt_projection(self) -> None:
        plan, snapshots, _, admitted = self.two_commit_fixture()
        collected = evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        collected["writers"] = []
        verifier = Path(self.directory.name) / "verifier.jsonl"
        verifier.write_text(
            json.dumps(
                {
                    "model": "model",
                    "effort": "high",
                    "runId": "verifier",
                    "timestamp": datetime.now(UTC).isoformat(),
                }
            )
        )
        with self.assertRaisesRegex(evidence.RoundEvidenceError, "projection differs"):
            evidence.admitted_state(
                self.root, collected, "claude", verifier, "exec", "verdict"
            )

    # IMPL-6 (…-0421) / OP-06 / E-11. The rule both skills publish says admission
    # must pass before a verifier is launched, but the full form reads that
    # verifier's own native record — which does not exist yet. The one round that
    # obeyed the rule borrowed round 4's transcript and read `writer joins at or
    # after admission start` off the borrowed coordinates. The probe form asks the
    # collection half alone and needs no runtime, no native record and no owners.
    def probe_cli(self, *arguments: str) -> tuple[int, str, str]:
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            status = evidence.main(["admitted-state", "--probe", *arguments])
        return status, stdout.getvalue(), stderr.getvalue()

    def test_probe_admits_the_collection_without_any_verifier_record(self) -> None:
        plan, snapshots, _, admitted = self.two_commit_fixture()
        collected = evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        collection = Path(self.directory.name) / "collected.json"
        collection.write_text(json.dumps(collected))
        output = Path(self.directory.name) / "probe-state.json"
        status, stdout, _ = self.probe_cli(
            "--root",
            str(self.root),
            "--collected",
            str(collection),
            "--head",
            admitted,
            "--output",
            str(output),
        )
        self.assertEqual(status, 0)
        state = json.loads(stdout)
        self.assertEqual(state, json.loads(output.read_text()))
        self.assertEqual(state["admission_kind"], "probe")
        self.assertEqual(state["execution_owner"], "probe")
        self.assertEqual(state["verdict_owner"], "probe")
        self.assertEqual(state["expected_base"], admitted)
        self.assertEqual(state["writers"], collected["writers"])
        # No verifier coordinate is recorded, because none was read.
        self.assertEqual(
            [
                key
                for key in (
                    "admission_started_at",
                    "no_history_run_id",
                    "verifier_resolved_model",
                    "verifier_resolved_effort",
                )
                if key in state
            ],
            [],
        )

    def test_a_probe_state_can_never_stand_in_for_a_verifiers_admission(self) -> None:
        plan, snapshots, _, admitted = self.two_commit_fixture()
        collected = evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        state = evidence.admitted_probe(self.root, collected, admitted)
        verifier = Path(self.directory.name) / "verifier.jsonl"
        verifier.write_text(
            json.dumps(
                {
                    "type": "assistant",
                    "agentId": "verifier",
                    "timestamp": datetime.now(UTC).isoformat(),
                    "effort": "high",
                    "message": {"model": "verifier-model"},
                }
            )
        )
        with self.assertRaisesRegex(
            ProtectedAdmissionError, "missing admission_started_at"
        ):
            produce_record("claude", verifier, state)

    def test_a_stale_collection_or_a_head_that_is_not_the_checkouts_refuses(
        self,
    ) -> None:
        plan, snapshots, _, admitted = self.two_commit_fixture()
        collected = evidence.generate_round(self.root, plan, 1, snapshots, admitted)
        collection = Path(self.directory.name) / "collected.json"
        collection.write_text(json.dumps(collected))
        # The collection is now stale: HEAD carries a path no admitted writer produced.
        (self.root / "later.md").write_text("work after the collection\n")
        moved = self.commit("a commit the collection never saw")
        status, _, stderr = self.probe_cli(
            "--root", str(self.root), "--collected", str(collection), "--head", moved
        )
        self.assertEqual(status, 1)
        self.assertIn(
            "admitted tree changed paths differ from terminal writer union", stderr
        )
        # And the other direction: the stale head the collection *does* reach is
        # refused, so a probe cannot be made to pass by naming yesterday's commit.
        status, _, stderr = self.probe_cli(
            "--root", str(self.root), "--collected", str(collection), "--head", admitted
        )
        self.assertEqual(status, 1)
        self.assertIn(f"admitted head {admitted} is not the checkout's HEAD", stderr)

    def test_each_form_requires_only_its_own_arguments(self) -> None:
        collection = Path(self.directory.name) / "collected.json"
        collection.write_text("{}")
        common = ["--root", str(self.root), "--collected", str(collection)]
        with redirect_stderr(io.StringIO()) as captured, self.assertRaises(SystemExit):
            evidence.main(["admitted-state", "--probe", *common])
        self.assertIn("admitted-state needs --head", captured.getvalue())
        with redirect_stderr(io.StringIO()) as captured, self.assertRaises(SystemExit):
            evidence.main(["admitted-state", *common])
        self.assertIn("--runtime, --native", captured.getvalue())


if __name__ == "__main__":
    unittest.main()
