"""Falsifying tests for the protected runtime producer and admission gate.

The native fixtures below are reductions of two records measured on 2026-08-31:
a Claude Code sub-agent transcript
(``~/.claude/projects/<slug>/<sessionId>/subagents/workflows/<runId>/agent-<id>.jsonl``)
and a Codex rollout
(``$CODEX_HOME/sessions/<YYYY>/<MM>/<DD>/rollout-*-<threadId>.jsonl``).  They keep
the exact key paths those files carry -- ``message.model`` and top-level
``effort`` on an ``assistant`` record, ``agentId`` beside a different
``sessionId``, a transcript whose only record types are ``user``/``assistant``,
``payload.collaboration_mode.settings.model``, ``payload.effort``, and a terminal
``event_msg`` whose ``payload.type`` is ``task_complete`` -- and only their
identifiers and payload volume are synthetic.  The ``legacy_*`` fixtures keep the
older shapes an earlier harness emitted, so widening never drops one.

``CapturedNativeRecordTests`` closes the gap those literals cannot: it reads two
records this host actually emitted, committed under
``tests/fixtures/protected-runtime-record/`` and redacted to the structural keys
alone.
"""

from __future__ import annotations

import ast
import io
import json
import re
import subprocess
import tempfile
import unittest
from collections.abc import Mapping
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from typing import Any
from unittest.mock import patch

import tools.launch_preconditions as launch_preconditions
from tests.test_launch_preconditions import (
    _claude_combination,
    _live_contract,
    model_catalogue_fixture,
)
from tests.test_worker_terminal_record import PrunedWriterHistory, WriterHistory
from tests.claude_model_fixture import evidence as model_evidence, write_cache
from tools import context_packet
from tools.protected_runtime_record import (
    ADAPTERS,
    BOUND_SCHEMA,
    ClaudeNativeRecordAdapter,
    CodexNativeRecordAdapter,
    JudgmentRefusal,
    ProtectedAdmissionError,
    _admit_judgment_pair,
    _cli,
    _NativeRecordAdapter,
    _require_judgment_floor,
    canonical_json,
    emit_record,
    native_runtimes,
    preflight_and_launch,
    preflight_launch,
    produce_record,
    read_launch_coordinates,
    validate_record,
    validate_record_bytes,
)
from tools.worker_terminal_record import CommittedReport, committed_report_errors


def dispatch_binding_status(record: object) -> str:
    """Classify legacy ciphertext separately from a plaintext dispatch binding."""

    if isinstance(record, Mapping) and record.get("schema") == BOUND_SCHEMA:
        return "plaintext-bound"
    return "legacy-native-opaque"


ROOT = Path(__file__).resolve().parents[1]


class _Utf8OnlyPath(Path):
    """The contract path under a non-UTF-8 locale: a read must name its encoding."""

    def read_text(self, encoding: str | None = None, errors: str | None = None) -> str:
        if encoding != "utf-8":
            raise AssertionError("the runtime contract was read without encoding=utf-8")
        return super().read_text(encoding=encoding, errors=errors)


