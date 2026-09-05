#!/usr/bin/env python3
"""Run a pinned turn on the existing daemon; --resolve only probes initialize.

JSON-RPC lifecycle: https://learn.chatgpt.com/docs/app-server
The Unix control socket requires an HTTP WebSocket upgrade on `/`. The CLI
proxy is only a byte relay; this client connects directly and owns the upgrade.
Launches require --launch-context, as tools/codex does. Notifications go to
--log; stdout identifies the thread and the rollout returned by thread/list.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import math
import os
import socket
import struct
import sys
import time
from collections.abc import Mapping
from contextlib import closing
from pathlib import Path
from typing import Any, TextIO

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.launch_preconditions import codex_home, record_launch

WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
MAX_MESSAGE_BYTES = 16 * 1024 * 1024
SANDBOXES = {"read-only": "readOnly", "workspace-write": "workspaceWrite"}


class DaemonError(ValueError):
    """The daemon did not establish the requested result within the bound."""


def control_socket() -> Path:
    return codex_home() / "app-server-control/app-server-control.sock"


class AppServer:
    """A bounded, serial JSON-RPC connection; no config or credential reads."""

    def __init__(self, path: Path, timeout: float, log: TextIO | None = None):
        if not math.isfinite(timeout) or timeout <= 0:
            raise DaemonError("CODEX_DAEMON_BOUND: timeout must be finite and positive")
        if not path.exists():
            raise DaemonError(f"CODEX_DAEMON_UNAVAILABLE: socket absent at {path}")
        self.deadline = time.monotonic() + timeout
        self.log = log
        self.serial = 0
        self.completions: list[Mapping[str, Any]] = []
        self.connection = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            self._bound()
            self.connection.connect(str(path))
            self._upgrade()
        except (OSError, ValueError) as error:
            self.close()
            raise DaemonError(f"CODEX_DAEMON_UNAVAILABLE: {path}: {error}") from error

    def close(self) -> None:
        self.connection.close()

    def _bound(self) -> None:
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            raise DaemonError("CODEX_DAEMON_TIMEOUT: operation exceeded its bound")
        self.connection.settimeout(remaining)

    def _read(self, size: int) -> bytes:
        result = bytearray()
        while len(result) < size:
            self._bound()
            part = self.connection.recv(size - len(result))
            if not part:
                raise DaemonError("CODEX_DAEMON_DISCONNECTED: socket closed")
            result.extend(part)
        return bytes(result)

    def _write(self, payload: bytes) -> None:
        self._bound()
        self.connection.sendall(payload)

    def _upgrade(self) -> None:
        key = base64.b64encode(os.urandom(16)).decode()
        self._write(
            (
                "GET / HTTP/1.1\r\nHost: localhost\r\nUpgrade: websocket\r\n"
                "Connection: Upgrade\r\nSec-WebSocket-Version: 13\r\n"
                f"Sec-WebSocket-Key: {key}\r\n\r\n"
            ).encode()
        )
        header = bytearray()
        while not header.endswith(b"\r\n\r\n"):
            if len(header) >= 65536:
                raise DaemonError("CODEX_DAEMON_UPGRADE: oversized response")
            header.extend(self._read(1))
        lines = header.decode("ascii").split("\r\n")
        fields = {
            name.lower(): value.strip()
            for line in lines[1:]
            if ":" in line
            for name, value in [line.split(":", 1)]
        }
        accept = base64.b64encode(
            hashlib.sha1((key + WS_GUID).encode()).digest()
        ).decode()
        if (
            lines[0].split()[:2] != ["HTTP/1.1", "101"]
            or fields.get("upgrade", "").lower() != "websocket"
            or "upgrade"
            not in fields.get("connection", "").lower().replace(" ", "").split(",")
            or fields.get("sec-websocket-accept", "") != accept
        ):
            raise DaemonError("CODEX_DAEMON_UPGRADE: WebSocket handshake refused")

    def _frame(self, payload: bytes, opcode: int = 1) -> None:
        size = len(payload)
        if size > MAX_MESSAGE_BYTES:
            raise DaemonError("CODEX_DAEMON_PROTOCOL: oversized message")
        length = (
            bytes([size | 128])
            if size < 126
            else (
                b"\xfe" + struct.pack("!H", size)
                if size < 65536
                else b"\xff" + struct.pack("!Q", size)
            )
        )
        mask = os.urandom(4)
        masked = bytes(value ^ mask[i % 4] for i, value in enumerate(payload))
        self._write(bytes([128 | opcode]) + length + mask + masked)

    def send(self, message: Mapping[str, Any]) -> None:
        self._frame(json.dumps(message).encode())

    def receive(self) -> Mapping[str, Any]:
        payload = bytearray()
        started = False
        while True:
            first, second = self._read(2)
            opcode, final = first & 15, bool(first & 128)
            size = second & 127
            if size == 126:
                size = struct.unpack("!H", self._read(2))[0]
            elif size == 127:
                size = struct.unpack("!Q", self._read(8))[0]
            if first & 112 or second & 128 or size + len(payload) > MAX_MESSAGE_BYTES:
                raise DaemonError("CODEX_DAEMON_PROTOCOL: invalid frame")
            if opcode >= 8 and (not final or size > 125):
                raise DaemonError("CODEX_DAEMON_PROTOCOL: invalid control frame")
            part = self._read(size)
            if opcode == 8:
                raise DaemonError("CODEX_DAEMON_DISCONNECTED: WebSocket closed")
            if opcode in {9, 10}:
                if opcode == 9:
                    self._frame(part, 10)
                continue
            if opcode != (0 if started else 1):
                raise DaemonError(
                    "CODEX_DAEMON_PROTOCOL: expected text or continuation"
                )
            started = True
            payload.extend(part)
            if final:
                break
        message = json.loads(payload)
        if not isinstance(message, dict):
            raise DaemonError("CODEX_DAEMON_PROTOCOL: expected JSON-RPC object")
        if self.log is not None:
            self.log.write(json.dumps(message) + "\n")
            self.log.flush()
        if message.get("method") == "turn/completed":
            self.completions.append(message.get("params", {}))
        if "method" in message and "id" in message:
            self.send(
                {
                    "id": message["id"],
                    "error": {
                        "code": -32601,
                        "message": "non-interactive client refuses server requests",
                    },
                }
            )
        return message

    def request(self, method: str, params: Mapping[str, Any]) -> Mapping[str, Any]:
        self.serial += 1
        request_id = self.serial
        self.send({"id": request_id, "method": method, "params": params})
        while True:
            reply = self.receive()
            if "method" in reply or reply.get("id") != request_id:
                continue
            if "error" in reply:
                raise DaemonError(f"CODEX_DAEMON_RPC: {method}: {reply['error']}")
            result = reply.get("result")
            if not isinstance(result, dict):
                raise DaemonError(
                    f"CODEX_DAEMON_PROTOCOL: {method} result is unreadable"
                )
            return result

    def initialize(self) -> None:
        self.request(
            "initialize",
            {
                "clientInfo": {"name": "plumbrule", "version": "1.0.0"},
                "capabilities": {"experimentalApi": True},
            },
        )
        self.send({"method": "initialized", "params": {}})

    def wait_turn(self, thread_id: str, turn_id: str) -> str:
        while True:
            while self.completions:
                params = self.completions.pop(0)
                turn = params.get("turn", {})
                if (
                    params.get("threadId", thread_id) == thread_id
                    and turn.get("id") == turn_id
                ):
                    status = turn.get("status")
                    if status not in {"completed", "interrupted", "failed"}:
                        raise DaemonError(
                            "CODEX_DAEMON_PROTOCOL: unknown terminal status"
                        )
                    return str(status)
            try:
                self.receive()
            except (TimeoutError, DaemonError) as error:
                raise DaemonError(
                    f"CODEX_DAEMON_INCOMPLETE: turn/completed absent: {error}"
                ) from error

    def rollout_path(self, thread_id: str) -> str:
        cursor = None
        seen: set[str] = set()
        while True:
            result = self.request(
                "thread/list",
                {
                    "sourceKinds": ["appServer"],
                    "limit": 100,
                    "cursor": cursor,
                },
            )
            for thread in result["data"]:
                if (
                    thread.get("id") == thread_id
                    and isinstance(thread.get("path"), str)
                    and thread["path"]
                ):
                    return str(thread["path"])
            cursor = result.get("nextCursor")
            if not isinstance(cursor, str) or cursor in seen:
                raise DaemonError(f"CODEX_DAEMON_ROLLOUT_ABSENT: {thread_id}")
            seen.add(cursor)


def resolve_launch(path: Path | None = None, timeout: float = 5) -> dict[str, Any]:
    """A read-only selection; fallback is explicit and never starts a process."""
    path = control_socket() if path is None else path
    try:
        with closing(AppServer(path, timeout)) as client:
            client.initialize()
    except (OSError, ValueError) as error:
        return {"route": "exec", "argv": ["tools/codex", "exec"], "reason": str(error)}
    return {
        "route": "app-server",
        "argv": ["python3", "tools/codex_thread.py"],
        "socket": str(path),
    }


def run_thread(
    client: AppServer, *, cwd: Path, model: str, sandbox: str, effort: str, prompt: str
) -> tuple[dict[str, str], int]:
    thread = client.request(
        "thread/start",
        {
            "cwd": str(cwd.resolve()),
            "model": model,
            "sandbox": SANDBOXES[sandbox],
            "approvalPolicy": "never",
        },
    )["thread"]
    thread_id = thread["id"]
    print(json.dumps({"threadId": thread_id}), flush=True)
    turn = client.request(
        "turn/start",
        {
            "threadId": thread_id,
            "input": [{"type": "text", "text": prompt}],
            "model": model,
            "effort": effort,
        },
    )["turn"]
    status = client.wait_turn(thread_id, turn["id"])
    result = {
        "threadId": thread_id,
        "path": client.rollout_path(thread_id),
        "status": status,
    }
    return result, 0 if status == "completed" else 1


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0], allow_abbrev=False
    )
    parser.add_argument(
        "--resolve", action="store_true", help="initialize only; print the launch route"
    )
    parser.add_argument("--cd", type=Path)
    parser.add_argument("--model")
    parser.add_argument("--sandbox", choices=tuple(SANDBOXES))
    parser.add_argument("--effort")
    parser.add_argument("--prompt")
    parser.add_argument("--log", type=Path)
    parser.add_argument("--launch-context", type=Path)
    parser.add_argument("--timeout", type=float, default=3600)
    args = parser.parse_args(argv)
    if args.resolve:
        print(json.dumps(resolve_launch(timeout=min(args.timeout, 5))))
        return 0
    if not all(
        (
            args.cd,
            args.model,
            args.sandbox,
            args.effort,
            args.prompt,
            args.log,
            args.launch_context,
        )
    ):
        parser.error(
            "launch requires --cd, --model, --sandbox, --effort, --prompt, --log and --launch-context"
        )
    try:
        with args.log.open("x", encoding="utf-8") as log:
            # Declared before the bound starts: the record spawns the binary and
            # writes the declaration, host-dependent work the daemon's budget
            # must not pay for (measured 0.550 s against a 0.4 s bound).
            record_launch(
                args.launch_context,
                [sys.executable, str(Path(__file__).resolve()), *argv],
                route="app-server",
            )
            with closing(AppServer(control_socket(), args.timeout, log)) as client:
                client.initialize()
                result, code = run_thread(
                    client,
                    cwd=args.cd,
                    model=args.model,
                    sandbox=args.sandbox,
                    effort=args.effort,
                    prompt=args.prompt,
                )
                print(json.dumps(result), flush=True)
                return code
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"delegated thread blocked: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
