"""Owned fresh app-server transport and process-bound model availability.

This starts no model turn. The same connection supplies model/list and dispatch;
installed files never attest the identity of an already-running daemon.
"""

from __future__ import annotations

import json
import math
import os
import re
import select
import signal
import subprocess
import time
import uuid
from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, TextIO

from tools.launch_preconditions import (
    CODEX_VERSION,
    installed_codex_version,
    resolved_codex_path,
)

MAX_MESSAGE_BYTES = 16 * 1024 * 1024
TURN_INPUT_MAX_CHARS = 1_048_576
RUNTIME_SCHEMA = "plumbrule-codex-process-v1"
CLIENT_INFO = {"name": "plumbrule", "version": "1.0.0"}
# The server names its own version after an originator: the host's
# CODEX_INTERNAL_ORIGINATOR_OVERRIDE when set (a Codex Desktop shell sets
# `Codex Desktop`), otherwise the initializing client's name — measured
# 2026-09-28 on codex-cli 0.157.1 from a Claude Code shell:
# `plumbrule/0.157.1 (Mac OS 15.7.7; x86_64) … (plumbrule; 1.0.0)`.
# Either originator yields only the whole version, prerelease and build included,
# which must still equal the launcher's.
SERVER_VERSION = re.compile(
    rf"(?:codex[^/]*|{re.escape(CLIENT_INFO['name'])})/({CODEX_VERSION})", re.IGNORECASE
)


def require_turn_input(text: str) -> None:
    if len(text) > TURN_INPUT_MAX_CHARS:
        raise ValueError(
            f"CODEX_INPUT_TOO_LARGE: {len(text)} characters exceed the app-server turn input limit {TURN_INPUT_MAX_CHARS}; no thread was started"
        )


def _file_identity(path: Path) -> list[int]:
    stat = path.stat()
    return [stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns]


def require_catalogue_runtime(
    catalogue: Mapping[str, Any], runtime: Mapping[str, Any]
) -> None:
    """Reject a historical, foreign-installation or foreign-process catalogue."""
    if (
        runtime.get("schema") != RUNTIME_SCHEMA
        or runtime.get("transport") != "fresh-app-server-stdio"
        or not isinstance(runtime.get("pid"), int)
        or not runtime.get("process_nonce")
        or not isinstance(runtime.get("binary"), str)
        or not Path(runtime["binary"]).is_absolute()
        or not runtime.get("version")
        or runtime.get("server_version") != runtime.get("version")
        or catalogue.get("runtime") != runtime
    ):
        raise ValueError(
            "CODEX_CATALOGUE_RUNTIME: catalogue does not identify this process"
        )