class ProtectedRuntimeRecordTests(unittest.TestCase):
    HEAD = "a" * 40
    START = "2026-08-30T10:00:00Z"
    WRITER_JOIN = "2026-08-30T09:59:58Z"
    # Seventeen hex characters beside a UUID: the real transcript's two
    # identities have different shapes, and only the first is per-launch.
    CLAUDE_AGENT_ID = "b7e41f0c2d9a3e558"
    CLAUDE_SESSION_ID = "11111111-2222-4333-8444-555555555555"
    CODEX_SESSION_ID = "01a05555-6666-7777-8888-999999999999"
    CODEX_TURN_ID = "01a05555-aaaa-bbbb-cccc-dddddddddddd"

    # ------------------------------------------------------------------
    # fixtures
    # ------------------------------------------------------------------

    def test_round_one_isolated_writer_cherry_pick_and_report_reach_admission(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            history = WriterHistory(Path(directory))
            native_records = self.legacy_claude_records()
            native_records.append(
                {
                    "agentId": "writer-report",
                    "timestamp": self.WRITER_JOIN,
                    "type": "result",
                }
            )
            native = self.write(Path(directory), "writers", native_records)
            state = self.state("run-1")
            state["expected_base"] = history.report_head
            state["canonical_cwd"] = str(history.root)
            receipts = [history.receipt(), history.receipt(report=True)]
            state["writers"] = [
                {
                    "owner": receipt["owner"],
                    "final_head": receipt["final_head"],
                    "workspace_closeout": "clean",
                    "terminal_receipt": receipt,
                }
                for receipt in receipts
            ]
            result = json.loads(produce_record("claude", native, state))
            self.assertEqual(
                result["admitted_writer_rows"][0]["final_head"], history.worker_head
            )
            self.assertEqual(
                validate_record(
                    result, admitted_head=history.report_head, root=history.root
                ),
                [],
            )
            self.assertNotEqual(history.worker_head, history.integrated_head)
            self.assertEqual(
                history.git("rev-parse", f"{history.worker_head}^"), history.base
            )

    def test_writer_cannot_name_a_commit_other_than_its_terminal_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            history = WriterHistory(Path(directory))
            native = self.native_file("claude", Path(directory))
            state = self.state("run-1")
            state["expected_base"] = history.report_head
            state["canonical_cwd"] = str(history.root)
            state["writers"][0].update(
                final_head=history.report_head, terminal_receipt=history.receipt()
            )
            with self.assertRaisesRegex(
                ProtectedAdmissionError, "writer-a.*differs from its terminal receipt"
            ):
                produce_record("claude", native, state)

    def claude_native_records(
        self,
        *,
        model: str = "accepted-model",
        effort: str = "high",
        returned: bool = True,
    ) -> list[dict[str, Any]]:
        """A sub-agent transcript: no ``result`` record, terminal form is its tail."""

        def envelope(record_type: str, timestamp: str) -> dict[str, Any]:
            return {
                "parentUuid": None,
                "isSidechain": True,
                "agentId": self.CLAUDE_AGENT_ID,
                "sessionId": self.CLAUDE_SESSION_ID,
                "type": record_type,
                "timestamp": timestamp,
                "userType": "external",
                "cwd": "/repo",
                "version": "2.1.247",
                "gitBranch": "main",
            }

        def assistant(
            content: list[dict[str, Any]], stop_reason: str | None
        ) -> dict[str, Any]:
            return {
                **envelope("assistant", self.START),
                "effort": effort,
                "requestId": "req_fixture",
                "message": {
                    "id": "msg_fixture",
                    "role": "assistant",
                    "type": "message",
                    "model": model,
                    "content": content,
                    "stop_reason": stop_reason,
                    "stop_sequence": None,
                    "usage": {"input_tokens": 1, "output_tokens": 1},
                },
            }

        records: list[dict[str, Any]] = [
            {
                **envelope("user", self.WRITER_JOIN),
                "message": {
                    "role": "user",
                    "content": [{"type": "text", "text": "worker brief"}],
                },
            },
            {
                **envelope("attachment", self.WRITER_JOIN),
                "attachment": {"type": "system_reminder", "content": "context"},
            },
            assistant([{"type": "thinking", "thinking": "plan"}], None),
            assistant(
                [{"type": "tool_use", "id": "toolu_1", "name": "Bash", "input": {}}],
                "tool_use",
            ),
            {
                **envelope("user", self.START),
                "message": {
                    "role": "user",
                    "content": [
                        {"type": "tool_result", "tool_use_id": "toolu_1", "content": ""}
                    ],
                },
            },
        ]
        if returned:
            records.append(assistant([{"type": "text", "text": "final answer"}], None))
        return records

    def codex_native_records(
        self,
        *,
        model: str = "accepted-model",
        effort: str = "high",
        model_at: str = "both",
        effort_at: str = "both",
        terminal: str | None = "task_complete",
    ) -> list[dict[str, Any]]:
        """A rollout: every coordinate lives under ``payload``."""

        settings: dict[str, Any] = {"developer_instructions": "# Collaboration Mode"}
        turn_payload: dict[str, Any] = {
            "turn_id": self.CODEX_TURN_ID,
            "cwd": "/repo",
            "approval_policy": "never",
            "personality": "pragmatic",
            "summary": "auto",
        }
        if model_at in {"both", "settings"}:
            settings["model"] = model
        if model_at in {"both", "payload"}:
            turn_payload["model"] = model
        if effort_at in {"both", "settings"}:
            settings["reasoning_effort"] = effort
        if effort_at in {"both", "payload"}:
            turn_payload["effort"] = effort
        turn_payload["collaboration_mode"] = {"mode": "default", "settings": settings}

        records: list[dict[str, Any]] = [
            {
                "timestamp": self.WRITER_JOIN,
                "ordinal": 0,
                "type": "session_meta",
                "payload": {
                    "session_id": self.CODEX_SESSION_ID,
                    "id": self.CODEX_SESSION_ID,
                    "timestamp": self.WRITER_JOIN,
                    "cwd": "/repo",
                    "originator": "Codex Desktop",
                    "model_provider": "openai",
                },
            },
            {
                "timestamp": self.WRITER_JOIN,
                "ordinal": 1,
                "type": "event_msg",
                "payload": {"type": "task_started", "turn_id": self.CODEX_TURN_ID},
            },
            {
                "timestamp": self.START,
                "ordinal": 2,
                "type": "turn_context",
                "payload": turn_payload,
            },
            {
                "timestamp": self.START,
                "ordinal": 3,
                "type": "response_item",
                "payload": {"type": "reasoning", "id": "rs_fixture"},
            },
        ]
        if terminal is not None:
            records.append(
                {
                    "timestamp": self.START,
                    "ordinal": 4,
                    "type": "event_msg",
                    "payload": {
                        "type": terminal,
                        "turn_id": self.CODEX_TURN_ID,
                        "duration_ms": 1,
                    },
                }
            )
        return records

    def legacy_claude_records(
        self, *, model: str = "accepted-model"
    ) -> list[dict[str, Any]]:
        return [
            {
                "runId": "run-1",
                "timestamp": self.START,
                "message": {"model": model, "effort": "high"},
            },
            {
                "agentId": "writer-a",
                "timestamp": self.WRITER_JOIN,
                "type": "result",
            },
        ]

    def legacy_codex_records(
        self, *, model: str = "accepted-model"
    ) -> list[dict[str, Any]]:
        return [
            {"session_meta": {"id": "run-1"}, "timestamp": self.START},
            {
                "turn_context": {"model": model, "effort": "high"},
                "timestamp": self.START,
            },
            {
                "owner": "writer-a",
                "joined_at": self.WRITER_JOIN,
                "type": "task_complete",
            },
        ]

    def write(self, directory: Path, name: str, records: list[dict[str, Any]]) -> Path:
        path = directory / f"{name}.jsonl"
        path.write_text(
            "".join(json.dumps(record) + "\n" for record in records), encoding="utf-8"
        )
        return path

    def codex_child_records(
        self,
        child_id: str,
        *,
        model: str,
        effort: str,
        terminal: str | None = "task_complete",
    ) -> list[dict[str, Any]]:
        records = self.codex_native_records(
            model=model, effort=effort, terminal=terminal
        )
        metadata = records[0]["payload"]
        metadata["id"] = child_id
        metadata["session_id"] = self.CODEX_SESSION_ID
        metadata["source"] = {
            "subagent": {"thread_spawn": {"parent_thread_id": self.CODEX_SESSION_ID}}
        }
        return records

    def codex_spawn_event(self, *children: str) -> dict[str, Any]:
        return {
            "timestamp": self.START,
            "type": "event_msg",
            "payload": {
                "type": "item_completed",
                "item": {
                    "type": "CollabAgentToolCall",
                    "tool": "spawn_agent",
                    "receiver_thread_ids": list(children),
                },
            },
        }

    def codex_child_manifest(
        self, root_path: Path, children: list[tuple[str, Path]]
    ) -> list[dict[str, Any]]:
        return [
            {"threadId": self.CODEX_SESSION_ID},
            {
                "threadId": self.CODEX_SESSION_ID,
                "path": str(root_path),
                "status": "completed",
                "children": [
                    {
                        "threadId": child_id,
                        "parentThreadId": self.CODEX_SESSION_ID,
                        "sourceKind": "subAgent",
                        "path": str(path),
                    }
                    for child_id, path in children
                ],
            },
        ]

    # Every accepted shape: runtime, fixture builder, writer owner, run id.
    def shapes(self) -> tuple[tuple[str, str, str, str], ...]:
        return (
            (
                "claude",
                "claude_native_records",
                self.CLAUDE_AGENT_ID,
                self.CLAUDE_AGENT_ID,
            ),
            (
                "codex",
                "codex_native_records",
                self.CODEX_SESSION_ID,
                self.CODEX_SESSION_ID,
            ),
            ("claude", "legacy_claude_records", "writer-a", "run-1"),
            ("codex", "legacy_codex_records", "writer-a", "run-1"),
        )

    def inventory(self, *, missing: str | None = None) -> dict[str, object]:
        proves = {
            "accepted_model",
            "accepted_effort",
            "no_history_run_id",
            "admitted_writer_owners",
            "writer_terminal_evidence",
        }
        if missing is not None:
            proves.remove(missing)
        return {
            "launch_calls": [
                {
                    "id": "fresh-verifier",
                    "selected": True,
                    "command": ["verifier", "--model", "explicit", "--effort", "high"],
                    "runtime": "claude-code",
                    "model_evidence": model_evidence(),
                    "selectors": {"model": "claude-opus-5-6", "effort": "high"},
                    "proves": sorted(proves),
                }
            ]
        }

    def state(self, run_id: str, owner: str = "writer-a") -> dict[str, Any]:
        return {
            "admission_started_at": self.START,
            "expected_base": self.HEAD,
            "execution_owner": "execution:worker",
            "verdict_owner": "verdict:verifier",
            "verifier_resolved_model": "accepted-model",
            "verifier_resolved_effort": "high",
            "no_history_run_id": run_id,
            "writers": [
                {
                    "owner": owner,
                    "final_head": self.HEAD,
                    "workspace_closeout": "clean",
                }
            ],
        }

    def native_file(
        self, runtime: str, directory: Path, *, model: str = "accepted-model"
    ) -> Path:
        builder = f"legacy_{runtime}_records"
        return self.write(
            directory, f"{runtime}-legacy", getattr(self, builder)(model=model)
        )

    def envelope(self, run_id: str) -> dict[str, str]:
        return {
            "resolved_model": "accepted-model",
            "resolved_effort": "high",
            "expected_base": self.HEAD,
            "no_history_run_id": run_id,
            "execution_owner": "execution:worker",
            "verdict_owner": "verdict:verifier",
        }

    def run_cli(self, argv: list[str]) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            status = _cli(argv)
        return status, out.getvalue(), err.getvalue()

    # ------------------------------------------------------------------
    # preflight
    # ------------------------------------------------------------------

    def test_capable_fake_launch_is_admitted_once_before_launch(self) -> None:
        launches: list[object] = []
        result = preflight_and_launch(
            self.inventory(), lambda route: launches.append(route) or "launched"
        )
        self.assertEqual(result["status"], "ready")
        self.assertEqual(len(launches), 1)

    def test_missing_coordinate_blocks_without_launch(self) -> None:
        launches: list[object] = []
        result = preflight_and_launch(
            self.inventory(missing="accepted_effort"),
            lambda route: launches.append(route),
        )
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(launches, [])
        handoff = result["handoff"]
        self.assertEqual(handoff["schema"], "pre-admission-blocked-v1")
        self.assertEqual(handoff["missing_admission_coordinate"], "accepted_effort")
        self.assertEqual(
            handoff["receipt_producing_launch_call"],
            "verifier --model explicit --effort high",
        )

    def test_defaults_and_unselected_calls_do_not_prove_capability(self) -> None:
        inventory = self.inventory()
        call = inventory["launch_calls"][0]  # type: ignore[index]
        assert isinstance(call, dict)
        call["selected"] = False
        call["default_model"] = "accepted-model"
        result = preflight_launch(inventory)
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["handoff"]["launch_performed"], False)

    def blocked(
        self,
        inventory: dict[str, object],
        launches: list[object],
        coordinate: str,
        reason: str,
    ) -> None:
        """A refusal is the canonical blocked handoff with its reason, never a launch."""

        before = len(launches)
        result = preflight_and_launch(inventory, launches.append)
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["handoff"]["schema"], "pre-admission-blocked-v1")
        self.assertEqual(result["handoff"]["missing_admission_coordinate"], coordinate)
        self.assertEqual(result["handoff"]["launch_performed"], False)
        self.assertEqual(result["reason"], reason)
        self.assertEqual(len(launches), before)

    def below_floor(self, floor: str, pair: str, allowed: str) -> str:
        return (
            "protected judgment launch pair is unavailable or below the required "
            f"floor {floor}: {pair} is not one of {allowed}"
        )

    def claude_allowed(self, floor: str) -> str:
        """The pairs the live advisory table lists at or above *floor*, read by hand."""

        contract = _live_contract()
        standard_promoted = _claude_combination(contract, "standard", 1)
        high = [
            "/".join(_claude_combination(contract, "high", profile))
            for profile in (0, 1)
        ]
        if floor == "high/promoted":
            return high[-1]
        if floor == "standard/promoted":
            high.insert(0, "/".join(str(part) for part in standard_promoted))
        return ", ".join(dict.fromkeys(high))

    def claude_minimums(self, floor: str) -> str:
        """A Claude refusal's listing: each listed pair read as a family minimum."""

        return (
            f"the family minimums {self.claude_allowed(floor)}, or a newer release "
            "of the same family at that effort"
        )

    def claude_below_floor(self, floor: str, pair: str) -> str:
        return self.below_floor(floor, pair, self.claude_minimums(floor))

    def judged_context(self, **envelope: str) -> dict[str, object]:
        return {
            "execution_runtime": "claude-code",
            "protected_dispatch": {"envelope": envelope},
        }

    def test_native_codex_judgment_uses_live_capabilities_and_refuses_weaker_pairs(
        self,
    ):
        from tools import codex_native

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            parent = root / "parent.jsonl"
            parent.write_text(
                json.dumps(
                    {"type": "session_meta", "payload": {"id": "cheap-coordinator"}}
                )
                + "\n"
            )
            children = root / "children"
            children.mkdir()
            catalogue = root / "capabilities.json"
            capabilities = {
                "schema": codex_native.SCHEMA,
                "tool": codex_native.TOOL,
                "selectors": ["model", "reasoning_effort"],
                "fork_turns": "none",
                "evidence": "parent-call-and-child-rollout",
                "parent_record": str(parent),
                "child_records": str(children),
                "models": {
                    "gpt-6.3-astra": ["low", "high", "xhigh"],
                    "gpt-6.2-sol": ["low", "medium"],
                },
            }
            catalogue.write_text(json.dumps(capabilities))
            inventory = self.inventory()
            call = inventory["launch_calls"][0]  # type: ignore[index]
            call.update(runtime="codex", catalogue=str(catalogue))
            launches: list[object] = []
            sol = "gpt-6.3-astra/high"
            allowed = "gpt-6.3-astra/high, gpt-6.3-astra/xhigh"
            for model, effort, coordinate in (
                ("gpt-6.3-astra", "high", None),
                ("gpt-6.3-astra", "xhigh", None),
                ("gpt-6-luna", "max", "accepted_model"),
                ("gpt-6.3-astra", "low", "accepted_effort"),
            ):
                with self.subTest(model=model, effort=effort):
                    call["selectors"] = {"model": model, "effort": effort}
                    if coordinate is None:
                        before = len(launches)
                        result = preflight_and_launch(inventory, launches.append)
                        self.assertEqual("ready", result["status"])
                        self.assertEqual(before + 1, len(launches))
                    else:
                        self.blocked(
                            inventory,
                            launches,
                            coordinate,
                            self.below_floor(
                                "high/default", f"{model}/{effort}", allowed
                            ),
                        )
            call["selectors"] = {"model": "gpt-6.3-astra", "effort": "xhigh"}
            capabilities["models"]["gpt-6.3-astra"].remove("xhigh")
            catalogue.write_text(json.dumps(capabilities))
            self.blocked(
                inventory,
                launches,
                "accepted_effort",
                self.below_floor("high/default", "gpt-6.3-astra/xhigh", sol),
            )
            del call["catalogue"]
            self.blocked(
                inventory,
                launches,
                "accepted_model",
                "protected judgment launch requires a live catalogue: name "
                "`catalogue` on the selected call or its execution_context",
            )
            call["catalogue"] = str(catalogue)
            for invalid in ("not JSON", "[]", '{"status":"ready","catalogue":null}'):
                catalogue.write_text(invalid)
                self.blocked(
                    inventory,
                    launches,
                    "accepted_model",
                    "protected judgment launch catalogue is unreadable",
                )
            self.assertEqual(2, len(launches))

    def cli_catalogue(self, directory: Path, version: str) -> Path:
        """`codex-preflight` output: the CLI transport's live catalogue."""

        path = directory / "codex-preflight.json"
        path.write_text(
            json.dumps(
                {
                    "status": "ready",
                    "version": version,
                    "catalogue": model_catalogue_fixture(),
                }
            )
        )
        return path

    def test_a_cli_catalogue_admits_sol_and_refuses_luna(self) -> None:
        # LCR-07: the `status: ready` CLI-catalogue branch had no positive test, and
        # a fail-open `allowed.append(pair)` there survived every suite.
        with tempfile.TemporaryDirectory() as directory:
            inventory = self.inventory()
            call = inventory["launch_calls"][0]  # type: ignore[index]
            call.update(
                runtime="codex",
                catalogue=str(self.cli_catalogue(Path(directory), "codex-cli 0.157.1")),
            )
            launches: list[object] = []
            call["selectors"] = {"model": "gpt-6.3-astra", "effort": "high"}
            self.assertEqual(
                "ready", preflight_and_launch(inventory, launches.append)["status"]
            )
            self.assertEqual(1, len(launches))
            call["selectors"] = {"model": "gpt-6-luna", "effort": "max"}
            self.blocked(
                inventory,
                launches,
                "accepted_model",
                self.below_floor(
                    "high/default",
                    "gpt-6-luna/max",
                    "gpt-6.3-astra/high, gpt-6.3-astra/xhigh",
                ),
            )

    def test_each_default_orchestrator_admits_floor_judgment_owners_only(self) -> None:
        # OP-06: an orchestrator's own pair is never the judgment pair. Its
        # judgment owners are admitted at the floor and refused one step below.
        contract = launch_preconditions.RUNTIME_EXECUTION_CONTRACT.read_text(
            encoding="utf-8"
        )
        routes = {
            "claude-code" if name == "Claude Code" else "codex": (model, effort)
            for name, model, effort in re.findall(
                r"^\| (Claude Code|Codex) \| `([^`]+)` at `([^`]+)` \|$",
                contract,
                re.MULTILINE,
            )
        }
        self.assertEqual({"claude-code", "codex"}, set(routes))
        floor_pair = {
            "claude-code": ("claude-opus-5-6", "high"),
            "codex": ("gpt-6.3-astra", "high"),
        }
        below_floor = {
            "claude-code": [
                ("claude-opus-5-6", "medium"),
                ("claude-sonnet-5-6", "high"),
            ],
            "codex": [routes["codex"], ("gpt-6.3-astra", "low")],
        }
        with tempfile.TemporaryDirectory() as directory:
            catalogue = str(self.cli_catalogue(Path(directory), "codex-cli 0.157.1"))
            for runtime, pairs in below_floor.items():
                context = {
                    **self.judged_context(
                        required_reasoning_tier="high", start_profile="default"
                    ),
                    "execution_runtime": runtime,
                    "catalogue": catalogue,
                }

                def call(pair: tuple[str, str], runtime: str = runtime) -> dict:
                    return {
                        "runtime": runtime,
                        "model_evidence": model_evidence(),
                        "selectors": {"model": pair[0], "effort": pair[1]},
                    }

                with self.subTest(runtime=runtime, owner="floor"):
                    self.assertIsNone(
                        _admit_judgment_pair(call(floor_pair[runtime]), context)
                    )
                for pair in pairs:
                    with (
                        self.subTest(runtime=runtime, owner=pair),
                        self.assertRaises(JudgmentRefusal),
                    ):
                        _admit_judgment_pair(call(pair), context)

    def test_a_cli_catalogue_the_launch_cannot_reach_blocks_on_the_codex_preflight(
        self,
    ) -> None:
        # LCR-07: `codex_preflight` is the one check that sees an old CLI; without it
        # the ladder alone admits the pair the table names.
        minimum = ".".join(map(str, launch_preconditions.MINIMUM_CODEX_VERSION))
        with tempfile.TemporaryDirectory() as directory:
            inventory = self.inventory()
            call = inventory["launch_calls"][0]  # type: ignore[index]
            call.update(
                runtime="codex",
                catalogue=str(self.cli_catalogue(Path(directory), "codex-cli 0.1.0")),
                selectors={"model": "gpt-6.3-astra", "effort": "xhigh"},
            )
            self.blocked(
                inventory,
                [],
                "accepted_model",
                "DELEGATED_MODEL_UNREACHABLE: model 'gpt-6.3-astra' on codex-cli 0.1.0: "
                f"requires codex-cli {minimum} or newer",
            )

    def test_a_call_and_a_context_naming_different_runtimes_block(self) -> None:
        # LCR-07: the mismatch branch survived deleting it.
        inventory = self.inventory()
        inventory["execution_context"] = {"execution_runtime": "codex"}
        self.blocked(
            inventory,
            [],
            "accepted_model",
            "protected judgment launch runtime differs from context",
        )

    def test_an_envelope_naming_another_pair_blocks_and_its_own_pair_is_admitted(
        self,
    ) -> None:
        # LCR-07: the envelope-pair branch survived deleting it.
        inventory = self.inventory()
        launches: list[object] = []
        inventory["execution_context"] = self.judged_context(
            model="claude-opus-5-6", effort="max"
        )
        self.blocked(
            inventory,
            launches,
            "accepted_model",
            "protected judgment launch differs from envelope pair",
        )
        inventory["execution_context"] = self.judged_context(
            model="claude-opus-5-6", effort="high"
        )
        with patch("tools.launch_preconditions.assert_verifier_readiness"):
            self.assertEqual(
                "ready", preflight_and_launch(inventory, launches.append)["status"]
            )

    def test_a_malformed_envelope_or_context_is_a_malformed_inventory(self) -> None:
        # LCR-07: both structural guards survived replacing their raise. Structure is
        # not a judgment refusal: it stays an admission error, so the CLI exits 1.
        for context, message in (
            (
                {
                    "execution_runtime": "claude-code",
                    "protected_dispatch": {"envelope": "not an object"},
                },
                "protected judgment launch envelope is malformed",
            ),
            ("not an object", "protected launch execution_context is malformed"),
        ):
            with self.subTest(message=message):
                inventory = self.inventory()
                inventory["execution_context"] = context
                launches: list[object] = []
                with self.assertRaises(ProtectedAdmissionError) as refusal:
                    preflight_and_launch(inventory, launches.append)
                self.assertEqual(type(refusal.exception), ProtectedAdmissionError)
                self.assertEqual(str(refusal.exception), message)
                self.assertEqual([], launches)

    def test_native_launch_requires_runtime_and_preserves_stronger_judged_floor(self):
        inventory = self.inventory()
        call = inventory["launch_calls"][0]  # type: ignore[index]
        del call["runtime"]
        launches: list[object] = []
        self.blocked(
            inventory,
            launches,
            "accepted_model",
            "JUDGMENT_ROUTE_UNRESOLVED: the selected call names no `runtime` and its "
            "execution_context names no `execution_runtime`",
        )
        inventory["execution_context"] = self.judged_context(
            required_reasoning_tier="high", start_profile="default"
        )
        call["selectors"]["effort"] = "max"
        self.blocked(
            inventory,
            launches,
            "accepted_effort",
            self.claude_below_floor("high/default", "claude-opus-5-6/max"),
        )
        self.assertEqual([], launches)
        call["selectors"]["effort"] = "high"
        with patch("tools.launch_preconditions.assert_verifier_readiness") as readiness:
            self.assertEqual(
                "ready", preflight_and_launch(inventory, launches.append)["status"]
            )
        readiness.assert_called_once_with(
            inventory["execution_context"], reserve_hunt=True
        )
        self.assertEqual(1, len(launches))

    def test_a_promoted_package_on_a_high_judged_card_admits_the_high_rung(
        self,
    ) -> None:
        # LCR-01: the documented envelope `high` + `promoted` asked for a rung the
        # Claude column lists once, refused every pair, and blocked every Claude
        # verification of such a package.
        promoted = _claude_combination(_live_contract(), "high", 1, 0)[0]
        inventory = self.inventory()
        call = inventory["launch_calls"][0]  # type: ignore[index]
        inventory["execution_context"] = self.judged_context(
            required_reasoning_tier="high", start_profile="promoted"
        )
        launches: list[object] = []
        with patch("tools.launch_preconditions.assert_verifier_readiness"):
            for model, effort in (
                ("claude-opus-5-6", "xhigh"),
                ("claude-opus-5-7", "xhigh"),
                (promoted, "xhigh"),
            ):
                with self.subTest(model=model, effort=effort):
                    call["selectors"] = {"model": model, "effort": effort}
                    call["model_evidence"] = model_evidence(extra={model: [effort]})
                    result = preflight_and_launch(inventory, launches.append)
                    self.assertEqual("ready", result["status"])
        self.assertEqual(3, len(launches))
        call["model_evidence"] = model_evidence()
        call["selectors"] = {"model": "claude-opus-5-6", "effort": "high"}
        self.blocked(
            inventory,
            launches,
            "accepted_effort",
            self.claude_below_floor("high/promoted", "claude-opus-5-6/high"),
        )

    def test_opus_admission_uses_high_for_launch_verify_at_standard_and_high(
        self,
    ) -> None:
        from tools import wave_driver

        promoted = _claude_combination(_live_contract(), "high", 1, 0)[0]
        for judged in ("standard", "high"):
            guide = f"""**Start profile:** default

### IMPL-2: Fixture

**Reasoning tier:** {judged}

## Execution plan

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: fixture** — IMPL-2 — files: `tools/wave_driver.py` — complexity: S — reasoning: {judged}
"""
            fields = wave_driver.judgment_tier_fields(guide, ["IMPL-2"])
            context = self.judged_context(
                task_class="independent verification",
                start_profile="default",
                **fields,
            )
            for effort in ("high", "xhigh", "max", "medium"):
                call = {
                    "runtime": "claude-code",
                    "model_evidence": model_evidence(),
                    "selectors": {"model": "claude-opus-5-6", "effort": effort},
                }
                with self.subTest(judged=judged, model="opus", effort=effort):
                    if effort in ("high", "xhigh"):
                        self.assertIsNone(_admit_judgment_pair(call, context))
                    else:
                        with self.assertRaises(JudgmentRefusal):
                            _admit_judgment_pair(call, context)
            if judged == "high":
                for effort in ("high", "xhigh"):
                    call = {
                        "runtime": "claude-code",
                        "model_evidence": model_evidence(),
                        "selectors": {"model": promoted, "effort": effort},
                    }
                    with self.subTest(judged=judged, model="promoted", effort=effort):
                        self.assertIsNone(_admit_judgment_pair(call, context))

    def test_every_tier_field_an_envelope_names_raises_the_floor(self) -> None:
        # LCR-09: `required_reasoning_tier` hid `reasoning_tier`, so a high judged
        # envelope that required only `standard` admitted a pair below its own rung.
        inventory = self.inventory()
        call = inventory["launch_calls"][0]  # type: ignore[index]
        inventory["execution_context"] = self.judged_context(
            reasoning_tier="high",
            required_reasoning_tier="standard",
            start_profile="default",
        )
        call["selectors"]["effort"] = "max"
        launches: list[object] = []
        self.blocked(
            inventory,
            launches,
            "accepted_effort",
            self.claude_below_floor("high/default", "claude-opus-5-6/max"),
        )
        call["selectors"] = {"model": "claude-opus-5-6", "effort": "high"}
        with patch("tools.launch_preconditions.assert_verifier_readiness"):
            self.assertEqual(
                "ready", preflight_and_launch(inventory, launches.append)["status"]
            )

    def test_a_null_parameter_beside_a_selector_is_read_as_the_selector(self) -> None:
        # LCR-16: the selector check and the floor read the call differently, so a
        # call naming the floor pair through `model_selector` was refused as below it.
        inventory = self.inventory()
        call = inventory["launch_calls"][0]  # type: ignore[index]
        del call["selectors"]
        call.update(
            parameters={"model": None, "effort": None},
            model_selector="claude-opus-5-6",
            effort_selector="high",
        )
        launches: list[object] = []
        self.assertEqual(
            "ready", preflight_and_launch(inventory, launches.append)["status"]
        )
        self.assertEqual(1, len(launches))

    def claude_admission(self, model: str, effort: str, **options: Any) -> str:
        """`produce_record` for a Claude verifier whose native record names *model*."""

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            verifier = self.write(
                root, "v", self.claude_native_records(model=model, effort=effort)
            )
            writer = self.write(
                root,
                "w",
                self.codex_native_records(model="writer-model", effort="low"),
            )
            state = self.state(self.CLAUDE_AGENT_ID, self.CODEX_SESSION_ID)
            state.update(verifier_resolved_model=model, verifier_resolved_effort=effort)
            return produce_record(
                "claude",
                verifier,
                state,
                writer_runtime="codex",
                writer_native_path=writer,
                **options,
            )

    def codex_admission(self, model: str, effort: str, **options: Any) -> str:
        """`produce_record` for a Codex verifier whose native record names *model*."""

        with tempfile.TemporaryDirectory() as directory:
            native = self.write(
                Path(directory),
                "codex",
                self.codex_native_records(model=model, effort=effort),
            )
            state = self.state(self.CODEX_SESSION_ID, self.CODEX_SESSION_ID)
            state.update(verifier_resolved_model=model, verifier_resolved_effort=effort)
            return produce_record("codex", native, state, **options)

    def codex_catalogues(self, directory: Path) -> dict[str, Path]:
        """The three shapes a launch records its live Codex catalogue in."""

        from tools import codex_native

        raw = directory / "model-list.json"
        raw.write_text(json.dumps(model_catalogue_fixture()))
        parent = directory / "parent.jsonl"
        parent.write_text(
            json.dumps({"type": "session_meta", "payload": {"id": "cheap-coordinator"}})
            + "\n"
        )
        children = directory / "children"
        children.mkdir()
        native = directory / "capabilities.json"
        native.write_text(
            json.dumps(
                {
                    "schema": codex_native.SCHEMA,
                    "tool": codex_native.TOOL,
                    "selectors": ["model", "reasoning_effort"],
                    "fork_turns": "none",
                    "evidence": "parent-call-and-child-rollout",
                    "parent_record": str(parent),
                    "child_records": str(children),
                    "models": {
                        "gpt-6.3-astra": ["low", "high", "xhigh"],
                        "gpt-6.2-sol": ["low", "medium"],
                    },
                }
            )
        )
        return {
            "raw model/list": raw,
            "ready wrapper": self.cli_catalogue(directory, "codex-cli 0.157.1"),
            "native capabilities": native,
        }

    def refusal_of(
        self, action: Any, kind: type[Exception] = ProtectedAdmissionError
    ) -> Exception | None:
        try:
            action()
        except kind as refusal:
            return refusal
        return None

    def test_a_new_claude_admission_below_the_judgment_floor_is_refused(self) -> None:
        # LCR-03: `produce_record` minted a canonical admission for a verifier whose
        # native record said `claude-sonnet-5/xhigh`; only the self-declared preflight
        # inventory knew the floor.
        promoted = _claude_combination(_live_contract(), "high", 1, 0)[0]
        for model, effort in (
            ("claude-opus-5-6", "high"),
            (promoted, "high"),
            (promoted, "xhigh"),
            ("accepted-model", "high"),
        ):
            with self.subTest(minted=f"{model}/{effort}"):
                receipt = json.loads(self.claude_admission(model, effort))[
                    "direct_launch_receipt"
                ]
                self.assertEqual(
                    (receipt["accepted_model"], receipt["accepted_effort"]),
                    (model, effort),
                )
        for model, effort in (
            ("claude-sonnet-5", "xhigh"),
            ("claude-sonnet-5-6", "xhigh"),
            ("claude-opus-5-6", "medium"),
            ("claude-opus-5-6", "max"),
            # ORCH-02 retired Fable 5.2 from the table: a new admission refuses it.
            ("claude-fable-5-2", "high"),
            ("claude-haiku-4-5-20251001", "low"),
        ):
            with self.subTest(refused=f"{model}/{effort}"):
                with self.assertRaises(ProtectedAdmissionError) as refusal:
                    self.claude_admission(model, effort)
                self.assertEqual(
                    str(refusal.exception),
                    f"native verifier pair {model}/{effort} is below the protected "
                    "judgment floor standard/promoted: expected one of "
                    + self.claude_minimums("standard/promoted"),
                )

    def test_a_bare_codex_reproduction_applies_no_new_policy(self) -> None:
        # `terminal_recovery` reproduces a retained
        # admission through a bare call: a pre-floor Luna record must still mint and
        # validate there, while the same native named as a new admission is refused.
        with tempfile.TemporaryDirectory() as directory:
            catalogue = Path(directory) / "models.json"
            catalogue.write_text(json.dumps(model_catalogue_fixture()))
            record = json.loads(self.codex_admission("gpt-6-luna", "max"))
            with self.assertRaises(ProtectedAdmissionError):
                self.codex_admission(
                    "gpt-6-luna",
                    "max",
                    judgment_context={"catalogue": str(catalogue)},
                )
        receipt = record["direct_launch_receipt"]
        self.assertEqual(
            (receipt["accepted_model"], receipt["accepted_effort"]),
            ("gpt-6-luna", "max"),
        )
        self.assertEqual(validate_record(record, admitted_head=self.HEAD), [])

    def test_a_new_codex_admission_below_the_judgment_floor_is_refused(self) -> None:
        # LCR-03: a Codex verifier admitted through the self-declared preflight kept
        # the gap the Claude check closed; a new admission is floored whichever shape
        # its launch recorded the live catalogue in.
        below = (
            "native verifier pair {pair} is below the protected judgment floor "
            "high/default: expected one of gpt-6.3-astra/high, gpt-6.3-astra/xhigh"
        )
        with tempfile.TemporaryDirectory() as directory:
            for shape, catalogue in self.codex_catalogues(Path(directory)).items():
                context = {"catalogue": str(catalogue), "execution_runtime": "codex"}
                with self.subTest(shape=shape, minted="gpt-6.3-astra/high"):
                    receipt = json.loads(
                        self.codex_admission(
                            "gpt-6.3-astra", "high", judgment_context=context
                        )
                    )["direct_launch_receipt"]
                    self.assertEqual(
                        (receipt["accepted_model"], receipt["accepted_effort"]),
                        ("gpt-6.3-astra", "high"),
                    )
                self.assertEqual(
                    "gpt-6.3-astra",
                    json.loads(
                        self.codex_admission(
                            "gpt-6.3-astra", "xhigh", judgment_context=context
                        )
                    )["direct_launch_receipt"]["accepted_model"],
                )
                for model, effort in (
                    ("gpt-6.3-astra", "low"),
                    ("gpt-6.3-astra", "max"),
                    ("gpt-6-luna", "max"),
                ):
                    with self.subTest(shape=shape, refused=f"{model}/{effort}"):
                        with self.assertRaises(ProtectedAdmissionError) as refusal:
                            self.codex_admission(
                                model, effort, judgment_context=context
                            )
                        self.assertEqual(
                            str(refusal.exception),
                            below.format(pair=f"{model}/{effort}"),
                        )

    def test_a_new_codex_admission_reads_the_catalogue_its_launch_recorded(
        self,
    ) -> None:
        # The launch's own call row names the live catalogue, so `--dispatch-calls`
        # alone floors a Codex admission; a catalogue the context names wins over it.
        missing = (
            "new Codex admission names no catalogue: "
            "pass --launch-context or --dispatch-calls"
        )
        no_astra = (
            "native verifier pair gpt-6.3-astra/xhigh is below the protected judgment "
            "floor high/default: expected one of gpt-6.3-astra/high"
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _, _, state, binding = self.protected_payload_fixture(root)
            del state["dispatch_payload_binding"]
            state["no_history_run_id"] = self.CODEX_SESSION_ID
            state["writers"][0]["owner"] = self.CODEX_SESSION_ID
            offered = root / "offered.json"
            offered.write_text(json.dumps(model_catalogue_fixture()))
            without_astra = model_catalogue_fixture()
            for entry in without_astra["data"]:
                if entry["model"] == "gpt-6.3-astra":
                    entry["supportedReasoningEfforts"] = [{"reasoningEffort": "high"}]
            narrowed = root / "narrowed.json"
            narrowed.write_text(json.dumps(without_astra))
            calls = root / "calls.json"
            calls.write_text("[]\n", encoding="utf-8")

            def admit(
                model: str,
                context: dict[str, str],
                row_catalogue: Path | None,
                effort: str,
            ):
                native = self.write(
                    root,
                    model,
                    self.codex_native_records(model=model, effort=effort),
                )
                row: dict[str, Any] = {
                    "provenance": "verification",
                    "dispatch_payload_binding": binding,
                }
                if row_catalogue is not None:
                    row["catalogue"] = str(row_catalogue)
                with patch("tools.round_evidence.read_calls", return_value=[row]):
                    return produce_record(
                        "codex",
                        native,
                        {
                            **state,
                            "verifier_resolved_model": model,
                            "verifier_resolved_effort": effort,
                        },
                        dispatch_calls_path=calls,
                        judgment_context=context,
                    )

            for model, effort, context, row_catalogue, refusal in (
                ("gpt-6.3-astra", "xhigh", {}, offered, None),
                ("gpt-6.3-astra", "high", {}, offered, None),
                ("gpt-6.3-astra", "xhigh", {}, None, missing),
                (
                    "gpt-6.3-astra",
                    "xhigh",
                    {"catalogue": str(narrowed)},
                    offered,
                    no_astra,
                ),
                ("gpt-6.3-astra", "high", {"catalogue": str(offered)}, narrowed, None),
            ):
                with self.subTest(
                    model=model, context=sorted(context), row=row_catalogue
                ):
                    if refusal is None:
                        receipt = json.loads(
                            admit(model, context, row_catalogue, effort)
                        )["direct_launch_receipt"]
                        self.assertEqual(receipt["accepted_model"], model)
                    else:
                        with self.assertRaises(ProtectedAdmissionError) as raised:
                            admit(model, context, row_catalogue, effort)
                        self.assertEqual(str(raised.exception), refusal)

    def test_a_new_admission_applies_the_envelopes_judged_tier(self) -> None:
        # A card the envelope judges `high` admits the high rungs' top pair and
        # refuses an unlisted effort, whichever tier field or Start profile says so.
        for envelope in (
            {"reasoning_tier": "high"},
            {"required_reasoning_tier": "high"},
            {"reasoning_tier": "high", "start_profile": "promoted"},
        ):
            context = {"protected_dispatch": {"envelope": envelope}}
            with self.subTest(envelope=envelope, refused="claude-opus-5-6/max"):
                with self.assertRaises(ProtectedAdmissionError) as refusal:
                    self.claude_admission(
                        "claude-opus-5-6", "max", judgment_context=context
                    )
                self.assertEqual(
                    str(refusal.exception),
                    "native verifier pair claude-opus-5-6/max is below the protected judgment floor "
                    + (floor := "high/" + envelope.get("start_profile", "default"))
                    + ": expected one of "
                    + self.claude_minimums(floor),
                )
            with self.subTest(envelope=envelope, minted="claude-opus-5-6/xhigh"):
                receipt = json.loads(
                    self.claude_admission(
                        "claude-opus-5-6", "xhigh", judgment_context=context
                    )
                )["direct_launch_receipt"]
                self.assertEqual(
                    (receipt["accepted_model"], receipt["accepted_effort"]),
                    ("claude-opus-5-6", "xhigh"),
                )
        receipt = json.loads(
            self.claude_admission("claude-opus-5-6", "high", judgment_context={})
        )["direct_launch_receipt"]
        self.assertEqual(receipt["accepted_effort"], "high")

    def test_the_new_admission_floor_agrees_with_admit_judgment_pair(self) -> None:
        # One floor, two readers: for the same context and pair, `_admit_judgment_pair`
        # (preflight) and a new admission admit or refuse together and name one floor.
        # Compared directly rather than through `preflight_launch`, which also runs
        # `assert_verifier_readiness` for a non-empty context.
        def floor_named(refusal: Exception) -> str:
            found = re.search(r"floor (\w+/\w+)", str(refusal))
            assert found is not None, str(refusal)
            return found.group(1)

        def compare(call: dict[str, Any], context: dict[str, Any], admit: Any) -> None:
            preflight = self.refusal_of(
                lambda: _admit_judgment_pair(call, context), JudgmentRefusal
            )
            producer = self.refusal_of(admit)
            self.assertEqual(preflight is None, producer is None)
            if preflight is not None and producer is not None:
                self.assertEqual(floor_named(preflight), floor_named(producer))

        promoted = _claude_combination(_live_contract(), "high", 1, 0)[0]
        for envelope in (
            {},
            {"reasoning_tier": "high"},
            {"required_reasoning_tier": "high"},
            {"reasoning_tier": "high", "start_profile": "promoted"},
            {"reasoning_tier": "standard", "required_reasoning_tier": "high"},
        ):
            context = {
                "execution_runtime": "claude-code",
                "protected_dispatch": {"envelope": envelope},
            }
            for model, effort in (
                ("claude-opus-5-6", "max"),
                ("claude-opus-5-6", "medium"),
                ("claude-opus-5-6", "high"),
                (promoted, "xhigh"),
                ("claude-fable-5-2", "high"),
                ("claude-sonnet-5-6", "xhigh"),
            ):
                with self.subTest(envelope=envelope, pair=f"{model}/{effort}"):
                    compare(
                        {
                            "runtime": "claude-code",
                            "model_evidence": model_evidence(),
                            "selectors": {"model": model, "effort": effort},
                        },
                        context,
                        lambda model=model, effort=effort, context=context: (
                            self.claude_admission(
                                model, effort, judgment_context=context
                            )
                        ),
                    )
        with tempfile.TemporaryDirectory() as directory:
            context = {
                "execution_runtime": "codex",
                "catalogue": str(
                    self.cli_catalogue(Path(directory), "codex-cli 0.157.1")
                ),
            }
            for model, effort in (
                ("gpt-6.3-astra", "high"),
                ("gpt-6.3-astra", "xhigh"),
                ("gpt-6.3-astra", "high"),
                ("gpt-6-luna", "max"),
            ):
                with self.subTest(runtime="codex", pair=f"{model}/{effort}"):
                    compare(
                        {
                            "runtime": "codex",
                            "selectors": {"model": model, "effort": effort},
                        },
                        context,
                        lambda model=model, effort=effort: self.codex_admission(
                            model, effort, judgment_context=context
                        ),
                    )

    def test_a_newer_claude_release_meets_its_family_minimum_at_all_three_sites(
        self,
    ) -> None:
        # OP-02: new admission uses today's floor; retained owners also keep pairs
        # from the guide-base contract. A listed pair is a family minimum at its own
        # effort; `claude-opus-5-7` and `claude-opus-6` are not yet released (B-05).
        # A retained owner still reads the retired Fable 5.2 pairs (ORCH-02).
        from types import SimpleNamespace

        from tools import terminal_owner

        retained = SimpleNamespace(
            terminal_package_context=SimpleNamespace(start_profile="default")
        )

        def sites(model: str, effort: str, envelope: dict[str, str]) -> tuple[Any, ...]:
            context = {
                "execution_runtime": "claude-code",
                "protected_dispatch": {"envelope": envelope},
            }
            call = {
                "runtime": "claude-code",
                "model_evidence": model_evidence(extra={model: [effort]}),
                "selectors": {"model": model, "effort": effort},
            }
            return (
                self.refusal_of(
                    lambda: _require_judgment_floor(
                        "claude-code", model, effort, context
                    )
                )
                is None,
                self.refusal_of(
                    lambda: _admit_judgment_pair(call, context), JudgmentRefusal
                )
                is None,
                terminal_owner._launched_pair_allowed(
                    {"execution_runtime": "claude-code"}, retained, (model, effort)
                ),
            )

        high = {"required_reasoning_tier": "high"}
        for envelope, model, effort, expected in (
            ({}, "claude-opus-5-6", "high", (True, True, True)),
            ({}, "claude-opus-5-6", "medium", (False, False, False)),
            ({}, "claude-opus-5-7", "high", (True, True, True)),
            ({}, "claude-opus-5-7", "medium", (False, False, False)),
            ({}, "claude-opus-5-6", "xhigh", (True, True, True)),
            ({}, "claude-opus-6", "high", (True, True, True)),
            ({}, "claude-opus-5", "max", (False, False, False)),
            ({}, "claude-opus-5", "xhigh", (False, False, False)),
            ({}, "claude-sonnet-5-7", "xhigh", (False, False, False)),
            ({}, "claude-fable-5-2", "medium", (False, False, True)),
            # Known counterexample: `max` was Opus's effort at retired high/default.
            (high, "claude-opus-5-7", "max", (False, False, True)),
            (high, "claude-opus-5-6", "xhigh", (True, True, True)),
        ):
            with self.subTest(envelope=envelope, pair=f"{model}/{effort}"):
                self.assertEqual(sites(model, effort, envelope), expected)

    def test_a_claude_floor_refusal_names_its_coordinate_and_the_family_minimums(
        self,
    ) -> None:
        inventory = self.inventory()
        call = inventory["launch_calls"][0]  # type: ignore[index]
        launches: list[object] = []
        for model, effort, coordinate in (
            ("claude-opus-5-7", "max", "accepted_effort"),
            ("claude-sonnet-5-7", "xhigh", "accepted_model"),
        ):
            with self.subTest(pair=f"{model}/{effort}"):
                call["selectors"] = {"model": model, "effort": effort}
                self.blocked(
                    inventory,
                    launches,
                    coordinate,
                    self.claude_below_floor("standard/promoted", f"{model}/{effort}"),
                )
        # The envelope pair stays exact: a newer native release is not its pair.
        with self.assertRaises(ProtectedAdmissionError) as refusal:
            self.claude_admission(
                "claude-opus-5-7",
                "high",
                judgment_context={
                    "protected_dispatch": {
                        "envelope": {"model": "claude-opus-5-6", "effort": "high"}
                    }
                },
            )
        self.assertEqual(
            str(refusal.exception),
            "native verifier pair differs from its launch envelope pair",
        )

    def test_a_new_admission_refuses_another_runtime_or_a_different_envelope_pair(
        self,
    ) -> None:
        mismatch = "new admission runtime differs from its launch context"
        differs = "native verifier pair differs from its launch envelope pair"

        def envelope(**named: str) -> dict[str, Any]:
            return {"protected_dispatch": {"envelope": named}}

        with tempfile.TemporaryDirectory() as directory:
            catalogue = Path(directory) / "models.json"
            catalogue.write_text(json.dumps(model_catalogue_fixture()))
            for label, admit, expected in (
                (
                    "claude native, codex context",
                    lambda: self.claude_admission(
                        "claude-opus-5-6",
                        "high",
                        judgment_context={"execution_runtime": "codex"},
                    ),
                    mismatch,
                ),
                (
                    "codex native, claude context",
                    lambda: self.codex_admission(
                        "gpt-6.3-astra",
                        "ultra",
                        judgment_context={
                            "execution_runtime": "claude-code",
                            "catalogue": str(catalogue),
                        },
                    ),
                    mismatch,
                ),
                (
                    "envelope names another pair",
                    lambda: self.claude_admission(
                        "claude-opus-5-6",
                        "high",
                        judgment_context=envelope(
                            model="claude-opus-5-6", effort="xhigh"
                        ),
                    ),
                    differs,
                ),
                (
                    "envelope names another model only",
                    lambda: self.claude_admission(
                        "claude-opus-5-6",
                        "high",
                        judgment_context=envelope(model="claude-sonnet-5-6"),
                    ),
                    differs,
                ),
            ):
                with self.subTest(refused=label):
                    with self.assertRaises(ProtectedAdmissionError) as refusal:
                        admit()
                    self.assertEqual(str(refusal.exception), expected)
            for label, context in (
                ("claude", {"execution_runtime": "claude"}),
                ("claude-code", {"execution_runtime": "claude-code"}),
                (
                    "the envelope's own pair",
                    envelope(model="claude-opus-5-6", effort="high"),
                ),
            ):
                with self.subTest(minted=label):
                    receipt = json.loads(
                        self.claude_admission(
                            "claude-opus-5-6", "high", judgment_context=context
                        )
                    )["direct_launch_receipt"]
                    self.assertEqual(receipt["accepted_effort"], "high")

    def test_the_cli_floors_every_new_admission(self) -> None:
        # LCR-03: the producer CLI is new production, so it floors even with no
        # `--launch-context`: Codex then needs a catalogue, Claude meets the runtime
        # floor, and a non-`claude-*` identifier is still not judged.
        missing = (
            "BLOCKED: new Codex admission names no catalogue: "
            "pass --launch-context or --dispatch-calls"
        )
        luna = (
            "BLOCKED: native verifier pair gpt-6-luna/ultra is below the protected "
            "judgment floor high/default: expected one of gpt-6.3-astra/high, gpt-6.3-astra/xhigh"
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            state_path = root / "state.json"

            def codex_argv(model: str, effort: str) -> list[str]:
                native = self.write(
                    root,
                    model,
                    self.codex_native_records(model=model, effort=effort),
                )
                state = self.state(self.CODEX_SESSION_ID, self.CODEX_SESSION_ID)
                state.update(
                    verifier_resolved_model=model, verifier_resolved_effort=effort
                )
                state_path.write_text(json.dumps(state), encoding="utf-8")
                return [
                    "--runtime",
                    "codex",
                    "--native",
                    str(native),
                    "--state",
                    str(state_path),
                ]

            def claude_argv(model: str, effort: str) -> list[str]:
                verifier = self.write(
                    root,
                    "verifier",
                    self.claude_native_records(model=model, effort=effort),
                )
                writer = self.write(
                    root,
                    "writer",
                    self.codex_native_records(model="writer-model", effort="low"),
                )
                state = self.state(self.CLAUDE_AGENT_ID, self.CODEX_SESSION_ID)
                state.update(
                    verifier_resolved_model=model, verifier_resolved_effort=effort
                )
                state_path.write_text(json.dumps(state), encoding="utf-8")
                return [
                    "--runtime",
                    "claude",
                    "--native",
                    str(verifier),
                    "--writer-runtime",
                    "codex",
                    "--writer-native",
                    str(writer),
                    "--state",
                    str(state_path),
                ]

            catalogue = root / "models.json"
            catalogue.write_text(json.dumps(model_catalogue_fixture()))
            codex_context = root / "codex-context.json"
            codex_context.write_text(
                json.dumps({"catalogue": str(catalogue), "execution_runtime": "codex"})
            )
            high_context = root / "high-context.json"
            high_context.write_text(
                json.dumps(
                    {
                        "execution_runtime": "claude-code",
                        "protected_dispatch": {"envelope": {"reasoning_tier": "high"}},
                    }
                )
            )
            not_an_object = root / "list.json"
            not_an_object.write_text("[]")
            opus = (
                "BLOCKED: native verifier pair claude-opus-5-6/medium is below the "
                "protected judgment floor high/default: expected one of "
                + self.claude_minimums("high/default")
            )
            opus_max = (
                "BLOCKED: native verifier pair claude-opus-5-6/max is below the "
                "protected judgment floor high/default: expected one of "
                + self.claude_minimums("high/default")
            )
            for label, pair, context, expected in (
                (
                    "sol, no context",
                    ("codex", "gpt-6.3-astra", "high"),
                    None,
                    (1, missing),
                ),
                (
                    "sol, context",
                    ("codex", "gpt-6.3-astra", "high"),
                    codex_context,
                    (0, ""),
                ),
                (
                    "luna, context",
                    ("codex", "gpt-6-luna", "ultra"),
                    codex_context,
                    (1, luna),
                ),
                (
                    "astra, no context",
                    ("codex", "gpt-6.3-astra", "xhigh"),
                    None,
                    (1, missing),
                ),
                (
                    "astra, context",
                    ("codex", "gpt-6.3-astra", "xhigh"),
                    codex_context,
                    (0, ""),
                ),
                (
                    "opus high, runtime floor",
                    ("claude", "claude-opus-5-6", "high"),
                    None,
                    (0, ""),
                ),
                (
                    "opus medium, high-judged context",
                    ("claude", "claude-opus-5-6", "medium"),
                    high_context,
                    (1, opus),
                ),
                (
                    "opus max, high-judged context",
                    ("claude", "claude-opus-5-6", "max"),
                    high_context,
                    (1, opus_max),
                ),
                (
                    "a newer opus at max, high-judged context",
                    ("claude", "claude-opus-5-7", "max"),
                    high_context,
                    (
                        1,
                        opus_max.replace("claude-opus-5-6/max", "claude-opus-5-7/max"),
                    ),
                ),
                (
                    "a newer opus at medium, high-judged context",
                    ("claude", "claude-opus-5-7", "medium"),
                    high_context,
                    (
                        1,
                        opus.replace(
                            "claude-opus-5-6/medium", "claude-opus-5-7/medium"
                        ),
                    ),
                ),
                (
                    "accepted-model, high-judged context",
                    ("claude", "accepted-model", "high"),
                    high_context,
                    (0, ""),
                ),
                (
                    "context is not an object",
                    ("claude", "claude-opus-5-6", "max"),
                    not_an_object,
                    (1, "BLOCKED: launch context is not an object"),
                ),
            ):
                with self.subTest(label):
                    runtime, model, effort = pair
                    argv = (
                        codex_argv(model, effort)
                        if runtime == "codex"
                        else claude_argv(model, effort)
                    )
                    if context is not None:
                        argv += ["--launch-context", str(context)]
                    status, _, err = self.run_cli(argv)
                    self.assertEqual((status, err.strip()), expected)

    def test_every_producer_call_site_is_classified_new_or_replay(self) -> None:
        # LCR-03: the floor is opt-in through `judgment_context=`, so each production
        # call of the producer is either a new admission that passes it or the
        # reproduction of a retained one that must not. An unlisted site, or a listed
        # one that moved to the other side, fails here by name.
        sites: dict[str, bool] = {}

        def visit(node: ast.AST, scope: list[str], relative: str) -> None:
            for child in ast.iter_child_nodes(node):
                if isinstance(
                    child, ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef
                ):
                    visit(child, [*scope, child.name], relative)
                    continue
                if isinstance(child, ast.Call):
                    function = child.func
                    name = (
                        function.id
                        if isinstance(function, ast.Name)
                        else function.attr
                        if isinstance(function, ast.Attribute)
                        else None
                    )
                    if name in {"produce_record", "emit_record"}:
                        key = f"{relative}::{'.'.join(scope)}"
                        sites[key] = sites.get(key, True) and any(
                            keyword.arg == "judgment_context"
                            for keyword in child.keywords
                        )
                visit(child, scope, relative)

        for pattern in ("tools/*.py", "references/*.py"):
            for path in sorted(ROOT.glob(pattern)):
                visit(
                    ast.parse(path.read_text(encoding="utf-8")),
                    [],
                    path.relative_to(ROOT).as_posix(),
                )
        self.assertEqual(
            sites,
            {
                "tools/protected_codex.py::AdmissionBroker.admit": True,
                "tools/protected_runtime_record.py::_cli": True,
                "tools/protected_runtime_record.py::emit_record": True,
                "tools/terminal_owner.py::collect": False,
                "tools/terminal_recovery.py::_aborted": False,
            },
        )

    def test_the_judgment_floor_reads_the_runtime_contract_as_utf8(self) -> None:
        # LCR-08: under a non-UTF-8 locale an encoding-less read decodes the table's
        # arrows as mojibake and every promoted arm disappears.
        live = launch_preconditions.RUNTIME_EXECUTION_CONTRACT
        with patch.object(
            launch_preconditions, "RUNTIME_EXECUTION_CONTRACT", _Utf8OnlyPath(live)
        ):
            self.assertEqual("ready", preflight_launch(self.inventory())["status"])
            receipt = json.loads(self.claude_admission("claude-opus-5-6", "high"))
        self.assertEqual(
            receipt["direct_launch_receipt"]["accepted_model"], "claude-opus-5-6"
        )

    def test_resolved_claude_arguments_are_admitted_without_alias_translation(self):
        from tools.launch_preconditions import (
            RUNTIME_EXECUTION_CONTRACT,
            resolve_cardless_rung,
        )

        with tempfile.TemporaryDirectory() as directory:
            resolved = resolve_cardless_rung(
                RUNTIME_EXECUTION_CONTRACT.read_text(encoding="utf-8"),
                task_class="semantic review",
                runtime="claude-code",
                selectors="model,effort",
                catalogue=write_cache(Path(directory) / "models.json"),
            )
        self.assertEqual(resolved["arguments"]["model"], resolved["resolved"]["model"])
        inventory = self.inventory()
        call = inventory["launch_calls"][0]  # type: ignore[index]
        call["selectors"] = resolved["arguments"]
        launches: list[object] = []
        self.assertEqual(
            "ready", preflight_and_launch(inventory, launches.append)["status"]
        )
        self.assertEqual(1, len(launches))
        effort = resolved["arguments"]["effort"]
        for model in ("haiku", "sonnet", "opus", "Opus", "mythos"):
            with self.subTest(model=model):
                call["selectors"] = {"model": model, "effort": effort}
                result = preflight_and_launch(inventory, launches.append)
                self.assertEqual(result["status"], "blocked")
                self.assertEqual(
                    result["reason"].split(":", 1)[0], "CLAUDE_MODEL_ALIAS_REFUSED"
                )
        self.assertEqual(1, len(launches))

    def test_a_floor_family_alias_is_never_admitted_for_launch_or_native_evidence(
        self,
    ) -> None:
        # OP-03: preflight admits the family token of a floor-listed arm at a listed
        # effort, read off the listed canonical id; a new admission refuses that
        # token as native evidence instead of passing it unjudged.
        def preflight(model: str, effort: str) -> Exception | None:
            call = {
                "runtime": "claude-code",
                "model_evidence": model_evidence(),
                "selectors": {"model": model, "effort": effort},
            }
            return self.refusal_of(
                lambda: _admit_judgment_pair(
                    call, {"execution_runtime": "claude-code"}
                ),
                JudgmentRefusal,
            )

        for model, effort in (("opus", "high"), ("opus", "xhigh")):
            with self.subTest(admitted=f"{model}/{effort}"):
                self.assertIsInstance(preflight(model, effort), JudgmentRefusal)
        for model, effort in (
            ("sonnet", "xhigh"),
            ("opus", "low"),
            ("mythos", "xhigh"),
            ("Opus", "max"),
        ):
            with self.subTest(refused=f"{model}/{effort}"):
                self.assertIsInstance(preflight(model, effort), JudgmentRefusal)
        with self.assertRaises(ProtectedAdmissionError) as refusal:
            _require_judgment_floor("claude-code", "opus", "high", {})
        self.assertEqual(
            str(refusal.exception),
            "native verifier model opus is a floor family's alias, not the canonical "
            "identifier a Claude transcript records",
        )
        self.assertIsNone(
            _require_judgment_floor("claude-code", "accepted-model", "high", {})
        )
        # Nothing translates an alias: an envelope naming the canonical pair refuses.
        with self.assertRaises(JudgmentRefusal) as differs:
            _admit_judgment_pair(
                {
                    "runtime": "claude-code",
                    "model_evidence": model_evidence(),
                    "selectors": {"model": "opus", "effort": "high"},
                },
                self.judged_context(model="claude-opus-5-6", effort="high"),
            )
        self.assertEqual(
            str(differs.exception),
            "protected judgment launch differs from envelope pair",
        )

    def test_an_alias_selected_launch_is_admitted_on_its_native_canonical_id(
        self,
    ) -> None:
        # OP-03 integration: preflight is `ready` for the alias; a new admission under
        # the same (runtime-floor) context then admits a newer native release and
        # refuses an older one. `claude-opus-5-7` is not yet released (B-05).
        inventory = self.inventory()
        call = inventory["launch_calls"][0]  # type: ignore[index]
        call["selectors"] = {"model": "claude-opus-5-6", "effort": "high"}
        self.assertEqual("ready", preflight_launch(inventory)["status"])
        record = json.loads(
            self.claude_admission("claude-opus-5-7", "high", judgment_context={})
        )
        self.assertEqual(record["verifier_resolved_model"], "claude-opus-5-7")
        with self.assertRaises(ProtectedAdmissionError):
            self.claude_admission("claude-opus-5", "max", judgment_context={})

    def test_the_preflight_cli_prints_a_judgment_refusal_as_a_blocked_handoff(
        self,
    ) -> None:
        # LCR-02: an inventory in the pre-15.4.0 shape, or a pair below the floor, died
        # with a traceback or exited 1, where the documented contract exits 0 for
        # `ready` and `blocked` alike and the reader reads `status`.
        no_runtime = self.inventory()
        del no_runtime["launch_calls"][0]["runtime"]  # type: ignore[index]
        below = self.inventory()
        below["launch_calls"][0]["selectors"] = {  # type: ignore[index]
            "model": "claude-sonnet-5-6",
            "effort": "xhigh",
        }
        with tempfile.TemporaryDirectory() as directory:
            for label, inventory, reason in (
                (
                    "no-runtime",
                    no_runtime,
                    "JUDGMENT_ROUTE_UNRESOLVED: the selected call names no `runtime` "
                    "and its execution_context names no `execution_runtime`",
                ),
                (
                    "below-the-floor",
                    below,
                    self.claude_below_floor(
                        "standard/promoted", "claude-sonnet-5-6/xhigh"
                    ),
                ),
            ):
                with self.subTest(label=label):
                    path = Path(directory) / f"{label}.json"
                    path.write_text(json.dumps(inventory))
                    status, out, err = self.run_cli(["--preflight", str(path)])
                    self.assertEqual((status, err), (0, ""))
                    result = json.loads(out)
                    self.assertEqual(result["status"], "blocked")
                    self.assertEqual(
                        result["handoff"]["receipt_producing_launch_call"],
                        "verifier --model explicit --effort high",
                    )
                    self.assertEqual(result["reason"], reason)
            # Only a judgment refusal of a well-formed inventory is blocked output.
            malformed = Path(directory) / "malformed.json"
            malformed.write_text(json.dumps({"launch_calls": 5}))
            status, out, err = self.run_cli(["--preflight", str(malformed)])
            self.assertEqual((status, out), (1, ""))
            self.assertEqual(
                err, "BLOCKED: launch inventory must contain launch_calls\n"
            )
            status, out, err = self.run_cli(
                ["--preflight", str(Path(directory) / "absent.json")]
            )
            self.assertEqual((status, out), (1, ""))

    # ------------------------------------------------------------------
    # native record shapes
    # ------------------------------------------------------------------

    def test_every_accepted_shape_round_trips_canonical_record(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for runtime, builder, owner, run_id in self.shapes():
                with self.subTest(shape=builder):
                    path = self.write(root, builder, getattr(self, builder)())
                    state = self.state(run_id, owner)
                    payload = produce_record(runtime, path, state)
                    record = json.loads(payload)
                    self.assertEqual(
                        validate_record(
                            record,
                            admitted_head=self.HEAD,
                            full_envelope=self.envelope(run_id),
                        ),
                        [],
                    )
                    self.assertEqual(canonical_json(record) + "\n", payload)
                    receipt = record["direct_launch_receipt"]
                    self.assertEqual(receipt["accepted_model"], "accepted-model")
                    self.assertEqual(receipt["accepted_effort"], "high")
                    self.assertEqual(receipt["no_history_run_id"], run_id)
                    self.assertEqual(receipt["admitted_writer_owners"], [owner])
                    self.assertEqual(
                        record["admitted_writer_rows"][0]["terminal_state"], "complete"
                    )

    def test_claude_transcript_yields_agent_id_not_parent_session(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = self.write(Path(directory), "claude", self.claude_native_records())
            native = ClaudeNativeRecordAdapter().read(path)
            self.assertNotEqual(self.CLAUDE_AGENT_ID, self.CLAUDE_SESSION_ID)
            self.assertEqual(native["no_history_run_id"], self.CLAUDE_AGENT_ID)
            self.assertEqual(native["accepted_model"], "accepted-model")
            self.assertEqual(native["accepted_effort"], "high")
            # The transcript carries no ``result`` record at all.
            self.assertEqual(
                sorted(
                    {str(record["type"]) for record in self.claude_native_records()}
                ),
                ["assistant", "attachment", "user"],
            )
            self.assertEqual(
                native["writers"],
                [
                    {
                        "joined_at": self.WRITER_JOIN,
                        "owner": self.CLAUDE_AGENT_ID,
                        "terminal_state": "complete",
                    }
                ],
            )
            # The launch instant is when the model was accepted, strictly after
            # the writer joined -- which is what keeps a single file admissible.
            self.assertEqual(native["issued_at"], self.START)

    def test_claude_transcript_uses_its_final_reply_after_attachments(self) -> None:
        base = self.claude_native_records()
        snapshot = {
            "agentId": self.CLAUDE_AGENT_ID,
            "sessionId": self.CLAUDE_SESSION_ID,
            "type": "attachment",
            "timestamp": "2026-10-14T10:00:05.024Z",
            "attachment": {"type": "prompt_snapshot"},
        }
        joined_snapshot = {**snapshot, "timestamp": self.WRITER_JOIN}
        later_user = {**base[0], "timestamp": "2026-10-14T10:00:06.000Z"}
        tool_use_records = self.claude_native_records(returned=False)
        tool_use_index = next(
            index
            for index, record in enumerate(tool_use_records)
            if record.get("type") == "assistant"
            and record["message"].get("stop_reason") == "tool_use"
        )
        tool_use = tool_use_records[: tool_use_index + 1]
        no_text_reply = {
            **base[-1],
            "message": {
                **base[-1]["message"],
                "content": [{"type": "thinking", "thinking": "still working"}],
                "stop_reason": None,
            },
        }
        handback_call = {
            **base[-1],
            "message": {
                **base[-1]["message"],
                "content": [
                    {
                        "type": "tool_use",
                        "id": "toolu_handback",
                        "name": "SubagentHandback",
                        "input": {"message": "the workstream report"},
                    }
                ],
                "stop_reason": "tool_use",
            },
        }
        handback_result = {
            **later_user,
            "toolEndsTurn": True,
            "message": {
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": "toolu_handback",
                        "content": "Report delivered to your caller.",
                    }
                ],
            },
        }
        handback = [*base[:-1], handback_call, handback_result]
        unended = [*handback[:-1], {**handback_result, "toolEndsTurn": False}]
        cases = (
            ("reply", base, "complete"),
            ("handback", handback, "complete"),
            ("handback then attachment", [*handback, snapshot], "complete"),
            ("handback that did not end the turn", unended, "blocked"),
            ("one trailing snapshot", [*base, snapshot], "complete"),
            (
                "several trailing snapshots",
                [
                    *base,
                    snapshot,
                    {**snapshot, "timestamp": "2026-10-14T10:00:05.025Z"},
                ],
                "complete",
            ),
            ("reply attachment user", [*base, snapshot, later_user], "blocked"),
            ("reply user attachment", [*base, later_user, snapshot], "blocked"),
            ("attachment only", [joined_snapshot], "blocked"),
            ("tool-use reply then attachment", [*tool_use, snapshot], "blocked"),
            (
                "reply without text then attachment",
                [*base[:-1], no_text_reply, snapshot],
                "blocked",
            ),
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for label, records, terminal_state in cases:
                with self.subTest(label=label):
                    path = self.write(
                        root, f"claude-{label.replace(' ', '-')}", records
                    )
                    writers = ClaudeNativeRecordAdapter().read_writers(path)["writers"]
                    self.assertEqual(
                        writers,
                        [
                            {
                                "joined_at": self.WRITER_JOIN,
                                "owner": self.CLAUDE_AGENT_ID,
                                "terminal_state": terminal_state,
                            }
                        ],
                    )

            no_owner = {
                key: value for key, value in base[-1].items() if key != "agentId"
            }
            no_owner_path = self.write(root, "claude-no-owner", [*base[:-1], no_owner])
            with self.assertRaisesRegex(
                ProtectedAdmissionError, "missing writer_terminal_evidence"
            ):
                ClaudeNativeRecordAdapter().read_writers(no_owner_path)

    def test_claude_transcript_without_a_returned_answer_is_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for label, records in (
                ("cut-off", self.claude_native_records(returned=False)),
                (
                    "stopped-inside-a-tool-call",
                    [
                        *self.claude_native_records(returned=False),
                        {
                            "agentId": self.CLAUDE_AGENT_ID,
                            "sessionId": self.CLAUDE_SESSION_ID,
                            "type": "assistant",
                            "effort": "high",
                            "timestamp": self.START,
                            "message": {
                                "model": "accepted-model",
                                "content": [
                                    {"type": "tool_use", "id": "toolu_9", "input": {}}
                                ],
                                "stop_reason": "tool_use",
                            },
                        },
                    ],
                ),
                (
                    "text-content-not-a-list",
                    [
                        *self.claude_native_records(returned=False),
                        {
                            "agentId": self.CLAUDE_AGENT_ID,
                            "sessionId": self.CLAUDE_SESSION_ID,
                            "type": "assistant",
                            "effort": "high",
                            "timestamp": self.START,
                            "message": {
                                "model": "accepted-model",
                                "content": "plain",
                                "stop_reason": None,
                            },
                        },
                    ],
                ),
            ):
                with self.subTest(label=label):
                    path = self.write(root, f"claude-{label}", records)
                    native = ClaudeNativeRecordAdapter().read(path)
                    self.assertEqual(native["writers"][0]["terminal_state"], "blocked")
                    record = json.loads(
                        produce_record(
                            "claude",
                            path,
                            self.state(self.CLAUDE_AGENT_ID, self.CLAUDE_AGENT_ID),
                        )
                    )
                    self.assertEqual(
                        record["admitted_writer_rows"][0]["terminal_state"], "blocked"
                    )
                    self.assertEqual(
                        validate_record(
                            record,
                            admitted_head=self.HEAD,
                            full_envelope=self.envelope(self.CLAUDE_AGENT_ID),
                        ),
                        [],
                    )

    def test_codex_rollout_reads_model_and_effort_from_payload(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for model_at, effort_at in (
                ("both", "both"),
                ("settings", "payload"),
                ("payload", "settings"),
            ):
                with self.subTest(model_at=model_at, effort_at=effort_at):
                    records = self.codex_native_records(
                        model_at=model_at, effort_at=effort_at
                    )
                    # Nothing outside ``payload`` states either coordinate.
                    self.assertTrue(
                        all(
                            "model" not in record and "effort" not in record
                            for record in records
                        )
                    )
                    path = self.write(root, f"codex-{model_at}-{effort_at}", records)
                    native = CodexNativeRecordAdapter().read(path)
                    self.assertEqual(native["accepted_model"], "accepted-model")
                    self.assertEqual(native["accepted_effort"], "high")
                    self.assertEqual(native["no_history_run_id"], self.CODEX_SESSION_ID)
                    self.assertEqual(native["issued_at"], self.START)
                    self.assertEqual(
                        native["writers"],
                        [
                            {
                                "joined_at": self.WRITER_JOIN,
                                "owner": self.CODEX_SESSION_ID,
                                "terminal_state": "complete",
                            }
                        ],
                    )

    def test_codex_rollout_aborted_last_turn_is_blocked_and_still_validates(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            records = self.codex_native_records(terminal="turn_aborted")
            path = self.write(root, "codex-aborted", records)
            state = self.state(self.CODEX_SESSION_ID, self.CODEX_SESSION_ID)
            record = json.loads(produce_record("codex", path, state))
            self.assertEqual(
                record["admitted_writer_rows"][0]["terminal_state"], "blocked"
            )
            self.assertEqual(
                validate_record(
                    record,
                    admitted_head=self.HEAD,
                    full_envelope=self.envelope(self.CODEX_SESSION_ID),
                ),
                [],
            )
            # A later completed turn is the terminal one; the last event wins.
            resumed = self.write(
                root,
                "codex-resumed",
                [
                    *records,
                    {
                        "timestamp": self.START,
                        "ordinal": 5,
                        "type": "event_msg",
                        "payload": {"type": "task_complete"},
                    },
                ],
            )
            self.assertEqual(
                CodexNativeRecordAdapter().read(resumed)["writers"][0][
                    "terminal_state"
                ],
                "complete",
            )

    def test_codex_root_manifest_binds_two_children_as_three_distinct_writer_pairs(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            child_a, child_b = "child-a", "child-b"
            root_records = self.codex_native_records()
            root_records.insert(-1, self.codex_spawn_event(child_a, child_b))
            root_path = self.write(root, "root", root_records)
            child_a_path = self.write(
                root,
                child_a,
                self.codex_child_records(
                    child_a, model="child-model-a", effort="medium"
                ),
            )
            child_b_path = self.write(
                root,
                child_b,
                self.codex_child_records(child_b, model="child-model-b", effort="low"),
            )
            manifest = self.write(
                root,
                "result",
                self.codex_child_manifest(
                    root_path, [(child_a, child_a_path), (child_b, child_b_path)]
                ),
            )

            writers = CodexNativeRecordAdapter().read(manifest)["writers"]
            self.assertEqual(len(writers), 3)
            self.assertEqual(
                {
                    row["owner"]: (
                        row["accepted_model"],
                        row["accepted_effort"],
                        row["terminal_state"],
                    )
                    for row in writers
                },
                {
                    self.CODEX_SESSION_ID: ("accepted-model", "high", "complete"),
                    child_a: ("child-model-a", "medium", "complete"),
                    child_b: ("child-model-b", "low", "complete"),
                },
            )

    def test_codex_root_spawn_without_a_bound_manifest_refuses_by_name(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            records = self.codex_native_records()
            records.insert(-1, self.codex_spawn_event("child-a"))
            path = self.write(Path(directory), "unbound-root", records)
            with self.assertRaisesRegex(
                ProtectedAdmissionError, "DELEGATED_CHILDREN_UNREADABLE.*manifest"
            ):
                CodexNativeRecordAdapter().read(path)

    def test_namespace_spawn_requires_matching_native_child_and_own_pair(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            records = self.codex_native_records()
            records.insert(
                -1,
                {
                    "type": "response_item",
                    "payload": {
                        "type": "function_call",
                        "namespace": "collaboration",
                        "name": "spawn_agent",
                        "call_id": "spawn-one",
                    },
                },
            )
            records.insert(
                -1,
                {
                    "type": "response_item",
                    "payload": {
                        "type": "function_call_output",
                        "call_id": "spawn-one",
                        "output": '{"task_name":"/root/mechanical"}',
                    },
                },
            )
            root_path = self.write(root, "root", records)
            manifest = self.write(
                root, "result", self.codex_child_manifest(root_path, [])
            )
            adapter = CodexNativeRecordAdapter()
            for path in (root_path, manifest):
                with (
                    self.subTest(path=path.name),
                    self.assertRaisesRegex(
                        ProtectedAdmissionError,
                        "DELEGATED_CHILDREN_UNREADABLE.*manifest",
                    ),
                ):
                    adapter.read_verifier(path)
            child = self.codex_child_records(
                "child-a", model="own-child-model", effort="low"
            )
            child[0]["payload"]["source"]["subagent"]["thread_spawn"]["agent_path"] = (
                "/root/mechanical"
            )
            own_context = next(
                row for row in child if row.get("type") == "turn_context"
            )
            own_context["payload"].update(
                turn_id="child-turn", sandbox_policy={"type": "read-only"}
            )
            for event in child:
                if event.get("type") == "event_msg":
                    event["payload"]["turn_id"] = "child-turn"

            inherited = [
                records[0],
                {
                    "type": "event_msg",
                    "payload": {"type": "task_started", "turn_id": self.CODEX_TURN_ID},
                },
                records[2],
            ]
            child[1:1] = [
                *inherited,
                {
                    "type": "event_msg",
                    "payload": {"type": "task_started", "turn_id": "child-turn"},
                },
            ]
            child_path = self.write(root, "child", child)
            manifest = self.write(
                root,
                "result",
                self.codex_child_manifest(root_path, [("child-a", child_path)]),
            )
            native = adapter.read_verifier(manifest)
            self.assertEqual(native["accepted_model"], "accepted-model")
            self.assertEqual(native["no_history_run_id"], self.CODEX_SESSION_ID)
            writers = adapter.read_writers(manifest)["writers"]
            row = next(row for row in writers if row["owner"] == "child-a")
            self.assertEqual(
                (row["accepted_model"], row["accepted_effort"]),
                ("own-child-model", "low"),
            )
            for mutate, error in (
                (
                    lambda: own_context["payload"].update(
                        sandbox_policy={"type": "workspace-write"}
                    ),
                    "read-only",
                ),
                (
                    lambda: own_context["payload"].update(
                        sandbox_policy={"type": "read-only"},
                        approval_policy="on-request",
                    ),
                    "never approval",
                ),
                (
                    lambda: own_context["payload"].update(
                        approval_policy="never", model=None, collaboration_mode={}
                    ),
                    "accepted model/effort",
                ),
            ):
                mutate()
                self.write(root, "child", child)
                with (
                    self.subTest(error=error),
                    self.assertRaisesRegex(ProtectedAdmissionError, error),
                ):
                    adapter.read_verifier(manifest)

    def test_namespace_spawn_missing_output_and_wrong_agent_path_refuse(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            records = self.codex_native_records()
            records.insert(
                -1,
                {
                    "type": "response_item",
                    "payload": {
                        "type": "function_call",
                        "namespace": "collaboration",
                        "name": "spawn_agent",
                        "call_id": "spawn-one",
                    },
                },
            )
            path = self.write(root, "root", records)
            with self.assertRaisesRegex(
                ProtectedAdmissionError, "unique completed output"
            ):
                CodexNativeRecordAdapter().read_verifier(path)
            records.insert(
                -1,
                {
                    "type": "response_item",
                    "payload": {
                        "type": "function_call_output",
                        "call_id": "spawn-one",
                        "output": '{"task_name":"/root/exact"}',
                    },
                },
            )
            self.write(root, "root", records)
            child = self.codex_child_records("child-a", model="child", effort="low")
            child[0]["payload"]["source"]["subagent"]["thread_spawn"]["agent_path"] = (
                "/root/other"
            )
            child_path = self.write(root, "child", child)
            manifest = self.write(
                root,
                "result",
                self.codex_child_manifest(path, [("child-a", child_path)]),
            )
            with self.assertRaisesRegex(
                ProtectedAdmissionError, "absent from the bound manifest"
            ):
                CodexNativeRecordAdapter().read_verifier(manifest)

    def test_codex_childless_manifest_preserves_the_root_only_reading(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            root_path = self.write(root, "root", self.codex_native_records())
            manifest = self.write(
                root, "result", self.codex_child_manifest(root_path, [])
            )
            adapter = CodexNativeRecordAdapter()
            self.assertEqual(adapter.read(manifest), adapter.read(root_path))

    def test_codex_child_manifest_requires_path_parent_and_readable_file(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            child_id = "child-a"
            root_records = self.codex_native_records()
            root_records.insert(-1, self.codex_spawn_event(child_id))
            root_path = self.write(root, "root", root_records)
            child_path = self.write(
                root,
                child_id,
                self.codex_child_records(
                    child_id, model="child-model", effort="medium"
                ),
            )
            base = self.codex_child_manifest(root_path, [(child_id, child_path)])
            cases = {
                "missing-path": lambda row: row.pop("path"),
                "missing-parentThreadId": lambda row: row.pop("parentThreadId"),
                "unreadable-file": lambda row: row.update(
                    path=str(root / "absent.jsonl")
                ),
            }
            for name, mutate in cases.items():
                with self.subTest(case=name):
                    records = json.loads(json.dumps(base))
                    mutate(records[-1]["children"][0])
                    manifest = self.write(root, f"result-{name}", records)
                    with self.assertRaisesRegex(
                        ProtectedAdmissionError, "DELEGATED_CHILDREN_UNREADABLE"
                    ):
                        CodexNativeRecordAdapter().read(manifest)

    def test_codex_child_that_finishes_after_root_is_read_at_capture_time(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            child_id = "child-late"
            root_records = self.codex_native_records()
            root_records.insert(-1, self.codex_spawn_event(child_id))
            root_path = self.write(root, "root", root_records)
            child_path = self.write(
                root,
                child_id,
                self.codex_child_records(
                    child_id,
                    model="child-model",
                    effort="medium",
                    terminal=None,
                ),
            )
            manifest = self.write(
                root,
                "result",
                self.codex_child_manifest(root_path, [(child_id, child_path)]),
            )
            with self.assertRaisesRegex(
                ProtectedAdmissionError,
                "DELEGATED_CHILDREN_UNREADABLE.*no terminal rollout event",
            ):
                CodexNativeRecordAdapter().read(manifest)

            with child_path.open("a", encoding="utf-8") as stream:
                stream.write(
                    json.dumps(
                        {
                            "timestamp": "2026-08-30T10:00:02Z",
                            "type": "event_msg",
                            "payload": {"type": "task_complete"},
                        }
                    )
                    + "\n"
                )
            writers = CodexNativeRecordAdapter().read(manifest)["writers"]
            self.assertEqual(
                {row["owner"] for row in writers},
                {self.CODEX_SESSION_ID, child_id},
            )

    def test_unreadable_native_shapes_name_the_first_missing_coordinate(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cases = (
                ("claude", [{"note": "neither shape"}], "accepted_model", "Claude"),
                ("codex", [{"note": "neither shape"}], "accepted_model", "Codex"),
                (
                    "codex",
                    self.codex_native_records(terminal=None),
                    "writer_terminal_evidence",
                    "Codex",
                ),
                (
                    "codex",
                    [
                        {
                            "timestamp": self.WRITER_JOIN,
                            "type": "session_meta",
                            "payload": {"cwd": "/repo"},
                        },
                        *self.codex_native_records()[1:],
                    ],
                    "no_history_run_id",
                    "Codex",
                ),
                (
                    "codex",
                    [
                        {
                            "timestamp": self.WRITER_JOIN,
                            "type": "session_meta",
                            "payload": "not-an-object",
                        },
                        *self.codex_native_records()[1:],
                    ],
                    "no_history_run_id",
                    "Codex",
                ),
                (
                    # Missing both of the last two coordinates at once: only
                    # this case can tell their reported order apart.
                    "claude",
                    [
                        {
                            "runId": "run-1",
                            "message": {"model": "accepted-model", "effort": "high"},
                        }
                    ],
                    "writer_terminal_evidence",
                    "Claude",
                ),
            )
            for index, (runtime, records, coordinate, label) in enumerate(cases):
                with self.subTest(runtime=runtime, coordinate=coordinate):
                    path = self.write(root, f"unreadable-{index}", records)
                    with self.assertRaises(ProtectedAdmissionError) as raised:
                        produce_record(runtime, path, self.state("run-1"))
                    self.assertEqual(
                        str(raised.exception),
                        f"{label} native record is missing {coordinate}",
                    )

    def test_issue_time_falls_back_when_the_accepting_record_has_no_timestamp(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = self.write(
                Path(directory),
                "claude-untimed",
                [
                    {
                        "runId": "run-1",
                        "timestamp": self.START,
                        "type": "user",
                        "message": {"role": "user"},
                    },
                    {"message": {"model": "accepted-model", "effort": "high"}},
                    {
                        "agentId": "writer-a",
                        "timestamp": self.WRITER_JOIN,
                        "type": "result",
                    },
                ],
            )
            native = ClaudeNativeRecordAdapter().read(path)
            self.assertEqual(native["issued_at"], self.START)

    def test_transcript_writer_needs_both_an_identity_and_a_join_time(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = self.write(
                root,
                "claude-untimed-agent",
                [
                    {
                        "runId": "run-1",
                        "timestamp": self.START,
                        "message": {"model": "accepted-model", "effort": "high"},
                    },
                    {"agentId": "writer-a", "type": "assistant"},
                ],
            )
            with self.assertRaises(ProtectedAdmissionError) as raised:
                ClaudeNativeRecordAdapter().read(path)
            self.assertEqual(
                str(raised.exception),
                "Claude native record is missing writer_terminal_evidence",
            )

    def test_the_shared_adapter_base_declares_no_runtime_shape(self) -> None:
        base = _NativeRecordAdapter()
        with self.assertRaises(NotImplementedError):
            base._launch([])
        with self.assertRaises(NotImplementedError):
            base._writers([])

    # ------------------------------------------------------------------
    # cross-session, cross-runtime handover
    # ------------------------------------------------------------------

    def test_multiple_native_writer_files_union_each_runtimes_own_terminal_rows(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            verifier = self.write(root, "verifier", self.legacy_claude_records()[:1])
            codex = self.write(
                root,
                "codex",
                self.codex_native_records(model="writer-model", effort="low"),
            )
            claude = self.write(
                root,
                "claude",
                self.claude_native_records(model="integration-model", effort="low"),
            )
            state = self.state("run-1", self.CODEX_SESSION_ID)
            state["writers"].append(
                {
                    "owner": self.CLAUDE_AGENT_ID,
                    "final_head": self.HEAD,
                    "workspace_closeout": "clean",
                }
            )
            state["writers"].sort(key=lambda row: row["owner"])
            result = json.loads(
                produce_record(
                    "claude",
                    verifier,
                    state,
                    writer_runtime=["codex", "claude"],
                    writer_native_path=[codex, claude],
                )
            )
            self.assertEqual(
                [row["owner"] for row in result["admitted_writer_rows"]],
                sorted([self.CODEX_SESSION_ID, self.CLAUDE_AGENT_ID]),
            )
            self.assertEqual(result["verifier_resolved_model"], "accepted-model")
            self.assertEqual(result["verifier_resolved_effort"], "high")
            self.assertEqual(validate_record(result), [])
            state_path = root / "state.json"
            state_path.write_text(json.dumps(state))
            status, output, error = self.run_cli(
                [
                    "--runtime",
                    "claude",
                    "--native",
                    str(verifier),
                    "--state",
                    str(state_path),
                    "--writer-runtime",
                    "codex",
                    "--writer-native",
                    str(codex),
                    "--writer-runtime",
                    "claude",
                    "--writer-native",
                    str(claude),
                ]
            )
            self.assertEqual(status, 0, error)
            self.assertEqual(json.loads(output), result)

    def test_duplicate_native_writer_owner_and_unpaired_runtime_refuse(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            verifier = self.write(root, "verifier", self.legacy_claude_records()[:1])
            first = self.write(root, "codex", self.legacy_codex_records())
            second = self.write(root, "claude", self.legacy_claude_records())
            for runtimes, message in (
                (["codex", "claude"], "duplicate native writer owner: writer-a"),
                (["codex"], "must pair exactly"),
            ):
                with (
                    self.subTest(runtimes=runtimes),
                    self.assertRaisesRegex(ProtectedAdmissionError, message),
                ):
                    produce_record(
                        "claude",
                        verifier,
                        self.state("run-1"),
                        writer_runtime=runtimes,
                        writer_native_path=[first, second],
                    )

    def test_collected_integration_receipt_and_capture_time_need_no_native_launch(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            history = WriterHistory(root)
            verifier = self.write(root, "verifier", self.legacy_claude_records()[:1])
            writer = self.write(root, "writer", self.legacy_codex_records())
            state = self.state("run-1")
            state.update(
                expected_base=history.report_head, canonical_cwd=str(history.root)
            )
            state["writers"] = [
                {
                    "owner": receipt["owner"],
                    "final_head": receipt["final_head"],
                    "workspace_closeout": "clean",
                    "joined_at": self.WRITER_JOIN,
                    "terminal_receipt": receipt,
                }
                for receipt in (history.receipt(), history.receipt(report=True))
            ]
            result = json.loads(
                produce_record(
                    "claude",
                    verifier,
                    state,
                    writer_runtime="codex",
                    writer_native_path=writer,
                )
            )
            self.assertEqual(
                [row["owner"] for row in result["admitted_writer_rows"]],
                ["writer-a", "writer-report"],
            )
            self.assertEqual(
                result["admitted_writer_rows"][1]["joined_at"], self.WRITER_JOIN
            )
            self.assertEqual(validate_record(result, root=history.root), [])
            # Neither a receipt alone nor a caller's timestamp alone replaces a
            # missing native writer. The pair is the collection's projection.
            for field in ("terminal_receipt", "joined_at"):
                altered = json.loads(json.dumps(state))
                del altered["writers"][1][field]
                with (
                    self.subTest(field=field),
                    self.assertRaisesRegex(
                        ProtectedAdmissionError, "absent from native terminal record"
                    ),
                ):
                    produce_record(
                        "claude",
                        verifier,
                        altered,
                        writer_runtime="codex",
                        writer_native_path=writer,
                    )

    def test_capture_time_cannot_move_a_writer_join_past_admission(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            history = WriterHistory(root)
            native = self.write(root, "native", self.legacy_claude_records())
            state = self.state("run-1")
            state.update(
                expected_base=history.report_head, canonical_cwd=str(history.root)
            )
            state["writers"] = [
                {
                    "owner": receipt["owner"],
                    "final_head": receipt["final_head"],
                    "workspace_closeout": "clean",
                    "joined_at": self.START,
                    "terminal_receipt": receipt,
                }
                for receipt in (history.receipt(), history.receipt(report=True))
            ]
            with self.assertRaisesRegex(
                ProtectedAdmissionError, "joins at or after admission"
            ):
                produce_record("claude", native, state)

    def test_receiptless_writer_head_may_be_an_ancestor_but_not_divergent_or_later(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            history = WriterHistory(root)
            native = self.write(root, "native", self.legacy_claude_records())
            state = self.state("run-1")
            state.update(
                expected_base=history.report_head, canonical_cwd=str(history.root)
            )
            state["writers"][0]["final_head"] = history.base
            result = json.loads(produce_record("claude", native, state))
            self.assertEqual(
                result["admitted_writer_rows"][0]["final_head"], history.base
            )
            for head, base in (
                (history.worker_head, history.report_head),
                (history.report_head, history.base),
            ):
                state["expected_base"] = base
                state["writers"][0]["final_head"] = head
                with (
                    self.subTest(head=head),
                    self.assertRaisesRegex(
                        ProtectedAdmissionError,
                        "writer final HEAD differs from expected/admitted HEAD",
                    ),
                ):
                    produce_record("claude", native, state)

    def test_cross_runtime_handover_produces_one_validating_record(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            verifier = self.write(root, "verifier", self.claude_native_records())
            writer = self.write(
                root,
                "writer",
                self.codex_native_records(model="writer-model", effort="low"),
            )
            state = self.state(self.CLAUDE_AGENT_ID, self.CODEX_SESSION_ID)
            payload = produce_record(
                "claude",
                verifier,
                state,
                writer_runtime="codex",
                writer_native_path=writer,
            )
            record = json.loads(payload)
            self.assertEqual(
                validate_record(
                    record,
                    admitted_head=self.HEAD,
                    full_envelope=self.envelope(self.CLAUDE_AGENT_ID),
                ),
                [],
            )
            receipt = record["direct_launch_receipt"]
            # Verifier coordinates come only from the verifier file.
            self.assertEqual(receipt["accepted_model"], "accepted-model")
            self.assertEqual(receipt["accepted_effort"], "high")
            self.assertEqual(receipt["no_history_run_id"], self.CLAUDE_AGENT_ID)
            self.assertNotIn("writer-model", payload)
            # Writer rows come only from the writer file.
            self.assertEqual(
                record["admitted_writer_rows"],
                [
                    {
                        "final_head": self.HEAD,
                        "joined_at": self.WRITER_JOIN,
                        "owner": self.CODEX_SESSION_ID,
                        "terminal_state": "complete",
                        "workspace_closeout": "clean",
                    }
                ],
            )
            emitted = root / "record.json"
            emitted.write_text(payload, encoding="utf-8")
            status, out, _ = self.run_cli(["--validate", str(emitted)])
            self.assertEqual((status, out.strip()), (0, "valid"))

    def test_reading_a_verifier_coordinate_from_the_writer_file_is_refused(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            # This is the swap the adapter split exists to prevent: a writer's
            # own file standing in as the verifier's launch receipt.  A writer
            # from an earlier launch of the same runtime shares the per-launch
            # identity, so the model is the first equality left to catch it.
            same_runtime = self.write(
                root,
                "writer-same-runtime",
                self.claude_native_records(model="writer-model", effort="low"),
            )
            with self.assertRaises(ProtectedAdmissionError) as raised:
                produce_record(
                    "claude",
                    same_runtime,
                    self.state(self.CLAUDE_AGENT_ID, self.CLAUDE_AGENT_ID),
                    writer_runtime="claude",
                    writer_native_path=same_runtime,
                )
            self.assertEqual(
                str(raised.exception),
                "native model differs from admitted verifier model",
            )
            cross_runtime = self.write(
                root,
                "writer-cross-runtime",
                self.codex_native_records(model="writer-model", effort="low"),
            )
            with self.assertRaises(ProtectedAdmissionError) as raised:
                produce_record(
                    "codex",
                    cross_runtime,
                    self.state(self.CLAUDE_AGENT_ID, self.CODEX_SESSION_ID),
                    writer_runtime="codex",
                    writer_native_path=cross_runtime,
                )
            self.assertEqual(
                str(raised.exception), "native run ID differs from admitted run ID"
            )

    def test_writer_evidence_still_binds_owners_runtimes_and_pairing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            verifier = self.write(root, "verifier", self.claude_native_records())
            writer = self.write(root, "writer", self.codex_native_records())
            state = self.state(self.CLAUDE_AGENT_ID, self.CODEX_SESSION_ID)
            with self.subTest("owner absent from the writer evidence"):
                with self.assertRaises(ProtectedAdmissionError) as raised:
                    produce_record(
                        "claude",
                        verifier,
                        self.state(self.CLAUDE_AGENT_ID, "writer-absent"),
                        writer_runtime="codex",
                        writer_native_path=writer,
                    )
                self.assertEqual(
                    str(raised.exception),
                    "admitted writer is absent from native terminal record",
                )
            with self.subTest("writer runtime without writer evidence"):
                with self.assertRaises(ProtectedAdmissionError) as raised:
                    produce_record("claude", verifier, state, writer_runtime="codex")
                self.assertEqual(
                    str(raised.exception),
                    "writer runtime needs its own writer native record",
                )
            with self.subTest("unsupported writer runtime"):
                with self.assertRaises(ProtectedAdmissionError) as raised:
                    produce_record(
                        "claude",
                        verifier,
                        state,
                        writer_runtime="gemini",
                        writer_native_path=writer,
                    )
                self.assertEqual(
                    str(raised.exception), "unsupported native runtime: gemini"
                )
            with (
                self.subTest("unsupported verifier runtime"),
                self.assertRaises(ProtectedAdmissionError),
            ):
                produce_record("gemini", verifier, state)
            with self.subTest("writer runtime defaults to the verifier runtime"):
                same = self.write(root, "same", self.claude_native_records())
                self.assertEqual(
                    emit_record(
                        "claude",
                        verifier,
                        self.state(self.CLAUDE_AGENT_ID, self.CLAUDE_AGENT_ID),
                        writer_native_path=same,
                    ),
                    produce_record(
                        "claude",
                        verifier,
                        self.state(self.CLAUDE_AGENT_ID, self.CLAUDE_AGENT_ID),
                    ),
                )

    def test_cli_produces_a_cross_runtime_record_and_blocks_on_a_bad_read(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            verifier = self.write(root, "verifier", self.claude_native_records())
            writer = self.write(root, "writer", self.codex_native_records())
            state_path = root / "state.json"
            state_path.write_text(
                json.dumps(self.state(self.CLAUDE_AGENT_ID, self.CODEX_SESSION_ID)),
                encoding="utf-8",
            )
            status, out, err = self.run_cli(
                [
                    "--runtime",
                    "claude",
                    "--native",
                    str(verifier),
                    "--writer-runtime",
                    "codex",
                    "--writer-native",
                    str(writer),
                    "--state",
                    str(state_path),
                ]
            )
            self.assertEqual((status, err), (0, ""))
            self.assertEqual(
                json.loads(out)["direct_launch_receipt"]["admitted_writer_owners"],
                [self.CODEX_SESSION_ID],
            )
            empty = self.write(root, "empty", [])
            status, _, err = self.run_cli(
                [
                    "--runtime",
                    "claude",
                    "--native",
                    str(empty),
                    "--state",
                    str(state_path),
                ]
            )
            self.assertEqual(status, 1)
            self.assertEqual(err.strip(), "BLOCKED: native evidence is empty")

    def protected_payload_fixture(self, directory: Path):
        target = directory / "target"
        target.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=target, check=True)
        subprocess.run(
            ["git", "config", "user.email", "fixture@example.invalid"],
            cwd=target,
            check=True,
        )
        subprocess.run(
            ["git", "config", "user.name", "Fixture"], cwd=target, check=True
        )
        for name in ("guide.md", "implementation-report.md"):
            (target / name).write_text(f"# {name}\n", encoding="utf-8")
        subprocess.run(
            ["git", "add", "--", "guide.md", "implementation-report.md"],
            cwd=target,
            check=True,
        )
        subprocess.run(
            ["git", "-c", "core.hooksPath=/dev/null", "commit", "-qm", "fixture"],
            cwd=target,
            check=True,
        )
        head = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=target,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        request = {
            "schema": context_packet.PROTECTED_REQUEST_SCHEMA,
            "root": str(target),
            "toolkit_root": str(ROOT),
            "expected_base": head,
            "source_paths": ["guide.md", "implementation-report.md"],
            "envelope": {"task_class": "verification"},
            "instruction": "Review after protected admission.",
        }
        _, binding = context_packet.protected_payload(request)
        native = self.write(directory, "native", self.legacy_claude_records())
        state = self.state("run-1")
        state.update(
            expected_base=head,
            canonical_cwd=str(target),
            dispatch_payload_binding=binding,
        )
        state["writers"][0]["final_head"] = head
        return target, native, state, binding

    def test_bound_records_recompute_plaintext_identity_and_keep_legacy_opaque(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target, native, state, binding = self.protected_payload_fixture(root)
            legacy_state = dict(state)
            del legacy_state["dispatch_payload_binding"]
            legacy = json.loads(produce_record("claude", native, legacy_state))
            self.assertEqual(dispatch_binding_status(legacy), "legacy-native-opaque")
            self.assertEqual(validate_record(legacy, root=target), [])

            payload = produce_record("claude", native, state)
            record = json.loads(payload)
            self.assertEqual(dispatch_binding_status(record), "plaintext-bound")
            self.assertEqual(record["dispatch_payload_binding"], binding)
            self.assertEqual(validate_record(record, root=target), [])
            self.assertEqual(validate_record_bytes(payload, root=target), [])
            record["dispatch_payload_binding"]["native_message"] = "plaintext"
            self.assertIn(
                "runtime-native message must remain opaque",
                validate_record(record, root=target),
            )

    def test_launch_record_binding_is_required_and_revalidated_by_the_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target, native, state, binding = self.protected_payload_fixture(root)
            del state["dispatch_payload_binding"]
            state_path = root / "state.json"
            state_path.write_text(json.dumps(state), encoding="utf-8")
            calls = root / "calls.json"
            calls.write_text("[]\n", encoding="utf-8")
            call = {
                "provenance": "verification",
                "dispatch_payload_binding": binding,
            }
            with patch("tools.round_evidence.read_calls", return_value=[call]):
                status, out, err = self.run_cli(
                    [
                        "--runtime",
                        "claude",
                        "--native",
                        str(native),
                        "--state",
                        str(state_path),
                        "--dispatch-calls",
                        str(calls),
                    ]
                )
            self.assertEqual((status, err), (0, ""))
            record_path = root / "record.json"
            record_path.write_text(out, encoding="utf-8")
            status, output, err = self.run_cli(
                ["--validate", str(record_path), "--root", str(target)]
            )
            self.assertEqual((status, output, err), (0, "valid\n", ""))

            with patch(
                "tools.round_evidence.read_calls",
                return_value=[{"provenance": "verification"}],
            ):
                status, _, err = self.run_cli(
                    [
                        "--runtime",
                        "claude",
                        "--native",
                        str(native),
                        "--state",
                        str(state_path),
                        "--dispatch-calls",
                        str(calls),
                    ]
                )
            self.assertEqual(status, 1)
            self.assertIn("has no dispatch payload binding", err)

    def test_the_launch_context_names_the_dispatch_calls_the_cli_binds(self):
        # 16.12.11: the verifier ran impl-verify's documented command, which has
        # --launch-context but no --dispatch-calls, and emitted a v1 record the
        # staged reader refuses. The launch context already names the calls file.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target, native, state, binding = self.protected_payload_fixture(root)
            del state["dispatch_payload_binding"]
            state_path = root / "state.json"
            state_path.write_text(json.dumps(state), encoding="utf-8")
            calls = root / "dispatch-calls.json"
            call = {"provenance": "verification", "dispatch_payload_binding": binding}
            for envelope, schema in (
                ({"dispatch_calls": str(calls)}, "direct-protected-admission-v2"),
                ({}, "direct-protected-admission-v1"),
            ):
                context = root / "launch-context.json"
                context.write_text(
                    json.dumps({"protected_dispatch": {"envelope": envelope}}),
                    encoding="utf-8",
                )
                with patch(
                    "tools.round_evidence.read_calls", return_value=[call]
                ) as read:
                    status, out, err = self.run_cli(
                        [
                            "--runtime",
                            "claude",
                            "--native",
                            str(native),
                            "--state",
                            str(state_path),
                            "--launch-context",
                            str(context),
                        ]
                    )
                self.assertEqual((status, err), (0, ""))
                self.assertEqual(json.loads(out)["schema"], schema)
                if envelope:
                    self.assertEqual(read.call_args.args[0], calls)
                    self.assertEqual(
                        json.loads(out)["dispatch_payload_binding"], binding
                    )
                else:
                    read.assert_not_called()

    # ------------------------------------------------------------------
    # refusals that must survive the widening
    # ------------------------------------------------------------------

    def test_native_changes_and_caller_receipts_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for runtime, builder, owner, run_id in self.shapes():
                with self.subTest(shape=builder):
                    path = self.write(root, builder, getattr(self, builder)())
                    state = self.state(run_id, owner)
                    for injected in ("direct_launch_receipt", "record"):
                        with self.assertRaises(ProtectedAdmissionError):
                            produce_record(runtime, path, {**state, injected: {}})
                    changed = self.write(
                        root,
                        f"{builder}-changed",
                        getattr(self, builder)(model="prior-model"),
                    )
                    with self.assertRaises(ProtectedAdmissionError):
                        produce_record(runtime, changed, state)

                    record = json.loads(produce_record(runtime, path, state))
                    for key, value in (
                        ("verifier_resolved_model", "prior-model"),
                        ("verifier_resolved_effort", "low"),
                        ("admission_started_at", "2026-08-30T10:01:00Z"),
                    ):
                        mutated = dict(record)
                        mutated[key] = value
                        self.assertTrue(
                            validate_record(
                                mutated,
                                admitted_head=self.HEAD,
                                full_envelope=self.envelope(run_id),
                            ),
                            key,
                        )

                    nested = json.loads(produce_record(runtime, path, state))
                    receipt = nested["direct_launch_receipt"]
                    assert isinstance(receipt, dict)
                    receipt["no_history_run_id"] = "old-run"
                    self.assertTrue(
                        validate_record(
                            nested,
                            admitted_head=self.HEAD,
                            full_envelope=self.envelope(run_id),
                        )
                    )
                    for key, value in (
                        ("owner", "writer-other"),
                        ("terminal_state", "live"),
                        ("final_head", "b" * 40),
                        ("joined_at", self.START),
                    ):
                        mutated = json.loads(produce_record(runtime, path, state))
                        assert isinstance(mutated["admitted_writer_rows"], list)
                        mutated["admitted_writer_rows"][0][key] = value
                        self.assertTrue(
                            validate_record(
                                mutated,
                                admitted_head=self.HEAD,
                                full_envelope=self.envelope(run_id),
                            ),
                            key,
                        )
                    extra = json.loads(produce_record(runtime, path, state))
                    extra["unexpected"] = True
                    self.assertTrue(
                        validate_record(
                            extra,
                            admitted_head=self.HEAD,
                            full_envelope=self.envelope(run_id),
                        )
                    )


class CommittedReportAdmissionTests(unittest.TestCase):
    """A persisted admission stays readable where its writer heads never travel.

    ``PrunedWriterHistory`` commits a valid admission in a report, then drops
    the writer commits exactly as a fresh clone lacks them. The committed-report
    context — established by Git, never asserted — reads those writers as
    recorded; every other check still runs, and an unestablished claim is the
    strict default.
    """

    UNREADABLE = "writer 'writer-a' provenance commit is unreadable"

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.history = PrunedWriterHistory(Path(temporary.name))

    def validate(
        self, record: object, committed: CommittedReport | None = None
    ) -> list[str]:
        return validate_record(
            record,
            admitted_head=self.history.admitted_head,
            root=self.history.root,
            committed=committed,
        )

    def test_before_pruning_the_fresh_strict_path_still_admits(self) -> None:
        history = self.history
        self.assertTrue(all(map(history.reachable, history.writer_heads.values())))
        self.assertEqual(self.validate(history.record), [])
        self.assertEqual(self.validate(history.record, history.report), [])

    def test_a_pruned_writer_is_unreadable_strictly_and_recorded_when_committed(
        self,
    ) -> None:
        history = self.history
        history.prune()
        self.assertEqual(
            [history.reachable(head) for head in history.writer_heads.values()],
            [False, False],
        )
        self.assertEqual(self.validate(history.record), [self.UNREADABLE])
        self.assertEqual(self.validate(history.record, history.report), [])
        payload = canonical_json(history.record) + "\n"
        self.assertEqual(
            validate_record_bytes(
                payload,
                admitted_head=history.admitted_head,
                root=history.root,
                committed=history.report,
            ),
            [],
        )

    def test_an_unestablished_claim_is_validated_strictly_and_says_why(self) -> None:
        history = self.history
        history.prune()
        record, data = history.record, history.report.data
        rewritten = history.commit_report(
            "docs/impl-guides/rewritten-verify-report-20260101-0300.md", record
        )
        (history.root / rewritten.path).write_bytes(rewritten.data + b"\nedit\n")
        history.commit("rewrite at the same path")
        copied = history.commit_report(
            "docs/impl-guides/copied-verify-report-20260101-0400.md", record
        )
        copy = "docs/audits/copy-verify-report-20260101-0400.md"
        (history.root / copy).parent.mkdir(parents=True, exist_ok=True)
        (history.root / copy).write_bytes(copied.data)
        history.commit("copy")
        moved = history.commit_report(
            "docs/impl-guides/moved-verify-report-20260101-0500.md", record
        )
        destination = "docs/impl-guides/renamed-verify-report-20260101-0500.md"
        history.git("mv", moved.path, destination)
        history.commit("move")
        other = history.commit_report(
            "docs/impl-guides/other-verify-report-20260101-0600.md",
            history.variant("writer-a", cards=["IMPL-9"]),
        )
        head = history.git("rev-parse", "HEAD")
        copied_twice = (
            "its blob occurs outside the commit that added it (a rewrite, copy or move)"
        )
        for label, claim, reason in (
            (
                "bytes edited but not committed",
                CommittedReport(history.REPORT, data + b"\nedit\n"),
                f"{history.REPORT}: the parsed bytes are not the blob committed at {head}",
            ),
            (
                "rewritten and committed at the same path",
                CommittedReport(rewritten.path, rewritten.data + b"\nedit\n"),
                f"{rewritten.path} changed after the commit that added it",
            ),
            (
                "copied to a new path",
                CommittedReport(copy, copied.data),
                f"{copy}: {copied_twice}",
            ),
            (
                "moved to a new path",
                CommittedReport(destination, moved.data),
                f"{destination}: {copied_twice}",
            ),
            (
                "another report's bytes",
                other,
                f"{other.path} does not carry this record's canonical JSON",
            ),
            (
                "the wrong commit",
                CommittedReport(history.REPORT, data, at=history.admitted_head),
                f"{history.REPORT} is not one regular blob at {history.admitted_head}",
            ),
            (
                "the wrong path",
                CommittedReport("docs/impl-guides/absent-verify-report.md", data),
                f"docs/impl-guides/absent-verify-report.md is not one regular blob at {head}",
            ),
        ):
            with self.subTest(label):
                self.assertEqual(
                    self.validate(record, claim),
                    [
                        f"{self.UNREADABLE}; committed-report context not "
                        f"established: {reason}"
                    ],
                )

    def test_every_other_defect_survives_the_committed_context(self) -> None:
        history = self.history
        history.prune()
        integration = history.INTEGRATION
        for label, record, expected in (
            (
                "expected base not an ancestor of the admitted head",
                history.variant("writer-a", expected_base=history.report_commit),
                ["writer 'writer-a' provenance HEAD is unreachable from expected base"],
            ),
            (
                "path list edited away from the admitted union",
                history.variant(
                    "writer-a", actual_changed_paths=["a.txt", "extra.txt"]
                ),
                [
                    "admitted tree changed paths differ from terminal writer union: "
                    "only in the admitted tree (0): none; "
                    "only in the writer union (1): extra.txt"
                ],
            ),
            (
                "a reachable writer head is re-read",
                history.variant(
                    integration, actual_changed_paths=["a.txt", "integration.txt"]
                ),
                [
                    f"writer {integration!r} provenance changed paths differ from "
                    "terminal commit"
                ],
            ),
            (
                "bad schema",
                history.variant("writer-a", schema="worker-terminal-receipt-v0"),
                ["writer 'writer-a' terminal receipt schema is missing"],
            ),
            (
                "bad terminal state",
                history.variant("writer-a", terminal_state="running"),
                [
                    "admitted writer is not terminal",
                    "writer 'writer-a' terminal receipt is not closed cleanly; "
                    "writer 'writer-a' terminal receipt collector status is "
                    "inconsistent",
                ],
            ),
            (
                "inconsistent collector status",
                history.variant("writer-a", collector_status="bounded-shutdown"),
                ["writer 'writer-a' terminal receipt collector status is inconsistent"],
            ),
            (
                "cards not a list",
                history.variant("writer-a", cards="IMPL-1"),
                ["writer 'writer-a' cards must be a list of non-empty strings"],
            ),
        ):
            with self.subTest(label):
                slug = label.replace(" ", "-")
                claim = history.commit_report(
                    f"docs/impl-guides/{slug}-verify-report-20260101-0700.md", record
                )
                self.assertEqual(
                    committed_report_errors(history.root, claim),
                    (history.git("rev-parse", "HEAD"), []),
                )
                self.assertEqual(self.validate(record, claim), expected)


class CapturedNativeRecordTests(unittest.TestCase):
    """Measure both adapters against records a runtime actually emitted.

    Every other fixture in this module is a dict literal typed in a test body,
    so it can only ever assert the shape its author already believed.  The two
    files read here were captured on this host on 2026-09-02 -- a Claude Code
    sub-agent transcript and a Codex rollout -- and redacted to the structural
    keys the adapters read: every message text body, tool result and filesystem
    path is gone, and nothing was added.  The producer was run end to end
    against the unredacted originals in the same session.
    """

    FIXTURES = Path(__file__).resolve().parent / "fixtures" / "protected-runtime-record"
    CLAUDE_NATIVE = FIXTURES / "claude-subagent-transcript.jsonl"
    CODEX_NATIVE = FIXTURES / "codex-rollout.jsonl"

    HEAD = "b" * 40
    EFFORT = "xhigh"
    CLAUDE_AGENT_ID = "a866eb2d5045ef0b9"
    CLAUDE_SESSION_ID = "06484282-62cb-47cc-91ef-23d807bb2592"
    CLAUDE_MODEL = "claude-sonnet-5"
    CLAUDE_JOINED = "2026-08-17T20:50:18.367Z"
    CLAUDE_ISSUED = "2026-08-17T20:50:21.100Z"
    CODEX_SESSION_ID = "01a061a4-bf96-7a21-a18e-71619100210a"
    CODEX_MODEL = "gpt-5.6-luna"
    CODEX_JOINED = "2026-09-02T10:23:03.302Z"
    CODEX_ISSUED = "2026-09-02T10:23:04.960Z"

    def records(self, path: Path) -> list[dict[str, Any]]:
        return [
            json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]

    def state(
        self, *, model: str, started: str, run_id: str, owner: str
    ) -> dict[str, Any]:
        return {
            "admission_started_at": started,
            "expected_base": self.HEAD,
            "execution_owner": "execution:worker",
            "verdict_owner": "verdict:verifier",
            "verifier_resolved_model": model,
            "verifier_resolved_effort": self.EFFORT,
            "no_history_run_id": run_id,
            "writers": [
                {
                    "owner": owner,
                    "final_head": self.HEAD,
                    "workspace_closeout": "clean",
                }
            ],
        }

    def envelope(self, *, model: str, run_id: str) -> dict[str, str]:
        return {
            "resolved_model": model,
            "resolved_effort": self.EFFORT,
            "expected_base": self.HEAD,
            "no_history_run_id": run_id,
            "execution_owner": "execution:worker",
            "verdict_owner": "verdict:verifier",
        }

    def run_cli(self, argv: list[str]) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            status = _cli(argv)
        return status, out.getvalue(), err.getvalue()

    def test_captured_claude_transcript_yields_agent_id_not_parent_session(
        self,
    ) -> None:
        records = self.records(self.CLAUDE_NATIVE)
        # A fixture whose two identities agree cannot demonstrate the precedence.
        self.assertNotEqual(self.CLAUDE_AGENT_ID, self.CLAUDE_SESSION_ID)
        self.assertEqual(
            {str(record["type"]) for record in records},
            {"assistant", "attachment", "user"},
        )
        self.assertTrue(
            all(
                record.get("agentId") == self.CLAUDE_AGENT_ID
                and record.get("sessionId") == self.CLAUDE_SESSION_ID
                for record in records
            )
        )
        # No record states a run ID outright, so ``agentId`` is what is read.
        self.assertTrue(
            all("runId" not in record and "run_id" not in record for record in records)
        )
        native = ClaudeNativeRecordAdapter().read(self.CLAUDE_NATIVE)
        self.assertEqual(native["no_history_run_id"], self.CLAUDE_AGENT_ID)
        self.assertEqual(native["accepted_model"], self.CLAUDE_MODEL)
        self.assertEqual(native["accepted_effort"], self.EFFORT)
        self.assertEqual(native["issued_at"], self.CLAUDE_ISSUED)
        self.assertEqual(
            native["writers"],
            [
                {
                    "joined_at": self.CLAUDE_JOINED,
                    "owner": self.CLAUDE_AGENT_ID,
                    "terminal_state": "complete",
                }
            ],
        )
        state = self.state(
            model=self.CLAUDE_MODEL,
            started=self.CLAUDE_ISSUED,
            run_id=self.CLAUDE_AGENT_ID,
            owner=self.CLAUDE_AGENT_ID,
        )
        # The capture predates the 15.4.0 judgment floor: its `claude-sonnet-5` pair is
        # a retained historical owner, so reading its shape lifts the floor that only
        # a new production applies. Validating the record never applies it.
        with patch("tools.protected_runtime_record._require_claude_judgment_floor"):
            record = json.loads(produce_record("claude", self.CLAUDE_NATIVE, state))
        self.assertEqual(
            validate_record(
                record,
                admitted_head=self.HEAD,
                full_envelope=self.envelope(
                    model=self.CLAUDE_MODEL, run_id=self.CLAUDE_AGENT_ID
                ),
            ),
            [],
        )
        self.assertEqual(
            record["direct_launch_receipt"]["no_history_run_id"], self.CLAUDE_AGENT_ID
        )

    def test_a_new_admission_from_the_captured_sonnet_transcript_is_refused(
        self,
    ) -> None:
        state = self.state(
            model=self.CLAUDE_MODEL,
            started=self.CLAUDE_ISSUED,
            run_id=self.CLAUDE_AGENT_ID,
            owner=self.CLAUDE_AGENT_ID,
        )
        with self.assertRaises(ProtectedAdmissionError) as refusal:
            produce_record("claude", self.CLAUDE_NATIVE, state)
        self.assertEqual(
            str(refusal.exception).partition(": expected one of")[0],
            f"native verifier pair {self.CLAUDE_MODEL}/{self.EFFORT} is below the "
            "protected judgment floor standard/promoted",
        )

    def test_captured_claude_transcript_cut_at_a_tool_use_reads_blocked(self) -> None:
        records = self.records(self.CLAUDE_NATIVE)
        cut = next(
            index
            for index, record in enumerate(records)
            if record["type"] == "assistant"
            and record["message"]["stop_reason"] == "tool_use"
        )
        # The capture really does carry a mid-transcript ``tool_use`` tail, so
        # this is the shape an interrupted sub-agent leaves behind.
        self.assertGreater(cut, 0)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cut.jsonl"
            path.write_text(
                "".join(json.dumps(record) + "\n" for record in records[: cut + 1]),
                encoding="utf-8",
            )
            native = ClaudeNativeRecordAdapter().read(path)
            self.assertEqual(native["accepted_model"], self.CLAUDE_MODEL)
            self.assertEqual(
                native["writers"],
                [
                    {
                        "joined_at": self.CLAUDE_JOINED,
                        "owner": self.CLAUDE_AGENT_ID,
                        "terminal_state": "blocked",
                    }
                ],
            )
            # This capture never pairs a ``text`` block with ``tool_use``, so
            # the block type alone would read the tail as returned.  Deriving
            # that pairing from the captured final record is what isolates the
            # ``stop_reason`` half of the rule.
            self.assertEqual(
                [block["type"] for block in records[-1]["message"]["content"]], ["text"]
            )
            paired = records[:-1] + [
                {
                    **records[-1],
                    "message": {**records[-1]["message"], "stop_reason": "tool_use"},
                }
            ]
            interrupted = Path(directory) / "interrupted.jsonl"
            interrupted.write_text(
                "".join(json.dumps(record) + "\n" for record in paired),
                encoding="utf-8",
            )
            self.assertEqual(
                ClaudeNativeRecordAdapter().read(interrupted)["writers"][0][
                    "terminal_state"
                ],
                "blocked",
            )

    def test_captured_codex_rollout_reads_model_and_effort_from_payload(self) -> None:
        records = self.records(self.CODEX_NATIVE)
        # Nothing outside ``payload`` states either coordinate, so a reader
        # narrowed back to the top level or to ``message``/``session_meta``/
        # ``turn_context`` sub-objects finds neither.
        self.assertTrue(
            all(
                "model" not in record
                and "effort" not in record
                and not {"message", "session_meta", "turn_context"} & set(record)
                for record in records
            )
        )
        self.assertIn(
            self.CODEX_MODEL,
            [
                record["payload"]["collaboration_mode"]["settings"]["model"]
                for record in records
                if record["type"] == "turn_context"
            ],
        )
        native = CodexNativeRecordAdapter().read(self.CODEX_NATIVE)
        self.assertEqual(native["accepted_model"], self.CODEX_MODEL)
        self.assertEqual(native["accepted_effort"], self.EFFORT)
        self.assertEqual(native["no_history_run_id"], self.CODEX_SESSION_ID)
        self.assertEqual(native["issued_at"], self.CODEX_ISSUED)
        self.assertEqual(
            native["writers"],
            [
                {
                    "joined_at": self.CODEX_JOINED,
                    "owner": self.CODEX_SESSION_ID,
                    "terminal_state": "complete",
                }
            ],
        )
        state = self.state(
            model=self.CODEX_MODEL,
            started=self.CODEX_ISSUED,
            run_id=self.CODEX_SESSION_ID,
            owner=self.CODEX_SESSION_ID,
        )
        payload = produce_record("codex", self.CODEX_NATIVE, state)
        record = json.loads(payload)
        self.assertEqual(canonical_json(record) + "\n", payload)
        self.assertEqual(
            validate_record(
                record,
                admitted_head=self.HEAD,
                full_envelope=self.envelope(
                    model=self.CODEX_MODEL, run_id=self.CODEX_SESSION_ID
                ),
            ),
            [],
        )

    def test_captured_fixtures_carry_no_text_tool_output_or_filesystem_path(
        self,
    ) -> None:
        forbidden = {
            "attachment",
            "base_instructions",
            "content",
            "cwd",
            "encrypted_content",
            "git",
            "gitBranch",
            "input",
            "last_agent_message",
            "output",
            "summary",
            "text",
            "workspace_roots",
        }

        def strings(value: object, key: str | None = None) -> list[str]:
            if isinstance(value, Mapping):
                found: list[str] = []
                for name, child in value.items():
                    # ``message.content`` survives as a list of block-type
                    # markers, which is the only shape the adapter reads.
                    if name in forbidden and (name, key) != ("content", "message"):
                        self.fail(f"redaction kept a content key: {name}")
                    found.extend(strings(child, str(name)))
                return found
            if isinstance(value, list):
                return [text for item in value for text in strings(item, key)]
            return [value] if isinstance(value, str) else []

        for path in (self.CLAUDE_NATIVE, self.CODEX_NATIVE):
            with self.subTest(fixture=path.name):
                records = self.records(path)
                texts = strings(records)
                self.assertTrue(texts)
                # No filesystem path can survive when no string holds a
                # separator at all, which is also what forbids prose.
                self.assertEqual([text for text in texts if "/" in text], [])
                for record in records:
                    message = record.get("message")
                    if isinstance(message, Mapping):
                        self.assertEqual(
                            [sorted(block) for block in message.get("content", [])],
                            [["type"] for _ in message.get("content", [])],
                        )

    def test_cli_hands_the_captured_fixtures_across_runtimes_and_blocks_on_a_gap(
        self,
    ) -> None:
        # The CLI is new production, so the captured `gpt-5.6-luna/xhigh` owner is
        # refused beside a catalogue; the handover succeeds with the same rollout's
        # coordinates rewritten to the pair the floor names.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            catalogue = root / "models.json"
            catalogue.write_text(json.dumps(model_catalogue_fixture()))
            context = root / "context.json"
            context.write_text(
                json.dumps({"catalogue": str(catalogue), "execution_runtime": "codex"})
            )
            astra = root / "codex-astra.jsonl"
            captured = self.records(self.CODEX_NATIVE)
            for line in captured:
                if line["type"] == "turn_context":
                    payload = line["payload"]
                    settings = payload["collaboration_mode"]["settings"]
                    payload["model"] = settings["model"] = "gpt-6.3-astra"
                    payload["effort"] = settings["reasoning_effort"] = "xhigh"
            astra.write_text(
                "".join(json.dumps(line) + "\n" for line in captured),
                encoding="utf-8",
            )
            state_path = root / "state.json"

            def argv_for(native: Path, model: str, effort: str) -> list[str]:
                state = self.state(
                    model=model,
                    started=self.CODEX_ISSUED,
                    run_id=self.CODEX_SESSION_ID,
                    owner=self.CLAUDE_AGENT_ID,
                )
                state["verifier_resolved_effort"] = effort
                state_path.write_text(json.dumps(state), encoding="utf-8")
                return [
                    "--runtime",
                    "codex",
                    "--native",
                    str(native),
                    "--writer-runtime",
                    "claude",
                    "--writer-native",
                    str(self.CLAUDE_NATIVE),
                    "--state",
                    str(state_path),
                    "--launch-context",
                    str(context),
                ]

            status, _, err = self.run_cli(
                argv_for(self.CODEX_NATIVE, self.CODEX_MODEL, self.EFFORT)
            )
            self.assertEqual(
                (status, err.strip()),
                (
                    1,
                    f"BLOCKED: native verifier pair {self.CODEX_MODEL}/{self.EFFORT} "
                    "is below the protected judgment floor high/default: expected "
                    "one of gpt-6.3-astra/high, gpt-6.3-astra/xhigh",
                ),
            )
            argv = argv_for(astra, "gpt-6.3-astra", "xhigh")
            status, out, err = self.run_cli(argv)
            self.assertEqual((status, err), (0, ""))
            record = json.loads(out)
            self.assertEqual(
                record["direct_launch_receipt"]["admitted_writer_owners"],
                [self.CLAUDE_AGENT_ID],
            )
            self.assertEqual(
                record["admitted_writer_rows"][0]["joined_at"], self.CLAUDE_JOINED
            )
            self.assertEqual(record["verifier_resolved_model"], "gpt-6.3-astra")
            gaps = (
                (
                    "--native",
                    "codex-without-turn-context",
                    [
                        line
                        for line in self.records(self.CODEX_NATIVE)
                        if line["type"] != "turn_context"
                    ],
                    "BLOCKED: Codex native record is missing accepted_model",
                ),
                (
                    "--writer-native",
                    "claude-without-agent-id",
                    [
                        {key: value for key, value in line.items() if key != "agentId"}
                        for line in self.records(self.CLAUDE_NATIVE)
                    ],
                    "BLOCKED: Claude native record is missing writer_terminal_evidence",
                ),
            )
            for flag, name, lines, expected in gaps:
                with self.subTest(missing=name):
                    stripped = root / f"{name}.jsonl"
                    stripped.write_text(
                        "".join(json.dumps(line) + "\n" for line in lines),
                        encoding="utf-8",
                    )
                    mutated = list(argv)
                    mutated[mutated.index(flag) + 1] = str(stripped)
                    status, _, err = self.run_cli(mutated)
                    self.assertEqual(status, 1)
                    self.assertEqual(err.strip(), expected)


class LaunchCoordinateReadingTests(unittest.TestCase):
    """The reading route beside the admission route, and its one parser.

    ``read`` and ``read_verifier`` refuse a record on its first missing
    coordinate, which is right for admission and wrong for a reader that has to
    be able to say *this record carries a model and no effort*.  These
    assertions pin the difference, and pin that the reader still descends
    through the same adapter rather than a second parser of the same format.
    """

    def write(self, directory: Path, records: list[Mapping[str, Any]]) -> Path:
        path = directory / "native.jsonl"
        path.write_text(
            "".join(json.dumps(record) + "\n" for record in records), encoding="utf-8"
        )
        return path

    def records(self, *, effort: bool) -> list[Mapping[str, Any]]:
        assistant: dict[str, Any] = {
            "type": "assistant",
            "agentId": "reading-fixture",
            "timestamp": "2026-08-30T10:00:00Z",
            "message": {"role": "assistant", "model": "accepted-model"},
        }
        if effort:
            assistant["effort"] = "accepted-effort"
        return [assistant]

    def test_a_record_missing_effort_reads_as_a_model_and_no_effort(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = self.write(Path(directory), self.records(effort=False))
            launch = read_launch_coordinates("claude", path)
            self.assertEqual(launch["accepted_model"], "accepted-model")
            self.assertIsNone(launch["accepted_effort"])
            with self.assertRaises(ProtectedAdmissionError) as raised:
                ClaudeNativeRecordAdapter().read_verifier(path)
            self.assertIn("accepted_effort", str(raised.exception))

    def test_a_complete_record_reads_both_coordinates(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = self.write(Path(directory), self.records(effort=True))
            launch = read_launch_coordinates("claude", path)
            self.assertEqual(launch["accepted_model"], "accepted-model")
            self.assertEqual(launch["accepted_effort"], "accepted-effort")
            self.assertEqual(launch["issued_at"], "2026-08-30T10:00:00Z")

    def test_an_unreadable_record_still_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "native.jsonl"
            path.write_text("not json\n", encoding="utf-8")
            with self.assertRaises(ProtectedAdmissionError):
                read_launch_coordinates("claude", path)

    def test_an_unsupported_runtime_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = self.write(Path(directory), self.records(effort=True))
            with self.assertRaises(ProtectedAdmissionError) as raised:
                read_launch_coordinates("nothing-registered", path)
            self.assertIn("unsupported native runtime", str(raised.exception))

    def test_the_registered_runtimes_are_read_from_the_registry(self) -> None:
        self.assertEqual(native_runtimes(), tuple(sorted(ADAPTERS)))


class NativeEvidenceShapeTests(unittest.TestCase):
    def test_native_evidence_nested_too_deeply_is_malformed_not_a_crash(self) -> None:
        from tools.protected_runtime_record import ProtectedAdmissionError, _records

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "record.jsonl"
            path.write_bytes(b"[" * 200000 + b"]" * 200000 + b"\n")
            with self.assertRaises(ProtectedAdmissionError) as raised:
                _records(path)
        self.assertEqual(
            str(raised.exception), "native evidence contains malformed JSON"
        )

    def test_a_raw_line_separator_inside_a_string_stays_in_its_record(self) -> None:
        from tools.protected_runtime_record import _records

        rows = [
            {"type": "user", "text": "split\u2028here\u2029too"},
            {"type": "assistant"},
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "record.jsonl"
            path.write_text(
                "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
                encoding="utf-8",
            )
            self.assertEqual([dict(row) for row in _records(path)], rows)


if __name__ == "__main__":
    unittest.main()
