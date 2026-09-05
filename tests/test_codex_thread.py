"""Exercise the actual WebSocket wire against a local, account-free Unix server."""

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
from contextlib import closing, redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

from tests.test_launch_preconditions import launch_fixture
from tools import codex_thread as subject
from tools.protected_runtime_record import ADAPTERS

ROOT = Path(__file__).resolve().parents[1]


class FakeServer:
    def __init__(
        self, directory, *, failure=None, status="completed", fragmented=False
    ):
        self.path = directory / "app-server-control/app-server-control.sock"
        self.path.parent.mkdir(exist_ok=True)
        self.rollout = directory / "rollout.jsonl"
        self.failure, self.status, self.fragmented = failure, status, fragmented
        self.messages = []
        self.errors = []
        self.listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            self.listener.bind(str(self.path))
            self.listener.listen(1)
        except OSError:
            self.listener.close()
            raise
        self.listener.settimeout(5)
        self.worker = threading.Thread(target=self.serve)
        self.worker.start()

    @staticmethod
    def frame(payload, opcode=1, final=True):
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
        return bytes([(128 if final else 0) | opcode]) + length + payload

    def send(self, connection, message):
        data = json.dumps(message).encode()
        if self.fragmented:
            middle = len(data) // 2
            connection.sendall(
                self.frame(data[:middle], final=False)
                + self.frame(b"ping", opcode=9)
                + self.frame(data[middle:], opcode=0)
            )
        else:
            connection.sendall(self.frame(data))

    def serve(self):
        try:
            with closing(self.listener.accept()[0]) as connection:
                connection.settimeout(5)
                with connection.makefile("rb") as stream:
                    request = stream.readline()
                    assert request == b"GET / HTTP/1.1\r\n", request
                    headers = {}
                    while (line := stream.readline()) != b"\r\n":
                        key, value = line.decode().split(":", 1)
                        headers[key.lower()] = value.strip()
                    assert headers["upgrade"] == "websocket"
                    assert headers["sec-websocket-version"] == "13"
                    key = headers["sec-websocket-key"]
                    digest = hashlib.sha1(
                        (key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()
                    ).digest()
                    accept = base64.b64encode(digest).decode()
                    if self.failure == "upgrade":
                        accept = "wrong"
                    connection.sendall(
                        (
                            "HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                            + f"Sec-WebSocket-Accept: {accept}\r\n\r\n"
                        ).encode()
                    )
                    while data := stream.read(2):
                        first, second = data
                        assert first & 128 and second & 128, (
                            "client frames must be final and masked"
                        )
                        size = second & 127
                        if size in {126, 127}:
                            size = struct.unpack(
                                "!H" if size == 126 else "!Q",
                                stream.read(2 if size == 126 else 8),
                            )[0]
                        mask = stream.read(4)
                        payload = bytes(
                            byte ^ mask[i % 4]
                            for i, byte in enumerate(stream.read(size))
                        )
                        if first & 15 == 10:
                            assert payload == b"ping"
                            continue
                        message = json.loads(payload)
                        self.messages.append(message)
                        method = message["method"]
                        if method == "initialized":
                            continue
                        result = {}
                        if method == "initialize":
                            if self.failure == "initialize":
                                self.send(
                                    connection,
                                    {
                                        "id": message["id"],
                                        "error": {"message": "initialization refused"},
                                    },
                                )
                                continue
                            result = {"userAgent": "fixture"}
                        elif method == "thread/start":
                            result = {"thread": {"id": "thread-fixture"}}
                        elif method == "turn/start":
                            result = {
                                "turn": {"id": "turn-fixture", "status": "inProgress"}
                            }
                            # A completion may arrive before the turn/start reply.
                            if self.failure != "incomplete":
                                self.send(
                                    connection,
                                    {
                                        "method": "turn/completed",
                                        "params": {
                                            "threadId": "thread-fixture",
                                            "turn": {
                                                "id": "turn-fixture",
                                                "status": self.status,
                                            },
                                        },
                                    },
                                )
                            self.rollout.write_text(
                                "\n".join(
                                    json.dumps(row)
                                    for row in (
                                        {
                                            "type": "session_meta",
                                            "timestamp": "2026-09-05T15:00:00Z",
                                            "payload": {"id": "thread-fixture"},
                                        },
                                        {
                                            "type": "turn_context",
                                            "timestamp": "2026-09-05T15:00:01Z",
                                            "payload": {
                                                "model": message["params"]["model"],
                                                "effort": message["params"]["effort"],
                                            },
                                        },
                                        {
                                            "type": "event_msg",
                                            "payload": {
                                                "type": "task_complete"
                                                if self.status == "completed"
                                                else "turn_aborted"
                                            },
                                        },
                                    )
                                )
                            )
                        elif method == "thread/list":
                            if message["params"].get("cursor") is None:
                                result = {"data": [], "nextCursor": "second-page"}
                            else:
                                result = {
                                    "data": [
                                        {
                                            "id": "thread-fixture",
                                            "path": str(self.rollout),
                                            "status": {"type": "idle"},
                                        }
                                    ],
                                    "nextCursor": None,
                                }
                        else:
                            raise AssertionError(f"unexpected RPC {method}")
                        self.send(connection, {"id": message["id"], "result": result})
                        if method == "thread/start" and self.failure == "drop":
                            break
        except Exception as error:
            self.errors.append(error)
        finally:
            self.listener.close()

    def close(self):
        self.worker.join(timeout=6)
        assert not self.worker.is_alive(), "fake server did not join"
        if self.errors:
            raise self.errors[0]


class CodexThreadTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="codex-thread-", dir="/tmp")
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.environment = patch.dict(os.environ, {"CODEX_HOME": str(self.directory)})
        self.environment.start()
        self.addCleanup(self.environment.stop)

    def server(self, **kwargs):
        server = FakeServer(self.directory, **kwargs)
        self.addCleanup(server.close)
        return server

    def run_turn(self, server, *, timeout=3, prompt="fixture prompt"):
        log = io.StringIO()
        with (
            closing(subject.AppServer(server.path, timeout, log)) as client,
            redirect_stdout(io.StringIO()),
        ):
            client.initialize()
            result, code = subject.run_thread(
                client,
                cwd=self.directory,
                model="model-a",
                sandbox="workspace-write",
                effort="high",
                prompt=prompt,
            )
        return result, code, log

    def test_ordered_websocket_sequence_pins_coordinates_and_locates_native_rollout(
        self,
    ):
        server = self.server()
        result, code, log = self.run_turn(server)
        self.assertEqual(code, 0)
        self.assertEqual(
            result,
            {
                "threadId": "thread-fixture",
                "path": str(server.rollout),
                "status": "completed",
            },
        )
        methods = [m["method"] for m in server.messages]
        self.assertEqual(
            methods,
            [
                "initialize",
                "initialized",
                "thread/start",
                "turn/start",
                "thread/list",
                "thread/list",
            ],
        )
        self.assertEqual(
            server.messages[0]["params"]["capabilities"], {"experimentalApi": True}
        )
        self.assertEqual(
            server.messages[2]["params"],
            {
                "cwd": str(self.directory.resolve()),
                "model": "model-a",
                "sandbox": "workspaceWrite",
                "approvalPolicy": "never",
            },
        )
        self.assertEqual(
            server.messages[3]["params"],
            {
                "threadId": "thread-fixture",
                "model": "model-a",
                "effort": "high",
                "input": [{"type": "text", "text": "fixture prompt"}],
            },
        )
        self.assertIn("turn/completed", log.getvalue())
        native = ADAPTERS["codex"].read(server.rollout)
        self.assertEqual(native["accepted_model"], "model-a")
        self.assertEqual(native["accepted_effort"], "high")
        self.assertEqual(native["writers"][0]["terminal_state"], "complete")

    def test_missing_completion_times_out_with_named_non_success(self):
        server = self.server(failure="incomplete")
        with self.assertRaisesRegex(
            subject.DaemonError, "CODEX_DAEMON_INCOMPLETE.*turn/completed absent"
        ):
            self.run_turn(server, timeout=0.2)

    def test_drop_after_thread_start_never_reports_success(self):
        server = self.server(failure="drop")
        with self.assertRaises((subject.DaemonError, OSError)):
            self.run_turn(server)

    def test_absent_socket_is_named_and_resolution_records_exec_fallback(self):
        with self.assertRaisesRegex(
            subject.DaemonError, "CODEX_DAEMON_UNAVAILABLE: socket absent"
        ):
            subject.AppServer(subject.control_socket(), 1)
        result = subject.resolve_launch()
        self.assertEqual(result["argv"], ["tools/codex", "exec"])
        self.assertIn("socket absent", result["reason"])

    def test_initialize_error_is_named_and_resolution_never_starts_a_thread(self):
        server = self.server(failure="initialize")
        result = subject.resolve_launch()
        self.assertEqual(result["route"], "exec")
        self.assertIn("initialize", result["reason"])
        self.assertEqual([m["method"] for m in server.messages], ["initialize"])

    def test_read_only_resolution_selects_daemon_without_turn_or_config(self):
        server = self.server()
        (self.directory / "config.toml").write_text("INVALID TOML")
        result = subject.resolve_launch()
        self.assertEqual(result["route"], "app-server")
        server.worker.join(2)
        self.assertEqual(
            [m["method"] for m in server.messages], ["initialize", "initialized"]
        )

    def test_invalid_upgrade_is_refused(self):
        server = self.server(failure="upgrade")
        with self.assertRaisesRegex(subject.DaemonError, "CODEX_DAEMON_UPGRADE"):
            subject.AppServer(server.path, 2)

    def test_fragmentation_ping_and_large_request_use_real_websocket_frames(self):
        server = self.server(fragmented=True)
        _, code, _ = self.run_turn(server, prompt="z" * 66000)
        self.assertEqual(code, 0)
        self.assertEqual(len(server.messages[3]["params"]["input"][0]["text"]), 66000)

    def test_failed_terminal_returns_nonzero(self):
        server = self.server(status="failed")
        result, code, _ = self.run_turn(server)
        self.assertEqual(code, 1)
        self.assertEqual(result["status"], "failed")

    def test_cli_against_fake_daemon_records_argv_and_never_reads_user_config(self):
        server = self.server()
        _, context = launch_fixture(self.directory)
        (self.directory / "config.toml").write_text(
            "model = 'wrong'\nmodel_reasoning_effort = 'wrong'"
        )
        command = [
            sys.executable,
            str(ROOT / "tools/codex_thread.py"),
            "--cd",
            str(self.directory),
            "--model",
            "model-a",
            "--sandbox",
            "read-only",
            "--effort",
            "high",
            "--prompt",
            "fixture",
            "--log",
            str(self.directory / "events.jsonl"),
            "--launch-context",
            str(context),
            "--timeout",
            "5",
        ]
        result = subprocess.run(command, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout.splitlines()[-1])["path"], str(server.rollout)
        )
        declaration = json.loads((self.directory / "tier-resolution.json").read_text())
        self.assertEqual(declaration["agents"][0]["launcher"]["argv"], command)
        self.assertEqual(server.messages[2]["params"]["sandbox"], "readOnly")

    def test_cli_missing_completion_exits_nonzero_within_bound(self):
        self.server(failure="incomplete")
        _, context = launch_fixture(self.directory)
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools/codex_thread.py"),
                "--cd",
                str(self.directory),
                "--model",
                "model-a",
                "--sandbox",
                "read-only",
                "--effort",
                "high",
                "--prompt",
                "fixture",
                "--log",
                str(self.directory / "events.jsonl"),
                "--launch-context",
                str(context),
                "--timeout",
                "0.4",
            ],
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("turn/completed absent", result.stderr)

    def test_nonfinite_or_nonpositive_bounds_are_refused(self):
        for value in (0, -1, float("inf"), float("nan")):
            with self.assertRaisesRegex(subject.DaemonError, "CODEX_DAEMON_BOUND"):
                subject.AppServer(subject.control_socket(), value)


