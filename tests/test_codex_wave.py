"""Exercise the wave launcher's shared reading, preparation, and concurrent wire."""

from __future__ import annotations

import base64
import hashlib
import io
import json
import os
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import unittest
from collections.abc import Mapping, Sequence
from contextlib import redirect_stderr, redirect_stdout, suppress
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

from tests import test_wave_driver as wave_tests
from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tests.test_launch_preconditions import (
    FIXTURE_GUIDE as ADMISSION_GUIDE,
    launch_fixture,
    model_catalogue_fixture,
)
from tests.test_round_evidence import (
    CAPABILITY_FLOOR_CLAUSES,
    capability_floor_defect,
    runtime_contract_text,
)
from tools import (
    codex_wave as subject,
    context_packet,
    launch_preconditions,
    round_evidence,
    tier_honouring,
    wave_driver,
)
from tools.protected_runtime_record import ADAPTERS
from tools.refusal_route import next_step


def setUpModule() -> None:
    # The gate may itself run under Claude Code; these fixtures model a Codex host,
    # and `test_workflow_codex` asserts the undeclared Claude Code host's refusal.
    environment = patch.dict(os.environ)
    environment.start()
    unittest.addModuleCleanup(environment.stop)
    os.environ.pop("CLAUDECODE", None)


# `sun_path` is 104 bytes and holds exactly the bytes handed to bind()/connect(), never
# the path they resolve to. `WaveFixture` changes into its own temporary root, so this
# one-byte relative name is what the kernel measures and the fixture fits under every
# temporary root — including the managed probe's contained one, about 213 B here, where
# an absolute path under the fixture root does not (`…-2320.md#IV-02`).
SOCKET_NAME = "s"

# IMPL-9: the wave's own integration record has to be a shape the toolkit's lifecycle
# classifier (`references/finding_guard.py::_classify_lifecycle`) actually derives a role
# for — a real implementation report over this fixture's own `IMPL-1` and `IMPL-2` cards
# — never the bare `# round record` blob that only ever passed because
# `tools/round_evidence.py::INTEGRATION_BOUNDARY` admits any name under
# `docs/impl-guides/` regardless of what the artifact is (`…-2330.md#OP-07`). The path and
# body are literal string constants at both write sites below (never a variable
# reference) because the finding's own `Read how` pairs a committed record's path to the
# nearest preceding `write_text` string constant by AST inspection — a variable would be
# invisible to that reading and silently defeat the very check this repair adds.
INTEGRATION_RECORD_PATH = "docs/impl-guides/report-impl-report-20260802-2330.md"


def git(root: Path, *arguments: str) -> str:
    result = subprocess.run(
        ["git", *arguments],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def repository_fixture(directory: Path) -> tuple[Path, Path, str]:
    root = directory / "repository"
    root.mkdir()
    git(root, "init", "--quiet")
    git(root, "config", "user.email", "fixture@example.com")
    git(root, "config", "user.name", "Fixture")
    for name in ("a.py", "b.py", "c.py"):
        (root / name).write_text(f"# {name}\n", encoding="utf-8")
    guide = root / "docs/impl-guides/guide.md"
    guide.parent.mkdir(parents=True)
    guide.write_text(
        "**Start profile:** default\n\n"
        + "".join(
            f"### IMPL-{i}: Card {i}\n\n#### Scope\n- Files: `{name}.py`\n\n"
            for i, name in enumerate(("a", "b", "c"), 1)
        )
        + "## Execution plan\n\n"
        "### Guide execution wave 1 (parallel)\n"
        "- **Agent 1 — Workstream A: first** — IMPL-1 — files: `a.py` — "
        "complexity: L — reasoning: high\n"
        "- **Agent 2 — Workstream B: second** — IMPL-2 — files: `b.py` — "
        "complexity: M — reasoning: economy\n\n"
        "### Guide execution wave 2 (sequential)\n"
        "- **Agent 3 — Workstream C: third** — IMPL-3 — files: `c.py` — "
        "complexity: S — reasoning: standard\n",
        encoding="utf-8",
    )
    (root / "docs/cycle-state").mkdir(parents=True)
    (root / "docs/cycle-state/execution.md").write_text(
        "# Execution\n\nSource guide: `docs/impl-guides/guide.md`\n"
    )
    git(root, "add", ".")
    git(root, "commit", "--quiet", "-m", "fixture")
    return root, guide, git(root, "rev-parse", "HEAD")


def complete_wave(
    prepared: subject.PreparedWave, **_kwargs: Any
) -> tuple[dict[str, str], ...]:
    """A socket-free terminal result after a test reaches the agent launch."""

    return tuple({"terminal_state": "complete"} for _agent in prepared.agents)


class CatalogueClient:
    def __init__(self) -> None:
        self.requests: list[tuple[str, Mapping[str, Any]]] = []

    def request(self, method: str, params: Mapping[str, Any]) -> Mapping[str, Any]:
        self.requests.append((method, params))
        rows = model_catalogue_fixture()["data"]
        assert isinstance(rows, list)
        if not params:
            return {"data": rows[:3], "nextCursor": "page-2"}
        return {"data": rows[3:], "nextCursor": None}


class WaveFixture:
    def __init__(self, case: unittest.TestCase) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="cw-")
        case.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name).resolve()
        # Restored before the root is removed: `addCleanup` runs last-in-first-out, so a
        # failing test cannot leave the process inside a deleted directory.
        previous = Path.cwd()
        os.chdir(self.directory)
        case.addCleanup(os.chdir, previous)
        self.root, self.guide, self.base = repository_fixture(self.directory)
        codex_home = self.directory / "codex-home"
        self.binary, _context = launch_fixture(codex_home)
        environment = patch.dict(
            os.environ,
            {"CODEX_HOME": str(codex_home), "PLUMBRULE_CODEX_BINARY": str(self.binary)},
        )
        environment.start()
        case.addCleanup(environment.stop)
        self.records = self.directory / "records"
        self.worktrees = self.directory / "worktrees"
        self.dispatch_serial = 0
        self.refresh_prompts()

    def budget(
        self,
        feedback: str = "initial",
        *,
        wave: int = 1,
        cards: Sequence[str] | None = None,
    ) -> dict[str, object]:
        """A launch request whose reservation is committed when the budget admits it.

        The reservation is a commit before the wave base, so the base moves to it
        and every brief already written names that new base.
        """
        self.dispatch_serial += 1
        request: dict[str, object] = {
            "record": "docs/cycle-state/execution.md",
            "feedback": feedback,
            "kind": "planned",
            "cycle": 0,
            "dispatch": f"fixture-batch-{self.dispatch_serial}",
        }
        from tools import inner_redispatch

        agents = wave_driver.read_wave_agents(self.guide.read_text(), wave, cards)
        try:
            inner_redispatch.admit(
                root=self.root,
                guide=self.guide,
                wave=wave,
                agents=[agent.plan.name for agent in agents],
                request=request,
            )
        except inner_redispatch.InnerRedispatchError:
            return request
        previous, self.base = self.base, git(self.root, "rev-parse", "HEAD")
        for path in self.prompts:
            path.write_text(path.read_text().replace(previous, self.base))
        return request

    def budget_path(self) -> Path:
        path = self.directory / f"budget-{self.dispatch_serial + 1}.json"
        path.write_text(json.dumps(self.budget()))
        return path

    def seed_verification(self, relative: str) -> None:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "# Verification\n\n"
            "**Source:** `docs/impl-guides/guide.md`, `implementation.md`, `none`\n\n"
            "## Card verification\n\n"
            "| Card | Outcome | Evidence |\n|---|---|---|\n"
            "| `docs/impl-guides/guide.md#IMPL-1` | partial | fixture repair |\n"
        )
        git(self.root, "add", relative)
        git(self.root, "commit", "--quiet", "-m", "fixture verification")
        self.base = git(self.root, "rev-parse", "HEAD")
        self.refresh_prompts()

    def refresh_prompts(self) -> None:
        prefix = context_packet.full_worker_prefix().decode("utf-8")
        self.prompts = []
        guide = self.guide.read_text()
        for wave in (1, 2):
            for agent in wave_driver.read_wave_agents(guide, wave):
                path = self.directory / f"{agent.plan.name}-brief.txt"
                path.write_text(
                    wave_driver.render_brief(
                        guide_path=self.guide,
                        guide=guide,
                        wave=wave,
                        base=self.base,
                        agent=agent,
                        prefix=prefix,
                        brief=path,
                    ),
                    encoding="utf-8",
                )
                self.prompts.append(path)

    def admission_collection(self, *, reserve: bool = False) -> Path:
        """A real writer collection reaching this fixture repository's HEAD.

        With *reserve*, the next wave's reservation commit follows the writer and
        the orchestrator's integration capture claims it, as a launch requires.
        """

        previous = self.base
        (self.root / "code").mkdir()
        (self.root / "code" / "a.py").write_text("# writer\n", encoding="utf-8")
        git(self.root, "add", "code/a.py")
        git(self.root, "commit", "--quiet", "-m", "writer")
        self.base = git(self.root, "rev-parse", "HEAD")
        self.refresh_prompts()
        record = rollout(
            self.directory / "admission-agent.jsonl",
            "worker:admission",
            "gpt-6-luna",
            "max",
        )
        snapshots = [
            round_evidence.capture(
                self.root,
                previous,
                agent="Agent 1",
                runtime="codex",
                record=record,
            )
        ]
        if reserve:
            writer = self.base
            self.reserved = self.budget()
            snapshots.append(
                round_evidence.capture(
                    self.root, writer, integration_owner="orchestrator:integration-w1"
                )
            )
        payload = round_evidence.generate_round(
            self.root,
            ADMISSION_GUIDE,
            1,
            snapshots,
            self.base,
        )
        path = self.directory / "admission-collection.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path


