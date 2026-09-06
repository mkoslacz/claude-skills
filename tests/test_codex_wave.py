"""Exercise the wave launcher's shared reading, preparation, and concurrent wire."""

from __future__ import annotations

import base64
import hashlib
import io
import json
import os
import socket
import struct
import subprocess
import tempfile
import threading
import unittest
from collections.abc import Mapping
from contextlib import redirect_stdout, suppress
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

from tests.test_launch_preconditions import launch_fixture, seven_model_catalogue
from tools import codex_wave as subject, context_packet, round_evidence, tier_honouring
from tools.protected_runtime_record import ADAPTERS


# `sun_path` is 104 bytes and holds exactly the bytes handed to bind()/connect(), never
# the path they resolve to. `WaveFixture` changes into its own temporary root, so this
# one-byte relative name is what the kernel measures and the fixture fits under every
# temporary root — including the managed probe's contained one, about 213 B here, where
# an absolute path under the fixture root does not (`…-2320.md#IV-02`).
SOCKET_NAME = "s"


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
    guide = root / "guide.md"
    guide.write_text(
        "**Start profile:** default\n\n"
        "## Execution plan\n\n"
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
    git(root, "add", ".")
    git(root, "commit", "--quiet", "-m", "fixture")
    return root, guide, git(root, "rev-parse", "HEAD")


class CatalogueClient:
    def __init__(self) -> None:
        self.requests: list[tuple[str, Mapping[str, Any]]] = []

    def request(self, method: str, params: Mapping[str, Any]) -> Mapping[str, Any]:
        self.requests.append((method, params))
        rows = seven_model_catalogue()["data"]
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
        environment = patch.dict(os.environ, {"CODEX_HOME": str(codex_home)})
        environment.start()
        case.addCleanup(environment.stop)
        self.records = self.directory / "records"
        self.worktrees = self.directory / "worktrees"
        prefix = context_packet.full_worker_prefix().decode("utf-8")
        self.prompts = []
        for index in range(3):
            path = self.directory / f"agent-{index + 1}-brief.txt"
            path.write_text(
                prefix + f"\nFixture brief {index + 1}.\n", encoding="utf-8"
            )
            self.prompts.append(path)


class WaveServer:
    """A multi-connection app server with one catalogue and N agent sessions."""

    def __init__(
        self,
        *,
        agents: int,
        withhold_completion: int | None = None,
    ) -> None:
        self.path = Path(SOCKET_NAME)
        self.agents = agents
        self.withhold_completion = withhold_completion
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
            self.listener.listen(agents + 1)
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
                        result = seven_model_catalogue()
                    elif method == "thread/start":
                        thread_number, thread_id = self._thread_identity()
                        with self._lock:
                            self.events.append(f"thread/start:{thread_id}")
                        result = {"thread": {"id": thread_id}}
                    elif method == "turn/start":
                        if thread_number is None or thread_id is None:
                            raise AssertionError("turn started before thread")
                        params = message["params"]
                        turn_id = f"turn-{thread_number}"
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
            for index in range(self.agents + 1):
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


class CodexWaveTests(unittest.TestCase):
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
                root=fixture.root,
                guide=fixture.guide,
                wave=1,
                base=fixture.base,
                catalogue=seven_model_catalogue(),
                records=fixture.records,
                worktrees=fixture.worktrees,
            )
        self.assertFalse(fixture.records.exists())
        self.assertFalse(fixture.worktrees.exists())

    def test_catalogue_is_read_once_with_all_pages_retained(self) -> None:
        client = CatalogueClient()
        catalogue = subject.read_model_catalogue(client)
        self.assertEqual(
            client.requests,
            [("model/list", {}), ("model/list", {"cursor": "page-2"})],
        )
        self.assertEqual(catalogue, seven_model_catalogue())

    def test_one_agent_keeps_its_sandbox_and_writes_one_context_and_record(
        self,
    ) -> None:
        fixture = WaveFixture(self)
        prepared = subject.prepare_wave(
            root=fixture.root,
            guide=fixture.guide,
            wave=2,
            base=fixture.base,
            catalogue=seven_model_catalogue(),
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

    def test_pre_start_failure_does_not_abandon_a_started_peer(self) -> None:
        fixture = WaveFixture(self)
        prepared = subject.prepare_wave(
            root=fixture.root,
            guide=fixture.guide,
            wave=1,
            base=fixture.base,
            catalogue=seven_model_catalogue(),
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
                root=fixture.root,
                guide=fixture.guide,
                wave=1,
                base=fixture.base,
                records=fixture.records,
                worktrees=fixture.worktrees,
                socket_path=server.path,
                timeout=5,
                prompt_files=fixture.prompts[:2],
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
            {("gpt-5.6-sol", "ultra"), ("gpt-5.6-luna", "max")},
        )
        self.assertEqual(len({row["worktree"] for row in agents}), 2)
        self.assertEqual(len({row["context"] for row in agents}), 2)
        self.assertEqual(len({row["record"] for row in agents}), 2)
        for row in agents:
            context = json.loads(Path(row["context"]).read_text())
            self.assertEqual(
                set(context),
                {"agent", "guide", "wave", "record", "catalogue", "calls", "output"},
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
        self.assertEqual(git(fixture.root, "rev-parse", "HEAD"), original_head)
        self.assertEqual(git(fixture.root, "status", "--porcelain"), original_status)

    def test_missing_completion_blocks_only_that_agent_and_keeps_peer_record(
        self,
    ) -> None:
        fixture = WaveFixture(self)
        server = WaveServer(agents=2, withhold_completion=2)
        self.addCleanup(server.close)
        with redirect_stdout(io.StringIO()):
            result = subject.execute_wave(
                root=fixture.root,
                guide=fixture.guide,
                wave=1,
                base=fixture.base,
                records=fixture.records,
                worktrees=fixture.worktrees,
                socket_path=server.path,
                timeout=2,
                prompt_files=fixture.prompts[:2],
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


if __name__ == "__main__":
    unittest.main()
