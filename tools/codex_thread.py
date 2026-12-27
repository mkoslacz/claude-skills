#!/usr/bin/env python3
"""Run a pinned turn on the existing daemon; --resolve only probes initialize.

JSON-RPC lifecycle: https://learn.chatgpt.com/docs/app-server
The Unix control socket requires an HTTP WebSocket upgrade on `/`. The CLI
proxy is only a byte relay; this client connects directly and owns the upgrade.
Launches require --launch-context, as tools/codex does. Notifications go to
--log; stdout identifies the thread and the rollout returned by thread/read.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import math
import os
import shlex
import socket
import struct
import subprocess
import sys
import time
from collections.abc import Callable, Mapping, Sequence
from contextlib import closing
from datetime import datetime
from pathlib import Path
from typing import Any, TextIO

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import codex_native, context_packet
from tools.launch_preconditions import (
    PROBE_TASK_CLASS,
    VERIFICATION_TASK_CLASS,
    assert_verifier_readiness,
    argv_flag_value,
    codex_home,
    launch_context_catalogue,
    probe_launch_coordinates,
    record_launch,
    require_delegated_children_binding,
)
from tools.protected_runtime_record import ADAPTERS, _instant, codex_spawned_thread_ids

WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
MAX_MESSAGE_BYTES = 16 * 1024 * 1024
SANDBOXES = {"read-only": "read-only", "workspace-write": "workspace-write"}
SOCKET_ENVIRONMENT = "CODEX_APP_SERVER_SOCKET"
DELEGATED_SOURCE_KINDS = (
    "subAgent",
    "subAgentReview",
    "subAgentCompact",
    "subAgentThreadSpawn",
    "subAgentOther",
)


class DaemonError(ValueError):
    """The daemon did not establish the requested result within the bound."""


def socket_override(typed: str | None = None) -> str | None:
    """The socket this dispatch was handed explicitly, from argv or the environment.

    Read before the `CODEX_HOME` derivation, never after it, so an override never
    has to be longer than the derivation it replaces.
    """

    if typed is not None:
        return typed
    return os.environ.get(SOCKET_ENVIRONMENT) or None


def control_socket(override: str | None = None) -> Path:
    """The daemon's control socket: the explicit override, else the CODEX_HOME path.

    The override is passed to `connect` exactly as given, so a relative path stays
    relative — and that is the whole point. `bind`/`connect` copy the bytes they are
    handed into `sun_path`, 104 bytes on macOS, and never the path those bytes
    resolve to, so a short relative name from a process that has changed into its
    own root fits under a temporary root whose resolved derivation cannot: measured
    on this host, the `CODEX_HOME` derivation is 111 B under the default temporary
    root and about 268 B under the managed probe's contained one. With no override
    the derivation is unchanged.
    """

    value = socket_override(override)
    if value is not None:
        return Path(value)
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

    def read_thread(self, thread_id: str) -> Mapping[str, Any]:
        # thread/read is the exact reading; thread/list scans every session on
        # disk and did not carry a just-started thread when measured live.
        thread = self.request("thread/read", {"threadId": thread_id}).get("thread")
        if not isinstance(thread, dict) or thread.get("id") != thread_id:
            raise DaemonError(f"CODEX_DAEMON_ROLLOUT_ABSENT: {thread_id}")
        return thread

    def rollout_path(self, thread_id: str) -> str:
        thread = self.read_thread(thread_id)
        path = thread.get("path")
        if not isinstance(path, str) or not path:
            raise DaemonError(f"CODEX_DAEMON_ROLLOUT_ABSENT: {thread_id}")
        return path

    @staticmethod
    def _source_kind(thread: Mapping[str, Any]) -> str | None:
        value = thread.get("sourceKind")
        if isinstance(value, str) and value:
            return value
        if thread.get("threadSource") == "subagent":
            return "subAgent"
        source = thread.get("source")
        if isinstance(source, Mapping):
            for key in source:
                if str(key).casefold() == "subagent":
                    return "subAgent"
        return None

    @staticmethod
    def _parent_thread_id(thread: Mapping[str, Any]) -> str | None:
        value = thread.get("parentThreadId", thread.get("parent_thread_id"))
        if isinstance(value, str) and value:
            return value
        source = thread.get("source")
        if not isinstance(source, Mapping):
            return None
        nested = next(
            (
                child
                for key, child in source.items()
                if str(key).casefold() == "subagent" and isinstance(child, Mapping)
            ),
            None,
        )
        spawn = nested.get("thread_spawn") if isinstance(nested, Mapping) else None
        parent = spawn.get("parent_thread_id") if isinstance(spawn, Mapping) else None
        return parent if isinstance(parent, str) and parent else None

    def list_threads(self, source_kinds: Sequence[str]) -> list[dict[str, Any]]:
        """List threads of the given source kinds without loading one of them.

        `thread/list` scans the sessions on disk and reports each row's own status;
        a row the daemon has not loaded reads `status.type` `notLoaded`, and that
        value is the evidence the listing resumed nothing. It is reported as the
        daemon gave it rather than normalized away, and no turn and no `thread/read`
        follows — which is what makes this the one mode that costs a session
        nothing.
        """

        rows: list[Mapping[str, Any]] = []
        cursor: str | None = None
        seen_cursors: set[str] = set()
        while True:
            params: dict[str, Any] = {"sourceKinds": list(source_kinds), "limit": 100}
            if cursor is not None:
                params["cursor"] = cursor
            page = self.request("thread/list", params)
            data = page.get("data")
            if not isinstance(data, list) or any(
                not isinstance(row, Mapping) for row in data
            ):
                raise DaemonError(
                    "CODEX_DAEMON_PROTOCOL: thread/list returned unreadable rows"
                )
            rows.extend(data)
            next_cursor = page.get("nextCursor")
            if next_cursor is None:
                break
            if (
                not isinstance(next_cursor, str)
                or not next_cursor
                or next_cursor in seen_cursors
            ):
                raise DaemonError(
                    "CODEX_DAEMON_PROTOCOL: thread/list pagination is unreadable"
                )
            seen_cursors.add(next_cursor)
            cursor = next_cursor
        listed: list[dict[str, Any]] = []
        for row in rows:
            identity = row.get("id")
            if not isinstance(identity, str) or not identity:
                raise DaemonError(
                    "CODEX_DAEMON_PROTOCOL: listed thread identity is absent"
                )
            status = row.get("status")
            listed.append(
                {
                    "id": identity,
                    "sourceKind": self._source_kind(row),
                    "status": status.get("type")
                    if isinstance(status, Mapping)
                    else None,
                    "path": row.get("path"),
                }
            )
        return listed

    def child_rollouts(
        self, parent_thread_id: str, spawned_thread_ids: Sequence[str] = ()
    ) -> list[dict[str, str]]:
        """List, re-read and bind every direct child to its native rollout."""

        rows: list[Mapping[str, Any]] = []
        cursor: str | None = None
        seen_cursors: set[str] = set()
        while True:
            params: dict[str, Any] = {
                "parentThreadId": parent_thread_id,
                "sourceKinds": list(DELEGATED_SOURCE_KINDS),
                "limit": 100,
            }
            if cursor is not None:
                params["cursor"] = cursor
            page = self.request("thread/list", params)
            data = page.get("data")
            if not isinstance(data, list) or any(
                not isinstance(row, Mapping) for row in data
            ):
                raise DaemonError(
                    "DELEGATED_CHILDREN_UNREADABLE: thread/list returned unreadable children"
                )
            rows.extend(data)
            next_cursor = page.get("nextCursor")
            if next_cursor is None:
                break
            if (
                not isinstance(next_cursor, str)
                or not next_cursor
                or next_cursor in seen_cursors
            ):
                raise DaemonError(
                    "DELEGATED_CHILDREN_UNREADABLE: thread/list pagination is unreadable"
                )
            seen_cursors.add(next_cursor)
            cursor = next_cursor

        listed_ids = {row.get("id") for row in rows if isinstance(row.get("id"), str)}
        rows.extend(
            {"id": child_id}
            for child_id in spawned_thread_ids
            if child_id not in listed_ids
        )

        children: list[dict[str, str]] = []
        seen_ids: set[str] = set()
        for row in rows:
            child_id = row.get("id")
            if not isinstance(child_id, str) or not child_id or child_id in seen_ids:
                raise DaemonError(
                    "DELEGATED_CHILDREN_UNREADABLE: child thread identity is absent or duplicate"
                )
            seen_ids.add(child_id)
            child = self.read_thread(child_id)
            parent = self._parent_thread_id(child)
            source_kind = self._source_kind(child)
            path = child.get("path")
            if parent != parent_thread_id:
                raise DaemonError(
                    f"DELEGATED_CHILDREN_UNREADABLE: child {child_id} has no matching parentThreadId"
                )
            if source_kind not in DELEGATED_SOURCE_KINDS:
                raise DaemonError(
                    f"DELEGATED_CHILDREN_UNREADABLE: child {child_id} has no subAgent sourceKind"
                )
            if not isinstance(path, str) or not path:
                raise DaemonError(
                    f"DELEGATED_CHILDREN_UNREADABLE: child {child_id} has no rollout path"
                )
            try:
                codex_native.read_rollout_bytes(Path(path))
            except codex_native.RolloutReadError as error:
                raise DaemonError(
                    f"DELEGATED_CHILDREN_UNREADABLE: child {child_id} rollout is unreadable: {error}"
                ) from error
            except OSError as error:
                raise DaemonError(
                    f"DELEGATED_CHILDREN_UNREADABLE: child {child_id} rollout is unreadable"
                ) from error
            children.append(
                {
                    "threadId": child_id,
                    "parentThreadId": parent,
                    "sourceKind": source_kind,
                    "path": path,
                }
            )
        return sorted(children, key=lambda child: child["threadId"])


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
    client: AppServer,
    *,
    cwd: Path,
    model: str,
    sandbox: str,
    effort: str,
    prompt: str,
    multi_agent: bool = False,
    dynamic_tools: list[dict[str, Any]] | None = None,
    service_tier: str | None = None,
    on_started: Callable[[str, str], None] | None = None,
) -> tuple[dict[str, Any], int]:
    from tools.codex_runtime import require_turn_input

    require_turn_input(prompt)
    start: dict[str, Any] = {
        "cwd": str(cwd.resolve()),
        "model": model,
        "sandbox": SANDBOXES[sandbox],
        "approvalPolicy": "never",
    }
    config: dict[str, Any] = {}
    if multi_agent:
        config["features"] = {"multi_agent": True}
    if dynamic_tools is not None:
        start["dynamicTools"] = dynamic_tools
        config["features"] = {"multi_agent": False}
    if service_tier is not None:
        config["service_tier"] = service_tier
    if config:
        start["config"] = config
    thread = client.request("thread/start", start)["thread"]
    thread_id = thread["id"]
    if on_started is not None:
        on_started(thread_id, client.rollout_path(thread_id))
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
    root_path = client.rollout_path(thread_id)
    result: dict[str, Any] = {
        "threadId": thread_id,
        "path": root_path,
        "status": status,
    }
    if multi_agent or dynamic_tools is not None:
        result["children"] = client.child_rollouts(
            thread_id, codex_spawned_thread_ids(Path(root_path))
        )
    return result, 0 if status == "completed" else 1


def probe_argv(argv: Sequence[str], model: str, effort: str, sandbox: str) -> list[str]:
    """Write the resolved probe coordinates back into the argv that is recorded.

    The launch context stores the argv this process dispatched, and `launch_pair`
    reads the pair out of it, so a coordinate the resolver supplied has to appear
    there exactly as a typed one would.
    """

    completed = list(argv)
    for flag, value in (
        ("--model", model),
        ("--effort", effort),
        ("--sandbox", sandbox),
    ):
        if argv_flag_value(completed, flag) is None:
            completed += [flag, value]
    return completed


def socket_argv(argv: Sequence[str], override: str) -> list[str]:
    """Write an environment-supplied socket back into the argv that is recorded.

    Same rule as `probe_argv`: a coordinate this process resolved rather than read
    from its own command line still has to appear in the launch context exactly as a
    typed one would, or the record names a different dispatch from the one that ran.
    """

    completed = list(argv)
    if argv_flag_value(completed, "--socket") is None:
        completed += ["--socket", override]
    return completed


def bind_verifier_native(context: Path, result: Mapping[str, Any]) -> Path | None:
    """Bind a protected Codex call to the daemon's returned native rollout.

    Worker launchers already retain this result wrapper themselves. A guide-less
    verifier has no wave closer, so this client writes the same native binding
    only for the closed verification role. The adapter immediately re-reads the
    wrapper, proving that its thread identity and rollout path agree.
    """

    metadata = json.loads(context.read_text(encoding="utf-8"))
    if not isinstance(metadata, Mapping):
        raise TypeError("launch context must be an object")
    if metadata.get("task_class") != VERIFICATION_TASK_CLASS:
        return None
    payload = dict(result)
    payload.setdefault("children", [])
    record = Path(metadata["record"])
    with record.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(payload, sort_keys=True) + "\n")
    ADAPTERS["codex"].read_verifier(record)
    return record


def writer_record(context: Path) -> Path | None:
    """The record a guide-wave writer launched through this client retains.

    `tools/codex_wave.py` retains each agent's result wrapper itself. A writer
    launched directly has no wave launcher, so this client retains the same
    wrapper at the record its launch context names: the record `record_launch`
    declares and `tier_honouring` binds by name. Probe and verification contexts
    name no guide, and keep their own routes.
    """

    metadata = json.loads(context.read_text(encoding="utf-8"))
    if not isinstance(metadata, Mapping):
        raise TypeError("launch context must be an object")
    if metadata.get("guide") is None:
        return None
    return Path(metadata["record"])


def retain_writer_record(record: Path, result: Mapping[str, Any]) -> None:
    """Write the returned thread and rollout as one result manifest, exclusively."""

    payload = dict(result)
    payload.setdefault("children", [])
    with record.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(payload, sort_keys=True) + "\n")


def _retained_verification_call(
    metadata: Mapping[str, Any], context: Path, log: Path
) -> tuple[str, str]:
    from tools.round_evidence import launch_pair, read_calls
    from tools.protected_runtime_record import _dispatch_binding_errors

    calls = read_calls(
        Path(metadata["calls"]),
        retained_toolkit=Path(metadata["protected_dispatch"]["toolkit_root"]),
    )
    if len(calls) != 1 or calls[0].get("provenance") != "verification":
        raise ValueError(
            "protected native collection requires one original verification call"
        )
    call = calls[0]
    request = metadata["protected_dispatch"]
    envelope = request["envelope"]
    pair = launch_pair(call)
    if (
        metadata.get("guide") is not None
        or metadata.get("execution_runtime") != "codex"
        or not metadata.get("orchestrator_runtime")
        or call.get("record") != metadata["record"]
        or pair != (envelope.get("model"), envelope.get("effort"))
    ):
        raise ValueError(
            "protected native collection request/pair differs from original call"
        )
    flags = {
        "--launch-context": str(context),
        "--log": str(log),
        "--cd": request["root"],
        "--task-class": "verification",
        "--orchestrator-runtime": metadata["orchestrator_runtime"],
        "--sandbox": "read-only",
    }
    if any(
        argv_flag_value(call["argv"], flag) != value for flag, value in flags.items()
    ):
        raise ValueError(
            "protected native collection context/log differs from original call"
        )
    binding = call.get("dispatch_payload_binding")
    if not isinstance(binding, Mapping) or _dispatch_binding_errors(
        binding, expected_base=request["expected_base"], root=None
    ):
        raise ValueError(
            "protected native collection original payload binding is invalid"
        )
    bound = json.dumps(
        {
            "envelope": envelope,
            "expected_base": request["expected_base"],
            "schema": request["schema"],
            "source_tuple": binding["source_tuple"],
        },
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode()
    if (
        hashlib.sha256(bound).hexdigest() != binding["envelope_sha256"]
        or hashlib.sha256(request["instruction"].encode()).hexdigest()
        != binding["instruction_sha256"]
        or [row["path"] for row in binding["source_tuple"]] != request["source_paths"]
    ):
        raise ValueError("protected native collection original request binding differs")
    execution = envelope.get("protected_execution", {})
    if execution.get("route") != "fresh-app-server-stdio":
        raise ValueError(
            "protected native collection requires retained fresh execution evidence"
        )
    retained = Path(execution["evidence_directory"])
    payload = (retained / "prompt.txt").read_bytes()
    if (
        json.loads((retained / "binding.json").read_text()) != binding
        or len(payload) != binding["payload_bytes"]
        or hashlib.sha256(payload).hexdigest() != binding["payload_sha256"]
    ):
        raise ValueError("protected native collection retained payload differs")
    return pair


def _require_collected_workspace(native_path: Path, root: Path) -> None:
    from tools.protected_runtime_record import _records

    contexts = [
        row.get("payload")
        for row in _records(native_path)
        if row.get("type") == "turn_context"
    ]
    if not contexts:
        raise ValueError("protected native collection has no accepted workspace policy")
    for context in contexts:
        if not isinstance(context, Mapping):
            raise ValueError(
                "protected native collection has unreadable workspace policy"
            )
        cwd, sandbox = context.get("cwd"), context.get("sandbox_policy")
        if (
            not isinstance(cwd, str)
            or not Path(cwd).is_absolute()
            or Path(cwd).resolve() != root.resolve()
            or not isinstance(sandbox, Mapping)
            or sandbox.get("type") != "read-only"
            or context.get("approval_policy") != "never"
        ):
            raise ValueError(
                "protected native collection accepted cwd/sandbox/approval differs from original request"
            )


def _decode(text: str) -> Any:
    def unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("terminal recovery: duplicate evidence key")
            result[key] = value
        return result

    def invalid(value: str) -> None:
        raise ValueError(f"terminal recovery: non-JSON constant {value}")

    return json.loads(text, object_pairs_hook=unique, parse_constant=invalid)


def _pending_process(
    metadata: dict[str, Any], started_at: object
) -> dict[str, Any] | None:
    """Non-authorizing liveness observation; ambiguity stays unknown, never retryable."""
    try:
        started = _instant(started_at)
        calls = _decode(Path(metadata["calls"]).read_text())
        if started is None or not isinstance(calls, list) or len(calls) != 1:
            return None
        runtime = calls[0]["launcher"]["execution_runtime"]
        pid, binary = runtime["pid"], runtime["binary"]
        if type(pid) is not int or pid <= 0 or not isinstance(binary, str):
            return None
        reading = subprocess.run(
            ["ps", "-p", str(pid), "-o", "lstart=", "-o", "command="],
            capture_output=True,
            text=True,
            check=False,
            timeout=2,
        )
        parts = reading.stdout.strip().split(None, 5)
        if reading.returncode or len(parts) != 6:
            return None
        born = datetime.strptime(
            " ".join(parts[:5]), "%a %b %d %H:%M:%S %Y"
        ).astimezone()
        argv = shlex.split(parts[5])
        if (
            not 0 <= (started - born).total_seconds() <= 120
            or binary not in argv
            or "app-server" not in argv
        ):
            return None
        return {
            "pid": pid,
            "born_at": born.isoformat(),
            "evidence": "matching transport process observed; no terminal verdict; recovery forbidden",
        }
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        IndexError,
        subprocess.TimeoutExpired,
    ):
        return None


def _hash(path: Path) -> str:
    source = codex_native.rollout_source(path)
    if source.is_symlink() or not source.is_file():
        raise ValueError(f"terminal recovery: missing or redirected evidence: {path}")
    return hashlib.sha256(
        codex_native.read_rollout_bytes(path, source=source)
    ).hexdigest()


def _json(path: Path) -> dict[str, Any]:
    _hash(path)
    value = _decode(path.read_text())
    if not isinstance(value, dict):
        raise ValueError("terminal recovery: expected an evidence object")
    return value


def _rows(path: Path) -> list[dict[str, Any]]:
    _hash(path)
    text = codex_native.read_rollout_bytes(path).decode()
    rows = [_decode(line) for line in text.splitlines() if line.strip()]
    if not rows or any(not isinstance(row, dict) for row in rows):
        raise ValueError("terminal recovery: malformed native evidence")
    return rows


def native_status(
    context: Path, metadata: dict[str, Any] | None = None, log_path: Path | None = None
) -> dict[str, Any]:
    """Read transport facts without HEAD checks or writing a result wrapper."""
    try:
        metadata = metadata if metadata is not None else _json(context)
        if metadata["execution_runtime"] != "codex":
            raise ValueError("status requires a retained Codex thread")
        threads: dict[str, str] = {}
        log = _rows(
            log_path if log_path is not None else context.with_suffix(".log.jsonl")
        )
        for row in log:
            thread = row.get("result", {}).get("thread")
            if row.get("method") == "thread/started":
                thread = row.get("params", {}).get("thread")
            if isinstance(thread, dict) and thread.get("id") and thread.get("path"):
                if thread["id"] in threads and threads[thread["id"]] != thread["path"]:
                    raise ValueError("native thread path changed")
                threads[thread["id"]] = thread["path"]
        if len(threads) != 1:
            raise ValueError("retained transport has no unique native thread")
        owner, path = next(iter(threads.items()))
        rows = _rows(Path(path))
        sessions = [r for r in rows if r.get("type") == "session_meta"]
        if len(sessions) != 1 or sessions[0].get("payload", {}).get("id") != owner:
            raise ValueError("native owner differs from retained transport")
        events = [r for r in rows if r.get("type") == "event_msg"]
        starts = [
            r for r in events if r.get("payload", {}).get("type") == "task_started"
        ]
        ends = [
            r
            for r in events
            if r.get("payload", {}).get("type") in {"task_complete", "turn_aborted"}
        ]
        if len(starts) > 1 or len(ends) > 1:
            raise ValueError("continued or contradictory native terminal history")
        result: dict[str, Any] = {"owner": owner, "path": path}
        if not ends:
            observed = (
                _pending_process(metadata, starts[0].get("timestamp"))
                if len(starts) == 1
                else None
            )
            if observed is not None:
                return {**result, "status": "pending", "liveness": observed}
            # A lost pipe and a task_started do not establish process liveness.
            return {
                **result,
                "status": "unknown",
                "reason": "no native terminal event; running or lost transport is unproven",
            }
        end = ends[0]
        if starts and rows.index(starts[0]) > rows.index(end):
            raise ValueError("native start follows its terminal event")
        if end["payload"]["type"] == "task_complete":
            return {**result, "status": "completed"}
        if (
            len(starts) != 1
            or not starts[0]["payload"].get("turn_id")
            or end["payload"].get("turn_id") != starts[0]["payload"]["turn_id"]
        ):
            raise ValueError("abort does not identify its sole started turn")
        started, ended = (
            _instant(starts[0].get("timestamp")),
            _instant(end.get("timestamp")),
        )
        if (
            started is None
            or ended is None
            or ended < started
            or not end["payload"].get("reason")
        ):
            raise ValueError("abort has invalid timing or reason")
        usage = [r for r in events if r.get("payload", {}).get("type") == "token_count"]
        tokens = (
            usage[-1].get("payload", {}).get("info", {}).get("total_token_usage")
            if usage
            else None
        )
        if tokens is not None and (
            not isinstance(tokens, dict)
            or any(type(v) is not int or v < 0 for v in tokens.values())
        ):
            raise ValueError("malformed native token snapshot")
        return {
            **result,
            "status": "aborted",
            "turn_id": starts[0]["payload"]["turn_id"],
            "reason": end["payload"]["reason"],
            "started_at": starts[0]["timestamp"],
            "aborted_at": end["timestamp"],
            "costs": {
                "tokens_last_snapshot": tokens,
                "tokens_complete": False,
                "money": "unavailable",
                "wall_clock_seconds": round((ended - started).total_seconds(), 3),
                "coordination_launches": 1,
            },
        }
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        return {"status": "unknown", "reason": str(error)}


def collect_verifier_native(
    context: Path, log: Path, timeout: float = 30
) -> dict[str, Any]:
    """Rebind a retained completed launch and every native child without a new turn."""
    import tempfile

    from tools.protected_codex import FreshThreadServer, require_external_outputs

    metadata = json.loads(context.read_text())
    if metadata.get("task_class") != VERIFICATION_TASK_CLASS:
        raise ValueError("protected native collection requires a verification context")
    require_external_outputs(metadata, context, log)
    expected_pair = _retained_verification_call(metadata, context, log)
    terminal = native_status(context, metadata, log)
    state = terminal.get("status")
    if state == "aborted":
        raise ValueError(
            "PROTECTED_VERIFIER_ABORTED: "
            f"{terminal['owner']} {terminal['turn_id']} aborted {terminal['aborted_at']} "
            f"({terminal['reason']}); no report was saved; start a fresh protected "
            "verification with a new launch context"
        )
    if state == "pending":
        raise ValueError(
            f"PROTECTED_VERIFIER_PENDING: {terminal.get('owner', 'unknown')} pending; "
            "no report was saved; start a fresh protected verification with a new launch context"
        )
    if state != "completed":
        raise ValueError(
            f"PROTECTED_VERIFIER_UNKNOWN: {terminal.get('owner', 'unknown')} "
            f"({terminal.get('reason', 'native terminal state is unknown')}); "
            "no report was saved; start a fresh protected verification with a new launch context"
        )
    rows = [json.loads(line) for line in log.read_text().splitlines() if line.strip()]
    requests = {
        row["id"] for row in rows if row.get("method") == "thread/start" and "id" in row
    }
    started = [
        row.get("result", {}).get("thread")
        for row in rows
        if row.get("id") in requests and isinstance(row.get("result"), dict)
    ]
    if not requests:
        started = [
            row.get("params", {}).get("thread")
            for row in rows
            if row.get("method") == "thread/started"
        ]
    if len(started) != 1 or not isinstance(started[0], dict):
        raise ValueError(
            "protected native collection requires one retained thread/start result"
        )
    owner = started[0].get("id")
    path = started[0].get("path")
    if not isinstance(owner, str) or not owner or not isinstance(path, str) or not path:
        raise ValueError(
            "protected native collection lacks exact retained thread identity/path"
        )
    with closing(FreshThreadServer(None, timeout)) as client:
        client.initialize()
        native = client.read_thread(owner)
        if native.get("id") != owner or native.get("path") != path:
            raise ValueError(
                "protected native collection differs from retained thread/start"
            )
        children = client.child_rollouts(owner, codex_spawned_thread_ids(Path(path)))
    payload = {
        "threadId": owner,
        "path": path,
        "status": "completed",
        "children": children,
    }
    record = Path(metadata["record"])
    old = record.read_bytes() if record.exists() else None
    if old is not None:
        previous = json.loads(old)
        if previous.get("threadId") != owner or previous.get("path") != path:
            raise ValueError(
                "protected native collection cannot replace a different owner"
            )
    with tempfile.NamedTemporaryFile(
        mode="w", dir=record.parent, prefix=".native-collection-", delete=False
    ) as stream:
        temporary = Path(stream.name)
        stream.write(json.dumps(payload, sort_keys=True) + "\n")
    try:
        accepted = ADAPTERS["codex"].read_verifier(temporary)
        _require_collected_workspace(
            Path(path), Path(metadata["protected_dispatch"]["root"])
        )
        if (accepted["accepted_model"], accepted["accepted_effort"]) != expected_pair:
            raise ValueError(
                "protected native collection accepted pair differs from original request"
            )
        writers = ADAPTERS["codex"].read_writers(temporary)["writers"]
        if not writers or any(row["terminal_state"] != "complete" for row in writers):
            raise ValueError(
                "protected native collection requires completed root and helpers"
            )
        if old is not None and old != temporary.read_bytes():
            backup = record.with_name(
                record.name + ".previous-" + hashlib.sha256(old).hexdigest()
            )
            if not backup.exists():
                with backup.open("xb") as retained:
                    retained.write(old)
            elif backup.is_symlink() or backup.read_bytes() != old:
                raise ValueError("protected native collection backup differs")
        temporary.replace(record)
    finally:
        temporary.unlink(missing_ok=True)
    return {
        "record": str(record),
        "threadId": owner,
        "accepted": dict(accepted),
        "children": children,
        "native_owners": writers,
        "model_turns_started": 0,
    }


def protected_dispatch_prompt(
    *,
    launch_context: Path,
    prompt: str | None,
    prompt_file: Path | None,
    binding_file: Path | None,
    reserve_hunt: bool = True,
) -> tuple[str, dict[str, Any]]:
    """Read once and validate the exact plaintext sent to a protected transport."""

    if binding_file is None:
        raise ValueError("PROTECTED_PAYLOAD_BINDING_REQUIRED")
    if (prompt is None) == (prompt_file is None):
        raise ValueError("PROTECTED_PROMPT_SOURCE_AMBIGUOUS")
    payload = (
        prompt.encode("utf-8") if prompt is not None else prompt_file.read_bytes()  # type: ignore[union-attr]
    )
    metadata = json.loads(launch_context.read_text(encoding="utf-8"))
    if not isinstance(metadata, dict):
        raise ValueError("PROTECTED_LAUNCH_CONTEXT_INVALID")
    binding = json.loads(binding_file.read_text(encoding="utf-8"))
    try:
        verified = context_packet.validate_protected_payload(
            metadata.get("protected_dispatch"), payload, binding
        )
    except context_packet.PacketRefused as error:
        raise ValueError(str(error)) from error
    assert_verifier_readiness(metadata, reserve_hunt=reserve_hunt)
    try:
        return payload.decode("utf-8"), verified
    except UnicodeDecodeError as error:
        raise ValueError("PROTECTED_PAYLOAD_NOT_UTF8") from error


def list_threads_mode(
    args: argparse.Namespace, argv: Sequence[str], parser: argparse.ArgumentParser
) -> int:
    """Read the daemon's thread list; a probe by the contract's own definition.

    `## Delegated execution` calls a question or a child-thread check the `economy`
    class, so the coordinates come from the resolver and the sandbox is pinned
    `read-only` — even though no turn starts and the daemon is never told a model.
    The launch is recorded like every other dispatch: a read that reaches the
    daemon is still a dispatch, and an unrecorded one is invisible to the round.
    """

    kinds = [kind.strip() for kind in args.list_threads.split(",") if kind.strip()]
    if not kinds:
        parser.error("--list-threads needs at least one source kind")
    if args.prompt is not None or args.prompt_file is not None:
        parser.error("--list-threads starts no turn and takes no prompt")
    if not args.launch_context:
        parser.error("--list-threads requires --launch-context")
    try:
        model, effort, sandbox = probe_launch_coordinates(
            launch_context_catalogue(args.launch_context),
            model=args.model,
            effort=args.effort,
            sandbox=args.sandbox,
        )
        record_launch(
            args.launch_context,
            [
                sys.executable,
                str(Path(__file__).resolve()),
                *probe_argv(argv, model, effort, sandbox),
            ],
            route="app-server",
            degradation_reason=args.degradation_reason,
            task_class=PROBE_TASK_CLASS,
        )
        with closing(AppServer(control_socket(args.socket), args.timeout)) as client:
            client.initialize()
            for row in client.list_threads(kinds):
                print(json.dumps(row), flush=True)
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"delegated thread blocked: {error}", file=sys.stderr)
        return 1


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0], allow_abbrev=False
    )
    parser.add_argument(
        "--resolve", action="store_true", help="initialize only; print the launch route"
    )
    parser.add_argument(
        "--collect-native",
        action="store_true",
        help="rebind one completed retained verification and its native children; start no turn",
    )
    parser.add_argument("--cd", type=Path)
    parser.add_argument("--model")
    parser.add_argument("--sandbox", choices=tuple(SANDBOXES))
    parser.add_argument("--effort")
    parser.add_argument("--service-tier", choices=("fast", "standard"), default=None)
    parser.add_argument("--enable", action="append", choices=("multi_agent",))
    parser.add_argument("-c", "--config", action="append", default=[])
    parser.add_argument("--degradation-reason")
    parser.add_argument(
        "--socket",
        metavar="PATH",
        help="connect to this control socket as given, not the CODEX_HOME derivation",
    )
    parser.add_argument(
        "--task-class", choices=(PROBE_TASK_CLASS, VERIFICATION_TASK_CLASS)
    )
    parser.add_argument(
        "--orchestrator-runtime",
        help="runtime hosting this protected verification turn",
    )
    parser.add_argument(
        "--list-threads",
        metavar="SOURCEKIND[,SOURCEKIND...]",
        help="list threads of these source kinds read-only; start no turn",
    )
    parser.add_argument("--prompt")
    parser.add_argument("--prompt-file", type=Path)
    parser.add_argument("--payload-binding", type=Path)
    parser.add_argument("--log", type=Path)
    parser.add_argument("--launch-context", type=Path)
    parser.add_argument("--timeout", type=float, default=3600)
    args = parser.parse_args(argv)
    if args.collect_native:
        if args.launch_context is None or args.log is None:
            parser.error("--collect-native requires --launch-context and --log")
        try:
            print(
                json.dumps(
                    collect_verifier_native(args.launch_context, args.log, args.timeout)
                )
            )
            return 0
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"delegated thread blocked: {error}", file=sys.stderr)
            return 1
    override = (
        args.socket
        if args.task_class == VERIFICATION_TASK_CLASS
        else socket_override(args.socket)
    )
    if override is not None:
        argv = socket_argv(argv, override)
    if args.resolve:
        if args.task_class == VERIFICATION_TASK_CLASS:
            from tools.codex_runtime import FreshAppServer

            try:
                if args.socket is not None:
                    raise ValueError(
                        "CODEX_RUNTIME_IDENTITY_UNAVAILABLE: verification owns a fresh app-server"
                    )
                with closing(FreshAppServer(None, min(args.timeout, 30))) as client:
                    client.initialize()
                    catalogue = client.collect_catalogue()
                    print(
                        json.dumps(
                            {
                                "route": "fresh-app-server-stdio",
                                "status": "runtime-enumerated",
                                "runtime": client.runtime_identity(),
                                "catalogue": catalogue,
                                "admission_established": False,
                            }
                        )
                    )
                return 0
            except (OSError, ValueError) as error:
                print(f"delegated thread blocked: {error}", file=sys.stderr)
                return 1
        print(
            json.dumps(
                resolve_launch(
                    control_socket(args.socket), timeout=min(args.timeout, 5)
                )
            )
        )
        return 0
    if args.list_threads is not None:
        if args.task_class not in {None, PROBE_TASK_CLASS}:
            parser.error("--list-threads is a probe, not a protected verification")
        if args.orchestrator_runtime is not None:
            parser.error("--list-threads takes no --orchestrator-runtime")
        return list_threads_mode(args, argv, parser)
    if args.task_class == VERIFICATION_TASK_CLASS:
        if not all((args.cd, args.log, args.launch_context, args.orchestrator_runtime)):
            parser.error(
                "verification requires --cd, --log, --launch-context and --orchestrator-runtime"
            )
        try:
            from tools.protected_codex import launch

            return launch(args, argv)
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"delegated thread blocked: {error}", file=sys.stderr)
            return 1
    if args.task_class == PROBE_TASK_CLASS:
        try:
            args.model, args.effort, args.sandbox = probe_launch_coordinates(
                launch_context_catalogue(args.launch_context),
                model=args.model,
                effort=args.effort,
                sandbox=args.sandbox,
            )
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"delegated thread blocked: {error}", file=sys.stderr)
            return 1
        argv = probe_argv(argv, args.model, args.effort, args.sandbox)
    if not all(
        (
            args.cd,
            args.model,
            args.sandbox,
            args.effort,
            args.prompt is not None or args.prompt_file is not None,
            args.log,
            args.launch_context,
        )
    ):
        parser.error(
            "launch requires --cd, --model, --sandbox, --effort, one of --prompt/--prompt-file, --log and --launch-context"
        )
    try:
        if args.orchestrator_runtime is not None:
            raise ValueError(
                "ORCHESTRATOR_RUNTIME_WITHOUT_VERIFICATION: host runtime belongs only to verification"
            )
        unsupported_configs = [
            value
            for value in args.config
            if value.replace(" ", "").casefold() != "features.multi_agent=true"
        ]
        if unsupported_configs:
            raise ValueError(
                "CODEX_DAEMON_CONFIG_UNSUPPORTED: only features.multi_agent=true is accepted"
            )
        multi_agent = require_delegated_children_binding(
            argv, adapter_reads_child_threads=True
        )
        if args.log.exists():
            raise FileExistsError(f"launch log already exists at {args.log}")
        record = writer_record(args.launch_context)
        if record is not None:
            if record.exists():
                raise FileExistsError(f"writer record already exists at {record}")
            # Its directory exists before any paid turn, as `codex_wave` makes it:
            # a completed thread is never reported blocked for want of a folder.
            record.parent.mkdir(parents=True, exist_ok=True)
        prompt = args.prompt
        if args.payload_binding is not None:
            raise ValueError("PROTECTED_PAYLOAD_BINDING_WITHOUT_VERIFICATION")
        if args.prompt is not None and args.prompt_file is not None:
            raise ValueError("PROMPT_SOURCE_AMBIGUOUS")
        if args.prompt_file is not None:
            prompt = args.prompt_file.read_text(encoding="utf-8")
        assert prompt is not None
        recorded_argv = [sys.executable, str(Path(__file__).resolve()), *argv]
        record_launch(
            args.launch_context,
            recorded_argv,
            route="app-server",
            degradation_reason=args.degradation_reason,
            task_class=args.task_class,
            orchestrator_runtime=args.orchestrator_runtime,
        )
        with (
            args.log.open("x", encoding="utf-8") as log,
            closing(
                AppServer(control_socket(args.socket), args.timeout, log)
            ) as client,
        ):
            client.initialize()
            result, code = run_thread(
                client,
                cwd=args.cd,
                model=args.model,
                sandbox=args.sandbox,
                effort=args.effort,
                prompt=prompt,
                multi_agent=multi_agent,
                service_tier="fast" if args.service_tier == "fast" else None,
            )
            if record is not None:
                retain_writer_record(record, result)
            print(json.dumps(result), flush=True)
            return code
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"delegated thread blocked: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