class WaveServer:
    """A multi-connection app server with one catalogue and N agent sessions."""

    def __init__(
        self,
        *,
        agents: int,
        withhold_completion: int | None = None,
        faithful: bool = False,
        catalogue: bool = True,
        model_list: Mapping[str, Any] | None = None,
    ) -> None:
        self.model_list = model_list or model_catalogue_fixture()
        self.path = Path(SOCKET_NAME)
        self.agents = agents
        # `codex_wave` opens one catalogue connection before its N agents; a writer
        # launched directly through `codex_thread.py` opens only its own.
        self.connections = agents + 1 if catalogue else agents
        self.withhold_completion = withhold_completion
        # A faithful rollout carries what the Codex runtime itself records for one
        # launch: the thread's cwd and starting commit, the prompt it received, one
        # turn and its accepted pair, each timestamped when it happens.
        self.faithful = faithful
        self.events: list[str] = []
        self.messages: list[dict[str, Any]] = []
        self.errors: list[BaseException] = []
        self.rollouts: dict[str, Path] = {}
        self._lock = threading.Lock()
        self._all_turns_started = threading.Event()
        self._stopping = threading.Event()
        self._next_thread = 0
        self._handlers: list[threading.Thread] = []
        self._connections: list[socket.socket] = []
        self.listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            self.listener.bind(str(self.path))
            self.listener.listen(self.connections)
        except OSError:
            self.listener.close()
            raise
        self.listener.settimeout(10)
        self.worker = threading.Thread(target=self._serve, name="codex-wave-server")
        self.worker.start()

    @staticmethod
    def _frame(payload: bytes) -> bytes:
        size = len(payload)
        length = (
            bytes([size])
            if size < 126
            else (
                b"\x7e" + struct.pack("!H", size)
                if size < 65536
                else b"\x7f" + struct.pack("!Q", size)
            )
        )
        return b"\x81" + length + payload

    @classmethod
    def _send(cls, connection: socket.socket, message: Mapping[str, Any]) -> None:
        connection.sendall(cls._frame(json.dumps(message).encode()))

    @staticmethod
    def _read_message(stream: Any) -> dict[str, Any] | None:
        header = stream.read(2)
        if not header:
            return None
        first, second = header
        if not first & 128 or not second & 128:
            raise AssertionError("client frames must be final and masked")
        size = second & 127
        if size in {126, 127}:
            size = struct.unpack(
                "!H" if size == 126 else "!Q",
                stream.read(2 if size == 126 else 8),
            )[0]
        mask = stream.read(4)
        payload = bytes(
            byte ^ mask[index % 4] for index, byte in enumerate(stream.read(size))
        )
        if first & 15 == 8:
            return None
        value = json.loads(payload)
        if not isinstance(value, dict):
            raise AssertionError("client message is not an object")
        return value

    @staticmethod
    def _handshake(connection: socket.socket, stream: Any) -> None:
        request = stream.readline()
        if request != b"GET / HTTP/1.1\r\n":
            raise AssertionError(f"unexpected handshake: {request!r}")
        headers: dict[str, str] = {}
        while (line := stream.readline()) != b"\r\n":
            key, value = line.decode().split(":", 1)
            headers[key.casefold()] = value.strip()
        key = headers["sec-websocket-key"]
        digest = hashlib.sha1(
            (key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()
        ).digest()
        accept = base64.b64encode(digest).decode()
        connection.sendall(
            (
                "HTTP/1.1 101 Switching Protocols\r\n"
                "Upgrade: websocket\r\nConnection: Upgrade\r\n"
                f"Sec-WebSocket-Accept: {accept}\r\n\r\n"
            ).encode()
        )

    def _record(self, message: dict[str, Any]) -> None:
        with self._lock:
            self.messages.append(message)

    def _thread_identity(self) -> tuple[int, str]:
        with self._lock:
            self._next_thread += 1
            number = self._next_thread
        return number, f"thread-{number}"

    def _write_faithful_rollout(
        self,
        thread_id: str,
        turn_id: str,
        start: Mapping[str, Any],
        turn: Mapping[str, Any],
    ) -> Path:
        path = self.path.resolve().parent / f"{thread_id}.jsonl"
        cwd = str(start["cwd"])
        prompt = "".join(str(part["text"]) for part in turn["input"])

        def now() -> str:
            return datetime.now(UTC).isoformat().replace("+00:00", "Z")

        rows = (
            {
                "type": "session_meta",
                "timestamp": now(),
                "payload": {
                    "id": thread_id,
                    "session_id": thread_id,
                    "cwd": cwd,
                    "originator": "plumbrule",
                    "git": {"commit_hash": git(Path(cwd), "rev-parse", "HEAD")},
                },
            },
            {
                "type": "event_msg",
                "timestamp": now(),
                "payload": {"type": "task_started", "turn_id": turn_id},
            },
            {
                "type": "turn_context",
                "timestamp": now(),
                "payload": {
                    "turn_id": turn_id,
                    "cwd": cwd,
                    "approval_policy": "never",
                    "sandbox_policy": {"type": start["sandbox"]},
                    "model": turn["model"],
                    "effort": turn["effort"],
                    "collaboration_mode": {
                        "settings": {
                            "model": turn["model"],
                            "reasoning_effort": turn["effort"],
                        }
                    },
                },
            },
            {
                "type": "event_msg",
                "timestamp": now(),
                "payload": {
                    "type": "item_completed",
                    "thread_id": thread_id,
                    "turn_id": turn_id,
                    "item": {
                        "type": "UserMessage",
                        "content": [{"type": "text", "text": prompt}],
                    },
                },
            },
            {
                "type": "event_msg",
                "timestamp": now(),
                "payload": {"type": "task_complete", "turn_id": turn_id},
            },
        )
        path.write_text(
            "".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8"
        )
        with self._lock:
            self.rollouts[thread_id] = path
        return path

    def _write_rollout(self, thread_id: str, model: str, effort: str) -> Path:
        path = self.path.parent / f"{thread_id}.jsonl"
        rows = (
            {
                "type": "session_meta",
                "timestamp": "2026-09-05T15:00:00Z",
                "payload": {"id": thread_id},
            },
            {
                "type": "turn_context",
                "timestamp": "2026-09-05T15:00:01Z",
                "payload": {"model": model, "effort": effort},
            },
            {"type": "event_msg", "payload": {"type": "task_complete"}},
        )
        path.write_text(
            "\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8"
        )
        with self._lock:
            self.rollouts[thread_id] = path
        return path

    def _serve_connection(self, connection: socket.socket) -> None:
        thread_number: int | None = None
        thread_id: str | None = None
        start: Mapping[str, Any] = {}
        try:
            connection.settimeout(10)
            with connection.makefile("rb") as stream:
                self._handshake(connection, stream)
                while (message := self._read_message(stream)) is not None:
                    self._record(message)
                    method = message.get("method")
                    if method == "initialized":
                        continue
                    request_id = message.get("id")
                    if method == "initialize":
                        result: Mapping[str, Any] = {"userAgent": "fixture"}
                    elif method == "model/list":
                        result = self.model_list
                    elif method == "thread/start":
                        thread_number, thread_id = self._thread_identity()
                        start = message["params"]
                        with self._lock:
                            self.events.append(f"thread/start:{thread_id}")
                        result = {"thread": {"id": thread_id}}
                    elif method == "turn/start":
                        if thread_number is None or thread_id is None:
                            raise AssertionError("turn started before thread")
                        params = message["params"]
                        turn_id = f"turn-{thread_number}"
                        if self.faithful:
                            self._write_faithful_rollout(
                                thread_id, turn_id, start, params
                            )
                        else:
                            self._write_rollout(
                                thread_id, str(params["model"]), str(params["effort"])
                            )
                        with self._lock:
                            self.events.append(f"turn/start:{thread_id}")
                            starts = sum(
                                event.startswith("turn/start:") for event in self.events
                            )
                            if starts == self.agents:
                                self._all_turns_started.set()
                        result = {"turn": {"id": turn_id, "status": "inProgress"}}
                        self._send(connection, {"id": request_id, "result": result})
                        if not self._all_turns_started.wait(5):
                            raise AssertionError("not every agent reached turn/start")
                        if thread_number != self.withhold_completion:
                            with self._lock:
                                self.events.append(f"turn/completed:{thread_id}")
                            self._send(
                                connection,
                                {
                                    "method": "turn/completed",
                                    "params": {
                                        "threadId": thread_id,
                                        "turn": {
                                            "id": turn_id,
                                            "status": "completed",
                                        },
                                    },
                                },
                            )
                        continue
                    elif method == "thread/read":
                        requested = str(message["params"]["threadId"])
                        result = {
                            "thread": {
                                "id": requested,
                                "path": str(self.rollouts[requested]),
                                "status": {"type": "idle"},
                            }
                        }
                    else:
                        raise AssertionError(f"unexpected RPC {method}")
                    self._send(connection, {"id": request_id, "result": result})
        except (OSError, TimeoutError) as error:
            if not self._stopping.is_set():
                self.errors.append(error)
        except BaseException as error:
            self.errors.append(error)

    def _serve(self) -> None:
        try:
            for index in range(self.connections):
                connection, _address = self.listener.accept()
                self._connections.append(connection)
                handler = threading.Thread(
                    target=self._serve_connection,
                    args=(connection,),
                    name=f"codex-wave-connection-{index}",
                )
                self._handlers.append(handler)
                handler.start()
            for handler in self._handlers:
                handler.join()
        except OSError as error:
            if not self._stopping.is_set():
                self.errors.append(error)
        finally:
            self.listener.close()

    def close(self) -> None:
        self._stopping.set()
        self.listener.close()
        for connection in self._connections:
            with suppress(OSError):
                connection.shutdown(socket.SHUT_RDWR)
            connection.close()
        self.worker.join(timeout=12)
        if self.worker.is_alive():
            raise AssertionError("fake wave server did not join")
        if self.errors:
            raise self.errors[0]


#: Two Review Cycle invocations, each named as `<runtime>:<session id>`.
CYCLE_A = "claude-code:0a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c4d"
CYCLE_B = "claude-code:5e6f7a8b-9c0d-4e1f-8a2b-3c4d5e6f7a8b"
EXECUTOR_ACT = "docs/cycle-state/decisions.md#E-01"


class CodexWaveTests(unittest.TestCase):
    def executor_act(self) -> WaveFixture:
        fixture = WaveFixture(self)
        register = fixture.root / "docs/cycle-state/decisions.md"
        register.parent.mkdir(parents=True, exist_ok=True)
        register.write_text(
            "| Decision | Cycle invocation | Execution runtime | Delegation scope | Reason | Operator | Status |\n"
            "|---|---|---|---|---|---|---|\n"
            "| E-01 | claude-code:0a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c4d | codex | all "
            "| Explicit cycle executor | Mateusz | approved |\n"
            "\n## Handoff\n"
            "- Source: `operator request`\n"
            "- Scope: `E-01`\n"
            "- State: `reviewed`\n"
            "- Evidence: `uncommitted`\n"
            "- Next: `/start-impl`\n"
        )
        git(fixture.root, "add", "docs/cycle-state/decisions.md")
        git(fixture.root, "commit", "--quiet", "-m", "fixture operator act")
        fixture.base = git(fixture.root, "rev-parse", "HEAD")
        fixture.refresh_prompts()
        return fixture

    def cycle_dispatch(self, fixture: WaveFixture, wave: int, invocation: str):
        return subject.prepare_wave(
            execution_budget=fixture.budget(wave=wave),
            root=fixture.root,
            guide=fixture.guide,
            wave=wave,
            base=fixture.base,
            catalogue=model_catalogue_fixture(),
            records=fixture.records / str(wave),
            worktrees=fixture.worktrees / str(wave),
            prompt_files=fixture.prompts[:2] if wave == 1 else fixture.prompts[2:],
            executor_choice=EXECUTOR_ACT,
            cycle_invocation=invocation,
            orchestrator_runtime="claude",
        )

    def test_cycle_executor_act_admits_second_start_impl_in_same_invocation(self):
        fixture = self.executor_act()
        for wave in (1, 2):
            prepared = self.cycle_dispatch(fixture, wave, CYCLE_A)
            calls = round_evidence.read_calls(prepared.calls)
            declared = json.loads(prepared.declaration.read_text())
            for call, entry in zip(calls, declared["agents"], strict=True):
                self.assertEqual(call["executor_choice"], EXECUTOR_ACT)
                self.assertEqual(entry["executor_choice"]["cycle_invocation"], CYCLE_A)
                context = Path(call["argv"][call["argv"].index("--launch-context") + 1])
                self.assertEqual(
                    json.loads(context.read_text())["executor_choice"],
                    EXECUTOR_ACT,
                )
                self.assertEqual(
                    json.loads(context.read_text())["orchestrator_runtime"], "claude"
                )
            declaration = tier_honouring.read_declaration(prepared.declaration)
            self.assertIsNone(
                tier_honouring._executor_directive(
                    declaration.agents[0], declaration, fixture.guide
                )
            )

        register = fixture.root / "docs/cycle-state/decisions.md"
        register.write_text(register.read_text().replace(CYCLE_A, CYCLE_B))
        self.assertEqual(
            tier_honouring._executor_directive(
                declaration.agents[0], declaration, fixture.guide
            ),
            "EXECUTOR_CHOICE_INVALID: EXECUTOR_INVOCATION_MISMATCH: a new cycle invocation needs a new operator act",
        )

    def test_cycle_executor_act_refuses_new_invocation_without_new_act(self):
        fixture = self.executor_act()
        self.cycle_dispatch(fixture, 1, CYCLE_A)
        with self.assertRaisesRegex(ValueError, "EXECUTOR_INVOCATION_MISMATCH"):
            self.cycle_dispatch(fixture, 2, CYCLE_B)
        self.assertFalse((fixture.records / "2").exists())
        self.assertFalse((fixture.worktrees / "2").exists())

    def test_cli_retry_can_name_only_a_failed_predecessor_card(self) -> None:
        fixture = WaveFixture(self)
        predecessor = fixture.records / "predecessor.jsonl"
        previous = tier_honouring.LaunchRecord(
            path=predecessor,
            runtime="codex",
            cards=("IMPL-2", "IMPL-9"),
            description="IMPL-2, IMPL-9",
            model="gpt-6.1-terra",
            effort="low",
            issued_at=None,
            card_statuses={"IMPL-2": "FAILED", "IMPL-9": "OK"},
        )
        retry = {"record": str(predecessor), "reason": "targeted card failure"}
        with patch.object(tier_honouring, "read_record", return_value=previous):
            prepared = subject.prepare_wave(
                execution_budget=fixture.budget(cards=["IMPL-2"]),
                root=fixture.root,
                guide=fixture.guide,
                wave=1,
                base=fixture.base,
                catalogue=model_catalogue_fixture(),
                records=fixture.records,
                worktrees=fixture.worktrees,
                prompt_files=fixture.prompts[1:2],
                cards=["IMPL-2"],
                routing_retries={"Agent 2": retry},
            )
        call = round_evidence.read_calls(prepared.calls)[0]
        self.assertEqual(["IMPL-2"], call["writer_dispatch"]["test_scope"]["cards"])
        self.assertEqual(retry, call["routing_retry"])
        self.assertEqual(("gpt-6.2-sol", "low"), round_evidence.launch_pair(call))

    def test_npm_launcher_keeps_installed_identity_separate_from_daemon(self) -> None:
        fixture = WaveFixture(self)
        npm = fixture.binary.with_name("codex.js")
        fixture.binary.rename(npm)
        with patch.dict(os.environ, {"PLUMBRULE_CODEX_BINARY": str(npm)}):
            prepared = subject.prepare_wave(
                execution_budget=fixture.budget(),
                root=fixture.root,
                guide=fixture.guide,
                wave=1,
                base=fixture.base,
                catalogue=model_catalogue_fixture(),
                records=fixture.records,
                worktrees=fixture.worktrees,
                prompt_files=fixture.prompts[:2],
            )
        calls = round_evidence.read_calls(prepared.calls)
        self.assertEqual(2, len(calls))
        for call in calls:
            self.assertEqual(str(npm), call["launcher"]["installed_cli"]["binary"])
            self.assertIsNone(call["launcher"]["execution_runtime"]["version"])

    def test_wave_agents_reuse_the_shared_reader_and_absent_wave_refuses(self) -> None:
        fixture = WaveFixture(self)
        text = fixture.guide.read_text(encoding="utf-8")
        original = tier_honouring._agent_entries_by_wave
        with patch.object(
            tier_honouring, "_agent_entries_by_wave", wraps=original
        ) as reader:
            agents = subject.read_wave_agents(text, 1)
        self.assertGreaterEqual(reader.call_count, 1)
        self.assertEqual(
            [
                (agent.plan.name, agent.plan.cards, agent.plan.assigned_tier)
                for agent in agents
            ],
            [
                ("Agent 1", ("IMPL-1",), "high"),
                ("Agent 2", ("IMPL-2",), "economy"),
            ],
        )
        with self.assertRaisesRegex(subject.CodexWaveError, "CODEX_WAVE_EMPTY"):
            subject.read_wave_agents(text, 9)
        with self.assertRaisesRegex(subject.CodexWaveError, "CODEX_WAVE_PROMPTS"):
            subject.prepare_wave(
                execution_budget=fixture.budget(),
                root=fixture.root,
                guide=fixture.guide,
                wave=1,
                base=fixture.base,
                catalogue=model_catalogue_fixture(),
                records=fixture.records,
                worktrees=fixture.worktrees,
            )
        self.assertFalse(fixture.records.exists())
        self.assertFalse(fixture.worktrees.exists())

    def test_known_reader_refusal_precedes_catalogue_worktree_and_worker(self) -> None:
        fixture = WaveFixture(self)
        with (
            patch.object(
                subject.round_evidence,
                "repair_feasibility",
                side_effect=round_evidence.RoundEvidenceError(
                    "unresolved reader prerequisite IV-09"
                ),
            ) as feasibility,
            patch.object(subject, "read_live_catalogue") as catalogue,
            patch.object(subject, "launch_wave") as launch,
            self.assertRaisesRegex(
                round_evidence.RoundEvidenceError,
                "unresolved reader prerequisite IV-09",
            ),
        ):
            subject.execute_wave(
                execution_budget=fixture.budget(
                    "docs/impl-guides/verified.md", cards=["IMPL-1"]
                ),
                root=fixture.root,
                guide=fixture.guide,
                wave=1,
                base=fixture.base,
                records=fixture.records,
                worktrees=fixture.worktrees,
                prompt_files=fixture.prompts[:1],
                cards=["IMPL-1"],
                verification="docs/impl-guides/verified.md",
                skip_declarations=["admission=fixture initial admission"],
            )
        feasibility.assert_called_once()
        catalogue.assert_not_called()
        launch.assert_not_called()
        self.assertFalse(fixture.records.exists())
        self.assertFalse(fixture.worktrees.exists())

    def test_repair_reader_projection_and_feedback_reach_declaration_and_context(
        self,
    ) -> None:
        fixture = WaveFixture(self)
        verification = "docs/impl-guides/verified.md"
        fixture.seed_verification(verification)
        supplement = "docs/impl-guides/readers.md"
        corrections = (
            {
                "card": "docs/impl-guides/guide.md#IMPL-2",
                "dependency_card": "docs/impl-guides/guide.md#IMPL-1",
                "reader_scope": "`acceptance/reader.py::measure`",
            },
        )
        with (
            patch.object(
                subject.round_evidence, "repair_feasibility", return_value=corrections
            ) as feasibility,
            patch.object(
                subject.round_evidence,
                "repair_measurement_corrections",
                return_value=corrections,
            ),
        ):
            effective = subject._repair_wave_guide(
                fixture.root, fixture.guide, ["IMPL-1"], verification, supplement, None
            )
            agent = wave_driver.read_wave_agents(effective, 1)[0]
            fixture.prompts[0].write_text(
                wave_driver.render_brief(
                    guide_path=fixture.guide,
                    guide=effective,
                    wave=1,
                    base=fixture.base,
                    agent=agent,
                    prefix=context_packet.full_worker_prefix().decode(),
                    brief=fixture.prompts[0],
                    verification=fixture.root / verification,
                )
            )
            prepared = subject.prepare_wave(
                execution_budget=fixture.budget(verification, cards=["IMPL-1"]),
                root=fixture.root,
                guide=fixture.guide,
                wave=1,
                base=fixture.base,
                catalogue=model_catalogue_fixture(),
                records=fixture.records,
                worktrees=fixture.worktrees,
                prompt_files=fixture.prompts[:1],
                cards=["IMPL-1"],
                verification=verification,
                measurement_repairs=supplement,
            )
        ownership = subject.round_evidence.plan_ownership(
            "## Execution plan\n\n### Guide execution wave 1\n\n"
            + prepared.agents[0].wave_agent.entry,
            1,
        )[prepared.agents[0].wave_agent.plan.name]
        self.assertEqual(
            subject.round_evidence.outside_ownership(
                ownership, ["acceptance/reader.py"]
            ),
            [],
        )
        self.assertEqual(
            subject.round_evidence.outside_ownership(
                ownership, ["acceptance/other.py"]
            ),
            ["acceptance/other.py"],
        )
        self.assertEqual(len(prepared.agents), 1)
        context = json.loads(prepared.agents[0].context.read_text())
        self.assertEqual(context["verification"], verification)
        self.assertEqual(context["measurement_repairs"], supplement)
        self.assertEqual(context["cards"], ["IMPL-1"])
        self.assertTrue(
            all(
                call.args[2:4] == (verification, supplement)
                for call in feasibility.call_args_list
            )
        )
        # The same immutable inputs are accepted by both close routes; collection
        # must read the reader owner that launch declared.
        parsed = subject._close_parser().parse_args(
            [
                "close",
                "--verification",
                verification,
                "--measurement-repairs",
                supplement,
            ]
        )
        self.assertEqual(
            (parsed.verification, parsed.measurement_repairs),
            (verification, supplement),
        )

    def test_catalogue_is_read_once_with_all_pages_retained(self) -> None:
        client = CatalogueClient()
        catalogue = subject.read_model_catalogue(client)
        self.assertEqual(
            client.requests,
            [("model/list", {}), ("model/list", {"cursor": "page-2"})],
        )
        self.assertEqual(catalogue, model_catalogue_fixture())

    def test_a_stale_collection_refuses_before_catalogue_or_agent_launch(self) -> None:
        fixture = WaveFixture(self)
        collection = fixture.admission_collection(reserve=True)
        (fixture.root / "code" / "a.py").write_text(
            "# after collection\n", encoding="utf-8"
        )
        git(fixture.root, "add", "code/a.py")
        git(fixture.root, "commit", "--quiet", "-m", "after collection")
        budget = fixture.directory / "reserved-budget.json"
        budget.write_text(json.dumps(fixture.reserved), encoding="utf-8")
        current = git(fixture.root, "rev-parse", "HEAD")

        error = io.StringIO()
        with (
            patch.object(
                subject, "read_live_catalogue", return_value=model_catalogue_fixture()
            ) as catalogue,
            patch.object(subject, "launch_wave", side_effect=complete_wave) as launch,
            redirect_stderr(error),
            redirect_stdout(io.StringIO()),
        ):
            code = subject.main(
                [
                    "--guide",
                    str(fixture.guide),
                    "--execution-budget",
                    str(budget),
                    "--wave",
                    "1",
                    "--base",
                    current,
                    "--root",
                    str(fixture.root),
                    "--records",
                    str(fixture.records),
                    "--worktrees",
                    str(fixture.worktrees),
                    "--prompt-file",
                    str(fixture.prompts[0]),
                    "--prompt-file",
                    str(fixture.prompts[1]),
                    "--admission-collection",
                    str(collection),
                ]
            )

        self.assertEqual(code, 1)
        self.assertIn("CODEX_WAVE_ADMISSION", error.getvalue())
        self.assertIn("admission is stale", error.getvalue())
        self.assertIn(str(collection), error.getvalue())
        self.assertIn("'code/a.py'", error.getvalue())
        catalogue.assert_not_called()
        launch.assert_not_called()
        self.assertFalse(fixture.records.exists())
        self.assertFalse(fixture.worktrees.exists())

    def test_a_fresh_collection_reaches_the_launch_and_is_reported(self) -> None:
        fixture = WaveFixture(self)
        collection = fixture.admission_collection(reserve=True)

        with (
            patch.object(
                subject, "read_live_catalogue", return_value=model_catalogue_fixture()
            ),
            patch.object(subject, "launch_wave", side_effect=complete_wave) as launch,
        ):
            result = subject.execute_wave(
                execution_budget=fixture.reserved,
                root=fixture.root,
                guide=fixture.guide,
                wave=1,
                base=fixture.base,
                records=fixture.records,
                worktrees=fixture.worktrees,
                socket_path=fixture.directory / "unused.sock",
                timeout=2,
                prompt_files=fixture.prompts[:2],
                admission_collections=[collection],
            )

        launch.assert_called_once()
        self.assertEqual(
            result["admission"],
            {"status": "fresh", "collections": [str(collection)]},
        )

    def test_a_launch_naming_no_collection_refuses_before_catalogue_or_agents(
        self,
    ) -> None:
        fixture = WaveFixture(self)

        with (
            patch.object(
                subject, "read_live_catalogue", return_value=model_catalogue_fixture()
            ) as catalogue,
            patch.object(subject, "launch_wave", side_effect=complete_wave) as launch,
            self.assertRaisesRegex(
                subject.CodexWaveError, "CODEX_WAVE_ADMISSION_REQUIRED"
            ),
        ):
            subject.execute_wave(
                execution_budget=fixture.budget(),
                root=fixture.root,
                guide=fixture.guide,
                wave=1,
                base=fixture.base,
                records=fixture.records,
                worktrees=fixture.worktrees,
                socket_path=fixture.directory / "unused.sock",
                timeout=2,
                prompt_files=fixture.prompts[:2],
            )

        catalogue.assert_not_called()
        launch.assert_not_called()
        self.assertFalse(fixture.records.exists())
        self.assertFalse(fixture.worktrees.exists())

    def test_a_reasoned_admission_skip_reaches_agents_and_is_retained(self) -> None:
        fixture = WaveFixture(self)
        reason = "fixture launch has no preceding round"

        with (
            patch.object(subject, "admission_breaches") as admission,
            patch.object(
                subject, "read_live_catalogue", return_value=model_catalogue_fixture()
            ),
            patch.object(subject, "launch_wave", side_effect=complete_wave) as launch,
        ):
            result = subject.execute_wave(
                execution_budget=fixture.budget(),
                root=fixture.root,
                guide=fixture.guide,
                wave=1,
                base=fixture.base,
                records=fixture.records,
                worktrees=fixture.worktrees,
                socket_path=fixture.directory / "unused.sock",
                timeout=2,
                sandbox="read-only",
                prompt_files=fixture.prompts[:2],
                skip_declarations=[f"admission={reason}"],
            )

        launch.assert_called_once()
        admission.assert_not_called()
        prepared = launch.call_args.args[0]
        self.assertEqual({agent.sandbox for agent in prepared.agents}, {"read-only"})
        self.assertEqual(
            result["admission"],
            {"status": "skipped", "collections": [], "skip_reason": reason},
        )

    def test_a_skip_never_bypasses_a_stale_supplied_collection(self) -> None:
        fixture = WaveFixture(self)
        collection = fixture.admission_collection()
        (fixture.root / "after.txt").write_text("after\n", encoding="utf-8")
        git(fixture.root, "add", "after.txt")
        git(fixture.root, "commit", "--quiet", "-m", "after collection")

        with (
            patch.object(
                subject, "read_live_catalogue", return_value=model_catalogue_fixture()
            ) as catalogue,
            patch.object(subject, "launch_wave", side_effect=complete_wave) as launch,
            self.assertRaisesRegex(subject.CodexWaveError, "admission is stale"),
        ):
            subject.execute_wave(
                execution_budget=fixture.budget(),
                root=fixture.root,
                guide=fixture.guide,
                wave=1,
                base=git(fixture.root, "rev-parse", "HEAD"),
                records=fixture.records,
                worktrees=fixture.worktrees,
                socket_path=fixture.directory / "unused.sock",
                timeout=2,
                prompt_files=fixture.prompts[:2],
                admission_collections=[collection],
                skip_declarations=["admission=try to bypass the stale input"],
            )

        catalogue.assert_not_called()
        launch.assert_not_called()

    def test_malformed_admission_skips_refuse_before_any_launch_side_effect(
        self,
    ) -> None:
        cases = (
            ([""], "SKIP_DECLARATION_INVALID"),
            (["admission"], "SKIP_DECLARATION_INVALID"),
            (["unknown=reason"], "SKIP_STEP_UNKNOWN"),
            (["admission=one", "admission=two"], "SKIP_STEP_DUPLICATE"),
        )
        for declarations, diagnostic in cases:
            with self.subTest(declarations=declarations):
                fixture = WaveFixture(self)
                with (
                    patch.object(
                        subject,
                        "read_live_catalogue",
                        return_value=model_catalogue_fixture(),
                    ) as catalogue,
                    patch.object(
                        subject, "launch_wave", side_effect=complete_wave
                    ) as launch,
                    self.assertRaisesRegex(subject.CodexWaveError, diagnostic),
                ):
                    subject.execute_wave(
                        execution_budget=fixture.budget(),
                        root=fixture.root,
                        guide=fixture.guide,
                        wave=1,
                        base=fixture.base,
                        records=fixture.records,
                        worktrees=fixture.worktrees,
                        socket_path=fixture.directory / "unused.sock",
                        timeout=2,
                        prompt_files=fixture.prompts[:2],
                        skip_declarations=declarations,
                    )
                catalogue.assert_not_called()
                launch.assert_not_called()
                self.assertFalse(fixture.records.exists())
                self.assertFalse(fixture.worktrees.exists())

    def test_one_agent_keeps_its_sandbox_and_writes_one_context_and_record(
        self,
    ) -> None:
        fixture = WaveFixture(self)
        prepared = subject.prepare_wave(
            execution_budget=fixture.budget(wave=2),
            root=fixture.root,
            guide=fixture.guide,
            wave=2,
            base=fixture.base,
            catalogue=model_catalogue_fixture(),
            records=fixture.records,
            worktrees=fixture.worktrees,
            sandbox="read-only",
            prompt_files=fixture.prompts[2:],
        )
        client = MagicMock()
        client.turn_id = "turn-fixture"
        rollout = fixture.directory / "rollout.jsonl"
        rollout.write_text("{}\n", encoding="utf-8")
        with (
            patch.object(subject, "_WaveAppServer", return_value=client),
            patch.object(
                subject,
                "run_thread",
                return_value=(
                    {
                        "threadId": "thread-fixture",
                        "path": str(rollout),
                        "status": "completed",
                    },
                    0,
                ),
            ) as run,
            redirect_stdout(io.StringIO()),
        ):
            outcomes = subject.launch_wave(
                prepared, socket_path=fixture.directory / "unused.sock", timeout=2
            )
        self.assertEqual(len(outcomes), 1)
        self.assertEqual(outcomes[0]["terminal_state"], "complete")
        self.assertEqual(run.call_args.kwargs["sandbox"], "read-only")
        self.assertEqual(len(list(fixture.records.glob("*-launch-context.json"))), 1)
        self.assertEqual(len(list(fixture.records.glob("*-native.jsonl"))), 1)
        self.assertTrue(
            prepared.agents[0].prompt.startswith(
                context_packet.full_worker_prefix().decode("utf-8")
            )
        )
        self.assertEqual(json.loads(prepared.agents[0].record.read_text()), outcomes[0])

    def test_record_directory_excludes_codex_events_but_keeps_other_jsonl_records(
        self,
    ) -> None:
        fixture = WaveFixture(self)
        fixture.records.mkdir()
        native = fixture.records / "agent-1-native.jsonl"
        events = fixture.records / "agent-1-events.jsonl"
        other_runtime = fixture.records / "agent-2.jsonl"
        for path in (native, events, other_runtime):
            path.write_text("{}\n", encoding="utf-8")

        paths = tier_honouring.collect_record_paths(
            directory=fixture.records, explicit=()
        )

        self.assertEqual(paths, [native, other_runtime])

    def test_pre_start_failure_does_not_abandon_a_started_peer(self) -> None:
        fixture = WaveFixture(self)
        prepared = subject.prepare_wave(
            execution_budget=fixture.budget(),
            root=fixture.root,
            guide=fixture.guide,
            wave=1,
            base=fixture.base,
            catalogue=model_catalogue_fixture(),
            records=fixture.records,
            worktrees=fixture.worktrees,
            prompt_files=fixture.prompts[:2],
        )

        class Client:
            def __init__(
                self,
                _path: Path,
                _timeout: float,
                barrier: threading.Barrier,
                log: Any,
            ) -> None:
                self.barrier = barrier
                self.fails = "agent-1" in str(log.name)
                self.thread_id: str | None = None
                self.turn_id: str | None = None
                self.started_at: str | None = None
                self.completion_status: str | None = None
                self.crossed_start_barrier = False

            def initialize(self) -> None:
                if self.fails:
                    raise subject.DaemonError("fixture pre-start refusal")

            def close(self) -> None:
                pass

        def run_peer(client: Client, **_arguments: Any) -> tuple[dict[str, Any], int]:
            client.thread_id = "thread-peer"
            client.turn_id = "turn-peer"
            client.started_at = "2026-09-05T15:00:00+00:00"
            client.barrier.wait(timeout=2)
            client.crossed_start_barrier = True
            client.completion_status = "completed"
            return (
                {
                    "threadId": "thread-peer",
                    "path": str(fixture.directory / "peer-rollout.jsonl"),
                    "status": "completed",
                },
                0,
            )

        with (
            patch.object(subject, "_WaveAppServer", Client),
            patch.object(subject, "run_thread", side_effect=run_peer),
            redirect_stdout(io.StringIO()),
        ):
            outcomes = subject.launch_wave(
                prepared, socket_path=fixture.directory / "unused.sock", timeout=2
            )
        self.assertEqual(
            [outcome["terminal_state"] for outcome in outcomes],
            ["blocked", "complete"],
        )
        self.assertEqual(outcomes[1]["threadId"], "thread-peer")

    def test_two_agents_start_before_either_completes_and_keep_separate_artifacts(
        self,
    ) -> None:
        fixture = WaveFixture(self)
        server = WaveServer(agents=2)
        self.addCleanup(server.close)
        original_head = git(fixture.root, "rev-parse", "HEAD")
        original_status = git(fixture.root, "status", "--porcelain")
        with (
            patch.object(round_evidence, "capture") as capture,
            redirect_stdout(io.StringIO()),
        ):
            result = subject.execute_wave(
                execution_budget=fixture.budget(),
                root=fixture.root,
                guide=fixture.guide,
                wave=1,
                base=fixture.base,
                records=fixture.records,
                worktrees=fixture.worktrees,
                socket_path=server.path,
                timeout=5,
                prompt_files=fixture.prompts[:2],
                skip_declarations=["admission=concurrency fixture has no prior round"],
            )
        capture.assert_not_called()
        starts = [
            index
            for index, event in enumerate(server.events)
            if event.startswith("thread/start:")
        ]
        completions = [
            index
            for index, event in enumerate(server.events)
            if event.startswith("turn/completed:")
        ]
        self.assertEqual((len(starts), len(completions)), (2, 2))
        self.assertLess(max(starts), min(completions))
        self.assertEqual(
            sum(message.get("method") == "model/list" for message in server.messages),
            1,
        )
        agents = result["agents"]
        self.assertEqual(len(agents), 2)
        self.assertEqual(
            {(row["model"], row["effort"]) for row in agents},
            {("gpt-6.3-astra", "high"), ("gpt-6.1-terra", "low")},
        )
        self.assertEqual(len({row["worktree"] for row in agents}), 2)
        self.assertEqual(len({row["context"] for row in agents}), 2)
        self.assertEqual(len({row["record"] for row in agents}), 2)
        for row in agents:
            context = json.loads(Path(row["context"]).read_text())
            self.assertEqual(
                set(context),
                {
                    "agent",
                    "guide",
                    "wave",
                    "record",
                    "catalogue",
                    "calls",
                    "output",
                    "writer_dispatch",
                    "execution_budget",
                },
            )
            native = json.loads(Path(row["record"]).read_text())
            self.assertEqual(len(Path(row["record"]).read_text().splitlines()), 1)
            self.assertTrue(native["completion"]["observed"])
            self.assertEqual(native["completion"]["method"], "turn/completed")
            self.assertTrue(native["turnId"])
            self.assertTrue(native["path"])
            self.assertEqual(native["terminal_state"], "complete")
            admitted = ADAPTERS["codex"].read(Path(row["record"]))
            self.assertEqual(admitted["no_history_run_id"], native["threadId"])
        declaration = json.loads(Path(result["declaration"]).read_text())
        self.assertEqual(len(declaration["agents"]), 2)
        # The launch starts at its reservation commit, and nothing is staged.
        self.assertEqual(git(fixture.root, "rev-parse", "HEAD~1"), original_head)
        self.assertEqual(git(fixture.root, "rev-parse", "HEAD"), fixture.base)
        self.assertEqual(original_status, "")
        self.assertEqual(git(fixture.root, "status", "--porcelain"), "")
        self.assertEqual(
            ["docs/cycle-state/execution.md"],
            git(
                fixture.root, "diff", "--name-only", original_head, "HEAD"
            ).splitlines(),
        )

    def test_missing_completion_blocks_only_that_agent_and_keeps_peer_record(
        self,
    ) -> None:
        fixture = WaveFixture(self)
        server = WaveServer(agents=2, withhold_completion=2)
        self.addCleanup(server.close)
        with redirect_stdout(io.StringIO()):
            result = subject.execute_wave(
                execution_budget=fixture.budget(),
                root=fixture.root,
                guide=fixture.guide,
                wave=1,
                base=fixture.base,
                records=fixture.records,
                worktrees=fixture.worktrees,
                socket_path=server.path,
                timeout=2,
                prompt_files=fixture.prompts[:2],
                skip_declarations=["admission=completion fixture has no prior round"],
            )
        states = {row["terminal_state"] for row in result["agents"]}
        self.assertEqual(states, {"complete", "blocked"})
        records = [
            json.loads(Path(row["record"]).read_text()) for row in result["agents"]
        ]
        complete = next(row for row in records if row["terminal_state"] == "complete")
        blocked = next(row for row in records if row["terminal_state"] == "blocked")
        self.assertTrue(complete["completion"]["observed"])
        self.assertTrue(complete["path"])
        self.assertFalse(blocked["completion"]["observed"])
        self.assertIsNone(blocked["path"])
        self.assertTrue(blocked["threadId"])
        self.assertTrue(blocked["turnId"])
        self.assertEqual(
            len(
                Path(
                    next(
                        row["record"]
                        for row in result["agents"]
                        if row["terminal_state"] == "blocked"
                    )
                )
                .read_text()
                .splitlines()
            ),
            1,
        )
        admitted = ADAPTERS["codex"].read(
            Path(
                next(
                    row["record"]
                    for row in result["agents"]
                    if row["terminal_state"] == "blocked"
                )
            )
        )
        self.assertEqual(
            admitted["writers"],
            [
                {
                    "joined_at": blocked["joined_at"],
                    "owner": blocked["threadId"],
                    "terminal_state": "blocked",
                }
            ],
        )
        declaration = json.loads(Path(result["declaration"]).read_text())
        self.assertEqual(len(declaration["agents"]), 2)


def rollout(path: Path, owner: str, model: str, effort: str) -> Path:
    """One Codex rollout the shipped adapter reads: identity, pair, terminal event.

    Its instant is taken when the file is written, which is after the launcher
    declared the resolution: the tier gate refuses a declaration that is not
    earlier than the launch it describes, so a frozen literal here would make
    every fixture round fail for the wrong reason.
    """

    path.write_text(
        "\n".join(
            json.dumps(row)
            for row in (
                {
                    "type": "session_meta",
                    "timestamp": datetime.now(UTC).isoformat(),
                    "payload": {"id": owner, "model": model, "effort": effort},
                },
                {"type": "event_msg", "payload": {"type": "task_complete"}},
            )
        )
        + "\n",
        encoding="utf-8",
    )
    return path


class CloseFixture:
    """A prepared two-writer wave whose agents have returned uncommitted output."""

    def __init__(
        self,
        case: unittest.TestCase,
        cards: Sequence[str] | None = None,
        *,
        manual_reading: bool = False,
        gitlinks: Sequence[str] = (),
        gitlink_module: str = "",
        wave_fixture: WaveFixture | None = None,
    ) -> None:
        self.case = case
        self.cards = cards
        self.wave = wave_fixture or WaveFixture(case)
        self.gitlink_pins = {
            path: wave_tests.stage_gate_gitlink(self.wave.root, path)
            for path in gitlinks
        }
        if gitlink_module:
            wave_tests.stage_gitlink_module(self.wave.root, gitlink_module)
        if manual_reading:
            text = self.wave.guide.read_text(encoding="utf-8")
            self.wave.guide.write_text(
                text.replace(
                    "#### Scope\n- Files: `a.py`\n",
                    "#### Scope\n- Files: `a.py`\n\n"
                    "#### Reading at guide time\n"
                    "`tools/codex_wave.py` — From the repository root: Manual fixture reading\n",
                    1,
                ),
                encoding="utf-8",
            )
            git(
                self.wave.root,
                "add",
                "--",
                str(self.wave.guide.relative_to(self.wave.root)),
            )
        if manual_reading or gitlinks:
            git(self.wave.root, "commit", "--quiet", "-m", "fixture close inputs")
            self.wave.base = git(self.wave.root, "rev-parse", "HEAD")
            self.wave.refresh_prompts()
        text = self.wave.guide.read_text(encoding="utf-8")
        agents = subject.read_wave_agents(text, 1, cards)
        # A repair's briefs follow the agents it selected, and each agent's own
        # owned path comes from the plan rather than a positional literal, so a
        # subset writes the bytes its own agent line admits.
        ownership = round_evidence.plan_ownership(text, 1)
        self.prepared = subject.prepare_wave(
            execution_budget=self.wave.budget(cards=cards),
            root=self.wave.root,
            guide=self.wave.guide,
            wave=1,
            base=self.wave.base,
            catalogue=model_catalogue_fixture(),
            records=self.wave.records,
            worktrees=self.wave.worktrees,
            prompt_files=[self.wave.prompts[agent.position - 1] for agent in agents],
            cards=cards,
        )
        self.messages: list[Path] = []
        for agent in self.prepared.agents:
            label = f"agent-{agent.wave_agent.position}"
            filename = ownership[agent.wave_agent.plan.name][0]
            (agent.worktree / filename).write_text(
                f"# {filename}\n# {agent.wave_agent.plan.name} returned this\n",
                encoding="utf-8",
            )
            rollout(agent.record, f"worker:{label}", agent.model, agent.effort)
            message = self.wave.directory / f"{label}-message.txt"
            message.write_text(
                f"feat: {agent.wave_agent.plan.cards[0]} fixture output\n",
                encoding="utf-8",
            )
            self.messages.append(message)

    @property
    def root(self) -> Path:
        return self.wave.root

    @property
    def base(self) -> str:
        return self.wave.base

    def arguments(self, *extra: str) -> list[str]:
        return [
            "close",
            "--guide",
            str(self.wave.guide),
            "--wave",
            "1",
            "--base",
            self.wave.base,
            "--root",
            str(self.wave.root),
            "--records",
            str(self.wave.records),
            "--worktrees",
            str(self.wave.worktrees),
            *(("--cards", ",".join(self.cards)) if self.cards is not None else ()),
            *extra,
        ]

    def run(self, *extra: str) -> dict[str, Any]:
        """Drive the shipped CLI, so the published invocation is what is measured."""

        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = subject.main(self.arguments(*extra))
        self.case.assertEqual(code, 0, err.getvalue())
        return dict(json.loads(out.getvalue()))

    def producing_commits(self, *extra: str) -> dict[str, Any]:
        messages = [
            argument
            for message in self.messages
            for argument in ("--message-file", str(message))
        ]
        return self.run(*messages, *extra)


class CodexWaveCloseTests(unittest.TestCase):
    """IMPL-8: the closing half of a wave is this tool, not a rewritten script."""

    def test_final_close_reads_the_first_writer_base_in_another_wave_directory(
        self,
    ) -> None:
        fixture = self._wave_two_reading_fixture()
        command = [
            sys.executable,
            "-c",
            "import json, os; from pathlib import Path; "
            "pool = Path(os.environ['PLUMBRULE_HOST_GATE_LOCK']); "
            "row = next(json.loads(p.read_text()) for p in pool.parent.glob('*slot-*') if p.read_text()); "
            "print(row['class'] + str(row['slots']))",
        ]
        declaration = fixture.root / round_evidence.INTEGRATION_GATE
        declaration.parent.mkdir(exist_ok=True)
        first_records = fixture.directory / "codex-wave-1-first" / "records"
        last_records = fixture.directory / "codex-wave-2-last" / "records"

        def declare(lock_class: str) -> str:
            declaration.write_text(
                json.dumps(
                    {
                        "schema": round_evidence.INTEGRATION_GATE_SCHEMA,
                        "argv": command,
                        "reason": "measure the class used by the close",
                        "lock_class": lock_class,
                    }
                )
            )
            git(fixture.root, "add", round_evidence.INTEGRATION_GATE)
            git(fixture.root, "commit", "-qm", f"declare {lock_class}")
            return git(fixture.root, "rev-parse", "HEAD")

        fixture.base = declare("heavy")
        fixture.refresh_prompts()
        fixture.records = first_records
        first_wave = CloseFixture(self, cards=("IMPL-1",), wave_fixture=fixture)
        first = fixture.base
        second = declare("light")
        argv = [
            "close",
            "--guide",
            str(fixture.guide),
            "--root",
            str(fixture.root),
            "--wave",
            "2",
            "--base",
            second,
            "--records",
            str(last_records),
            "--worktrees",
            str(fixture.worktrees),
            "--integration",
            "--integration-base",
            second,
            "--final",
            "--gate-command",
            *command,
        ]
        for empty in (False, True):
            path = first_records / "close-wave-1.json"
            if empty:
                path.write_text(
                    json.dumps(
                        {
                            "schema": subject.CLOSE_JOURNAL_SCHEMA,
                            "guide": str(fixture.guide),
                            "wave": 1,
                            "base": first,
                            "cards": None,
                            "runtime": "codex",
                            "writers": {},
                            "cherry_picks": [],
                        }
                    )
                )
            for selected in ([], ["--cards", "IMPL-3"]):
                with (
                    self.subTest(empty=empty, selected=selected),
                    patch.object(
                        subject,
                        "close_integration",
                        side_effect=subject.CodexWaveError("unexpected integration"),
                    ) as close,
                    redirect_stderr(errors := io.StringIO()),
                ):
                    self.assertEqual(1, subject.main(["close", *selected, *argv[1:]]))
                    close.assert_not_called()
                    self.assertEqual(
                        1, errors.getvalue().count("CODEX_WAVE_CLOSE_BASE")
                    )
        path.unlink()
        git(fixture.root, "reset", "--hard", first)
        first_wave.producing_commits()
        second = declare("light")
        for flag in ("--base", "--integration-base"):
            argv[argv.index(flag) + 1] = second
        contexts = {
            path: path.read_text()
            for path in first_records.glob("agent-*-launch-context.json")
        }
        stopped = {"feedback": "docs/audits/operator-decisions-1.md#RESUME-01"}
        for other in ({"attempt_context": "other"}, {"execution_budget": stopped}):
            for path, launch in contexts.items():
                path.write_text(json.dumps({**json.loads(launch), **other}))
            with (
                self.subTest(other=other),
                patch.object(
                    subject,
                    "close_integration",
                    side_effect=subject.CodexWaveError("unexpected integration"),
                ) as close,
                redirect_stderr(errors := io.StringIO()),
            ):
                self.assertEqual(1, subject.main(argv))
                close.assert_not_called()
                self.assertEqual(1, errors.getvalue().count("CODEX_WAVE_CLOSE_BASE"))
        for path, launch in contexts.items():
            path.write_text(launch)
        for wave, selected, expected in (
            (2, [], {"IMPL-1", "IMPL-2", "IMPL-3"}),
            (2, ["--cards", "IMPL-3"], {"IMPL-1", "IMPL-3"}),
            (1, ["--cards", "IMPL-2"], {"IMPL-1", "IMPL-2"}),
        ):
            call = argv.copy()
            call[call.index("--wave") + 1] = str(wave)
            call[call.index("--records") + 1] = str(
                fixture.directory
                / f"codex-wave-{wave}-{len(expected)}-{bool(selected)}"
                / "records"
            )
            output, errors = io.StringIO(), io.StringIO()
            with (
                self.subTest(selected=selected),
                patch.object(subject, "close_integration", return_value={}),
                patch.dict(
                    os.environ,
                    {
                        "PLUMBRULE_HOST_GATE_LOCK": str(
                            fixture.directory / "gate.lock"
                        ),
                        "PLUMBRULE_HOST_GATE_SLOTS": "6",
                    },
                ),
                redirect_stdout(output),
                redirect_stderr(errors),
            ):
                os.environ.pop("PLUMBRULE_HOST_GATE_HOLDER", None)
                status = subject.main(["close", *selected, *call[1:]])
                self.assertEqual(0, status, errors.getvalue())
                final = json.loads(output.getvalue())["final"]
                self.assertEqual(
                    "heavy6", Path(final["target_gate_log"]).read_text().strip()
                )
                self.assertEqual(
                    expected,
                    {row["card"].rpartition("#")[2] for row in final["readings"]},
                )

    def final_fixture(self, *, second_reading: bool = True) -> WaveFixture:
        fixture = WaveFixture(self)
        text = fixture.guide.read_text(encoding="utf-8")
        text = text.replace(
            "#### Scope\n- Files: `a.py`\n",
            "#### Scope\n- Files: `a.py`\n\n"
            "#### Reading at guide time\n"
            "`tools/codex_wave.py` — From the repository root: `value=$(printf READ) && printf '%s_OK' \"$value\"`\n",
            1,
        )
        if second_reading:
            text = text.replace(
                "#### Scope\n- Files: `b.py`\n",
                "#### Scope\n- Files: `b.py`\n\n"
                "#### Reading at guide time\n"
                "`tools/codex_wave.py` — From the repository root: Manual evidence is already recorded\n",
                1,
            )
        fixture.guide.write_text(text, encoding="utf-8")
        git(fixture.root, "add", "--", str(fixture.guide.relative_to(fixture.root)))
        git(fixture.root, "commit", "--quiet", "-m", "fixture guide readings")
        return fixture

    def fake_gate(self, exit_code: int = 0) -> Any:
        def run_tool(module: str, arguments: Sequence[str], **_kwargs: Any) -> Any:
            self.assertEqual("round_evidence.py", module)
            self.assertEqual("gate-run", arguments[0])
            log_path = Path(arguments[arguments.index("--log") + 1])
            log_path.write_text("fixture target gate output\n", encoding="utf-8")
            log_path.with_name(log_path.name + ".environment.json").write_text(
                '{"schema":"full-gate-environment-v1"}\n', encoding="utf-8"
            )
            return subprocess.CompletedProcess(
                [],
                exit_code,
                stdout=json.dumps(
                    {
                        "schema": "full-gate-run-v1",
                        "gates": ["full regression"],
                        "exit": exit_code,
                    }
                ).encode(),
                stderr=b"fixture gate output",
            )

        return run_tool

    def install_overlay_gate(self, fixture: WaveFixture) -> None:
        (fixture.root / "check.sh").write_text(
            "#!/bin/sh\nPYTHONPATH=.venv python3 -c 'import overlay_only'\n",
            encoding="utf-8",
        )
        git(fixture.root, "add", "--", "check.sh")
        git(fixture.root, "commit", "--quiet", "-m", "overlay gate")
        virtualenv = fixture.root / ".venv"
        virtualenv.mkdir()
        (virtualenv / "overlay_only.py").write_text("value = True\n", encoding="utf-8")
        exclude = fixture.root / ".git" / "info" / "exclude"
        old = exclude.read_text(encoding="utf-8") if exclude.exists() else ""
        exclude.write_text(old + ".venv/\n", encoding="utf-8")

    def test_final_close_plan_and_parser_require_integration_and_target_argv(
        self,
    ) -> None:
        self.assertEqual(
            [
                "capture",
                "integration-commit",
                "wave-gate",
                "tier-honouring",
                "clone",
                "target-gate",
                "readings",
            ],
            subject.close_steps(
                integration=True,
                final=True,
                target_gate=("python3", "-c", "print(7)"),
            ),
        )
        self.assertEqual(
            ["capture", "integration-commit", "wave-gate", "tier-honouring"],
            subject.close_steps(integration=True, final=False, target_gate=None),
        )
        for arguments, _message in (
            (["close", "--final"], "--final requires --integration"),
            (
                ["close", "--integration", "--final"],
                "--final requires --gate-command",
            ),
            (
                ["close", "--gate-command", "python3"],
                "--gate-command requires --final",
            ),
            (
                ["close", "--gate-overlay", ".venv"],
                "--gate-overlay requires --final",
            ),
        ):
            with (
                self.subTest(arguments=arguments),
                redirect_stderr(io.StringIO()) as error,
                self.assertRaises(SystemExit),
            ):
                subject.main(arguments)
            self.assertIn("CODEX_WAVE_FINAL", error.getvalue())

        parsed = subject._close_parser().parse_args(
            [
                "close",
                "--integration",
                "--final",
                "--gate-command",
                "python3",
                "-c",
                "print(7)",
            ]
        )
        self.assertEqual(["python3", "-c", "print(7)"], parsed.gate_command)

    def test_final_close_refuses_each_bare_shell_operator_and_admits_its_sh_wrapper(
        self,
    ) -> None:
        for operator in sorted(subject.wave_driver.GATE_COMMAND_OPERATORS):
            refused = ["node", "gen.js", operator, "npm", "test"]
            admitted = (
                ["node", "gen.js", f"{operator}x", "npm", "test"],
                ["sh", "-c", f"node gen.js {operator} npm test"],
                ["/usr/bin/env", "bash", "-euo", "pipefail", "-c", operator],
            )
            with self.subTest(operator=operator):
                with self.assertRaises(subject.CodexWaveError) as error:
                    subject.close_steps(
                        integration=True, final=True, target_gate=refused
                    )
                self.assertTrue(
                    str(error.exception).startswith(
                        f"CODEX_WAVE_GATE_COMMAND: --gate-command runs no shell, so bare {operator!r} reaches 'node'"
                    )
                )
                self.assertTrue(
                    str(error.exception).endswith(
                        "--gate-command sh -c '<command && command>'"
                    )
                )
                for target in admitted:
                    self.assertEqual(
                        "target-gate",
                        subject.close_steps(
                            integration=True, final=True, target_gate=target
                        )[-2],
                    )

    def test_close_cli_runs_no_phase_for_a_bare_operator_and_passes_an_sh_wrapper(
        self,
    ) -> None:
        fixture = WaveFixture(self)
        close = [
            "close",
            "--root",
            str(fixture.root),
            "--guide",
            str(fixture.guide),
            "--wave",
            "1",
            "--base",
            fixture.base,
            "--integration",
            "--integration-base",
            fixture.base,
            "--records",
            str(fixture.records),
            "--worktrees",
            str(fixture.worktrees),
            "--final",
        ]
        with (
            patch.object(subject, "close_integration", return_value={}) as phase,
            patch.object(subject, "_close_final", return_value={}) as final,
            redirect_stdout(io.StringIO()),
        ):
            for admitted, refused, token in wave_tests.gate_cli_pairs():
                phase.reset_mock()
                final.reset_mock()
                with (
                    self.subTest(refused=refused),
                    redirect_stderr(io.StringIO()) as error,
                ):
                    with self.assertRaises(SystemExit) as exit_code:
                        subject.main([*close, "--gate-command", *refused])
                    self.assertEqual(2, exit_code.exception.code)
                    self.assertIn("CODEX_WAVE_GATE_COMMAND:", error.getvalue())
                    self.assertIn(
                        f"bare {token!r} reaches {refused[0]!r}", error.getvalue()
                    )
                    phase.assert_not_called()
                    final.assert_not_called()
                with self.subTest(admitted=admitted):
                    self.assertEqual(
                        0, subject.main([*close, "--gate-command", *admitted])
                    )
                    phase.assert_called_once()
                    final.assert_called_once()
                    self.assertEqual(admitted, final.call_args.kwargs["target_gate"])
                    self.assertEqual(fixture.base, final.call_args.kwargs["base"])

    def test_final_close_forwards_argv_runs_selected_readings_and_keeps_gate_evidence(
        self,
    ) -> None:
        fixture = self._wave_two_reading_fixture()
        target = ("python3", "-c", "print(7)")
        with patch.object(subject, "_run_tool", side_effect=self.fake_gate()) as runner:
            result = subject._close_final(
                root=fixture.root,
                guide=fixture.guide,
                wave=1,
                cards=None,
                records=fixture.records,
                target_gate=target,
                base="b" * 40,
            )
        gate_args = runner.call_args.args[1]
        self.assertEqual("b" * 40, gate_args[gate_args.index("--declared-at") + 1])
        self.assertEqual(target, tuple(gate_args[gate_args.index("--") + 1 :]))
        self.assertEqual(0, result["target_gate_exit"])
        self.assertEqual(
            ["READ_OK", "Manual evidence is already recorded", "READ_3"],
            [row["result"] for row in result["readings"]],
        )
        self.assertTrue(Path(result["target_gate_record"]).is_file())
        self.assertTrue(Path(result["target_gate_log"]).is_file())
        self.assertTrue(Path(result["target_gate_log"] + ".environment.json").is_file())

    def _wave_two_reading_fixture(self):
        fixture = self.final_fixture()
        text = fixture.guide.read_text(encoding="utf-8")
        fixture.guide.write_text(
            text.replace(
                "#### Scope\n- Files: `c.py`\n",
                "#### Scope\n- Files: `c.py`\n\n"
                "#### Reading at guide time\n"
                "`tools/codex_wave.py` — From the repository root: `echo READ_3`\n",
                1,
            ),
            encoding="utf-8",
        )
        git(
            fixture.root,
            "add",
            "--",
            str(fixture.guide.relative_to(fixture.root)),
        )
        git(fixture.root, "commit", "--quiet", "-m", "wave two reading")
        return fixture

    def test_final_close_card_subset_runs_exactly_those_readings_across_waves(
        self,
    ) -> None:
        for cards, expected in (
            (("IMPL-3",), ["IMPL-3"]),
            (("IMPL-1", "IMPL-3"), ["IMPL-1", "IMPL-3"]),
        ):
            with self.subTest(cards=cards):
                fixture = self._wave_two_reading_fixture()
                with patch.object(subject, "_run_tool", side_effect=self.fake_gate()):
                    result = subject._close_final(
                        root=fixture.root,
                        guide=fixture.guide,
                        wave=2,
                        cards=cards,
                        records=fixture.records,
                        target_gate=("python3", "-c", "print(7)"),
                    )
                self.assertEqual(
                    [f"docs/impl-guides/guide.md#{card}" for card in expected],
                    [row["card"] for row in result["readings"]],
                )

    def test_final_close_without_cards_reads_every_guide_card(self) -> None:
        # The Claude close's selection: wave 1 closes, yet wave 2's card is read.
        fixture = self._wave_two_reading_fixture()
        with patch.object(subject, "_run_tool", side_effect=self.fake_gate()):
            result = subject._close_final(
                root=fixture.root,
                guide=fixture.guide,
                wave=1,
                cards=None,
                records=fixture.records,
                target_gate=("python3", "-c", "print(7)"),
            )
        self.assertEqual(
            [
                "docs/impl-guides/guide.md#IMPL-1",
                "docs/impl-guides/guide.md#IMPL-2",
                "docs/impl-guides/guide.md#IMPL-3",
            ],
            [row["card"] for row in result["readings"]],
        )

    def test_a_repair_s_final_close_reads_a_card_added_after_its_saved_context(
        self,
    ) -> None:
        """v151 CR-01: the closing wave's `--cards` select its agents, not the readings."""

        fixture = self._wave_two_reading_fixture()
        feedback = "docs/impl-guides/guide-verify-report-20261227-0000.md"
        fixture.seed_verification(feedback)
        context = fixture.root.parent / "attempt-context.json"
        context.write_text(
            json.dumps(
                {
                    "launch_admitted": True,
                    "attempted_cards": [
                        "docs/impl-guides/guide.md#IMPL-2",
                    ],
                }
            ),
            encoding="utf-8",
        )
        base = git(fixture.root, "rev-parse", "HEAD")
        with (
            patch.object(subject, "_run_tool", side_effect=self.fake_gate()),
            patch.object(subject, "close_integration", return_value={}),
            redirect_stdout(output := io.StringIO()),
        ):
            status = subject.main(
                [
                    "close",
                    "--root",
                    str(fixture.root),
                    "--guide",
                    str(fixture.guide),
                    "--wave",
                    "1",
                    "--base",
                    base,
                    "--records",
                    str(fixture.records),
                    "--worktrees",
                    str(fixture.worktrees),
                    "--integration",
                    "--integration-base",
                    base,
                    "--final",
                    "--cards",
                    "IMPL-1,IMPL-2",
                    "--verification",
                    feedback,
                    "--attempt-context",
                    str(context),
                    "--gate-command",
                    "python3",
                    "-c",
                    "print(7)",
                ]
            )
        self.assertEqual(0, status)
        result = json.loads(output.getvalue())["final"]
        self.assertEqual(
            ["docs/impl-guides/guide.md#IMPL-1", "docs/impl-guides/guide.md#IMPL-2"],
            [row["card"] for row in result["readings"]],
        )

    def test_final_close_records_a_readings_exit_and_empty_stdout_as_claude_does(
        self,
    ) -> None:
        fixture = WaveFixture(self)
        text = fixture.guide.read_text(encoding="utf-8")
        for name, command in (
            ("a", "printf seven; exit 7"),
            ("b", "true"),
            ("c", "printf ok"),
        ):
            text = text.replace(
                f"#### Scope\n- Files: `{name}.py`\n",
                f"#### Scope\n- Files: `{name}.py`\n\n#### Reading at guide time\n"
                f"`tools/codex_wave.py` — From the repository root: `{command}`\n",
                1,
            )
        fixture.guide.write_text(text, encoding="utf-8")
        git(fixture.root, "add", "--", str(fixture.guide.relative_to(fixture.root)))
        git(fixture.root, "commit", "--quiet", "-m", "three readings")
        # A real `gate-run` of the target argv `true`, as `close --final` runs it.
        result = subject._close_final(
            root=fixture.root,
            guide=fixture.guide,
            wave=2,
            cards=None,
            records=fixture.records,
            target_gate=("true",),
        )
        self.assertEqual(0, result["target_gate_exit"])
        written = json.loads(Path(result["readings_path"]).read_text(encoding="utf-8"))
        self.assertEqual(
            ["seven (exit 7)", "no reading (no stdout; exit 0)", "ok"],
            [row["result"] for row in written],
        )
        claude, _transcript = wave_driver.final_readings(
            Path(result["clone"]), "docs/impl-guides/guide.md", ()
        )
        self.assertEqual(claude, written)

    def test_final_close_gate_failure_keeps_record_log_and_environment(self) -> None:
        fixture = self.final_fixture()
        with (
            patch.object(subject, "_run_tool", side_effect=self.fake_gate(1)),
            self.assertRaisesRegex(
                subject.CodexWaveError, "CODEX_WAVE_TARGET_GATE: exit 1"
            ),
        ):
            subject._close_final(
                root=fixture.root,
                guide=fixture.guide,
                wave=1,
                cards=("IMPL-2",),
                records=fixture.records,
                target_gate=("python3", "-c", "print(7)"),
            )
        final_dir = fixture.records / "close-final-wave-1"
        self.assertTrue((final_dir / "target-gate.record.json").is_file())
        self.assertTrue((final_dir / "target-gate.log").is_file())
        self.assertTrue((final_dir / "target-gate.log.environment.json").is_file())

    def test_cli_final_close_measures_pinned_gitlinks_and_refuses_dirty_gates(
        self,
    ) -> None:
        relative = "vendor/quoted [link]"
        for source, dirty, transport in (
            ("clean", False, "global"),
            ("dirty", False, "global"),
            ("advanced", False, "global"),
            ("advanced", True, "global"),
            ("advanced", False, "count"),
            ("advanced", True, "count"),
            ("advanced", False, "parameters"),
            ("advanced", True, "parameters"),
        ):
            with self.subTest(source=source, dirty=dirty, transport=transport):
                fixture = CloseFixture(
                    self,
                    cards=("IMPL-1",),
                    manual_reading=True,
                    gitlinks=(relative,),
                    gitlink_module=relative if transport == "parameters" else "",
                )
                producing = fixture.producing_commits()
                integrated_file = fixture.root / "a.py"
                integrated_file.write_text(
                    integrated_file.read_text() + "# integration edit\n",
                    encoding="utf-8",
                )
                git(fixture.root, "commit", "--quiet", "-am", "integration edit")
                nested = fixture.root / relative
                revision = fixture.gitlink_pins[relative]
                if source != "clean":
                    (nested / "value").write_text("later", encoding="utf-8")
                if source == "advanced":
                    git(nested, "commit", "--quiet", "-am", "advanced gitlink")
                nested_head = git(nested, "rev-parse", "HEAD")
                nested_status = git(nested, "status", "--porcelain")
                index = fixture.root / ".git/index"
                before = index.read_bytes()
                arguments = fixture.arguments(
                    "--integration",
                    "--integration-base",
                    producing["head"],
                    "--final",
                    "--gate-overlay",
                    relative,
                    "--gate-command",
                    sys.executable,
                    "-c",
                    wave_tests.pinned_gate_script(
                        relative,
                        revision,
                        dirty=dirty,
                        hidden_write=dirty and transport != "global",
                    ),
                )
                environment = wave_tests.gitlink_gate_config(
                    fixture.wave.directory / "gate.gitconfig", transport
                )
                output, errors = io.StringIO(), io.StringIO()
                with (
                    patch.dict(os.environ, environment),
                    redirect_stdout(output),
                    redirect_stderr(errors),
                ):
                    status = subject.main(arguments)
                directory = fixture.wave.records / "close-final-wave-1"
                self.assertTrue(
                    (directory / "target-gate.log").exists(), errors.getvalue()
                )
                self.assertEqual(
                    "observed pinned overlay\n",
                    (directory / "target-gate.log").read_text(),
                )
                if dirty:
                    self.assertEqual(1, status)
                    self.assertFalse((directory / "target-gate.record.json").exists())
                    self.assertEqual(
                        "codex wave close blocked: CODEX_WAVE_TARGET_GATE: "
                        "gate-run did not return its evidence record: round evidence "
                        "blocked: the gate (exit 0) changed the checkout",
                        errors.getvalue().split(";", 1)[0],
                    )
                else:
                    self.assertEqual(0, status, errors.getvalue())
                    result = json.loads(output.getvalue())
                    self.assertEqual(0, result["wave_gate_exit"])
                    self.assertEqual(0, result["tier_honouring_exit"])
                    integration_paths = [
                        receipt["actual_changed_paths"]
                        for receipt in result["collected"]["receipts"]
                        if receipt["final_head"] == result["head"]
                    ]
                    self.assertEqual([[integrated_file.name]], integration_paths)
                    self.assertEqual(
                        [relative],
                        result["final"]["gate_overlays"],
                    )
                self.assertEqual(before, index.read_bytes())
                self.assertEqual(nested_head, git(nested, "rev-parse", "HEAD"))
                self.assertEqual(nested_status, git(nested, "status", "--porcelain"))
                self.assertEqual(
                    "pinned" if source == "clean" else "later",
                    (nested / "value").read_text(),
                )

    def test_cli_final_gitlink_overlay_does_not_admit_other_checkout_dirt(self) -> None:
        relative = "vendor/link"
        other = "vendor/other"
        fixture = CloseFixture(self, cards=("IMPL-1",), gitlinks=(relative, other))
        producing = fixture.producing_commits()
        nested = fixture.root / relative
        (nested / "value").write_text("later", encoding="utf-8")
        git(nested, "commit", "--quiet", "-am", "advanced gitlink")
        integration = ("--integration", "--integration-base", producing["head"])
        final = ("--final", "--gate-overlay", relative, "--gate-command", "true")

        def assert_dirty(*extra: str) -> None:
            output, errors = io.StringIO(), io.StringIO()
            with redirect_stdout(output), redirect_stderr(errors):
                status = subject.main(fixture.arguments(*integration, *extra))
            self.assertEqual(1, status, output.getvalue())
            self.assertIn("CODEX_WAVE_DIRTY", errors.getvalue())
            self.assertFalse((fixture.wave.records / "close-final-wave-1").exists())

        assert_dirty()
        git(fixture.root, "config", "diff.ignoreSubmodules", "all")
        for relative_file in ("b.py", "untracked.txt", f"{other}/value"):
            with self.subTest(relative_file=relative_file):
                path = fixture.root / relative_file
                original = path.read_bytes() if path.exists() else None
                path.write_bytes(b"unrelated edit")
                assert_dirty(*final)
                if original is None:
                    path.unlink()
                else:
                    path.write_bytes(original)
        git(fixture.root, "add", "--", relative)
        assert_dirty(*final)

    def test_cli_final_close_uses_gate_overlay_for_ignored_environment(self) -> None:
        fixture = CloseFixture(self, cards=("IMPL-1",), manual_reading=True)
        self.install_overlay_gate(fixture.wave)
        arguments = fixture.arguments(
            "--integration",
            "--integration-base",
            fixture.base,
            "--final",
            "--gate-overlay",
            ".venv",
            "--gate-command",
            "sh",
            "check.sh",
        )
        output, errors = io.StringIO(), io.StringIO()
        with (
            patch.object(subject, "close_integration", return_value={"status": "ok"}),
            redirect_stdout(output),
            redirect_stderr(errors),
        ):
            status = subject.main(arguments)
        self.assertEqual(0, status, errors.getvalue())
        final = json.loads(output.getvalue())["final"]
        self.assertEqual(0, final["target_gate_exit"])
        self.assertEqual([".venv"], final["gate_overlays"])
        clone = Path(final["clone"])
        self.assertTrue((clone / ".venv").is_symlink())
        exclude = (clone / ".git" / "info" / "exclude").read_text().splitlines()
        self.assertEqual(1, exclude.count("/.venv"))

    def test_codex_final_gate_without_overlay_fails_the_ignored_environment_check(
        self,
    ) -> None:
        fixture = CloseFixture(self, cards=("IMPL-1",), manual_reading=True)
        self.install_overlay_gate(fixture.wave)
        arguments = fixture.arguments(
            "--integration",
            "--integration-base",
            fixture.base,
            "--final",
            "--gate-command",
            "sh",
            "check.sh",
        )
        output, errors = io.StringIO(), io.StringIO()
        with (
            patch.object(subject, "close_integration", return_value={"status": "ok"}),
            redirect_stdout(output),
            redirect_stderr(errors),
        ):
            status = subject.main(arguments)
        self.assertEqual(1, status)
        self.assertEqual(1, errors.getvalue().count("CODEX_WAVE_TARGET_GATE: exit 1"))

    def test_final_close_refuses_when_a_selected_card_has_no_reading(self) -> None:
        fixture = self.final_fixture(second_reading=False)
        with (
            patch.object(subject, "_run_tool", side_effect=self.fake_gate()),
            self.assertRaisesRegex(
                subject.CodexWaveError, "CODEX_WAVE_READING.*IMPL-2"
            ),
        ):
            subject._close_final(
                root=fixture.root,
                guide=fixture.guide,
                wave=1,
                cards=("IMPL-2",),
                records=fixture.records,
                target_gate=("python3", "-c", "print(7)"),
            )

    def test_each_waves_integration_capture_defaults_to_a_wave_qualified_owner(
        self,
    ) -> None:
        fixture = WaveFixture(self)
        owners: list[str | None] = []

        def capture(
            _root: Path, _base: str, *, integration_owner: str | None = None, **_: Any
        ) -> dict[str, Any]:
            owners.append(integration_owner)
            return {}

        def writer(agent: Any, **_: Any) -> tuple[Path, dict[str, Any]]:
            return fixture.records / f"{agent.plan.name}.jsonl", {
                "agent": agent.plan.name
            }

        with (
            patch.object(subject, "_capture_writer", side_effect=writer),
            patch.object(round_evidence, "capture", side_effect=capture),
            patch.object(
                round_evidence,
                "generate_round",
                return_value={"manifest": {}, "terminal_records": {}, "receipts": []},
            ),
            patch.object(
                subject,
                "_run_tool",
                return_value=subprocess.CompletedProcess(
                    [], 0, stdout=b"{}", stderr=b""
                ),
            ),
        ):
            for wave_number in (1, 2):
                subject.close_integration(
                    root=fixture.root,
                    guide=fixture.guide,
                    wave=wave_number,
                    base=fixture.base,
                    records=fixture.records,
                    worktrees=fixture.worktrees,
                    integration_base=fixture.base,
                )
        self.assertEqual(
            owners,
            [
                f"orchestrator:integration-w1-{fixture.base[:12]}",
                f"orchestrator:integration-w2-{fixture.base[:12]}",
            ],
        )

    def test_an_explicit_integration_owner_wins_over_the_wave_default(self) -> None:
        fixture = WaveFixture(self)
        owners: list[str | None] = []

        def capture(
            _root: Path, _base: str, *, integration_owner: str | None = None, **_: Any
        ) -> dict[str, Any]:
            owners.append(integration_owner)
            return {}

        with (
            patch.object(
                subject,
                "_capture_writer",
                side_effect=lambda agent, **_: (
                    fixture.records / f"{agent.plan.name}.jsonl",
                    {"agent": agent.plan.name},
                ),
            ),
            patch.object(round_evidence, "capture", side_effect=capture),
            patch.object(
                round_evidence,
                "generate_round",
                return_value={"manifest": {}, "terminal_records": {}, "receipts": []},
            ),
            patch.object(
                subject,
                "_run_tool",
                return_value=subprocess.CompletedProcess(
                    [], 0, stdout=b"{}", stderr=b""
                ),
            ),
        ):
            subject.close_integration(
                root=fixture.root,
                guide=fixture.guide,
                wave=1,
                base=fixture.base,
                records=fixture.records,
                worktrees=fixture.worktrees,
                integration_base=fixture.base,
                integration_owner="orchestrator:custom-integration",
            )
        self.assertEqual(owners, ["orchestrator:custom-integration"])

    def test_a_self_launched_wave_closes_through_integration(self) -> None:
        """Regression for
        ``docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1633.md#IV-01``.
        """

        self._exercise_launch_and_close(promoted_retry=False)

    def test_failed_high_promoted_retry_retains_max_through_tier_check(self):
        self._exercise_launch_and_close(promoted_retry=True)

    def _exercise_launch_and_close(self, *, promoted_retry: bool):
        fixture = WaveFixture(self)

        retries = {}
        if promoted_retry:
            fixture.guide.write_text(
                fixture.guide.read_text().replace(
                    "reasoning: high", "reasoning: high — starting profile: promoted"
                )
            )
            git(fixture.root, "add", ".")
            git(fixture.root, "commit", "-qm", "promoted retry")
            fixture.base = git(fixture.root, "rev-parse", "HEAD")
            fixture.refresh_prompts()
            previous = rollout(
                fixture.directory / "failed.jsonl", "previous", "gpt-6.3-astra", "xhigh"
            )
            previous.write_text(
                previous.read_text().replace(
                    '"type": "task_complete"',
                    '"type": "task_complete", "last_agent_message": "IMPL-1: FAILED\\nTerminal state: blocked"',
                )
            )
            retries["Agent 1"] = {"record": str(previous), "reason": "IMPL-1 FAILED"}

        class Client:
            def __init__(
                self, _path: Path, _timeout: float, _barrier: Any, log: Any
            ) -> None:
                self.log = log
                self.thread_id: str | None = None
                self.turn_id: str | None = None

            def initialize(self) -> None:
                self.log.write('{"type":"initialized"}\n')
                self.log.flush()

            def close(self) -> None:
                pass

        def run_fake(
            client: Client, *, model: str, effort: str, **_: Any
        ) -> tuple[dict[str, Any], int]:
            label = Path(client.log.name).name.removesuffix("-events.jsonl")
            client.thread_id = f"thread-{label}"
            client.turn_id = f"turn-{label}"
            client.log.write('{"type":"turn/completed"}\n')
            client.log.flush()
            rollout_path = fixture.directory / f"{label}-rollout.jsonl"
            assert client.thread_id is not None
            rollout(rollout_path, client.thread_id, model, effort)
            return (
                {
                    "threadId": client.thread_id,
                    "path": str(rollout_path),
                    "status": "completed",
                },
                0,
            )

        with (
            redirect_stdout(io.StringIO()),
            patch.object(
                subject, "read_live_catalogue", return_value=model_catalogue_fixture()
            ),
            patch.object(subject, "_WaveAppServer", Client),
            patch.object(subject, "run_thread", side_effect=run_fake),
        ):
            launched = subject.execute_wave(
                execution_budget=fixture.budget(),
                root=fixture.root,
                guide=fixture.guide,
                wave=1,
                base=fixture.base,
                records=fixture.records,
                worktrees=fixture.worktrees,
                socket_path=fixture.directory / "unused.sock",
                timeout=5,
                prompt_files=fixture.prompts[:2],
                routing_retries=retries,
                skip_declarations=["admission=close fixture has no prior round"],
            )
        self.assertEqual(
            sorted(path.name for path in fixture.records.glob("*-events.jsonl")),
            ["agent-1-events.jsonl", "agent-2-events.jsonl"],
        )

        if promoted_retry:
            call = round_evidence.read_calls(Path(launched["calls"]))[0]
            self.assertEqual(call["routing_retry"], retries["Agent 1"])
            self.assertEqual(round_evidence.launch_pair(call), ("gpt-6.3-astra", "max"))

        ownership = round_evidence.plan_ownership(
            fixture.guide.read_text(encoding="utf-8"), 1
        )
        messages: list[Path] = []
        for row in launched["agents"]:
            filename = ownership[row["agent"]][0]
            worktree = Path(row["worktree"])
            (worktree / filename).write_text(
                f"# {filename}\n# {row['agent']} returned this\n",
                encoding="utf-8",
            )
            message = (
                fixture.directory / f"{row['agent'].replace(' ', '-')}-message.txt"
            )
            message.write_text(f"feat: {filename} fixture output\n", encoding="utf-8")
            messages.append(message)

        first = subject.close_wave(
            root=fixture.root,
            guide=fixture.guide,
            wave=1,
            base=fixture.base,
            records=fixture.records,
            worktrees=fixture.worktrees,
            message_files=messages,
        )
        integration_base = first["head"]
        record = fixture.root / "docs/impl-guides/report-impl-report-20260802-2332.md"
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(
            "# Implementation Report — self-launched wave fixture\n\n"
            "## Card results\n"
            "| Card | Outcome | Evidence |\n"
            "|---|---|---|\n"
            "| `docs/impl-guides/guide.md#IMPL-1` | implemented | commit |\n"
            "| `docs/impl-guides/guide.md#IMPL-2` | implemented | commit |\n\n"
            "## Handoff\n"
            "- Source: `docs/impl-guides/guide.md`\n"
            "- Scope: `docs/impl-guides/guide.md#{IMPL-1,IMPL-2}`\n"
            "- State: `implemented`\n"
            "- Evidence: `abc123`\n"
            "- Next: `none`\n",
            encoding="utf-8",
        )
        git(fixture.root, "add", "docs/impl-guides/report-impl-report-20260802-2332.md")
        git(fixture.root, "commit", "--quiet", "-m", "docs: self-launched round record")

        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = subject.main(
                [
                    "close",
                    "--guide",
                    str(fixture.guide),
                    "--wave",
                    "1",
                    "--base",
                    fixture.base,
                    "--root",
                    str(fixture.root),
                    "--records",
                    str(fixture.records),
                    "--worktrees",
                    str(fixture.worktrees),
                    "--integration",
                    "--integration-base",
                    integration_base,
                ]
            )

        self.assertEqual(code, 0, err.getvalue())
        second = json.loads(out.getvalue())
        self.assertEqual(second["wave_gate_exit"], 0)
        self.assertEqual(second["tier_honouring_exit"], 0)

    def test_a_two_writer_wave_closes_through_the_tool_end_to_end(self) -> None:
        fixture = CloseFixture(self)
        first = fixture.producing_commits()

        self.assertEqual(
            [row["agent"] for row in first["writers"]], ["Agent 1", "Agent 2"]
        )
        self.assertEqual(
            [row["changed_paths"] for row in first["writers"]], [["a.py"], ["b.py"]]
        )
        for row, agent in zip(first["writers"], fixture.prepared.agents, strict=True):
            with self.subTest(agent=row["agent"]):
                self.assertEqual(
                    row["producing_commit"], git(agent.worktree, "rev-parse", "HEAD")
                )
                self.assertNotEqual(row["producing_commit"], fixture.base)
                self.assertEqual(git(agent.worktree, "status", "--porcelain"), "")
        self.assertEqual(
            git(fixture.root, "rev-list", "--count", f"{fixture.base}..HEAD"), "2"
        )
        self.assertEqual(first["head"], git(fixture.root, "rev-parse", "HEAD"))
        self.assertNotIn(
            first["head"],
            [row["producing_commit"] for row in first["writers"]],
            "a cherry-pick is a new commit, never the writer's own",
        )

        integration_base = first["head"]
        record = fixture.root / "docs/impl-guides/report-impl-report-20260802-2330.md"
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(
            "# Implementation Report — wave fixture\n\n"
            "## Card results\n"
            "| Card | Outcome | Evidence |\n"
            "|---|---|---|\n"
            "| `docs/impl-guides/guide.md#IMPL-1` | implemented | commit |\n"
            "| `docs/impl-guides/guide.md#IMPL-2` | implemented | commit |\n\n"
            "## Handoff\n"
            "- Source: `docs/impl-guides/guide.md`\n"
            "- Scope: `docs/impl-guides/guide.md#{IMPL-1,IMPL-2}`\n"
            "- State: `implemented`\n"
            "- Evidence: `abc123`\n"
            "- Next: `none`\n",
            encoding="utf-8",
        )
        git(fixture.root, "add", "docs/impl-guides/report-impl-report-20260802-2330.md")
        git(fixture.root, "commit", "--quiet", "-m", "docs: round record")

        retained = fixture.wave.directory / "wave-1-collected.json"
        second = fixture.run(
            "--integration",
            "--integration-base",
            integration_base,
            "--output",
            str(retained),
        )
        self.assertEqual(json.loads(retained.read_text(encoding="utf-8")), second)
        self.assertEqual(second["wave_gate_exit"], 0)
        self.assertEqual(second["tier_honouring_exit"], 0)
        integration_owner = f"orchestrator:integration-w1-{second['head'][:12]}"
        self.assertEqual(
            {row["owner"]: row["terminal_state"] for row in second["receipts"]},
            {
                "worker:agent-1": "complete",
                "worker:agent-2": "complete",
                integration_owner: "complete",
            },
        )
        for row in second["receipts"]:
            with self.subTest(owner=row["owner"]):
                self.assertIsNotNone(subject.FULL_SHA.fullmatch(row["final_head"]))
        workers = second["collected"]["manifest"]["workers"]
        self.assertEqual(
            [worker.get("role") for worker in workers],
            [None, None, "integration"],
            "exactly one integration capture joins the two writers",
        )
        self.assertEqual(
            sorted(path for worker in workers for path in worker["owned_paths"]),
            sorted(["a.py", "b.py", INTEGRATION_RECORD_PATH]),
        )

    def test_partial_close_resumes_from_journal_after_a_writer_worktree_is_gone(
        self,
    ) -> None:
        fixture = CloseFixture(self)
        original_git = subject._git
        cherry_picks = 0

        def fail_second_pick(root: Path, *arguments: str) -> str:
            nonlocal cherry_picks
            if root.resolve() == fixture.root.resolve() and arguments[:1] == (
                "cherry-pick",
            ):
                cherry_picks += 1
                if cherry_picks == 2:
                    raise subject.CodexWaveError("fixture second cherry-pick refusal")
            return original_git(root, *arguments)

        with (
            patch.object(subject, "_git", side_effect=fail_second_pick),
            self.assertRaisesRegex(
                subject.CodexWaveError, "fixture second cherry-pick"
            ),
        ):
            subject.close_wave(
                root=fixture.root,
                guide=fixture.wave.guide,
                wave=1,
                base=fixture.base,
                records=fixture.wave.records,
                worktrees=fixture.wave.worktrees,
                message_files=fixture.messages,
            )

        journal_path = subject._close_journal_path(fixture.wave.records, 1)
        journal = json.loads(journal_path.read_text(encoding="utf-8"))
        self.assertEqual(len(journal["cherry_picks"]), 1)
        retained = journal["writers"]["Agent 1"]["capture"]
        first_worktree = fixture.prepared.agents[0].worktree
        git(fixture.root, "worktree", "remove", "--force", str(first_worktree))

        resumed = fixture.producing_commits()

        self.assertEqual(len(resumed["writers"]), 2)
        self.assertEqual(resumed["head"], git(fixture.root, "rev-parse", "HEAD"))
        journal = json.loads(journal_path.read_text(encoding="utf-8"))
        self.assertEqual(journal["writers"]["Agent 1"]["capture"], retained)
        self.assertEqual(len(journal["cherry_picks"]), 2)

    def test_integration_close_reruns_after_a_writer_worktree_is_reclaimed(
        self,
    ) -> None:
        fixture = CloseFixture(self)
        closed = fixture.producing_commits()
        integration_base = closed["head"]
        git(fixture.root, "add", "--all", "--")
        git(
            fixture.root,
            "commit",
            "--quiet",
            "--allow-empty",
            "-m",
            "integration fixture",
        )

        first = fixture.run("--integration", "--integration-base", integration_base)
        journal_path = subject._close_journal_path(fixture.wave.records, 1)
        journal = json.loads(journal_path.read_text(encoding="utf-8"))
        retained = journal["writers"]["Agent 1"]["capture"]
        self.assertEqual(
            journal["writers"]["Agent 1"]["producing_commit"],
            retained["observed_head"],
        )
        git(
            fixture.root,
            "worktree",
            "remove",
            "--force",
            str(fixture.prepared.agents[0].worktree),
        )

        resumed = fixture.run("--integration", "--integration-base", integration_base)

        self.assertEqual(first["head"], resumed["head"])
        journal = json.loads(journal_path.read_text(encoding="utf-8"))
        self.assertEqual(retained, journal["writers"]["Agent 1"]["capture"])

    def test_completed_close_is_idempotent_and_rejects_divergent_history(self) -> None:
        fixture = CloseFixture(self)
        first = fixture.producing_commits()
        for agent in fixture.prepared.agents:
            git(fixture.root, "worktree", "remove", "--force", str(agent.worktree))

        second = fixture.producing_commits()

        self.assertEqual(second["head"], first["head"])
        (fixture.root / "after-close.txt").write_text("out of band\n", encoding="utf-8")
        git(fixture.root, "add", "after-close.txt")
        git(fixture.root, "commit", "--quiet", "-m", "out of band history")
        with self.assertRaisesRegex(subject.CodexWaveError, "CODEX_WAVE_CLOSE_BASE"):
            subject.close_wave(
                root=fixture.root,
                guide=fixture.wave.guide,
                wave=1,
                base=fixture.base,
                records=fixture.wave.records,
                worktrees=fixture.wave.worktrees,
                message_files=fixture.messages,
            )

    def test_failed_integration_recapture_keeps_the_previous_journal_capture(
        self,
    ) -> None:
        fixture = CloseFixture(self)
        first = fixture.producing_commits()
        git(fixture.root, "add", "--all")
        git(
            fixture.root,
            "commit",
            "--quiet",
            "--allow-empty",
            "-m",
            "integration fixture",
        )
        journal_path = subject._close_journal_path(fixture.wave.records, 1)
        before = journal_path.read_bytes()

        with (
            patch.object(
                round_evidence,
                "capture",
                side_effect=round_evidence.RoundEvidenceError(
                    "fixture recapture refusal"
                ),
            ),
            self.assertRaisesRegex(
                round_evidence.RoundEvidenceError, "fixture recapture refusal"
            ),
        ):
            subject.close_integration(
                root=fixture.root,
                guide=fixture.wave.guide,
                wave=1,
                base=fixture.base,
                records=fixture.wave.records,
                worktrees=fixture.wave.worktrees,
                integration_base=first["head"],
            )

        self.assertEqual(journal_path.read_bytes(), before)

    def test_close_journal_refuses_malformed_or_mismatched_bindings(self) -> None:
        fixture = CloseFixture(self)
        journal_path = subject._close_journal_path(fixture.wave.records, 1)
        journal_path.write_text("{broken", encoding="utf-8")
        with self.assertRaisesRegex(subject.CodexWaveError, "CODEX_WAVE_CLOSE_JOURNAL"):
            subject.close_wave(
                root=fixture.root,
                guide=fixture.wave.guide,
                wave=1,
                base=fixture.base,
                records=fixture.wave.records,
                worktrees=fixture.wave.worktrees,
                message_files=fixture.messages,
            )

        journal_path.unlink()
        fixture.producing_commits()
        with self.assertRaisesRegex(subject.CodexWaveError, "CODEX_WAVE_CLOSE_JOURNAL"):
            subject.close_wave(
                root=fixture.root,
                guide=fixture.wave.guide,
                wave=1,
                base=fixture.base,
                records=fixture.wave.records,
                worktrees=fixture.wave.worktrees,
                message_files=fixture.messages[1:],
                cards=("IMPL-2",),
            )

    def test_a_primary_checkout_past_the_wave_base_refuses_before_any_cherry_pick(
        self,
    ) -> None:
        fixture = CloseFixture(self)
        (fixture.root / "stage.md").write_text("stage row\n", encoding="utf-8")
        git(fixture.root, "add", "stage.md")
        git(fixture.root, "commit", "--quiet", "-m", "chore: stage row")
        moved = git(fixture.root, "rev-parse", "HEAD")

        with self.assertRaises(subject.CodexWaveError) as raised:
            subject.close_wave(
                root=fixture.root,
                guide=fixture.wave.guide,
                wave=1,
                base=fixture.base,
                records=fixture.wave.records,
                worktrees=fixture.wave.worktrees,
                message_files=fixture.messages,
            )
        self.assertIn("CODEX_WAVE_CLOSE_BASE", str(raised.exception))
        self.assertIn(
            "nothing may land on the primary checkout between cutting a writer's "
            "workspace and committing its bytes",
            str(raised.exception),
        )
        self.assertEqual(git(fixture.root, "rev-parse", "HEAD"), moved)
        for agent in fixture.prepared.agents:
            with self.subTest(worktree=agent.worktree.name):
                self.assertEqual(git(agent.worktree, "rev-parse", "HEAD"), fixture.base)

    def test_an_already_committed_worktree_is_accepted_when_its_tree_matches(
        self,
    ) -> None:
        first = CloseFixture(self)
        writer = first.prepared.agents[0]
        git(writer.worktree, "add", "--all", "--")
        git(writer.worktree, "commit", "--quiet", "-m", "the writer committed itself")
        committed = git(writer.worktree, "rev-parse", "HEAD")

        result = first.producing_commits()

        self.assertEqual(result["writers"][0]["producing_commit"], committed)
        self.assertEqual(
            git(first.root, "rev-list", "--count", f"{first.base}..HEAD"), "2"
        )

    def test_the_producing_commit_takes_the_checked_route_past_the_source_hook(
        self,
    ) -> None:
        # OP-02 (round 29): with the shipped hook active in every worktree of the
        # repository, an ordinary commit of a writer's source is refused, while the
        # close's producing commit — the checked verbatim route — still lands.
        fixture = CloseFixture(self)
        hooks = Path(subject.__file__).resolve().parents[1] / "hooks"
        git(fixture.root, "config", "core.hooksPath", str(hooks))
        writer = fixture.prepared.agents[0]
        git(writer.worktree, "add", "--all", "--")
        refused = subprocess.run(
            ["git", "-C", str(writer.worktree), "commit", "-q", "-m", "ordinary"],
            capture_output=True,
            text=True,
            check=False,
            env={**os.environ, "PLUMBRULE_PYTHON": sys.executable},
        )
        self.assertEqual(1, refused.returncode, refused.stdout + refused.stderr)
        self.assertIn("--commit-index", refused.stderr)

        result = fixture.producing_commits()

        self.assertEqual(2, len(result["writers"]))
        for closed in result["writers"]:
            self.assertNotEqual(fixture.base, closed["producing_commit"])
        self.assertEqual(
            git(fixture.root, "rev-list", "--count", f"{fixture.base}..HEAD"), "2"
        )

    def test_a_commit_that_does_not_deliver_the_captured_bytes_refuses(self) -> None:
        fixture = CloseFixture(self)
        measured = round_evidence.capture

        def drifted(root: Path, base: str, **keywords: Any) -> dict[str, Any]:
            snapshot = measured(root, base, **keywords)
            snapshot["produced_entries"] = {
                **snapshot["produced_entries"],
                "never-written.py": None,
            }
            return snapshot

        with (
            patch.object(round_evidence, "capture", drifted),
            self.assertRaises(subject.CodexWaveError) as raised,
        ):
            subject.close_wave(
                root=fixture.root,
                guide=fixture.wave.guide,
                wave=1,
                base=fixture.base,
                records=fixture.wave.records,
                worktrees=fixture.wave.worktrees,
                message_files=fixture.messages,
            )
        # OP-02 (round 29): the checked commit route refuses the phantom entry
        # before any commit exists — the index never held it — so the earlier
        # post-commit tree check is no longer the first line of defence.
        self.assertIn("CODEX_WAVE_CLOSE_COMMIT", str(raised.exception))
        self.assertIn("COMMIT_INDEX_MISMATCH", str(raised.exception))
        self.assertIn("never-written.py", str(raised.exception))
        self.assertIn("Agent 1", str(raised.exception))
        self.assertEqual(git(fixture.root, "rev-parse", "HEAD"), fixture.base)
        writer = fixture.prepared.agents[0]
        self.assertEqual(git(writer.worktree, "rev-parse", "HEAD"), fixture.base)

    def test_the_integration_invocation_refuses_an_unusable_integration_base(
        self,
    ) -> None:
        fixture = CloseFixture(self)
        fixture.producing_commits()
        git(
            fixture.root,
            "commit",
            "--quiet",
            "--allow-empty",
            "-m",
            "fixture integration commit",
        )
        for label, base, expected in (
            ("outside the history", "0" * 40, "CODEX_WAVE_GIT"),
            ("not a full SHA", "deadbee", "CODEX_WAVE_CLOSE_SHA"),
        ):
            with self.subTest(base=label):
                out, err = io.StringIO(), io.StringIO()
                with redirect_stdout(out), redirect_stderr(err):
                    code = subject.main(
                        fixture.arguments("--integration", "--integration-base", base)
                    )
                self.assertEqual(code, 1, out.getvalue())
                self.assertIn("codex wave close blocked", err.getvalue())
                self.assertIn(expected, err.getvalue())

    def test_the_integration_pass_refuses_a_dirty_primary_and_a_tier_mismatch(
        self,
    ) -> None:
        fixture = CloseFixture(self)
        first = fixture.producing_commits()
        stray = fixture.root / "unstaged.md"
        stray.write_text("an uncommitted orchestrator edit\n", encoding="utf-8")
        with self.assertRaises(subject.CodexWaveError) as dirty:
            subject.close_integration(
                root=fixture.root,
                guide=fixture.wave.guide,
                wave=1,
                base=fixture.base,
                records=fixture.wave.records,
                worktrees=fixture.wave.worktrees,
                integration_base=first["head"],
            )
        self.assertIn("CODEX_WAVE_DIRTY", str(dirty.exception))
        stray.unlink()

        # A launch that ignored its own plan: the wave gate still passes, and the tier
        # comparison is what stops the round — the second of the two gates, in order.
        borrowed = fixture.prepared.agents[1]
        rollout(
            fixture.prepared.agents[0].record,
            "worker:agent-1",
            borrowed.model,
            borrowed.effort,
        )
        record = fixture.root / "docs/impl-guides/report-impl-report-20260802-2330.md"
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(
            "# Implementation Report — wave fixture\n\n"
            "## Card results\n"
            "| Card | Outcome | Evidence |\n"
            "|---|---|---|\n"
            "| `docs/impl-guides/guide.md#IMPL-1` | implemented | commit |\n"
            "| `docs/impl-guides/guide.md#IMPL-2` | implemented | commit |\n\n"
            "## Handoff\n"
            "- Source: `docs/impl-guides/guide.md`\n"
            "- Scope: `docs/impl-guides/guide.md#{IMPL-1,IMPL-2}`\n"
            "- State: `implemented`\n"
            "- Evidence: `abc123`\n"
            "- Next: `none`\n",
            encoding="utf-8",
        )
        git(fixture.root, "add", "docs/impl-guides/report-impl-report-20260802-2330.md")
        git(fixture.root, "commit", "--quiet", "-m", "docs: round record")
        with self.assertRaises(subject.CodexWaveError) as mismatch:
            subject.close_integration(
                root=fixture.root,
                guide=fixture.wave.guide,
                wave=1,
                base=fixture.base,
                records=fixture.wave.records,
                worktrees=fixture.wave.worktrees,
                integration_base=first["head"],
            )
        self.assertIn("CODEX_WAVE_TIER", str(mismatch.exception))

    def test_the_message_files_must_match_the_wave_s_agents_one_for_one(self) -> None:
        fixture = CloseFixture(self)
        with self.assertRaises(subject.CodexWaveError) as raised:
            subject.close_wave(
                root=fixture.root,
                guide=fixture.wave.guide,
                wave=1,
                base=fixture.base,
                records=fixture.wave.records,
                worktrees=fixture.wave.worktrees,
                message_files=fixture.messages[:1],
            )
        self.assertIn("CODEX_WAVE_CLOSE_MESSAGES", str(raised.exception))
        self.assertEqual(git(fixture.root, "rev-parse", "HEAD"), fixture.base)

    def test_each_invocation_refuses_the_other_invocation_s_arguments(self) -> None:
        fixture = CloseFixture(self)
        for label, extra in (
            ("no message file", ()),
            (
                "a producing message on the integration pass",
                ("--integration", "--integration-base", fixture.base)
                + ("--message-file", str(fixture.messages[0])),
            ),
            ("no integration base", ("--integration",)),
        ):
            with self.subTest(invocation=label):
                err = io.StringIO()
                with (
                    redirect_stderr(err),
                    self.assertRaises(SystemExit) as raised,
                ):
                    subject.main(fixture.arguments(*extra))
                self.assertEqual(raised.exception.code, 2, err.getvalue())


def _prune_repository_fixture(directory: Path) -> Path:
    """A one-commit repository on branch ``main``, used only by prune fixtures."""

    root = directory / "prune-repo"
    root.mkdir()
    git(root, "init", "--quiet", "--initial-branch=main")
    git(root, "config", "user.email", "fixture@example.com")
    git(root, "config", "user.name", "Fixture")
    (root / "a.py").write_text("# a\n", encoding="utf-8")
    git(root, "add", ".")
    git(root, "commit", "--quiet", "-m", "root")
    return root


class CodexWavePruneTests(unittest.TestCase):
    """OP-04 (round 10): equivalent writer residue is removed by rule, unique is kept."""

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="cw-prune-")
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name).resolve()
        self.root = _prune_repository_fixture(self.directory)

    def worktree_paths(self) -> set[str | None]:
        return {
            entry.get("worktree") for entry in wave_driver._worktree_entries(self.root)
        }

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_a_missing_upstream_ref_names_the_upstream_option(self) -> None:
        git(self.root, "branch", "-m", "integration")
        root_commit = git(self.root, "rev-parse", "HEAD")
        writer = self.directory / "writer"
        git(
            self.root,
            "worktree",
            "add",
            "-b",
            "worktree-wf_writer",
            str(writer),
            root_commit,
        )

        with self.assertRaises(subject.CodexWaveError) as ancestor_error:
            subject._is_ancestor(self.root, root_commit, "main")

        worktrees_before_prune = self.worktree_paths()
        with self.assertRaises(subject.CodexWaveError) as prune_error:
            subject.prune_writers(root=self.root, upstream="main")

        for error in (ancestor_error.exception, prune_error.exception):
            self.assertTrue(str(error).startswith("CODEX_WAVE_PRUNE_ANCESTOR:"))
            self.assertIn("pass --upstream", str(error))
        self.assertEqual(self.worktree_paths(), worktrees_before_prune)

    def test_an_equivalent_worktree_is_removed_and_a_unique_one_is_kept(self) -> None:
        root_commit = git(self.root, "rev-parse", "HEAD")

        equivalent = self.directory / "equivalent"
        git(self.root, "worktree", "add", "--detach", str(equivalent), root_commit)

        unique = self.directory / "unique"
        git(self.root, "worktree", "add", "--detach", str(unique), root_commit)
        (unique / "unique.py").write_text("# unique\n", encoding="utf-8")
        git(unique, "add", ".")
        git(unique, "commit", "--quiet", "-m", "unique work")

        # `main` advances past the base commit, so the equivalent worktree's own
        # commit becomes a strict ancestor rather than the tip it was cut from.
        (self.root / "b.py").write_text("# b\n", encoding="utf-8")
        git(self.root, "add", ".")
        git(self.root, "commit", "--quiet", "-m", "main advances")

        result = subject.prune_writers(root=self.root, upstream="main")

        self.assertIn(str(equivalent), result["removed"])
        self.assertIn(str(unique), result["kept"])
        self.assertEqual(result["dirty_skipped"], [])
        remaining = self.worktree_paths()
        self.assertNotIn(str(equivalent), remaining)
        self.assertIn(str(unique), remaining)

    def test_a_dirty_worktree_is_reported_and_left_alone(self) -> None:
        root_commit = git(self.root, "rev-parse", "HEAD")
        dirty = self.directory / "dirty"
        git(self.root, "worktree", "add", "--detach", str(dirty), root_commit)
        (dirty / "a.py").write_text("# a\n# uncommitted\n", encoding="utf-8")

        result = subject.prune_writers(root=self.root, upstream="main")

        self.assertIn(str(dirty), result["dirty_skipped"])
        self.assertEqual(result["removed"], [])
        self.assertIn(str(dirty), self.worktree_paths())

    def test_a_parked_branch_worktree_is_never_touched(self) -> None:
        root_commit = git(self.root, "rev-parse", "HEAD")
        parked = self.directory / "parked"
        git(
            self.root,
            "worktree",
            "add",
            "-b",
            "wip/parked-thing",
            str(parked),
            root_commit,
        )

        result = subject.prune_writers(root=self.root, upstream="main")

        identities = {row["identity"] for row in result["dispositions"]}
        self.assertNotIn(str(parked), identities)
        self.assertIn(str(parked), self.worktree_paths())

    def test_keep_set_preserves_current_and_named_worktrees_and_reports_parked(
        self,
    ) -> None:
        root_commit = git(self.root, "rev-parse", "HEAD")
        current = self.directory / "current"
        git(self.root, "worktree", "add", "--detach", str(current), root_commit)
        held = self.directory / "held"
        git(self.root, "worktree", "add", "--detach", str(held), root_commit)
        parked = self.directory / "parked-codex"
        git(
            self.root,
            "worktree",
            "add",
            "-b",
            "codex/z",
            str(parked),
            root_commit,
        )
        git(self.root, "branch", "worktree-wf_x", root_commit)

        unique_path = self.directory / "unique-branch"
        git(
            self.root,
            "worktree",
            "add",
            "-b",
            "worktree-wf_y",
            str(unique_path),
            root_commit,
        )
        (unique_path / "unique.py").write_text("# unique\n", encoding="utf-8")
        git(unique_path, "add", ".")
        git(unique_path, "commit", "--quiet", "-m", "unique branch")
        git(self.root, "worktree", "remove", str(unique_path))

        (self.root / "b.py").write_text("# main advances\n", encoding="utf-8")
        git(self.root, "add", "b.py")
        git(self.root, "commit", "--quiet", "-m", "main advances")

        previous = Path.cwd()
        try:
            os.chdir(current)
            keep = {str(Path.cwd()): "current", str(held): "operator-held"}
            result = subject.prune_writers(root=self.root, upstream="main", keep=keep)
        finally:
            os.chdir(previous)

        self.assertIn(str(current), self.worktree_paths())
        self.assertIn(str(held), self.worktree_paths())
        self.assertIn(str(parked), self.worktree_paths())
        self.assertIn("worktree-wf_x", result["removed"])
        self.assertIn("worktree-wf_y", result["kept"])
        self.assertIn(str(current), result["kept"])
        self.assertIn(str(held), result["kept"])
        reasons = {row["identity"]: row.get("reason") for row in result["dispositions"]}
        self.assertEqual(reasons[str(current)], "current")
        self.assertEqual(reasons[str(held)], "operator-held")
        self.assertEqual(reasons[str(parked)], "parked")
        self.assertEqual(reasons["worktree-wf_y"], "unique")

    def test_an_orphaned_worktree_wf_branch_is_pruned_by_the_same_rule(self) -> None:
        root_commit = git(self.root, "rev-parse", "HEAD")

        equivalent_path = self.directory / "temp-equivalent"
        git(
            self.root,
            "worktree",
            "add",
            "-b",
            "worktree-wf_equivalent",
            str(equivalent_path),
            root_commit,
        )
        git(self.root, "worktree", "remove", str(equivalent_path))

        unique_path = self.directory / "temp-unique"
        git(
            self.root,
            "worktree",
            "add",
            "-b",
            "worktree-wf_unique",
            str(unique_path),
            root_commit,
        )
        (unique_path / "unique.py").write_text("# unique\n", encoding="utf-8")
        git(unique_path, "add", ".")
        git(unique_path, "commit", "--quiet", "-m", "unique work")
        git(self.root, "worktree", "remove", str(unique_path))

        result = subject.prune_writers(root=self.root, upstream="main")

        self.assertIn("worktree-wf_equivalent", result["removed"])
        self.assertIn("worktree-wf_unique", result["kept"])
        remaining_branches = git(
            self.root,
            "for-each-ref",
            "--format=%(refname:short)",
            "refs/heads/worktree-wf_*",
        ).splitlines()
        self.assertNotIn("worktree-wf_equivalent", remaining_branches)
        self.assertIn("worktree-wf_unique", remaining_branches)