class FreshAppServer:
    """Bounded serial JSON-RPC over the selected executable's owned stdio pipe."""

    def __init__(
        self, path: Path | None, timeout: float, log: TextIO | None = None
    ) -> None:
        if not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("CODEX_RUNTIME_BOUND: timeout must be finite and positive")
        binary = resolved_codex_path() if path is None else path.resolve()
        before = _file_identity(binary)
        version = installed_codex_version(binary)
        self.timeout = timeout
        self.deadline = time.monotonic() + timeout
        self.log = log
        self.on_request: (
            Callable[[str, Mapping[str, Any]], Mapping[str, Any]] | None
        ) = None
        self.serial = 0
        self.completions: list[Mapping[str, Any]] = []
        self._pending = bytearray()
        self.process = subprocess.Popen(
            [str(binary), "app-server", "--listen", "stdio://"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            bufsize=0,
            start_new_session=True,
        )
        self._identity: dict[str, Any] = {
            "schema": RUNTIME_SCHEMA,
            "transport": "fresh-app-server-stdio",
            "binary": str(binary),
            "version": version,
            "binary_stat": before,
            "pid": self.process.pid,
            "process_nonce": uuid.uuid4().hex,
        }
        if _file_identity(binary) != before:
            self.close()
            raise ValueError("CODEX_RUNTIME_CHANGED: executable changed during launch")

    def close(self) -> None:
        if self.process.stdin is not None and not self.process.stdin.closed:
            self.process.stdin.close()
        try:
            self.process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(self.process.pid, signal.SIGTERM)
                self.process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                os.killpg(self.process.pid, signal.SIGKILL)
                self.process.wait(timeout=2)
            except ProcessLookupError:
                pass
        if self.process.stdout is not None:
            self.process.stdout.close()

    def _remaining(self) -> float:
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            raise ValueError("CODEX_RUNTIME_TIMEOUT: operation exceeded its bound")
        return remaining

    def send(self, message: Mapping[str, Any]) -> None:
        payload = json.dumps(message).encode() + b"\n"
        if len(payload) > MAX_MESSAGE_BYTES:
            raise ValueError("CODEX_RUNTIME_PROTOCOL: oversized request")
        assert self.process.stdin is not None
        offset = 0
        while offset < len(payload):
            if not select.select([], [self.process.stdin], [], self._remaining())[1]:
                raise ValueError("CODEX_RUNTIME_TIMEOUT: write timed out")
            offset += os.write(
                self.process.stdin.fileno(), payload[offset : offset + 4096]
            )

    def receive(self) -> Mapping[str, Any]:
        assert self.process.stdout is not None
        while b"\n" not in self._pending:
            if not select.select([self.process.stdout], [], [], self._remaining())[0]:
                raise ValueError("CODEX_RUNTIME_TIMEOUT: read timed out")
            chunk = os.read(self.process.stdout.fileno(), 65536)
            if not chunk:
                raise ValueError("CODEX_RUNTIME_DISCONNECTED: app-server closed stdout")
            self._pending.extend(chunk)
            if len(self._pending) > MAX_MESSAGE_BYTES:
                raise ValueError("CODEX_RUNTIME_PROTOCOL: oversized response")
        line, _, remainder = self._pending.partition(b"\n")
        self._pending = bytearray(remainder)
        message = json.loads(line)
        if not isinstance(message, dict):
            raise ValueError("CODEX_RUNTIME_PROTOCOL: expected JSON-RPC object")
        if self.log is not None:
            self.log.write(json.dumps(message) + "\n")
            self.log.flush()
        if message.get("method") == "turn/completed":
            self.completions.append(message.get("params", {}))
        if "method" in message and "id" in message:
            if self.on_request is None:
                self.send(
                    {
                        "id": message["id"],
                        "error": {
                            "code": -32601,
                            "message": "non-interactive client refuses server requests",
                        },
                    }
                )
            else:
                try:
                    response = self.on_request(
                        str(message["method"]), message.get("params", {})
                    )
                except (ValueError, OSError) as error:
                    self.send(
                        {
                            "id": message["id"],
                            "error": {"code": -32603, "message": str(error)},
                        }
                    )
                else:
                    self.send({"id": message["id"], "result": response})
        return message

    def request(self, method: str, params: Mapping[str, Any]) -> Mapping[str, Any]:
        self.serial += 1
        request_id = self.serial
        self.send({"id": request_id, "method": method, "params": params})
        if method == "turn/start":
            self.deadline = time.monotonic() + self.timeout
        while True:
            reply = self.receive()
            if "method" in reply or reply.get("id") != request_id:
                continue
            if "error" in reply:
                raise ValueError(f"CODEX_RUNTIME_RPC: {method}: {reply['error']}")
            result = reply.get("result")
            if not isinstance(result, dict):
                raise ValueError(f"CODEX_RUNTIME_PROTOCOL: {method} result unreadable")
            return result

    def initialize(self) -> None:
        result = self.request(
            "initialize",
            {
                "clientInfo": dict(CLIENT_INFO),
                "capabilities": {"experimentalApi": True},
            },
        )
        agent = result.get("userAgent")
        self._identity["server_user_agent"] = agent
        observed = SERVER_VERSION.search(agent) if isinstance(agent, str) else None
        if observed is None:
            raise ValueError(
                "CODEX_RUNTIME_IDENTITY_UNAVAILABLE: initialize omitted server version"
            )
        self._identity["server_version"] = f"codex-cli {observed[1]}"
        if self._identity["version"] != self._identity["server_version"]:
            raise ValueError(
                "CODEX_RUNTIME_CHANGED: server version differs from launcher"
            )
        self.send({"method": "initialized", "params": {}})

    def runtime_identity(self) -> dict[str, Any]:
        return dict(self._identity)

    def collect_catalogue(self) -> dict[str, Any]:
        if "server_version" not in self._identity:
            raise ValueError("CODEX_RUNTIME_IDENTITY_UNAVAILABLE: initialize first")
        rows: list[Mapping[str, Any]] = []
        cursor: str | None = None
        seen: set[str] = set()
        pages = 0
        while True:
            params: dict[str, Any] = {"includeHidden": True, "limit": 100}
            if cursor is not None:
                params["cursor"] = cursor
            page = self.request("model/list", params)
            data = page.get("data")
            if not isinstance(data, list) or any(
                not isinstance(row, Mapping) for row in data
            ):
                raise ValueError("CODEX_CATALOGUE_RUNTIME: unreadable model/list")
            rows.extend(data)
            pages += 1
            cursor = page.get("nextCursor")
            if cursor is None:
                break
            if not isinstance(cursor, str) or not cursor or cursor in seen:
                raise ValueError("CODEX_CATALOGUE_RUNTIME: invalid pagination cursor")
            seen.add(cursor)
        return {
            "data": rows,
            "nextCursor": None,
            "runtime": self.runtime_identity(),
            "queried_at_utc": datetime.now(UTC).isoformat(),
            "pages": pages,
        }
