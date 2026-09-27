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
import sys
import tempfile
import threading
import unittest
from collections.abc import Mapping, Sequence
from contextlib import redirect_stderr, redirect_stdout, suppress
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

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
    round_evidence,
    tier_honouring,
    wave_driver,
)
from tools.protected_runtime_record import ADAPTERS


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

    def budget(self, feedback: str = "initial") -> dict[str, object]:
        self.dispatch_serial += 1
        return {
            "record": "docs/cycle-state/execution.md",
            "feedback": feedback,
            "kind": "planned",
            "cycle": 0,
            "dispatch": f"fixture-batch-{self.dispatch_serial}",
        }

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
                    ),
                    encoding="utf-8",
                )
                self.prompts.append(path)

    def admission_collection(self) -> Path:
        """A real writer collection reaching this fixture repository's HEAD."""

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
        snapshot = round_evidence.capture(
            self.root,
            previous,
            agent="Agent 1",
            runtime="codex",
            record=record,
        )
        payload = round_evidence.generate_round(
            self.root,
            ADMISSION_GUIDE,
            1,
            [snapshot],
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
                        result = model_catalogue_fixture()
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
                execution_budget=fixture.budget("docs/impl-guides/verified.md"),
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
                    verification=fixture.root / verification,
                )
            )
            prepared = subject.prepare_wave(
                execution_budget=fixture.budget(verification),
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
        collection = fixture.admission_collection()
        (fixture.root / "code" / "a.py").write_text(
            "# after collection\n", encoding="utf-8"
        )
        git(fixture.root, "add", "code/a.py")
        git(fixture.root, "commit", "--quiet", "-m", "after collection")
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
                    str(fixture.budget_path()),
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
        collection = fixture.admission_collection()

        with (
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
            execution_budget=fixture.budget(),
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
            {("gpt-6-sol", "ultra"), ("gpt-6-luna", "max")},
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
        self.assertEqual(git(fixture.root, "rev-parse", "HEAD"), original_head)
        self.assertEqual(original_status, "")
        self.assertEqual(
            git(fixture.root, "status", "--porcelain"),
            "M  docs/cycle-state/execution.md",
        )
        self.assertEqual(
            git(fixture.root, "diff", "--cached", "--name-only"),
            "docs/cycle-state/execution.md",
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
        self, case: unittest.TestCase, cards: Sequence[str] | None = None
    ) -> None:
        self.case = case
        self.cards = cards
        self.wave = WaveFixture(case)
        text = self.wave.guide.read_text(encoding="utf-8")
        agents = subject.read_wave_agents(text, 1, cards)
        # A repair's briefs follow the agents it selected, and each agent's own
        # owned path comes from the plan rather than a positional literal, so a
        # subset writes the bytes its own agent line admits.
        ownership = round_evidence.plan_ownership(text, 1)
        self.prepared = subject.prepare_wave(
            execution_budget=self.wave.budget(),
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

    def test_a_self_launched_wave_closes_through_integration(self) -> None:
        """Regression for
        ``docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1633.md#IV-01``.
        """

        fixture = WaveFixture(self)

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
                skip_declarations=["admission=close fixture has no prior round"],
            )
        self.assertEqual(
            sorted(path.name for path in fixture.records.glob("*-events.jsonl")),
            ["agent-1-events.jsonl", "agent-2-events.jsonl"],
        )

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
        record = (
            fixture.root
            / "docs"
            / "impl-guides"
            / "report-impl-report-20260802-2332.md"
        )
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
        record = (
            fixture.root
            / "docs"
            / "impl-guides"
            / "report-impl-report-20260802-2330.md"
        )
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
        self.assertEqual(
            {row["owner"]: row["terminal_state"] for row in second["receipts"]},
            {
                "worker:agent-1": "complete",
                "worker:agent-2": "complete",
                "orchestrator:integration": "complete",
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
            sorted(
                [
                    "a.py",
                    "b.py",
                    INTEGRATION_RECORD_PATH,
                    "docs/cycle-state/execution.md",
                ]
            ),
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
        git(fixture.root, "commit", "--quiet", "-m", "fixture integration cost")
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
        record = (
            fixture.root
            / "docs"
            / "impl-guides"
            / "report-impl-report-20260802-2330.md"
        )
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
        return {entry.get("worktree") for entry in subject._worktree_entries(self.root)}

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
        record = (
            fixture.root
            / "docs"
            / "impl-guides"
            / "report-impl-report-20260802-2331.md"
        )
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
        self.assertEqual(
            {row["owner"]: row["terminal_state"] for row in second["receipts"]},
            {"worker:agent-2": "complete", "orchestrator:integration": "complete"},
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