TOOLKIT_REFERENCES = (
    launch_preconditions.WORKER_PROTOCOL_PATH,
    launch_preconditions.RUNTIME_CONTRACT_PATH,
)
#: The GPT-6 cell of the contract's `economy` row. Replacing it routes economy to Sol,
#: so a contract carrying the replacement does not authorise the Luna collapse.
ECONOMY_AT_LUNA = (
    "| Luna at `high` when offered, else its strongest accepted effort ($0.10/$0.50) |"
)
ECONOMY_AT_SOL = "| Sol at its strongest accepted effort ($2/$10) |"


def shipped_reference(relative: str) -> str:
    path = (
        launch_preconditions.RUNTIME_EXECUTION_CONTRACT
        if relative == launch_preconditions.RUNTIME_CONTRACT_PATH
        else subject.TOOLKIT_ROOT / relative
    )
    return path.read_text(encoding="utf-8")


def legacy_collapse_contract(case: unittest.TestCase, directory: Path) -> None:
    """Exercise historical Luna collapse against a real pre-Pareto GPT column."""
    text = shipped_reference(launch_preconditions.RUNTIME_CONTRACT_PATH)
    text = text.replace("| Terra at `low` (`gpt-6.1-terra`, 6.1) |", ECONOMY_AT_LUNA)
    text = text.replace(
        "| Sol at `low` (`gpt-6.2-sol`, 6.2; `default`) → Sol at `medium` (`promoted`) |",
        "| Luna at its strongest accepted effort → Sol at its strongest accepted effort |",
    )
    text = text.replace(
        "`gpt-6.1-terra`, `gpt-6.2-sol`, and", "`gpt-6-luna`, `gpt-6.1-sol`, and"
    )
    path = directory / "legacy-runtime.md"
    path.write_text(text, encoding="utf-8")
    case.enterContext(
        patch.object(launch_preconditions, "RUNTIME_EXECUTION_CONTRACT", path)
    )
    case.enterContext(
        patch.object(subject, "read_runtime_contract", lambda root: path.read_text())
    )