class BufferedWireTests(unittest.TestCase):
    """No kernel socket access; the same client consumes deterministic wire bytes.

    These supplement the Unix integration tests, which still require a host
    permitting bind/connect and are never skipped after a sandbox refusal.
    """

    def connection(self, messages, *, bad_accept=False, fragmented=False):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "socket-fixture"
        path.touch()
        key = base64.b64encode(b"0" * 16).decode()
        accept = base64.b64encode(
            hashlib.sha1((key + subject.WS_GUID).encode()).digest()
        ).decode()
        wire = bytearray(
            (
                "HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: "
                + ("wrong" if bad_accept else accept)
                + "\r\n\r\n"
            ).encode()
        )
        for message in messages:
            payload = json.dumps(message).encode()
            if fragmented:
                wire.extend(
                    FakeServer.frame(payload[:5], final=False)
                    + FakeServer.frame(b"ping", opcode=9)
                    + FakeServer.frame(payload[5:], opcode=0)
                )
            else:
                wire.extend(FakeServer.frame(payload))
        buffered = io.BytesIO(wire)
        transport = Mock(spec=socket.socket)
        transport.recv.side_effect = buffered.read
        with (
            patch.object(subject.socket, "socket", return_value=transport),
            patch.object(subject.os, "urandom", side_effect=lambda n: b"0" * n),
        ):
            client = subject.AppServer(path, 2, io.StringIO())
        self.addCleanup(client.close)
        return client, transport

    @staticmethod
    def sent_messages(transport):
        messages = []
        for call in transport.sendall.call_args_list[1:]:
            frame = call.args[0]
            if frame[0] & 15 == 10:
                continue
            assert frame[1] & 128
            size, offset = frame[1] & 127, 2
            if size in (126, 127):
                width = 2 if size == 126 else 8
                size = int.from_bytes(frame[offset : offset + width], "big")
                offset += width
            mask = frame[offset : offset + 4]
            payload = frame[offset + 4 :]
            assert len(payload) == size
            messages.append(
                json.loads(
                    bytes(value ^ mask[i % 4] for i, value in enumerate(payload))
                )
            )
        return messages

    def test_actual_codec_and_rpc_sequence_on_buffered_wire(self):
        replies = [
            {"id": 1, "result": {}},
            {"id": 2, "result": {"thread": {"id": "thread-fixture"}}},
            {
                "method": "turn/completed",
                "params": {
                    "threadId": "thread-fixture",
                    "turn": {"id": "turn-fixture", "status": "completed"},
                },
            },
            {"id": 3, "result": {"turn": {"id": "turn-fixture"}}},
            {"id": 4, "result": {"data": [], "nextCursor": "page2"}},
            {
                "id": 5,
                "result": {
                    "data": [
                        {"id": "thread-fixture", "path": "/fixture/rollout.jsonl"}
                    ],
                    "nextCursor": None,
                },
            },
        ]
        client, transport = self.connection(replies, fragmented=True)
        client.initialize()
        with redirect_stdout(io.StringIO()):
            result, code = subject.run_thread(
                client,
                cwd=ROOT,
                model="model-a",
                sandbox="read-only",
                effort="high",
                prompt="z" * 66000,
            )
        self.assertEqual((result["path"], code), ("/fixture/rollout.jsonl", 0))
        messages = self.sent_messages(transport)
        self.assertEqual(
            [m["method"] for m in messages],
            [
                "initialize",
                "initialized",
                "thread/start",
                "turn/start",
                "thread/list",
                "thread/list",
            ],
        )
        self.assertEqual(
            messages[2]["params"],
            {
                "model": "model-a",
                "sandbox": "readOnly",
                "approvalPolicy": "never",
                "cwd": str(ROOT),
            },
        )
        self.assertEqual(messages[3]["params"]["effort"], "high")
        self.assertEqual(messages[3]["params"]["model"], "model-a")
        self.assertEqual(len(messages[3]["params"]["input"][0]["text"]), 66000)

    def test_bound_expiry_and_disconnect_cannot_be_terminal_success(self):
        client, transport = self.connection([])
        for failure in (
            TimeoutError("bound expired"),
            subject.DaemonError("disconnected"),
        ):
            transport.recv.side_effect = failure
            with self.assertRaisesRegex(subject.DaemonError, "turn/completed absent"):
                client.wait_turn("thread-fixture", "turn-fixture")

    def test_initialization_error_and_wrong_upgrade_are_named(self):
        client, _ = self.connection(
            [{"id": 1, "error": {"message": "fixture refusal"}}]
        )
        with self.assertRaisesRegex(
            subject.DaemonError, "CODEX_DAEMON_RPC: initialize"
        ):
            client.initialize()
        with self.assertRaisesRegex(subject.DaemonError, "CODEX_DAEMON_UPGRADE"):
            self.connection([], bad_accept=True)

    def test_foreign_completion_is_ignored_and_failed_turn_is_not_success(self):
        client, _ = self.connection(
            [
                {
                    "method": "turn/completed",
                    "params": {
                        "threadId": "foreign",
                        "turn": {"id": "foreign", "status": "completed"},
                    },
                },
                {
                    "method": "turn/completed",
                    "params": {
                        "threadId": "thread-fixture",
                        "turn": {"id": "turn-fixture", "status": "failed"},
                    },
                },
            ]
        )
        self.assertEqual(client.wait_turn("thread-fixture", "turn-fixture"), "failed")


if __name__ == "__main__":
    unittest.main()
