"""Public writer pipeline with a fake native transport; never calls a model."""

from __future__ import annotations

import contextlib
import copy
import io
import hashlib
import json
import os
import re
import shlex
import subprocess
import tempfile
import unittest
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch

from tests.test_codex_wave import git
from tools import (
    codex_native,
    codex_wave,
    context_packet,
    inner_redispatch,
    round_evidence,
    tier_honouring,
    wave_driver,
)
from tools.launch_preconditions import resolve_codex_pair
from tools.protected_runtime_record import produce_record
from tools.refusal_route import next_step


def instant() -> str:
    return datetime.now(UTC).isoformat()


def write_rows(path: Path, rows: list[dict]) -> None:
    path.write_text("".join(json.dumps(row) + "\n" for row in rows))


class NativeFlowTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory(prefix="native-flow-")
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name).resolve()
        self.root = self.directory / "repo"
        self.root.mkdir()
        git(self.root, "init", "-q")
        git(self.root, "config", "user.name", "Fixture")
        git(self.root, "config", "user.email", "fixture@example.invalid")
        self.guide = self.root / "guide.md"
        self.ledger = self.root / "ledger.md"
        self.ledger.write_text("# Ledger\n\n**Cycle plan:** `cycle.md`\n")
        (self.root / "cycle.md").write_text("# Existing cycle\n")
        (self.root / "feedback.md").write_text("# Retry feedback\n")
        self.native_dir = self.directory / "native"
        self.native_dir.mkdir()
        self.parent = self.native_dir / "parent.jsonl"
        write_rows(
            self.parent,
            [
                {
                    "type": "session_meta",
                    "timestamp": instant(),
                    "payload": {"id": "parent", "cwd": str(self.root)},
                }
            ],
        )
        self.capabilities = self.directory / "capabilities.json"
        self.capabilities.write_text(
            json.dumps(
                {
                    "schema": codex_native.SCHEMA,
                    "tool": codex_native.TOOL,
                    "selectors": ["model", "reasoning_effort"],
                    "fork_turns": "none",
                    "evidence": "parent-call-and-child-rollout",
                    "parent_record": str(self.parent),
                    "child_records": str(self.native_dir),
                    "models": {
                        "gpt-6.1-terra": ["low"],
                        "gpt-6.2-sol": ["low", "medium"],
                        "gpt-6.3-astra": ["high", "xhigh", "max"],
                    },
                }
            )
        )
        self.budget = self.directory / "budget.json"
        self.budget.write_text(
            json.dumps(
                {
                    "record": "ledger.md",
                    "feedback": "initial",
                    "kind": "planned",
                    "cycle": 0,
                    "dispatch": "native-wave-1",
                }
            )
        )
        self.transport_calls: list[dict] = []
        self.setup_guide(["economy", "standard", "high"])

    def setup_guide(
        self, tiers: list[str], profile: str = "default", *, grouped: bool = False
    ) -> None:
        if grouped:
            self.guide = self.root / "docs/impl-guides/guide.md"
            self.guide.parent.mkdir(parents=True, exist_ok=True)
            cards = "".join(
                f"### IMPL-{i}: Change {i}\n\n#### Scope\n- Files: `f{i}.py`\n\n"
                for i in range(1, len(tiers) + 1)
            )
            wave = (
                "- **Agent 1 — Workstream W1: change** — "
                + ", ".join(f"IMPL-{i}" for i in range(1, len(tiers) + 1))
                + " — files: "
                + ", ".join(f"`f{i}.py`" for i in range(1, len(tiers) + 1))
                + f" — complexity: M — reasoning: {tiers[0]}\n"
            )
        else:
            cards = "".join(
                f"### IMPL-{i}: Change {i}\n\n#### Scope\n- Files: `f{i}.py`\n\n"
                for i in range(1, len(tiers) + 1)
            )
            wave = "".join(
                f"- **Agent {i} — Workstream W{i}: change** — IMPL-{i} — files: `f{i}.py` — complexity: M — reasoning: {tier}\n"
                for i, tier in enumerate(tiers, 1)
            )
        self.guide.write_text(
            f"**Parent cycle:** `cycle.md`\n**Start profile:** {profile}\n\n"
            + cards
            + "## Execution plan\n\n**Internal redispatch limit:** 1\n\n"
            + "### Guide execution wave 1 (parallel)\n"
            + wave
        )
        feedback = self.root / "feedback.md"
        guide_ref = self.guide.relative_to(self.root).as_posix()
        feedback.write_text(
            f"# Verification\n\n**Source:** `{guide_ref}`, `implementation.md`, `none`\n\n"
            "## Card verification\n| Card | Outcome | Evidence |\n|---|---|---|\n"
            + "".join(
                f"| `{guide_ref}#IMPL-{i}` | {'partial' if i == 1 else 'verified'} | exact independent feedback {i} |\n"
                for i in range(1, len(tiers) + 1)
            ),
            encoding="utf-8",
        )
        for i in range(1, len(tiers) + 1):
            (self.root / f"f{i}.py").write_text("old\n")
        self.base = self.commit("existing guide and cycle")

    def commit(self, message: str) -> str:
        # A reservation commits itself, so a fixture commit may follow it empty.
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", message, "--allow-empty")
        return git(self.root, "rev-parse", "HEAD")

    def cli(self, main, args: list[str], expected: int = 0) -> dict:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(args)
        self.assertEqual(code, expected, err.getvalue() + out.getvalue())
        if expected:
            return {"error": err.getvalue()}
        return json.loads(out.getvalue())

    def prepare(
        self, expected: int = 0, run: str = "one", extra: tuple[str, ...] = ()
    ) -> dict:
        budget = json.loads(self.budget.read_text(encoding="utf-8"))
        budget["dispatch"] = f"native-wave-{run}"
        if "--routing-retries" in extra:
            budget.update(
                feedback="feedback.md",
                kind="repair",
                cycle=1,
            )
        self.budget.write_text(json.dumps(budget), encoding="utf-8")
        result = self.cli(
            wave_driver.main,
            [
                "prepare",
                str(self.guide),
                "1",
                self.base,
                "--root",
                str(self.root),
                "--records-root",
                str(self.directory / "runs"),
                "--run-id",
                run,
                "--native-capabilities",
                str(self.capabilities),
                "--execution-budget",
                str(self.budget),
                "--json",
                *extra,
            ],
            expected,
        )
        if expected == 0:
            self.declaration = Path(result["tier_resolution"])
            self.calls = json.loads(Path(result["calls"]).read_text())
            # The wave starts at its reservation commit, which prepare made.
            self.base = git(self.root, "rev-parse", "HEAD")
            self.assertEqual(
                {self.base}, {call["writer_dispatch"]["base"] for call in self.calls}
            )
        return result

    def fake_spawn(
        self,
        call: dict,
        *,
        change: tuple[str, object] | None = None,
        terminal: bool = True,
        final_message: str | None = None,
        direct_start: bool = False,
        admit_start: bool = True,
    ) -> Path:
        """Follow the emitted startup contract before simulating a writer's output."""
        args = copy.deepcopy(call["arguments"])
        if change:
            args[change[0]] = change[1]
        self.transport_calls.append(args)
        number = len(self.transport_calls)
        started = instant()
        task = "/root/" + args["task_name"]
        parent_rows = codex_native.rows(self.parent)
        parent_rows += [
            {
                "type": "response_item",
                "timestamp": started,
                "payload": {
                    "type": "function_call",
                    "namespace": "collaboration",
                    "name": "spawn_agent",
                    "call_id": f"call-{number}",
                    "arguments": json.dumps(args),
                },
            },
            {
                "type": "response_item",
                "timestamp": instant(),
                "payload": {
                    "type": "function_call_output",
                    "call_id": f"call-{number}",
                    "output": json.dumps({"task_name": task}),
                },
            },
        ]
        write_rows(self.parent, parent_rows)
        if direct_start:
            self.start_native(call)
        elif admit_start:
            self.start_writer(call)
        child = self.native_dir / f"child-{number}.jsonl"
        records = [
            {
                "type": "session_meta",
                "timestamp": instant(),
                "payload": {
                    "id": f"child-{number}",
                    "parent_thread_id": "parent",
                    "git": {"commit_hash": self.base},
                    "agent_path": task,
                    "cwd": str(self.root),
                },
            },
            {
                "type": "event_msg",
                "timestamp": instant(),
                "payload": {"type": "task_started", "turn_id": f"turn-{number}"},
            },
            {
                "type": "turn_context",
                "timestamp": instant(),
                "payload": {
                    "model": args["model"],
                    "effort": args["reasoning_effort"],
                    "cwd": str(self.root),
                    "turn_id": f"turn-{number}",
                },
            },
        ]
        if terminal:
            payload = {"type": "task_complete", "turn_id": f"turn-{number}"}
            if final_message is not None:
                payload["last_agent_message"] = final_message
            records.append(
                {
                    "type": "event_msg",
                    "timestamp": instant(),
                    "payload": payload,
                }
            )
        write_rows(child, records)
        return child

    def start_writer(self, call: dict, expected: int = 0) -> dict:
        brief = Path(call["writer_dispatch"]["brief"]).read_text()
        self.assertTrue(
            brief.startswith(
                context_packet.full_worker_prefix(
                    getattr(self, "fixture_toolkit", None)
                ).decode()
            )
        )
        self.assertNotIn(
            "When HEAD is the expected base and the tree is CLEAN, PROCEED; otherwise STOP",
            brief,
        )
        self.assertIn(
            "native shared writers need start-native PASS, others CLEAN", brief
        )
        section = brief.split("## Mandatory HEAD precondition\n", 1)[1].split(
            "## You do not commit", 1
        )[0]
        self.assertIn("PROCEED only on exit 0", section)
        command = re.search(r"```bash\n([^\n]+)\n```", section)
        self.assertIsNotNone(command, "writer must receive an executable startup check")
        assert command is not None
        after_fence = section.split("```bash\n", 1)[1].split("\n```", 1)[1]
        self.assertIn(
            "Run this command once before your first write; after writing (for example after a context summary), run the same command with `--continue`, never the first start again.",
            after_fence,
        )
        result = subprocess.run(
            shlex.split(command[1]), cwd=self.root, text=True, capture_output=True
        )
        self.assertEqual(result.returncode, expected, result.stderr + result.stdout)
        return {"error": result.stderr} if expected else json.loads(result.stdout)

    def start_native(
        self, call: dict, *, continue_admission: bool = False, expected: int = 0
    ) -> dict:
        arguments = [
            "start-native",
            "--root",
            str(self.root),
            "--declaration",
            str(self.declaration),
            "--agent",
            call["agent"],
        ]
        if continue_admission:
            arguments.append("--continue")
        return self.cli(round_evidence.main, arguments, expected)

    @contextlib.contextmanager
    def prepared_native_run(self, run: str):
        """Prepare in-process so the temporary writer-check ledger stays visible."""
        from tools import writer_checks

        self.setUp()
        original_run = wave_driver._run

        def run_declare(argv, *, cwd):
            if (
                len(argv) > 2
                and Path(argv[1]).name == "round_evidence.py"
                and argv[2] == "declare"
            ):
                out, err = io.StringIO(), io.StringIO()
                with (
                    contextlib.chdir(cwd),
                    contextlib.redirect_stdout(out),
                    contextlib.redirect_stderr(err),
                ):
                    code = round_evidence.main(list(argv[2:]))
                detail = (err.getvalue() or out.getvalue()).strip().splitlines()
                return code, detail[-1] if detail else ""
            return original_run(argv, cwd=cwd)

        with (
            patch.object(
                writer_checks, "LEDGER_ROOT", self.directory / "writer-checks"
            ),
            patch.object(wave_driver, "_run", side_effect=run_declare),
        ):
            self.prepare(run=run)
            yield self.calls[0]

    def bind(self, call: dict, child: Path, expected: int = 0) -> dict:
        return self.cli(
            round_evidence.main,
            [
                "bind-native",
                "--declaration",
                str(self.declaration),
                "--agent",
                call["agent"],
                "--child-record",
                str(child),
            ],
            expected,
        )

    def test_valid_bind_writes_the_admitted_card_sidecar(self) -> None:
        self.setup_guide(["standard"])
        self.prepare()
        call = self.calls[0]
        child = self.fake_spawn(call)

        self.bind(call, child)

        sidecar = Path(call["record"]).with_suffix(".meta.json")
        self.assertEqual(
            {
                "description": "IMPL-1",
                "native_child_record": str(child.resolve()),
            },
            json.loads(sidecar.read_text(encoding="utf-8")),
        )

    def test_final_message_reads_native_assistant_response_items(self) -> None:
        child = self.directory / "assistant-response.jsonl"
        write_rows(
            child,
            [
                {"type": "response_item", "payload": None},
                {
                    "type": "response_item",
                    "payload": {
                        "role": "user",
                        "type": "message",
                        "content": "skip",
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "role": "assistant",
                        "type": "reasoning",
                        "content": "skip",
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "role": "assistant",
                        "type": "message",
                        "content": "superseded",
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "role": "assistant",
                        "type": "agent_message",
                        "content": [
                            {"type": "output_text", "text": "terminal"},
                            {"type": "input_text", "text": "skip"},
                            {"type": "text", "text": " report"},
                        ],
                    },
                },
            ],
        )

        self.assertEqual("terminal\n report", codex_native.final_message(child))

    def test_native_binding_refuses_an_unavailable_retry_rung(self) -> None:
        declaration = self.directory / "tier-resolution.json"
        record = self.directory / "retry-binding.jsonl"
        retry = {"record": str(self.directory / "failed.jsonl"), "reason": "failed"}
        call = {
            "arguments": {
                "model": "gpt-6.2-sol",
                "reasoning_effort": "low",
            },
            "record": str(record),
            "routing_retry": retry,
            "writer_dispatch": {"test_scope": {"cards": ["IMPL-1"]}},
        }
        declaration.write_text(
            json.dumps(
                {
                    "agents": [
                        {
                            "agent": "Agent 1",
                            "assigned_tier": "standard",
                            "start_profile": "default",
                            "declared_model": "gpt-6.2-sol",
                            "declared_effort": "low",
                            "native_call": call,
                        }
                    ]
                }
            ),
            encoding="utf-8",
        )
        previous = tier_honouring.LaunchRecord(
            path=Path(retry["record"]),
            runtime="codex",
            cards=("IMPL-1",),
            description="IMPL-1",
            model="gpt-6.2-sol",
            effort="low",
            issued_at=None,
            card_statuses={"IMPL-1": "FAILED"},
        )
        catalogue = {
            "schema": "codex-native-capabilities-v1",
            "models": {
                "gpt-6.2-sol": ["low"],
                "gpt-6-astra": ["ultra"],
            },
        }

        with (
            patch.object(codex_native, "validate_call", return_value=catalogue),
            patch.object(tier_honouring, "read_record", return_value=previous),
            self.assertRaisesRegex(ValueError, "next Codex rung standard/promoted"),
        ):
            codex_native.binding_records(
                {"declaration": str(declaration), "agent": "Agent 1"}
            )

        self.assertFalse(record.exists())
        self.assertFalse(record.with_suffix(".meta.json").exists())

    def test_native_retry_prepares_declares_and_binds_the_calibrated_pair(self) -> None:
        self._native_retry("standard", "default", ("gpt-6.2-sol", "medium"))

    def test_native_top_retry_binds_failed_subset_to_astra_max(self):
        self._native_retry("high", "promoted", ("gpt-6.3-astra", "max"))

    def test_native_high_promoted_retry_keeps_metadata_and_binds_astra_max(self):
        self._native_retry("high", "promoted", ("gpt-6.3-astra", "max"), single=True)

    def _native_retry(self, tier, profile, expected, *, single=False):
        from tools import tier_honouring
        from tools.delegated_routing import RoutingRefusal, codex_retry

        self.setup_guide(
            [tier] if single else [tier, tier],
            profile=profile if single else "default",
            grouped=True,
        )
        if profile == "promoted":
            self.guide.write_text(
                self.guide.read_text().replace(
                    "reasoning: high", "reasoning: high — starting profile: promoted"
                )
            )
            self.base = self.commit("promoted high retry")
        self.prepare()
        predecessor = self.calls[0]
        failed_child = self.fake_spawn(
            predecessor,
            final_message=(
                "- **IMPL-1: FAILED** — retry this card\n"
                + ("" if single else "- **IMPL-2: OK** — keep the successful card\n")
                + "Terminal state: complete\n"
            ),
        )
        self.bind(predecessor, failed_child)
        retry = {
            "record": predecessor["record"],
            "reason": "targeted native failure",
        }
        previous = tier_honouring.read_record(Path(predecessor["record"]), "codex")
        if single:
            self.assertEqual({"IMPL-1": "FAILED"}, previous.card_statuses)
        else:
            self.assertEqual(
                {"IMPL-1": "FAILED", "IMPL-2": "OK"}, previous.card_statuses
            )
            with self.assertRaisesRegex(
                RoutingRefusal, "reported OK cards cannot be retried: IMPL-2"
            ):
                codex_retry(
                    tier=tier,
                    profile=profile,
                    cards=("IMPL-2",),
                    retry=retry,
                    catalogue=json.loads(self.capabilities.read_text(encoding="utf-8")),
                )
        retry_path = self.directory / "routing-retries.json"
        retry_path.write_text(json.dumps({"Agent 1": retry}), encoding="utf-8")

        prepared = self.prepare(
            run="retry",
            extra=(
                "--cards",
                "IMPL-1",
                "--verification",
                "feedback.md",
                "--routing-retries",
                str(retry_path),
            ),
        )
        retry_call = self.calls[0]
        self.assertEqual(
            expected,
            (
                retry_call["arguments"]["model"],
                retry_call["arguments"]["reasoning_effort"],
            ),
        )
        self.assertEqual(retry, retry_call["routing_retry"])
        declaration = json.loads(self.declaration.read_text(encoding="utf-8"))
        self.assertEqual(
            retry, declaration["agents"][0]["native_call"]["routing_retry"]
        )

        self.assertEqual(tier, declaration["agents"][0]["assigned_tier"])
        self.assertEqual(profile, declaration["agents"][0]["start_profile"])
        retry_child = self.fake_spawn(
            retry_call,
            final_message=(
                "- **IMPL-1: OK** — targeted retry passed\nTerminal state: complete\n"
            ),
        )
        self.bind(retry_call, retry_child)
        launch = tier_honouring.read_record(Path(retry_call["record"]), "codex")
        self.assertEqual(expected, (launch.model, launch.effort))
        self.assertEqual(("IMPL-1",), launch.cards)
        self.assertEqual({"IMPL-1": "OK"}, launch.card_statuses)
        self.assertEqual(prepared["tier_resolution"], str(self.declaration))

    def test_native_report_without_status_or_terminal_state_is_unreadable(self) -> None:
        from tools import tier_honouring

        self.setup_guide(["standard"])
        self.prepare()
        call = self.calls[0]
        child = self.fake_spawn(call, final_message="The work is complete.")
        self.bind(call, child)

        launch = tier_honouring.read_record(Path(call["record"]), "codex")

        self.assertIsNone(launch.card_statuses)

    def test_bind_does_not_leave_the_binding_when_sidecar_creation_refuses(
        self,
    ) -> None:
        self.setup_guide(["standard"])
        self.prepare()
        call = self.calls[0]
        child = self.fake_spawn(call)
        record = Path(call["record"])
        sidecar = record.with_suffix(".meta.json")
        sidecar.write_text("existing metadata", encoding="utf-8")

        with self.assertRaises(FileExistsError):
            codex_native.bind(self.declaration, call["agent"], child)

        self.assertFalse(record.exists())
        self.assertEqual("existing metadata", sidecar.read_text(encoding="utf-8"))

    def test_bind_refuses_an_empty_scope_without_writing_either_file(self) -> None:
        self.setup_guide(["standard"])
        self.prepare()
        declaration = json.loads(self.declaration.read_text(encoding="utf-8"))
        call = declaration["agents"][0]["native_call"]
        call["writer_dispatch"]["test_scope"]["cards"] = []
        self.declaration.write_text(json.dumps(declaration), encoding="utf-8")
        record = Path(call["record"])
        sidecar = record.with_suffix(".meta.json")

        with (
            patch.object(codex_native, "binding_records", return_value=[]),
            self.assertRaisesRegex(ValueError, "declared writer scope has no cards"),
        ):
            codex_native.bind(self.declaration, call["agent"], self.parent)

        self.assertFalse(record.exists())
        self.assertFalse(sidecar.exists())

    def capture(self, call: dict, expected: int = 0) -> dict:
        return self.cli(
            round_evidence.main,
            [
                "capture",
                "--root",
                str(self.root),
                "--expected-base",
                self.base,
                "--agent",
                call["agent"],
                "--runtime",
                "codex",
                "--record",
                call["record"],
            ],
            expected,
        )

    def test_public_native_wave_through_independent_admission(self) -> None:
        with patch.object(
            round_evidence,
            "installed_codex_version",
            side_effect=AssertionError("native must not probe CLI"),
        ):
            result = self.prepare()
        self.assertFalse(result["launched"])
        self.assertEqual(
            [
                (c["arguments"]["model"], c["arguments"]["reasoning_effort"])
                for c in self.calls
            ],
            [
                ("gpt-6.1-terra", "low"),
                ("gpt-6.2-sol", "low"),
                ("gpt-6.3-astra", "high"),
            ],
        )
        self.assertEqual(len(inner_redispatch._rows(self.ledger.read_text())), 1)
        for i, call in enumerate(self.calls, 1):
            child = self.fake_spawn(call)
            self.bind(call, child)
            (self.root / f"f{i}.py").write_text(f"writer {i}\n")
        # One shared workspace, disjoint bytes per terminal child. The ledger is
        # the integration owner's change, never a card writer's attributed file.
        captures = []
        for i, call in enumerate(self.calls, 1):
            snapshot = self.capture(call)
            self.assertEqual(set(snapshot["produced_entries"]), {f"f{i}.py"})
            captures.append(snapshot)
        writer_heads = []
        for i in range(1, 4):
            git(
                self.root,
                "commit",
                "--only",
                "-qm",
                f"verbatim writer {i}",
                "--",
                f"f{i}.py",
            )
            writer_heads.append(git(self.root, "rev-parse", "HEAD"))
        writer_head = git(self.root, "rev-parse", "HEAD")
        (self.root / "f1.py").write_text("integration correction\n")
        admitted_head = self.commit(
            "integration correction and existing budget reservation"
        )
        self.assertEqual(
            self.capture(self.calls[0], 1)["error"].strip(),
            "round evidence blocked: CODEX_NATIVE_HEAD: capture must precede commits; retain the original native capture; "
            + next_step(round_evidence.ROUTE_COLLECT),
        )
        integration = self.cli(
            round_evidence.main,
            [
                "capture",
                "--root",
                str(self.root),
                "--expected-base",
                writer_head,
                "--integration-owner",
                "orchestrator:integration",
            ],
        )
        captures.append(integration)
        capture_args = []
        for i, snapshot in enumerate(captures):
            path = self.directory / f"capture-{i}.json"
            path.write_text(json.dumps(snapshot))
            capture_args += ["--capture", str(path)]
        collected = self.cli(
            round_evidence.main,
            [
                "collect",
                "--root",
                str(self.root),
                "--guide",
                str(self.guide),
                "--wave",
                "1",
                "--admitted-head",
                admitted_head,
                "--integration-path",
                "ledger.md",
                "--integration-repair",
                "ledger.md=existing budget reservation",
                "--integration-path",
                "f1.py",
                "--integration-repair",
                "f1.py=post-writer integration correction",
                *capture_args,
            ],
        )
        self.assertEqual(
            next(
                r["final_head"]
                for r in collected["receipts"]
                if r["owner"] == "child-1"
            ),
            writer_heads[0],
        )
        collection = self.directory / "collection.json"
        collection.write_text(json.dumps(collected))
        probe = self.cli(
            round_evidence.main,
            [
                "admitted-state",
                "--probe",
                "--root",
                str(self.root),
                "--guide",
                str(self.guide),
                "--collected",
                str(collection),
                "--head",
                admitted_head,
            ],
        )
        self.assertEqual(len(probe["writers"]), 4)
        comparison = tier_honouring.compare(
            tier_honouring.read_plan(self.guide.read_text()),
            [
                tier_honouring.read_record(Path(c["record"]), "codex")
                for c in self.calls
            ],
            tier_honouring.read_declaration(self.declaration),
        )
        self.assertEqual(comparison.exit_code, 0, tier_honouring.render(comparison))
        verifier = self.native_dir / "verifier.jsonl"
        write_rows(
            verifier,
            [
                {
                    "type": "session_meta",
                    "timestamp": instant(),
                    "payload": {"id": "independent-verifier"},
                },
                {
                    "type": "turn_context",
                    "timestamp": instant(),
                    "payload": {"model": "gpt-6.3-astra", "effort": "high"},
                },
            ],
        )
        state_file = self.directory / "admission.json"
        self.cli(
            round_evidence.main,
            [
                "admitted-state",
                "--root",
                str(self.root),
                "--guide",
                str(self.guide),
                "--collected",
                str(collection),
                "--runtime",
                "codex",
                "--orchestrator-runtime",
                "codex",
                "--native",
                str(verifier),
                "--execution-owner",
                "verifier",
                "--verdict-owner",
                "verifier",
                "--output",
                str(state_file),
            ],
        )
        admitted = json.loads(
            produce_record("codex", verifier, json.loads(state_file.read_text()))
        )
        self.assertEqual(admitted["verifier_resolved_model"], "gpt-6.3-astra")

    def test_multicard_repair_preserves_exact_scope_and_feedback_through_collection(
        self,
    ) -> None:
        self.guide = self.root / "docs/impl-guides/guide.md"
        self.guide.parent.mkdir(parents=True)
        selected = ["IMPL-1", "IMPL-3", "IMPL-4"]
        self.guide.write_text(
            "**Parent cycle:** `cycle.md`\n**Start profile:** default\n\n"
            + "".join(
                f"### IMPL-{i}: Change {i}\n\n#### Scope\n- Files: `f{1 if i < 3 else 2}.py`\n\n"
                for i in range(1, 6)
            )
            + "## Execution plan\n\n### Guide execution wave 1 (parallel)\n"
            "- **Agent 1 — Workstream W1: first** — IMPL-1, IMPL-2 — files: `f1.py` — complexity: M — reasoning: economy\n"
            "- **Agent 2 — Workstream W2: second** — IMPL-3, IMPL-4, IMPL-5 — files: `f2.py` — complexity: M — reasoning: standard\n"
        )
        feedback = self.root / "feedback.md"
        feedback.write_text(
            "# Verification\n\n**Source:** `docs/impl-guides/guide.md`, `implementation.md`, `none`\n\n## Card verification\n"
            "| Card | Outcome | Evidence |\n|---|---|---|\n"
            + "".join(
                f"| `docs/impl-guides/guide.md#IMPL-{i}` | {'partial' if f'IMPL-{i}' in selected else 'verified'} | exact independent feedback {i} |\n"
                for i in range(1, 6)
            )
        )
        self.base = self.commit("multicard guide and independent feedback")
        self.prepare(run="whole")
        self.assertEqual(
            [c["writer_dispatch"]["test_scope"]["cards"] for c in self.calls],
            [["IMPL-1", "IMPL-2"], ["IMPL-3", "IMPL-4", "IMPL-5"]],
        )
        request = json.loads(self.budget.read_text())
        self.budget.write_text(
            json.dumps(
                {
                    **request,
                    "kind": "repair",
                    "cycle": 1,
                    "dispatch": "repair",
                    "feedback": "feedback.md",
                }
            )
        )
        extra = ("--cards", ",".join(selected), "--verification", "feedback.md")
        self.prepare(run="repair", extra=extra)
        self.assertEqual(
            [
                list(a.plan.cards)
                for a in codex_wave.read_wave_agents(
                    self.guide.read_text(), 1, selected
                )
            ],
            [["IMPL-1"], ["IMPL-3", "IMPL-4"]],
        )
        self.assertEqual(
            [c["writer_dispatch"]["test_scope"]["cards"] for c in self.calls],
            [["IMPL-1"], ["IMPL-3", "IMPL-4"]],
        )
        ledger = self.ledger.read_bytes()
        self.assertEqual(
            [row[4] for row in inner_redispatch._rows(self.ledger.read_text())],
            ["planned", "repair"],
        )
        declaration = json.loads(self.declaration.read_text())
        self.assertEqual(
            [
                a["native_call"]["writer_dispatch"]["test_scope"]["cards"]
                for a in declaration["agents"]
            ],
            [["IMPL-1"], ["IMPL-3", "IMPL-4"]],
        )
        for call in self.calls:
            brief = Path(call["writer_dispatch"]["brief"]).read_text()
            assigned = call["writer_dispatch"]["test_scope"]["cards"]
            self.assertEqual(re.findall(r"^### (IMPL-\d+):", brief, re.M), assigned)
            self.assertEqual(
                re.findall(
                    r"^Read `([^`]+)` in full from your exact-base checkout before writing\.",
                    brief,
                    re.M,
                ),
                ["feedback.md"],
            )
            wave_driver.validate_writer_call(
                self.guide,
                self.guide.read_text(),
                1,
                call,
                cards=selected,
                verification=feedback,
            )
        original = copy.deepcopy(self.calls)
        first_brief = Path(self.calls[0]["writer_dispatch"]["brief"])
        original_text = first_brief.read_text()
        for mutation in ("extra-card", "feedback"):
            calls = copy.deepcopy(original)
            if mutation == "extra-card":
                calls[0]["writer_dispatch"]["test_scope"]["cards"].append("IMPL-2")
            else:
                first_brief.write_text(
                    original_text.replace("`feedback.md`", "`other-feedback.md`")
                )
                calls[0]["arguments"]["message"] = wave_driver.brief_instruction(
                    str(first_brief),
                    hashlib.sha256(first_brief.read_bytes()).hexdigest(),
                    native=True,
                )
            calls[0]["arguments"]["task_name"] = codex_native.task_name(calls[0])
            calls_path = self.directory / f"{mutation}.json"
            calls_path.write_text(json.dumps(calls))
            refused = self.cli(
                round_evidence.main,
                [
                    "declare",
                    "--guide",
                    str(self.guide),
                    "--wave",
                    "1",
                    "--calls",
                    str(calls_path),
                    "--output",
                    str(self.directory / f"{mutation}-declaration.json"),
                    *extra,
                ],
                1,
            )
            self.assertTrue(
                refused["error"].startswith(
                    "round evidence blocked: WRITER_TEST_SCOPE:"
                )
            )
            self.assertFalse((self.directory / f"{mutation}-declaration.json").exists())
            self.assertEqual(self.transport_calls, [])
            self.assertEqual(self.ledger.read_bytes(), ledger)
            first_brief.write_text(original_text)
        captures = []
        for i, call in enumerate(self.calls, 1):
            child = self.fake_spawn(call)
            self.bind(call, child)
            (self.root / f"f{i}.py").write_text(f"repaired writer {i}\n")
        captures = [self.capture(call) for call in self.calls]
        for i in (1, 2):
            git(self.root, "commit", "--only", "-qm", f"writer {i}", "--", f"f{i}.py")
        writer_head = git(self.root, "rev-parse", "HEAD")
        head = self.commit("retained planned and repair cost")
        captures.append(
            self.cli(
                round_evidence.main,
                [
                    "capture",
                    "--root",
                    str(self.root),
                    "--expected-base",
                    writer_head,
                    "--integration-owner",
                    "orchestrator:integration",
                ],
            )
        )
        capture_args = []
        for i, snapshot in enumerate(captures):
            path = self.directory / f"repair-capture-{i}.json"
            path.write_text(json.dumps(snapshot))
            capture_args += ["--capture", str(path)]
        args = [
            "collect",
            "--root",
            str(self.root),
            "--guide",
            str(self.guide),
            "--wave",
            "1",
            "--admitted-head",
            head,
            "--integration-path",
            "ledger.md",
            "--integration-repair",
            "ledger.md=retained cost",
            *capture_args,
        ]
        collected = self.cli(round_evidence.main, [*args, *extra])
        self.assertEqual(
            [w["cards"] for w in collected["manifest"]["workers"]],
            [["IMPL-1"], ["IMPL-3", "IMPL-4"], []],
        )
        self.assertEqual(self.ledger.read_bytes(), ledger)
        self.assertEqual(
            self.cli(
                round_evidence.main,
                [
                    *args,
                    "--cards",
                    "IMPL-1,IMPL-2,IMPL-3,IMPL-4",
                    "--verification",
                    "feedback.md",
                ],
                1,
            )["error"].strip(),
            "round evidence blocked: native collection cards differ from declared writer scope; "
            + next_step(round_evidence.ROUTE_COLLECT_CARDS),
        )

    def test_native_prepare_renders_decisions_that_start_native_admits(self) -> None:
        # OP-04: the native route takes the same code-owned slot through
        # `prepare --native-capabilities --decisions`, and the writer's startup
        # admission hashes exactly the decision-bearing brief that was declared.
        decisions = self.directory / "decisions.json"
        decisions.write_text(json.dumps({"IMPL-2": ["G-NATIVE: A (probe-native)"]}))
        self.prepare(extra=("--decisions", str(decisions)))
        bearing = [c for c in self.calls if "decisions" in c["writer_dispatch"]]
        self.assertEqual([call["agent"] for call in bearing], ["Agent 2"])
        brief = Path(bearing[0]["writer_dispatch"]["brief"]).read_text()
        self.assertEqual(
            (
                brief.count("probe-native"),
                brief.count(wave_driver.DECISIONS_HEADING),
                brief.count("## Mandatory HEAD precondition"),
            ),
            (1, 1, 1),
        )
        self.start_writer(bearing[0])

    def test_promotions_keep_existing_resolver(self) -> None:
        self.setup_guide(["standard", "high"], "promoted")
        self.prepare()
        self.assertEqual(
            [c["arguments"]["model"] for c in self.calls],
            ["gpt-6.2-sol", "gpt-6.3-astra"],
        )

    def test_native_pairs_read_the_contract_of_the_named_toolkit(self) -> None:
        # `--toolkit` names the table the Claude pairs and the declaring
        # subprocess read; the native Codex pairs read the running module's file.
        import shutil

        toolkit = self.directory / "toolkit"
        source = Path(wave_driver.__file__).resolve().parents[1]
        for part in ("tools", "references"):
            shutil.copytree(source / part, toolkit / part, symlinks=True)
        contract = toolkit / "references" / "runtime-execution.md"
        text = contract.read_text(encoding="utf-8")
        terra = "| Terra at `low` (`gpt-6.1-terra`, 6.1) |"
        self.assertEqual(1, text.count(terra))
        contract.write_text(
            text.replace(terra, "| Sol at `low` |"),
            encoding="utf-8",
        )
        self.setup_guide(["economy"])
        self.prepare(extra=("--toolkit", str(toolkit)))
        declared = json.loads(self.declaration.read_text())["agents"]
        self.assertEqual(
            (["gpt-6.2-sol"], ["gpt-6.2-sol"]),
            (
                [c["arguments"]["model"] for c in self.calls],
                [entry["declared_model"] for entry in declared],
            ),
        )

    def test_native_collection_replays_the_bound_toolkit_contract(self) -> None:
        self._native_replay(legacy=False)

    def test_native_collection_replays_a_pre_digest_declaration(self) -> None:
        self._native_replay(legacy=True)

    def _native_replay(self, *, legacy: bool) -> None:
        import shutil

        toolkit = self.directory / "historical-toolkit"
        source = Path(wave_driver.__file__).resolve().parents[1]
        for part in ("tools", "references"):
            shutil.copytree(source / part, toolkit / part, symlinks=True)
        contract = toolkit / "references/runtime-execution.md"
        live = contract.read_text(encoding="utf-8")
        historical = live.replace(
            "| Terra at `low` (`gpt-6.1-terra`, 6.1) |", "| Sol at `low` |"
        )
        self.assertNotEqual(live, historical)
        contract.write_text(historical, encoding="utf-8")
        git(toolkit, "init", "-q")
        git(
            toolkit,
            "add",
            "references/runtime-execution.md",
            "references/worker-execution-protocol.md",
        )
        git(
            toolkit,
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@example.invalid",
            "commit",
            "-qm",
            "historical calibration",
        )

        self.fixture_toolkit = toolkit
        self.setup_guide(["economy"])
        self.prepare(extra=("--toolkit", str(toolkit)))
        call = self.calls[0]
        self.assertEqual(call["arguments"]["model"], "gpt-6.2-sol")
        if legacy:
            declaration = json.loads(self.declaration.read_text())
            declaration["agents"][0].pop("native_contract_sha256")
            self.declaration.write_text(json.dumps(declaration))
        child = self.fake_spawn(call)
        self.bind(call, child)
        snapshot = self.capture(call)
        contract.write_text(live, encoding="utf-8")

        self.assertEqual(
            (snapshot["expected_base"], snapshot["expected_base"]),
            round_evidence.native_producing_interval(
                self.root, snapshot, snapshot["expected_base"], ["IMPL-1"]
            ),
        )
        if legacy:
            original = git(toolkit, "rev-parse", "HEAD")
            git(
                toolkit,
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "commit",
                "-qam",
                "live calibration",
            )
            entry = declaration["agents"][0]
            with self.assertRaisesRegex(
                ValueError, "no unambiguous toolkit calibration"
            ):
                codex_native.native_launch_contract(entry, instant())
            entry["native_call"]["writer_dispatch"]["base"] = original
            self.assertEqual(
                codex_native.native_launch_contract(entry, instant()), historical
            )

    def test_a_hunt_then_repair_keeps_cost_and_launch_base(self) -> None:
        from tools import codex_wave

        request = {
            **json.loads(self.budget.read_text()),
            "kind": "hunt",
            "cycle": 1,
            "dispatch": "hunt",
        }
        hunted = inner_redispatch.admit(
            root=self.root,
            guide=self.guide,
            wave=1,
            agents=["hunt-owner"],
            request=request,
        )
        hunt = self.ledger.read_bytes()
        # The hunt's reservation is a commit, so the next base is clean.
        self.base = git(self.root, "rev-parse", "HEAD")
        self.assertEqual(hunted["commit"], self.base)
        codex_wave._validate_source(self.root, self.base)
        self.budget.write_text(
            json.dumps({**request, "kind": "repair", "dispatch": "repair"})
        )
        self.prepare()
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), self.base)
        self.assertEqual(git(self.root, "rev-parse", "HEAD~1"), hunted["commit"])
        self.assertTrue(self.ledger.read_bytes().startswith(hunt))
        self.assertEqual(
            [r[4] for r in inner_redispatch._rows(self.ledger.read_text())],
            ["hunt", "repair"],
        )
        reserved = self.ledger.read_bytes()
        for call in self.calls:
            self.start_writer(call)
        self.assertEqual(self.ledger.read_bytes(), reserved)
        # A well-formed rewrite that drops the hunt still violates launch history.
        rows = self.ledger.read_text().splitlines(keepends=True)
        self.ledger.write_text(
            "".join(line for line in rows if " | hunt | " not in line)
        )
        git(self.root, "add", "ledger.md")
        self.assertEqual(
            self.start_writer(self.calls[0], 1)["error"].strip(),
            "round evidence blocked: CODEX_NATIVE_EVIDENCE: this declaration "
            "already has a first admission; use --continue; "
            + next_step(round_evidence.ROUTE_START_NATIVE_CONTINUE),
        )

    def test_shared_start_refuses_foreign_self_ledger_and_head_changes(self) -> None:
        self.prepare()
        call = self.calls[0]
        ledger = self.ledger.read_bytes()
        for path in ("foreign.txt", "f1.py"):
            with self.subTest(path=path):
                target = self.root / path
                before = target.read_bytes() if target.exists() else None
                target.write_text("unadmitted\n")
                self.assertEqual(
                    self.start_writer(call, 1)["error"].strip(),
                    "round evidence blocked: CODEX_NATIVE_EVIDENCE: the shared "
                    f"checkout carries unrelated or altered paths: {path}",
                )
                if before is None:
                    target.unlink()
                else:
                    target.write_bytes(before)
        for mutation in ("unstaged", "staged", "rollback", "valid-replacement"):
            with self.subTest(ledger=mutation):
                if mutation == "rollback":
                    # The ledger before the reservation commit the wave starts at.
                    self.ledger.write_text(
                        git(self.root, "show", "HEAD~1:ledger.md") + "\n"
                    )
                elif mutation == "valid-replacement":
                    row = inner_redispatch._rows(ledger.decode())[0]
                    values = (*row[:7], "replacement-dispatch")
                    event = (
                        "launch:"
                        + hashlib.sha256(
                            json.dumps(values, separators=(",", ":")).encode()
                        ).hexdigest()
                    )
                    self.ledger.write_text(
                        ledger.decode().replace(
                            " | ".join(row), " | ".join((*values, event))
                        )
                    )
                else:
                    self.ledger.write_text(
                        ledger.decode().replace("# Ledger", "# Changed Ledger")
                    )
                if mutation != "unstaged":
                    git(self.root, "add", "ledger.md")
                self.start_writer(call, 1)
                self.ledger.write_bytes(ledger)
                git(self.root, "add", "ledger.md")
        git(self.root, "commit", "--allow-empty", "--only", "-qm", "moved HEAD")
        self.assertEqual(
            self.start_writer(call, 1)["error"].strip(),
            "round evidence blocked: CODEX_NATIVE_HEAD: shared checkout differs from expected base",
        )

    def test_start_native_continuation_binds_the_first_admission(self) -> None:
        from tools import writer_checks

        with self.prepared_native_run("continuation") as call:
            first = self.start_native(call)
            self.assertEqual("proceed", first["decision"])
            (self.root / "f1.py").write_text("writer has begun\n")
            continued = self.start_native(call, continue_admission=True)
            self.assertEqual("continue", continued["decision"])
            admission_path = writer_checks.ledger_path(
                Path(call["writer_dispatch"]["brief"]), call["agent"]
            ).with_suffix(".start-native.jsonl")
            rows = [
                json.loads(line)
                for line in admission_path.read_text(encoding="utf-8").splitlines()
            ]
            self.assertEqual(
                [("first", "proceed"), ("continue", "continue")],
                [(row["mode"], row["decision"]) for row in rows],
            )
            self.assertEqual(call["writer_dispatch"], rows[0]["dispatch"])
            self.assertEqual(call["arguments"]["task_name"], rows[0]["task_name"])
            self.assertEqual(self.base, rows[0]["head"])

        with self.prepared_native_run("continuation-no-first") as missing_call:
            missing = self.start_native(
                missing_call, continue_admission=True, expected=1
            )
            self.assertEqual(
                (
                    "round evidence blocked: CODEX_NATIVE_EVIDENCE: --continue requires the matching first admission; "
                    + next_step(round_evidence.ROUTE_START_NATIVE)
                ),
                missing["error"].strip(),
            )
            missing_path = writer_checks.ledger_path(
                Path(missing_call["writer_dispatch"]["brief"]),
                missing_call["agent"],
            ).with_suffix(".start-native.jsonl")
            self.assertEqual(
                ("continue", "refuse"),
                tuple(
                    json.loads(missing_path.read_text().splitlines()[-1])[key]
                    for key in ("mode", "decision")
                ),
            )

        for run, field, replacement in (
            ("continuation-other-declaration", "declaration_sha256", "0" * 64),
            ("continuation-other-dispatch", "dispatch", {"different": True}),
        ):
            with (
                self.subTest(identity=field),
                self.prepared_native_run(run) as changed_call,
            ):
                self.start_native(changed_call)
                changed_path = writer_checks.ledger_path(
                    Path(changed_call["writer_dispatch"]["brief"]),
                    changed_call["agent"],
                ).with_suffix(".start-native.jsonl")
                first_row = json.loads(changed_path.read_text().splitlines()[0])
                first_row[field] = replacement
                changed_path.write_text(json.dumps(first_row) + "\n")
                refused = self.start_native(
                    changed_call, continue_admission=True, expected=1
                )
                self.assertEqual(
                    (
                        "round evidence blocked: CODEX_NATIVE_EVIDENCE: --continue requires the matching first admission; "
                        + next_step(round_evidence.ROUTE_START_NATIVE)
                    ),
                    refused["error"].strip(),
                )

        with self.prepared_native_run("continuation-moved-head") as moved_call:
            self.start_native(moved_call)
            self.commit("HEAD moved after first native admission")
            self.base = git(self.root, "rev-parse", "HEAD")
            moved = self.start_native(moved_call, continue_admission=True, expected=1)
            self.assertEqual(
                "round evidence blocked: CODEX_NATIVE_HEAD: shared checkout differs "
                f"from expected base; {next_step()}",
                moved["error"].strip(),
            )

        with self.prepared_native_run("continuation-foreign-path") as foreign_call:
            self.start_native(foreign_call)
            (self.root / "foreign.txt").write_text("foreign\n")
            foreign = self.start_native(
                foreign_call, continue_admission=True, expected=1
            )
            self.assertEqual(
                "round evidence blocked: CODEX_NATIVE_EVIDENCE: the shared checkout "
                "carries unrelated or altered paths: foreign.txt",
                foreign["error"].strip(),
            )

        with (
            self.prepared_native_run("continuation-overlap"),
            self.assertRaisesRegex(ValueError, "overlapping ownership"),
        ):
            codex_native.admit_workspace(
                self.root,
                self.base,
                {"Agent 1": ["f1.py"], "Agent 2": ["f1.py"]},
                continuing_agent="Agent 1",
                cost_records={},
            )

        with self.prepared_native_run("claimed-start-without-row") as claimed_call:
            claimed_child = self.fake_spawn(
                claimed_call,
                final_message="start-native PASS",
                admit_start=False,
            )
            claimed = self.bind(claimed_call, claimed_child, expected=1)
            self.assertEqual(
                (
                    "round evidence blocked: CODEX_NATIVE_EVIDENCE: first start-native "
                    "admission is missing or unreadable"
                ),
                claimed["error"].strip(),
            )

        with self.prepared_native_run("no-edits-claim") as no_edits_call:
            no_edits_child = self.fake_spawn(
                no_edits_call,
                final_message="No edits.",
                direct_start=True,
            )
            (self.root / "f1.py").write_text("an owned change\n")
            self.bind(no_edits_call, no_edits_child)
            capture = self.capture(no_edits_call)
            self.assertEqual({"f1.py"}, set(capture["produced_entries"]))

    def test_bind_native_refuses_a_first_admission_outside_the_child_window(
        self,
    ) -> None:
        from tools import writer_checks

        with self.prepared_native_run("continuation-time-window") as call:
            child = self.fake_spawn(call, direct_start=True)
            admission_path = writer_checks.ledger_path(
                Path(call["writer_dispatch"]["brief"]), call["agent"]
            ).with_suffix(".start-native.jsonl")
            row = json.loads(admission_path.read_text(encoding="utf-8"))
            row["time"] = "2000-01-01T00:00:00+00:00"
            admission_path.write_text(json.dumps(row) + "\n", encoding="utf-8")

            refused = self.bind(call, child, expected=1)
            self.assertEqual(
                "round evidence blocked: CODEX_NATIVE_EVIDENCE: first start-native "
                "admission time lies outside the native child's spawn-to-terminal "
                "window",
                refused["error"].strip(),
            )

    def test_prepare_and_declare_reject_an_altered_committed_reservation(self) -> None:
        prepared = self.prepare()
        self.ledger.write_text(
            self.ledger.read_text().replace("# Ledger", "# Altered Ledger")
        )
        altered = self.ledger.read_bytes()
        self.assertEqual(
            self.prepare(2, "refused")["error"].strip(),
            "wave driver: CODEX_NATIVE_EVIDENCE: the shared checkout carries "
            "unrelated or altered paths: ledger.md",
        )
        refused = self.cli(
            round_evidence.main,
            [
                "declare",
                "--guide",
                str(self.guide),
                "--wave",
                "1",
                "--calls",
                prepared["calls"],
                "--output",
                str(self.directory / "refused.json"),
            ],
            1,
        )
        self.assertEqual(
            refused["error"].strip(),
            "round evidence blocked: CODEX_NATIVE_EVIDENCE: the shared checkout "
            "carries unrelated or altered paths: ledger.md",
        )
        self.assertEqual(self.ledger.read_bytes(), altered)

    def test_native_prepare_refuses_overlap_without_reserving(self) -> None:
        self.guide.write_text(self.guide.read_text().replace("f2.py", "f1.py"))
        self.base = self.commit("conflicting ownership")
        ledger = self.ledger.read_bytes()
        self.assertEqual(
            self.prepare(2)["error"].strip(),
            "wave driver: CODEX_NATIVE_OWNERSHIP: overlapping ownership: Agent 1 and Agent 2",
        )
        self.assertEqual(self.ledger.read_bytes(), ledger)
        self.assertEqual(git(self.root, "diff", "--cached"), "")

    def test_native_ownership_overlap_refuses_declaration_and_start(
        self,
    ) -> None:
        prepared = self.prepare()
        payload = json.loads(self.declaration.read_text())
        call = payload["agents"][1]["native_call"]
        call["writer_dispatch"]["test_scope"]["owned_files"] = ["f1.py"]
        call["arguments"]["task_name"] = codex_native.task_name(call)
        self.declaration.write_text(json.dumps(payload))
        self.assertEqual(
            self.start_writer(self.calls[0], 1)["error"].strip(),
            "round evidence blocked: CODEX_NATIVE_OWNERSHIP: overlapping ownership: Agent 1 and Agent 2",
        )
        calls = json.loads(Path(prepared["calls"]).read_text())
        calls[1] = call
        Path(prepared["calls"]).write_text(json.dumps(calls))
        refused = self.cli(
            round_evidence.main,
            [
                "declare",
                "--guide",
                str(self.guide),
                "--wave",
                "1",
                "--calls",
                prepared["calls"],
                "--output",
                str(self.directory / "overlap.json"),
            ],
            1,
        )
        self.assertEqual(
            refused["error"].strip(),
            "round evidence blocked: CODEX_NATIVE_OWNERSHIP: overlapping ownership: Agent 1 and Agent 2",
        )
        self.assertEqual(len(inner_redispatch._rows(self.ledger.read_text())), 1)

    def test_prelaunch_refusals_do_not_launch_or_reserve(self) -> None:
        original = json.loads(self.capabilities.read_text())
        original_ledger = self.ledger.read_bytes()
        for name, mutate in (
            ("missing-model", lambda c: c["models"].pop("gpt-6.2-sol")),
            (
                "legacy-is-not-alias",
                lambda c: c.update(models={"gpt-5.6-luna": ["max"]}),
            ),
            ("missing-evidence", lambda c: c.pop("evidence")),
            ("missing-effort-control", lambda c: c.update(selectors=["model"])),
            (
                "missing-record",
                lambda c: c.update(parent_record=str(self.directory / "absent")),
            ),
            ("cli-catalogue", lambda c: c.update(schema="model/list")),
        ):
            with self.subTest(name=name):
                candidate = copy.deepcopy(original)
                mutate(candidate)
                self.capabilities.write_text(json.dumps(candidate))
                self.prepare(2, name)
                self.assertEqual(self.ledger.read_bytes(), original_ledger)
                self.assertEqual(git(self.root, "diff", "--cached"), "")
                self.assertEqual(self.transport_calls, [])
        with self.assertRaisesRegex(
            ValueError, "native availability is not CLI evidence"
        ):
            resolve_codex_pair("standard", "default", original)

    def test_actual_call_mismatch_and_missing_terminal_cannot_be_collected(
        self,
    ) -> None:
        self.setup_guide(["standard"])
        self.prepare()
        call = self.calls[0]
        child = self.fake_spawn(call, change=("model", "gpt-6-astra"))
        refused = self.bind(call, child, 1)
        self.assertEqual(
            refused["error"].strip(),
            "round evidence blocked: CODEX_NATIVE_EVIDENCE: actual spawn model differs from declaration",
        )
        self.assertFalse(Path(call["record"]).exists())
        self.assertFalse(Path(call["record"]).with_suffix(".meta.json").exists())
        self.assertEqual(len(inner_redispatch._rows(self.ledger.read_text())), 1)
        # Fixing the fake runtime stream tests terminal failure, not budget reset.
        parent_rows = codex_native.rows(self.parent)
        parent_rows[1]["payload"]["arguments"] = json.dumps(call["arguments"])
        write_rows(self.parent, parent_rows)
        child_rows = codex_native.rows(child)
        child_rows[2]["payload"]["model"] = call["arguments"]["model"]
        write_rows(child, child_rows[:-1])
        self.assertEqual(
            self.bind(call, child, 1)["error"].strip(),
            "round evidence blocked: CODEX_NATIVE_EVIDENCE: native writer has no terminal event for its accepted turn",
        )

    def test_a_late_same_turn_item_after_the_terminal_still_binds(self) -> None:
        # Consumer 16.12.94: a yielded command finished 26 s after task_complete.
        self.setup_guide(["standard"])
        self.prepare()
        call = self.calls[0]
        child = self.fake_spawn(call)
        child_rows = codex_native.rows(child)
        child_rows.append(
            {
                "type": "event_msg",
                "timestamp": instant(),
                "payload": {
                    "type": "item_completed",
                    "turn_id": child_rows[-1]["payload"]["turn_id"],
                    "item": {"type": "CommandExecution", "status": "completed"},
                },
            }
        )
        write_rows(child, child_rows)
        self.bind(call, child)
        self.assertTrue(Path(call["record"]).with_suffix(".meta.json").exists())

    def test_head_failure_and_existing_declaration_preserve_budget(self) -> None:
        git(self.root, "commit", "--allow-empty", "-qm", "moved head")
        self.assertEqual(
            self.prepare(2)["error"].strip(),
            "wave driver: CODEX_NATIVE_HEAD: shared checkout differs from expected base",
        )
        self.assertEqual(inner_redispatch._rows(self.ledger.read_text()), [])
        self.base = git(self.root, "rev-parse", "HEAD")
        self.prepare()
        ledger = self.ledger.read_bytes()
        self.prepare(2)
        self.assertEqual(self.ledger.read_bytes(), ledger)

    def test_late_record_tampering_is_rechecked_at_capture(self) -> None:
        self.setup_guide(["economy"])
        self.prepare()
        call = self.calls[0]
        child = self.fake_spawn(call)
        self.bind(call, child)
        records = codex_native.rows(child)
        records[2]["payload"]["effort"] = "medium"
        write_rows(child, records)
        self.assertEqual(
            self.capture(call, 1)["error"].strip(),
            "round evidence blocked: CODEX_NATIVE_EVIDENCE: child accepted model/effort differs from declaration",
        )

    def test_cli_and_native_availability_remain_transport_local(self) -> None:
        from tools import codex_wave, context_packet

        # The native capabilities admit the wave; the CLI catalogue launches the
        # same committed reservation only for what model/list itself offers.
        self.prepare()
        self.assertEqual(len(self.calls), 3)
        self.assertEqual(self.transport_calls, [])
        text = self.guide.read_text()
        briefs = []
        for i, agent in enumerate(wave_driver.read_wave_agents(text, 1)):
            path = self.directory / f"cli-brief-{i}.txt"
            path.write_text(
                wave_driver.render_brief(
                    guide_path=self.guide,
                    guide=text,
                    wave=1,
                    base=self.base,
                    agent=agent,
                    prefix=context_packet.full_worker_prefix(
                        wave_driver.TOOLKIT_ROOT
                    ).decode(),
                    brief=path,
                )
            )
            briefs.append(path)
            self.assertIn(wave_driver.PROCESS_RULE, path.read_text())
        cli_catalogue = {
            "data": [
                {
                    "model": "gpt-6-astra",
                    "supportedReasoningEfforts": [{"reasoningEffort": "ultra"}],
                }
            ],
            "nextCursor": None,
        }
        ledger = self.ledger.read_bytes()
        with (
            patch.object(
                codex_wave, "resolved_codex_path", return_value=Path("/fixture/codex")
            ),
            patch.object(
                codex_wave, "installed_codex_version", return_value="codex-cli 0.154.0"
            ),
            self.assertRaisesRegex(ValueError, "not uniquely present in model/list"),
        ):
            codex_wave.prepare_wave(
                root=self.root,
                guide=self.guide,
                wave=1,
                base=self.base,
                catalogue=cli_catalogue,
                records=self.directory / "cli-records",
                worktrees=self.directory / "cli-worktrees",
                prompt_files=briefs,
                execution_budget=json.loads(self.budget.read_text()),
            )
        self.assertEqual(self.ledger.read_bytes(), ledger)
        self.assertEqual(list((self.directory / "cli-worktrees").iterdir()), [])

    def test_combined_writer_commit_cannot_fake_individual_provenance(self) -> None:
        self.setup_guide(["economy", "standard"])
        self.prepare()
        for i, call in enumerate(self.calls, 1):
            self.bind(call, self.fake_spawn(call))
            (self.root / f"f{i}.py").write_text("changed\n")
        snapshots = [self.capture(call) for call in self.calls]
        head = self.commit("combined output is not a writer interval")
        args = []
        for i, snapshot in enumerate(snapshots):
            path = self.directory / f"combined-{i}.json"
            path.write_text(json.dumps(snapshot))
            args += ["--capture", str(path)]
        result = self.cli(
            round_evidence.main,
            [
                "collect",
                "--root",
                str(self.root),
                "--guide",
                str(self.guide),
                "--wave",
                "1",
                "--admitted-head",
                head,
                *args,
            ],
            1,
        )
        self.assertEqual(
            result["error"].strip(),
            "round evidence blocked: native writer needs its own byte-verbatim producing commit; "
            + next_step(round_evidence.ROUTE_COLLECT),
        )

    def test_missing_lineage_resumed_turn_and_descendants_refuse(self) -> None:
        self.setup_guide(["standard"])
        self.prepare()
        call = self.calls[0]
        child = self.fake_spawn(call)
        self.bind(call, child)
        original = codex_native.rows(child)
        for case in ("parent", "head", "resumed", "descendant", "no-pair"):
            with self.subTest(case=case):
                records = copy.deepcopy(original)
                if case == "parent":
                    records[0]["payload"]["parent_thread_id"] = "unrelated"
                elif case == "head":
                    records[0]["payload"]["git"]["commit_hash"] = "0" * 40
                elif case == "resumed":
                    records.insert(
                        3,
                        {
                            "type": "turn_context",
                            "payload": {**records[2]["payload"], "turn_id": "second"},
                        },
                    )
                elif case == "descendant":
                    records.insert(
                        3,
                        {
                            "type": "response_item",
                            "payload": {
                                "type": "function_call",
                                "namespace": "collaboration",
                                "name": "spawn_agent",
                            },
                        },
                    )
                else:
                    del records[2]["payload"]["model"]
                write_rows(child, records)
                self.capture(call, 1)
        # An opening auto-compact-0 context does not count as a resumed writer (v167 CR-03).
        with_compaction = copy.deepcopy(original)
        with_compaction.insert(
            1,
            {
                "type": "turn_context",
                "payload": {**original[2]["payload"], "turn_id": "auto-compact-0"},
            },
        )
        write_rows(child, with_compaction)
        self.capture(call, 0)
        self.assertEqual(len(inner_redispatch._rows(self.ledger.read_text())), 1)

    def test_an_equal_native_pair_for_two_tiers_agrees_only_through_its_binding(
        self,
    ) -> None:
        # Bind a genuinely collapsed pair on a separate calibrated toolkit.
        import shutil
        from tools import launch_preconditions

        toolkit = self.fixture_toolkit = self.directory / "collapsed"
        source = Path(wave_driver.__file__).resolve().parents[1]
        for part in ("tools", "references"):
            shutil.copytree(source / part, toolkit / part, symlinks=True)
        contract = toolkit / "references/runtime-execution.md"
        contract.write_text(
            contract.read_text().replace(
                "| Terra at `low` (`gpt-6.1-terra`, 6.1) |", "| Sol at `low` |"
            )
        )
        self.enterContext(
            patch.object(launch_preconditions, "RUNTIME_EXECUTION_CONTRACT", contract)
        )
        self.setup_guide(["economy", "standard"])
        self.prepare(extra=("--toolkit", str(toolkit)))
        self.assertEqual(
            [
                (c["arguments"]["model"], c["arguments"]["reasoning_effort"])
                for c in self.calls
            ],
            [("gpt-6.2-sol", "low"), ("gpt-6.2-sol", "low")],
        )
        for call in self.calls:
            self.bind(call, self.fake_spawn(call))
        records = [Path(call["record"]) for call in self.calls]

        def check() -> tuple[int, str, str]:
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = tier_honouring.main(
                    [
                        "report",
                        "--guide",
                        str(self.guide),
                        "--resolution",
                        str(self.declaration),
                        *(
                            argument
                            for record in records
                            for argument in ("--record", str(record))
                        ),
                        "--wave",
                        "1",
                        "--json",
                    ]
                )
            return code, out.getvalue(), err.getvalue()

        code, out, err = check()
        self.assertEqual(
            (
                code,
                err,
                [
                    (row["agent"], row["assigned_tier"], row["verdict"])
                    for row in json.loads(out)["rows"]
                ],
            ),
            (
                tier_honouring.EXIT_OK,
                "",
                [("Agent 1", "economy", "agree"), ("Agent 2", "standard", "agree")],
            ),
        )

        original = self.declaration.read_bytes()
        stamp = self.declaration.stat()

        def restore() -> None:
            self.declaration.write_bytes(original)
            os.utime(self.declaration, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))

        def forge(tier: str) -> None:
            payload = json.loads(original)
            payload["agents"][0]["assigned_tier"] = tier
            self.declaration.write_text(json.dumps(payload))

        with self.subTest("the declaration's tier is forged after the launch"):
            forge("standard")
            code, out, err = check()
            self.assertEqual(
                (code, out, err),
                (
                    tier_honouring.EXIT_REFUSED,
                    "",
                    f"tier honouring: cannot read launch record {records[0].name}: "
                    "CODEX_NATIVE_EVIDENCE: declaration was not written before "
                    "native launch; retry with explicit --record <path> arguments to "
                    "select readable records\n",
                ),
            )
            restore()

        with self.subTest("the declaration's tier is forged at its original instant"):
            # Preserving mtime cannot substitute for the retained first admission's
            # declaration digest.
            forge("standard")
            os.utime(self.declaration, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))
            code, out, err = check()
            self.assertEqual((tier_honouring.EXIT_REFUSED, ""), (code, out))
            self.assertEqual(
                f"tier honouring: cannot read launch record {records[0].name}: "
                "CODEX_NATIVE_EVIDENCE: no unique matching first start-native "
                "admission; retry with explicit --record <path> arguments to select "
                "readable records\n",
                err,
            )
            restore()

    def test_capabilities_validates_efforts_and_newest_line_against_parent_spawn_agent(
        self,
    ) -> None:
        from tools import codex_native, launch_preconditions, workflow_codex

        parent_rollout = self.native_dir / "parent-with-schema.jsonl"
        schema_row = {
            "type": "response_item",
            "payload": {
                "type": "additional_tools",
                "role": "developer",
                "tools": [
                    {
                        "type": "namespace",
                        "name": "collaboration",
                        "tools": [
                            {
                                "type": "function",
                                "name": "spawn_agent",
                                "description": (
                                    "Available model overrides:\n"
                                    "- `gpt-6.2-sol`: Fast model. Reasoning efforts: low (default), medium, high, xhigh, max, ultra. Service tiers: priority.\n"
                                    "- `gpt-6.3-astra`: Complex model. Reasoning efforts: low (default), medium, high, xhigh, max, ultra. Service tiers: priority.\n"
                                    "- `gpt-6.1-sol`: Previous model. Reasoning efforts: low (default), medium, high, xhigh, max, ultra. Service tiers: priority.\n"
                                    "- `gpt-6-luna`: Fast affordable model. Reasoning efforts: low, medium (default), high, xhigh, max. Service tiers: priority.\n"
                                ),
                            }
                        ],
                    }
                ],
            },
        }
        parent_rollout.write_text(
            json.dumps(
                {
                    "type": "session_meta",
                    "payload": {"id": "parent-schema-session", "cwd": str(self.root)},
                }
            )
            + "\n"
            + json.dumps(schema_row)
            + "\n",
            encoding="utf-8",
        )
        exposed = codex_native.exposed_spawn_agent_models(
            codex_native.rows(parent_rollout)
        )
        self.assertEqual(
            {
                "gpt-6.2-sol": ["low", "medium", "high", "xhigh", "max", "ultra"],
                "gpt-6.3-astra": ["low", "medium", "high", "xhigh", "max", "ultra"],
                "gpt-6.1-sol": ["low", "medium", "high", "xhigh", "max", "ultra"],
                "gpt-6-luna": ["low", "medium", "high", "xhigh", "max"],
            },
            exposed,
        )

        caps_path = self.native_dir / "caps-check.json"
        base_caps = {
            "schema": codex_native.SCHEMA,
            "tool": codex_native.TOOL,
            "selectors": ["model", "reasoning_effort"],
            "fork_turns": "none",
            "evidence": "parent-call-and-child-rollout",
            "parent_record": str(parent_rollout.resolve()),
            "child_records": str(self.native_dir.resolve()),
        }

        # Invalid effort ('ultra' on gpt-6-luna) is refused before prepare reserves.
        caps_path.write_text(
            json.dumps(
                {
                    **base_caps,
                    "models": {
                        "gpt-6-luna": ["low", "medium", "high", "xhigh", "max", "ultra"]
                    },
                }
            ),
            encoding="utf-8",
        )
        with self.assertRaisesRegex(
            ValueError,
            "CODEX_NATIVE_EVIDENCE: native capabilities declare reasoning efforts.*gpt-6-luna.*exposes \\['low', 'medium', 'high', 'xhigh', 'max'\\]",
        ):
            codex_native.capabilities(caps_path, self.root)

        # Omitting a newer release on a declared line is refused.
        caps_path.write_text(
            json.dumps(
                {
                    **base_caps,
                    "models": {
                        "gpt-6.1-sol": [
                            "low",
                            "medium",
                            "high",
                            "xhigh",
                            "max",
                            "ultra",
                        ]
                    },
                }
            ),
            encoding="utf-8",
        )
        with self.assertRaisesRegex(
            ValueError,
            "CODEX_NATIVE_EVIDENCE: native capabilities omit newer 'sol' release 'gpt-6.2-sol'",
        ):
            codex_native.capabilities(caps_path, self.root)

        # Exact exposed capabilities pass and resolve Luna to max + newest Sol/Astra.
        caps_path.write_text(
            json.dumps({**base_caps, "models": exposed}),
            encoding="utf-8",
        )
        admitted = codex_native.capabilities(caps_path, self.root)
        self.assertEqual(
            ("gpt-6.2-sol", "low"),
            launch_preconditions.resolve_codex_pair(
                "standard", "default", admitted, transport="native"
            ),
        )
        self.assertEqual(
            ("gpt-6.3-astra", "high"),
            launch_preconditions.resolve_codex_pair(
                "high", "default", admitted, transport="native"
            ),
        )
        self.assertEqual(
            ("gpt-6.3-astra", "xhigh"),
            launch_preconditions.resolve_codex_pair(
                "high", "promoted", admitted, transport="native"
            ),
        )
        # Newer GPT-6+ Luna releases also default to fast service tier.
        self.assertEqual("fast", workflow_codex.resolve_service_tier("gpt-6-luna"))
        self.assertEqual("fast", workflow_codex.resolve_service_tier("gpt-6.1-luna"))
        self.assertIsNone(workflow_codex.resolve_service_tier("gpt-5.6-luna"))
        self.assertIsNone(workflow_codex.resolve_service_tier("gpt-6.2-sol"))


if __name__ == "__main__":
    unittest.main()