def economy_at_sol() -> str:
    contract = shipped_reference(launch_preconditions.RUNTIME_CONTRACT_PATH)
    if contract.count(ECONOMY_AT_LUNA) != 1:
        raise AssertionError("the shipped contract no longer carries its economy cell")
    return contract.replace(ECONOMY_AT_LUNA, ECONOMY_AT_SOL)


#: When a fixture toolkit's commits are dated: before any launch a test makes, since
#: only a toolkit commit no later than the launch can be its contract's source.
TOOLKIT_EPOCH = datetime(2026, 1, 1, tzinfo=UTC)


def _dated_commit(root: Path, message: str, instant: datetime) -> None:
    stamp = instant.isoformat()
    subprocess.run(
        ["git", "commit", "--quiet", "-m", message],
        cwd=root,
        env={**os.environ, "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp},
        capture_output=True,
        check=True,
    )


def toolkit_fixture(
    directory: Path,
    *revisions: Mapping[str, str],
    first: Mapping[str, str] | None = None,
    later: Sequence[Mapping[str, str]] = (),
) -> Path:
    """A toolkit repository of real commits, independent of this checkout's history.

    Its first commit carries this toolkit's two reference files (the worker protocol
    whose digest every rendered brief embeds, and the runtime contract), with any
    *first* replacement; each revision is one further commit of replaced text. All
    of those are dated before any launch; each of *later* is committed an hour
    after now, so strictly after every launch the test already made.
    """

    root = directory / "toolkit"
    root.mkdir()
    git(root, "init", "--quiet")
    git(root, "config", "user.email", "fixture@example.com")
    git(root, "config", "user.name", "Fixture")
    for relative in TOOLKIT_REFERENCES:
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(
            (first or {}).get(relative, shipped_reference(relative)).encode("utf-8")
        )
    git(root, "add", ".")
    _dated_commit(root, "toolkit", TOOLKIT_EPOCH)
    after = datetime.now(UTC) + timedelta(hours=1)
    dated = [
        *(
            (revision, TOOLKIT_EPOCH + timedelta(minutes=n))
            for n, revision in enumerate(revisions, 1)
        ),
        *(
            (revision, after + timedelta(minutes=n))
            for n, revision in enumerate(later, 1)
        ),
    ]
    for number, (revision, instant) in enumerate(dated, 1):
        for relative, text in revision.items():
            (root / relative).write_bytes(text.encode("utf-8"))
        git(root, "add", ".")
        _dated_commit(root, f"revision {number}", instant)
    return root


def blob(text: str) -> str:
    return launch_preconditions.git_blob_oid(text.encode("utf-8"))


def luna_without_high_catalogue() -> dict[str, Any]:
    """The fixture `model/list` whose Luna offers no `high`, so `economy` is `max`."""

    catalogue = model_catalogue_fixture()
    catalogue["data"] = [
        row for row in catalogue["data"] if row["model"] != "gpt-6.2-sol"
    ]
    for row in catalogue["data"]:
        if row["model"] == "gpt-6-luna":
            row["supportedReasoningEfforts"] = [
                effort
                for effort in row["supportedReasoningEfforts"]
                if effort["reasoningEffort"] != "high"
            ]
    return catalogue


class MixedTierWave:
    """One launched wave whose `standard` and `economy` agents share one pair.

    The plan is the wave fixture's own, with Agent 1 assigned `standard`; the
    catalogue lists `gpt-6-luna` up to `max` without `high` (the fast-tier
    `economy` effort is `high` only when offered), so the contract resolves both
    agents to Luna at its strongest effort. With ``high_offered`` the catalogue
    keeps `high` and the two agents resolve distinct pairs. The launch goes
    through the public `execute_wave` against a fake app server writing faithful
    rollouts.
    """

    def __init__(self, case: unittest.TestCase, *, high_offered: bool = False) -> None:
        self.case = case
        self.fixture = WaveFixture(case)
        legacy_collapse_contract(case, self.fixture.directory)
        guide = self.fixture.guide.read_text(encoding="utf-8")
        planned = "complexity: L — reasoning: high"
        if guide.count(planned) != 1:
            raise AssertionError("the wave fixture no longer assigns Agent 1 high")
        self.fixture.guide.write_text(
            guide.replace(planned, "complexity: L — reasoning: standard"),
            encoding="utf-8",
        )
        git(self.fixture.root, "commit", "--quiet", "--all", "-m", "mixed tiers")
        self.fixture.base = git(self.fixture.root, "rev-parse", "HEAD")
        self.fixture.refresh_prompts()
        server = WaveServer(
            agents=2,
            faithful=True,
            model_list=model_catalogue_fixture()
            if high_offered
            else luna_without_high_catalogue(),
        )
        case.addCleanup(server.close)
        with redirect_stdout(io.StringIO()):
            self.result = subject.execute_wave(
                execution_budget=self.fixture.budget(),
                root=self.fixture.root,
                guide=self.fixture.guide,
                wave=1,
                base=self.fixture.base,
                records=self.fixture.records,
                worktrees=self.fixture.worktrees,
                socket_path=server.path,
                timeout=10,
                prompt_files=self.fixture.prompts[:2],
                skip_declarations=["admission=calibration fixture has no prior round"],
            )
        self.serial = 0

    @property
    def directory(self) -> Path:
        return self.fixture.directory

    def toolkit(
        self,
        *revisions: Mapping[str, str],
        later: Sequence[Mapping[str, str]] = (),
        **first: str,
    ) -> Path:
        self.serial += 1
        directory = self.directory / f"toolkit-{self.serial}"
        directory.mkdir()
        return toolkit_fixture(
            directory,
            *revisions,
            first={launch_preconditions.RUNTIME_CONTRACT_PATH: first["contract"]}
            if "contract" in first
            else None,
            later=later,
        )

    def variant(self, name: str) -> Path:
        """A copy of the records whose calls name the copied catalogue."""

        target = self.directory / f"records-{name}"
        shutil.copytree(self.fixture.records, target)
        calls_path = target / launch_preconditions.LAUNCH_CALLS_NAME
        calls = json.loads(calls_path.read_text(encoding="utf-8"))
        for call in calls:
            call["catalogue"] = str(target / "model-list.json")
        calls_path.write_text(json.dumps(calls), encoding="utf-8")
        return target

    def edit_declaration(self, records: Path, edit: Any) -> None:
        path = records / tier_honouring.RESOLUTION_FILENAME
        payload = json.loads(path.read_text(encoding="utf-8"))
        edit(payload)
        path.write_text(json.dumps(payload), encoding="utf-8")

    def legacy(self, records: Path) -> None:
        """The shape `3f886a5` launched: no prompt binding and no typed calibration."""

        self.unbind(records)

        def strip(payload: dict[str, Any]) -> None:
            for entry in payload["agents"]:
                del entry["calibration"]

        self.edit_declaration(records, strip)

    def unbind(self, records: Path) -> None:
        """Remove the prompt binding everywhere the launch records its prompt.

        What remains is a launch no `codex_wave` binding reached, such as a writer
        launched directly through `codex_thread.py`: calls.json, the declaration
        and the rollout Codex wrote all carry the generated brief alone.
        """

        def brief(prompt: str) -> str:
            return prompt[: prompt.rindex("\n" + BINDING_HEAD)]

        def strip(argv: list[str]) -> list[str]:
            index = argv.index("--prompt") + 1
            return [*argv[:index], brief(argv[index]), *argv[index + 1 :]]

        calls_path = records / launch_preconditions.LAUNCH_CALLS_NAME
        calls = json.loads(calls_path.read_text(encoding="utf-8"))
        for call in calls:
            call["argv"] = strip(call["argv"])
            call["launcher"]["argv"] = strip(call["launcher"]["argv"])
        calls_path.write_text(json.dumps(calls), encoding="utf-8")

        def declaration(payload: dict[str, Any]) -> None:
            for entry in payload["agents"]:
                entry["launcher"]["argv"] = strip(entry["launcher"]["argv"])

        self.edit_declaration(records, declaration)
        for record in ("agent-1-native.jsonl", "agent-2-native.jsonl"):
            rows = self.rollout_rows(records, record)
            for row in rows:
                item = row["payload"].get("item")
                if isinstance(item, dict) and item.get("type") == "UserMessage":
                    for part in item["content"]:
                        part["text"] = brief(part["text"])
            self.replace_rollout(records, record, rows)

    def rollout_rows(self, records: Path, record: str) -> list[dict[str, Any]]:
        manifest = json.loads((records / record).read_text(encoding="utf-8"))
        return [
            json.loads(line)
            for line in Path(manifest["path"]).read_text(encoding="utf-8").splitlines()
        ]

    def replace_rollout(
        self, records: Path, record: str, rows: Sequence[Mapping[str, Any]]
    ) -> None:
        manifest_path = records / record
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        rollout_path = records.parent / f"{records.name}-{record}-rollout.jsonl"
        rollout_path.write_text(
            "".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8"
        )
        manifest["path"] = str(rollout_path)
        manifest_path.write_text(json.dumps(manifest) + "\n", encoding="utf-8")

    def reading(
        self, records: Path, toolkit: Path, guide: Path | None = None
    ) -> tuple[int, list[tuple[str, str, str | None]]]:
        """Run the public tier check; return its exit and each row's calibration line."""

        out, err = io.StringIO(), io.StringIO()
        with (
            patch.object(launch_preconditions, "TOOLKIT_ROOT", toolkit),
            redirect_stdout(out),
            redirect_stderr(err),
        ):
            code = tier_honouring.main(
                [
                    "report",
                    "--guide",
                    str(guide or self.fixture.guide),
                    "--records",
                    str(records),
                    "--wave",
                    "1",
                    "--json",
                ]
            )
        payload = json.loads(out.getvalue())
        return code, [
            (
                row["agent"],
                row["verdict"],
                next(
                    (note for note in row["notes"] if note.startswith("calibrat")),
                    None,
                ),
            )
            for row in payload["rows"]
        ]


def refused(reason: str) -> str:
    return f"calibration refused: {reason}"


#: The binding line's fixed text, spelled out here rather than read from the tool,
#: so a change to what a launched prompt carries is a visible change to this test.
BINDING_HEAD = "Launch calibration SHA256: sha256:"
BINDING_TAIL = (
    " (launch evidence the orchestrator's tier check re-reads; it asks nothing of "
    "you)\n"
)


def calibration_digest(calibration: Mapping[str, str]) -> str:
    """SHA-256 of the object's canonical JSON, computed without the tool."""

    return hashlib.sha256(
        json.dumps(calibration, sort_keys=True, separators=(",", ":")).encode("ascii")
    ).hexdigest()


def launched_prompt(rows: Sequence[Mapping[str, Any]]) -> str:
    """The one user prompt a faithful rollout records the runtime received."""

    (prompt,) = [
        "".join(part["text"] for part in row["payload"]["item"]["content"])
        for row in rows
        if row["type"] == "event_msg"
        and row["payload"]["type"] == "item_completed"
        and row["payload"]["item"]["type"] == "UserMessage"
    ]
    return prompt


def prompt_argument(argv: Sequence[str]) -> str:
    return argv[list(argv).index("--prompt") + 1]


class CodexWaveTierCalibrationTests(unittest.TestCase):
    """A contract-derived tier collapse passes tier honouring only with evidence.

    Regression for the Asystent wave-2 launch: `standard/default` and
    `economy/default` both resolve to `gpt-6-luna/max`, `tools/codex_wave.py`
    launched them correctly, and `tools/tier_honouring.py` still reported the
    collapse because nothing it recognised proved the pair was the contract's.
    """

    LUNA = ("gpt-6-luna", "max")

    def test_the_public_wave_generator_declares_evidence_the_tier_check_verifies(
        self,
    ) -> None:
        wave = MixedTierWave(self)
        declaration = json.loads(
            Path(wave.result["declaration"]).read_text(encoding="utf-8")
        )
        catalogue = Path(wave.result["catalogue"]).read_bytes()
        contract = shipped_reference(launch_preconditions.RUNTIME_CONTRACT_PATH)
        calibrations = [
            {
                "schema": launch_preconditions.CODEX_LAUNCH_CALIBRATION_SCHEMA,
                "tier": tier,
                "profile": "default",
                "model": "gpt-6-luna",
                "effort": "max",
                "contract_blob": blob(contract),
                "catalogue_sha256": hashlib.sha256(catalogue).hexdigest(),
            }
            for tier in ("standard", "economy")
        ]
        self.assertEqual(
            [entry["calibration"] for entry in declaration["agents"]], calibrations
        )
        self.assertEqual(
            [(row["model"], row["effort"]) for row in wave.result["agents"]],
            [self.LUNA, self.LUNA],
        )
        # The launched prompt is the generated brief, one blank line and the line
        # binding that agent's calibration; calls.json, the declaration and the
        # rollout the runtime wrote all carry exactly those bytes.
        calls = json.loads(Path(wave.result["calls"]).read_text(encoding="utf-8"))
        bound = [
            brief.read_text(encoding="utf-8")
            + "\n"
            + BINDING_HEAD
            + calibration_digest(calibration)
            + BINDING_TAIL
            for brief, calibration in zip(
                wave.fixture.prompts[:2], calibrations, strict=True
            )
        ]
        self.assertEqual(
            [
                (
                    prompt_argument(call["argv"]),
                    prompt_argument(entry["launcher"]["argv"]),
                    launched_prompt(
                        wave.rollout_rows(wave.fixture.records, entry["record"])
                    ),
                )
                for call, entry in zip(calls, declaration["agents"], strict=True)
            ],
            [(prompt, prompt, prompt) for prompt in bound],
        )
        toolkit = wave.toolkit()
        code, rows = wave.reading(wave.fixture.records, toolkit)
        self.assertEqual(code, tier_honouring.EXIT_OK, rows)
        self.assertEqual(
            [(agent, verdict) for agent, verdict, _ in rows],
            [("Agent 1", "agree"), ("Agent 2", "agree")],
        )
        digest = hashlib.sha256(
            shipped_reference(launch_preconditions.WORKER_PROTOCOL_PATH).encode()
        ).hexdigest()
        self.assertEqual(
            [note for _, _, note in rows],
            [
                f"calibrated: {tier}/default -> gpt-6-luna/max under contract "
                f"{blob(contract)[:12]} (one of 1 at 1 commits up to the launch "
                f"carrying worker protocol sha256:{digest[:12]}); contract and "
                f"catalogue sha256:{hashlib.sha256(catalogue).hexdigest()[:12]} "
                "bound in the launched prompt"
                for tier in ("standard", "economy")
            ],
        )

    def test_an_economy_agent_at_luna_high_agrees_and_the_same_wave_at_max_does_not(
        self,
    ) -> None:
        wave = MixedTierWave(self, high_offered=True)
        self.assertEqual(
            [(row["model"], row["effort"]) for row in wave.result["agents"]],
            [self.LUNA, ("gpt-6-luna", "high")],
        )
        toolkit = wave.toolkit()
        code, rows = wave.reading(wave.fixture.records, toolkit)
        self.assertEqual(code, tier_honouring.EXIT_OK, rows)
        self.assertEqual(
            [(agent, verdict) for agent, verdict, _ in rows],
            [("Agent 1", "agree"), ("Agent 2", "agree")],
        )
        # The same economy agent declared at `max` disagrees with the launch the
        # contract resolved at `high`, since Luna offers it.
        target = wave.variant("economy-at-max")

        def at_max(payload: dict[str, Any]) -> None:
            payload["agents"][1]["declared_effort"] = "max"

        wave.edit_declaration(target, at_max)
        code, rows = wave.reading(target, toolkit)
        self.assertEqual(code, tier_honouring.EXIT_MISMATCH, rows)
        self.assertEqual(
            [(agent, verdict) for agent, verdict, _ in rows],
            [("Agent 1", "agree"), ("Agent 2", "mismatch")],
        )

    def test_every_altered_or_foreign_fact_refuses_the_collapse(self) -> None:
        wave = MixedTierWave(self)
        toolkit = wave.toolkit(
            {
                launch_preconditions.WORKER_PROTOCOL_PATH: shipped_reference(
                    launch_preconditions.WORKER_PROTOCOL_PATH
                )
                + "\nA later protocol revision.\n",
                launch_preconditions.RUNTIME_CONTRACT_PATH: economy_at_sol(),
            }
        )
        worktrees = [row["worktree"] for row in wave.result["agents"]]
        mismatch = tier_honouring.EXIT_MISMATCH
        rebound = [
            refused(
                "the declaration's calibration is not the one its launched prompt "
                f"binds (sha256:{calibration_digest(entry['calibration'])[:12]})"
            )
            for entry in json.loads(
                Path(wave.result["declaration"]).read_text(encoding="utf-8")
            )["agents"]
        ]

        def calibration(field: str, value: str) -> Any:
            def edit(payload: dict[str, Any]) -> None:
                payload["agents"][0]["calibration"][field] = value

            return edit

        def both_blobs(value: str) -> Any:
            def edit(payload: dict[str, Any]) -> None:
                for entry in payload["agents"]:
                    entry["calibration"]["contract_blob"] = value

            return edit

        def exec_route(payload: dict[str, Any]) -> None:
            payload["agents"][0]["launcher"]["route"] = "exec"

        def other_effort(target: Path) -> None:
            rows = wave.rollout_rows(target, "agent-1-native.jsonl")
            (turn,) = {
                row["payload"]["turn_id"]
                for row in rows
                if row["type"] == "event_msg"
                and row["payload"]["type"] == "task_started"
            }
            wave.replace_rollout(
                target,
                "agent-1-native.jsonl",
                [
                    *rows,
                    {
                        "type": "turn_context",
                        "timestamp": datetime.now(UTC).isoformat(),
                        "payload": {
                            "turn_id": turn,
                            "model": "gpt-6-luna",
                            "effort": "high",
                        },
                    },
                ],
            )

        cases: list[tuple[str, str, Any, list[tuple[str, str, str | None]]]] = [
            (
                "tier",
                "the declared calibration tier is altered",
                lambda target: wave.edit_declaration(
                    target, calibration("tier", "high")
                ),
                [
                    (
                        "Agent 1",
                        "mismatch",
                        refused("the calibration's tier 'high' is not 'standard'"),
                    ),
                    ("Agent 2", "mismatch", None),
                ],
            ),
            (
                "foreign-contract",
                "contract_blob is edited to a contract whose protocol digest differs",
                lambda target: wave.edit_declaration(
                    target, both_blobs(blob(economy_at_sol()))
                ),
                [
                    (agent, "mismatch", reason)
                    for agent, reason in zip(
                        ("Agent 1", "Agent 2"), rebound, strict=True
                    )
                ],
            ),
            (
                "unknown-contract",
                "contract_blob is edited to an unknown blob",
                lambda target: wave.edit_declaration(target, both_blobs("0" * 40)),
                [
                    (agent, "mismatch", reason)
                    for agent, reason in zip(
                        ("Agent 1", "Agent 2"), rebound, strict=True
                    )
                ],
            ),
            (
                "catalogue",
                "the catalogue changed after the launch",
                lambda target: (target / "model-list.json").write_text(
                    json.dumps(model_catalogue_fixture(), indent=4), encoding="utf-8"
                ),
                [
                    (
                        agent,
                        "mismatch",
                        refused(
                            f"the catalogue {wave.directory}/records-catalogue/"
                            "model-list.json no longer hashes to the prompt-bound "
                            "catalogue_sha256"
                        ),
                    )
                    for agent in ("Agent 1", "Agent 2")
                ],
            ),
            (
                "cards",
                "the plan's cards differ from the launch call's",
                lambda target: _edit_call(target, 0, cards=["IMPL-3"]),
                [
                    (
                        "Agent 1",
                        "mismatch",
                        refused(
                            "the plan assigns Agent 1 IMPL-1, but calls.json "
                            "records IMPL-3"
                        ),
                    ),
                    ("Agent 2", "mismatch", None),
                ],
            ),
            (
                "swapped",
                "the two agents' launch evidence is swapped",
                _swap_manifests,
                [
                    (
                        "Agent 1",
                        "mismatch",
                        refused(
                            f"the rollout ran in {worktrees[1]!r}, not the declared "
                            f"--cd {worktrees[0]!r}"
                        ),
                    ),
                    (
                        "Agent 2",
                        "mismatch",
                        refused(
                            f"the rollout ran in {worktrees[0]!r}, not the declared "
                            f"--cd {worktrees[1]!r}"
                        ),
                    ),
                ],
            ),
            (
                "second-context",
                "one turn_context launched another effort",
                other_effort,
                [
                    (
                        "Agent 1",
                        "mismatch",
                        refused(
                            "a turn_context launched effort=high, model=gpt-6-luna, "
                            "not the declared model=gpt-6-luna effort=max"
                        ),
                    ),
                    ("Agent 2", "mismatch", None),
                ],
            ),
            (
                "exec",
                "the declaration names the exec route",
                lambda target: wave.edit_declaration(target, exec_route),
                [
                    (
                        "Agent 1",
                        "mismatch",
                        refused(launch_preconditions.EXEC_ROUTE_REFUSAL),
                    ),
                    ("Agent 2", "mismatch", None),
                ],
            ),
        ]
        for slug, name, mutate, expected in cases:
            with self.subTest(name):
                target = wave.variant(slug)
                mutate(target)
                code, rows = wave.reading(target, toolkit)
                self.assertEqual(
                    (code, _without_calibrated(rows)), (mismatch, expected)
                )

    def test_the_launch_itself_must_agree_with_its_declaration(self) -> None:
        wave = MixedTierWave(self)
        toolkit = wave.toolkit()
        guide_copy = wave.directory / "guide-copy.md"
        guide_copy.write_bytes(wave.fixture.guide.read_bytes())

        with self.subTest("the checked guide is not the declaration's guide"):
            code, rows = wave.reading(wave.fixture.records, toolkit, guide_copy)
            self.assertEqual(
                (code, rows),
                (
                    tier_honouring.EXIT_MISMATCH,
                    [
                        (
                            agent,
                            "mismatch",
                            refused(
                                f"the declaration's guide {str(wave.fixture.guide)!r} "
                                "does not resolve to the checked guide "
                                f"{str(guide_copy)!r}"
                            ),
                        )
                        for agent in ("Agent 1", "Agent 2")
                    ],
                ),
            )

        with self.subTest("the declared tier is altered"):
            target = wave.variant("tier")

            def altered(payload: dict[str, Any]) -> None:
                payload["agents"][0]["assigned_tier"] = "high"

            wave.edit_declaration(target, altered)
            code, rows = wave.reading(target, toolkit)
            # The altered row mismatches outright; the pair it still shares with
            # the other tier is then an uncalibrated collapse for both.
            self.assertEqual(
                (code, [verdict for _, verdict, _ in rows]),
                (tier_honouring.EXIT_MISMATCH, ["mismatch", "mismatch"]),
            )

        with self.subTest("the declared pair is altered"):
            target = wave.variant("pair")

            def repaired(payload: dict[str, Any]) -> None:
                payload["agents"][1]["declared_effort"] = "high"

            wave.edit_declaration(target, repaired)
            code, rows = wave.reading(target, toolkit)
            self.assertEqual(
                (code, [verdict for _, verdict, _ in rows]),
                (tier_honouring.EXIT_MISMATCH, ["mismatch", "mismatch"]),
            )

        with self.subTest("the rollout launched a different effort"):
            target = wave.variant("effort")
            rows_before = wave.rollout_rows(target, "agent-2-native.jsonl")
            for row in rows_before:
                if row["type"] == "turn_context":
                    row["payload"]["effort"] = "high"
                    row["payload"]["collaboration_mode"]["settings"][
                        "reasoning_effort"
                    ] = "high"
            wave.replace_rollout(target, "agent-2-native.jsonl", rows_before)
            code, rows = wave.reading(target, toolkit)
            self.assertEqual(
                (code, [verdict for _, verdict, _ in rows]),
                (tier_honouring.EXIT_MISMATCH, ["agree", "mismatch"]),
            )

    def test_a_legacy_declaration_is_accepted_only_by_unanimous_contracts(
        self,
    ) -> None:
        wave = MixedTierWave(self)
        contract = shipped_reference(launch_preconditions.RUNTIME_CONTRACT_PATH)
        prose = contract + "\nA prose revision that routes nothing differently.\n"
        target = wave.variant("legacy")
        wave.legacy(target)

        with self.subTest("every candidate contract agrees"):
            toolkit = wave.toolkit({launch_preconditions.RUNTIME_CONTRACT_PATH: prose})
            code, rows = wave.reading(target, toolkit)
            self.assertEqual(
                (code, rows),
                (
                    tier_honouring.EXIT_OK,
                    [
                        (
                            agent,
                            "agree",
                            "calibrated (legacy: catalogue not digest-bound; contract "
                            "by protocol-digest unanimity over 2 commits/2 "
                            f"contracts up to the launch): {tier}/default -> "
                            "gpt-6-luna/max",
                        )
                        for agent, tier in (
                            ("Agent 1", "standard"),
                            ("Agent 2", "economy"),
                        )
                    ],
                ),
            )

        with self.subTest("a toolkit commit after the launch neither grants nor flips"):
            # TIER-CAL-03: the launch's own contract is committed before it; a
            # later commit keeps the protocol and routes economy to Sol. It cannot
            # have produced this launch, so the honest acceptance stands.
            toolkit = wave.toolkit(
                later=[{launch_preconditions.RUNTIME_CONTRACT_PATH: economy_at_sol()}]
            )
            code, rows = wave.reading(target, toolkit)
            self.assertEqual(
                (code, rows),
                (
                    tier_honouring.EXIT_OK,
                    [
                        (
                            agent,
                            "agree",
                            "calibrated (legacy: catalogue not digest-bound; contract "
                            "by protocol-digest unanimity over 1 commits/1 "
                            f"contracts up to the launch): {tier}/default -> "
                            "gpt-6-luna/max",
                        )
                        for agent, tier in (
                            ("Agent 1", "standard"),
                            ("Agent 2", "economy"),
                        )
                    ],
                ),
            )

        with self.subTest("two candidate contracts disagree"):
            toolkit = wave.toolkit(
                {launch_preconditions.RUNTIME_CONTRACT_PATH: economy_at_sol()}
            )
            code, rows = wave.reading(target, toolkit)
            self.assertEqual(
                (code, _without_calibrated(rows)),
                (
                    tier_honouring.EXIT_MISMATCH,
                    [
                        ("Agent 1", "mismatch", None),
                        (
                            "Agent 2",
                            "mismatch",
                            refused(
                                "the 2 candidate contracts disagree on economy/default: "
                                f"{blob(economy_at_sol())[:12]}->gpt-6.1-sol/ultra, "
                                f"{blob(contract)[:12]}->gpt-6-luna/max"
                            ),
                        ),
                    ],
                ),
            )

        with self.subTest("a resolved reason without evidence grants nothing"):
            stale = wave.variant("stale")
            wave.legacy(stale)
            later = datetime.now(UTC).timestamp() + 3600
            os.utime(stale / "model-list.json", (later, later))
            toolkit = wave.toolkit()
            code, rows = wave.reading(stale, toolkit)
            self.assertEqual(
                (code, rows),
                (
                    tier_honouring.EXIT_MISMATCH,
                    [
                        (
                            agent,
                            "mismatch",
                            refused(
                                f"the catalogue {stale}/model-list.json was modified "
                                "after declared_at"
                            ),
                        )
                        for agent in ("Agent 1", "Agent 2")
                    ],
                ),
            )

        with self.subTest("an operator pair on rows the contract does not collapse"):
            directed = wave.variant("directed")
            wave.legacy(directed)

            def operator_pair(payload: dict[str, Any]) -> None:
                for entry in payload["agents"]:
                    entry["resolution_reason"] = "operator pair: hand-added"

            wave.edit_declaration(directed, operator_pair)
            toolkit = wave.toolkit(contract=economy_at_sol())
            out, err = io.StringIO(), io.StringIO()
            with (
                patch.object(launch_preconditions, "TOOLKIT_ROOT", toolkit),
                redirect_stdout(out),
                redirect_stderr(err),
            ):
                code = tier_honouring.main(
                    [
                        "report",
                        "--guide",
                        str(wave.fixture.guide),
                        "--records",
                        str(directed),
                        "--json",
                    ]
                )
            payload = json.loads(out.getvalue())
            self.assertEqual(
                (
                    code,
                    [
                        (row["verdict"], [n for n in row["notes"] if "operator" in n])
                        for row in payload["rows"]
                    ],
                ),
                (
                    tier_honouring.EXIT_REFUSED,
                    [
                        (
                            "refused",
                            [
                                "resolution reason: operator pair: hand-added",
                                "operator pair not honoured: runtime codex has no "
                                "operator-pair launch route, so the declared reason "
                                "grants nothing",
                            ],
                        )
                    ]
                    * 2,
                ),
            )
            self.assertTrue(payload["refusals"])

    def test_a_contract_resolving_another_pair_refuses_the_declared_launch(
        self,
    ) -> None:
        # No operator-pair reason: both legacy rows reach the calibration loop,
        # whose only candidate contract routes economy/default to Sol.
        wave = MixedTierWave(self)
        target = wave.variant("foreign-pair")
        wave.legacy(target)
        code, rows = wave.reading(target, wave.toolkit(contract=economy_at_sol()))
        self.assertEqual(
            (code, _without_calibrated(rows)),
            (
                tier_honouring.EXIT_MISMATCH,
                [
                    ("Agent 1", "mismatch", None),
                    (
                        "Agent 2",
                        "mismatch",
                        refused(
                            "the contract resolves economy/default to "
                            "gpt-6.1-sol/ultra, not the declared and launched "
                            "gpt-6-luna/max"
                        ),
                    ),
                ],
            ),
        )

    def test_declare_admits_only_the_binding_of_the_calibration_it_records(
        self,
    ) -> None:
        """The declaring gate strips a binding only when it binds its own object.

        `declare` recomputes each agent's calibration from the contract and the
        catalogue file; a launched prompt binding any other object is refused
        before dispatch, so a declaration never records a calibration its launch
        does not carry.
        """

        fixture = WaveFixture(self)
        bound: list[dict[str, str]] = []

        def foreign(prompt: str, calibration: Mapping[str, str]) -> str:
            bound.append({**calibration, "tier": "high"})
            return launch_preconditions.bind_launch_calibration(prompt, bound[-1])

        with (
            patch.object(subject, "bind_launch_calibration", foreign),
            self.assertRaises(round_evidence.RoundEvidenceError) as raised,
        ):
            subject.prepare_wave(
                execution_budget=fixture.budget(wave=2),
                root=fixture.root,
                guide=fixture.guide,
                wave=2,
                base=fixture.base,
                catalogue=model_catalogue_fixture(),
                records=fixture.records,
                worktrees=fixture.worktrees,
                prompt_files=fixture.prompts[2:],
            )
        (calibration,) = bound
        self.assertEqual(
            (
                str(raised.exception),
                (fixture.records / tier_honouring.RESOLUTION_FILENAME).exists(),
            ),
            (
                "LAUNCH_CALIBRATION_UNBOUND: the launched prompt binds calibration "
                f"sha256:{calibration_digest(calibration)[:12]}, not the calibration "
                "this declaration records; " + next_step(round_evidence.ROUTE_DECLARE),
                False,
            ),
        )

    def test_an_edited_declaration_cannot_choose_the_contract_or_catalogue(
        self,
    ) -> None:
        """TIER-CAL-01/02: the declaration is editable; the launched prompt is not.

        Every declaration fact a reviewer rebuilt from public data (a contract's
        blob id, a catalogue's digest) is bound by the digest the runtime-written
        prompt carries, so a rebuilt object no longer matches it.
        """

        wave = MixedTierWave(self)
        contract = shipped_reference(launch_preconditions.RUNTIME_CONTRACT_PATH)
        protocol = hashlib.sha256(
            shipped_reference(launch_preconditions.WORKER_PROTOCOL_PATH).encode()
        ).hexdigest()[:12]
        prose = contract + "\nA prose revision that routes nothing differently.\n"
        agents = ("Agent 1", "Agent 2")
        rebound = [
            refused(
                "the declaration's calibration is not the one its launched prompt "
                f"binds (sha256:{calibration_digest(entry['calibration'])[:12]})"
            )
            for entry in json.loads(
                Path(wave.result["declaration"]).read_text(encoding="utf-8")
            )["agents"]
        ]

        def every_calibration(field: str, value: str) -> Any:
            def edit(payload: dict[str, Any]) -> None:
                for entry in payload["agents"]:
                    entry["calibration"][field] = value

            return edit

        with self.subTest("an edited contract_blob cannot turn a refusal into agree"):
            # Both toolkit contracts carry the launch's worker protocol: the first
            # routes economy to Sol, the later prose revision authorises the
            # collapse. The contract this launch was resolved under is neither.
            toolkit = wave.toolkit(
                {launch_preconditions.RUNTIME_CONTRACT_PATH: prose},
                contract=economy_at_sol(),
            )
            honest = refused(
                f"contract_blob {blob(contract)!r} is not the runtime contract at "
                f"any toolkit commit up to the launch whose worker protocol hashes "
                f"to sha256:{protocol}"
            )
            self.assertEqual(
                wave.reading(wave.fixture.records, toolkit),
                (
                    tier_honouring.EXIT_MISMATCH,
                    [(agent, "mismatch", honest) for agent in agents],
                ),
            )
            target = wave.variant("contract-blob")
            wave.edit_declaration(
                target, every_calibration("contract_blob", blob(prose))
            )
            self.assertEqual(
                wave.reading(target, toolkit),
                (
                    tier_honouring.EXIT_MISMATCH,
                    [
                        (agent, "mismatch", reason)
                        for agent, reason in zip(agents, rebound, strict=True)
                    ],
                ),
            )

        with self.subTest("a rewritten catalogue with a resealed digest refuses"):
            toolkit = wave.toolkit()
            target = wave.variant("resealed")
            catalogue = target / "model-list.json"
            forged = json.dumps(
                json.loads(catalogue.read_text(encoding="utf-8")), indent=4
            ).encode("utf-8")
            catalogue.write_bytes(forged)
            wave.edit_declaration(
                target,
                every_calibration(
                    "catalogue_sha256", hashlib.sha256(forged).hexdigest()
                ),
            )
            self.assertEqual(
                wave.reading(target, toolkit),
                (
                    tier_honouring.EXIT_MISMATCH,
                    [
                        (agent, "mismatch", reason)
                        for agent, reason in zip(agents, rebound, strict=True)
                    ],
                ),
            )

        with self.subTest("a bound prompt whose declaration lost its calibration"):
            target = wave.variant("stripped")

            def strip(payload: dict[str, Any]) -> None:
                for entry in payload["agents"]:
                    del entry["calibration"]

            wave.edit_declaration(target, strip)
            digests = [reason.split("sha256:")[1][:12] for reason in rebound]
            self.assertEqual(
                wave.reading(target, wave.toolkit()),
                (
                    tier_honouring.EXIT_MISMATCH,
                    [
                        (
                            agent,
                            "mismatch",
                            refused(
                                f"the launched prompt binds calibration "
                                f"sha256:{digest}, but the declaration entry "
                                "carries none"
                            ),
                        )
                        for agent, digest in zip(agents, digests, strict=True)
                    ],
                ),
            )

    def test_a_contract_committed_only_after_the_launch_is_no_candidate(
        self,
    ) -> None:
        """TIER-CAL-03 on the bound route: the launch bound is the rollout's start."""

        wave = MixedTierWave(self)
        contract = shipped_reference(launch_preconditions.RUNTIME_CONTRACT_PATH)
        protocol = hashlib.sha256(
            shipped_reference(launch_preconditions.WORKER_PROTOCOL_PATH).encode()
        ).hexdigest()[:12]
        toolkit = wave.toolkit(
            contract=economy_at_sol(),
            later=[{launch_preconditions.RUNTIME_CONTRACT_PATH: contract}],
        )
        self.assertEqual(
            wave.reading(wave.fixture.records, toolkit),
            (
                tier_honouring.EXIT_MISMATCH,
                [
                    (
                        agent,
                        "mismatch",
                        refused(
                            f"contract_blob {blob(contract)!r} is not the runtime "
                            "contract at any toolkit commit up to the launch whose "
                            f"worker protocol hashes to sha256:{protocol}"
                        ),
                    )
                    for agent in ("Agent 1", "Agent 2")
                ],
            ),
        )

    def test_a_typed_calibration_the_prompt_does_not_bind_is_read_by_unanimity(
        self,
    ) -> None:
        """A typed object with no prompt binding selects no contract on its own.

        This is the shape of a writer launched directly through `codex_thread.py`,
        or of an object added to a declaration by hand: its fields are consistency
        checks, and every candidate contract must still agree.
        """

        wave = MixedTierWave(self)
        contract = shipped_reference(launch_preconditions.RUNTIME_CONTRACT_PATH)
        protocol = hashlib.sha256(
            shipped_reference(launch_preconditions.WORKER_PROTOCOL_PATH).encode()
        ).hexdigest()[:12]
        target = wave.variant("unbound")
        wave.unbind(target)
        tiers = (("Agent 1", "standard"), ("Agent 2", "economy"))

        with self.subTest("one candidate contract"):
            self.assertEqual(
                wave.reading(target, wave.toolkit()),
                (
                    tier_honouring.EXIT_OK,
                    [
                        (
                            agent,
                            "agree",
                            "calibrated (typed calibration not bound in the launched "
                            "prompt, read as legacy: catalogue not digest-bound; "
                            "contract by protocol-digest unanimity over 1 commits/1 "
                            f"contracts up to the launch): {tier}/default -> "
                            "gpt-6-luna/max",
                        )
                        for agent, tier in tiers
                    ],
                ),
            )

        with self.subTest("the typed contract agrees but another candidate does not"):
            toolkit = wave.toolkit(
                {launch_preconditions.RUNTIME_CONTRACT_PATH: economy_at_sol()}
            )
            code, rows = wave.reading(target, toolkit)
            self.assertEqual(
                (code, _without_calibrated(rows)),
                (
                    tier_honouring.EXIT_MISMATCH,
                    [
                        ("Agent 1", "mismatch", None),
                        (
                            "Agent 2",
                            "mismatch",
                            refused(
                                "the 2 candidate contracts disagree on economy/default: "
                                f"{blob(economy_at_sol())[:12]}->gpt-6.1-sol/ultra, "
                                f"{blob(contract)[:12]}->gpt-6-luna/max"
                            ),
                        ),
                    ],
                ),
            )

        with self.subTest("an inconsistent typed object is refused by name"):
            inconsistent = wave.variant("unbound-inconsistent")
            wave.unbind(inconsistent)

            def unknown(payload: dict[str, Any]) -> None:
                for entry in payload["agents"]:
                    entry["calibration"]["contract_blob"] = "0" * 40

            wave.edit_declaration(inconsistent, unknown)
            self.assertEqual(
                wave.reading(inconsistent, wave.toolkit()),
                (
                    tier_honouring.EXIT_MISMATCH,
                    [
                        (
                            agent,
                            "mismatch",
                            refused(
                                f"contract_blob {'0' * 40!r} is not the runtime "
                                "contract at any toolkit commit up to the launch "
                                f"whose worker protocol hashes to sha256:{protocol}"
                            ),
                        )
                        for agent, _ in tiers
                    ],
                ),
            )

    def test_malformed_launch_evidence_is_a_named_refusal_never_a_traceback(
        self,
    ) -> None:
        """INT-02: every malformed-evidence shape reads as one named refusal."""

        wave = MixedTierWave(self)
        toolkit = wave.toolkit()
        agents = ("Agent 1", "Agent 2")

        def calibration(field: str, value: object) -> Any:
            def edit(target: Path) -> None:
                def change(payload: dict[str, Any]) -> None:
                    for entry in payload["agents"]:
                        if field:
                            entry["calibration"][field] = value
                        else:
                            entry["calibration"] = value

                wave.edit_declaration(target, change)

            return edit

        def write(name: str, data: bytes) -> Any:
            return lambda target: (target / name).write_bytes(data)

        def first_rollout(change: Any) -> Any:
            def edit(target: Path) -> None:
                rows = wave.rollout_rows(target, "agent-1-native.jsonl")
                change(rows)
                wave.replace_rollout(target, "agent-1-native.jsonl", rows)

            return edit

        def turn_of(rows: Sequence[Mapping[str, Any]]) -> str:
            (turn,) = {
                row["payload"]["turn_id"]
                for row in rows
                if row["type"] == "event_msg"
                and row["payload"]["type"] == "task_started"
            }
            return str(turn)

        def listed_manifest_turn(target: Path) -> None:
            path = target / "agent-1-native.jsonl"
            manifest = json.loads(path.read_text(encoding="utf-8"))
            manifest["turnId"] = [manifest["turnId"]]
            path.write_text(json.dumps(manifest) + "\n", encoding="utf-8")

        def listed_context_turn(rows: list[dict[str, Any]]) -> None:
            for row in rows:
                if row["type"] == "turn_context":
                    row["payload"]["turn_id"] = [row["payload"]["turn_id"]]

        def listed_started_turn(rows: list[dict[str, Any]]) -> None:
            for row in rows:
                if row["type"] == "event_msg" and row["payload"]["type"] == (
                    "task_started"
                ):
                    row["payload"]["turn_id"] = [row["payload"]["turn_id"]]

        undecodable = (
            "'utf-8' codec can't decode byte 0xff in position 0: invalid start byte"
        )
        first_turn = turn_of(
            wave.rollout_rows(wave.fixture.records, "agent-1-native.jsonl")
        )
        cases: list[tuple[str, str, Any, Any]] = [
            (
                "unhashable",
                "a calibration field is a list",
                calibration("contract_blob", ["not", "text"]),
                lambda _target: (
                    [refused("the declaration's calibration contract_blob is not text")]
                    * 2
                ),
            ),
            (
                "wrong-type",
                "a calibration field is a number",
                calibration("tier", 5),
                lambda _target: (
                    [refused("the declaration's calibration tier is not text")] * 2
                ),
            ),
            (
                "not-an-object",
                "the calibration is a list",
                calibration("", ["schema"]),
                lambda _target: (
                    [refused("the declaration's calibration is not an object")] * 2
                ),
            ),
            (
                "catalogue-bytes",
                "the catalogue is not UTF-8",
                write("model-list.json", b"\xff"),
                lambda target: (
                    [
                        refused(
                            f"cannot read the catalogue {target}/model-list.json: "
                            + undecodable
                        )
                    ]
                    * 2
                ),
            ),
            (
                "catalogue-array",
                "the catalogue is JSON but not an object",
                write("model-list.json", b"[]"),
                lambda target: (
                    [
                        refused(
                            f"the catalogue {target}/model-list.json is not an object"
                        )
                    ]
                    * 2
                ),
            ),
            (
                "calls-bytes",
                "calls.json is not UTF-8",
                write(launch_preconditions.LAUNCH_CALLS_NAME, b"\xff"),
                lambda _target: (
                    [
                        refused(
                            "cannot read calls.json beside the declaration: "
                            + undecodable
                        )
                    ]
                    * 2
                ),
            ),
            (
                "calls-object",
                "calls.json is JSON but not an array",
                write(launch_preconditions.LAUNCH_CALLS_NAME, b"{}"),
                lambda _target: [
                    refused(f"calls.json names {agent} 0 times, not once")
                    for agent in agents
                ],
            ),
            (
                "catalogue-deep",
                "the catalogue is JSON nested too deeply to read",
                write("model-list.json", b"[" * 200000 + b"]" * 200000),
                lambda target: (
                    [
                        refused(
                            f"cannot read the catalogue {target}/model-list.json: "
                            "JSON nested too deeply"
                        )
                    ]
                    * 2
                ),
            ),
            (
                "calls-deep",
                "calls.json is JSON nested too deeply to read",
                write(
                    launch_preconditions.LAUNCH_CALLS_NAME,
                    b"[" * 200000 + b"]" * 200000,
                ),
                lambda _target: (
                    [
                        refused(
                            "cannot read calls.json beside the declaration: "
                            "JSON nested too deeply"
                        )
                    ]
                    * 2
                ),
            ),
            (
                "manifest-turn",
                "the manifest's turn id is a list",
                listed_manifest_turn,
                lambda _target: [
                    refused(
                        f"the manifest names turn [{first_turn!r}], the rollout "
                        f"{first_turn!r}"
                    ),
                    None,
                ],
            ),
            (
                "context-turn",
                "a turn_context's turn id is a list",
                first_rollout(listed_context_turn),
                lambda _target: [
                    refused("a turn_context belongs to another turn"),
                    None,
                ],
            ),
            (
                "started-turn",
                "a task_started turn id is a list",
                first_rollout(listed_started_turn),
                lambda _target: [
                    refused("a task_started event names no text turn id"),
                    None,
                ],
            ),
        ]
        for slug, name, mutate, expected in cases:
            with self.subTest(name):
                target = wave.variant(slug)
                mutate(target)
                code, rows = wave.reading(target, toolkit)
                self.assertEqual(
                    (code, _without_calibrated(rows)),
                    (
                        tier_honouring.EXIT_MISMATCH,
                        [
                            (agent, "mismatch", reason)
                            for agent, reason in zip(
                                agents, expected(target), strict=True
                            )
                        ],
                    ),
                )

        with self.subTest("the rollout is not UTF-8"):
            target = wave.variant("rollout-bytes")
            manifest = json.loads(
                (target / "agent-1-native.jsonl").read_text(encoding="utf-8")
            )
            rollout = target.parent / "rollout-bytes-undecodable.jsonl"
            rollout.write_bytes(b"\xff\n")
            manifest["path"] = str(rollout)
            (target / "agent-1-native.jsonl").write_text(
                json.dumps(manifest) + "\n", encoding="utf-8"
            )
            err = io.StringIO()
            with (
                patch.object(launch_preconditions, "TOOLKIT_ROOT", toolkit),
                redirect_stdout(io.StringIO()),
                redirect_stderr(err),
            ):
                code = tier_honouring.main(
                    [
                        "check",
                        "--guide",
                        str(wave.fixture.guide),
                        "--records",
                        str(target),
                        "--wave",
                        "1",
                    ]
                )
            self.assertEqual(
                (code, err.getvalue()),
                (
                    tier_honouring.EXIT_REFUSED,
                    "tier honouring: cannot read launch record agent-1-native.jsonl: "
                    f"{undecodable}; retry with explicit --record <path> arguments "
                    "to select readable records\n",
                ),
            )


def _without_calibrated(
    rows: Sequence[tuple[str, str, str | None]],
) -> list[tuple[str, str, str | None]]:
    """Keep refusals; a row the evidence did calibrate reads as no reason."""

    return [
        (agent, verdict, note if note and not note.startswith("calibrated") else None)
        for agent, verdict, note in rows
    ]


def _edit_call(records: Path, index: int, *, cards: list[str]) -> None:
    path = records / launch_preconditions.LAUNCH_CALLS_NAME
    calls = json.loads(path.read_text(encoding="utf-8"))
    calls[index]["writer_dispatch"]["test_scope"]["cards"] = cards
    path.write_text(json.dumps(calls), encoding="utf-8")


def _swap_manifests(records: Path) -> None:
    first, second = records / "agent-1-native.jsonl", records / "agent-2-native.jsonl"
    one, two = first.read_bytes(), second.read_bytes()
    first.write_bytes(two)
    second.write_bytes(one)


class CodexWaveBudgetApprovalTests(unittest.TestCase):
    """A wave's request names the approvals every chain replay it makes takes."""

    APPROVALS = [
        "docs/audits/operator-decisions-b.md",
        "docs/cycle-state/a-decisions.md",
    ]

    class Stop(Exception):
        pass

    def request(self, fixture: WaveFixture, approvals: list[str], **kwargs: object):
        budget = fixture.budget(**kwargs)
        return {**budget, **({"budget_amendments": approvals} if approvals else {})}

    def test_prepare_and_execute_replay_the_dispatch_context_under_the_approvals(
        self,
    ) -> None:
        for approvals in (self.APPROVALS, []):
            fixture = WaveFixture(self)
            wave = {
                "root": fixture.root,
                "guide": fixture.guide,
                "wave": 1,
                "base": fixture.base,
                "records": fixture.records,
                "worktrees": fixture.worktrees,
                "prompt_files": fixture.prompts[:1],
                "cards": ["IMPL-1"],
                "verification": "docs/impl-guides/verified.md",
            }
            for launch in ("prepare_wave", "execute_wave"):
                extra = (
                    {"catalogue": model_catalogue_fixture()}
                    if launch == "prepare_wave"
                    else {"skip_declarations": ["admission=fixture initial admission"]}
                )
                with (
                    self.subTest(launch=launch, approvals=approvals),
                    patch.object(
                        subject.round_evidence,
                        "repair_dispatch_context",
                        side_effect=self.Stop,
                    ) as context,
                    self.assertRaises(self.Stop),
                ):
                    getattr(subject, launch)(
                        execution_budget=self.request(
                            fixture, approvals, cards=["IMPL-1"]
                        ),
                        **{**wave, "base": fixture.base},
                        **extra,
                    )
                self.assertEqual(
                    approvals, list(context.call_args.kwargs["budget_amendments"])
                )

    def test_prepare_declares_under_the_approvals(self) -> None:
        for approvals in (self.APPROVALS, []):
            fixture = WaveFixture(self)
            with (
                self.subTest(approvals=approvals),
                patch.object(
                    subject.round_evidence,
                    "declare",
                    wraps=subject.round_evidence.declare,
                ) as declared,
            ):
                subject.prepare_wave(
                    execution_budget=self.request(fixture, approvals),
                    root=fixture.root,
                    guide=fixture.guide,
                    wave=1,
                    base=fixture.base,
                    catalogue=model_catalogue_fixture(),
                    records=fixture.records,
                    worktrees=fixture.worktrees,
                    prompt_files=fixture.prompts[:2],
                )
                self.assertEqual(
                    approvals, list(declared.call_args.kwargs["budget_amendments"])
                )


class CodexWaveCardSubsetTests(unittest.TestCase):
    """IMPL-3: a repair launches one agent of a wave, not the wave.

    Before this, `codex_wave.py` had no `--cards` while `round_evidence.py` and
    `tier_honouring.py` both published one, so one failed writer cost the whole
    wave and the standing workaround was to relaunch every agent (`F-62`).
    """

    def test_the_reader_narrows_through_the_existing_selector_and_refuses_by_name(
        self,
    ) -> None:
        fixture = WaveFixture(self)
        text = fixture.guide.read_text(encoding="utf-8")
        whole = subject.read_wave_agents(text, 1)
        self.assertEqual(
            [
                agent.plan.name
                for agent in subject.read_wave_agents(text, 1, ["IMPL-2"])
            ],
            ["Agent 2"],
        )
        # Positions are the whole wave's, so a repair of Agent 2 keeps the
        # worktree, record and log names the whole-wave launch gave it.
        self.assertEqual(
            [agent.position for agent in subject.read_wave_agents(text, 1, ["IMPL-2"])],
            [2],
        )
        # Edge case: naming every card of the wave is the whole-wave form.
        self.assertEqual(subject.read_wave_agents(text, 1, ["IMPL-1", "IMPL-2"]), whole)
        with self.assertRaisesRegex(
            subject.CodexWaveError, r"CODEX_WAVE_CARDS.*outside wave 1: \['IMPL-9'\]"
        ):
            subject.read_wave_agents(text, 1, ["IMPL-9"])
        # The selector is `round_evidence`'s, not a second one written here.
        original = round_evidence.wave_card_subset
        with patch.object(
            round_evidence, "wave_card_subset", wraps=original
        ) as selector:
            subject.read_wave_agents(text, 1, ["IMPL-2"])
        self.assertEqual(selector.call_count, 1)
        self.assertIsNone(subject.parse_cards(None))
        self.assertEqual(subject.parse_cards(" IMPL-1 , IMPL-2 "), ("IMPL-1", "IMPL-2"))
        with self.assertRaisesRegex(subject.CodexWaveError, "names no card"):
            subject.parse_cards(" , ")

    def test_a_single_agent_subset_declares_and_collects_without_the_second(
        self,
    ) -> None:
        fixture = CloseFixture(self, cards=("IMPL-2",))
        self.assertEqual(
            [agent.wave_agent.plan.name for agent in fixture.prepared.agents],
            ["Agent 2"],
        )
        self.assertEqual(
            sorted(path.name for path in fixture.wave.worktrees.iterdir()), ["agent-2"]
        )
        declaration = json.loads(
            fixture.prepared.declaration.read_text(encoding="utf-8")
        )
        self.assertEqual([row["agent"] for row in declaration["agents"]], ["Agent 2"])

        first = fixture.producing_commits()
        self.assertEqual([row["agent"] for row in first["writers"]], ["Agent 2"])
        self.assertEqual([row["changed_paths"] for row in first["writers"]], [["b.py"]])
        self.assertEqual(
            git(fixture.root, "rev-list", "--count", f"{fixture.base}..HEAD"), "1"
        )

        integration_base = first["head"]
        record = fixture.root / "docs/impl-guides/report-impl-report-20260802-2331.md"
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(
            "# Implementation Report — card subset fixture\n\n"
            "## Card results\n"
            "| Card | Outcome | Evidence |\n"
            "|---|---|---|\n"
            "| `docs/impl-guides/guide.md#IMPL-2` | implemented | commit |\n\n"
            "## Handoff\n"
            "- Source: `docs/impl-guides/guide.md`\n"
            "- Scope: `docs/impl-guides/guide.md#{IMPL-2}`\n"
            "- State: `implemented`\n"
            "- Evidence: `abc123`\n"
            "- Next: `none`\n",
            encoding="utf-8",
        )
        git(fixture.root, "add", "docs/impl-guides/report-impl-report-20260802-2331.md")
        git(fixture.root, "commit", "--quiet", "-m", "docs: subset round record")

        second = fixture.run("--integration", "--integration-base", integration_base)
        self.assertEqual(second["wave_gate_exit"], 0)
        self.assertEqual(second["tier_honouring_exit"], 0)
        integration_owner = f"orchestrator:integration-w1-{second['head'][:12]}"
        self.assertEqual(
            {row["owner"]: row["terminal_state"] for row in second["receipts"]},
            {
                "worker:agent-2": "complete",
                integration_owner: "complete",
            },
        )
        workers = second["collected"]["manifest"]["workers"]
        self.assertEqual(
            [worker["cards"] for worker in workers if worker.get("role") is None],
            [["IMPL-2"]],
            "the collection covers exactly the subset's own agent",
        )

    def test_close_prune_still_refuses_every_other_close_argument(self) -> None:
        with redirect_stderr(io.StringIO()) as captured, self.assertRaises(SystemExit):
            subject.main(["close", "--prune", "--cards", "IMPL-1"])
        self.assertIn(
            "close --prune takes no other close argument", captured.getvalue()
        )


class CapabilityFloorContractTests(unittest.TestCase):
    """IMPL-3: the three clauses that never leave the orchestrator's own runtime.

    `tests/test_round_evidence.py` owns the reader and the two delegable clauses;
    each clause here is read on its own, so hollowing out one reddens by name.
    """

    def assert_clause_is_load_bearing(self, clause: str) -> None:
        text = runtime_contract_text()
        self.assertIsNone(capability_floor_defect(text, clause))
        hollowed = text.replace(
            CAPABILITY_FLOOR_CLAUSES[clause], "delegation is decided per turn"
        )
        self.assertNotEqual(hollowed, text)
        self.assertEqual(
            capability_floor_defect(hollowed, clause),
            f"the capability floor omits the {clause}",
        )

    def test_guide_authoring_never_leaves_the_orchestrators_own_runtime(self) -> None:
        self.assert_clause_is_load_bearing("guide-authoring floor")

    def test_verification_never_leaves_the_orchestrators_own_runtime(self) -> None:
        self.assert_clause_is_load_bearing("verification floor")

    def test_review_never_leaves_the_orchestrators_own_runtime(self) -> None:
        self.assert_clause_is_load_bearing("review floor")

    def test_the_registry_declares_exactly_the_capabilities_the_floor_states(
        self,
    ) -> None:
        # The text and the code-owned registry are one floor, not two: a
        # delegated runtime carries the delegable clauses and nothing else.
        codex = round_evidence.RUNTIME_REGISTRY["codex"]
        self.assertEqual(codex.capabilities, set(round_evidence.DELEGABLE_CAPABILITIES))
        self.assertEqual(
            round_evidence.RUNTIME_REGISTRY["claude"].capabilities,
            set(round_evidence.CAPABILITIES),
        )
        self.assertEqual(
            len(CAPABILITY_FLOOR_CLAUSES), len(round_evidence.CAPABILITIES)
        )


if __name__ == "__main__":
    unittest.main()


class WriterPromptRefusalTests(unittest.TestCase):
    def test_appended_full_suite_is_refused_before_catalogue_or_worktree(self) -> None:
        fixture = WaveFixture(self)
        path = fixture.prompts[0]
        path.write_text(path.read_text() + "\nRun ./check.sh once at the end.\n")
        with (
            patch.object(subject, "read_live_catalogue") as catalogue,
            patch.object(subject, "_cut_worktree") as worktree,
            self.assertRaisesRegex(subject.CodexWaveError, "WRITER_TEST_SCOPE"),
        ):
            subject.execute_wave(
                execution_budget=fixture.budget(),
                root=fixture.root,
                guide=fixture.guide,
                wave=1,
                base=fixture.base,
                records=fixture.records,
                worktrees=fixture.worktrees,
                prompt_files=fixture.prompts[:2],
                skip_declarations=["admission=fixture has no prior writers"],
            )
        catalogue.assert_not_called()
        worktree.assert_not_called()


class DecisionsPromptTests(unittest.TestCase):
    """`OP-04`: `--decisions` reaches the Codex CLI route through one reader.

    `wave_driver.read_decisions` validates the input and `validate_writer_call`
    re-renders the decision-bearing brief, so the prompt is admitted with the
    input and refused without it, and a key naming no card of the guide is
    refused by name before any worktree, record or declaration exists.
    """

    def decision_bearing(self, fixture: WaveFixture) -> Path:
        decisions = fixture.directory / "decisions.json"
        decisions.write_text(
            json.dumps({"IMPL-1": ["G-CODEX: A (probe-codex)"]}), encoding="utf-8"
        )
        guide = fixture.guide.read_text(encoding="utf-8")
        fixture.prompts[0].write_text(
            wave_driver.render_brief(
                guide_path=fixture.guide,
                guide=guide,
                wave=1,
                base=fixture.base,
                agent=wave_driver.read_wave_agents(guide, 1)[0],
                prefix=context_packet.full_worker_prefix().decode("utf-8"),
                brief=fixture.prompts[0],
                decisions=wave_driver.read_decisions(decisions, guide, 1, None).lines,
            ),
            encoding="utf-8",
        )
        return decisions

    def prepare(self, fixture: WaveFixture, **options: Any) -> subject.PreparedWave:
        # A refused prepare launched nothing, so the reservation committed for the
        # first attempt is the one a later attempt of the same wave spends.
        if not hasattr(fixture, "reserved"):
            fixture.reserved = fixture.budget()
        return subject.prepare_wave(
            execution_budget=fixture.reserved,
            root=fixture.root,
            guide=fixture.guide,
            wave=1,
            base=fixture.base,
            catalogue=model_catalogue_fixture(),
            records=fixture.records,
            worktrees=fixture.worktrees,
            **options,
        )

    def test_a_decision_bearing_prompt_is_admitted_only_with_its_decisions(
        self,
    ) -> None:
        fixture = WaveFixture(self)
        decisions = self.decision_bearing(fixture)
        with self.assertRaisesRegex(
            subject.CodexWaveError, "WRITER_TEST_SCOPE: brief differs"
        ):
            self.prepare(fixture, prompt_files=fixture.prompts[:2])
        self.assertFalse(fixture.records.exists())
        self.assertFalse(fixture.worktrees.exists())
        prepared = self.prepare(
            fixture, prompt_files=fixture.prompts[:2], decisions=decisions
        )
        calls = round_evidence.read_calls(prepared.calls)
        self.assertEqual(
            [sorted(call["writer_dispatch"]) for call in calls],
            [
                ["base", "brief", "decisions", "test_scope"],
                ["base", "brief", "test_scope"],
            ],
        )
        self.assertEqual(
            calls[0]["writer_dispatch"]["decisions"],
            {
                "path": str(decisions.resolve()),
                "sha256": hashlib.sha256(decisions.read_bytes()).hexdigest(),
            },
        )
        context = json.loads(prepared.agents[0].context.read_text(encoding="utf-8"))
        self.assertEqual(context["writer_dispatch"], calls[0]["writer_dispatch"])
        self.assertTrue(prepared.declaration.is_file())

    def test_a_key_naming_no_guide_card_is_refused_before_anything_is_written(
        self,
    ) -> None:
        fixture = WaveFixture(self)
        outside = fixture.directory / "outside.json"
        outside.write_text(
            json.dumps({"IMPL-2": ["x"], "IMPL-99": ["y"]}), encoding="utf-8"
        )
        refusal = "WAVE_DRIVER_DECISIONS: IMPL-99 names no card of the guide"
        with self.assertRaisesRegex(subject.CodexWaveError, refusal):
            self.prepare(
                fixture,
                prompt_files=fixture.prompts[:1],
                cards=["IMPL-1"],
                decisions=outside,
            )
        out, err = io.StringIO(), io.StringIO()
        with (
            redirect_stdout(out),
            redirect_stderr(err),
            patch.object(subject, "read_live_catalogue") as catalogue,
        ):
            code = subject.main(
                [
                    "--guide",
                    str(fixture.guide),
                    "--wave",
                    "1",
                    "--base",
                    fixture.base,
                    "--root",
                    str(fixture.root),
                    "--records",
                    str(fixture.records),
                    "--worktrees",
                    str(fixture.worktrees),
                    "--prompt-file",
                    str(fixture.prompts[0]),
                    "--cards",
                    "IMPL-1",
                    "--skip",
                    "admission=fixture has no prior writers",
                    "--execution-budget",
                    str(fixture.budget_path()),
                    "--decisions",
                    str(outside),
                ]
            )
        self.assertEqual(
            (code, out.getvalue(), err.getvalue()),
            (1, "", f"codex wave blocked: {refusal}\n"),
        )
        catalogue.assert_not_called()
        self.assertFalse(fixture.records.exists())
        self.assertFalse(fixture.worktrees.exists())

    def test_a_hand_inserted_section_is_refused_by_the_prompt_reader(self) -> None:
        fixture = WaveFixture(self)
        guide = fixture.guide.read_text(encoding="utf-8")
        path = fixture.prompts[1]
        path.write_text(
            path.read_text(encoding="utf-8").replace(
                "## Your cards",
                "## Operator decisions\n- IMPL-2: inserted by hand\n\n## Your cards",
                1,
            ),
            encoding="utf-8",
        )
        with self.assertRaisesRegex(subject.CodexWaveError, "WRITER_TEST_SCOPE"):
            subject._read_prompts(
                fixture.prompts[:2],
                subject.read_wave_agents(guide, 1),
                guide=fixture.guide,
                guide_text=guide,
                wave=1,
                base=fixture.base,
            )


class SessionWorkRootTests(unittest.TestCase):
    """v38 CR-02: an omitted ``--records``/``--worktrees`` session is project-local."""

    def test_default_session_is_a_fresh_directory_under_the_waves_work_root(
        self,
    ) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        root, guide, base = repository_fixture(Path(scratch.name).resolve())
        waves = root / ".plumbrule" / "tmp.noindex" / "waves"
        sessions = []
        for _ in range(2):
            with (
                patch.object(
                    subject, "execute_wave", return_value={"agents": []}
                ) as execute,
                redirect_stdout(io.StringIO()),
            ):
                code = subject.main(
                    [
                        "--guide",
                        str(guide),
                        "--wave",
                        "1",
                        "--base",
                        base,
                        "--root",
                        str(root),
                        "--prompt-file",
                        str(root / "a.py"),
                    ]
                )
            self.assertEqual(code, 0)
            records = execute.call_args.kwargs["records"]
            session = records.parent
            self.assertEqual(session.parent, waves)
            self.assertTrue(session.name.startswith("codex-wave-1-"))
            self.assertEqual(
                (records, execute.call_args.kwargs["worktrees"]),
                (session / "records", session / "worktrees"),
            )
            sessions.append(session)
        self.assertNotEqual(sessions[0], sessions[1])
        self.assertEqual(
            git(root, "status", "--porcelain", "--untracked-files=all"), ""
        )

    def test_explicit_records_and_worktrees_keep_their_location(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        directory = Path(scratch.name).resolve()
        root, guide, base = repository_fixture(directory)
        with (
            patch.object(
                subject, "execute_wave", return_value={"agents": []}
            ) as execute,
            redirect_stdout(io.StringIO()),
        ):
            code = subject.main(
                [
                    "--guide",
                    str(guide),
                    "--wave",
                    "1",
                    "--base",
                    base,
                    "--root",
                    str(root),
                    "--records",
                    str(directory / "records"),
                    "--worktrees",
                    str(directory / "worktrees"),
                    "--prompt-file",
                    str(root / "a.py"),
                ]
            )
        self.assertEqual(code, 0)
        self.assertEqual(execute.call_args.kwargs["records"], directory / "records")
        self.assertEqual(execute.call_args.kwargs["worktrees"], directory / "worktrees")
        self.assertFalse((root / ".plumbrule").exists())


class CodexReservationCheckTests(unittest.TestCase):
    def test_the_reservation_check_reads_the_launch_budgets_attempt(self) -> None:
        from tools import inner_redispatch

        fixture = WaveFixture(self)
        request = fixture.budget()
        agents = wave_driver.read_wave_agents(fixture.guide.read_text(), 1)
        reserved = inner_redispatch._rows(
            (fixture.root / "docs/cycle-state/execution.md").read_text()
        )
        self.assertEqual(
            [(row[0], row[1], row[7]) for row in reserved],
            [("docs/impl-guides/guide.md", "initial", request["dispatch"])],
        )
        self.assertEqual(
            subject._require_reservation(
                fixture.root, fixture.guide, 1, agents, fixture.base, request
            ),
            None,
        )
        # The committed row reserves the (guide, feedback) pair `initial`; a
        # budget naming another feedback is another attempt and never launches.
        other = {**request, "feedback": "docs/audits/other-verify-report.md"}
        with self.assertRaises(inner_redispatch.InnerRedispatchError) as caught:
            subject._require_reservation(
                fixture.root, fixture.guide, 1, agents, fixture.base, other
            )
        expected = "INNER_REDISPATCH: feedback is not committed"
        self.assertEqual(str(caught.exception)[: len(expected)], expected)
